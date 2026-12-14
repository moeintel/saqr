"""Finite collection jobs in the existing database; never sends mail or calls models."""
from datetime import UTC, datetime, timedelta
from contextlib import nullcontext
import hashlib
import gzip
import re
from decimal import Decimal
from saqr.controls.budget import (operating_amount,exact_sum,exact_difference,collection_charge,policy_binding,OperatingAccountingError)
from urllib.parse import urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from saqr.contracts.supplier_index import CollectionJob, DIRECT_SUPPLIER_PAGE_BYTES, LARGE_SUPPLIER_PAGE_BYTES, ROBOTS_PAGE_BYTES
from saqr.contracts.market_feed import MAX_FEED_REQUESTS, MAX_FEED_JOB_BYTES, MAX_FEED_JOB_SECONDS
from saqr.integrations.search.common_crawl import archive_url, records
from saqr.integrations.search.certificate_reader import MAX_CERTIFICATE_BYTES, REFERENCE, certificate_profile
from saqr.integrations.search.directory_reader import MAX_DIRECTORY_BYTES, directory_detail_profile, directory_profile
from saqr.integrations.search.public_web import public_url
from saqr.integrations.search.supplier_preview import CASE_IMAGE_BYTES, MAX_IMAGE_BYTES, product_images
from saqr.integrations.search.supplier_catalogue import (
    CATALOGUE_BYTES, allows_catalogue_page, catalogue_links, catalogue_pages, catalogue_requests,
)
from saqr.storage.database import json_digest, json_text,read_json,utc_now
from saqr.storage.repository import new_id
from saqr.workflows.case_web_sources import (
    admission_version, allowed_page, discovery_source_text, discovery_terms, eligible_supplier_page, supplier_page_url, zero_cost_case_pages,
)
from saqr.storage.supplier_index import SupplierIndex


def later(seconds): return (datetime.now(UTC)+timedelta(seconds=seconds)).isoformat()


class SupplierCollection:
    def __init__(self,database,*,reader=None,archive_fetch=None,collection_fetch=None):
        self.database=database;self.index=SupplierIndex(database)
        self.reader=reader;self.archive_fetch=archive_fetch;self.collection_fetch=collection_fetch

    def start(self,payload,*,actor,connection=None,case_window=None):
        if case_window is not None and connection is None:
            raise ValueError('Case collection must be admitted in the case transaction')
        job=CollectionJob.model_validate(payload)
        with (self.database.transaction() if connection is None else nullcontext(connection)) as connection:
            from saqr.controls.operations import RuntimeControl
            RuntimeControl(self.database).require_accepting(connection)
            config_id,config=self.index.configuration(connection)
            if config_id != job.expected_config_id: raise ValueError('Operating configuration changed; refresh before collection')
            profile=self.index.profile(job.source_id,connection)
            if profile.market_feed and (job.mode != 'source' or job.max_depth or job.max_domains != 1
                    or job.max_pages_per_domain != 1 or job.max_requests > MAX_FEED_REQUESTS or job.max_bytes > MAX_FEED_JOB_BYTES
                    or job.seconds > MAX_FEED_JOB_SECONDS or job.catalogue_term or job.archive_manifest):
                raise ValueError('A reviewed price feed needs one finite endpoint, at most three requests, 1 MiB and sixty seconds')
            if profile.fixture != job.fixture: raise ValueError('Fixture and recorded collection must remain separate')
            if job.archive_manifest and (not job.fixture or profile.kind!='wider_web_archive'):
                raise ValueError('Manual archive input is supported only by legacy offline fixtures')
            if not job.fixture and (not config.enabled or not config.collection or not config.live_approved): raise ValueError('Live collection is disabled')
            discovered_source = profile.case_discovered and allowed_page(config, profile.seed_urls[0])
            case_source = profile in config.case_online_sources or discovered_source
            if config.direct_case_pages and profile.id in config.direct_case_pages.source_ids:
                scope = config.direct_case_pages
                if (not case_window or not case_window.get('direct') or scope.actor_id != actor
                        or not case_window['id'].startswith(f'case-public:{scope.case_id}:')
                        or not allowed_page(config, profile.seed_urls[0])):
                    raise PermissionError('Direct supplier page is outside its reviewed case')
            if case_window is not None:
                if case_window.get('zero_cost_pages') and (
                    not zero_cost_case_pages(config, case_window) or not eligible_supplier_page(config, profile)
                ):
                    raise PermissionError('Zero-cost collection needs an eligible public supplier page')
                if (job.fixture or job.mode != 'source' or not config.case_online_collection
                        or not case_source):
                    raise PermissionError('Case collection requires a reviewed online source')
            elif profile.case_discovered or (not job.fixture and not config.window_permits(profile.id)):
                raise PermissionError('The current collection window does not authorize this source')
            if not job.fixture and profile.kind=='trusted_hub' and not profile.required_markers:raise ValueError('Live hub collection needs reviewed content markers to detect source changes')
            if profile.catalogue_paths or job.catalogue_term:
                if (not case_source or not profile.catalogue_paths or job.catalogue_term not in profile.terms
                        or job.mode != 'source' or job.max_depth != 1 or job.max_domains != 1
                        or job.max_pages_per_domain > catalogue_pages(profile) or job.max_requests > catalogue_requests(profile)
                        or job.max_bytes > CATALOGUE_BYTES or job.seconds > 45):
                    raise ValueError('Catalogue collection needs a reviewed topic and one bounded public site')
            elif case_source and (job.mode != 'source' or job.max_depth or job.max_domains != 1 or job.max_pages_per_domain != 1):
                raise ValueError('Online case collection is limited to the reviewed public page')
            if not case_source and (profile.category,profile.area,profile.language)!=(config.category,config.area,config.language):
                raise ValueError('Source is outside the active collection scope')
            existing=connection.execute('SELECT * FROM index_jobs WHERE request_key=?',(job.request_key,)).fetchone()
            if existing:
                if CollectionJob.model_validate(read_json(existing['input_json'])).model_dump()!=job.model_dump(): raise ValueError('Job key already belongs to different work')
                return self.job(existing['id'],connection)
            if not job.fixture:config.require_operating_prices()
            if profile.kind=='wider_web_archive' and not job.fixture:
                raise ValueError('Live archive discovery is automatic; manual archive lists are retired')
            if job.mode=='automatic_wider_web':
                if profile.kind!='automatic_wider_web':raise ValueError('Select an automatic wider-web source recipe')
                if not job.fixture and not config.automatic_discovery.enabled:raise ValueError('Automatic discovery is disabled')
                return self._start_automatic(connection,job,profile,config_id,config,actor)
            if profile.kind=='automatic_wider_web':raise ValueError('Automatic source requires automatic mode')
            urls=profile.seed_urls
            if profile.kind=='wider_web_archive':
                if not job.archive_manifest: raise ValueError('Archive collection requires a frozen input manifest')
                urls=[]
                for entry in job.archive_manifest:
                    if set(entry)-{'url','offset','length','sha256'}: raise ValueError('Unknown archive manifest fields')
                    urls.append(archive_url(entry['url']))
                    if 'offset' in entry and (not isinstance(entry['offset'],int) or entry['offset']<0 or not isinstance(entry.get('length'),int) or not 0<entry['length']<=job.max_bytes):
                        raise ValueError('Archive ranges must be explicit and bounded')
            if not urls: raise ValueError('Collection needs reviewed seed URLs')
            hosts=[urlsplit(url).hostname for url in urls]
            if len(set(hosts))>job.max_domains or any(hosts.count(host)>job.max_pages_per_domain for host in set(hosts)):
                raise ValueError('Reviewed seeds exceed the job domain or per-domain page allowance')
            self.index.require_storage(connection, 131072 + len(json_text(job.model_dump()).encode())*8 + len(urls)*16384)
            RuntimeControl(self.database).require_pending(actor,connection)
            ident=new_id('index_job'); now=utc_now()
            connection.execute('INSERT INTO index_jobs(id,request_key,source_id,source_version,config_id,budget_window,actor,status,input_json,usage_json,lease_token,lease_until,deadline,reason,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (ident,job.request_key,profile.id,profile.version,config_id,(case_window['id'] if case_window else config.budget_window or 'fixture'),actor,'queued',json_text(job.model_dump()),
                 json_text({'requests':0,'bytes':0,'published':0,'failures':0,'reserved_bytes':0,'elapsed_seconds':0,'cost_aed':'0','reserved_cost_aed':'0'}),None,None,later(job.seconds),'',now,now))
            pricing=policy_binding() if job.fixture else policy_binding(['0','0'] if case_window and (case_window.get('direct') or case_window.get('zero_cost_pages')) else [config.request_cost_aed,config.mib_cost_aed])
            connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text({'operating_policy':pricing}),ident))
            for offset,url in enumerate(urls):
                self._enqueue(connection,ident,url,'',0,job.archive_manifest[offset] if profile.kind=='wider_web_archive' else None)
            self.index.event(connection,'collection_requested',job.model_dump(),actor=actor,job_id=ident)
            return self.job(ident,connection)

    @staticmethod
    def _enqueue(connection,job_id,url,parent,depth,entry=None):
        url=public_url(url)
        connection.execute('INSERT OR IGNORE INTO index_urls(id,job_id,url,parent_url,depth,request_key,request_json) VALUES (?,?,?,?,?,?,?)',
            (new_id('index_url'),job_id,url,parent,depth,json_text(entry) if entry else url,json_text(entry or {})))

    def job(self,ident,connection=None):
        row=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone() if connection else self.database.fetch_one('SELECT * FROM index_jobs WHERE id=?',(ident,))
        if not row: raise KeyError('Collection job not found')
        row=dict(row)
        row['input']=read_json(row.pop('input_json'));row['usage']=read_json(row.pop('usage_json'))
        row['state']=read_json(row.pop('state_json'),{})
        row.pop('lease_token',None);row.pop('lease_until',None)
        return row

    def control(self,ident,action,*,actor,reason='',max_requests=None,max_bytes=None):
        if action not in {'pause','resume','stop','increase'}:raise ValueError('Unknown collection control')
        with self.database.transaction() as connection:
            row=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if not row:raise KeyError('Collection job not found')
            if row['status'] in {'completed','stopped'}:raise ValueError('Finished jobs cannot restart; a new reviewed job is required')
            self.index.require_storage(connection)
            usage=read_json(row['usage_json'])
            spec={**read_json(row['input_json']),**usage.get('limits',{})}
            from saqr.workflows.research_online import case_job_binding, settle_case_collection
            binding = case_job_binding(connection, ident) if row['request_key'].startswith('explore-online-') else None
            if binding and action != 'stop':
                raise ValueError('Case public-search jobs can only be stopped from collection settings')
            if action=='increase':
                if len(reason.strip())<10:raise ValueError('An allowance increase needs a specific reviewed reason')
                limits={'max_requests':max_requests or spec['max_requests'],'max_bytes':max_bytes or spec['max_bytes']}
                CollectionJob.model_validate({**spec,**limits})
                if any(limits[key]<spec[key] for key in limits) or limits=={key:spec[key] for key in limits}:
                    raise ValueError('Explicitly increase at least one limit; do not reduce a recorded allowance')
                usage['limits']=limits
                connection.execute('UPDATE index_jobs SET usage_json=?,reason=?,updated_at=? WHERE id=?',(json_text(usage),reason,utc_now(),ident))
                self.index.event(connection,'collection_allowance_increased',{'limits':limits,'reason':reason},actor=actor,job_id=ident)
                return self.job(ident,connection)
            if action=='resume':
                if row['lease_until'] and row['lease_until']>utc_now():raise ValueError('Wait for the current collection request before resuming')
                config_id,config=self.index.configuration(connection)
                if config_id!=row['config_id'] or (not read_json(row['input_json'])['fixture'] and not config.collection):raise ValueError('Collection configuration changed or disabled')
                if row['deadline']<=utc_now():raise ValueError('Job time allowance is exhausted; it cannot be reset')
                source=self.index.profile(row['source_id'],connection,version=row['source_version'])
                if source.kind=='wider_web_archive' and not read_json(row['input_json'])['fixture']:
                    raise ValueError('Live manual archive jobs are retired; start automatic discovery')
                # Explicit safe-GET retries stay bounded and keep all uncertain reservations.
                connection.execute("UPDATE index_urls SET status='queued' WHERE job_id=? AND status='failed' AND attempts<3 AND (json_extract(result_json,'$.error') LIKE '%Timeout%' OR json_extract(result_json,'$.error') LIKE '%Interrupted%' OR json_extract(result_json,'$.error') LIKE '%Connect%' OR json_extract(result_json,'$.error') LIKE '%503%' OR json_extract(result_json,'$.error') LIKE '%429%')",(ident,))
                if not connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND status='queued'",(ident,)).fetchone():
                    raise ValueError('No eligible queued work remains; inspect the recorded failures')
            connection.execute('UPDATE index_jobs SET status=?,reason=?,updated_at=? WHERE id=?',
                ('queued' if action=='resume' else 'paused' if action=='pause' else 'stopped',reason,utc_now(),ident))
            self.index.event(connection,'collection_'+action,{'reason':reason},actor=actor,job_id=ident)
            settle_case_collection(connection, binding)
        return self.job(ident)

    def step(self,ident):
        from saqr.controls.operations import RuntimeControl,AdmissionDenied
        row=self.database.fetch_one('SELECT status,input_json FROM index_jobs WHERE id=?',(ident,))
        if not row:raise KeyError('Collection job not found')
        if row['status'] not in {'queued','running'}:return self.job(ident)
        spec=read_json(row['input_json'])
        if spec.get('archive_manifest') and not spec.get('fixture'):
            # An obsolete job may have no current actor. Fence it before any
            # admission attempt, preserving all prior usage and source input.
            self.database.execute("UPDATE index_jobs SET status='partial',reason='Live manual archive jobs are retired; start automatic discovery' WHERE id=? AND (lease_until IS NULL OR lease_until<=?)",(ident,utc_now()))
            return self.job(ident)
        try:
            with RuntimeControl(self.database).worker_batch('index_jobs',ident):
                return self._step(ident)
        except AdmissionDenied as exc:
            return {**self.job(ident),'busy':True,'admission_reason':str(exc)}
        except PermissionError:
            self.database.execute("UPDATE index_jobs SET status='partial',reason='Saved worker account or source permission needs review' WHERE id=? AND lease_token IS NULL",(ident,))
            return self.job(ident)
        finally:
            if spec['request_key'].startswith('explore-online-'):
                from saqr.workflows.research_online import case_job_binding, settle_case_collection
                with self.database.transaction() as connection:
                    settle_case_collection(connection, case_job_binding(connection, ident))

    def _step(self,ident):
        from saqr.controls.operations import RuntimeControl
        if RuntimeControl(self.database).control()['state']!='accepting':return {'id':ident,'status':'draining'}
        from time import monotonic
        first=self.database.fetch_one('SELECT input_json FROM index_jobs WHERE id=?',(ident,))
        if first and read_json(first['input_json']).get('mode')=='automatic_wider_web':return self._step_automatic(ident)
        started=monotonic();token=new_id('collection_lease')
        with self.database.transaction() as connection:
            RuntimeControl(self.database).require_accepting(connection)
            row=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if not row:raise KeyError('Collection job not found')
            if row['status'] not in {'queued','running'}:return self.job(ident,connection)
            if row['lease_until'] and row['lease_until']>utc_now():return self.job(ident,connection)
            if connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND status='running'",(ident,)).fetchone():
                # A lost result retains its reservation. Explicit review is required.
                connection.execute("UPDATE index_jobs SET status='partial',reason='Interrupted collection; reserved usage retained',lease_token=NULL,lease_until=NULL WHERE id=?",(ident,))
                connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE job_id=? AND status='running'",(json_text({'error':'Interrupted safe GET; explicit review required'}),ident))
                return self.job(ident,connection)
            if row['request_key'].startswith('explore-online-'):
                from saqr.workflows.research_online import case_job_binding, case_job_current
                binding = case_job_binding(connection, ident)
                if not case_job_current(self.database, connection, binding):
                    connection.execute("UPDATE index_jobs SET status='stopped',reason=? WHERE id=?",
                                       ('Case public-search authority changed', ident))
                    return self.job(ident, connection)
            else:
                binding = None
            case_window = binding[2].get('case_window') if binding else None
            config_id,config=self.index.configuration(connection)
            usage=read_json(row['usage_json']);spec=CollectionJob.model_validate({**read_json(row['input_json']),**usage.get('limits',{})})
            try:
                profile=self.index.profile(row['source_id'],connection,version=row['source_version'])
                if config_id!=row['config_id'] or (not spec.fixture and (not config.collection or not config.live_approved)):
                    raise ValueError('Collection configuration changed or disabled')
                if row['budget_window'].startswith('case-public:') and (
                    not case_window or case_window['id'] != row['budget_window']
                    or not config.case_online_collection
                    or not (profile in config.case_online_sources
                            or profile.case_discovered and allowed_page(config, profile.seed_urls[0]))
                ):
                    raise ValueError('Case collection window is no longer authorized')
                direct = bool(case_window and case_window.get('direct'))
                if direct:
                    scope = config.direct_case_scope(binding[0], binding[1])
                    if (not scope or profile.id not in scope.source_ids
                            or not allowed_page(config, profile.seed_urls[0])):
                        raise ValueError('Direct supplier page is outside its reviewed case')
                free_pages = bool(case_window and case_window.get('zero_cost_pages'))
                if free_pages and (
                    not zero_cost_case_pages(config, case_window) or not eligible_supplier_page(config, profile)
                ):
                    raise ValueError('Zero-cost collection needs an eligible public supplier page')
                supplier_page_bytes = None
                supplier_image_bytes = MAX_IMAGE_BYTES
                if direct or free_pages:
                    supplier_page_bytes = case_window.get('supplier_page_bytes', DIRECT_SUPPLIER_PAGE_BYTES)
                    if supplier_page_bytes not in (DIRECT_SUPPLIER_PAGE_BYTES, LARGE_SUPPLIER_PAGE_BYTES):
                        raise ValueError('Invalid supplier page size allowance')
                    supplier_image_bytes = case_window.get('supplier_image_bytes', MAX_IMAGE_BYTES)
                    if supplier_image_bytes not in (MAX_IMAGE_BYTES,CASE_IMAGE_BYTES):
                        raise ValueError('Invalid supplier image size allowance')
                if profile.kind=='wider_web_archive' and not spec.fixture:
                    raise ValueError('Live manual archive jobs are retired; start automatic discovery')
                if profile.kind=='wider_web_archive' and connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND request_json='{}' LIMIT 1",(ident,)).fetchone():
                    raise ValueError('Archive queue predates range identity; create a reviewed replacement')
                if spec.fixture and ((profile.kind=='wider_web_archive' and self.archive_fetch is None) or (profile.kind!='wider_web_archive' and self.reader is None)):
                    raise ValueError('Offline fixture loader is required; network fallback is forbidden')
            except ValueError as exc:
                connection.execute("UPDATE index_jobs SET status='partial',reason=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE id=?",(str(exc),utc_now(),ident))
                return self.job(ident,connection)
            urlrow=connection.execute("SELECT * FROM index_urls WHERE job_id=? AND status='queued' AND (due_at IS NULL OR due_at<=?) ORDER BY rowid LIMIT 1",(ident,utc_now())).fetchone()
            if not urlrow:
                pending=connection.execute("SELECT count(*) FROM index_urls WHERE job_id=? AND status='queued'",(ident,)).fetchone()[0]
                if not pending:
                    incomplete=connection.execute("SELECT count(*) FROM index_urls WHERE job_id=? AND status!='inspected'",(ident,)).fetchone()[0]
                    status='partial' if incomplete else 'completed'
                    reason=f'Collection incomplete: {incomplete} failed or discarded work items; no runnable work remains' if incomplete else 'Bounded admitted queue inspected'
                    connection.execute('UPDATE index_jobs SET status=?,reason=?,updated_at=? WHERE id=?',(status,reason,utc_now(),ident))
                return self.job(ident,connection)
            request_data = read_json(urlrow['request_json'])
            if supplier_page_bytes and not request_data.get('comparison_document') and (
                not allowed_page(config, urlrow['url']) or not supplier_page_url(
                    profile, urlrow['url'], request_data.get('page_redirect_chain', ()))
            ):
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",
                                   ('Supplier page is outside its admitted redirect chain', ident))
                return self.job(ident, connection)
            try:self.index.require_storage(connection, 1179648)
            except ValueError as exc:
                connection.execute("UPDATE index_jobs SET status='partial',reason=?,updated_at=? WHERE id=?",(str(exc),utc_now(),ident))
                return self.job(ident,connection)
            totals=connection.execute('SELECT usage_json FROM index_jobs WHERE budget_window=? AND json_extract(input_json,\'$.fixture\')=?',(row['budget_window'],int(spec.fixture))).fetchall()
            all_usage=[read_json(r[0]) for r in totals]
            window_requests = case_window['max_requests'] if case_window else config.window_requests
            window_bytes = case_window['max_bytes'] if case_window else config.window_bytes
            window_cost = operating_amount(case_window['max_cost_aed'],derived=True) if case_window else config.maintenance_budget_aed
            remaining=min(spec.max_bytes-usage['bytes']-usage['reserved_bytes'],window_bytes-sum(u.get('bytes',0)+u.get('reserved_bytes',0) for u in all_usage))
            limiting='elapsed time' if row['deadline']<=utc_now() else 'job request count' if usage['requests']>=spec.max_requests else 'fetched bytes' if remaining<=0 else 'collection-window requests' if sum(u['requests'] for u in all_usage)>=window_requests else None
            if limiting:
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",('Collection allowance exhausted: '+limiting,ident));return self.job(ident,connection)
            image_parent = read_json(urlrow['request_json'], {}).get('comparison_document')
            image_page = connection.execute("""
                SELECT d.document_json FROM index_documents d JOIN index_urls p
                  ON p.job_id=? AND p.url=d.url AND p.status='inspected'
                WHERE d.id=? AND d.source_id=? AND d.source_version=? AND d.url=?
                  AND d.id IN (SELECT value FROM json_each(p.result_json, '$.published_ids'))
            """, (ident, image_parent, profile.id, profile.version, urlrow['parent_url'])).fetchone() if image_parent else None
            image_chain = read_json(image_page['document_json']).get('discovery', {}).get('page_redirect_chain', ()) if image_page else ()
            if image_parent and (not binding or not profile.comparison_image
                    or not image_page or not supplier_page_url(profile, urlrow['parent_url'], image_chain)
                    or urlsplit(urlrow['url']).netloc != urlsplit(urlrow['parent_url']).netloc):
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",
                                   ('Comparison image is outside the reviewed source', ident))
                return self.job(ident, connection)
            if spec.catalogue_term and urlrow['url'] not in profile.seed_urls and not allows_catalogue_page(profile, urlrow['url']):
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",
                                   ('Catalogue page is outside the reviewed scope', ident))
                return self.job(ident, connection)
            origin=urlunsplit((*urlsplit(urlrow['url'])[:2],'','',''))
            origin_key=('fixture:' if spec.fixture else 'live:')+origin
            originrow=connection.execute('SELECT * FROM index_origins WHERE origin=?',(origin_key,)).fetchone()
            if originrow and (originrow['next_at']>utc_now() or (originrow['lease_until'] and originrow['lease_until']>utc_now())):
                due=max(originrow['next_at'],originrow['lease_until'] or '')
                connection.execute('UPDATE index_urls SET due_at=? WHERE id=?',(due,urlrow['id']))
                return self.job(ident,connection)
            robots_current=bool(originrow and originrow['robots_checked_at'] and datetime.fromisoformat(originrow['robots_checked_at'])>datetime.now(UTC)-timedelta(hours=24))
            directory = directory_profile(profile) and profile in config.case_online_sources
            directory_detail = directory_detail_profile(profile) and profile in config.case_online_sources
            directory_certificate = certificate_profile(profile) and profile in config.case_online_sources
            page_bytes = MAX_DIRECTORY_BYTES if directory else MAX_CERTIFICATE_BYTES if directory_certificate else 350000
            if supplier_page_bytes is not None:
                page_bytes = supplier_page_bytes
            if image_parent:
                page_bytes = supplier_image_bytes
            required_bytes=0 if profile.kind=='wider_web_archive' else 862000 if spec.fixture else page_bytes if robots_current else ROBOTS_PAGE_BYTES
            if remaining<required_bytes:
                connection.execute("UPDATE index_jobs SET status='partial',reason='Byte allowance cannot cover the next bounded read' WHERE id=?",(ident,));return self.job(ident,connection)
            reserve=min(remaining,8388608 if profile.kind=='wider_web_archive' else required_bytes)
            request_reserve=2 if spec.fixture and profile.kind!='wider_web_archive' else 1
            try:
                if not spec.fixture:config.require_operating_prices()
                pricing=policy_binding() if spec.fixture else policy_binding(['0','0'] if direct or free_pages else [config.request_cost_aed,config.mib_cost_aed])
                if not spec.fixture and read_json(row['state_json'],{}).get('operating_policy')!=pricing:
                    raise OperatingAccountingError('original_collection_policy_mismatch')
                if any(u.get('accounting_error') for u in all_usage):raise OperatingAccountingError('held_collection_accounting')
                if any(u.get('accounting_overrun') for u in all_usage):raise OperatingAccountingError('collection_overrun_review_required')
                cost_reserve=Decimal(0) if spec.fixture or direct or free_pages else collection_charge(*pricing['rates'],request_reserve,reserve)
                total_cost=exact_sum(value for u in all_usage for value in (u.get('cost_aed'),u.get('reserved_cost_aed')))
                if not spec.fixture and exact_sum([total_cost,cost_reserve])>window_cost:
                    raise ValueError('Collection monetary allowance exhausted')
                next_reserved=str(exact_sum([usage.get('reserved_cost_aed','0'),cost_reserve]))
            except ValueError as exc:
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",(str(exc),ident))
                return self.job(ident,connection)
            if usage['requests']+request_reserve>spec.max_requests or sum(u['requests'] for u in all_usage)+request_reserve>window_requests:
                connection.execute("UPDATE index_jobs SET status='partial',reason='Request allowance exhausted' WHERE id=?",(ident,));return self.job(ident,connection)
            usage['requests']+=request_reserve;usage['reserved_bytes']+=reserve
            usage['reserved_cost_aed']=next_reserved
            connection.execute("INSERT INTO index_origins(origin,next_at,lease_token,lease_until) VALUES (?,?,?,?) ON CONFLICT(origin) DO UPDATE SET next_at=excluded.next_at,lease_token=excluded.lease_token,lease_until=excluded.lease_until",(origin_key,later(2),token,later(45)))
            connection.execute("UPDATE index_urls SET status='running',attempts=attempts+1 WHERE id=?",(urlrow['id'],))
            connection.execute("UPDATE index_jobs SET status='running',lease_token=?,lease_until=?,usage_json=? WHERE id=?",(token,later(45),json_text(usage),ident))
        documents=[];links=[];error=None;fetched=0;actual_requests=1;deferred=False;archive_partial=False;bytes_known=False
        thumbnail = None
        alternate_image = None
        redirect = None
        page_chain = read_json(urlrow['request_json']).get('page_redirect_chain', ())
        try:
            if profile.kind=='wider_web_archive':
                if self.archive_fetch is None:raise ValueError('Injected legacy offline archive loader required')
                fetch=self.archive_fetch
                entry=read_json(urlrow['request_json'])
                if not entry:raise ValueError('Archive queue lacks a reviewed range identity')
                if entry.get('length',0)>reserve:raise ValueError('Archive range exceeds this checkpoint allowance; split the reviewed manifest')
                raw=fetch(entry,max_bytes=reserve)
                fetched=len(raw);bytes_known=True
                if entry.get('sha256') and hashlib.sha256(raw).hexdigest()!=entry['sha256']:raise ValueError('Archive digest differs from reviewed manifest')
                try:
                    for doc in records(raw,terms=profile.terms,max_expanded=min(4*reserve,20971520),max_records=100):
                        documents.append({**doc,'parent_url':entry['url'],'archive_content_hash':hashlib.sha256(raw).hexdigest()})
                except (ValueError,EOFError,gzip.BadGzipFile) as exc:
                    if not documents:raise
                    archive_partial=True;error='Partial archive: '+str(exc)[:200]
                links=[d['url'] for d in documents]
            else:
                reader=self.reader
                if reader is None:
                    from saqr.integrations.search.reader import ControlledPageReader
                    reader=ControlledPageReader()
                fetched,robots_requests=self._robots(reader,origin,urlrow['url'],originrow,origin_key)
                actual_requests+=robots_requests
                # Robots and source reads use separate real-network checkpoints.
                # This avoids violating host spacing between two requests.
                deferred=bool(robots_requests and not spec.fixture)
                if deferred:
                    actual_requests=robots_requests
                    result={'sources':[],'links':[]}
                elif image_parent:
                    if profile.case_discovered and not allowed_page(config, urlrow['parent_url']):
                        raise ValueError('The supplier page no longer permits discovery')
                    result = reader.execute('supplier_image', url=urlrow['url'],
                        **({'max_bytes':supplier_image_bytes} if supplier_image_bytes!=MAX_IMAGE_BYTES else {}))
                    bytes_known = 'response_bytes' in result
                    thumbnail = result.get('photo')
                    if not thumbnail:
                        fetched += result.get('response_bytes', 0)
                        if result.get('photo_alternative_allowed'):
                            alternate_image = request_data.get('comparison_alternative')
                        raise ValueError(result.get('photo_error') or 'Supplier image redirected or is unavailable')
                elif directory_certificate:
                    reference = next(marker for marker in profile.required_markers if re.fullmatch(REFERENCE, marker))
                    result = reader.execute('directory_certificate', url=urlrow['url'],
                                            directory={'name': profile.label, 'reference': reference})
                elif directory or directory_detail:
                    scope = {
                        'area': profile.area, 'terms': profile.terms, 'markers': profile.required_markers,
                    }
                    if directory_detail:
                        scope['name'] = profile.label
                    result = reader.execute('directory_detail' if directory_detail else 'directory',
                                            url=urlrow['url'], directory=scope)
                else:
                    kind = 'market_feed' if profile.market_feed else 'read'
                    if supplier_page_bytes is not None:
                        result = reader.execute('direct_supplier_page', url=urlrow['url'], max_bytes=supplier_page_bytes)
                    else:
                        if spec.catalogue_term and not urlrow['depth']:
                            kind = 'catalogue'
                        result = reader.execute(kind, url=urlrow['url'])
                fetched += result.get('response_bytes', 0)
                links=result.get('links',[])
                if not deferred and not image_parent and (direct or free_pages):
                    if not supplier_page_url(profile, urlrow['url'], page_chain):
                        raise ValueError('Supplier page is outside its admitted redirect chain')
                    if target := result.get('redirect_url'):
                        chain = [*(page_chain or [urlrow['url']]), target]
                        if (not binding or len(chain)-1 > case_window.get('page_redirects', 0)
                                or not supplier_page_url(profile, target, chain) or not allowed_page(config, target)):
                            raise ValueError('Supplier page redirect is outside its permitted origin or hop limit')
                        redirect = {'url': target, 'chain': chain}
                    elif not result.get('sources'):
                        raise ValueError('Supplier page returned no readable evidence')
                if spec.catalogue_term:
                    if not deferred and not result.get('sources'):
                        raise ValueError('Reviewed catalogue address did not return a readable page')
                    links = catalogue_links(profile, spec.catalogue_term, links, result.get('link_labels', {}))
                if (directory or directory_detail or directory_certificate) and not deferred and not result.get('sources'):
                    raise ValueError('Reviewed directory was not read at its recorded address')
                bytes_known = 'response_bytes' in result
                for source in result.get('sources',[]):
                    feed_metadata = {}
                    if profile.market_feed:
                        from saqr.integrations.search.market_feed import parse_feed, EXTRACTOR
                        if source['url'] != profile.seed_urls[0] or source.get('publisher_restricted'):
                            raise ValueError('Feed must remain at its exact reviewed endpoint without publisher restrictions')
                        raw = source.get('original_text', source['text'])
                        parsed_feed = parse_feed(raw, profile.market_feed)
                        source = {**source, 'text':parsed_feed['text'], 'original_text':raw,
                                  'extractor':EXTRACTOR, 'supplier_name':'', 'supplier_website':''}
                        feed_metadata = {'market_feed':{'schema':EXTRACTOR, 'format':parsed_feed['format'],
                            'record_count':len(parsed_feed['records']), 'raw_sha256':hashlib.sha256(raw.encode()).hexdigest()}}
                    if (profile.case_discovered or direct or free_pages) and source.get('publisher_restricted'):
                        raise ValueError('Publisher restricts indexing or automated use')
                    source_text = source['text']
                    if profile.case_discovered:
                        source_text = discovery_source_text(source, discovery_terms(profile))
                        if source_text is None:
                            raise ValueError('The checked page does not cover the requested product or service')
                    if not bytes_known:
                        fetched += len(source.get('original_text',source['text']).encode())
                    documents.append({'url':source['url'],'title':source['title'],'text':source_text,
                        'original_text':source.get('original_text',''),'captured_at':utc_now(),'checked_at':utc_now(),
                        'extractor':source.get('extractor','recorded-public-text-v1'),
                        'discovery':({**feed_metadata, **({'page_redirect_chain': list(page_chain)} if page_chain else {}),
                                      **({'admission_version': admission_version(config, profile)}
                                     if profile.case_discovered else source.get('discovery',{})
                                     if directory or directory_detail or directory_certificate else {})}),
                        'supplier_name':source.get('supplier_name','') if not (spec.catalogue_term and profile.family == 'directory') else '',
                        'supplier_website':source.get('supplier_website','') if not (spec.catalogue_term and profile.family == 'directory') else '',
                        'parent_url':urlrow['parent_url'],'family':profile.family if urlsplit(source['url']).hostname in profile.named_hosts else 'supplier'})
        except Exception as exc:
            error=type(exc).__name__+': '+str(exc)[:300]
            response=getattr(exc,'response',None)
            value=response.headers.get('retry-after','').strip() if response is not None else ''
            if value:
                from email.utils import parsedate_to_datetime
                try:
                    next_at=(datetime.now(UTC)+timedelta(seconds=int(value))) if value.isdecimal() else parsedate_to_datetime(value)
                    if next_at.tzinfo is None:next_at=next_at.replace(tzinfo=UTC)
                    next_at=max(next_at,datetime.now(UTC)+timedelta(seconds=2))
                except OverflowError:next_at=datetime.max.replace(tzinfo=UTC)
                except (ValueError,TypeError):next_at=datetime.now(UTC)+timedelta(seconds=60)
                self.database.execute('UPDATE index_origins SET next_at=MAX(next_at,?) WHERE origin=? AND lease_token=?',(next_at.isoformat(),origin_key,token))
        with self.database.transaction() as connection:
            current=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if current['lease_token']!=token:return self.job(ident,connection)
            usage=read_json(current['usage_json']);usage['elapsed_seconds']+=monotonic()-started
            active_config,active_control=self.index.configuration(connection)
            admitted=current['status']=='running' and current['lease_until']>utc_now() and current['deadline']>utc_now() and active_config==row['config_id'] and (spec.fixture or active_control.collection)
            try:RuntimeControl(self.database).guard_worker_batch()
            except ValueError as exc:admitted=False;error=str(exc)
            if binding and not case_job_current(self.database, connection, binding):
                admitted = False
                error = 'Case public-search authority changed'
            try:self.index.profile(profile.id,connection,version=profile.version)
            except ValueError:admitted=False
            if fetched>reserve:error='Response exceeds reserved byte allowance'
            if error:usage['failures']+=1
            if error and not bytes_known:
                # Retain the complete reserved bound when byte usage is uncertain.
                pass
            else:
                try:
                    actual_cost=Decimal(0) if spec.fixture or direct or free_pages else collection_charge(*pricing['rates'],actual_requests,fetched)
                    remaining_reserved=exact_difference(usage.get('reserved_cost_aed','0'),cost_reserve)
                    if remaining_reserved<0:raise OperatingAccountingError('reservation_underflow')
                    total_charged=exact_sum([usage.get('cost_aed','0'),actual_cost])
                except OperatingAccountingError as exc:
                    usage['accounting_error']=exc.code
                    error=str(exc);admitted=False
                else:
                    usage['reserved_bytes']-=reserve;usage['bytes']+=fetched
                    usage['requests']-=request_reserve-actual_requests
                    usage['reserved_cost_aed']=str(remaining_reserved)
                    usage['cost_aed']=str(total_charged)
                    if actual_cost>cost_reserve:
                        usage['accounting_overrun']=True
                        error='Reported collection cost exceeded its reserved bound; review the original receipt before further paid work.'
                        admitted=False
            published_ids = []
            if admitted and (not error or archive_partial) and current['deadline']>utc_now():
                try:self.index.require_storage(connection, 131072 + sum(len(json_text(d).encode())*8 for d in documents) + min(100,len(links))*16384 + len(thumbnail or '')*2)
                except ValueError as exc:error=str(exc)
                if not error or (archive_partial and not str(error).startswith('Index storage')):
                    if redirect:
                        self._enqueue(connection, ident, redirect['url'], urlrow['url'], urlrow['depth'],
                                      {'page_redirect_chain': redirect['chain']})
                    for doc in documents:
                        try:
                            source_text = doc['text']
                            if spec.catalogue_term and profile.family == 'directory':
                                source_text = doc['title'] + '\n' + source_text
                            if (not spec.catalogue_term or not urlrow['depth']) and any(
                                    marker.casefold() not in source_text.casefold() for marker in profile.required_markers):
                                raise ValueError('Reviewed source markers changed; import quarantined')
                            document_id = self.index.publish(profile.id,doc,connection=connection,source_version=profile.version,
                                                             reviewed_case_page=direct or free_pages)
                            published_ids.append(document_id)
                            usage['published'] += 1
                            if binding and profile.comparison_image and supplier_page_url(
                                    profile, doc['url'], doc['discovery'].get('page_redirect_chain', ())):
                                terms = profile.terms[1:] if profile.case_discovered else ()
                                if direct or (free_pages and not profile.case_discovered):
                                    terms = profile.terms
                                images = product_images(doc['original_text'], doc['url'], terms=terms)
                                if images and images[0] != doc['url']:
                                    self._enqueue(connection, ident, images[0], doc['url'], 1,
                                                  {'comparison_document': document_id,
                                                   **({'comparison_alternative': images[1]} if len(images)>1 else {})})
                        except ValueError as exc:
                            error='Source record rejected: '+str(exc)[:200];usage['failures']+=1
                    relevant=any(term.casefold() in doc['text'].casefold() for doc in documents for term in profile.terms)
                    if (relevant or spec.catalogue_term) and not error and urlrow['depth']<spec.max_depth:
                        for url in links[:100]:
                            try:
                                target=public_url(url);host=urlsplit(target).hostname
                                queued=connection.execute('SELECT url FROM index_urls WHERE job_id=?',(ident,)).fetchall()
                                hosts={urlsplit(q['url']).hostname for q in queued}
                                if host not in hosts and len(hosts)>=spec.max_domains:continue
                                if sum(urlsplit(q['url']).hostname==host for q in queued)>=spec.max_pages_per_domain:continue
                                # The supplier page must be inspected live under an admitted supplier-site job;
                                # archive payloads are never relabelled as current pages.
                                if profile.kind!='wider_web_archive':self._enqueue(connection,ident,target,urlrow['url'],urlrow['depth']+1)
                            except ValueError:continue
            # A decoding failure permits one different, already declared image. The failed
            # item stays failed; robots, admission, spacing and all original caps still apply.
            if alternate_image and admitted and current['deadline']>utc_now():
                self._enqueue(connection, ident, alternate_image, urlrow['parent_url'], 1,
                              {'comparison_document': image_parent})
            status='partial' if error or not admitted or current['deadline']<=utc_now() else 'queued'
            if alternate_image and admitted and current['deadline']>utc_now():
                status='queued'
            if current['status'] in {'paused','stopped'}:status=current['status']
            connection.execute('UPDATE index_urls SET status=?,result_json=? WHERE id=?',('failed' if error else 'queued' if deferred and admitted else 'inspected' if admitted else 'discarded',json_text({'error':error,'documents':len(documents),'bytes':fetched,'requests':actual_requests,'operating_policy':pricing,
                    **({'published_ids':published_ids} if published_ids else {}),
                    **({'redirect_url':redirect['url'], 'page_redirect_chain':redirect['chain']} if redirect else {}),
                    **({'photo_webp': thumbnail} if thumbnail and admitted and not error else {})}),urlrow['id']))
            connection.execute('UPDATE index_jobs SET status=?,reason=?,usage_json=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE id=?',
                (status,error or ('Late result retained as history; publication fenced' if not admitted else ''),json_text(usage),utc_now(),ident))
            connection.execute('UPDATE index_origins SET lease_token=NULL,lease_until=NULL WHERE origin=? AND lease_token=?',(origin_key,token))
            self.index.event(connection,'collection_checkpoint',{'status':status,'usage':usage,'error':error},actor=row['actor'],job_id=ident)
        return self.job(ident)

    def _robots(self,reader,origin,url,originrow,origin_key):
        cached=read_json(originrow['robots_json'],{}) if originrow else {}
        requests=0
        if originrow and originrow['robots_checked_at'] and datetime.fromisoformat(originrow['robots_checked_at'])>datetime.now(UTC)-timedelta(hours=24):
            text=cached.get('text','')
        else:
            requests=1
            try:
                result=reader.execute('robots',url=origin+'/robots.txt')
                if not result.get('sources'):raise ValueError('Robots redirect needs a separately reviewed read')
                text=result['sources'][0]['text']
            except Exception as exc:
                if getattr(getattr(exc,'response',None),'status_code',None)!=404:raise
                text='User-agent: *\nAllow: /'
            self.database.execute('UPDATE index_origins SET robots_json=?,robots_checked_at=? WHERE origin=?',(json_text({'text':text}),utc_now(),origin_key))
        parser=RobotFileParser();parser.parse(text.splitlines())
        if not parser.can_fetch('Saqr-Research',url):raise ValueError('Source robots rules disallow this URL')
        delay=parser.crawl_delay('Saqr-Research') or parser.crawl_delay('*') or 2
        rate=parser.request_rate('Saqr-Research') or parser.request_rate('*')
        if rate:delay=max(delay,rate.seconds/max(1,rate.requests))
        self.database.execute('UPDATE index_origins SET next_at=MAX(next_at,?) WHERE origin=?',(later(max(2,delay)),origin_key))
        return (len(text.encode()) if requests else 0),requests

    def _start_automatic(self, connection, spec, profile, config_id, config, actor):
        from saqr.integrations.search.common_crawl_catalogue import VERSION, COLLECTIONS
        recipe=config.automatic_discovery.model_dump(mode='json')
        recipe['companies']=min(recipe['companies'],spec.max_domains)
        recipe['pages_per_company']=min(recipe['pages_per_company'],spec.max_pages_per_domain)
        ident=new_id('index_job');now=utc_now()
        state={'version':1,'selector_version':VERSION,'recipe':recipe,'phase':'catalogue_selection',
               'terms':list(dict.fromkeys(profile.terms+config.automatic_discovery.service_terms)),
               'sampling_seed':json_digest([profile.id,profile.version,config_id,config.budget_window,VERSION]),
               'releases':[],'release_candidates':[],'catalogues':{},'candidates':[],'archives_selected':False,
               'coverage':{'catalogue_blocks_inspected':0,'capture_rows_inspected':0,'archived_leads':0,'current_pages':0,'denied_sources':0,'new_companies':0,'duplicates':0,'cutoffs':[],
                 'limitations':['Bounded sampled archive/catalogue coverage; the wider web is not exhaustively searched.','Configured '+profile.area+' scope is a hint, not evidence of a supplier service area.']}}
        state['operating_policy']=policy_binding() if spec.fixture else policy_binding([config.request_cost_aed,config.mib_cost_aed])
        self.index.require_storage(connection,262144+len(json_text(state).encode())*8)
        usage={'requests':0,'bytes':0,'published':0,'failures':0,'reserved_bytes':0,'elapsed_seconds':0,'cost_aed':'0','reserved_cost_aed':'0'}
        connection.execute('INSERT INTO index_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (ident,spec.request_key,profile.id,profile.version,config_id,config.budget_window or 'fixture',actor,'queued',json_text(spec.model_dump()),json_text(usage),None,None,later(spec.seconds),'',now,now,json_text(state)))
        self._auto_enqueue(connection,ident,state,'releases',COLLECTIONS,{},10 if recipe.get('strategy') else 100)
        for url in profile.seed_urls:
            self._auto_enqueue(connection,ident,state,'page',url,{'seed':True},50)
        for source in self.index.snapshot()['profiles']:
            if source['id']==profile.id or source['kind']!='trusted_hub' or source['fixture']!=spec.fixture or source['permission']!='permitted':continue
            if any(source[k]!=getattr(profile,k) for k in ('category','area','language')):continue
            for url in source['seed_urls']:
                self._auto_enqueue(connection,ident,state,'page',url,{'seed':True,'hub_profile':source['id'],'hub_version':source['version']},100 if recipe.get('strategy') else 50)
        connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident))
        self.index.event(connection,'automatic_collection_requested',{'recipe_version':recipe['version'],'mode':spec.mode},actor=actor,job_id=ident)
        return self.job(ident,connection)

    def _auto_enqueue(self, connection, ident, state, kind, url, data, priority, *, parent='', depth=0):
        from saqr.integrations.search.common_crawl_catalogue import normalized_address
        url=normalized_address(url)
        identity=[kind,url] if kind in {'page','robots'} else [kind,url,data]
        if kind=='robots' and data.get('robots_origin'):identity.append(data['robots_origin'])
        key=json_digest(identity)
        if connection.execute('SELECT id FROM index_urls WHERE job_id=? AND request_key=?',(ident,key)).fetchone():return
        if connection.execute('SELECT count(*) FROM index_urls WHERE job_id=?',(ident,)).fetchone()[0]>=state['recipe']['queue_items']:
            if 'Queue item allowance reached' not in state['coverage']['cutoffs']:state['coverage']['cutoffs'].append('Queue item allowance reached')
            return
        if kind=='sitemap':
            known=[r[0] for r in connection.execute("SELECT url FROM index_urls WHERE job_id=? AND work_kind='sitemap'",(ident,))]
            if sum(urlsplit(u).hostname==urlsplit(url).hostname for u in known)>=2:
                reason='Two sitemap requests per host reached'
                if reason not in state['coverage']['cutoffs']:state['coverage']['cutoffs'].append(reason)
                return
        if kind=='page':
            from saqr.integrations.search.common_crawl_catalogue import company_key
            company=company_key(url);data={**data,'company':company}
            existing=[read_json(r[0]) for r in connection.execute("SELECT request_json FROM index_urls WHERE job_id=? AND work_kind='page'",(ident,))]
            companies={r['company'] for r in existing if not r.get('hub_profile')}
            if not data.get('hub_profile') and company not in companies and len(companies)>=state['recipe']['companies']:
                if 'Supplier company allowance reached' not in state['coverage']['cutoffs']:state['coverage']['cutoffs'].append('Supplier company allowance reached')
                return
            if sum(r['company']==company for r in existing)>=state['recipe']['pages_per_company']:
                reason='Per-company page allowance reached'
                if reason not in state['coverage']['cutoffs']:state['coverage']['cutoffs'].append(reason)
                return
        self.index.require_storage(connection,32768+len(json_text(data).encode())*8)
        connection.execute('INSERT INTO index_urls(id,job_id,url,parent_url,depth,request_key,request_json,work_kind,priority) VALUES (?,?,?,?,?,?,?,?,?)',
                           (new_id('index_url'),ident,url,parent,depth,key,json_text(data),kind,priority))

    def _auto_admit_site(self, profile, state, url, data, connection):
        host=urlsplit(public_url(url)).hostname
        recipe=state['recipe']
        if any(host==deny or host.endswith('.'+deny) for deny in recipe['deny_hosts']):raise ValueError('Source denied by reviewed public-site rule')
        if data.get('hub_profile') and data['hub_profile'] in state.get('quarantined_hubs',[]):raise ValueError('Reviewed hub quarantined for this finite job')
        if data.get('hub_profile'):
            hub=self.index.profile(data['hub_profile'],connection,version=data['hub_version'])
            if host not in hub.named_hosts:raise ValueError('Source is outside its reviewed hub hosts')
            return hub
        named=profile.named_hosts
        if host not in named and (recipe['public_site_rule']!='public_sites_with_exceptions' or not recipe['public_site_basis'].strip()):
            raise ValueError('New public source needs an access decision')
        return profile

    def _step_automatic(self, ident):
        from time import monotonic
        from urllib.robotparser import RobotFileParser
        from saqr.workflows.collection_requests import CollectionRequests,WaitingForOrigin
        from saqr.contracts.supplier_index import AutomaticDiscovery
        from saqr.integrations.search import common_crawl_catalogue as cat
        requests=CollectionRequests(self.index,fetch=self.collection_fetch)
        token=new_id('collection_lease');started=monotonic()
        with self.database.transaction() as connection:
            from saqr.controls.operations import RuntimeControl
            RuntimeControl(self.database).require_accepting(connection)
            row=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if not row:raise KeyError('Collection job not found')
            row=dict(row);state=read_json(row['state_json']);spec=CollectionJob.model_validate(read_json(row['input_json']))
            if row['status'] not in {'queued','running'}:return self.job(ident,connection)
            if row['lease_until'] and row['lease_until']>utc_now():return self.job(ident,connection)
            if connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND status='running'",(ident,)).fetchone():
                connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE job_id=? AND status='running'",(json_text({'error':'Interrupted collection request; explicit resume required'}),ident))
                connection.execute("UPDATE index_requests SET status='uncertain',completed_at=? WHERE job_id=? AND status='running'",(utc_now(),ident))
                connection.execute("UPDATE index_jobs SET status='partial',reason='Interrupted collection; usage retained',lease_token=NULL,lease_until=NULL WHERE id=?",(ident,))
                return self.job(ident,connection)
            try:
                profile=self.index.profile(row['source_id'],connection,version=row['source_version'])
                config_id,config=self.index.configuration(connection)
                if config_id!=row['config_id'] or (not spec.fixture and (not config.enabled or not config.collection or not config.live_approved or not config.automatic_discovery.enabled)):
                    raise ValueError('Collection configuration changed or disabled')
                if spec.fixture and self.collection_fetch is None:raise ValueError('Injected offline catalogue/page loader required; network fallback forbidden')
                if state['selector_version']!=cat.VERSION:raise ValueError('Catalogue selector changed; create a newly reviewed job')
            except ValueError as exc:
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",(str(exc),ident));return self.job(ident,connection)
            # Archive selection finishes once all catalogue work settles, regardless
            # of any remaining live-link work. Both routes share the parent job.
            if state['releases'] and not state['archives_selected'] and not connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND work_kind IN ('releases','probe','seek','sample','cdx') AND status IN ('queued','running')",(ident,)).fetchone():
                selected=cat.select_candidates(state['candidates'],AutomaticDiscovery.model_validate(state['recipe']),state['sampling_seed'])
                for capture in selected:self._auto_enqueue(connection,ident,state,'archive',capture['url'],capture,60)
                state['archives_selected']=True;state['phase']='archive_reading';state['selected_captures']=selected
                state['candidates']=[]
                connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident))
            work=connection.execute("SELECT * FROM index_urls WHERE job_id=? AND status='queued' AND (due_at IS NULL OR due_at<=?) ORDER BY priority DESC,rowid LIMIT 1",(ident,utc_now())).fetchone()
            if not work:
                pending=connection.execute("SELECT count(*) FROM index_urls WHERE job_id=? AND status='queued'",(ident,)).fetchone()[0]
                if not pending:
                    failed=connection.execute("SELECT count(*) FROM index_urls WHERE job_id=? AND status!='inspected'",(ident,)).fetchone()[0]
                    partial=bool(failed or state['coverage']['cutoffs'] or not state['archives_selected'])
                    reason=f'Bounded collection settled; {failed} failed/discarded items' if partial else 'All admitted automatic work inspected; sampled market coverage remains limited'
                    state['phase']='complete';state['outcome']='partial' if partial else 'completed'
                    connection.execute('UPDATE index_jobs SET status=?,reason=?,state_json=?,updated_at=? WHERE id=?',('partial' if partial else 'completed',reason,json_text(state),utc_now(),ident))
                elif row['deadline']<=utc_now():connection.execute("UPDATE index_jobs SET status='partial',reason='Collection time allowance exhausted' WHERE id=?",(ident,))
                return self.job(ident,connection)
            work=dict(work);data=read_json(work['request_json'])
            if row['deadline']<=utc_now():
                connection.execute("UPDATE index_jobs SET status='partial',reason='Collection time allowance exhausted' WHERE id=?",(ident,));return self.job(ident,connection)
            if work['work_kind'] in {'page','robots','sitemap'}:
                try:hub=self._auto_admit_site(profile,state,work['url'],data,connection)
                except ValueError as exc:
                    state['coverage']['denied_sources']+=1
                    connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE id=?",(json_text({'error':str(exc)}),work['id']))
                    connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident));return self.job(ident,connection)
                if work['work_kind'] in {'page','sitemap'}:
                    origin=urlunsplit((*urlsplit(work['url'])[:2],'','',''));origin_key=('fixture:' if spec.fixture else 'live:')+origin
                    robots=connection.execute('SELECT * FROM index_origins WHERE origin=?',(origin_key,)).fetchone()
                    current=robots and robots['robots_checked_at'] and datetime.fromisoformat(robots['robots_checked_at'])>datetime.now(UTC)-timedelta(hours=24)
                    if not current:
                        failed_robots=connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND work_kind='robots' AND (url=? OR json_extract(request_json,'$.robots_origin')=?) AND status IN ('failed','discarded')",(ident,origin+'/robots.txt',origin)).fetchone()
                        if failed_robots:
                            state['coverage']['denied_sources']+=1
                            connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE id=?",(json_text({'error':'Current robots access unavailable; page not dispatched'}),work['id']))
                            connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident));return self.job(ident,connection)
                        self._auto_enqueue(connection,ident,state,'robots',origin+'/robots.txt',{**data,'robots_origin':origin,'robots_chain':[origin+'/robots.txt']},work['priority']+1)
                        connection.execute('UPDATE index_urls SET due_at=? WHERE id=?',(utc_now() if spec.fixture else later(2),work['id']))
                        connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident));return self.job(ident,connection)
                    parser=RobotFileParser();parser.parse(read_json(robots['robots_json'],{}).get('text','').splitlines())
                    if not parser.can_fetch('Saqr-Research',work['url']):
                        state['coverage']['denied_sources']+=1
                        connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE id=?",(json_text({'error':'Source robots rules disallow this URL'}),work['id']))
                        connection.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),ident));return self.job(ident,connection)
            self.index.require_storage(connection,524288)
            connection.execute("UPDATE index_urls SET status='running' WHERE id=?",(work['id'],))
            connection.execute("UPDATE index_jobs SET status='running',lease_token=?,lease_until=?,state_json=?,updated_at=? WHERE id=?",(token,later(45),json_text(state),utc_now(),ident))
        error=None;result=None;parsed=None;waiting=False
        try:
            payload=self._auto_payload(work,state)
            result=requests.perform(ident,work['id'],token,payload)
            if result['status'] in {429,503}:
                raise ValueError('Source returned '+str(result['status'])+'; explicit safe retry required')
            if result['status'] not in {200,206} and not (work['work_kind'] in {'robots','probe'} and result['status'] in {404,410}) and not (work['work_kind'] in {'page','robots'} and result['status'] in {301,302,303,307,308}):
                raise ValueError('Source returned HTTP '+str(result['status']))
            parsed=self._auto_parse(work,state,result)
            # Only validated immutable ranges may be reused by another checkpoint.
            requests._cache(payload,result,spec.fixture,state['recipe']['cache_bytes'])
        except WaitingForOrigin:waiting=True
        except Exception as exc:error=type(exc).__name__+': '+str(exc)[:300]
        with self.database.transaction() as connection:
            current=dict(connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone())
            if current['lease_token']!=token:return self.job(ident,connection)
            usage=read_json(current['usage_json']);usage['elapsed_seconds']+=monotonic()-started
            try:
                from saqr.controls.operations import RuntimeControl
                RuntimeControl(self.database).guard_worker_batch()
                requests.admitted(connection,current,token)
                if work['work_kind'] in {'page','robots','sitemap'}:self._auto_admit_site(profile,state,work['url'],data,connection)
                admitted=True
            except ValueError:admitted=False
            status='queued'
            work_status='queued' if waiting else 'failed' if error else 'inspected' if admitted else 'discarded'
            if admitted and parsed is not None and not error and not waiting:
                from copy import deepcopy
                saved_state,saved_usage=deepcopy(state),deepcopy(usage)
                connection.execute('SAVEPOINT automatic_result')
                try:
                    self._auto_apply(connection,ident,state,profile,spec,work,parsed,usage)
                    connection.execute('RELEASE automatic_result')
                except (ValueError,KeyError,TypeError) as exc:
                    connection.execute('ROLLBACK TO automatic_result');connection.execute('RELEASE automatic_result')
                    state,usage=saved_state,saved_usage
                    error='Source result rejected: '+str(exc)[:240];work_status='failed'
            if error:usage['failures']+=1;status='partial'
            # A fully received unsupported page is a failed item, not authority
            # to enlarge its allowance or abandon other admitted work. Unknown
            # usage, changed admissions and metadata identity errors still stop.
            content_rejections=('Selected archived page exceeds its allowance',
                'Decoded public page exceeds its allowance or is truncated',
                'Public page exceeds its text allowance','Public source has no useful readable text',
                'Public reader accepts HTML or plain text only','Unsupported public page encoding',
                'Collection response exceeds its reservation')
            if error and admitted and result is not None and work['work_kind'] in {'archive','page'} and any(note in error for note in content_rejections):
                status='queued'
                state['coverage']['failed_content_items']=state['coverage'].get('failed_content_items',0)+1
            if state['recipe'].get('strategy') and admitted and error and work['work_kind'] in {'page','robots','sitemap'}:
                # Ordinary unreadable/denied public work consumes its reservation and settles once.
                # Identity/admission failures do not take this path, and uncertain GETs never replay.
                recoverable=('Source returned HTTP ','Source returned 429','Source returned 503',
                    'Robots redirect ', 'Robots content ',
                    'Collection response exceeds its reservation','Collection request exceeded total time',
                    'ConnectTimeout','ReadTimeout','ConnectError','gaierror','SSLError','CERTIFICATE_VERIFY_FAILED','NameResolutionError','ParseError','Unsafe or oversized sitemap','Unsupported sitemap root','Public source has no useful readable text',
                    'Public reader accepts HTML or plain text only','Public page exceeds','Decoded public page exceeds')
                if any(reason in error for reason in recoverable):
                    status='queued';state['coverage']['failed_content_items']=state['coverage'].get('failed_content_items',0)+1
            if state['recipe'].get('strategy') and admitted and error and 'Reviewed source markers changed' in error and data.get('hub_profile'):
                quarantined=state.setdefault('quarantined_hubs',[])
                if data['hub_profile'] not in quarantined:quarantined.append(data['hub_profile'])
                connection.execute("UPDATE index_urls SET status='discarded',result_json=? WHERE job_id=? AND status='queued' AND json_extract(request_json,'$.hub_profile')=?",(json_text({'error':'Reviewed hub quarantined; source review required'}),ident,data['hub_profile']))
                state['coverage']['cutoffs'].append('One reviewed hub quarantined after content-marker change')
                status='queued'
            if not admitted:status=current['status'] if current['status'] in {'paused','stopped'} else 'partial'
            if error and 'stage byte allowance' in error:
                # Preserve other lanes' allocations; settle them, but retain a partial outcome.
                stage='catalogue' if work['work_kind'] in {'releases','probe','seek','sample','cdx'} else 'archive' if work['work_kind']=='archive' else 'live'
                state['coverage']['cutoffs'].append(stage+' stage byte allowance exhausted')
                kinds={'catalogue':('releases','probe','seek','sample','cdx'),'archive':('archive',),'live':('page','robots')}[stage]
                for kind in kinds:connection.execute("UPDATE index_urls SET status='discarded',result_json=? WHERE job_id=? AND status='queued' AND work_kind=?",(json_text({'error':error}),ident,kind))
                status='queued'
            if waiting:connection.execute('UPDATE index_urls SET due_at=? WHERE id=?',(utc_now() if spec.fixture else later(2),work['id']))
            if result and result['status'] in {429,503}:
                from email.utils import parsedate_to_datetime
                value=result['headers'].get('retry-after','')
                try:delay=int(value) if value.isdigit() else max(2,(parsedate_to_datetime(value)-datetime.now(UTC)).total_seconds())
                except (ValueError,TypeError):delay=60
                origin=urlunsplit((*urlsplit(work['url'])[:2],'','',''));key=('fixture:' if spec.fixture else 'live:')+origin
                connection.execute('UPDATE index_origins SET next_at=MAX(next_at,?) WHERE origin=?',(later(min(86400,max(2,delay))),key))
            connection.execute('UPDATE index_urls SET status=?,result_json=? WHERE id=?',(work_status,json_text({'error':error or (None if admitted else 'Late result discarded'),'bytes':len(result['body']) if result else None,**({'diagnostics':parsed.get('diagnostics',[])} if isinstance(parsed,dict) and work['work_kind']=='archive' else {})}),work['id']))
            connection.execute('UPDATE index_jobs SET status=?,reason=?,state_json=?,usage_json=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE id=?',(status,error or ('' if admitted else 'Late result fenced by current controls'),json_text(state),json_text(usage),utc_now(),ident))
            self.index.event(connection,'automatic_checkpoint',{'kind':work['work_kind'],'status':status,'error':error},actor=current['actor'],job_id=ident)
        return self.job(ident)

    def _auto_payload(self, work, state):
        from saqr.integrations.search import common_crawl_catalogue as cat
        data=read_json(work['request_json']);kind=work['work_kind']
        if kind=='releases':return {'kind':'releases','url':work['url'],'max_bytes':524288}
        if kind=='probe':return {'kind':'summary','url':work['url'],'offset':0,'length':1,'max_bytes':1}
        if kind in {'seek','sample'}:
            info=state['catalogues'][data['crawl']]
            if kind=='seek':start,length=cat.seek_request(data['seek'],info['size'])
            else:
                start=max(0,data['point']-cat.WINDOW//2);length=min(cat.WINDOW,info['size']-start)
            return {'kind':'summary','url':work['url'],'offset':start,'length':length,'max_bytes':length,
                    'identity':info['identity'],'etag':info.get('etag'),'modified':info.get('modified'),'total':info['size']}
        if kind=='cdx':
            info=state['catalogues'][data['crawl']]
            return {'kind':'cdx','url':work['url'],'offset':data['offset'],'length':data['length'],'max_bytes':data['length'],
                    'identity':info['identity']}
        if kind=='archive':
            return {'kind':'archive','url':work['url'],'offset':data['offset'],'length':data['length'],'max_bytes':data['length'],
                    'identity':json_digest(data)}
        return {'kind':'robots' if kind=='robots' else 'page','url':work['url'],'max_bytes':512000 if kind=='robots' else 350000}

    def _auto_parse(self, work, state, result):
        import re
        from saqr.integrations.search import common_crawl_catalogue as cat
        from saqr.contracts.supplier_index import AutomaticDiscovery
        kind=work['work_kind'];data=read_json(work['request_json']);body=result['body'];headers=result['headers']
        payload=self._auto_payload(work,state)
        if kind=='probe' and result['status'] in {404,410}:return {'unavailable':True}
        if 'offset' in payload:
            match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',headers.get('content-range',''))
            if result['status']!=206 or not match or (int(match[1]),int(match[2]))!=(payload['offset'],payload['offset']+payload['length']-1) or len(body)!=payload['length']:
                raise ValueError('Range differs from frozen collection selection')
            if int(match[2])>=int(match[3]):raise ValueError('Range exceeds declared source size')
            if payload.get('total') and int(match[3])!=payload['total']:raise ValueError('Catalogue size changed during selection')
            if payload.get('etag') and headers.get('etag')!=payload['etag']:raise ValueError('Catalogue identity changed during selection')
            if not payload.get('etag') and payload.get('modified') and headers.get('last-modified')!=payload['modified']:raise ValueError('Catalogue modification identity changed')
        if kind=='releases':return cat.releases(body,min(3,state['recipe']['recent_crawls']+1))
        if kind=='probe':
            if not headers.get('etag') and not headers.get('last-modified'):raise ValueError('Catalogue has no stable file identity')
            size=int(match[3])
            if not 0<size<2**40:raise ValueError('Catalogue size is outside supported bounds')
            return {'size':size,'etag':headers.get('etag'),'modified':headers.get('last-modified'),
                    'identity':json_digest([data['crawl'],size,headers.get('etag'),headers.get('last-modified')]),'bounds':{}}
        if kind=='seek':return cat.seek_result(data['seek'],body,payload['offset'],payload['total'])
        if kind=='sample':return cat.sample_block(body,payload['offset'],payload['total'],data['point'],data['prefix'],data['first'])
        if kind=='cdx':return cat.captures(body,data['crawl'],AutomaticDiscovery.model_validate(state['recipe']))
        if kind=='archive':
            from saqr.integrations.search.reader import parse_collection_archive
            return parse_collection_archive(body,terms=state['terms'],expected=data,diagnostics=True) if state['recipe'].get('strategy') else parse_collection_archive(body,terms=state['terms'],expected=data)
        if kind=='sitemap':
            from saqr.workflows.focused_discovery import sitemap_urls
            return sitemap_urls(body,work['url'])
        if kind=='robots':
            if result['status'] in {301,302,303,307,308}:
                from saqr.workflows.focused_discovery import robots_redirect
                target,chain=robots_redirect(work['url'],headers.get('location',''),data.get('robots_chain',[]))
                return {'redirect':target,'redirect_chain':chain}
            text='User-agent: *\nAllow: /' if result['status'] in {404,410} else body.decode('utf-8',errors='replace')
            if result['status']==200 and (headers.get('content-type','').split(';')[0].strip().lower() not in {'','text/plain'} or re.search(r'<(?:html|!doctype)',text,re.I)):
                raise ValueError('Robots content is not a plain-text policy')
            return {'text':text}
        if result['status'] in {301,302,303,307,308}:
            from urllib.parse import urljoin
            return {'documents':[],'links':[public_url(urljoin(work['url'],headers.get('location','')))]}
        from saqr.integrations.search.reader import parse_collection_page
        return parse_collection_page(body,url=work['url'],headers=headers)

    def _auto_apply(self, connection, ident, state, profile, spec, work, parsed, usage):
        from saqr.integrations.search import common_crawl_catalogue as cat
        from saqr.contracts.supplier_index import AutomaticDiscovery
        from urllib.robotparser import RobotFileParser
        kind=work['work_kind'];data=read_json(work['request_json']);recipe=state['recipe'];coverage=state['coverage']
        if kind=='releases':
            state['release_candidates']=parsed
            for crawl in parsed:self._auto_enqueue(connection,ident,state,'probe',cat.catalogue_url(crawl),{'crawl':crawl},95)
        elif kind=='probe':
            if parsed.get('unavailable'):
                coverage['unavailable_releases']=coverage.get('unavailable_releases',0)+1
                coverage['limitations'].append('Catalogue unavailable for '+data['crawl']+'; frozen supported alternatives were checked.')
                return
            if len(state['releases'])>=recipe['recent_crawls']:return
            state['releases'].append(data['crawl'])
            state['catalogues'][data['crawl']]=parsed
            for suffix in recipe['suffixes']:
                for edge,target in [('start',suffix+','),('end',suffix+'-')]:
                    self._auto_enqueue(connection,ident,state,'seek',work['url'],{'crawl':data['crawl'],'suffix':suffix,'edge':edge,'seek':{'target':target,'low':0,'high':parsed['size']}},90)
        elif kind=='seek':
            if 'position' not in parsed:
                self._auto_enqueue(connection,ident,state,'seek',work['url'],{**data,'seek':parsed},90)
            else:
                info=state['catalogues'][data['crawl']];bounds=info['bounds'].setdefault(data['suffix'],{})
                bounds[data['edge']]=parsed['position']
                if 'start' in bounds and 'end' in bounds:
                    slots=max(1,recipe['catalogue_blocks']//len(state['releases'])//len(recipe['suffixes']))
                    points=cat.sample_points(bounds['start'],bounds['end'],slots,state['sampling_seed']+data['crawl']+data['suffix'])
                    for i,point in enumerate(points):self._auto_enqueue(connection,ident,state,'sample',work['url'],{'crawl':data['crawl'],'prefix':data['suffix']+',','point':point,'first':i==0},80)
        elif kind=='sample' and parsed:
            count=connection.execute("SELECT count(*) FROM index_urls WHERE job_id=? AND work_kind='cdx'",(ident,)).fetchone()[0]
            if parsed['length']>cat.BLOCK_LIMIT:
                coverage['oversized_catalogue_blocks']=coverage.get('oversized_catalogue_blocks',0)+1
                note='Sampled catalogue block exceeds the retained 1 MiB download limit; skipped before admission'
                if note not in coverage['cutoffs']:coverage['cutoffs'].append(note)
            elif count>=recipe['catalogue_blocks']:
                coverage['cutoffs'].append('Catalogue block allowance reached')
            else:
                block={k:parsed[k] for k in ('part','offset','length')}
                self._auto_enqueue(connection,ident,state,'cdx',cat.catalogue_url(data['crawl'],parsed['part']),{**block,'crawl':data['crawl']},70)
        elif kind=='cdx':
            rows,count=parsed;coverage['catalogue_blocks_inspected']+=1;coverage['capture_rows_inspected']+=count
            before=len(state['candidates'])+len(rows)
            state['candidates']=cat.select_candidates(state['candidates']+rows,AutomaticDiscovery.model_validate(recipe),state['sampling_seed'])
            coverage['candidate_rows_considered']=coverage.get('candidate_rows_considered',0)+len(rows)
            coverage['candidate_selection_limited']=before>len(state['candidates'])
        elif kind=='sitemap':
            coverage['sitemaps_inspected']=coverage.get('sitemaps_inspected',0)+1
            from saqr.workflows.focused_discovery import prioritized_links
            if parsed['nested']:
                for target in sorted(parsed['urls'],key=lambda u:('page' not in u.casefold(),u))[:1]:
                    if work['depth']<1:self._auto_enqueue(connection,ident,state,'sitemap',target,data,75,parent=work['url'],depth=work['depth']+1)
            else:
                for target in prioritized_links(work['url'],parsed['urls'],{},state['terms'])[:20]:
                    from saqr.workflows.focused_discovery import link_priority
                    self._auto_enqueue(connection,ident,state,'page',target,{},link_priority(target,'',state['terms']),parent=work['url'],depth=1)
        elif kind=='robots':
            if parsed.get('redirect'):
                origin=data.get('robots_origin') or urlunsplit((*urlsplit(work['url'])[:2],'','',''))
                try:
                    self._auto_admit_site(profile,state,origin+'/robots.txt',data,connection)
                    self._auto_admit_site(profile,state,parsed['redirect'],data,connection)
                except ValueError as exc:raise ValueError('Robots redirect rejected: '+str(exc)) from None
                self._auto_enqueue(connection,ident,state,'robots',parsed['redirect'],
                    {**data,'robots_origin':origin,'robots_chain':parsed['redirect_chain']},work['priority']+1,parent=work['url'])
                coverage['robots_redirects']=coverage.get('robots_redirects',0)+1
                self.index.require_storage(connection,131072+len(json_text(state).encode())*8)
                return
            if recipe.get('strategy'):
                from urllib.parse import urljoin
                candidates=[line.split(':',1)[1].strip() for line in parsed['text'].splitlines() if line.lower().startswith('sitemap:')]
                for target in candidates[:1]:
                    try:target=public_url(urljoin(work['url'],target))
                    except ValueError:continue
                    if urlsplit(target).hostname==urlsplit(work['url']).hostname:
                        self._auto_enqueue(connection,ident,state,'sitemap',target,data,75,parent=work['url'])
            origin=data.get('robots_origin') or urlunsplit((*urlsplit(work['url'])[:2],'','',''));key=('fixture:' if spec.fixture else 'live:')+origin
            parsed={**parsed,'source_url':work['url'],'redirect_chain':data.get('robots_chain',[work['url']])}
            parser=RobotFileParser();parser.parse(parsed['text'].splitlines())
            delay=parser.crawl_delay('Saqr-Research') or parser.crawl_delay('*') or 2
            rate=parser.request_rate('Saqr-Research') or parser.request_rate('*')
            if rate:delay=max(delay,rate.seconds/max(1,rate.requests))
            connection.execute('UPDATE index_origins SET robots_json=?,robots_checked_at=?,next_at=MAX(next_at,?) WHERE origin=?',
                               (json_text(parsed),utc_now(),utc_now() if spec.fixture else later(max(2,delay)),key))
        elif kind in {'archive','page'}:
            state['phase']='archive_reading' if kind=='archive' else 'current_checks'
            documents=(parsed['documents'] if isinstance(parsed,dict) else parsed) if kind=='archive' else parsed['documents']
            links=[] if kind=='archive' else parsed['links']
            if kind=='archive' and isinstance(parsed,dict):
                diagnostics=parsed.get('diagnostics',[])
                for item in diagnostics:
                    reason=item['reason'];coverage.setdefault('archive_outcomes',{})[reason]=coverage.setdefault('archive_outcomes',{}).get(reason,0)+1
                # Only a fully identity-validated, safely decoded nonmatch can request an independent current check.
                if not documents and any(d['reason'] in {'empty_extraction','no_service_terms'} for d in diagnostics):
                    self._auto_enqueue(connection,ident,state,'page',data['target'],{'capture':data},80,parent=data['target'])
            if data.get('seed'):
                hub=self.index.profile(data['hub_profile'],connection,version=data['hub_version']) if data.get('hub_profile') else profile
                if not spec.fixture and not hub.required_markers:raise ValueError('Live hub needs reviewed content markers')
                if any(marker.casefold() not in doc['text'].casefold() for doc in documents for marker in hub.required_markers):
                    raise ValueError('Reviewed source markers changed; import quarantined')
            source=self.index.profile(data['hub_profile'],connection,version=data['hub_version']) if data.get('hub_profile') else profile
            admission=self.index.admission_version(source,AutomaticDiscovery.model_validate(recipe))
            for doc in documents:
                links+=doc.pop('links',[])
                if recipe.get('strategy') and not data.get('seed') and not any(t.casefold() in doc['text'].casefold() for t in state['terms']):
                    coverage['irrelevant_pages']=coverage.get('irrelevant_pages',0)+1
                    continue
                doc.update(scope_hint=profile.area,discovery={'job_id':ident,'selector_version':state['selector_version'],'recipe_version':recipe['version'],
                    'admission_version':admission,'route':'archive' if kind=='archive' else 'hub' if data.get('seed') else 'current_original' if data.get('capture') else 'observed_link',
                    'parent_url':work['parent_url'],'crawl':data.get('crawl') or (data.get('capture') or {}).get('crawl'),'capture_target':data.get('target')},parent_url=work['parent_url'])
                if kind=='page':
                    doc['family']='directory' if data.get('seed') or data.get('hub_profile') else 'supplier'
                    for line in doc['text'].splitlines():
                        if any(t.casefold() in line.casefold() for t in recipe['location_terms']) and any(t.casefold() in line.casefold() for t in state['terms']):
                            # This remains exact text for later interpretation, not qualification.
                            if len(line)<=1600:doc['service_area_evidence']=line
                            break
                before_company=connection.execute('SELECT count(*) FROM index_suppliers WHERE fixture=?',(int(spec.fixture),)).fetchone()[0]
                previous=connection.execute('SELECT id FROM index_documents WHERE source_id=? AND url=? AND current=1',(source.id,doc['url'])).fetchone()
                doc_id=self.index.publish(source.id,doc,connection=connection,source_version=source.version)
                usage['published']+=1
                coverage['duplicates']+=int(bool(previous and previous['id']==doc_id))
                coverage['new_companies']+=connection.execute('SELECT count(*) FROM index_suppliers WHERE fixture=?',(int(spec.fixture),)).fetchone()[0]-before_company
                coverage['archived_leads' if kind=='archive' else 'current_pages']+=1
                if kind=='archive':self._auto_enqueue(connection,ident,state,'page',doc['url'],{'capture':data},40,parent=doc['url'])
            relevant=any(t.casefold() in doc['text'].casefold() for doc in documents for t in state['terms'])
            if (relevant or not documents) and work['depth']<spec.max_depth:
                if recipe.get('strategy'):
                    from saqr.workflows.focused_discovery import prioritized_links
                    links=prioritized_links(work['url'],links,parsed.get('link_labels',{}) if isinstance(parsed,dict) else {},state['terms'])
                for url in list(dict.fromkeys(links))[:20]:
                    next_data={}
                    if data.get('hub_profile') and urlsplit(url).hostname==urlsplit(work['url']).hostname:
                        next_data={'hub_profile':data['hub_profile'],'hub_version':data['hub_version'],'hub_follow':True}
                    priority=35
                    if recipe.get('strategy'):
                        from saqr.workflows.focused_discovery import link_priority
                        priority=link_priority(url,parsed.get('link_labels',{}).get(url,''),state['terms'])
                    self._auto_enqueue(connection,ident,state,'page',url,next_data,priority,parent=work['url'],depth=work['depth']+1)
        self.index.require_storage(connection,131072+len(json_text(state).encode())*8)

    def next_job(self, *, fixture=False):
        now=utc_now()
        row=self.database.fetch_one("""SELECT j.id FROM index_jobs j
            WHERE j.status IN ('queued','running') AND json_extract(j.input_json,'$.fixture')=?
            AND (j.lease_until IS NULL OR j.lease_until<=?)
            AND (j.deadline<=? OR EXISTS (SELECT 1 FROM index_urls u WHERE u.job_id=j.id
                AND (u.status='running' OR (u.status='queued' AND (u.due_at IS NULL OR u.due_at<=?))))
                OR NOT EXISTS (SELECT 1 FROM index_urls u WHERE u.job_id=j.id AND u.status='queued'))
            ORDER BY j.updated_at,j.rowid LIMIT 1""",(int(fixture),now,now,now))
        return row['id'] if row else None

    def items(self, ident, *, offset=0, limit=50):
        self.job(ident)
        if not 0<=offset<=100000 or not 1<=limit<=100:raise ValueError('Invalid discovery page bounds')
        rows=self.database.fetch_all('SELECT id,url,parent_url,work_kind,status,attempts,request_json,result_json FROM index_urls WHERE job_id=? ORDER BY rowid LIMIT ? OFFSET ?',(ident,limit,offset))
        for row in rows:
            row['selection']=read_json(row.pop('request_json'));row['result']=read_json(row.pop('result_json'))
            row['receipt_count']=self.database.fetch_one('SELECT count(*) AS n FROM index_requests WHERE work_id=?',(row['id'],))['n']
            receipts=self.database.fetch_all('SELECT attempt,kind,status,usage_known,reserved_json,charged_json,created_at,completed_at FROM index_requests WHERE work_id=? ORDER BY attempt DESC LIMIT 10',(row['id'],))
            for receipt in receipts:
                receipt['reserved']=read_json(receipt.pop('reserved_json'));receipt['charged']=read_json(receipt.pop('charged_json'))
            row['receipts']=receipts;row['receipt_history_limited']=row['receipt_count']>len(receipts)
        return {'items':rows,
                'offset':offset,'next_offset':offset+limit if len(rows)==limit else None,
                'total':self.database.fetch_one('SELECT count(*) AS n FROM index_urls WHERE job_id=?',(ident,))['n']}
