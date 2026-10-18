"""Finite collection jobs in the existing database; never sends mail or calls models."""
from datetime import UTC, datetime, timedelta
from pathlib import Path
import hashlib
import gzip
from decimal import Decimal
from urllib.parse import urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from saqr.contracts.supplier_index import CollectionJob, PublicDocument
from saqr.integrations.search.common_crawl import archive_url, records
from saqr.integrations.search.public_web import public_url
from saqr.storage.database import json_text,read_json,utc_now
from saqr.storage.repository import new_id
from saqr.storage.supplier_index import SupplierIndex


def later(seconds): return (datetime.now(UTC)+timedelta(seconds=seconds)).isoformat()


class SupplierCollection:
    def __init__(self,database,*,reader=None,archive_fetch=None):
        self.database=database;self.index=SupplierIndex(database)
        self.reader=reader;self.archive_fetch=archive_fetch

    def start(self,payload,*,actor):
        job=CollectionJob.model_validate(payload)
        with self.database.transaction() as connection:
            config_id,config=self.index.configuration(connection)
            if config_id != job.expected_config_id: raise ValueError('Operating configuration changed; refresh before collection')
            profile=self.index.profile(job.source_id,connection)
            if profile.fixture != job.fixture: raise ValueError('Fixture and recorded collection must remain separate')
            if not job.fixture and (not config.collection or not config.live_approved): raise ValueError('Live collection is disabled')
            if not job.fixture and profile.kind=='trusted_hub' and not profile.required_markers:raise ValueError('Live hub collection needs reviewed content markers to detect source changes')
            if (profile.category,profile.area,profile.language)!=(config.category,config.area,config.language): raise ValueError('Source is outside the active collection scope')
            existing=connection.execute('SELECT * FROM index_jobs WHERE request_key=?',(job.request_key,)).fetchone()
            if existing:
                if read_json(existing['input_json'])!=job.model_dump(): raise ValueError('Job key already belongs to different work')
                return self.job(existing['id'],connection)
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
            ident=new_id('index_job'); now=utc_now()
            connection.execute('INSERT INTO index_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (ident,job.request_key,profile.id,profile.version,config_id,config.budget_window or 'fixture',actor,'queued',json_text(job.model_dump()),
                 json_text({'requests':0,'bytes':0,'published':0,'failures':0,'reserved_bytes':0,'elapsed_seconds':0,'cost_aed':'0','reserved_cost_aed':'0'}),None,None,later(job.seconds),'',now,now))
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
                self.index.profile(row['source_id'],connection,version=row['source_version'])
                # Explicit safe-GET retries stay bounded and keep all uncertain reservations.
                connection.execute("UPDATE index_urls SET status='queued' WHERE job_id=? AND status='failed' AND attempts<3 AND (json_extract(result_json,'$.error') LIKE '%Timeout%' OR json_extract(result_json,'$.error') LIKE '%Interrupted%' OR json_extract(result_json,'$.error') LIKE '%Connect%' OR json_extract(result_json,'$.error') LIKE '%503%' OR json_extract(result_json,'$.error') LIKE '%429%')",(ident,))
                if not connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND status='queued'",(ident,)).fetchone():
                    raise ValueError('No eligible queued work remains; inspect the recorded failures')
            connection.execute('UPDATE index_jobs SET status=?,reason=?,updated_at=? WHERE id=?',
                ('queued' if action=='resume' else 'paused' if action=='pause' else 'stopped',reason,utc_now(),ident))
            self.index.event(connection,'collection_'+action,{'reason':reason},actor=actor,job_id=ident)
        return self.job(ident)

    def step(self,ident):
        from time import monotonic
        started=monotonic();token=new_id('collection_lease')
        with self.database.transaction() as connection:
            row=connection.execute('SELECT * FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if not row:raise KeyError('Collection job not found')
            if row['status'] not in {'queued','running'}:return self.job(ident,connection)
            if row['lease_until'] and row['lease_until']>utc_now():return self.job(ident,connection)
            if connection.execute("SELECT 1 FROM index_urls WHERE job_id=? AND status='running'",(ident,)).fetchone():
                # A lost result retains its reservation. Explicit review is required.
                connection.execute("UPDATE index_jobs SET status='partial',reason='Interrupted collection; reserved usage retained',lease_token=NULL,lease_until=NULL WHERE id=?",(ident,))
                connection.execute("UPDATE index_urls SET status='failed',result_json=? WHERE job_id=? AND status='running'",(json_text({'error':'Interrupted safe GET; explicit review required'}),ident))
                return self.job(ident,connection)
            config_id,config=self.index.configuration(connection)
            usage=read_json(row['usage_json']);spec=CollectionJob.model_validate({**read_json(row['input_json']),**usage.get('limits',{})})
            try:
                profile=self.index.profile(row['source_id'],connection,version=row['source_version'])
                if config_id!=row['config_id'] or (not spec.fixture and (not config.collection or not config.live_approved)):
                    raise ValueError('Collection configuration changed or disabled')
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
            try:self.index.require_storage(connection, 1179648)
            except ValueError as exc:
                connection.execute("UPDATE index_jobs SET status='partial',reason=?,updated_at=? WHERE id=?",(str(exc),utc_now(),ident))
                return self.job(ident,connection)
            totals=connection.execute('SELECT usage_json FROM index_jobs WHERE budget_window=? AND json_extract(input_json,\'$.fixture\')=?',(row['budget_window'],int(spec.fixture))).fetchall()
            all_usage=[read_json(r[0]) for r in totals]
            remaining=min(spec.max_bytes-usage['bytes']-usage['reserved_bytes'],config.window_bytes-sum(u.get('bytes',0)+u.get('reserved_bytes',0) for u in all_usage))
            limiting='elapsed time' if row['deadline']<=utc_now() else 'job request count' if usage['requests']>=spec.max_requests else 'fetched bytes' if remaining<=0 else 'maintenance-window requests' if sum(u['requests'] for u in all_usage)>=config.window_requests else None
            if limiting:
                connection.execute("UPDATE index_jobs SET status='partial',reason=? WHERE id=?",('Collection allowance exhausted: '+limiting,ident));return self.job(ident,connection)
            origin=urlunsplit((*urlsplit(urlrow['url'])[:2],'','',''))
            origin_key=('fixture:' if spec.fixture else 'live:')+origin
            originrow=connection.execute('SELECT * FROM index_origins WHERE origin=?',(origin_key,)).fetchone()
            if originrow and (originrow['next_at']>utc_now() or (originrow['lease_until'] and originrow['lease_until']>utc_now())):return self.job(ident,connection)
            robots_current=bool(originrow and originrow['robots_checked_at'] and datetime.fromisoformat(originrow['robots_checked_at'])>datetime.now(UTC)-timedelta(hours=24))
            required_bytes=0 if profile.kind=='wider_web_archive' else 862000 if spec.fixture else 350000 if robots_current else 512000
            if remaining<required_bytes:
                connection.execute("UPDATE index_jobs SET status='partial',reason='Byte allowance cannot cover the next bounded read' WHERE id=?",(ident,));return self.job(ident,connection)
            reserve=min(remaining,8388608 if profile.kind=='wider_web_archive' else required_bytes)
            request_reserve=2 if spec.fixture and profile.kind!='wider_web_archive' else 1
            cost_reserve=Decimal(0) if spec.fixture else config.request_cost_aed*request_reserve+config.mib_cost_aed*Decimal(reserve)/1048576
            total_cost=sum((Decimal(u.get('cost_aed','0'))+Decimal(u.get('reserved_cost_aed','0')) for u in all_usage),Decimal(0))
            if not spec.fixture and total_cost+cost_reserve>config.maintenance_budget_aed:
                connection.execute("UPDATE index_jobs SET status='partial',reason='Maintenance monetary allowance exhausted' WHERE id=?",(ident,));return self.job(ident,connection)
            if usage['requests']+request_reserve>spec.max_requests or sum(u['requests'] for u in all_usage)+request_reserve>config.window_requests:
                connection.execute("UPDATE index_jobs SET status='partial',reason='Request allowance exhausted' WHERE id=?",(ident,));return self.job(ident,connection)
            usage['requests']+=request_reserve;usage['reserved_bytes']+=reserve
            usage['reserved_cost_aed']=str(Decimal(usage.get('reserved_cost_aed','0'))+cost_reserve)
            connection.execute("INSERT INTO index_origins(origin,next_at,lease_token,lease_until) VALUES (?,?,?,?) ON CONFLICT(origin) DO UPDATE SET next_at=excluded.next_at,lease_token=excluded.lease_token,lease_until=excluded.lease_until",(origin_key,later(2),token,later(45)))
            connection.execute("UPDATE index_urls SET status='running',attempts=attempts+1 WHERE id=?",(urlrow['id'],))
            connection.execute("UPDATE index_jobs SET status='running',lease_token=?,lease_until=?,usage_json=? WHERE id=?",(token,later(45),json_text(usage),ident))
        documents=[];links=[];error=None;fetched=0;actual_requests=1;deferred=False;archive_partial=False;bytes_known=False
        try:
            if profile.kind=='wider_web_archive':
                if self.archive_fetch is None:
                    from saqr.integrations.search.reader import fetch_archive
                    fetch=fetch_archive
                else:fetch=self.archive_fetch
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
                else:result=reader.execute('read',url=urlrow['url'])
                links=result.get('links',[])
                for source in result.get('sources',[]):
                    fetched+=result.get('response_bytes',len(source.get('original_text',source['text']).encode()))
                    documents.append({'url':source['url'],'title':source['title'],'text':source['text'],
                        'original_text':source.get('original_text',''),'captured_at':utc_now(),'checked_at':utc_now(),
                        'extractor':source.get('extractor','recorded-public-text-v1'),
                        'supplier_name':source.get('supplier_name',''),'supplier_website':source.get('supplier_website',''),
                        'parent_url':urlrow['parent_url'],'family':profile.family if urlsplit(source['url']).hostname in set(profile.allowed_hosts)|{urlsplit(u).hostname for u in profile.seed_urls} else 'supplier'})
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
            try:self.index.profile(profile.id,connection,version=profile.version)
            except ValueError:admitted=False
            if fetched>reserve:error='Response exceeds reserved byte allowance'
            if error:usage['failures']+=1
            if error and not bytes_known:
                # Retain the complete reserved bound when byte usage is uncertain.
                pass
            else:
                usage['reserved_bytes']-=reserve;usage['bytes']+=fetched
                usage['requests']-=request_reserve-actual_requests
                usage['reserved_cost_aed']=str(Decimal(usage.get('reserved_cost_aed','0'))-cost_reserve)
                actual_cost=Decimal(0) if spec.fixture else config.request_cost_aed*actual_requests+config.mib_cost_aed*Decimal(fetched)/1048576
                usage['cost_aed']=str(Decimal(usage.get('cost_aed','0'))+actual_cost)
            if admitted and (not error or archive_partial) and current['deadline']>utc_now():
                try:self.index.require_storage(connection, 131072 + sum(len(json_text(d).encode())*8 for d in documents) + min(100,len(links))*16384)
                except ValueError as exc:error=str(exc)
                if not error or (archive_partial and not str(error).startswith('Index storage')):
                    for doc in documents:
                        try:
                            if any(marker.casefold() not in doc['text'].casefold() for marker in profile.required_markers):
                                raise ValueError('Reviewed source markers changed; import quarantined')
                            self.index.publish(profile.id,doc,connection=connection,source_version=profile.version);usage['published']+=1
                        except ValueError as exc:
                            error='Source record rejected: '+str(exc)[:200];usage['failures']+=1
                    relevant=any(term.casefold() in doc['text'].casefold() for doc in documents for term in profile.terms)
                    if relevant and not error and urlrow['depth']<spec.max_depth:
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
            status='partial' if error or not admitted or current['deadline']<=utc_now() else 'queued'
            if current['status'] in {'paused','stopped'}:status=current['status']
            connection.execute('UPDATE index_urls SET status=?,result_json=? WHERE id=?',('failed' if error else 'queued' if deferred and admitted else 'inspected' if admitted else 'discarded',json_text({'error':error,'documents':len(documents),'bytes':fetched}),urlrow['id']))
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
