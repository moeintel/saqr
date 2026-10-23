"""Authored regression controls; these tests do not measure model quality."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.service import ModelResponse
from saqr.storage.database import read_json,json_text
from saqr.workflows.research_methods import REPORT_REVIEW_POLICY,final_review_items,review_fingerprint,review_is_current
from saqr.workflows.research_report import assemble
from saqr.workflows.research_authorization import guard
from test_evidence_correction import setup_flow
from test_hybrid_retrieval import hybrid


def joint_state():
    return {'unified':{'authorization':{'report_review':REPORT_REVIEW_POLICY}},
        'sources':[{'id':'one','type':'page','text':'Studio serves events across the UAE.','title':'Studio','url':'https://studio.example/'},
                   {'id':'other','type':'page','text':'Another company serves Dubai.','title':'Other','url':'https://other.example/'}],
        'candidates':[{'name':'Studio','website':'https://studio.example/','source_id':'one','passage':'Studio serves events across the UAE.',
            'summary':'Dubai coverage remains unconfirmed.','claims':[],'questions':[]}],
        'research_conditions':[{'key':'area','text':'Serve Dubai'}],
        'retrieval_assessment':{'retrieval_action_id':'receipt','conditions':[
            {'request_key':'area','status':'supported','source_refs':['one'],'gap_owner':'none','reason':'Serves the UAE'},
            {'request_key':'unrelated','status':'supported','source_refs':['other'],'gap_owner':'none','reason':'Other company'}]}}


def test_joint_review_sees_opposing_summary_and_coverage_in_one_item_and_own_sources():
    state=joint_state();items,packets=final_review_items(state)
    item=next(i for i in items if i['kind']=='report_consistency')
    assert 'unconfirmed' in item['statement']
    assert item['conditions']['linked_conditions']==[{'key':'area','requirement':'Serve Dubai','status':'supported','owner':'none','reason':'Serves the UAE'}]
    assert {packets[r]['source_id'] for r in item['evidence_refs']}=={'one'}
    state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{
        i['item_id']:{'text_support':'contradicted' if i['kind']=='report_consistency' else 'supported'} for i in items}}
    assert not review_is_current(state)
    # Omitting the joint item cannot turn independently supported statements into acceptance.
    state['review']['results'].pop(item['item_id']);assert not review_is_current(state)
    previous=review_fingerprint(state);state['candidates'][0]['summary']='Dubai coverage confirmed.'
    assert review_fingerprint(state)!=previous and not review_is_current(state)


def test_successful_partial_review_is_counted_without_promoting_to_ready(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository)
    before=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    result=flow.drive(case)
    assert result['status']=='diminishing_returns' and result['state']['review_current']
    assert result['report']['review']['status']=='reviewed' and result['report']['status']=='Partial'
    assert not result['report']['recommendation']['handover_available']
    assert result['state']['deadline']==before['deadline']
    assert result['state']['unified']['authorization']['report_review']==REPORT_REVIEW_POLICY
    assert all(a['status']=='completed' for a in result['actions'] if a['input'].get('task')=='research_review')
    assert not flow.database.fetch_all('SELECT * FROM index_requests')
    assert not flow.database.fetch_all('SELECT * FROM outbox')


def test_old_authorization_cannot_dispatch_new_review_or_child_work(hybrid,repository):
    case,flow,_=setup_flow(hybrid,repository)
    row=flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,));state=read_json(row['state_json'])
    state['unified']['authorization'].pop('report_review')
    flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    with pytest.raises(ValueError,match='complete report-review'):
        guard(flow.database,case,state['unified']['authorization_hash'],state['unified']['authorization']['config_id'],'public_index')
    result=flow.drive(case)
    assert not result['actions'] and result['status'] not in {'ready_for_qualification','answer_ready'}


def test_historical_unreviewed_contradiction_is_projected_as_provisional_without_rewriting(hybrid,repository):
    case,flow,_=setup_flow(hybrid,repository);result=flow.drive(case)
    state=result['state'];source=next(s for s in state['sources'] if s.get('source_family')=='supplier')
    state['candidates']=[{'name':'Example Studio','website':source['url'],'source_id':source['id'],'passage':source['text'][:1600],
        'summary':'Dubai remains unconfirmed.','claims':[],'questions':[]}]
    for c in state['retrieval_assessment']['conditions']:
        if c['request_key']=='area':c.update(status='supported',gap_owner='none',source_refs=[source['id']],reason='UAE-wide wording')
    # Native assessment freshness is asserted for this projection-only regression.
    from unittest.mock import patch
    row={**result,'reason':'Public budget exhausted dimming-'};before=deepcopy(state)
    with patch('saqr.workflows.research_report.assessment_current',return_value=True):report=assemble(row,flow.database)
    assert state==before
    area=next(c for c in report['requirements'] if c['key']=='area')
    assert area['status']=='unreviewed' and area['proposed_status']=='supported' and area['owner']!='none'
    supplier=next(s for s in report['suppliers'] if s['source_id']==source['id'])
    assert 'Unreviewed' in supplier['area'] and supplier['summary_review_status']=='provisional'
    assert 'unconfirmed' not in supplier['reason'] and 'unconfirmed' in supplier['proposed_summary']
    assert 'exhausted' not in report['recommendation']['reason'] and 'dimming-' not in report['recommendation']['reason']
    assert not report['recommendation']['handover_available']
    # Unsupported policy authority is unfinished review, not evidence of a failed verdict.
    state['unified']['authorization'].pop('report_review')
    items,_=final_review_items(state)
    state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{i['item_id']:{'text_support':'supported'} for i in items}}
    assert assemble(row,flow.database)['review']['status']=='incomplete'


def test_failed_consistency_review_repairs_once_then_keeps_report_provisional(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository)
    original=planner.complete;requests=[]
    def complete(request):
        requests.append(request)
        if request.task=='research_review':
            context=json.loads(request.prompt.split('\n',1)[1])
            return ModelResponse({'items':[{'item_id':i['item_id'],'text_support':'contradicted',
                'evidence_refs':i['evidence_refs'],'reason':'Authored conflict fixture.'} for i in context['items']]},'development_replay','fixture','1',0,100,50)
        return original(request)
    planner.complete=complete
    result=flow.drive(case)
    assert result['status']=='diminishing_returns' and result['state']['repair_cycles']==1
    assert result['report']['review']['status']=='rejected'
    assert all(c['status']=='unreviewed' for c in result['report']['requirements'])
    assert all(len(r.prompt.encode())<=25000 for r in requests)
    assert result['usage']['requests']<=16 and not result['report']['recommendation']['handover_available']


def test_supplier_area_uses_the_same_reviewed_projection_for_own_claim_sources(hybrid,repository):
    from unittest.mock import patch
    case,flow,_=setup_flow(hybrid,repository);row=flow.drive(case);state=row['state']
    source=next(s for s in state['sources'] if s.get('source_family')=='supplier')
    second={**source,'id':'same_supplier_area_page','text':'Example Studio explicitly serves Dubai.'}
    state['sources'].append(second)
    state['candidates']=[{'name':'Example Studio','website':source['url'],'source_id':source['id'],'passage':source['text'][:1600],
        'summary':'Service evidence and a separate area page.','claims':[{'source_id':second['id'],'passage':second['text'],'statement':'Serves Dubai','claim_key':'area'}],'questions':[]}]
    for c in state['retrieval_assessment']['conditions']:
        if c['request_key']=='area':c.update(status='supported',source_refs=[second['id']],gap_owner='none',reason='Exact own area page')
    with patch('saqr.workflows.research_report.assessment_current',return_value=True),patch('saqr.workflows.research_report.review_is_current',return_value=True):report=assemble(row,flow.database)
    supplier=next(s for s in report['suppliers'] if s['source_id']==source['id'])
    area=next(c for c in report['requirements'] if c['key']=='area')
    assert supplier['area_evidence']==[area] and 'Text-supported' in supplier['area']
    assert 'supplier confirmation remains separate' in supplier['area']
