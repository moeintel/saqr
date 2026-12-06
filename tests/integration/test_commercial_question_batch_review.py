"""Question publication needs complete native admission and one accounted review."""
import json
from copy import deepcopy
from types import MethodType

import pytest

from conftest import create_case
from integration.test_commercial_intelligence import table_pages
from integration.test_commercial_intelligence import TEXT, offer as financial_offer
from integration.test_offer_publication_permissions import setup
from saqr.contracts.commercial import CommercialReview
from saqr.language.extraction.commercial import (REVIEW_VERSION, QUESTION_REVIEW_VERSION,
    CommercialQuestionsWithheld, extract_offer, extract_table_offer, question_review_request)
from saqr.model_service.service import ModelResponse, ReplayModelService, ModelUnavailable
from saqr.storage.database import read_json


PASS = dict(text_support='supported', materiality='material', source_association='supported')


class Questions(ReplayModelService):
    def __init__(self, *, verdict=None, empty=False, duplicate=False):
        super().__init__({}); self.calls=[]; self.verdict=verdict; self.empty=empty; self.duplicate=duplicate

    def complete(self, request):
        self.calls.append(request)
        packet=json.loads(request.prompt.split('\n',1)[1])
        if request.prompt_version == QUESTION_REVIEW_VERSION:
            result={'items':{key:dict(PASS) for key in packet['questions']}}
            if self.verdict is not None:
                result=self.verdict(result)
        else:
            item=dict(dimension='terms', question='Please provide the current supplier-stated coverage period?',
                      source_ids=[packet['source_passages'][0]['source_id']])
            result={'observations':[] if self.empty else [item,item] if self.duplicate else [item]}
        return ModelResponse(result,'development_replay','fixture','1',0,10,10)


def run(repository, model, pages=None):
    return extract_offer(model,pages or table_pages(),create_case(repository),repository=repository,
                         operation_key='bounded-question-review')


def test_complete_verification_is_separate_initial_call_and_never_changes_money(repository):
    model=Questions(); offer,attribution=run(repository,model)
    assert len(model.calls)==2
    first,second=model.calls
    assert first.task==second.task=='commercial_review'
    assert second.prompt_version==QUESTION_REVIEW_VERSION
    assert first.retry_of is second.retry_of is None
    original=json.loads(first.prompt.split('\n',1)[1]); review=json.loads(second.prompt.split('\n',1)[1])
    assert {k:v for k,v in review.items() if k!='questions'}==original
    assert set(review['questions'])=={'q1'}
    assert attribution['question_review']['status']=='verified'
    assert attribution['question_review']['attribution']['attempt_id']!=attribution['attempt_id']
    calls=repository.database.fetch_all('SELECT operation_key FROM model_calls ORDER BY rowid')
    assert [c['operation_key'] for c in calls]==['bounded-question-review','bounded-question-review:question-review']
    assert offer.model_dump(exclude={'observations'})==extract_table_offer(table_pages()).model_dump(exclude={'observations'})


@pytest.mark.parametrize('mutate',[
    lambda r:{'items':{}}, lambda r:{'items':{**r['items'],'unknown':dict(PASS)}},
    lambda r:{'items':{'q1':{**PASS,'invented':'raw'}}},
    lambda r:{'items':{'q1':{**PASS,'text_support':'unclear'}}},
    lambda r:{'items':{'q1':{**PASS,'text_support':'unsupported'}}},
    lambda r:{'items':{'q1':{**PASS,'text_support':'contradicted'}}},
    lambda r:{'items':{'q1':{**PASS,'materiality':'redundant'}}},
    lambda r:{'items':{'q1':{**PASS,'source_association':'unclear'}}},
    lambda r:{'items':{'q1':{**PASS,'materiality':True}}},
])
def test_missing_unknown_malformed_uncertain_or_rejected_verdict_withholds_whole_batch(repository,mutate):
    model=Questions(verdict=mutate)
    with pytest.raises(CommercialQuestionsWithheld) as held:run(repository,model)
    assert len(model.calls)==2
    assert held.value.reason in {'verification_invalid','verification_rejected'}
    assert len(held.value.attempts)==2
    assert not repository.database.fetch_all('SELECT * FROM agent_analyses')


def test_conflicting_ocr_citation_and_duplicate_questions_stop_before_review(repository):
    pages=deepcopy(table_pages());pages[0]['reading']={'method':'local_ocr','alternate_readings':[{'alternate_text':'conflict'}]}
    model=Questions()
    with pytest.raises(CommercialQuestionsWithheld,match='withheld') as held:run(repository,model,pages)
    assert held.value.reason=='source_reading_unresolved' and len(model.calls)==1


def test_duplicate_question_batch_has_no_second_call(repository):
    model=Questions(duplicate=True)
    with pytest.raises(CommercialQuestionsWithheld):run(repository,model)
    assert len(model.calls)==1


def test_zero_questions_needs_one_call_even_with_unrelated_reading_warning(repository):
    pages=deepcopy(table_pages());pages[0]['reading']={'method':'local_ocr','alternate_readings':[{}]}
    model=Questions(empty=True);offer,attribution=run(repository,model,pages)
    assert len(model.calls)==1 and offer.observations==[]
    assert attribution['question_review']['status']=='not_needed' and attribution['question_review']['question_count']==0
    assert len(attribution['question_review']['source_pages_sha256'])==64


def test_native_text_with_unread_images_is_not_a_conflicting_ocr_gate(repository):
    pages=deepcopy(table_pages());pages[0]['reading']={'method':'native_pdf','image_text':'not_read','original_review_required':True}
    model=Questions();offer,attribution=run(repository,model,pages)
    assert len(model.calls)==2 and attribution['question_review']['status']=='verified'
    assert json.loads(model.calls[1].prompt.split('\n',1)[1])['source_pages']==pages


def test_uncited_ocr_disagreement_does_not_block_a_native_text_citation(repository):
    pages=deepcopy(table_pages())+[{'page':2,'text':'Unrelated image source','rows':[],
        'reading':{'method':'local_ocr','alternate_readings':[{'alternate_text':'Other reading'}]}}]
    model=Questions();_,attribution=run(repository,model,pages)
    assert len(model.calls)==2 and attribution['question_review']['status']=='verified'


def paid_questions(client,monkeypatch, *, reject=False, empty=False, hook=None, unknown=False):
    repo,cid,model,provider,endpoint,payload,task,module,permit=setup(client,'table',monkeypatch)
    seen=[]
    def complete(self,request):
        self.calls+=1;seen.append(request);packet=json.loads(request.prompt.split('\n',1)[1])
        if request.prompt_version==QUESTION_REVIEW_VERSION:
            content={'items':{key:{**PASS,**({'text_support':'unsupported'} if reject else {})} for key in packet['questions']}}
        else:
            content={'observations':[] if empty else [dict(dimension='terms',question='PRIVATE_SENTINEL: Please provide current supplier information?',source_ids=[packet['source_passages'][0]['source_id']])]}
        if hook:hook(repo,request,permit)
        return ModelResponse(content,'openai_compatible',self.model_id,'1',1,
            *( (None,None) if unknown else self.units),finish_reason='stop')
    monkeypatch.setattr(provider,'complete',MethodType(complete,provider))
    return repo,cid,provider,endpoint,payload,seen,permit


@pytest.mark.parametrize('diagnostics',[False,True])
def test_paid_rejection_retains_both_charges_and_only_opted_in_structured_diagnostics(client,monkeypatch,diagnostics):
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch,reject=True)
    payload['retain_diagnostics']=diagnostics
    response=client.post(url,json=payload)
    assert response.status_code==409,response.text
    assert response.json()['code']=='commercial_questions_withheld'
    assert response.json()['reason']=='verification_rejected'
    assert 'PRIVATE_SENTINEL' not in response.text
    assert provider.calls==2
    calls=repo.database.fetch_all('SELECT * FROM model_calls')
    assert len(calls)==2 and all(c['status']=='succeeded' and c['usage_state']=='reported' for c in calls)
    budgets=repo.database.fetch_all('SELECT * FROM budget_reservations')
    assert len(budgets)==2 and all(b['status']=='settled' and float(b['charged_aed'])>0 for b in budgets)
    saved=read_json(repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')['diagnostic_json'])
    assert saved['state']=='withheld' and len(saved['stages'])==2
    assert all(stage['content_sha256'] for stage in saved['stages'])
    assert ('PRIVATE_SENTINEL' in json.dumps(saved)) is diagnostics
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    before=deepcopy(calls); replay=client.post(url,json=payload)
    assert replay.status_code==409 and replay.json()['code']=='commercial_questions_withheld'
    assert provider.calls==2 and repo.database.fetch_all('SELECT * FROM model_calls')==before
    fallback={**payload,'request_key':'explicit-new-local-fallback','method':'deterministic','retain_diagnostics':False}
    local=client.post(url,json=fallback)
    assert local.status_code==201 and provider.calls==2
    assert local.json()['model']['provider']=='deterministic_table_extraction'


def test_paid_positive_and_zero_question_paths_have_truthful_stage_metadata(client,monkeypatch):
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    result=client.post(url,json=payload)
    assert result.status_code==201,result.text
    model=result.json()['model'];assert model['question_review']['status']=='verified' and provider.calls==2
    assert model['publication_permission']['id']==model['question_review']['attribution']['publication_permission']['id']==permit['id']
    assert result.json()['body']['assessment']['commercial_action']=='HOLD'
    assert client.post(url,json=payload).status_code==201 and provider.calls==2


def test_verifier_budget_denial_preserves_first_charge_without_retry(client,monkeypatch):
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    from saqr.controls import budget
    original=budget.reserve
    def deny_second(con,case,key,*args,**kwargs):
        if key.endswith(':question-review'):raise ValueError('Authored second-stage budget denial')
        return original(con,case,key,*args,**kwargs)
    monkeypatch.setattr(budget,'reserve',deny_second)
    response=client.post(url,json=payload)
    assert response.status_code==409 and response.json()['reason']=='verification_unavailable'
    assert provider.calls==1
    call=repo.database.fetch_one('SELECT * FROM model_calls');assert call['status']=='succeeded' and call['usage_state']=='reported'
    assert repo.database.fetch_one('SELECT status FROM budget_reservations')['status']=='settled'


def test_unknown_first_usage_remains_held_and_prevents_verifier(client,monkeypatch):
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch,unknown=True)
    response=client.post(url,json=payload)
    assert response.status_code==409,response.text
    assert provider.calls==1
    row=repo.database.fetch_one('SELECT * FROM model_calls');assert row['usage_state']=='unknown'
    assert repo.database.fetch_one('SELECT status FROM budget_reservations')['status']!='settled'
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')


@pytest.mark.parametrize('target',['draft','verification'])
def test_final_writer_rechecks_each_original_permit_after_both_completed_stages(client,monkeypatch,target):
    from saqr.controls.provider_data import ProviderDataPermissions
    from saqr.controls.operations import acting_as
    from saqr.controls.local_workspace import ACTOR
    from saqr.workflows import agent_documents
    newer={}
    def add_second(repo,request,permit):
        if request.prompt_version==REVIEW_VERSION:
            with acting_as(ACTOR):
                newer.update(ProviderDataPermissions(repo).approve(case_id=request.case_id,
                    provider_binding=repo.database.fetch_one('SELECT provider_binding FROM provider_data_approvals WHERE id=?',(permit['id'],))['provider_binding'],tasks=['commercial_review'],approved_by=ACTOR,
                    terms_confirmed=True,hours=1,reason='Separate authored current permission for the second initial stage.'))
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch,hook=add_second)
    original=agent_documents._record_model_call
    def expire_after_both(repository,case,attribution,status,*args,**kwargs):
        result=original(repository,case,attribution,status,*args,**kwargs)
        if status=='succeeded' and attribution.get('prompt_version')==QUESTION_REVIEW_VERSION:
            ident=permit['id'] if target=='draft' else newer['id']
            repo.database.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?",(ident,))
        return result
    monkeypatch.setattr(agent_documents,'_record_model_call',expire_after_both)
    response=client.post(url,json=payload)
    assert response.status_code==403,response.text
    assert provider.calls==2 and not repo.database.fetch_all('SELECT * FROM agent_analyses')
    assert all(c['status']=='succeeded' for c in repo.database.fetch_all('SELECT * FROM model_calls'))


@pytest.mark.parametrize('conflicted',[False,True])
def test_non_table_observations_cannot_bypass_review_or_broaden_original_task(repository,conflicted):
    class NonTable(Questions):
        def complete(self,request):
            if request.prompt_version==QUESTION_REVIEW_VERSION:
                return super().complete(request)
            self.calls.append(request);content=financial_offer()
            content['observations']=[dict(dimension='terms',question='Please provide a current source coverage period?',
                source=content['lines'][0]['source'])]
            return ModelResponse(content,'development_replay','fixture','1',0,10,10)
    pages=[{'page':1,'text':TEXT,'rows':[]}]
    if conflicted:pages[0]['reading']={'method':'local_ocr','alternate_readings':[{'alternate_text':'conflicting draft'}]}
    model=NonTable()
    if conflicted:
        with pytest.raises(CommercialQuestionsWithheld) as held:run(repository,model,pages)
        assert held.value.reason=='source_reading_unresolved' and len(model.calls)==1
    else:
        offer,attribution=run(repository,model,pages)
        assert len(model.calls)==2 and all(r.task=='commercial_extraction' for r in model.calls)
        assert attribution['question_review']['status']=='verified' and attribution['fact_method']=='model_extraction'


def test_question_hash_and_final_writer_reject_modified_ai_questions(client,monkeypatch):
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    response=client.post(url,json=payload);assert response.status_code==201,response.text
    analysis=response.json();offer=deepcopy(analysis['body']['offer'])
    offer['observations'][0]['question']='A different unsupported premise with the same original source?'
    recorded=client.post(f'/api/cases/{cid}/agent-analyses/{analysis["id"]}/record',json={
        'offer':offer,'review_note':'An explicit fixture note cannot carry over review authority to edited language.'})
    assert recorded.status_code==409 and 'Edited AI questions' in recorded.json()['detail']
    assert not repo.database.fetch_all('SELECT * FROM quotations') and provider.calls==2


@pytest.mark.parametrize('change',['stop','source','access'])
def test_late_control_change_withholds_after_two_charged_stages(client,monkeypatch,change):
    from saqr.workflows import agent_documents
    from saqr.controls.access import AccessService
    from saqr.controls.local_workspace import ACTOR
    from saqr.storage.database import json_text
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    original=agent_documents._record_model_call
    def change_after_review(repository,case,attribution,status,*args,**kwargs):
        value=original(repository,case,attribution,status,*args,**kwargs)
        if status=='succeeded' and attribution.get('prompt_version')==QUESTION_REVIEW_VERSION:
            if change=='stop':repo.stop_case(cid,'Late native buyer Stop in isolated fixture')
            elif change=='source':repo.database.execute("UPDATE documents SET sha256=? WHERE id=?",('0'*64,payload['document_id']))
            else:AccessService(repo.database).remove_role(ACTOR,'data_owner')
        return value
    monkeypatch.setattr(agent_documents,'_record_model_call',change_after_review)
    response=client.post(url,json=payload)
    assert response.status_code in {403,409} and 'PRIVATE_SENTINEL' not in response.text
    assert provider.calls==2 and not repo.database.fetch_all('SELECT * FROM agent_analyses')
    assert all(c['status']=='succeeded' for c in repo.database.fetch_all('SELECT * FROM model_calls'))
    assert all(b['status']=='settled' for b in repo.database.fetch_all('SELECT * FROM budget_reservations'))


def test_failed_verifier_keeps_usage_and_safe_hash_without_provider_prose_or_raw_diagnostics(client,monkeypatch):
    def fail(repo,request,permit):
        if request.prompt_version==QUESTION_REVIEW_VERSION:
            error=ModelUnavailable('PRIVATE_PROVIDER_DIAGNOSTIC',attribution={'input_units':100,'output_units':50,
                'finish_reason':'stop','provider_outcome':'response','response_schema_failed':True})
            error.rejected_content={'items':{'wrong':{'private':'PRIVATE_PROVIDER_DIAGNOSTIC'}}}
            raise error
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch,hook=fail)
    response=client.post(url,json=payload)
    assert response.status_code==409 and response.json()['reason']=='verification_invalid'
    assert 'PRIVATE_' not in response.text and provider.calls==2
    calls=repo.database.fetch_all('SELECT * FROM model_calls')
    assert [c['status'] for c in calls]==['succeeded','failed']
    assert all(c['usage_state']=='reported' for c in calls)
    assert all(b['status']=='settled' for b in repo.database.fetch_all('SELECT * FROM budget_reservations'))
    diagnostic=read_json(repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')['diagnostic_json'])
    assert len(diagnostic['stages'])==2 and all(stage['content_sha256'] for stage in diagnostic['stages'])
    assert 'PRIVATE_' not in json.dumps(diagnostic)+json.dumps(calls)


def test_original_permit_expiry_before_review_prevents_second_call(client,monkeypatch):
    from saqr.controls.provider_data import ProviderDataPermissions
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    original=ProviderDataPermissions.require_publication
    def expire(self,*args,**kwargs):
        repo.database.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?",(permit['id'],))
        return original(self,*args,**kwargs)
    monkeypatch.setattr(ProviderDataPermissions,'require_publication',expire)
    result=client.post(url,json=payload)
    assert result.status_code==409 and result.json()['reason']=='verification_unavailable'
    assert provider.calls==1 and not repo.database.fetch_all('SELECT * FROM agent_analyses')
    assert repo.database.fetch_one('SELECT status FROM model_calls')['status']=='succeeded'


def test_changed_saved_reading_and_tampered_question_hash_become_stale(client,monkeypatch):
    from saqr.storage.database import json_text
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    response=client.post(url,json=payload);assert response.status_code==201,response.text
    analysis=response.json();row=repo.database.fetch_one('SELECT pages_json FROM documents WHERE id=?',(payload['document_id'],))
    pages=read_json(row['pages_json']);pages[0]['reading']={'method':'native_pdf','image_text':'not_read','original_review_required':True}
    repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?',(json_text(pages),payload['document_id']))
    projected=client.get('/api/cases/'+cid).json()['agent_analyses'][0]
    assert projected['is_stale'] is True and provider.calls==2


@pytest.mark.parametrize('length',[501,1000,1001])
def test_non_table_question_capacity_is_preserved_without_truncation(repository,length):
    question='What supplier information is still unconfirmed? '+('x'*length)
    question=question[:length]
    class LongQuestion(Questions):
        def complete(self,request):
            if request.prompt_version==QUESTION_REVIEW_VERSION:
                packet=json.loads(request.prompt.split('\n',1)[1])
                assert packet['questions']['q1']['question']==question
                return super().complete(request)
            self.calls.append(request);content=financial_offer()
            content['observations']=[dict(dimension='terms',question=question,source=content['lines'][0]['source'])]
            return ModelResponse(content,'development_replay','fixture','1',0,10,10)
    model=LongQuestion();pages=[{'page':1,'text':TEXT,'rows':[]}]
    if length>1000:
        with pytest.raises(CommercialQuestionsWithheld):run(repository,model,pages)
        assert len(model.calls)==1
    else:
        offer,attribution=run(repository,model,pages)
        assert offer.observations[0].question==question and len(model.calls)==2
    assert CommercialReview.model_json_schema()['$defs']['CommercialReviewQuestion']['properties']['question']['maxLength']==500


@pytest.mark.parametrize('stage',['draft','verification'])
def test_late_original_permit_revocation_cannot_retain_new_raw_stage(client,monkeypatch,stage):
    from saqr.model_service.service import AccountedModelService
    from saqr.storage.database import utc_now
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    original=AccountedModelService.complete
    target=REVIEW_VERSION if stage=='draft' else QUESTION_REVIEW_VERSION
    def revoke_after_native_return(self,request,*args,**kwargs):
        result=original(self,request,*args,**kwargs)
        if request.prompt_version==target:
            repo.database.execute('UPDATE provider_data_approvals SET revoked_at=? WHERE id=?',(utc_now(),permit['id']))
        return result
    monkeypatch.setattr(AccountedModelService,'complete',revoke_after_native_return)
    result=client.post(url,json={**payload,'retain_diagnostics':True})
    assert result.status_code in {403,409},result.text
    saved=read_json(repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')['diagnostic_json'])
    current=next(item for item in saved['stages'] if item['stage']==stage)
    assert 'content' not in current and current['content_sha256']
    if stage=='draft':assert 'content' not in saved
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')


@pytest.mark.parametrize('count',[5,50,51])
def test_existing_non_table_batch_capacity_is_preserved_and_fully_reviewed(repository,count):
    class ManyQuestions(Questions):
        def complete(self,request):
            if request.prompt_version==QUESTION_REVIEW_VERSION:
                packet=json.loads(request.prompt.split('\n',1)[1])
                assert len(packet['questions'])==count and request.max_output_tokens==4096
                return super().complete(request)
            self.calls.append(request);content=financial_offer()
            content['observations']=[dict(dimension='terms',question=f'Which supplier fact for native item {n} needs review?',
                source=content['lines'][0]['source']) for n in range(count)]
            return ModelResponse(content,'development_replay','fixture','1',0,10,10)
    model=ManyQuestions();pages=[{'page':1,'text':TEXT,'rows':[]}]
    if count>50:
        with pytest.raises(CommercialQuestionsWithheld):run(repository,model,pages)
        assert len(model.calls)==1
    else:
        result,attribution=run(repository,model,pages)
        assert len(result.observations)==count and len(model.calls)==2
        assert attribution['question_review']['question_count']==count


def test_raw_capacity_failure_keeps_safe_stage_hash_without_partial_content(client,monkeypatch):
    from saqr.workflows import agent_documents
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    monkeypatch.setattr(agent_documents,'DIAGNOSTIC_BYTES',9000)
    response=client.post(url,json={**payload,'retain_diagnostics':True})
    assert response.status_code==409,response.text
    saved=read_json(repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')['diagnostic_json'])
    assert 'content' not in saved and saved['stages'][0]['content_sha256']
    assert saved['stages'][0]['raw_retention']=='withheld_capacity'


@pytest.mark.parametrize('stage',['draft','verification'])
def test_raw_stage_permit_expiry_during_serialization_is_rechecked_before_sql(client,monkeypatch,stage):
    from saqr.workflows import agent_documents
    repo,cid,provider,url,payload,seen,permit=paid_questions(client,monkeypatch)
    original=agent_documents.json_text;expired=[]
    def expire_at_serialization(value):
        if (not expired and isinstance(value,dict) and value.get('stages')
                and value['stages'][-1].get('stage')==stage and 'content' in value['stages'][-1]):
            connection=repo.database._read_connection.get()
            assert connection is not None and connection.in_transaction
            connection.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?",(permit['id'],))
            expired.append(True)
        return original(value)
    monkeypatch.setattr(agent_documents,'json_text',expire_at_serialization)
    response=client.post(url,json={**payload,'retain_diagnostics':True})
    assert response.status_code in {403,409} and expired
    saved=read_json(repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')['diagnostic_json'])
    current=next(item for item in saved['stages'] if item['stage']==stage)
    assert 'content' not in current and current['content_sha256']
    if stage=='draft':assert 'content' not in saved
