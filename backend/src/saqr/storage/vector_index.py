"""Disposable, source-bound local vectors. Native permission checks precede this boundary."""
import hashlib
import time
import struct
from itertools import groupby
from collections import OrderedDict
from threading import Lock
from weakref import WeakKeyDictionary
from saqr.contracts.retrieval import RetrievalControl
from saqr.model_service.embeddings import EncoderUnavailable, vector_bytes
from saqr.storage.database import json_text, read_json, utc_now

# One bounded process-local cache per database; native permissions run before lookup.
_CACHES=WeakKeyDictionary()
_CACHE_LOCK=Lock()
_MAX_CACHE_BYTES=256*1024*1024

TABLES = {'public_index': ('public_passage_vectors', 'document_id'),
          'internal_directory': ('directory_passage_vectors', 'record_id'),
          'saved_case': ('case_evidence_vectors', 'evidence_id')}


def digest(value):
    return hashlib.sha256(json_text(value).encode()).hexdigest()


def configuration(database, connection=None):
    sql = "SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1"
    row = connection.execute(sql).fetchone() if connection else database.fetch_one(sql)
    return (row['id'] if row else ''), RetrievalControl.model_validate(read_json(row['config_json'], {}).get('retrieval', {}) if row else {})


def binding(database, connection=None):
    ident, control = configuration(database, connection)
    row = None
    if control.manifest and control.mode!='bm25':
        sql = 'SELECT digest,published_revision FROM embedding_manifests WHERE id=?'
        row = connection.execute(sql, (control.manifest.id,)).fetchone() if connection else database.fetch_one(sql, (control.manifest.id,))
    canonical=control.model_dump()
    if control.reranking.mode=='off':canonical.pop('reranking')
    result={'config_id': ident, 'control_hash': digest(canonical),
            'manifest': control.manifest.digest if control.manifest else None,
            'cache_revision': row['published_revision'] if row else 0}
    if control.mode!='bm25':result['cache_format']='sealed-source-window-set-v1'
    return result


def source_id(source):
    return source.get('directory_record_id') or source.get('index_document_id') or source.get('id') or 'result_' + digest([source.get('url'),source.get('text')])[:24]


def source_binding(source):
    return digest({k: source.get(k) for k in ('directory_record_id', 'index_document_id', 'directory_binding',
        'index_content_hash', 'source_profile_id', 'source_profile_version', 'discovery', 'type', 'retrieved_at',
        'checked_at', 'fixture', 'directory_scope', 'case_evidence_id', 'case_evidence_binding', 'source_case_id')} | {'text': digest(source['text'])})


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

    @staticmethod
    def _checksum(manifest, native_id, source_hash, gen, rows):
        """A complete build certifies exact tokenizer coverage; a read verifies unchanged bytes."""
        result=hashlib.sha256(json_text(['source-window-set-v1',manifest.digest,native_id,source_hash,gen,len(rows)]).encode())
        for row in rows:
            if not (0<=row['char_start']<row['char_end'] and 0<row['token_count']<=manifest.model_tokens):
                raise EncoderUnavailable('Invalid cached window bounds')
            result.update(struct.pack('<QQI',row['char_start'],row['char_end'],row['token_count']))
            result.update(row['window_key'].encode());result.update((row['vector_digest'] or '').encode())
            result.update(row['vector'])
        return result.hexdigest()

    def publish(self, connection, pool, source, manifest, windows):
        """Called only by an admitted build, inside its source/access/lease-checked transaction."""
        import numpy as np
        table,key=TABLES[pool];native=source_id(source);gen=generation(manifest,source);text_hash=digest(source['text'])
        rows=connection.execute(f'SELECT * FROM {table} WHERE manifest_id=? AND {key}=? AND generation=? ORDER BY char_start',
                                (manifest.id,native,gen)).fetchall()
        if not windows or len(rows)!=len(windows):raise EncoderUnavailable('Incomplete source windows cannot be published')
        for row,w in zip(rows,windows,strict=True):
            if (row['source_hash']!=text_hash or row['chunk_count']!=len(windows)
                or (row['window_key'],row['char_start'],row['char_end'],row['token_count'])!=(w['hash'],w['start'],w['end'],w['tokens'])
                or row['vector_digest']!=hashlib.sha256(row['vector']).hexdigest()):
                raise EncoderUnavailable('Changed source window or vector cannot be published')
        matrix=np.frombuffer(b''.join(r['vector'] for r in rows),dtype='<f4').reshape(-1,384)
        norms=np.linalg.norm(matrix,axis=1)
        if not np.isfinite(matrix).all() or not ((norms>=.999)&(norms<=1.001)).all():raise EncoderUnavailable('Invalid vector values cannot be published')
        seal=self._checksum(manifest,native,text_hash,gen,rows)
        if any(r['publication_digest']!=seal or not r['published'] for r in rows):
            from saqr.storage.supplier_index import SupplierIndex
            SupplierIndex(self.database).require_storage(connection,len(rows)*128+65536)
        connection.execute(f'UPDATE {table} SET published=1,publication_digest=? WHERE manifest_id=? AND {key}=? AND generation=? AND (published=0 OR publication_digest IS NOT ?)',
                           (seal,manifest.id,native,gen,seal))

    def _load(self, connection, pool, sources, manifest, control, deadline):
        import numpy as np
        table,key=TABLES[pool];by_id={source_id(s):s for s in sources};ids=list(by_id)
        placeholders=','.join('?' for _ in ids);args=(manifest.id,*ids)
        where=f'manifest_id=? AND published=1 AND {key} IN ({placeholders})'
        count=connection.execute(f'SELECT count(*) FROM {table} WHERE '+where,args).fetchone()[0]
        if count>control.max_vector_windows or count*1536>control.max_vector_bytes:
            raise EncoderUnavailable('Eligible vector pool exceeds its reviewed finite query allowance')
        matrix=np.empty((count,384),dtype=np.float32);bounds=np.empty((count,3),dtype=np.int64)
        hashes=np.empty(count,dtype='S64');groups=[];seen=set();offset=0
        cursor=connection.execute(f'SELECT * FROM {table} WHERE '+where+f' ORDER BY {key},char_start',args)
        for native,group in groupby(cursor,key=lambda r:r[key]):
            if time.monotonic()>deadline:raise EncoderUnavailable('Local vector query exceeded its finite time allowance')
            rows=list(group);source=by_id[native];seen.add(native);source_hash=digest(source['text'])
            gen=digest([manifest.digest,source_hash]);seal=rows[0]['publication_digest']
            if not seal:raise EncoderUnavailable('Unsealed vectors need an explicit finite cache rebuild')
            for r in rows:
                if (r['generation']!=gen or r['source_hash']!=source_hash or r['chunk_count']!=len(rows)
                    or r['publication_digest']!=seal or not r['vector_digest'] or r['char_end']>len(source['text'])):
                    raise EncoderUnavailable('A vector window is stale or incomplete')
            if self._checksum(manifest,native,source_hash,gen,rows)!=seal:
                raise EncoderUnavailable('The complete window-set checksum changed; rebuild the derived cache')
            values=np.frombuffer(b''.join(r['vector'] for r in rows),dtype='<f4').reshape(-1,384)
            norms=np.linalg.norm(values,axis=1)
            if not np.isfinite(values).all() or not ((norms>=.999)&(norms<=1.001)).all():raise EncoderUnavailable('Invalid cached vector values')
            end=offset+len(rows);matrix[offset:end]=values
            bounds[offset:end]=[(r['char_start'],r['char_end'],r['token_count']) for r in rows]
            hashes[offset:end]=[r['window_key'] for r in rows];groups.append((native,offset,end));offset=end
        if len(seen)!=len(ids):raise EncoderUnavailable('The eligible pool has incomplete vectors; BM25 remains authoritative')
        for array in (matrix,bounds,hashes):array.flags.writeable=False
        return {'matrix':matrix,'bounds':bounds,'hashes':hashes,'groups':groups,'count':count,
                'bytes':matrix.nbytes+bounds.nbytes+hashes.nbytes}

    def rank(self, pool, sources, query_vectors, encoder, control, *, deadline):
        """Only the permission-resolved ID set can address or populate the bounded cache."""
        import numpy as np
        start=time.monotonic();manifest=control.manifest
        if not sources:return [],{'eligible_sources':0,'windows':0,'scoring_ms':0,'cache_hit':False}
        by_id={source_id(s):s for s in sources}
        if len(by_id)!=len(sources) or len(by_id)>5000:raise EncoderUnavailable('Invalid finite source inventory')
        query=np.asarray(query_vectors,dtype=np.float32)
        if query.ndim!=2 or not 1<=len(query)<=control.query_windows or query.shape[1]!=384:raise EncoderUnavailable('Invalid query vector shape')
        for value in query:vector_bytes(value)
        with self.database.read_snapshot() as connection:
            registered=connection.execute('SELECT digest,published_revision FROM embedding_manifests WHERE id=?',(manifest.id,)).fetchone()
            if not registered or registered['digest']!=manifest.digest:raise EncoderUnavailable('The reviewed manifest has no matching local cache')
            revisions=tuple((r['pool'],r['revision']) for r in connection.execute('SELECT * FROM research_corpus_revisions ORDER BY pool'))
            # Native content/dependency bindings and corpus/access revisions prevent stale reuse.
            native=digest(sorted((source_id(s),s.get('index_content_hash'),s.get('content_hash'),s.get('directory_binding'),s.get('case_evidence_binding'),s.get('fixture')) for s in sources))
            stat=self.database.path.stat()
            cache_key=(pool,manifest.digest,registered['published_revision'],revisions,native,stat.st_dev,stat.st_ino)
            remaining=max(0,deadline-time.monotonic())
            if not _CACHE_LOCK.acquire(timeout=remaining):raise EncoderUnavailable('Local vector cache is busy within the finite query allowance')
            try:
                cache=_CACHES.setdefault(self.database,OrderedDict());entry=cache.get(cache_key);hit=entry is not None
                if entry is None:
                    entry=self._load(connection,pool,sources,manifest,control,deadline)
                    # Old permission/revision scopes for this pool are immediately disposable.
                    for old in list(cache):
                        if old[0]==pool:del cache[old]
                    allowance=min(_MAX_CACHE_BYTES,control.max_vector_bytes)
                    if entry['bytes']<=allowance:
                        while cache and sum(item['bytes'] for item in cache.values())+entry['bytes']>allowance:cache.popitem(last=False)
                        cache[cache_key]=entry
                else:cache.move_to_end(cache_key)
            finally:_CACHE_LOCK.release()
        if entry['count']>control.max_vector_windows or entry['count']*1536>control.max_vector_bytes:
            raise EncoderUnavailable('Eligible vector pool exceeds its reviewed finite query allowance')
        if time.monotonic()>deadline:raise EncoderUnavailable('Local vector query exceeded its finite time allowance')
        scores=np.max(np.einsum('ij,kj->ik',entry['matrix'],query,optimize=False),axis=1);results=[]
        for native,a,b in entry['groups']:
            best=a+int(np.argmax(scores[a:b]));score=float(scores[best])
            if control.min_similarity is None or score>=control.min_similarity:
                source=by_id[native];begin,end,tokens=(int(v) for v in entry['bounds'][best]);text=source['text'][begin:end]
                window_hash=entry['hashes'][best].decode()
                if hashlib.sha256((str(begin)+':'+str(end)+':'+text).encode()).hexdigest()!=window_hash:
                    raise EncoderUnavailable('Winning passage does not match its exact source offset')
                results.append({**source,'cosine_similarity':score,'retrieval_passage':{'start':begin,'end':end,'text':text,'tokens':tokens,'hash':window_hash}})
        if time.monotonic()>deadline:raise EncoderUnavailable('Local vector query exceeded its finite time allowance')
        results.sort(key=lambda s:(-s['cosine_similarity'],source_id(s)))
        return results[:control.candidate_depth],{'eligible_sources':len(sources),'windows':entry['count'],
                    'scoring_ms':round((time.monotonic()-start)*1000,3),'cache_hit':hit}
