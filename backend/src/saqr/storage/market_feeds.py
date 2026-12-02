"""Buyer review of captured public feed records, with a retained full-source chain."""
from datetime import UTC, datetime, timedelta
import hashlib
from pathlib import Path
from time import monotonic

from saqr.contracts.market_feed import AttachFeedRecord
from saqr.contracts.supplier_index import PublicDocument
from saqr.controls.access import AccessService
from saqr.controls.operations import RuntimeControl
from saqr.domain.validity import expired
from saqr.integrations.search.market_feed import EXTRACTOR, JSON_MEDIA, CSV_MEDIA, parse_feed
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.working_brief import BriefConflict

MAX_FEEDS = 500
MAX_CAPTURE_BYTES = 4 * 350000 + 32768
MAX_INSPECTED_BYTES = 64 * 1024 * 1024
NOTICE = ('Captured external benchmark records, not supplier qualification, an accepted offer or a purchase. '
          'Review the complete captured feed and the selected self-contained record. Unknown facts stay unknown.')


def load_feed(database, ident, case, *, cache=None):
    """Current profile/scope/receipt gates precede source bodies and parsed caches."""
    index = SupplierIndex(database)
    row = database.fetch_one('SELECT id,source_id,source_version,content_hash,current,fixture,length(CAST(document_json AS BLOB)) AS source_bytes FROM index_documents WHERE id=?', (ident,))
    if not row:
        raise KeyError('Captured feed was not found')
    profile = index.profile(row['source_id'], version=row['source_version'])
    if (not profile.market_feed or not row['current']
            or bool(row['fixture']) != (case['data_label'] == 'development_fixture')
            or (profile.category, profile.area, profile.language) != (case['category'], case['jurisdiction'], case['language'])):
        raise PermissionError('Feed is outside the current case/source scope')
    if row['source_bytes'] > MAX_CAPTURE_BYTES:
        raise ValueError('The complete captured feed exceeds its inspection bound')
    if cache is not None:
        counted = cache.setdefault('counted_sources', set())
        source_key = (ident, row['content_hash'], json_digest(profile.model_dump()))
        if source_key not in counted:
            total = cache.get('inspected_source_bytes', 0) + row['source_bytes']
            if total > MAX_INSPECTED_BYTES:
                raise ValueError('Complete feed sources exceed the 64 MiB request inspection bound')
            cache['inspected_source_bytes'] = total
            counted.add(source_key)
    if not index.document_current(ident, row['content_hash'], require_current_check=True):
        raise ValueError('The feed source is changed, stale, withdrawn or not currently checked')
    captured = database.fetch_one('SELECT document_json FROM index_documents WHERE id=?', (ident,))
    document = PublicDocument.model_validate(read_json(captured['document_json']))
    checked = datetime.fromisoformat(document.checked_at)
    if checked.utcoffset() is None:
        raise ValueError('A current feed check needs an explicit timezone')
    receipt = database.fetch_one("""SELECT j.id,j.updated_at FROM index_jobs j JOIN index_urls u ON u.job_id=j.id
        WHERE j.source_id=? AND j.source_version=? AND j.status='completed' AND u.status='inspected'
        AND EXISTS(SELECT 1 FROM json_each(u.result_json,'$.published_ids') WHERE value=?)
        ORDER BY j.updated_at DESC LIMIT 1""", (profile.id, profile.version, ident))
    if not receipt or datetime.fromisoformat(receipt['updated_at']) < checked:
        raise ValueError('A complete admitted collection receipt must bind this exact current feed check')
    digest = json_digest([document.text, document.original_text, document.archived, document.family,
        document.extractor, document.supplier_name, document.supplier_website, [f.model_dump() for f in document.facts]])
    if (digest != row['content_hash'] or document.extractor != EXTRACTOR or document.archived
            or document.url != profile.seed_urls[0]):
        raise ValueError('Captured feed failed its native source identity check')
    key = (ident, digest, json_digest(profile.model_dump()), receipt['id'])
    parsed = cache.get(key) if cache is not None else None
    if parsed is None:
        parsed = parse_feed(document.original_text, profile.market_feed)
        if cache is not None:
            cache[key] = parsed
    meta = document.discovery.get('market_feed', {})
    if (document.text != parsed['text'] or meta.get('schema') != EXTRACTOR
            or meta.get('format') != parsed['format'] or meta.get('record_count') != len(parsed['records'])
            or meta.get('raw_sha256') != hashlib.sha256(document.original_text.encode()).hexdigest()):
        raise ValueError('The complete feed and its normalized source representation disagree')
    return {'id':ident, 'content_hash':digest, 'profile':profile, 'document':document,
            'parsed':parsed, 'receipt_id':receipt['id'],
            'current_until':checked + timedelta(days=profile.max_age_days)}


def feed_document_context(repository, document_id, *, cache=None):
    """Recheck external origins of a native record before every pricing reuse."""
    if not repository.database.fetch_one("SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_feed_sources'"):
        return None  # Read-only predecessor schemas cannot contain this successor source chain.
    link = repository.database.fetch_one('SELECT * FROM market_feed_sources WHERE document_id=?', (document_id,))
    if not link:
        return None
    case = repository.require_case(link['case_id'])
    feed = load_feed(repository.database, link['index_document_id'], case, cache=cache)
    item = next((r for r in feed['parsed']['records'] if r['record']['record_id'] == link['record_id']), None)
    if (not item or feed['content_hash'] != link['index_content_hash']
            or feed['profile'].id != link['source_id'] or feed['profile'].version != link['source_version']
            or json_digest(item['record']) != link['record_digest']
            or hashlib.sha256(item['raw'].encode()).hexdigest() != link['raw_record_sha256']
            or expired(link['reviewed_until'])):
        raise ValueError('The reviewed feed record changed or its review expired')
    document = repository.database.fetch_one('SELECT sha256 FROM documents WHERE id=? AND case_id=?', (document_id, link['case_id']))
    if not document or document['sha256'] != link['raw_record_sha256']:
        raise ValueError('The retained native record differs from its complete captured feed')
    return {'seal':json_digest({'link':link, 'feed':feed['content_hash'],
                        'profile':feed['profile'].model_dump(), 'receipt':feed['receipt_id']}),
            'record':item['record'],
            'stage_excerpt':'/'+feed['profile'].market_feed.fields.get('record_type','record_type')+': '+item['record']['record_type']}


def guard_feed_document(repository, document_id, *, cache=None):
    context = feed_document_context(repository, document_id, cache=cache)
    return context['seal'] if context else None


def record_terms(record):
    terms = {key:record[key] for key in ('tax_basis','delivery','payment','scope','timing')}
    if record['additional_terms'] is None:
        terms['additional_terms'] = None
    else:
        terms.update(record['additional_terms'])
    if record.get('source_note') is not None:
        terms['source_note'] = record['source_note']
    return terms


class MarketFeeds:
    def __init__(self, repository, actor, documents):
        self.repo, self.db, self.actor = repository, repository.database, actor
        self.documents = Path(documents)
        self.cache = {}
        self.deadline = monotonic() + 5

    def _authorize(self, case_id, *, write=False):
        principal = AccessService(self.db).get_principal(self.actor)
        if not AccessService(self.db).permits(principal, 'case:control' if write else 'case:view', case_id)[0]:
            raise PermissionError('Current native case permission is required for external benchmark review')
        if monotonic() > self.deadline:
            raise ValueError('The bounded feed inspection window ended; no result was published')
        return self.repo.require_case(case_id)

    def listing(self, case_id):
        case = self._authorize(case_id)
        rows = self.db.fetch_all("""SELECT d.id,d.content_hash,d.source_id,d.source_version,
                json_extract(d.document_json,'$.title') AS title,json_extract(d.document_json,'$.checked_at') AS checked_at,
                json_extract(d.document_json,'$.discovery.market_feed.record_count') AS record_count
            FROM index_documents d JOIN index_sources s ON s.id=d.source_id AND s.version=d.source_version
            WHERE d.current=1 AND s.active=1 AND json_extract(s.profile_json,'$.permission')='permitted'
            AND json_type(s.profile_json,'$.market_feed')='object' AND d.fixture=?
            AND json_extract(s.profile_json,'$.category')=? AND json_extract(s.profile_json,'$.area')=?
            AND json_extract(s.profile_json,'$.language')=? ORDER BY d.id LIMIT ?""",
            (int(case['data_label']=='development_fixture'),case['category'],case['jurisdiction'],case['language'],MAX_FEEDS+1))
        if len(rows) > MAX_FEEDS:
            raise ValueError('Permitted feed inventory exceeds the 500-feed inspection bound')
        index = SupplierIndex(self.db)
        result = [dict(row) for row in rows if index.document_current(row['id'], row['content_hash'], require_current_check=True)]
        self._authorize(case_id)
        if any(not index.document_current(row['id'], row['content_hash'], require_current_check=True) for row in result):
            raise BriefConflict('Feed access or freshness changed before inventory publication')
        return {'feeds':result, 'notice':NOTICE}

    def preview(self, case_id, document_id):
        case = self._authorize(case_id)
        feed = load_feed(self.db, document_id, case, cache=self.cache)
        result = {'id':feed['id'], 'content_hash':feed['content_hash'], 'source_id':feed['profile'].id,
            'source_version':feed['profile'].version, 'source_url':feed['document'].url,
            'checked_at':feed['document'].checked_at, 'current_until':feed['current_until'].isoformat(),
            'collection_receipt':feed['receipt_id'], 'text':feed['parsed']['text'],
            'records':[{'record':r['record'], 'text':r['text']} for r in feed['parsed']['records']], 'notice':NOTICE}
        current = load_feed(self.db, document_id, self._authorize(case_id), cache=self.cache)
        if current['content_hash'] != feed['content_hash'] or current['profile'].model_dump() != feed['profile'].model_dump():
            raise BriefConflict('Feed changed before review publication')
        return result

    def attach(self, case_id, payload):
        body = AttachFeedRecord.model_validate(payload).model_dump(mode='json')
        case = self._authorize(case_id, write=True)
        digest = json_digest(body)
        previous = self.db.fetch_one('SELECT * FROM market_feed_sources WHERE case_id=? AND reviewed_by=? AND request_key=?',
                                     (case_id,self.actor,body['request_key']))
        if previous:
            if previous['input_digest'] != digest:
                raise BriefConflict('This feed-review key belongs to different retained inputs')
            guard_feed_document(self.repo, previous['document_id'], cache=self.cache)
            return self._result(case_id, previous)
        feed = load_feed(self.db, body['index_document_id'], case, cache=self.cache)
        if body['expected_content_hash'] != feed['content_hash']:
            raise BriefConflict('The captured feed changed; inspect it again')
        item = next((r for r in feed['parsed']['records'] if r['record']['record_id'] == body['record_id']), None)
        if not item:
            raise ValueError('The exact reviewed source record ID was not found')
        if len(item['text']) > 15000:
            raise ValueError('The complete record exceeds the existing 15,000-character documentary review bound')
        supplier = self.repo.require_supplier(case_id, body['supplier_id'])
        record = item['record']
        if supplier['name'] != record['supplier_name'] or record['supplier_website'] and supplier['website'] != record['supplier_website']:
            raise ValueError('Confirm the exact native supplier name/website; feed labels never create identity authority')
        until = datetime.fromisoformat(body['reviewed_until'].replace('Z','+00:00'))
        if until <= datetime.now(UTC) or until > feed['current_until']:
            raise ValueError('The explicit source review must expire within the current feed-check window')
        runtime = RuntimeControl(self.db)
        operation = runtime.acquire(self.repo, kind='source', case_id=case_id, actor=self.actor,
                                    key='feed-review:'+body['request_key'], units=0)
        path, published, complete = None, False, False
        try:
            document_id = new_id('document')
            directory = self.documents/case_id
            directory.mkdir(parents=True, exist_ok=True, mode=0o700)
            if directory.is_symlink() or not directory.resolve().is_relative_to(self.documents.resolve()):
                raise ValueError('Feed records need the private native document directory')
            suffix, media = ('.json', JSON_MEDIA) if feed['parsed']['format']=='json' else ('.csv', CSV_MEDIA)
            filename = document_id+'-selected-feed-record'+suffix
            path = directory/filename
            raw = item['raw'].encode()
            with path.open('xb') as stream:
                path.chmod(0o600)
                stream.write(raw)
            raw_hash = hashlib.sha256(raw).hexdigest()
            runtime.guard(self.repo, operation, publication=True)
            with self.db.transaction() as con, self.db.bind_reads(con):
                self._authorize(case_id, write=True)
                current = load_feed(self.db, feed['id'], self.repo.require_case(case_id), cache=self.cache)
                if current['content_hash'] != feed['content_hash']:
                    raise BriefConflict('Feed changed during native source retention')
                self.repo.require_result_publication(case_id, con)
                old = con.execute('SELECT * FROM market_feed_sources WHERE case_id=? AND reviewed_by=? AND request_key=?',
                                  (case_id,self.actor,body['request_key'])).fetchone()
                if old:
                    raise BriefConflict('This feed-review key was already used; inspect its retained result')
                con.execute('''INSERT INTO documents(id,case_id,filename,media_type,storage_path,sha256,extracted_text,
                    extraction_status,created_at,pages_json,agent,supplier_id,role_contract_version,capability)
                    VALUES (?,?,?,?,?,?,?,'extracted',?,?,?, ?,2,'comparison')''',
                    (document_id,case_id,'Selected feed record '+record['record_id']+suffix,media,str(path),raw_hash,
                     item['text'],utc_now(),json_text([{'page':1,'text':item['text']}]),'commercial_intelligence',body['supplier_id']))
                evidence_id = self.repo._add_evidence(con, case_id, dict(supplier_id=body['supplier_id'],
                    document_id=document_id,claim_key='external-benchmark:'+record['record_id'],claim_type='commercial_terms',
                    value={'feed_record_id':record['record_id'],'collection_receipt':feed['receipt_id']},
                    evidence_status='supported',source_uri=feed['document'].url,
                    source_label='Buyer-reviewed external benchmark record; full captured feed retained',
                    passage=item['text'],page=1,observed_at=record['source_date'],valid_until=record['valid_until'],confidentiality='case'))
                con.execute('INSERT INTO market_feed_sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (document_id,case_id,evidence_id,feed['id'],feed['profile'].id,feed['profile'].version,
                     feed['content_hash'],record['record_id'],json_digest(record),raw_hash,self.actor,
                     body['reviewed_until'],body['request_key'],digest,utc_now()))
                guard_feed_document(self.repo, document_id, cache=self.cache)
                self._authorize(case_id, write=True)
                self.repo._audit(con,case_id,self.actor,'market_feed_record_reviewed',
                    {'document_id':document_id,'evidence_id':evidence_id,'index_document_id':feed['id'],
                     'record_id':record['record_id'],'content_hash':feed['content_hash']})
            published = True
            link = self.db.fetch_one('SELECT * FROM market_feed_sources WHERE document_id=?', (document_id,))
            result = self._result(case_id, link)
            complete = True
            return result
        finally:
            if path is not None and not published:
                # An interruption immediately after commit must not remove an
                # original that a durable native source already references.
                try:
                    retained = self.db.fetch_one('SELECT id FROM documents WHERE storage_path=?', (str(path),))
                except Exception:
                    retained = True
                if not retained:
                    path.unlink(missing_ok=True)
            runtime.finish(operation, state='completed' if complete else 'failed', units=0)

    def _result(self, case_id, link):
        from saqr.storage.pricing import PricingHistory
        self._authorize(case_id)
        seal = guard_feed_document(self.repo, link['document_id'], cache=self.cache)
        feed = load_feed(self.db, link['index_document_id'], self.repo.require_case(case_id), cache=self.cache)
        item = next(r for r in feed['parsed']['records'] if r['record']['record_id']==link['record_id'])
        source = PricingHistory(self.repo,self.actor).source(case_id,link['evidence_id'])
        self._authorize(case_id)
        if guard_feed_document(self.repo, link['document_id'], cache=self.cache) != seal:
            raise BriefConflict('Feed source changed before review result publication')
        return {'document_id':link['document_id'],'evidence_id':link['evidence_id'],'record':item['record'],
                'stage_excerpt':'/'+feed['profile'].market_feed.fields.get('record_type','record_type')+': '+item['record']['record_type'],
                'source':source,'reviewed_until':link['reviewed_until'],'financial_use_authorized':False,'notice':NOTICE}
