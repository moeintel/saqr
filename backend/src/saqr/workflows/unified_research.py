"""One confirmed research run, using existing finite children and action ledger."""
from datetime import UTC,datetime,timedelta
from time import sleep
from saqr.storage.database import read_json,json_text,utc_now
from saqr.storage.repository import new_id
from saqr.storage.vector_index import digest,configuration
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.directory import InternalDirectory
from saqr.workflows.research_authorization import guard
from saqr.workflows.unified_retrieval import MODES


def infer_mode(text):
    import re
    patterns=[('private',r'(?:my|our|private) (?:supplier directory|suppliers|directory) only|only (?:my|our) suppliers|private only'),
              ('case',r'(?:this|current) case only|only this case'),('public',r'public only|only public|no (?:my|private|internal) (?:data|suppliers|directory)'),
              ('saved',r"saved only|only saved|(?:no|without|do not use|don't use|exclude|skip) (?:the )?(?:public web|wider web|web|internet|new collection|current websites)")]
    found={mode for mode,pattern in patterns if re.search(pattern,text,re.I)}
    if len(found)>1:raise ValueError('Source exclusions conflict; choose one source mode before Start')
    return next(iter(found),None)


def initialize(flow,case_id,state,payload,actor):
    mode=payload['source_mode'];hint=infer_mode(state['goal']+' '+ '\n'.join(m['text'] for m in state.get('conversation',[]) if m['role']=='buyer'))
    import re
    original_text=state['goal']+' '+ '\n'.join(m['text'] for m in state.get('conversation',[]) if m['role']=='buyer')
    if re.search(r"(?:no|exclude|skip|do not use|don't use) (?:the )?(?:prior|previous|earlier|past) cases",original_text,re.I) and mode in {'all','saved'}:
        raise ValueError('This exclusion needs Public only, Private only or This case only before Start')
    if hint and mode!=hint:raise ValueError('Confirm the source mode matching your requested exclusion: '+hint)
    config_id,index=SupplierIndex(flow.database).configuration();_,retrieval=configuration(flow.database)
    automatic=bool(payload.get('automatic_public',True) and mode in {'all','public'})
    if automatic and 'collection:operate' not in InternalDirectory(flow.database,actor)._permissions(actor):
        raise PermissionError('Automatic public research requires current Operator responsibility')
    state['source_mode']=mode
    state['sources']=[s for s in state['sources'] if 'saved_case' in MODES[mode] and (mode!='case' or s.get('source_case_id')==case_id)]
    state['historical_suppliers']=[];state['supplier_questions']=[]
    if mode not in {'all','public'}:state['links']=[]
    previous=flow.database.fetch_all('SELECT DISTINCT j.id,j.usage_json FROM index_jobs j JOIN research_collection_links l ON l.job_id=j.id WHERE l.case_id=?',(case_id,))
    spent=[read_json(j['usage_json']) for j in previous]
    http_used=sum(j.get('requests',0) for j in spent);bytes_used=sum(j.get('bytes',0)+j.get('reserved_bytes',0) for j in spent)
    from saqr.workflows.research_correction import POLICY as correction_policy
    from saqr.workflows.research_requirements import POLICY as screening_policy
    from saqr.workflows.research_methods import REPORT_REVIEW_POLICY
    from saqr.workflows.research_order import SUPPLIER_QUESTION_POLICY
    if payload.get('_index_only'):
        state['index_only'] = True
    authorization={**({'request_facts_policy':state['request_facts_policy']} if state.get('request_facts_policy') else {}),'version':2,'evidence_correction':correction_policy,'requirement_screening':screening_policy,'report_review':REPORT_REVIEW_POLICY,'case_id':case_id,'actor_id':actor,'brief_version':state['requirement_version'],
        'request_key':payload['request_key'],'source_mode':mode,'automatic_public':automatic,'config_id':config_id,
        'scope':[state['category_group'],state['specific_purchase'],state['location'],state['language']],
        'profiles':[[p.id,p.version] for p in index.sources], 'recipe':index.automatic_discovery.model_dump(mode='json'),
        'encoder':retrieval.manifest.digest if retrieval.manifest else None,
        'scorer':retrieval.reranking.manifest.digest if retrieval.reranking.manifest else None,
        'fixture':flow.repository.require_case(case_id)['data_label']=='development_fixture',
        'public_terms':index.automatic_discovery.service_terms,'http_attempts':max(0,200-http_used),'http_bytes':max(0,67108864-bytes_used),
        'prior_http_attempts':http_used,'prior_http_bytes':bytes_used,
        'new_domains':20,'pages_per_domain':3,'deadline':state['deadline'],'limits':state['limits'],'prices':state['price_rates']}
    if flow.model.research_protocol.get('supplier_question_policy') == SUPPLIER_QUESTION_POLICY:
        authorization['supplier_question_policy'] = SUPPLIER_QUESTION_POLICY
    state['unified']={'version':2,'authorization':authorization,'authorization_hash':digest(authorization),
        'stage':'checkpoint','build_jobs':[],'collection_job':None,'outcomes':[]}


def _save(flow,case_id,u,*,status=None,reason=None,pending=None):
    with flow.database.transaction() as c:
        row=c.execute('SELECT status,state_json FROM market_research WHERE case_id=?',(case_id,)).fetchone()
        state=read_json(row['state_json'])
        if state.get('unified',{}).get('authorization_hash')!=u['authorization_hash']:raise ValueError('Investigation changed')
        token=getattr(flow,'_unified_coordinator_token',None)
        if token and (state.get('_unified_coordinator') or {}).get('token')!=token:return False
        if row['status'] not in {'queued','running'}:return False
        from saqr.workflows.coordination import guard_research
        guard_research(flow.database, case_id, state, c)
        state['unified']=u
        if pending is not None:
            state['pending']=pending;state['order'].update(stage='search_local',receipt_current=False);state['review']=None
        c.execute('UPDATE market_research SET state_json=?,status=?,reason=?,updated_at=? WHERE case_id=?',
            (json_text(state),status or row['status'],reason or 'Research continues within the confirmed allowance',utc_now(),case_id))
    return True


def admit_collection(flow,case_id,state):
    from saqr.workflows.supplier_collection import SupplierCollection
    u=state['unified'];auth=u['authorization'];db=flow.database
    with db.transaction() as c:
        guard(db,case_id,u['authorization_hash'],auth['config_id'],'public_index',c)
        _,config=SupplierIndex(db).configuration(c)
        if (state['category_group'],state['specific_purchase'],state['location'],state['language'])!=(config.category,config.purchase,config.area,config.language):
            return None,'Public discovery is outside the configured scope'
        profile=next((p for p in config.sources if p.kind=='automatic_wider_web' and p.permission=='permitted' and p.fixture==auth.get('fixture',False)),None)
        if not profile:return None,'No permitted automatic public source is configured'
        seconds=int((datetime.fromisoformat(state['deadline'])-datetime.now(UTC)).total_seconds())
        if seconds<20:return None,'Less than twenty seconds remain for collection'
        if auth['http_attempts']<1 or auth['http_bytes']<1024:return None,'Cumulative case public allowance is exhausted'
        job=SupplierCollection(db).start({'mode':'automatic_wider_web','source_id':profile.id,'expected_config_id':auth['config_id'],
            'request_key':'unified-'+u['authorization_hash'][:48], 'max_requests':auth['http_attempts'],'max_bytes':auth['http_bytes'],'max_domains':20,
            'max_pages_per_domain':3,'max_depth':3,'seconds':min(seconds,900),'fixture':auth.get('fixture',False)},actor=state['directory_actor_id'],connection=c)
        c.execute('UPDATE index_jobs SET deadline=MIN(deadline,?) WHERE id=?',(state['deadline'],job['id']))
        c.execute('INSERT OR IGNORE INTO research_collection_links VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (new_id('research_collection'),case_id,state['order']['investigation_key'],'fresh_market_exploration_v2',job['request_key'],
             state['order']['confirmed_scope_hash'],u['authorization_hash'],auth['config_id'],state['directory_actor_id'],job['id'],utc_now()))
        return job['id'],''


def advance(flow,case_id):
    """One resumable bounded orchestration checkpoint; no polling loop is stored as a job."""
    from saqr.controls.operations import RuntimeControl
    if RuntimeControl(flow.database).control()['state']!='accepting':return False
    from saqr.workflows.market_research import research_view
    row=flow.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(case_id,))
    if not row or row['status'] not in {'queued','running'}:return False
    state=read_json(row['state_json']);u=state['unified'];auth=u['authorization']
    pool=next(iter(MODES[state['source_mode']]))
    guard(flow.database,case_id,u['authorization_hash'],auth['config_id'],pool)
    if u['stage']=='checkpoint':
        if not state['order'].get('retrieval_action_id'):
            flow.step(case_id);return True
        if state.get('index_only'):
            u['stage'] = 'complete'
            _save(flow, case_id, u, status='diminishing_returns',
                  reason='Saved records checked. Supplier evidence still needs review.')
            return False
        u['stage']='collection';_save(flow,case_id,u);return True
    if u['stage']=='collection':
        if auth['automatic_public'] and not u.get('collection_job'):
            ident,reason=admit_collection(flow,case_id,state)
            u['collection_job']=ident
            if reason:u['outcomes'].append({'lane':'current_web','status':'out_of_scope','reason':reason})
            _save(flow,case_id,u)
        if u.get('collection_job'):
            from saqr.workflows.supplier_collection import SupplierCollection
            job=SupplierCollection(flow.database).job(u['collection_job'])
            if job['status'] in {'queued','running'}:
                SupplierCollection(flow.database).step(job['id']);return True
            u['outcomes'].append({'lane':'current_web','status':job['status'],'usage':job['usage'],'coverage':job['state'].get('coverage',{}),'reason':job['reason']})
        elif not auth['automatic_public']:
            u['outcomes'].append({'lane':'current_web','status':'disabled','reason':'No new public collection in the confirmed source mode'})
        u['stage']='build';_save(flow,case_id,u);return True
    if u['stage']=='build':
        from saqr.workflows.embedding_build import EmbeddingBuilds
        if not getattr(flow,'_unified_builds',None):flow._unified_builds=EmbeddingBuilds(flow.database,encoder=flow.embedding_encoder)
        builds=flow._unified_builds
        for lane in MODES[state['source_mode']]:
            if any(x.get('build_pool')==lane for x in u['outcomes']):continue
            key='unified-'+u['authorization_hash'][:40]+'-'+lane
            existing=flow.database.fetch_one('SELECT id,status FROM embedding_builds WHERE actor_id=? AND request_key=?',(state['directory_actor_id'],key))
            if not existing:
                remaining=int((datetime.fromisoformat(state['deadline'])-datetime.now(UTC)).total_seconds())
                if remaining<1:raise ValueError('Parent deadline exhausted before local build')
                try:
                    job=builds.start({'expected_config_id':auth['config_id'],'request_key':key,'pool':lane,'case_id':case_id,
                        'category':state['category_group'],'area':state['location'],'fixture':auth.get('fixture',False),'seconds':min(300,remaining),
                        'parent_authorization':u['authorization_hash'],'this_case_only':state['source_mode']=='case','meaningful_leads':lane=='internal_directory'},actor=state['directory_actor_id'])
                except ValueError as exc:
                    u['outcomes'].append({'build_pool':lane,'status':'unavailable','reason':str(exc)});_save(flow,case_id,u);return True
                existing={'id':job['id'],'status':job['status']}
                flow.database.execute('UPDATE embedding_builds SET deadline=MIN(deadline,?) WHERE id=?',(state['deadline'],job['id']))
            if existing['id'] not in u['build_jobs']:u['build_jobs'].append(existing['id']);_save(flow,case_id,u)
            if existing['status'] in {'queued','running'}:builds.step(existing['id']);return True
            job=builds.get(existing['id'],actor=state['directory_actor_id'])
            u['outcomes'].append({'build_pool':lane,'status':job['status'],'reason':job['reason'],'usage':job['usage']});_save(flow,case_id,u);return True
        if flow.embedding_encoder is None and builds.encoder is not None:flow.embedding_encoder=builds.encoder
        u['stage']='requery';_save(flow,case_id,u,pending={'action':'search','query':state['goal'],'url':''});return True
    if u['stage']=='requery':
        if (state.get('pending') or {}).get('action')=='search':flow.step(case_id);return True
        u['stage']='synthesis';_save(flow,case_id,u);return True
    if u['stage']=='synthesis':
        from saqr.workflows.research_privacy import public_source
        if not any(public_source(s) for s in state['sources']):
            u['stage']='complete';_save(flow,case_id,u,status='diminishing_returns',reason='Permitted findings are ready to review; current supplier facts remain unconfirmed.');return False
        flow.step(case_id);return True
    return False


def _coordinate(flow,case_id,token=None,*,release=False):
    """Serialize API/recovery coordinators separately from the existing per-action lease."""
    with flow.database.transaction() as c:
        row=c.execute('SELECT status,state_json FROM market_research WHERE case_id=?',(case_id,)).fetchone()
        if not row:return None
        state=read_json(row['state_json']);previous=state.get('_unified_coordinator') or {}
        if release:
            if previous.get('token')!=token:return None
            state.pop('_unified_coordinator',None)
        else:
            from saqr.controls.operations import RuntimeControl
            if RuntimeControl(flow.database).control(c)['state']!='accepting':return None
            if row['status'] not in {'queued','running'}:return None
            if token and previous.get('token')!=token:return None
            if not token and previous.get('until','')>utc_now():return None
            token=token or new_id('research_coordinator')
            until=min(state['deadline'],(datetime.now(UTC)+timedelta(seconds=max(120,getattr(flow,'model_draft_timeout_seconds',0)+30))).isoformat())
            state['_unified_coordinator']={'token':token,'until':until}
        c.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case_id))
        return token


def drive(flow,case_id):
    from saqr.workflows.market_research import research_view
    token=_coordinate(flow,case_id)
    if not token:
        result=research_view(flow.repository,case_id)
        return {**result,'busy':True} if result else result
    flow._unified_coordinator_token=token
    try:
        for _ in range(10000):
            if not _coordinate(flow,case_id,token):break
            if not advance(flow,case_id):break
            row=flow.database.fetch_one('SELECT state_json,status FROM market_research WHERE case_id=?',(case_id,))
            if row['status'] not in {'queued','running'}:break
            if read_json(row['state_json'])['unified']['stage']=='collection':sleep(.2)
    except (ValueError,PermissionError) as exc:
        with flow.database.transaction() as c:
            row=c.execute('SELECT status,state_json FROM market_research WHERE case_id=?',(case_id,)).fetchone()
            state=read_json(row['state_json']) if row else {}
            if row and row['status'] in {'queued','running'} and (state.get('_unified_coordinator') or {}).get('token')==token:
                from saqr.workflows.research_authorization import control_children
                control_children(flow.database,state,'stop',c)
                c.execute("UPDATE market_research SET status='needs_review',reason=?,updated_at=? WHERE case_id=?",(str(exc),utc_now(),case_id))
    finally:
        _coordinate(flow,case_id,token,release=True)
        flow._unified_coordinator_token=None
    return research_view(flow.repository,case_id)
