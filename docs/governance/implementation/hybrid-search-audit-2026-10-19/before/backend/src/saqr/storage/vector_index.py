"""Disposable, source-bound local vectors. Native permission checks precede this boundary."""
import hashlib
import time
from saqr.contracts.retrieval import RetrievalControl
from saqr.model_service.embeddings import EncoderUnavailable, vector_bytes
from saqr.storage.database import json_text, read_json, utc_now

TABLES = {'public_index': ('public_passage_vectors', 'document_id'),
          'internal_directory': ('directory_passage_vectors', 'record_id')}


def digest(value):
    return hashlib.sha256(json_text(value).encode()).hexdigest()


def configuration(database, connection=None):
    sql = "SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1"
    row = connection.execute(sql).fetchone() if connection else database.fetch_one(sql)
    return (row['id'] if row else ''), RetrievalControl.model_validate(read_json(row['config_json'], {}).get('retrieval', {}) if row else {})


def binding(database, connection=None):
    ident, control = configuration(database, connection)
    row = None
    if control.manifest:
        sql = 'SELECT digest,published_revision FROM embedding_manifests WHERE id=?'
        row = connection.execute(sql, (control.manifest.id,)).fetchone() if connection else database.fetch_one(sql, (control.manifest.id,))
    return {'config_id': ident, 'control_hash': digest(control.model_dump()),
            'manifest': control.manifest.digest if control.manifest else None,
            'cache_revision': row['published_revision'] if row else 0}


def source_id(source):
    return source.get('directory_record_id') or source.get('index_document_id') or source.get('id') or 'result_' + digest([source.get('url'),source.get('text')])[:24]


def source_binding(source):
    return digest({k: source.get(k) for k in ('directory_record_id', 'index_document_id', 'directory_binding',
        'index_content_hash', 'source_profile_id', 'source_profile_version', 'discovery', 'type', 'retrieved_at',
        'checked_at', 'fixture', 'directory_scope')} | {'text': digest(source['text'])})


def generation(manifest, source):
    return digest([manifest.digest, digest(source['text'])])


class VectorIndex:
    def __init__(self, database):
        self.database = database

    def register(self, connection, manifest):
        row = connection.execute('SELECT digest FROM embedding_manifests WHERE id=?', (manifest.id,)).fetchone()
        if row and row['digest'] != manifest.digest:
            raise ValueError('A different encoder manifest requires a different immutable ID')
        if not row:
            connection.execute('INSERT INTO embedding_manifests(id,digest,metadata_json,created_at) VALUES (?,?,?,?)',
                               (manifest.id, manifest.digest, json_text(manifest.model_dump()), utc_now()))

    def reserve_storage(self, connection, control, additional):
        from saqr.storage.supplier_index import SupplierIndex
        used = sum(connection.execute(f'SELECT coalesce(sum(length(vector)),0) FROM {table}').fetchone()[0] for table, _ in TABLES.values())
        if used + additional > control.max_vector_bytes:
            raise EncoderUnavailable('Derived vector allowance exhausted; review cache cleanup before a new build')
        SupplierIndex(self.database).require_storage(connection, additional * 3 + 65536)

    def rank(self, pool, sources, query_vectors, encoder, control, *, deadline):
        """All sources were resolved by the native pool for this actor/case in one read snapshot."""
        import numpy as np
        start = time.monotonic()
        if not sources:
            return [], {'eligible_sources': 0, 'windows': 0, 'scoring_ms': 0}
        manifest = control.manifest
        row = self.database.fetch_one('SELECT digest FROM embedding_manifests WHERE id=?', (manifest.id,))
        if not row or row['digest'] != manifest.digest:
            raise EncoderUnavailable('The reviewed manifest has no matching local cache')
        table, key = TABLES[pool]
        ids = [source_id(s) for s in sources]
        placeholders = ','.join('?' for _ in ids)
        # Count only permitted IDs, before loading BLOBs or ranking. Never score then filter.
        count = self.database.fetch_one(f'SELECT count(*) AS n FROM {table} WHERE manifest_id=? AND published=1 AND {key} IN ({placeholders})', (manifest.id, *ids))['n']
        if count > control.max_vector_windows or count * 1536 > control.max_vector_bytes:
            raise EncoderUnavailable('Eligible vector pool exceeds its reviewed finite query allowance')
        rows = self.database.fetch_all(f'SELECT * FROM {table} WHERE manifest_id=? AND published=1 AND {key} IN ({placeholders}) ORDER BY {key},char_start', (manifest.id, *ids))
        groups = {}
        for row in rows:
            groups.setdefault(row[key], []).append(row)
        results = []
        query = np.asarray(query_vectors, dtype=np.float32)
        for vector in query:vector_bytes(vector)
        for source in sources:
            if time.monotonic() > deadline:
                raise EncoderUnavailable('Local vector query exceeded its finite time allowance')
            windows = encoder.windows(source['text'], limit=control.max_vector_windows)
            cached = groups.get(source_id(source), [])
            if len(cached) != len(windows) or not windows:
                raise EncoderUnavailable('The eligible pool has incomplete vectors; BM25 remains authoritative')
            source_hash=digest(source['text']); expected_generation=generation(manifest,source)
            for saved, window in zip(cached, windows, strict=True):
                if (saved['generation'] != expected_generation or saved['source_hash'] != source_hash
                    or saved['chunk_count'] != len(windows) or saved['window_key'] != window['hash']
                    or saved['char_start'] != window['start'] or saved['char_end'] != window['end']
                    or saved['token_count'] != window['tokens']):
                    raise EncoderUnavailable('A vector window is stale or incomplete')
            matrix=np.frombuffer(b''.join(saved['vector'] for saved in cached),dtype='<f4').reshape(-1,384)
            norms=np.linalg.norm(matrix,axis=1)
            if not np.isfinite(matrix).all() or not ((norms>=.999)&(norms<=1.001)).all():
                raise EncoderUnavailable('Invalid cached vector values')
            scores = np.max(matrix @ query.T, axis=1)
            best = int(np.argmax(scores)); score = float(scores[best])
            if control.min_similarity is None or score >= control.min_similarity:
                results.append({**source, 'cosine_similarity': score, 'retrieval_passage': windows[best]})
        if time.monotonic() > deadline:
            raise EncoderUnavailable('Local vector query exceeded its finite time allowance')
        results.sort(key=lambda s: (-s['cosine_similarity'], source_id(s)))
        return results[:control.candidate_depth], {'eligible_sources': len(sources), 'windows': count,
                    'scoring_ms': round((time.monotonic()-start)*1000, 3)}
