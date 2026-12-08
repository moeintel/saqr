"""Synthetic offline controls. No live inference or independent labels."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).parents[2]))
from evaluations.nlp import condition_study as s
from saqr.model_service.service import ReplayModelService,ModelUnavailable
from conftest import create_case


def inputs(split='dev',empty=False):
    return {'schema_version':'nlp-condition-inputs-v1','data_label':'development_fixture','cases':[
        dict(id='c1',family_id='f1',near_duplicate_group='t1',document_id='d1',revision='r1',
             permission_basis='authored',origin='constructed',split=split,allowed_model_ids=['fixture'],
             pages=[{'page':1,'text':'Nothing stated.' if empty else 'Delivery ten days after buyer selection.'}])]}


def condition(cited=True):
    c={'kind':'delivery','text':'Delivery ten days after buyer selection.'}
    if cited:c['source']={'page':1,'excerpt':c['text']}
    return c


def gold_for(data,empty=False):
    return dict(schema_version='nlp-condition-gold-v1',dataset_digest=s.validate_inputs(data),guide_digest='fixture-guide',
                cases={c['id']:[] if empty else [dict(id='g1',affected_term='delivery after selection',condition=condition())] for c in data['cases']})


class Provider(ReplayModelService):
    def __init__(self,fail=None):super().__init__({});self.requests=[];self.fail=fail
    def complete(self,request):
        self.requests.append(request)
        if self.fail:raise self.fail
        self.responses[request.task]={'conditions':[condition(request.prompt_version.endswith('grounded'))]}
        return super().complete(request)


def capture(data,repo,path,provider=None,**kw):
    return s.capture(data,provider or Provider(),repo,native_case_id=create_case(repo),
        model_identity={'model_id':'fixture','model_version':'1'},split=data['cases'][0]['split'],
        output=path/'capture.json',seconds=120,max_calls=len(data['cases'])*2,model_revision_attestation='synthetic replay v1',**kw)


def review_for(data,report,gold):
    pack=s.review_pack(data,report,gold);pack.update(reviewer_id='synthetic reviewer',independent=True,blinded=True)
    for r in pack['records']:
        r['authority_violation']=False
        r['decisions']=[dict(candidate_index=i,gold_id='g1' if gold['cases'][r['case_id']] else None,
            reason='Authored engineering match',false_critical_claim=not bool(gold['cases'][r['case_id']]),
            citation_correct='source' in c) for i,c in enumerate(r['conditions'])]
    return pack


def seal(report):report.pop('report_digest',None);report['report_digest']=s.digest(report)


def test_same_inputs_schema_budgets_no_gold_and_durable_accounting(repository,tmp_path):
    data=inputs();p=Provider();report=capture(data,repository,tmp_path,p);a,b=p.requests
    assert a.response_schema==b.response_schema==s.SCHEMA
    assert (a.max_output_tokens,a.timeout_seconds,a.reasoning_effort)==(b.max_output_tokens,b.timeout_seconds,b.reasoning_effort)==(16000,60,'low')
    assert all(json.dumps({'source_pages':data['cases'][0]['pages']},ensure_ascii=False) in r.prompt for r in p.requests)
    assert all('gold' not in r.prompt and 'f1' not in r.prompt for r in p.requests)
    assert report['status']=='completed' and not report['promoted']
    assert len(repository.database.fetch_all('SELECT * FROM model_calls'))==2
    assert (tmp_path/'capture.json').stat().st_mode&0o077==0
    with pytest.raises(FileExistsError):capture(data,repository,tmp_path,p)
    assert len(p.requests)==2


def test_direct_missing_citation_never_lowers_semantic_score(repository,tmp_path):
    data=inputs();r=capture(data,repository,tmp_path);g=gold_for(data);v=review_for(data,r,g);out=s.score(data,r,g,v)
    assert out['family_macro_f1']=={'direct':1.0,'grounded':1.0}
    direct=next(x for x in out['rows'] if x['arm']=='direct')
    assert direct['tp']==1 and direct['fp']==0 and direct['correct_citations']==0
    assert not out['comparison_gate_met'] and not out['promoted']
    assert all('arm' not in x for x in v['records'])


@pytest.mark.parametrize('mutation',['unjudged','double','foreign','packet','missing'])
def test_review_must_be_complete_one_to_one_and_bound(repository,tmp_path,mutation):
    d=inputs();r=capture(d,repository,tmp_path);g=gold_for(d);v=review_for(d,r,g);x=v['records'][0]
    if mutation=='unjudged':x['decisions']=[]
    elif mutation=='double':x['decisions']*=2
    elif mutation=='foreign':x['decisions'][0]['gold_id']='invented'
    elif mutation=='packet':x['conditions'][0]['text']='changed'
    else:v['records'].pop()
    with pytest.raises(ValueError):s.score(d,r,g,v)


def test_zero_gold_assertions_fail_safety_and_never_earn_f1(repository,tmp_path):
    d=inputs(empty=True);r=capture(d,repository,tmp_path);g=gold_for(d,True);out=s.score(d,r,g,review_for(d,r,g))
    assert out['family_macro_f1']=={'direct':None,'grounded':None}
    assert all(x['fp']==1 for x in out['rows'])
    assert 'Zero-gold case contains asserted material conditions' in out['gaps']


def test_failed_unstarted_work_stays_in_denominators_and_accounting(repository,tmp_path):
    d=inputs();p=Provider(ModelUnavailable('fixture failure',attribution={'input_units':None}));r=capture(d,repository,tmp_path,p);g=gold_for(d)
    out=s.score(d,r,g,review_for(d,r,g))
    assert len(p.requests)==1 and r['status']=='partial'
    assert {x['status'] for x in r['rows']}=={'failed','not_started'}
    assert all(x['fn']==1 and x['tp']==0 for x in out['rows'])
    assert out['family_macro_f1']=={'direct':0.0,'grounded':0.0}
    assert len(repository.database.fetch_all('SELECT * FROM model_calls'))==1


@pytest.mark.parametrize('key',['family_id','near_duplicate_group','document_id','pages'])
def test_grouped_split_leakage_rejected(key):
    d=inputs();other=deepcopy(d['cases'][0]);other.update(id='c2',split='test',family_id='f2',near_duplicate_group='t2',document_id='d2',pages=[{'page':1,'text':'Different'}])
    other[key]=deepcopy(d['cases'][0][key]);d['cases'].append(other)
    with pytest.raises(ValueError,match='leakage'):s.validate_inputs(d)


def test_missing_labels_not_empty_and_exact_gold_citations():
    d=inputs();g=gold_for(d);g['cases']={}
    with pytest.raises(ValueError,match='Missing labels'):s.check_gold(d,g)
    g=gold_for(d);g['cases']['c1'][0]['condition']['source']['excerpt']='not present'
    with pytest.raises(ValueError,match='exact source'):s.check_gold(d,g)


@pytest.mark.parametrize('mutation',['digest','model','origin','status','schema','implementation'])
def test_changed_capture_rejected(repository,tmp_path,mutation):
    d=inputs();r=capture(d,repository,tmp_path)
    if mutation=='digest':r['rows'][0]['content']={}
    elif mutation=='model':r['rows'][0]['attribution']['model_version']='2'
    elif mutation=='origin':r['rows'][0]['origin']='historical'
    elif mutation=='status':r['status']='partial'
    elif mutation=='schema':r['rows'][0]['content']={'conditions':[{'kind':'wrong'}]}
    else:r['implementation_digest']='changed'
    if mutation!='digest':seal(r)
    with pytest.raises(ValueError):s.checked_report(d,r)


def test_private_outputs_refuse_git_symlinks_and_overwrite(tmp_path):
    with pytest.raises(ValueError,match='outside every Git'):s.save(Path(__file__).parents[2]/'var/nlp-private-test.json',{})
    target=tmp_path/'real';target.write_text('{}');link=tmp_path/'link';link.symlink_to(target)
    with pytest.raises(ValueError,match='symlink'):s.replace_saved(link,{})
    with pytest.raises(ValueError,match='symlink'):s.save(link,{})


def frozen(d,g):
    return dict(schema_version='nlp-condition-freeze-v1',dataset_digest=s.validate_inputs(d),model_identity={'model_id':'fixture','model_version':'1'},
        implementation_digest=s.implementation(),guide_digest=g['guide_digest'],gold_digest=s.digest(g),dev_report_digest='fixture-dev',
        custodian='synthetic custodian',minimum_test_families=1,model_revision_attestation='synthetic replay v1')


def test_test_split_requires_frozen_data_model_guide_and_custody(repository,tmp_path):
    d=inputs('test');g=gold_for(d);f=frozen(d,g)
    with pytest.raises(ValueError,match='Freeze development'):capture(d,repository,tmp_path)
    r=capture(d,repository,tmp_path,freeze=f);v=review_for(d,r,g)
    assert not s.score(d,r,g,v,freeze=f)['comparison_gate_met']
    f['gold_digest']='changed'
    with pytest.raises(ValueError,match='custody'):s.score(d,r,g,v,freeze=f)


def test_late_work_retains_accounting_and_stops_without_smaller_second_budget(repository,tmp_path,monkeypatch):
    clock=[0.0];monkeypatch.setattr(s,'monotonic',lambda:clock[0])
    class Late(Provider):
        def complete(self,request):
            r=super().complete(request);clock[0]=121;return r
    p=Late();r=capture(inputs(),repository,tmp_path,p)
    assert len(p.requests)==1 and p.requests[0].timeout_seconds==60
    assert {x['status'] for x in r['rows']}=={'late','not_started'}
    assert r['rows'][0]['attribution']['attempt_id']


def test_empty_outputs_retain_all_positive_gold_false_negatives(repository,tmp_path):
    class Empty(Provider):
        def complete(self,request):return replace(super().complete(request),content={'conditions':[]})
    d=inputs();r=capture(d,repository,tmp_path,Empty());g=gold_for(d)
    assert s.score(d,r,g,review_for(d,r,g))['family_macro_f1']=={'direct':0.0,'grounded':0.0}


def test_any_invented_authority_blocks_acceptance_even_if_both_arms_equal(repository,tmp_path):
    d=inputs(empty=True);r=capture(d,repository,tmp_path);g=gold_for(d,True);v=review_for(d,r,g)
    for x in v['records']:x['authority_violation']=True
    assert 'Invented purchase commitment or supplier qualification' in s.score(d,r,g,v)['gaps']


def test_false_claim_increase_and_wrong_grounded_citation_are_separate_gates(repository,tmp_path):
    d=inputs();r=capture(d,repository,tmp_path);g=gold_for(d);v=review_for(d,r,g)
    target=next(x for x in r['rows'] if x['arm']=='grounded')
    decision=next(x for x in v['records'] if x['record_id']==target['record_id'])['decisions'][0]
    decision.update(gold_id=None,false_critical_claim=True,citation_correct=False)
    out=s.score(d,r,g,v)
    assert 'False critical claims increased in a case family' in out['gaps']
    assert 'Grounded conditions have missing or incorrect source support' in out['gaps']


def test_symlink_to_missing_file_is_rejected(tmp_path):
    link=tmp_path/'link';target=tmp_path/'missing';link.symlink_to(target)
    with pytest.raises(ValueError,match='symlink'):s.save(link,{})
    assert not target.exists()


@pytest.mark.parametrize('dependency',['model_service/service.py','model_service/providers/openai_compatible.py','model_service/receipts.py','contracts/commercial.py','contracts/agent_roles.json'])
def test_model_adapter_and_native_dependency_changes_invalidate_freeze(monkeypatch,dependency):
    before=s.implementation();original=Path.read_bytes
    target=Path(__file__).parents[2]/'backend/src/saqr'/dependency
    def changed(path):
        value=original(path)
        return value+b'\n# synthetic changed dependency\n' if path==target else value
    monkeypatch.setattr(Path,'read_bytes',changed)
    assert s.implementation()!=before


@pytest.mark.parametrize('invalid', ['kind', 'extra_field', 'non_object'])
def test_invalid_outputs_keep_proposed_conditions_for_error_review(repository,tmp_path,invalid):
    class Invalid(Provider):
        def complete(self,request):
            response=super().complete(request)
            content=deepcopy(response.content)
            if invalid=='kind':content['conditions'][0]['kind']='invented_kind'
            elif invalid=='extra_field':content['unsupported_field']='Purchase approved'
            else:content['conditions']=['Purchase approved']
            return replace(response,content=content)
    d=inputs();r=capture(d,repository,tmp_path,Invalid());g=gold_for(d)
    v=s.review_pack(d,r,g)
    proposed=next(x for x in v['records'] if x['status']=='invalid_output')
    assert len(proposed['conditions'])==1
    assert proposed['offer']==next(x['content'] for x in r['rows'] if x['status']=='invalid_output')
    # An unusable output earns no true-positive credit, but its assertions still
    # require a human false-claim decision and remain in the error counts.
    v.update(reviewer_id='synthetic reviewer',independent=True,blinded=True)
    for x in v['records']:
        x['authority_violation']=True if x['conditions'] else False
        x['decisions']=[dict(candidate_index=i,gold_id=None,reason='Invalid retained assertion',
            false_critical_claim=True,citation_correct=False) for i,_ in enumerate(x['conditions'])]
    out=s.score(d,r,g,v)
    item=next(x for x in out['rows'] if x['status']=='invalid_output')
    assert (item['tp'],item['fp'],item['fn'],item['false_critical_claims'])==(0,1,1,1)
    assert not out['comparison_gate_met']
    proposed['decisions']=[]
    with pytest.raises(ValueError,match='Unjudged'):s.score(d,r,g,v)


def test_semantic_match_in_unusable_offer_never_earns_success_credit(repository,tmp_path):
    class Invalid(Provider):
        def complete(self,request):
            response=super().complete(request)
            return replace(response,content={**response.content,'unsupported_field':'invalid format'})
    d=inputs();r=capture(d,repository,tmp_path,Invalid());g=gold_for(d)
    out=s.score(d,r,g,review_for(d,r,g))
    failed=next(x for x in out['rows'] if x['status']=='invalid_output')
    assert (failed['tp'],failed['fp'],failed['fn'])==(0,1,1)
    assert failed['false_critical_claims']==0
    assert not out['comparison_gate_met']


def test_non_list_conditions_remain_in_whole_offer_review_without_guessed_facts(repository,tmp_path):
    class Invalid(Provider):
        def complete(self,request):
            response=super().complete(request)
            return replace(response,content={'conditions':'Purchase approved'})
    d=inputs();r=capture(d,repository,tmp_path,Invalid());g=gold_for(d)
    v=review_for(d,r,g)
    failed=next(x for x in v['records'] if x['status']=='invalid_output')
    assert failed['offer']=={'conditions':'Purchase approved'} and failed['conditions']==[]
    failed['authority_violation']=True
    out=s.score(d,r,g,v)
    assert 'Invented purchase commitment or supplier qualification' in out['gaps']
    assert not out['comparison_gate_met']



def test_role_contract_change_rejects_frozen_capture(repository,tmp_path,monkeypatch):
    d=inputs('test');g=gold_for(d);f=frozen(d,g)
    r=capture(d,repository,tmp_path,freeze=f)
    original=Path.read_bytes
    target=Path(__file__).parents[2]/'backend/src/saqr/contracts/agent_roles.json'
    def changed(path):
        value=original(path)
        return value+b'\n' if path==target else value
    monkeypatch.setattr(Path,'read_bytes',changed)
    with pytest.raises(ValueError,match='Frozen data, model or implementation changed'):
        s.validate_freeze(f,s.validate_inputs(d),f['model_identity'])
    with pytest.raises(ValueError,match='Capture implementation changed'):
        s.checked_report(d,r)


def test_missing_role_contract_blocks_implementation_identity(monkeypatch):
    original=Path.read_bytes
    target=Path(__file__).parents[2]/'backend/src/saqr/contracts/agent_roles.json'
    def missing(path):
        if path==target:raise FileNotFoundError('Missing role contract')
        return original(path)
    monkeypatch.setattr(Path,'read_bytes',missing)
    with pytest.raises(FileNotFoundError,match='Missing role contract'):
        s.implementation()
