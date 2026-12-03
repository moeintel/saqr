"""Canonical public evidence and a rebuildable SQLite keyword index."""
from datetime import UTC, datetime
import re
from pathlib import Path
from urllib.parse import urlsplit
from saqr.contracts.supplier_index import (
    LARGE_SUPPLIER_PAGE_BYTES, PUBLIC_DOCUMENT_BYTES, IndexControl, PublicDocument, SourceProfile,
)
from saqr.storage.database import json_digest, json_text, read_json, utc_now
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
        return (row['id'] if row else ''), IndexControl.model_validate(config.get('integrations', {}).get('supplier_index', {}),context={'historical_read':True})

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

    @staticmethod
    def admission_version(profile, recipe):
        return json_digest([profile.id,profile.version,recipe.version,recipe.public_site_rule,
            recipe.public_site_basis,recipe.deny_hosts])

    def public_admission(self, url, *, source_id=None, source_version=None, fixture=False, connection=None):
        """Recheck automatic-source permission for both collection and case reuse."""
        _,config=self.configuration(connection)
        query="SELECT profile_json FROM index_sources WHERE active=1 AND json_extract(profile_json,'$.kind')='automatic_wider_web' AND json_extract(profile_json,'$.fixture')=?"
        rows=connection.execute(query,(int(fixture),)).fetchall() if connection else self.database.fetch_all(query,(int(fixture),))
        automatic=next((SourceProfile.model_validate(read_json(r['profile_json'])) for r in rows
            if read_json(r['profile_json']).get('permission')=='permitted' and all(read_json(r['profile_json'])[k]==getattr(config,k) for k in ('category','area','language'))),None)
        bound=self.profile(source_id,connection,version=source_version) if source_id else None
        if automatic is None:return None
        profile=bound or automatic
        if profile.fixture!=fixture:raise ValueError('Public source data class changed')
        host=urlsplit(url).hostname.encode('idna').decode('ascii');recipe=config.automatic_discovery
        if any(host==deny or host.endswith('.'+deny) for deny in recipe.deny_hosts):
            raise ValueError('Public source denied by current automatic-source rule')
        named=profile.named_hosts
        if host not in named and (recipe.public_site_rule!='public_sites_with_exceptions' or not recipe.public_site_basis.strip()):
            raise ValueError('Public source needs a current access decision')
        return {'source_profile_id':profile.id,'source_profile_version':profile.version,
            'admission_version':self.admission_version(profile,recipe)}

    def admission_current(self, document, profile, *, connection=None):
        binding=(document.get('discovery') or {}).get('admission_version')
        if profile.get('case_discovered'):
            from saqr.workflows.case_web_sources import admission_version, allowed_page, supplier_page_url
            _, config = self.configuration(connection)
            source = SourceProfile.model_validate(profile)
            chain = (document.get('discovery') or {}).get('page_redirect_chain', ())
            return bool(binding and supplier_page_url(source, document['url'], chain)
                        and all(allowed_page(config, url) for url in (chain or [document['url']]))
                        and binding == admission_version(config, source))
        if not binding:return True
        try:
            current=self.public_admission(document['url'],source_id=profile['id'],source_version=profile['version'],
                fixture=profile['fixture'],connection=connection)
            return bool(current and current['admission_version']==binding)
        except ValueError:return False

    def publish(self, source_id, document, *, connection=None, source_version=None, reviewed_case_page=False):
        document = PublicDocument.model_validate(document)
        if connection is None:
            with self.database.transaction() as owned:
                return self.publish(source_id,document,connection=owned,source_version=source_version,
                                    reviewed_case_page=reviewed_case_page)
        self.require_storage(connection, 131072 + len(json_text(document.model_dump()).encode()) * 8)
        profile = self.profile(source_id,connection,version=source_version)
        if len(document.original_text) > PUBLIC_DOCUMENT_BYTES:
            _, config = self.configuration(connection)
            from saqr.workflows.case_web_sources import eligible_supplier_page, supplier_page_url
            named_sources = config.direct_case_pages.source_ids if config.direct_case_pages else ()
            if (len(document.original_text.encode()) > LARGE_SUPPLIER_PAGE_BYTES
                    or not reviewed_case_page or not eligible_supplier_page(config, profile)
                    or not (source_id in named_sources or config.case_zero_cost_pages)
                    or document.archived or not supplier_page_url(
                        profile, document.url, document.discovery.get('page_redirect_chain', ()))):
                raise ValueError('Original page exceeds its source allowance')
        now = datetime.now(UTC)
        for value in [document.captured_at,document.checked_at]:
            if value and datetime.fromisoformat(value).replace(tzinfo=datetime.fromisoformat(value).tzinfo or UTC) > now:
                raise ValueError('Source dates cannot be in the future')
        host = urlsplit(document.url).hostname.encode('idna').decode('ascii').lower()
        trusted_hosts = profile.named_hosts
        if document.family in {'issuer','manufacturer','register','association'} and (document.family != profile.family or host not in trusted_hosts):
            raise ValueError('Source authority must match the reviewed source profile and host')
        digest = json_digest([document.text,document.original_text,document.archived,document.family,document.extractor,document.supplier_name,document.supplier_website,[f.model_dump() for f in document.facts]])
        existing = connection.execute('SELECT id FROM index_documents WHERE source_id=? AND source_version=? AND url=? AND content_hash=?',
            (profile.id,profile.version,document.url,digest)).fetchone()
        if existing:
            connection.execute('UPDATE index_documents SET current=0 WHERE source_id=? AND url=? AND archived=?',(profile.id,document.url,int(document.archived)))
            previous=read_json(connection.execute('SELECT document_json FROM index_documents WHERE id=?',(existing['id'],)).fetchone()[0])
            document.captured_at=previous['captured_at']
            # A repeat check can update access time, never the content's effective date.
            connection.execute('UPDATE index_documents SET document_json=?,current=1 WHERE id=?', (json_text(document.model_dump()),existing['id']))
            return existing['id']
        supplier_id = None
        if document.supplier_name:
            if urlsplit(document.supplier_website).hostname.encode('idna').decode('ascii').lower() != host:
                raise ValueError('Supplier identity needs its own website source; directory names remain leads')
            identity = json_digest([document.supplier_name.casefold(),host,profile.fixture])
            row = connection.execute('SELECT id FROM index_suppliers WHERE identity_key=?',(identity,)).fetchone()
            supplier_id = row['id'] if row else new_id('index_supplier')
            if not row:
                connection.execute('INSERT INTO index_suppliers VALUES (?,?,?,?,?,?,?)',
                    (supplier_id,document.supplier_name,document.supplier_website,identity,'site_bound',int(profile.fixture),utc_now()))
        document_id = new_id('index_document')
        connection.execute('UPDATE index_documents SET current=0 WHERE source_id=? AND url=? AND archived=?',(profile.id,document.url,int(document.archived)))
        connection.execute('INSERT INTO index_documents VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (document_id,profile.id,profile.version,supplier_id,document.url,digest,json_text(document.model_dump()),
             int(document.archived),int(profile.fixture),1,utc_now()))
        for fact in document.facts:
            connection.execute('INSERT INTO index_facts VALUES (?,?,?,?)',
                (new_id('index_fact'),document_id,supplier_id,json_text(fact.model_dump())))
        connection.executemany('INSERT INTO index_passages(document_id,supplier_id,locator,text) VALUES (?,?,?,?)',
            [(document_id,supplier_id,str(offset),text) for offset,text in passages(document.text)])
        return document_id

    def search(self, query, *, category, area, language='en', fixture=False, limit=8, ids=None, require_all=False):
        terms = list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
        if not terms: return []
        joiner = ' AND ' if require_all else ' OR '
        match = joiner.join('"'+word+'"' for word in terms)
        restriction = ' AND d.id IN (SELECT value FROM json_each(?))' if ids is not None else ''
        with self.database.read_snapshot() as connection:
            rows = connection.execute('''WITH ranked AS MATERIALIZED (SELECT d.*,p.locator,p.text AS passage,bm25(index_passages) AS rank,
                s.profile_json FROM index_passages p JOIN index_documents d ON d.id=p.document_id
                JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version
                WHERE index_passages MATCH ? AND d.current=1 AND d.fixture=? AND s.active=1
                AND json_extract(s.profile_json,'$.permission')='permitted'
                AND json_extract(s.profile_json,'$.category')=?
                AND lower(json_extract(s.profile_json,'$.area'))=lower(?)
                AND json_extract(s.profile_json,'$.language')=?''' + restriction + '''
                ), distinct_documents AS (
                    SELECT *, row_number() OVER (PARTITION BY id ORDER BY rank,locator) AS document_row FROM ranked
                ) SELECT * FROM distinct_documents WHERE document_row=1 ORDER BY rank,id,locator LIMIT ?''',
                (match,int(fixture),category,area,language,*([json_text(ids)] if ids is not None else []),min(100,max(1,limit)))).fetchall()
            hits, seen = [],set()
            for row in rows:
                if row['id'] in seen: continue
                seen.add(row['id'])
                doc=read_json(row['document_json']); profile=read_json(row['profile_json'])
                admitted = self.admission_current(doc, profile, connection=connection)
                if profile.get('case_discovered') and not admitted:
                    continue
                checked = doc.get('checked_at') if admitted else None
                age=(datetime.now(UTC)-datetime.fromisoformat(checked).replace(tzinfo=datetime.fromisoformat(checked).tzinfo or UTC)).total_seconds()/86400 if checked else None
                hits.append({**doc,'id':row['id'],'supplier_id':row['supplier_id'], 'passage':row['passage'],'locator':row['locator'],
                    'source_id':row['source_id'],'source_version':row['source_version'],'content_hash':row['content_hash'],
                    'route':profile['kind'],'fixture':bool(row['fixture']),
                    'freshness':'historical' if doc['archived'] else 'current_for_purpose' if age is not None and 0<=age<=profile['max_age_days'] else 'needs_refresh',
                    'usage':'lead_only','rank':row['rank']})
                if len(hits)>=limit: break
        return hits

    def document_current(self, document_id, content_hash, *, require_current_check=False):
        row=self.database.fetch_one('''SELECT d.current,d.content_hash,d.document_json,s.active,s.profile_json FROM index_documents d
            JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.id=?''',(document_id,))
        current=bool(row and row['current'] and row['active'] and row['content_hash']==content_hash and read_json(row['profile_json'])['permission']=='permitted')
        if not current or not require_current_check:return current
        document=read_json(row['document_json']);profile=read_json(row['profile_json'])
        if document.get('archived') or not document.get('checked_at') or not self.admission_current(document,profile):return False
        try:
            checked=datetime.fromisoformat(document['checked_at'])
            age=(datetime.now(UTC)-checked.replace(tzinfo=checked.tzinfo or UTC)).total_seconds()
            return 0<=age<=profile['max_age_days']*86400
        except (ValueError,TypeError):return False

    def inventory(self,*,category,area,language='en',fixture=False,ids=None):
        """Same admitted source universe as BM25, independently of matching words."""
        from saqr.model_service.embeddings import EncoderUnavailable
        with self.database.read_snapshot() as connection:
            restriction=' AND d.id IN ('+','.join('?' for _ in ids)+')' if ids else ''
            if ids==[]:return []
            rows=connection.execute('''SELECT d.*,s.profile_json FROM index_documents d
                JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version
                WHERE d.current=1 AND d.fixture=? AND s.active=1
                AND json_extract(s.profile_json,'$.permission')='permitted'
                AND json_extract(s.profile_json,'$.category')=?
                AND lower(json_extract(s.profile_json,'$.area'))=lower(?)
                AND json_extract(s.profile_json,'$.language')=?'''+restriction+' ORDER BY d.id LIMIT 5001',
                (int(fixture),category,area,language,*(ids or [])))
            result=[];size=0
            for row in rows:
                doc=read_json(row['document_json']);profile=read_json(row['profile_json'])
                if not self.admission_current(doc, profile, connection=connection):
                    if profile.get('case_discovered'):
                        continue
                    raise ValueError('Public source admission changed; review a new investigation before vector reuse')
                size+=len(doc['text'].encode())
                if len(result)>=5000 or size>67108864:raise EncoderUnavailable('Permitted public inventory exceeds finite vector input allowance')
                checked=doc.get('checked_at') if self.admission_current(doc,profile) else None
                age=(datetime.now(UTC)-datetime.fromisoformat(checked).replace(tzinfo=datetime.fromisoformat(checked).tzinfo or UTC)).total_seconds()/86400 if checked else None
                result.append({**doc,'id':row['id'],'supplier_id':row['supplier_id'],'passage':doc['text'][:2200],'locator':'0',
                    'source_id':row['source_id'],'source_version':row['source_version'],'content_hash':row['content_hash'],
                    'route':profile['kind'],'fixture':bool(row['fixture']),
                    'freshness':'historical' if doc['archived'] else 'current_for_purpose' if age is not None and 0<=age<=profile['max_age_days'] else 'needs_refresh'})
            return result

    def rebuild(self):
        with self.database.transaction() as connection:
            connection.execute('DELETE FROM index_passages')
            for row in connection.execute('SELECT id,supplier_id,document_json FROM index_documents'):
                document=read_json(row['document_json'])
                connection.executemany('INSERT INTO index_passages(document_id,supplier_id,locator,text) VALUES (?,?,?,?)',
                    [(row['id'],row['supplier_id'],str(offset),text) for offset,text in passages(document['text'])])
            connection.execute("INSERT INTO index_passages(index_passages) VALUES ('integrity-check')")

    def snapshot(self):
        from saqr.contracts.market_feed import MAX_FEED_REQUESTS, MAX_FEED_JOB_BYTES, MAX_FEED_JOB_SECONDS
        config_id,config=self.configuration()
        return {'config_id':config_id,'configuration':config.model_dump(mode='json'),
            'market_feed_limits':{'max_requests':MAX_FEED_REQUESTS,'max_bytes':MAX_FEED_JOB_BYTES,'seconds':MAX_FEED_JOB_SECONDS},
            'coverage':{'category':config.category,'purchase':config.purchase,'area':config.area,'language':config.language,'validated_live':False,
                        'limitation':'Pilot scope only. Archive selection is sampled; company service area, live coverage and quality require independent review.'},
            'profiles':[read_json(row['profile_json']) for row in self.database.fetch_all('SELECT profile_json FROM index_sources WHERE active=1')],
            'documents':self.database.fetch_one("SELECT count(*) AS count FROM index_documents d JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.current=1 AND d.fixture=0 AND s.active=1 AND json_extract(s.profile_json,'$.permission')='permitted'")['count'],
            'fixture_documents':self.database.fetch_one("SELECT count(*) AS count FROM index_documents d JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version WHERE d.current=1 AND d.fixture=1 AND s.active=1 AND json_extract(s.profile_json,'$.permission')='permitted'")['count'],
            'jobs':[{**dict(row),'usage':read_json(row['usage_json']),'input':read_json(row['input_json']),'state':read_json(row['state_json'])} for row in self.database.fetch_all('SELECT id,source_id,status,reason,usage_json,input_json,state_json,created_at,updated_at FROM index_jobs ORDER BY rowid DESC LIMIT 20')]}
