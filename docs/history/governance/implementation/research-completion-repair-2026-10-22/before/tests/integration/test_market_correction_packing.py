"""Correction controls with authored fixtures; no claim of sourcing quality."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import json
import pytest
from conftest import create_case
from saqr.storage.database import json_text
from saqr.workflows.research_retrieval import select_passages,ResearchContextLimit
from saqr.workflows.research_privacy import public_state,public_context,review_feedback,PrivateContextRequired
from saqr.workflows.research_methods import final_review_items,review_fingerprint
from test_research_review import drafted,save_state,verdict
from test_hybrid_retrieval import hybrid

def source(id='current',**updates):
    return {'id':id,'type':'page','url':'https://example.com','title':'Authored source',
        'text':'Photography only after confirmation. Not guaranteed.',**updates}


def repair_state(repository):
    case,flow,_,_,state=drafted(repository)
    for page in state['sources']:page['source_profile_id']='reviewed-public-fixture'
    state['open_points']=[] # no unbound/private prose in this valid public-packet fixture
    flow._begin_review(case,state)
    for _ in state['review']['batches']:flow._apply_review(case,state,verdict(state,'unsupported'))
    assert state['phase']=='repair'
    return case,flow,state


def test_compaction_preserves_required_quotes_and_distant_conditions(repository):
    case=create_case(repository);page=source(text='BEGIN '+('x'*1200)+' Photography only after confirmation. '+('y'*900)+' END. Not guaranteed.')
    before=deepcopy(page);quotes=[page['text'][1200:1500],page['text'],page['text'][1400:1800]]
    selected=select_passages(repository.database,case,[page],'photography',pinned=[{'source_id':page['id'],'passage':q} for q in quotes],compact_contained=True)
    assert len(selected)==1 and selected[0]['text']==page['text']
    assert all(q in selected[0]['text'] for q in quotes) and 'Not guaranteed.' in selected[0]['text']
    assert selected[0]['evidence_ref'].startswith('e_') and page==before
    # Ordinary retrieval retains its earlier exact-window behavior.
    ordinary=select_passages(repository.database,case,[page],'photography',limit=1,pinned=[{'source_id':page['id'],'passage':quotes[0]}])
    assert ordinary[0]['text']==quotes[0]


def test_compaction_never_combines_sources_or_stitches_overlapping_quotes(repository):
    case=create_case(repository);pages=[source('a',text='abcdefghijklm'),source('b',text='abcdefghijklm')]
    pins=[{'source_id':'a','passage':'abcdefg'},{'source_id':'a','passage':'efghijk'},{'source_id':'b','passage':'abcdefg'}]
    # With absent retrieval windows and a small limit the selected full source
    # may enclose its own quotations, but never those of another source.
    out=select_passages(repository.database,case,pages,'none',limit=5,pinned=pins,compact_contained=True)
    assert {x['id'] for x in out}=={'a','b'}
    assert all(x['text'] in next(p['text'] for p in pages if p['id']==x['id']) for x in out)
    for pin in pins:assert any(x['id']==pin['source_id'] and pin['passage'] in x['text'] for x in out)


def test_unique_required_quotes_over_limit_fail_without_partial_selection(repository):
    case=create_case(repository);pages=[source(str(i),text=f'Unique bound evidence {i}') for i in range(6)]
    with pytest.raises(ResearchContextLimit,match='passage allowance'):
        select_passages(repository.database,case,pages,'evidence',pinned=[{'source_id':p['id'],'passage':p['text']} for p in pages],compact_contained=True)


@pytest.mark.parametrize('change',['expired','missing','changed'])
def test_compaction_keeps_exact_native_quote_guards(repository,change):
    case=create_case(repository);page=source();quote='Photography'
    if change=='expired':page['expired']=True
    if change=='changed':page['text']='Different original text'
    with pytest.raises(ValueError,match='missing or stale'):
        select_passages(repository.database,case,[] if change=='missing' else [page],'Photography',pinned=[{'source_id':'current','passage':quote}],compact_contained=True)


def test_public_feedback_is_complete_current_and_excludes_raw_review_prose(repository):
    _,_,state=repair_state(repository)
    for result in state['review']['results'].values():result['reason']='PRIVATE REVIEWER CANARY'
    safe=public_state(state);expected={i['item_id'] for i in final_review_items(safe)[0]}
    context=public_context({'sources':safe['sources'],'public_review_feedback':{'secret':'INJECTED CANARY'},'review_issues':['PRIVATE CANARY']},safe,review_state=state)
    packet=context['public_review_feedback'];assert {i['item_id'] for i in packet['issues']}==expected
    assert 'CANARY' not in json.dumps(packet) and 'review_issues' not in context
    assert all(i['source_ids'] or 'statement' not in i for i in packet['issues'])
    state['phase']='research';assert 'public_review_feedback' not in public_context({'sources':[],'public_review_feedback':packet},public_state(state))


@pytest.mark.parametrize('change',['fingerprint','missing_result','source','time_expiry','incomplete','invalid_verdict'])
def test_changed_or_incomplete_review_never_yields_feedback(repository,change):
    _,_,state=repair_state(repository)
    if change=='fingerprint':state['review']['fingerprint']='old'
    if change=='missing_result':state['review']['results'].pop(next(iter(state['review']['results'])))
    if change=='source':state['sources'][-1]['text']+=' Changed.'
    if change=='time_expiry':
        state['sources'][-1]['valid_until']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat();state['review']['fingerprint']=review_fingerprint(state)
    if change=='incomplete':state['review']['complete']=False
    if change=='invalid_verdict':next(iter(state['review']['results'].values()))['text_support']='invented'
    with pytest.raises(ValueError):review_feedback(state,public_state(state))


@pytest.mark.parametrize('location',['candidate','claim','finding','condition','raw_context'])
def test_private_or_mixed_failed_items_block_instead_of_partially_disclosing(repository,location):
    _,_,state=repair_state(repository)
    public=state['sources'][-1];private={**public,'id':'PRIVATE-SOURCE-CANARY','directory_record_id':'PRIVATE-RECORD-CANARY','text':'PRIVATE TEXT CANARY'};state['sources'].append(private)
    if location=='candidate':state['candidates'].append({**state['candidates'][0],'name':'PRIVATE NAME CANARY','source_id':private['id'],'passage':private['text'],'claims':[]})
    elif location=='claim':state['candidates'][0]['claims']=[{'source_id':private['id'],'claim_key':'private','statement':'PRIVATE CLAIM CANARY','passage':private['text']}]
    elif location=='finding':state['findings'].append({'source_id':private['id'],'statement':'PRIVATE FINDING CANARY','passage':private['text']})
    elif location=='condition':state['retrieval_assessment']['conditions'][0]['source_refs']=[private['id']]
    else:state['findings'].append({'source_id':private['id'],'statement':'PRIVATE FINDING CANARY','passage':private['text']})
    items,_=final_review_items(state);state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{i['item_id']:{'text_support':'unsupported','reason':'PRIVATE REASON CANARY'} for i in items}}
    with pytest.raises(PrivateContextRequired):
        if location=='raw_context':public_context({'sources':state['sources']},state)
        else:public_context({'sources':state['sources']},public_state(state),review_state=state)


@pytest.mark.parametrize('error,expected',[('state','needs_review'),('permission','needs_review'),('limit','failed')])
def test_prompt_failure_categories_are_safe_and_never_dispatch(repository,monkeypatch,error,expected):
    case,flow,_,model,state=drafted(repository);save_state(repository,case,state)
    count=len(model.calls);before=repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,))
    def failure(*a,**kw):
        if error=='limit':raise ResearchContextLimit('SECRET limit details')
        if error=='permission':raise PermissionError('SECRET access details')
        raise ValueError('SECRET state details')
    monkeypatch.setattr(flow,'_model_request',failure)
    result=flow.step(case)
    assert result['status']==expected and 'SECRET' not in result['reason']
    assert ('reading limit' in result['reason'])==(error=='limit')
    assert len(model.calls)==count and repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,))==before


def test_complete_unicode_correction_overflow_is_typed_and_never_dispatches(repository):
    case,flow,state=repair_state(repository)
    state['goal']='Event photography '+('📷'*3000)
    state['review']['fingerprint']=review_fingerprint(state)
    before=repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,));deadline=state['deadline'];limits=deepcopy(state['limits'])
    with pytest.raises(ResearchContextLimit,match='input limit'):flow._model_request(case,state)
    assert state['deadline']==deadline and state['limits']==limits
    assert repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,))==before


def test_real_flow_uses_public_feedback_for_one_counted_repair_and_keeps_partial(hybrid,repository):
    from test_evidence_correction import setup_flow
    from saqr.model_service.service import ModelResponse
    from saqr.workflows.market_research import research_view
    case,flow,planner=setup_flow(hybrid,repository,max_requests=24);before=research_view(repository,case);original=planner.complete
    reviewed=False;feedback=[]
    def complete(request):
        nonlocal reviewed
        context=json.loads(request.prompt.rsplit('\n',1)[-1])
        if request.task=='research_review':
            reject=next((i for i in context['items'] if i['evidence_refs']),None) if not reviewed else None
            reviewed=True
            return ModelResponse({'items':[{'item_id':i['item_id'],'text_support':'unsupported' if reject and i['item_id']==reject['item_id'] else 'supported',
                'evidence_refs':i['evidence_refs'],'reason':'Authored verdict, not measured model quality.'} for i in context['items']]},'development_replay','fixture','1',0,100,50)
        if context.get('phase')=='repair':
            packet=context['public_review_feedback'];assert len(packet['issues'])==1;feedback.append(packet)
            assert len(request.prompt.encode())<=25000 and 'review_issues' not in context
        return original(request)
    planner.complete=complete;result=flow.drive(case)
    assert len(feedback)==1 and result['state']['repair_cycles']==1
    assert result['status']=='diminishing_returns' and result['state']['review_current']
    assert result['report']['status']=='Partial' and not result['report']['recommendation']['handover_available']
    assert result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    assert len(planner.calls)==3
    assert not flow.database.fetch_all('SELECT * FROM index_requests') and not flow.database.fetch_all('SELECT * FROM outbox')


def test_compacted_middle_quote_retains_exact_live_protocol_reference(repository):
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.workflows.research_methods import evidence_reference
    case,flow,_,_,state=drafted(repository);page=state['sources'][-1]
    quote='Photography requires explicit written confirmation for the event.'
    page['text']+=' '+('a'*1900)+' '+quote+' '+('b'*1900)
    state['candidates'][0]['claims']=[{'claim_key':'service','statement':quote,'source_id':page['id'],'passage':quote}]
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    state['model_binding']=flow._model_binding();flow._begin_review(case,state)
    items={i['item_id']:i for i in final_review_items(state)[0]}
    for _ in state['review']['batches']:
        result=verdict(state)
        for item in result.items:
            if items[item.item_id]['kind']=='retrieval_condition' and item.evidence_refs:item.text_support='unsupported'
        flow._apply_review(case,state,result)
    assert state['phase']=='repair'
    request=flow._model_request(case,state);context=json.loads(request.prompt.rsplit('\n',1)[-1])
    ref=evidence_reference(page,quote)
    assert ref in state['evidence_refs'] and state['evidence_refs'][ref]['passage']==quote
    found=[(s,q) for s in context['sources'] for q in s['quote_refs'] if q['ref']==ref]
    assert len(found)==1
    selected,anchor=found[0];assert selected['text'][anchor['start']:anchor['end']]==quote
    assert 1600<anchor['start']<anchor['end']<len(selected['text'])-1600
    assert len(request.prompt.encode())<=25000
