"""Versioned three-pool checkpoint. Native stores remain separate; only permitted results meet."""
import re
from time import monotonic
from saqr.storage.database import utc_now
from saqr.storage.vector_index import configuration,source_id
from saqr.storage.directory import InternalDirectory
from saqr.workflows.case_web_sources import saved_product_terms, discovery_words
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows import research_order as order
from saqr.workflows.research_methods import directory_scope
from saqr.workflows.saved_case_retrieval import inventory,lexical
from saqr.integrations.search.replay import DisabledSearchAdapter

MODES={'all':('saved_case','internal_directory','public_index'),
       'saved':('saved_case','internal_directory','public_index'),'public':('public_index',),'case':('saved_case',),
       'private':('internal_directory',)}


def discovery_areas(area):
    """The approved city remains the search target. Country pages are context only."""
    from saqr.workflows.research_chat import AREAS
    return (area, 'UAE') if area in AREAS and area != 'UAE' else (area,)


def search(flow,case_id,state,query,*,exploratory=False,reranking_work=None):
    from saqr.model_service.embeddings import EncoderUnavailable
    from saqr.workflows.research_requirements import RequirementScreen, enabled, current
    db=flow.database;begin=monotonic();stamp=utc_now()
    entry_query = query == state['goal'] and not state.get('specific_purchase')
    query=(state.get('specific_purchase') or query) if query==state['goal'] else query
    external={'links':[],'credits':0};rows={};channels={};statuses={};inventories={};inventory_errors={}
    screen=None
    with db.read_snapshot(timeout=.05) as connection:
        context=order.binding(db,state);case=flow.repository.require_case(case_id);actor=state.get('directory_actor_id')
        directory=InternalDirectory(db,actor)
        if not actor or case_id not in directory._case_ids(actor,operate=True):raise PermissionError('Research operator access changed')
        items = [query]
        if entry_query:
            from saqr.storage.working_brief import workspace
            from saqr.workflows.research_subject import case_items
            goal = workspace(db, case_id)
            if goal:
                items = case_items(connection, case_id, goal['original_goal'])
                if items != [goal['original_goal']]:
                    query = ' '.join(items)
        _,control=configuration(db);scope=directory_scope(case,state)
        deadline=begin+control.query_deadline_ms/1000
        _,index_control=flow.search.index.configuration() if hasattr(flow.search,'index') else ('',None)
        supported=bool(index_control and (scope['category'],scope['area'],case['language'])==(index_control.category,index_control.area,index_control.language))
        hybrid=HybridRetrieval(db,control,fixture=case['data_label']=='development_fixture',encoder=flow.embedding_encoder,scope_supported=supported,deadline=deadline)
        enabled_pools=MODES[state['source_mode']]
        purchase = ' '.join((state.get('specific_purchase') or '').casefold().split())
        pilot_match = bool(supported and (not purchase or purchase == ' '.join(index_control.purchase.casefold().split())))
        discovered_scope = (bool(index_control and index_control.case_web_pages and hasattr(flow.search, 'sources'))
                            and case['data_label'] == 'user_supplied' and bool(state.get('location')))
        term_groups = [saved_product_terms(item) for item in items] if discovered_scope and not pilot_match else []
        term_groups = [terms for terms in term_groups if terms]
        topic_terms = set(word for group in term_groups for word in group)
        reviewed = {}
        if discovered_scope and not pilot_match and index_control.case_zero_cost_pages and topic_terms:
            from saqr.workflows.research_online import reviewed_saved_supplier_ids

            for item in items:
                for category, ids in reviewed_saved_supplier_ids(flow.search.index, index_control, state['location'],
                                                                case['language'], item).items():
                    reviewed.setdefault(category, set()).update(ids)
        # Resolve all native universes first. Screening cannot partially filter
        # one channel or pool before discovering another is unavailable.
        for pool in ('saved_case','internal_directory','public_index'):
            rows[pool]=[];channels[pool]=None
            if pool not in enabled_pools:
                statuses[pool]=('disabled','Excluded by the confirmed source mode');continue
            if pool=='public_index':
                if isinstance(flow.search,DisabledSearchAdapter):statuses[pool]=('disabled','Public index is disabled');continue
                if not pilot_match and not discovered_scope:
                    statuses[pool]=('out_of_scope','Public sources are not configured for this request');continue
            try:
                if pool=='saved_case':
                    inventories[pool]=inventory(db,actor,case_id,**scope,this_case_only=state['source_mode']=='case')
                elif pool=='internal_directory':
                    inventories[pool]=directory.research_inventory(case_id=case_id,fixture=case['data_label']=='development_fixture',meaningful_leads=True,**scope)
                elif not pilot_match and discovered_scope:
                    hits = [hit for area in discovery_areas(state['location'])
                            for hit in flow.search.index.inventory(category='Public supplier discovery',
                                                                   area=area, language=case['language'])] if topic_terms else []
                    from saqr.workflows.case_web_sources import _covers_discovery_terms
                    relevant = [hit for hit in hits if any(_covers_discovery_terms(hit['text'], group) for group in term_groups)]
                    for category, ids in reviewed.items():
                        relevant.extend(flow.search.index.inventory(category=category, area=state['location'],
                                                                    language=case['language'], ids=ids))
                    inventories[pool] = flow.search.sources(list({hit['id']:hit for hit in relevant}.values()))
                else:inventories[pool]=flow.search.inventory()
            except EncoderUnavailable as exc:
                inventories[pool]=[];inventory_errors[pool]=str(exc)
        selected_inventories=inventories
        if enabled(state):
            screen=RequirementScreen(db,state,case_id,deadline=deadline)
            selected_inventories=screen.select(inventories,blocked_reason='; '.join(inventory_errors.values()))
        filtering=screen is not None and screen.receipt['status']=='complete'
        for pool in inventories:
            eligible=selected_inventories[pool]
            if pool=='saved_case':base=lexical(db,eligible,query,limit=20)
            elif pool=='internal_directory':
                base=directory.research_sources(case_id,query,limit=20,meaningful_leads=True,**scope,
                    ids=[s['directory_record_id'] for s in eligible] if filtering else None)
            elif not pilot_match and discovered_scope:
                eligible_ids = {source['index_document_id'] for source in eligible}
                hits_by_id = {}
                for position, group in enumerate(term_groups):
                    quota = 20 // len(term_groups) + int(position < 20 % len(term_groups))
                    item_hits = {}
                    categories = {'Public supplier discovery': eligible_ids, **reviewed}
                    for category, ids in categories.items():
                        # The public inventory has already passed the complete item coverage check.
                        terms = discovery_words(group) if category == 'Public supplier discovery' else group
                        areas = discovery_areas(state['location']) if category == 'Public supplier discovery' else (state['location'],)
                        for area in areas:
                            found = flow.search.index.search(' '.join(terms), category=category,
                                area=area, language=case['language'], limit=quota-len(item_hits),
                                ids=sorted(set(ids) & eligible_ids))
                            item_hits.update((hit['id'],hit) for hit in found)
                            if len(item_hits) >= quota:
                                break
                        if len(item_hits) >= quota:
                            break
                    hits_by_id.update(item_hits)
                hits = list(hits_by_id.values())
                hits.sort(key=lambda hit: (hit['rank'], hit['id']))
                base = flow.search.sources(hits[:20], full_text=False)
            else:
                external=flow.search.execute('search',query=query,case_id=case_id,limit=20,full_text=True,
                    ids=[s['index_document_id'] for s in eligible] if filtering else None)
                status=external.get('search_status')
                if status and status not in {'zero','results'}:statuses[pool]=(status,external.get('notice','Public search unavailable'));continue
                base=external.get('sources',[])
            def permitted_inventory(pool=pool,eligible=eligible):
                if pool in inventory_errors:raise EncoderUnavailable(inventory_errors[pool])
                return eligible
            rows[pool],channels[pool]=hybrid.pool(pool,query,base,permitted_inventory)
            if pool in inventory_errors and not rows[pool]:
                statuses[pool]=('failed','Permitted source inventory unavailable: '+inventory_errors[pool])
        ranked=hybrid.rerank_pools(query,[(p,rows[p],channels[p]) for p in rows],work=reranking_work,scorer=flow.reranker)
        for pool,sources,channel in ranked:rows[pool]=sources;channels[pool]=channel
        pools={}
        for pool in rows:
            status,reason=statuses.get(pool,(None,''))
            pools[pool]=order.pool_result(rows[pool],query,context['revisions'][pool],status=status,reason=reason)
            pools[pool]['retrieval']=channels[pool]
        selected=[]
        for i in range(8):
            for pool in rows:
                if i<len(rows[pool]) and len(selected)<6:selected.append(rows[pool][i])
        receipt={'context_binding':context,'started_at':stamp,'completed_at':utc_now(),'duration_ms':round((monotonic()-begin)*1000,3),
            'pools':pools,'exploratory':exploratory,'context_selection':[source_id(s) for s in selected],'context_limit':6,
            'known_suppliers':len(order.company_keys([s for pool in rows.values() for s in pool])),
            'collection_return':order.digest(order.collection_links(db,case_id,state)),
            'limitation':'Three-pool admission v3: 10/15/15 sources when all are present, unused quota redistributed up to 20 each; 80 pairs total. Counts describe permitted evidence, never market completeness.'}
        if screen is not None:receipt['requirement_screening']=screen.finish(rows)
        from saqr.contracts.research import RetrievalReceipt
        receipt=RetrievalReceipt.model_validate(receipt).model_dump()
    if screen is not None:
        remaining=deadline-monotonic()
        if remaining<=0:raise ValueError('Original retrieval deadline exhausted before screened publication')
        with db.read_snapshot(fresh=True,timeout=min(.05,remaining)):
            if case_id not in InternalDirectory(db,actor)._case_ids(actor,operate=True):raise PermissionError('Research access changed before screened publication')
            if order.binding(db,state)!=context:raise PermissionError('Native screening dependencies changed before publication')
            if screen.receipt['status']=='complete' and not current(screen.receipt):raise ValueError('Screening support expired before publication')
    return {**external,'sources':selected,'retrieval':receipt,'credits':0,'notice':'Saved/private/public checkpoint complete. Unknown service coverage remains unknown.'}
