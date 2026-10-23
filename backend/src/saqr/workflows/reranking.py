"""Bounded local reranking and durable work receipts. Ranking never grants authority."""
from copy import deepcopy
from contextlib import contextmanager
from datetime import UTC,datetime
from hashlib import sha256
from time import monotonic
import math
import re
import sqlite3
from saqr.model_service.reranking import RerankerUnavailable,local_reranker
from saqr.storage.database import read_json,json_text,utc_now
from saqr.storage.vector_index import source_id


def window(text,start,end,**extra):
    piece=text[start:end]
    return {'start':start,'end':end,'text':piece,'hash':sha256(f'{start}:{end}:{piece}'.encode()).hexdigest(),**extra}



def source_candidates(lexical,semantic,inventory):
    """Shared app/evaluation preparation after current native permissions are resolved."""
    from saqr.workflows.hybrid_retrieval import fuse
    by_id={source_id(s):s for s in inventory};diagnostic=[]
    for source in [*lexical,*semantic]:
        if source_id(source) not in by_id:raise PermissionError('Native source eligibility changed before reranking')
    for s in lexical:
        full=by_id[source_id(s)];anchor=s.get('retrieval_passage')
        if not anchor:
            try:start=int(s.get('locator','0'))
            except (ValueError,TypeError):raise RerankerUnavailable('Unsupported exact lexical passage locator')
            anchor={'start':start,'end':start+len(s['text']),'text':s['text']}
        diagnostic.append({**full,'bm25_rank':s.get('bm25_rank'),'retrieval_passage':anchor})
    return fuse(diagnostic,semantic,limit=40,capture_anchors=True)


def prepare(query,candidates,scorer,control):
    if not query.strip() or len(scorer.offsets(query))>control.max_query_tokens:
        raise RerankerUnavailable('Full query exceeds the reviewed reranking input bound')
    terms=set(re.findall(r'[^\W_]{3,}',query.casefold()))
    pairs=[];owners=[];windows=[]
    for position,source in enumerate(candidates[:control.candidates_per_pool]):
        anchors=source.get('retrieval_anchors') or [source.get('retrieval_passage')]
        seen=set()
        for anchor in anchors[:control.passages_per_candidate]:
            if not isinstance(anchor,dict) or not {'start','end','text'}<=anchor.keys():raise RerankerUnavailable('Candidate has no exact retained passage anchor')
            a,b=anchor['start'],anchor['end'];text=source['text']
            if type(a) is not int or type(b) is not int or not 0<=a<b<=len(text) or text[a:b]!=anchor['text']:raise RerankerUnavailable('Candidate anchor no longer matches original text')
            offsets=scorer.offsets(anchor['text'])
            if not offsets:raise RerankerUnavailable('Candidate anchor has no encodable text')
            # Select within this bounded anchor, never by silently truncating a model pair.
            choices=[window(text,a,b,anchor_start=a,anchor_end=b,origin=anchor.get('origin','retained'))] if len(offsets)<=control.max_passage_tokens else []
            for i in ([] if choices else range(0,len(offsets),control.max_passage_tokens-32)):
                end=min(i+control.max_passage_tokens,len(offsets));x=a+offsets[i][0];y=a+offsets[end-1][1]
                w=window(text,x,y,anchor_start=a,anchor_end=b,origin=anchor.get('origin','retained'))
                choices.append(w)
                if end==len(offsets):break
            w=min(choices,key=lambda x:(-len(terms & set(re.findall(r'[^\W_]{3,}',x['text'].casefold()))),x['start']))
            if (w['start'],w['end']) in seen:continue
            seen.add((w['start'],w['end']))
            count=scorer.pair_tokens(query,w['text'])
            if len(scorer.offsets(w['text']))>control.max_passage_tokens or count>control.max_pair_tokens or len((query+w['text']).encode())>control.max_pair_bytes:
                raise RerankerUnavailable('Exact scoring pair exceeds reviewed token or byte allowance')
            pairs.append((query,w['text']));owners.append(position);windows.append({**w,'tokens':count})
    return pairs,owners,windows


class SearchRerankingWork:
    """Progress contains counts only; the action's normal result owns private provenance."""
    def __init__(self,database,case_id,action_id,lease_token,state):
        self.database=database;self.case_id=case_id;self.action_id=action_id;self.token=lease_token;self.state=deepcopy(state)

    def _guard(self,c):
        from saqr.workflows.research_order import binding
        row=c.execute('SELECT * FROM market_research WHERE case_id=?',(self.case_id,)).fetchone()
        action=c.execute('SELECT * FROM research_actions WHERE id=? AND case_id=?',(self.action_id,self.case_id)).fetchone()
        case=c.execute('SELECT status,active_requirement_version FROM cases WHERE id=?',(self.case_id,)).fetchone()
        if not row or not action or row['status']!='running' or row['lease_token']!=self.token or action['status']!='running':
            raise PermissionError('Research action or lease changed during local reranking')
        now=datetime.now(UTC)
        if not row['lease_until'] or datetime.fromisoformat(row['lease_until'])<=now or datetime.fromisoformat(self.state['deadline'])<=now:
            raise PermissionError('Research lease or original deadline expired during local reranking')
        inputs=read_json(action['input_json'],{});reservation=inputs.get('reranking_reservation')
        if not reservation or reservation['binding']!=binding(self.database,self.state,c):
            raise PermissionError('Native access, sources or configuration changed during local reranking')
        if case['status']=='stopped' or case['active_requirement_version']!=inputs['requirement_version']:
            raise PermissionError('Sourcing case changed during local reranking')
        return action,reservation

    @contextmanager
    def _transaction(self,deadline):
        # Optional scoring must not inherit the application's ten-second lock wait.
        timeout=min(.05,max(0,deadline-monotonic())) if deadline is not None else .05
        try:
            with self.database.transaction(timeout=timeout) as c:yield c
        except sqlite3.OperationalError as exc:
            if (exc.sqlite_errorcode & 255) not in {sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED}:raise
            raise RerankerUnavailable('Local scoring database busy within its finite allowance') from exc

    def guard(self,*,deadline=None,candidates=()):
        # A fresh writer connection deliberately does not reuse the candidate read snapshot.
        with self._transaction(deadline) as c:
            self._guard(c)
            saved=[s for s in candidates if s.get('case_evidence_id')]
            if saved:
                from saqr.workflows.saved_case_retrieval import inventory
                from saqr.workflows.research_methods import directory_scope
                with self.database.read_snapshot(fresh=True,timeout=0):
                    scope=directory_scope(self.database.fetch_one('SELECT * FROM cases WHERE id=?',(self.case_id,)),self.state)
                    native={s['id']:s for s in inventory(self.database,self.state['directory_actor_id'],self.case_id,**scope)}
                    if any(s['case_evidence_id'] not in native or native[s['case_evidence_id']]['case_evidence_binding']!=s['case_evidence_binding'] for s in saved):
                        raise PermissionError('Saved-case candidate access or eligibility expired during reranking')
            private=[s for s in candidates if s.get('directory_record_id')]
            if private:
                from saqr.storage.directory import InternalDirectory
                # Revisions do not change when an ancestor's review/validity date passes.
                # One fresh inventory supplies all twenty checks, including dependencies.
                with self.database.read_snapshot(fresh=True,timeout=0):
                    directory=InternalDirectory(self.database,self.state.get('directory_actor_id'))
                    records,_,refs=directory._all();retired=directory._superseded_ids()
                    if any(s['directory_record_id'] not in records or not directory._eligible(s['directory_record_id'],records,refs,retired=retired) for s in private):
                        raise PermissionError('Native candidate eligibility expired during local reranking')

    def checkpoint(self,event,*,count=0,tokens=0,wall_ms=0,deadline=None):
        with self._transaction(deadline) as c:
            if event=='before':action,reservation=self._guard(c)
            else:
                action=c.execute('SELECT * FROM research_actions WHERE id=? AND case_id=?',(self.action_id,self.case_id)).fetchone()
                reservation=read_json(action['input_json'])['reranking_reservation']
            result=read_json(action['result_json'],{})
            u=result.setdefault('local_reranking_usage',{'reserved_pairs':reservation['max_pairs'],'dispatched_pairs':0,'known_pairs':0,'uncertain_pairs':0,'pair_tokens':0,'wall_ms':0,'batches':[],'infrastructure_cost_aed':None,'external_charge_aed':'0'})
            if event=='before':
                if u['uncertain_pairs']:raise RerankerUnavailable('Uncertain local work cannot silently retry')
                if u['dispatched_pairs']+count>u['reserved_pairs']:raise RerankerUnavailable('Original pair allowance exhausted')
                u['dispatched_pairs']+=count;u['uncertain_pairs']+=count
                u['batches'].append({'requested_pairs':count,'tokens':tokens,'status':'reserved','at':utc_now()})
            elif event=='after':
                u['known_pairs']+=count;u['uncertain_pairs']-=count;u['pair_tokens']+=tokens;u['wall_ms']+=wall_ms
                u['batches'][-1].update(status='known',wall_ms=wall_ms)
            else:
                u['wall_ms']+=wall_ms
                u['batches'][-1].update(status='uncertain',wall_ms=wall_ms)
            c.execute('UPDATE research_actions SET result_json=? WHERE id=?',(json_text(result),self.action_id))


class RerankingSession:
    def __init__(self,control,*,deadline,scorer=None,work=None):
        self.control=control;self.deadline=min(deadline,monotonic()+control.deadline_ms/1000)
        self.scorer=scorer;self.work=work;self.dispatched=0;self.share=None

    def run(self,query,candidates,original,*,pool_count,fixture,scope_supported=True,blocked_reason=''):
        c=self.control;start=monotonic()
        receipt={'requested_stage':c.mode,'actual_stage':'skipped','manifest_digest':c.manifest.digest if c.manifest else None,'policy':c.passage_policy,
            'query_hash':sha256(query.encode()).hexdigest(),'candidate_count':len(candidates),'candidate_limit':c.candidates_per_pool,
            'candidate_cutoff':len(candidates)>=c.candidates_per_pool,'pairs':0,'known_pairs':0,'uncertain_pairs':0,'pair_tokens':0,'wall_ms':0,
            'reason':blocked_reason,'original':[source_id(s) for s in candidates[:20]],'ranked':[]}
        if blocked_reason:return original,receipt
        if not scope_supported:receipt['reason']='Outside the reviewed English supplier pilot';return original,receipt
        if c.mode=='experiment' and not fixture and not c.recorded_data_approval:receipt.update(actual_stage='blocked',reason='Reranked recorded-data output is not approved');return original,receipt
        if not candidates:receipt['reason']='No permitted candidates to score';return original,receipt
        try:
            if self.work is None:raise RerankerUnavailable('A bounded authorized search-action reservation is required')
            self.work.guard(deadline=self.deadline)
            if monotonic()>=self.deadline:raise RerankerUnavailable('Local scoring deadline exhausted before preparation')
            self.scorer=self.scorer or local_reranker(c.manifest,deadline=self.deadline)
            if self.scorer.manifest.digest!=c.manifest.digest or self.scorer.manifest.fixture and not fixture:
                raise RerankerUnavailable('Scorer manifest or data class does not match reviewed work')
            if monotonic()>=self.deadline:raise RerankerUnavailable('Local scorer setup exhausted its allowance')
            if self.share is None:self.share=max(0,self.deadline-monotonic())/max(1,pool_count)
            end=min(self.deadline,monotonic()+self.share)
            pairs,owners,windows=prepare(query,candidates,self.scorer,c)
            if self.dispatched+len(pairs)>c.max_pairs_per_action:raise RerankerUnavailable('Finite action pair allowance exhausted')
            receipt['pairs']=len(pairs);scores=[]
            for a in range(0,len(pairs),c.batch_size):
                self.work.guard(deadline=end)
                if monotonic()>=end:raise RerankerUnavailable('Local reranking publication deadline exhausted')
                batch=pairs[a:a+c.batch_size];tokens=sum(w['tokens'] for w in windows[a:a+c.batch_size])
                self.work.checkpoint('before',count=len(batch),tokens=tokens,deadline=end)
                self.dispatched+=len(batch);receipt['uncertain_pairs']+=len(batch);t=monotonic()
                try:
                    values=self.scorer.score(batch,deadline=end)
                    try:valid=len(values)==len(batch) and all(math.isfinite(float(v)) for v in values)
                    except (ValueError,TypeError,OverflowError):valid=False
                    if not valid:raise RerankerUnavailable('Incomplete or non-finite scoring batch')
                    values=[float(v) for v in values]
                except Exception:
                    self.work.checkpoint('uncertain',wall_ms=round((monotonic()-t)*1000,3),deadline=end)
                    raise
                self.work.checkpoint('after',count=len(values),tokens=tokens,wall_ms=round((monotonic()-t)*1000,3),deadline=end)
                receipt['known_pairs']+=len(values);receipt['uncertain_pairs']-=len(values);receipt['pair_tokens']+=tokens;scores+=values
                self.work.guard(deadline=end)
                if monotonic()>=end:raise RerankerUnavailable('Late local scores discarded; actual work retained')
            winners={}
            for i,(owner,score) in enumerate(zip(owners,scores,strict=True)):
                if owner not in winners or score>winners[owner][0]:winners[owner]=(float(score),i)
            if len(winners)!=min(len(candidates),20):raise RerankerUnavailable('Incomplete candidate scoring')
            ranked=[]
            for owner in sorted(winners,key=lambda x:(-winners[x][0],x,source_id(candidates[x]))):
                score,i=winners[owner];s=deepcopy(candidates[owner]);w=windows[i]
                s['retrieval_passage']={k:v for k,v in w.items() if k in {'start','end','text','hash','tokens'}}
                s.pop('retrieval_anchors',None)
                ranked.append(s)
                receipt['ranked'].append({'source_id':source_id(s),'original_rank':owner+1,'score':score,
                    'passages':[{k:v for k,v in x.items() if k!='text'}|{'score':float(scores[j])} for j,x in enumerate(windows) if owners[j]==owner],
                    'window_start':w['start'],'window_end':w['end'],'window_hash':w['hash']})
            self.work.guard(deadline=end,candidates=candidates[:c.candidates_per_pool])
            if monotonic()>=end:raise RerankerUnavailable('Local ranking publication deadline exhausted')
            receipt['actual_stage']='shadow' if c.mode=='shadow' else 'applied'
            return (original if c.mode=='shadow' else ranked[:8]),receipt
        except PermissionError:raise
        except (RerankerUnavailable,ImportError,OSError,RuntimeError) as exc:
            receipt.update(actual_stage='fallback',reason=str(exc)[:800],ranked=[])
            return original,receipt
        finally:receipt['wall_ms']=round((monotonic()-start)*1000,3)
