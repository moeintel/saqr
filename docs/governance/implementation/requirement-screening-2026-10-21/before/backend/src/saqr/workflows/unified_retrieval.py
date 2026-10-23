"""Versioned three-pool checkpoint. Native stores remain separate; only permitted results meet."""
from time import monotonic
from saqr.storage.database import utc_now
from saqr.storage.vector_index import configuration,source_id
from saqr.storage.directory import InternalDirectory
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows import research_order as order
from saqr.workflows.research_methods import directory_scope
from saqr.workflows.saved_case_retrieval import inventory,lexical
from saqr.integrations.search.replay import DisabledSearchAdapter

MODES={'all':('saved_case','internal_directory','public_index'),
       'saved':('saved_case','internal_directory','public_index'),'public':('public_index',),'case':('saved_case',),
       'private':('internal_directory',)}


def search(flow,case_id,state,query,*,exploratory=False,reranking_work=None):
    db=flow.database;begin=monotonic();stamp=utc_now();
    query=(state.get('specific_purchase') or query) if query==state['goal'] else query
    external={'links':[],'credits':0};rows={};channels={};statuses={}
    with db.read_snapshot():
        context=order.binding(db,state);case=flow.repository.require_case(case_id);actor=state.get('directory_actor_id')
        directory=InternalDirectory(db,actor)
        if not actor or case_id not in directory._case_ids(actor,operate=True):raise PermissionError('Research operator access changed')
        _,control=configuration(db);scope=directory_scope(case,state)
        _,index_control=flow.search.index.configuration() if hasattr(flow.search,'index') else ('',None)
        supported=bool(index_control and (scope['category'],scope['area'],case['language'])==(index_control.category,index_control.area,index_control.language))
        hybrid=HybridRetrieval(db,control,fixture=case['data_label']=='development_fixture',encoder=flow.embedding_encoder,scope_supported=supported)
        enabled=MODES[state['source_mode']]
        for pool in ('saved_case','internal_directory','public_index'):
            rows[pool]=[];channels[pool]=None
            if pool not in enabled:
                statuses[pool]=('disabled','Excluded by the confirmed source mode');continue
            if pool=='saved_case':
                inv=lambda:inventory(db,actor,case_id,**scope,this_case_only=state['source_mode']=='case')
                sources=inv();base=lexical(db,sources,query,limit=20)
            elif pool=='internal_directory':
                inv=lambda:directory.research_inventory(case_id=case_id,fixture=case['data_label']=='development_fixture',meaningful_leads=True,**scope)
                base=directory.research_sources(case_id,query,limit=20,meaningful_leads=True,**scope)
            else:
                if isinstance(flow.search,DisabledSearchAdapter):statuses[pool]=('disabled','Public index is disabled');continue
                if not supported:statuses[pool]=('out_of_scope','Public sources are not configured for this request');continue
                external=flow.search.execute('search',query=query,case_id=case_id,limit=20,full_text=True)
                status=external.get('search_status')
                if status and status not in {'zero','results'}:statuses[pool]=(status,external.get('notice','Public search unavailable'));continue
                base=external.get('sources',[]);inv=lambda:flow.search.inventory()
            rows[pool],channels[pool]=hybrid.pool(pool,query,base,inv)
        ranked=hybrid.rerank_pools(query,[(p,rows[p],channels[p]) for p in rows],work=reranking_work,scorer=flow.reranker)
        for pool,sources,channel in ranked:rows[pool]=sources;channels[pool]=channel
        pools={}
        for pool in rows:
            status,reason=statuses.get(pool,(None,''))
            pools[pool]=order.pool_result(rows[pool],query,context['revisions'][pool],status=status,reason=reason)
            pools[pool]['retrieval']=channels[pool]
        # Reserve a representation for every nonempty permitted pool, then round-robin to six.
        selected=[]
        for i in range(8):
            for pool in rows:
                if i<len(rows[pool]) and len(selected)<6:selected.append(rows[pool][i])
        receipt={'context_binding':context,'started_at':stamp,'completed_at':utc_now(),'duration_ms':round((monotonic()-begin)*1000,3),
            'pools':pools,'exploratory':exploratory,'context_selection':[source_id(s) for s in selected],'context_limit':6,
            'known_suppliers':len(order.company_keys([s for pool in rows.values() for s in pool])),
            'collection_return':order.digest(order.collection_links(db,case_id,state)),
            'limitation':'Three-pool admission v3: 10/15/15 sources when all are present, unused quota redistributed up to 20 each; 80 pairs total. Counts describe permitted evidence, never market completeness.'}
        from saqr.contracts.research import RetrievalReceipt
        receipt=RetrievalReceipt.model_validate(receipt).model_dump()
        return {**external,'sources':selected,'retrieval':receipt,'credits':0,'notice':'Saved/private/public checkpoint complete. Unknown service coverage remains unknown.'}
