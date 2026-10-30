"""Minimal native parent checks shared by finite children. No model, mailbox or private text."""
from saqr.storage.database import read_json,utc_now
from saqr.storage.directory import InternalDirectory


def guard(database,case_id,authorization,config_id,pool,connection=None):
    get=lambda sql,args: connection.execute(sql,args).fetchone() if connection else database.fetch_one(sql,args)
    row=get('SELECT status,state_json,requirement_version FROM market_research WHERE case_id=?',(case_id,))
    case=get('SELECT status,active_requirement_version FROM cases WHERE id=?',(case_id,))
    state=read_json(row['state_json']) if row else {};unified=state.get('unified',{});auth=unified.get('authorization',{})
    from saqr.workflows.coordination import guard_research
    guard_research(database, case_id, state, connection)
    from saqr.workflows.research_requirements import enabled
    if unified and not enabled(state):raise ValueError('Confirm a fresh investigation under the current requirement-screening policy; no old child work is authorized')
    from saqr.workflows.research_methods import report_review_enabled
    if unified and not report_review_enabled(state):raise ValueError('Confirm a fresh investigation under the complete report-review policy; earlier usage remains saved')
    if not row or not case or row['status'] not in {'queued','running'} or case['status']=='stopped':raise ValueError('Parent research is not active')
    if unified.get('authorization_hash')!=authorization or auth.get('config_id')!=config_id or row['requirement_version']!=case['active_requirement_version']:
        raise ValueError('Parent authorization or brief changed')
    if state['deadline']<=utc_now():raise ValueError('Original parent research deadline exhausted')
    from saqr.workflows.unified_retrieval import MODES
    if pool not in MODES[state['source_mode']]:raise ValueError('Source lane excluded by the confirmed mode')
    directory=InternalDirectory(database,state.get('directory_actor_id'))
    if case_id not in directory._case_ids(state.get('directory_actor_id'),operate=True):raise ValueError('Parent operator access changed')
    from saqr.storage.supplier_index import SupplierIndex
    if SupplierIndex(database).configuration(connection)[0]!=config_id:raise ValueError('Parent configuration changed')
    if pool=='public_index' and auth.get('automatic_public') and 'collection:operate' not in directory._permissions(state['directory_actor_id']):
        raise ValueError('Public collection operator authority changed')
    return state


def collection_guard(database,job_id,connection):
    row=connection.execute('''SELECT l.case_id,l.investigation_key,l.coverage_hash,l.config_id,l.gap_key
        FROM research_collection_links l WHERE l.job_id=?''',(job_id,)).fetchone()
    if row and row['gap_key']=='fresh_market_exploration_v2':
        guard(database,row['case_id'],row['coverage_hash'],row['config_id'],'public_index',connection)


def control_children(database,state,action,connection):
    u=state.get('unified') or {};status={'pause':'paused','stop':'stopped','resume':'queued'}.get(action)
    if not status:return
    for table,ids in [('index_jobs',[u['collection_job']] if u.get('collection_job') else []),('embedding_builds',u.get('build_jobs',[]))]:
        for ident in ids:
            connection.execute(f"UPDATE {table} SET status=?,reason=? WHERE id=? AND status IN ('queued','running','paused')",
                (status,'Parent research '+action+'; original deadline and all usage retained',ident))
