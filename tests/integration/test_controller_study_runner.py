import importlib.util
import json
from pathlib import Path

import pytest

from conftest import create_case
from saqr.model_service.service import ReplayModelService,ModelResponse
from saqr.storage.database import read_json
from saqr.workflows.case_flow import CaseFlow

spec=importlib.util.spec_from_file_location('controller_runner',Path(__file__).parents[2]/'evaluations/acc/runner.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)


class ToolPlanner(ReplayModelService):
    def __init__(self,*,change=None):self.change=change;self.calls=0
    def complete(self,request):
        self.calls+=1
        data=json.loads(request.prompt.split('\n',1)[1])
        allowed=data['allowed_tools']
        # The general agent can choose tools: deliberately finish early in this
        # engineering fixture. Fixed workflow is constrained to all six stages.
        selected=allowed[0] if len(allowed)==1 else 'finish'
        if self.change:self.change(self.calls)
        return ModelResponse({'tool':selected},'development_replay','fixture','1',1)


@pytest.mark.parametrize('arm',runner.ARMS)
def test_every_arm_executes_native_tools_with_shared_service(repository,arm):
    case=CaseFlow(repository).create_development_scenario();provider=ToolPlanner();flow=CaseFlow(repository,model=provider)
    result=runner.run_episode(flow,case,arm,study_id='fixture-matched',expected_input_digest=runner.input_digest(repository,case))
    assert result['status']=='completed' and result['quality_result']=='not_scored'
    assert len(result['steps'])==(6 if arm=='fixed_workflow' else 1)
    if arm=='fixed_workflow':assert {s['role'] for s in result['steps']}=={'brief','research','qualification','outreach','comparison'}
    assert provider.calls==len(result['steps'])
    assert not repository.database.fetch_all('SELECT * FROM outbox')
    with pytest.raises(ValueError,match='already admitted'):
        runner.run_episode(flow,case,arm,study_id='fixture-matched',expected_input_digest=runner.input_digest(repository,case))


def test_wrong_input_and_real_data_without_permission_never_call_model(repository):
    case=create_case(repository);provider=ToolPlanner();flow=CaseFlow(repository,model=provider)
    with pytest.raises(ValueError,match='frozen input'):
        runner.run_episode(flow,case,'tool_agent',study_id='fixture',expected_input_digest='0'*64)
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?",(case,))
    from saqr.controls.access import AccessService
    actor=AccessService(repository.database).ensure_development_principal().id
    with pytest.raises(PermissionError,match='dataset'):
        runner.run_episode(flow,case,'tool_agent',study_id='real-denied',actor=actor,expected_input_digest=runner.input_digest(repository,case))
    assert provider.calls==0


def test_invalid_model_tool_is_retained_failed_without_side_effect(repository):
    class Invalid(ToolPlanner):
        def complete(self,request):return ModelResponse({'tool':'purchase'},'development_replay','fixture','1',1)
    case=create_case(repository);flow=CaseFlow(repository,model=Invalid())
    with pytest.raises(Exception):runner.run_episode(flow,case,'tool_agent',study_id='invalid',expected_input_digest=runner.input_digest(repository,case))
    row=repository.database.fetch_one('SELECT * FROM controller_study_episodes')
    assert row['status']=='failed' and read_json(row['steps_json'])[0]['model_call_id']
    assert not repository.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('arm,expected',[('tool_agent',0),('full_refresh',1),('tool_agent_acc',1)])
def test_refresh_and_acc_have_distinct_effect_under_the_same_native_change(repository,arm,expected):
    contexts=[]
    case=create_case(repository)
    class Changing(ToolPlanner):
        def complete(self,request):
            self.calls+=1
            context=json.loads(request.prompt.split('\n',1)[1])['context'];contexts.append(context)
            if self.calls==1:
                repository.add_evidence(case,{'claim_key':'availability','claim_type':'supplier_statement','value':'unknown',
                    'evidence_status':'unresolved','source_label':'Constructed change','passage':'Availability is not confirmed.',
                    'scope':'fixture','version':1,'confidentiality':'case'})
            return ModelResponse({'tool':'read_questions' if self.calls==1 else 'finish'},'development_replay','fixture','1',1)
    flow=CaseFlow(repository,model=Changing())
    result=runner.run_episode(flow,case,arm,study_id='source-change',expected_input_digest=runner.input_digest(repository,case))
    assert len(contexts[1]['evidence'])==expected
    if arm=='tool_agent_acc':assert result['steps'][1]['controller']=='retrieve_re_ground'
    assert result['result']['state']=='incomplete' and result['quality_result']=='not_scored'


def test_general_agent_invokes_the_real_outreach_model_tool_without_sending(repository):
    case=create_case(repository)
    supplier=repository.add_supplier(case,name='Constructed supplier',website=None,data_label='development_fixture')
    class Drafting(ToolPlanner):
        def complete(self,request):
            if request.task=='rfq':return ModelResponse({'text':'Please confirm delivery and all remaining terms. No purchase is committed.','source_ids':[]},'development_replay','fixture','1',1)
            self.calls+=1
            return ModelResponse({'tool':'draft_request','supplier_id':supplier} if self.calls==1 else {'tool':'finish'},'development_replay','fixture','1',1)
    flow=CaseFlow(repository,model=Drafting())
    result=runner.run_episode(flow,case,'tool_agent',study_id='native-outreach',expected_input_digest=runner.input_digest(repository,case))
    assert result['model_calls']==3
    drafts=repository.database.fetch_all('SELECT * FROM generation_drafts')
    assert len(drafts)==1 and drafts[0]['surface']=='rfq' and drafts[0]['status']=='proposed'
    assert not repository.database.fetch_all('SELECT * FROM outbox')
    assert {r['agent'] for r in repository.database.fetch_all('SELECT * FROM model_calls')}=={'supplier_intelligence','supplier_engagement'}


def test_real_study_requires_exact_approved_dataset_membership(repository,tmp_path):
    from saqr.controls.access import AccessService
    from saqr.contracts.schemas import AcademicDatasetInput
    from saqr.evidence.academic import AcademicRegistry
    case=create_case(repository)
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?",(case,))
    access=AccessService(repository.database);actor=access.ensure_development_principal().id
    access.grant_case(actor,case,'owner',granted_by='constructed-test')
    reviewer=access.upsert_oidc_principal(issuer='https://constructed.invalid',subject='independent',display_name='Constructed separate reviewer',email=None).id
    access.assign_role(reviewer,'reviewer',assigned_by=actor)
    access.grant_case(reviewer,case,'view',granted_by='constructed-test')
    digest=runner.input_digest(repository,case);source=tmp_path/'constructed-study.json'
    source.write_text(json.dumps({'case_input_digests':[digest]}))
    registry=AcademicRegistry(repository.database,dataset_sources={'constructed':source},result_artifacts={})
    dataset=registry.request_dataset(actor,AcademicDatasetInput(track='ai_in_production',name='Constructed permission fixture',source_key='constructed',permission_basis='Offline test only; no real data',intended_use='Controller engineering gate'))
    registry.decide_dataset(dataset['id'],actor,'permitted','Constructed test permission only')
    assignment=registry.assign_reviewer(actor,track='ai_in_production',reviewer_id=reviewer,review_role='independent_reviewer')
    common=dict(dataset_source=source,expected_input_digest=digest)
    runner._research_gate(repository,case,actor,dataset['id'],assignment['id'],**common)
    with pytest.raises(PermissionError,match='not included'):
        runner._research_gate(repository,case,actor,dataset['id'],assignment['id'],dataset_source=source,expected_input_digest='0'*64)
    source.write_text(json.dumps({'case_input_digests':['0'*64]}))
    with pytest.raises(PermissionError,match='bytes differ'):
        runner._research_gate(repository,case,actor,dataset['id'],assignment['id'],**common)
