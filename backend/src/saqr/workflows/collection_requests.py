"""One collection HTTP attempt: reserve, dispatch, settle; never reset usage."""
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from saqr.controls.budget import (exact_sum,exact_difference,collection_charge,policy_binding,OperatingAccountingError)
import hashlib
import json
import os
from urllib.parse import urlsplit, urlunsplit
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id
from saqr.integrations.search.common_crawl_catalogue import collection_url


class WaitingForOrigin(ValueError):
    pass


class CollectionRequests:
    def __init__(self, index, *, fetch=None):
        self.index, self.database, self.fetch = index, index.database, fetch

    def admitted(self, connection, row, token):
        from saqr.contracts.supplier_index import CollectionJob
        from saqr.workflows.research_authorization import collection_guard
        collection_guard(self.database,row['id'],connection)
        spec=CollectionJob.model_validate(read_json(row['input_json']))
        config_id, config=self.index.configuration(connection)
        self.index.profile(row['source_id'],connection,version=row['source_version'])
        if row['status']!='running' or row['lease_token']!=token or not row['lease_until'] or row['lease_until']<=utc_now() or row['deadline']<=utc_now():
            raise ValueError('Collection request lease or deadline changed')
        if config_id!=row['config_id'] or (not spec.fixture and (not config.enabled or not config.collection or not config.live_approved or not config.automatic_discovery.enabled)):
            raise ValueError('Collection configuration changed or disabled')
        if not spec.fixture:
            config.require_operating_prices()
            if read_json(row['state_json']).get('operating_policy')!=policy_binding([config.request_cost_aed,config.mib_cost_aed]):
                raise OperatingAccountingError('original_collection_policy_mismatch')
        return spec, config

    def perform(self, job_id, work_id, token, payload):
        payload={**payload,'url':collection_url(payload['url'],payload['kind'])}
        stage='catalogue' if payload['kind'] in {'releases','summary','cdx'} else 'archive' if payload['kind']=='archive' else 'live'
        cap=payload['max_bytes']
        if not 0<cap<=8388608:raise ValueError('Request reservation is outside its bound')
        with self.database.transaction() as connection:
            row=dict(connection.execute('SELECT * FROM index_jobs WHERE id=?',(job_id,)).fetchone())
            spec,config=self.admitted(connection,row,token)
            if spec.fixture and self.fetch is None:raise ValueError('Injected offline catalogue/page loader required; network fallback forbidden')
            recipe=read_json(row['state_json'])['recipe']
            self.index.require_storage(connection,131072)
            cache=self._cached(payload,spec.fixture,recipe['cache_bytes'])
            if cache is not None:
                usage=read_json(row['usage_json']);usage['cache_hits']=usage.get('cache_hits',0)+1
                connection.execute('UPDATE index_jobs SET usage_json=? WHERE id=?',(json_text(usage),job_id))
                return cache
            usage=read_json(row['usage_json'])
            limits={**spec.model_dump(),**usage.get('limits',{})}
            all_usage=[read_json(r[0]) for r in connection.execute("SELECT usage_json FROM index_jobs WHERE budget_window=? AND json_extract(input_json,'$.fixture')=?",(row['budget_window'],int(spec.fixture)))]
            if usage['requests']>=limits['max_requests'] or sum(u['requests'] for u in all_usage)>=config.window_requests:
                raise ValueError('Collection request allowance exhausted')
            if usage['bytes']+usage['reserved_bytes']+cap>limits['max_bytes'] or sum(u.get('bytes',0)+u.get('reserved_bytes',0) for u in all_usage)+cap>config.window_bytes:
                raise ValueError('Collection byte allowance cannot cover the next request')
            stages=usage.setdefault('stages',{})
            used=stages.setdefault(stage,{'bytes':0,'reserved_bytes':0,'requests':0})
            if used['bytes']+used['reserved_bytes']+cap>recipe[stage+'_bytes']:
                raise ValueError(stage.title()+' stage byte allowance exhausted')
            origin=urlunsplit((*urlsplit(payload['url'])[:2],'','',''))
            origin_key=('fixture:' if spec.fixture else 'live:')+origin
            existing=connection.execute('SELECT * FROM index_origins WHERE origin=?',(origin_key,)).fetchone()
            if existing and (existing['next_at']>utc_now() or (existing['lease_until'] and existing['lease_until']>utc_now())):
                raise WaitingForOrigin(existing['next_at'])
            pricing=policy_binding() if spec.fixture else read_json(row['state_json'])['operating_policy']
            if any(u.get('accounting_error') for u in all_usage):raise OperatingAccountingError('held_collection_accounting')
            if any(u.get('accounting_overrun') for u in all_usage):raise OperatingAccountingError('collection_overrun_review_required')
            cost=Decimal(0) if spec.fixture else collection_charge(*pricing['rates'],1,cap)
            total=exact_sum(v for u in all_usage for v in (u.get('cost_aed'),u.get('reserved_cost_aed')))
            if not spec.fixture and exact_sum([total,cost])>config.maintenance_budget_aed:raise ValueError('Collection monetary allowance exhausted')
            next_reserved=str(exact_sum([usage.get('reserved_cost_aed','0'),cost]))
            usage['requests']+=1;usage['reserved_bytes']+=cap
            usage['reserved_cost_aed']=next_reserved
            used['reserved_bytes']+=cap;used['requests']+=1
            connection.execute('UPDATE index_jobs SET usage_json=? WHERE id=?',(json_text(usage),job_id))
            connection.execute('UPDATE index_urls SET attempts=attempts+1 WHERE id=?',(work_id,))
            attempt=connection.execute('SELECT attempts FROM index_urls WHERE id=?',(work_id,)).fetchone()[0]
            request_id=new_id('index_request')
            connection.execute('INSERT INTO index_requests VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (request_id,job_id,work_id,attempt,payload['kind'],json_text(payload),json_text({'bytes':cap,'cost_aed':str(cost),'stage':stage,'operating_policy':pricing}),'{}','running',0,token,row['config_id'],utc_now(),None))
            until=(datetime.now(UTC)+timedelta(seconds=45)).isoformat()
            next_at=utc_now() if spec.fixture else (datetime.now(UTC)+timedelta(seconds=2)).isoformat()
            connection.execute('INSERT INTO index_origins(origin,next_at,lease_token,lease_until) VALUES (?,?,?,?) ON CONFLICT(origin) DO UPDATE SET next_at=excluded.next_at,lease_token=excluded.lease_token,lease_until=excluded.lease_until',(origin_key,next_at,token,until))
        body=None
        try:
            if self.fetch is not None:result=self.fetch(payload)
            else:
                from saqr.integrations.search.reader import fetch_collection
                result=fetch_collection(payload)
            body=result['body']
            if not isinstance(body,bytes) or len(body)>cap:raise ValueError('Response exceeded reserved bytes')
            headers={str(k).lower():str(v)[:2000] for k,v in result.get('headers',{}).items() if str(k).lower() in {'content-type','content-range','etag','last-modified','location','retry-after','content-encoding'}}
            result={**result,'headers':headers}
        except Exception as exc:
            with self.database.transaction() as connection:
                receipt={'error':type(exc).__name__}
                if isinstance(body,bytes):receipt['observed_bytes']=len(body)
                connection.execute("UPDATE index_requests SET charged_json=?,status='uncertain',completed_at=? WHERE id=?",(json_text(receipt),utc_now(),request_id))
                connection.execute('UPDATE index_origins SET lease_token=NULL,lease_until=NULL WHERE origin=? AND lease_token=?',(origin_key,token))
            raise
        with self.database.transaction() as connection:
            current=dict(connection.execute('SELECT * FROM index_jobs WHERE id=?',(job_id,)).fetchone())
            usage=read_json(current['usage_json']);used=usage['stages'][stage]
            accounting_error=None
            try:
                original=read_json(connection.execute('SELECT reserved_json FROM index_requests WHERE id=?',(request_id,)).fetchone()[0])
                if original.get('operating_policy')!=pricing:raise OperatingAccountingError('original_collection_policy_mismatch')
                charged=Decimal(0) if spec.fixture else collection_charge(*pricing['rates'],1,len(body))
                reserved=exact_difference(usage['reserved_cost_aed'],cost)
                if reserved<0:raise OperatingAccountingError('reservation_underflow')
                total_charged=exact_sum([usage.get('cost_aed','0'),charged])
            except OperatingAccountingError as exc:
                accounting_error=exc;usage['accounting_error']=exc.code
                connection.execute("UPDATE index_requests SET charged_json=?,status='uncertain',completed_at=? WHERE id=?",(json_text({'bytes':len(body),'requests':1,'status':result['status'],'accounting_error':exc.code}),utc_now(),request_id))
            else:
                usage['reserved_bytes']-=cap;usage['bytes']+=len(body);used['reserved_bytes']-=cap;used['bytes']+=len(body)
                usage['reserved_cost_aed']=str(reserved)
                usage['cost_aed']=str(total_charged)
                connection.execute("UPDATE index_requests SET charged_json=?,status='received',usage_known=1,completed_at=? WHERE id=?",(json_text({'bytes':len(body),'cost_aed':str(charged),'status':result['status'],'operating_policy':pricing}),utc_now(),request_id))
            connection.execute('UPDATE index_jobs SET usage_json=? WHERE id=?',(json_text(usage),job_id))
            connection.execute('UPDATE index_origins SET lease_token=NULL,lease_until=NULL WHERE origin=? AND lease_token=?',(origin_key,token))
            # Charging survives cancellation; caching/publication cannot bypass admission.
            try:self.admitted(connection,current,token)
            except ValueError as exc:admission_error=exc
            else:admission_error=accounting_error
        if admission_error:raise admission_error
        return result

    def _cache_key(self,payload,fixture):
        # Current pages/robots and mutable release lists are never re-dated by cache.
        if payload['kind'] not in {'summary','cdx','archive'} or not payload.get('identity'):return None
        return json_digest([bool(fixture),payload])

    def _prune_cache(self, quota, *, incoming=0, replacing=None):
        folder=self.database.path.parent/'supplier-index-cache'
        paths=sorted(folder.glob('*.json'),key=lambda p:p.stat().st_mtime)
        total=sum(p.stat().st_size for p in paths)
        if replacing and replacing.exists():
            total-=replacing.stat().st_size;paths=[p for p in paths if p!=replacing]
        for path in paths:
            if total+incoming<=quota:break
            total-=path.stat().st_size;path.unlink(missing_ok=True)
        if replacing and incoming>quota:replacing.unlink(missing_ok=True)
        return folder

    def _cached(self,payload,fixture,quota):
        # Called under the existing database write lock, serializing eviction/read.
        folder=self._prune_cache(quota)
        key=self._cache_key(payload,fixture)
        if not key or not quota:return None
        path=folder/(key+'.json')
        if not path.exists():return None
        import base64,binascii
        try:
            if path.stat().st_size>2*payload['max_bytes']+16384:raise ValueError('Cached range exceeds its bound')
            record=json.loads(path.read_text());body=base64.b64decode(record.pop('body'),validate=True)
            if len(body)>payload['max_bytes'] or hashlib.sha256(body).hexdigest()!=record.pop('sha256'):
                raise ValueError('Cached range integrity check failed')
            if record.get('status')!=206 or not isinstance(record.get('headers'),dict):raise ValueError('Invalid cached response')
            return {**record,'body':body}
        except (ValueError,KeyError,TypeError,UnicodeError,binascii.Error):
            # This is disposable derived data, never canonical evidence or usage.
            path.unlink(missing_ok=True)
            return None

    def _cache(self,payload,result,fixture,quota):
        key=self._cache_key(payload,fixture)
        if not key or result['status']!=206:return
        import base64
        data=json_text({**result,'body':base64.b64encode(result['body']).decode(),'sha256':hashlib.sha256(result['body']).hexdigest()})
        size=len(data.encode())
        with self.database.transaction() as connection:
            # A withdrawn/changed source cannot use an older, larger cache quota.
            _,current=self.index.configuration(connection)
            quota=min(quota,current.automatic_discovery.cache_bytes)
            folder=self.database.path.parent/'supplier-index-cache'
            if not quota or size>quota:
                self._prune_cache(quota);return
            folder.mkdir(exist_ok=True);target=folder/(key+'.json')
            self._prune_cache(quota,incoming=size,replacing=target)
            temp=folder/(key+'.tmp-'+new_id('cache'))
            try:
                temp.write_text(data);os.replace(temp,target)
            finally:temp.unlink(missing_ok=True)
