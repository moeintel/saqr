"""Canonical public evidence and a rebuildable SQLite keyword index."""
from datetime import UTC, datetime
import hashlib
import re
from pathlib import Path
from urllib.parse import urlsplit
from saqr.contracts.supplier_index import IndexControl, PublicDocument, SourceProfile
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.repository import new_id
from saqr.workflows.research_retrieval import passages


class SupplierIndex:
    def __init__(self, database):
        self.database = database

    def configuration(self, connection=None):
        if connection is None:
            row = self.database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1")
        else:
            row = connection.execute("SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1").fetchone()
        config = read_json(row['config_json'], {}) if row else {}
        return (row['id'] if row else ''), IndexControl.model_validate(config.get('integrations', {}).get('supplier_index', {}))

    def require_storage(self, connection, additional=65536):
        _, control = self.configuration(connection)
        # Account for pending pages as well as the physical database and WAL.
        logical = connection.execute('PRAGMA page_count').fetchone()[0] * connection.execute('PRAGMA page_size').fetchone()[0]
        physical = sum(p.stat().st_size for p in (self.database.path, Path(str(self.database.path)+'-wal')) if p.exists())
        if max(logical, physical) + additional > control.storage_bytes:
            raise ValueError('Index storage allowance exhausted; no new collection work admitted')

    def event(self, connection, kind, detail, *, actor, job_id=None):
        connection.execute('INSERT INTO index_events VALUES (?,?,?,?,?,?)',
            (new_id('index_event'), job_id, actor, kind, json_text(detail), utc_now()))

    def save_profile(self, profile, *, actor, connection=None):
        from contextlib import nullcontext
        profile = SourceProfile.model_validate(profile)
        with (self.database.transaction() if connection is None else nullcontext(connection)) as connection:
            self.require_storage(connection, 65536 + len(json_text(profile.model_dump()).encode()) * 8)
            old = connection.execute('SELECT * FROM index_sources WHERE id=? ORDER BY version DESC LIMIT 1', (profile.id,)).fetchone()
            if old and profile.version <= old['version']:
                if profile.version == old['version'] and profile.model_dump() == read_json(old['profile_json']):
                    connection.execute('UPDATE index_sources SET active=? WHERE id=? AND version=?',(int(profile.permission!='withdrawn'),profile.id,profile.version))
                    return profile.model_dump()
                raise ValueError('A changed source profile needs a newer version')
            connection.execute('UPDATE index_sources SET active=0 WHERE id=?', (profile.id,))
            connection.execute('INSERT INTO index_sources VALUES (?,?,?,?,?)',
                (profile.id,profile.version,json_text(profile.model_dump(mode="json")),int(profile.permission != 'withdrawn'),utc_now()))
            self.event(connection,'source_profile_recorded',profile.model_dump(),actor=actor)
        return profile.model_dump()

    def profile(self, source_id, connection=None, *, version=None):
        sql = 'SELECT * FROM index_sources WHERE id=?' + (' AND version=?' if version else ' AND active=1') + ' ORDER BY version DESC LIMIT 1'
        args = (source_id,version) if version else (source_id,)
        row = connection.execute(sql,args).fetchone() if connection is not None else self.database.fetch_one(sql,args)
        if not row or not row['active']:
            raise ValueError('Source profile is absent, superseded or withdrawn')
        profile = SourceProfile.model_validate(read_json(row['profile_json']))
        if profile.permission != 'permitted':
            raise ValueError('Source access has not been permitted')
        return profile

    def publish(self, source_id, document, *, connection=None, source_version=None):
        document = PublicDocument.model_validate(document)
        if connection is None:
            with self.database.transaction() as owned:
                return self.publish(source_id,document,connection=owned,source_version=source_version)
        self.require_storage(connection, 131072 + len(json_text(document.model_dump()).encode()) * 8)
        profile = self.profile(source_id,connection,version=source_version)
        now = datetime.now(UTC)
        for value in [document.captured_at,document.checked_at]:
            if value and datetime.fromisoformat(value).replace(tzinfo=datetime.fromisoformat(value).tzinfo or UTC) > now:
                raise ValueError('Source dates cannot be in the future')
        host = urlsplit(document.url).hostname
        trusted_hosts = set(profile.allowed_hosts) | {urlsplit(u).hostname for u in profile.seed_urls}
        if document.family in {'issuer','manufacturer','register','association'} and (document.family != profile.family or host not in trusted_hosts):
            raise ValueError('Source authority must match the reviewed source profile and host')
        digest = hashlib.sha256(json_text([document.text,document.original_text,document.archived,document.family,document.extractor,document.supplier_name,document.supplier_website,[f.model_dump() for f in document.facts]]).encode()).hexdigest()
        existing = connection.execute('SELECT id FROM index_documents WHERE source_id=? AND source_version=? AND url=? AND content_hash=?',
            (profile.id,profile.version,document.url,digest)).fetchone()
        if existing:
            connection.execute('UPDATE index_documents SET current=0 WHERE source_id=? AND url=?',(profile.id,document.url))
            previous=read_json(connection.execute('SELECT document_json FROM index_documents WHERE id=?',(existing['id'],)).fetchone()[0])
            document.captured_at=previous['captured_at']
            # A repeat check can update access time, never the content's effective date.
            connection.execute('UPDATE index_documents SET document_json=?,current=1 WHERE id=?', (json_text(document.model_dump()),existing['id']))
            return existing['id']
        supplier_id = None
        if document.supplier_name:
            if urlsplit(document.supplier_website).hostname != host:
                raise ValueError('Supplier identity needs its own website source; directory names remain leads')
            identity = hashlib.sha256(json_text([document.supplier_name.casefold(),host,profile.fixture]).encode()).hexdigest()
            row = connection.execute('SELECT id FROM index_suppliers WHERE identity_key=?',(identity,)).fetchone()
            supplier_id = row['id'] if row else new_id('index_supplier')
            if not row:
                connection.execute('INSERT INTO index_suppliers VALUES (?,?,?,?,?,?,?)',
                    (supplier_id,document.supplier_name,document.supplier_website,identity,'site_bound',int(profile.fixture),utc_now()))
        document_id = new_id('index_document')
        connection.execute('UPDATE index_documents SET current=0 WHERE source_id=? AND url=?',(profile.id,document.url))
        connection.execute('INSERT INTO index_documents VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (document_id,profile.id,profile.version,supplier_id,document.url,digest,json_text(document.model_dump()),
             int(document.archived),int(profile.fixture),1,utc_now()))
        for fact in document.facts:
            connection.execute('INSERT INTO index_facts VALUES (?,?,?,?)',
                (new_id('index_fact'),document_id,supplier_id,json_text(fact.model_dump())))
        connection.executemany('INSERT INTO index_passages(document_id,supplier_id,locator,text) VALUES (?,?,?,?)',
            [(document_id,supplier_id,str(offset),text) for offset,text in passages(document.text)])
        return document_id

    def search(self, query, *, category, area, language='en', fixture=False, limit=8):
        terms = list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
        if not terms: return []
        match = ' OR '.join('"'+word+'"' for word in terms)
        with self.database.read_snapshot() as connection:
            rows = connection.execute('''WITH ranked AS MATERIALIZED (SELECT d.*,p.locator,p.text AS passage,bm25(index_passages) AS rank,
                s.profile_json FROM index_passages p JOIN index_documents d ON d.id=p.document_id
                JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version
                WHERE index_passages MATCH ? AND d.current=1 AND d.fixture=? AND s.active=1
                AND json_extract(s.profile_json,'$.permission')='permitted'
                AND json_extract(s.profile_json,'$.category')=?
                AND lower(json_extract(s.profile_json,'$.area'))=lower(?)
                AND json_extract(s.profile_json,'$.language')=?
                ), distinct_documents AS (
                    SELECT *, row_number() OVER (PARTITION BY id ORDER BY rank,locator) AS document_row FROM ranked
                ) SELECT * FROM distinct_documents WHERE document_row=1 ORDER BY rank,id,locator LIMIT ?''',
                (match,int(fixture),category,area,language,min(100,max(1,limit)))).fetchall()
            hits, seen = [],set()
            for row in rows:
                if row['id'] in seen: continue
                seen.add(row['id'])
                doc=read_json(row['document_json']); profile=read_json(row['profile_json'])
                checked=doc.get('checked_at')
                age=(datetime.now(UTC)-datetime.fromisoformat(checked).replace(tzinfo=datetime.fromisoformat(checked).tzinfo or UTC)).total_seconds()/86400 if checked else None
                hits.append({**doc,'id':row['id'],'supplier_id':row['supplier_id'], 'passage':row['passage'],'locator':row['locator'],
                    'source_id':row['source_id'],'source_version':row['source_version'],'content_hash':row['content_hash'],
                    'route':profile['kind'],'fixture':bool(row['fixture']),
                    'freshness':'historical' if doc['archived'] else 'current_for_purpose' if age is not None and age <= profile['max_age_days'] else 'needs_refresh',
                    'usage':'lead_only','rank':row['rank']})
                if len(hits)>=limit: break
        return hits

    def document_current(self, document_id, content_hash, *, require_current_check=False):
        row=self.database.fetch_one('''SELECT d.current,d.content_hash,d.document_json,s.active,s.profile_json FROM index_documents d
            JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.id=?''',(document_id,))
        current=bool(row and row['current'] and row['active'] and row['content_hash']==content_hash and read_json(row['profile_json'])['permission']=='permitted')
        if not current or not require_current_check:return current
        document=read_json(row['document_json']);profile=read_json(row['profile_json'])
        if document.get('archived') or not document.get('checked_at'):return False
        try:
            checked=datetime.fromisoformat(document['checked_at'])
            age=(datetime.now(UTC)-checked.replace(tzinfo=checked.tzinfo or UTC)).total_seconds()
            return 0<=age<=profile['max_age_days']*86400
        except (ValueError,TypeError):return False

    def rebuild(self):
        with self.database.transaction() as connection:
            connection.execute('DELETE FROM index_passages')
            for row in connection.execute('SELECT id,supplier_id,document_json FROM index_documents'):
                document=read_json(row['document_json'])
                connection.executemany('INSERT INTO index_passages(document_id,supplier_id,locator,text) VALUES (?,?,?,?)',
                    [(row['id'],row['supplier_id'],str(offset),text) for offset,text in passages(document['text'])])
            connection.execute("INSERT INTO index_passages(index_passages) VALUES ('integrity-check')")

    def snapshot(self):
        config_id,config=self.configuration()
        return {'config_id':config_id,'configuration':config.model_dump(mode='json'),
            'coverage':{'category':config.category,'purchase':config.purchase,'area':config.area,'language':config.language,'validated_live':False,
                        'limitation':'Pilot scope only. Live coverage and quality require independent review.'},
            'profiles':[read_json(row['profile_json']) for row in self.database.fetch_all('SELECT profile_json FROM index_sources WHERE active=1')],
            'documents':self.database.fetch_one("SELECT count(*) AS count FROM index_documents d JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.current=1 AND d.fixture=0 AND s.active=1 AND json_extract(s.profile_json,'$.permission')='permitted'")['count'],
            'fixture_documents':self.database.fetch_one("SELECT count(*) AS count FROM index_documents d JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.current=1 AND d.fixture=1 AND s.active=1 AND json_extract(s.profile_json,'$.permission')='permitted'")['count'],
            'jobs':[{**dict(row),'usage':read_json(row['usage_json']),'input':read_json(row['input_json'])} for row in self.database.fetch_all('SELECT id,source_id,status,reason,usage_json,input_json,created_at,updated_at FROM index_jobs ORDER BY rowid DESC LIMIT 20')]}
