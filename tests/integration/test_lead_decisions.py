"""No poll-driven decisions, native support review and private-context exclusion."""
import json
import pytest

from test_delegation_accounting import setup, parent
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.workflows.goal_runner import GoalRunner
from saqr.workflows.lead_decision import HOLD_REASON, decide


class StrategyReplay(ReplayModelService):
    def __init__(self, *, omit_review=False, reject_review=False, mutate_review=None):
        super().__init__({}); self.requests = []
        self.omit_review = omit_review; self.reject_review = reject_review; self.mutate_review = mutate_review

    def complete(self, request):
        self.requests.append(request)
        if request.task == 'lead_decision':
            return ModelResponse({'kind':'strategy', 'basis':request.response_schema['properties']['basis']['const'],
                'option_id':None, 'claims':[{'kind':'proposal','text':'Check the permitted case evidence before choosing the next supplier question.',
                    'source_refs':['buyer_goal','delegated_scope']}], 'buyer_question':None,
                'reason':'Review the evidence against the buyer’s request before choosing the next supplier question.'},
                'development_replay','fixture','1',1)
        assert request.task == 'lead_review'
        items = json.loads(request.prompt.rsplit('\n',1)[1])['items']
        result = {key:{'text_support':'unsupported' if self.reject_review else 'supported',
                       'reason':'Authored review fixture for complete contract coverage.'} for key in items}
        if self.omit_review: result.pop('reason')
        if self.mutate_review: self.mutate_review()
        return ModelResponse(result,'development_replay','fixture','1',1)


def test_case_specific_strategy_gets_one_complete_accounted_review(client):
    model = StrategyReplay(); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client); runner = GoalRunner(client.app.state.flow); case = view['id']
    packet = runner._lead_packet(case,actor)
    result = decide(runner.flow,case,packet,current_packet=lambda:runner._lead_packet(case,actor))
    assert result['status'] == 'reviewed' and result['review'] == 'complete_text_support'
    assert result['content']['claims'][0]['kind'] == 'proposal'
    assert set(result['review_receipt']['item_ids']) == {'reason','claim_0'}
    assert parent(repo,case)['decisions_used'] == 1
    assert [r.task for r in model.requests] == ['lead_decision','lead_review']
    # Validate the actual workflow requests against the production adapter without dispatch.
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='fixture')
    for request in model.requests:
        assert provider.request_body(request)['response_format'] == {'type': 'json_object'}
    assert len(repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))) == 2
    assert decide(runner.flow,case,packet,current_packet=lambda:runner._lead_packet(case,actor)) == result
    assert len(model.requests) == 2


def test_incomplete_review_withholds_all_prose_without_retry(client):
    model = StrategyReplay(omit_review=True); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client); runner = GoalRunner(client.app.state.flow); case = view['id']
    packet = runner._lead_packet(case,actor)
    result = decide(runner.flow,case,packet,current_packet=lambda:runner._lead_packet(case,actor))
    assert result['status'] == 'withheld' and 'content' not in result
    assert len(model.requests) == 2
    assert decide(runner.flow,case,packet,current_packet=lambda:runner._lead_packet(case,actor)) == result
    assert len(model.requests) == 2


def test_native_decision_and_support_review_use_provider_envelope(client, monkeypatch):
    from saqr.model_service.service import AccountedModelService
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='IFM/K2-Horizon-375B-A23B')
    monkeypatch.setattr(AccountedModelService, 'lead_profile', property(lambda self: dict(provider.lead_profile)))
    model = StrategyReplay(); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client); runner = GoalRunner(client.app.state.flow); case = view['id']
    packet = runner._lead_packet(case, actor)
    result = decide(runner.flow, case, packet, current_packet=lambda: runner._lead_packet(case, actor))
    assert result['status'] == 'reviewed'
    assert [r.task for r in model.requests] == ['lead_decision', 'lead_review']
    for request in model.requests:
        assert request.max_output_tokens == 32768 and request.reasoning_effort == 'high'
        assert 0 < request.timeout_seconds <= 120
        assert provider.request_body(request)['max_tokens'] == 32768
    assert decide(runner.flow, case, packet, current_packet=lambda: runner._lead_packet(case, actor)) == result
    assert len(model.requests) == 2


def test_source_change_during_support_review_withholds_decision(client):
    model = StrategyReplay(); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client); case=view['id']; runner=GoalRunner(client.app.state.flow)
    model.mutate_review=lambda:repo.database.execute("UPDATE cases SET jurisdiction='Changed' WHERE id=?",(case,))
    packet=runner._lead_packet(case,actor)
    result=decide(runner.flow,case,packet,current_packet=lambda:runner._lead_packet(case,actor))
    assert result['status']=='withheld' and 'content' not in result
    assert len(model.requests)==2


def test_private_question_and_its_answer_lineage_stay_local(client):
    from saqr.storage.working_brief import WorkingBrief
    from saqr.workflows.lead_context import buyer_context
    repo, view, actor, _, _ = setup(client); case=view['id']; service=WorkingBrief(repo)
    evidence=repo.add_evidence(case,{'claim_key':'private_condition','claim_type':'capability','value':None,
        'evidence_status':'unresolved','source_label':'Local-only source','passage':'PRIVATE-SENTINEL is unresolved.',
        'scope':'qualification','confidentiality':'private'})
    service.patch(case,{'request_key':'private-question','expected_draft_version':1,
        'facts':[{'key':'private_condition','label':'Private condition','role':'buyer_unknown','value':None,'state':'unknown',
            'origin':'existing_record','sources':[{'kind':'evidence','id':evidence,'passage':'PRIVATE-SENTINEL is unresolved.'}]}],
        'questions':[{'fact_key':'private_condition','text':'Should PRIVATE-SENTINEL stay?',
            'reason':'Resolve the local condition.','blocks':['compare_offers']}]},actor)
    runner=GoalRunner(client.app.state.flow)
    assert 'PRIVATE-SENTINEL' not in json.dumps(runner._lead_packet(case,actor)['context'])
    question=service.projection(case)['questions'][0]
    service.answer(case,question['id'],{'request_key':'private-answer','expected_draft_version':2,
        'expected_question_version':question['version'],'answer':'Keep PRIVATE-SENTINEL.','value':'PRIVATE-SENTINEL'},actor)
    brief, constraints, questions=buyer_context(repo,case)
    assert brief['facts'][0]['sources'][0]['kind']=='answer'
    assert constraints==[] and questions==[]
    assert 'PRIVATE-SENTINEL' not in json.dumps(runner._lead_packet(case,actor)['context'])


class LeadReplay(ReplayModelService):
    def __init__(self, *, unsupported=False, mutate=None):
        super().__init__({})
        self.requests = []
        self.unsupported = unsupported
        self.mutate = mutate

    def complete(self, request):
        self.requests.append(request)
        context = json.loads(request.prompt.rsplit('\n', 1)[1])
        if request.task == 'lead_review':
            return ModelResponse({key:{'text_support':'unsupported', 'reason':'Authored unsupported premise.'}
                for key in context['items']}, 'development_replay','fixture','1',1)
        assert request.task == 'lead_decision'
        content = {'kind': 'hold', 'basis': request.response_schema['properties']['basis']['const'],
                   'option_id': None, 'claims': [], 'buyer_question': None,
                   'reason': 'The supplier is qualified.' if self.unsupported else HOLD_REASON}
        if self.mutate:
            self.mutate()
        return ModelResponse(content, 'development_replay', 'fixture', '1', 1)


def test_repeated_wakes_return_one_retained_decision(client):
    model = LeadReplay()
    client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client)
    runner = GoalRunner(client.app.state.flow)
    case = view['id']
    prepared = runner._lead_packet(case, actor)
    first = decide(runner.flow, case, prepared, current_packet=lambda: runner._lead_packet(case, actor))
    assert first['status'] == 'reviewed'
    for _ in range(3):
        current = runner._lead_packet(case, actor)
        assert current['basis'] == prepared['basis']
        assert decide(runner.flow, case, current, current_packet=lambda: runner._lead_packet(case, actor)) == first
    assert len(model.requests) == parent(repo, case)['decisions_used'] == 1
    assert repo.database.fetch_one('SELECT COUNT(*) n FROM model_calls')['n'] == 1


def test_unsupported_reason_is_withheld_and_never_retried(client):
    model = LeadReplay(unsupported=True)
    client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client)
    runner = GoalRunner(client.app.state.flow)
    prepared = runner._lead_packet(view['id'], actor)
    first = decide(runner.flow, view['id'], prepared, current_packet=lambda: runner._lead_packet(view['id'], actor))
    assert first['status'] == 'withheld'
    assert 'qualified' not in json.dumps(parent(repo, view['id']))
    assert decide(runner.flow, view['id'], prepared, current_packet=lambda: runner._lead_packet(view['id'], actor)) == first
    assert len(model.requests) == 2
    assert first['validation']['code'] == 'unsupported_material'
    assert repo.database.fetch_one('SELECT status FROM model_calls')['status'] == 'failed'


def test_pause_resume_does_not_retry_a_withheld_decision_without_changed_inputs(client):
    from saqr.storage.working_brief import WorkingBrief
    model = LeadReplay(unsupported=True); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client); case = view['id']; runner = GoalRunner(client.app.state.flow)
    prepared = runner._lead_packet(case, actor)
    first = decide(runner.flow, case, prepared, current_packet=lambda: runner._lead_packet(case, actor))
    assert first['status'] == 'withheld'
    for action in ['pause', 'resume']:
        brief = WorkingBrief(repo).projection(case)
        runner.control(case, dict(request_key='control-'+action, expected_draft_version=brief['draft_version'],
            action=action, reason='Buyer requested '+action), actor)
    fresh = runner._lead_packet(case, actor)
    assert fresh['basis'] != prepared['basis']
    assert fresh['attempt_basis'] == prepared['attempt_basis']
    assert decide(runner.flow, case, fresh, current_packet=lambda: runner._lead_packet(case, actor)) == first
    assert len(model.requests) == 2
    assert parent(repo, case)['decisions_used'] == 1
    brief = WorkingBrief(repo).projection(case)
    WorkingBrief(repo).statement(case, dict(request_key='new-input', expected_draft_version=brief['draft_version'],
        message='Prioritize delivery certainty over price.'), actor)
    changed = runner._lead_packet(case, actor)
    assert changed['attempt_basis'] != fresh['attempt_basis']


def test_changed_sources_withhold_late_decision_and_keep_usage(client):
    model = LeadReplay()
    client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client)
    case = view['id']
    model.mutate = lambda: repo.database.execute("UPDATE cases SET jurisdiction='Changed area' WHERE id=?", (case,))
    runner = GoalRunner(client.app.state.flow)
    prepared = runner._lead_packet(case, actor)
    result = decide(runner.flow, case, prepared, current_packet=lambda: runner._lead_packet(case, actor))
    assert result['status'] == 'withheld'
    assert len(model.requests) == parent(repo, case)['decisions_used'] == 1
    assert repo.database.fetch_one('SELECT status FROM model_calls')['status'] == 'failed'


def test_first_message_and_independent_brief_changes_never_delegate(client):
    from test_goal_first_intake import enable, create
    from saqr.storage.working_brief import WorkingBrief
    model = LeadReplay()
    client.app.state.flow.model = model
    actor = enable(client)
    view = create(client)
    repo = client.app.state.repository
    WorkingBrief(repo).statement(view['id'], {'request_key': 'brief-only', 'expected_draft_version': 1,
                                'message': 'Help refine this brief only.'}, actor)
    assert GoalRunner(client.app.state.flow).advance(view['id'])['status'] == 'needs_buyer'
    assert model.requests == []
    assert repo.database.fetch_all('SELECT * FROM actions WHERE case_id=?', (view['id'],)) == []


def test_decision_has_one_durable_native_action_and_unchanged_identity(client):
    model = LeadReplay(); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client)
    runner = GoalRunner(client.app.state.flow)
    prepared = runner._lead_packet(view['id'], actor)
    result = decide(runner.flow, view['id'], prepared, current_packet=lambda: runner._lead_packet(view['id'], actor))
    action = repo.database.fetch_one("SELECT * FROM actions WHERE action_type='lead_decision'")
    assert action['id'] == result['action_id'] and action['idempotency_key'] == result['key']
    assert action['actor_role'] == 'lead' and action['status'] == 'proposed'
    assert runner._lead_packet(view['id'], actor)['basis'] == prepared['basis']


def test_research_private_derivatives_never_enter_lead_prompt(client):
    from saqr.storage.database import json_text
    from saqr.workflows.goal_runner import GoalRunner
    from test_goal_first_workflow import scope_payload
    model = LeadReplay(); client.app.state.flow.model = model
    repo, view, actor, _, _ = setup(client, max_work_items=2)
    runner = GoalRunner(client.app.state.flow)
    runner.scope(view['id'], {**scope_payload(view), 'execution':'delegated'}, actor)
    row = repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (view['id'],))
    native = json.loads(row['state_json'])
    native.update(historical_suppliers=[{'source_id':'missing-private-source','name':'Private sentinel supplier'}],
                  supplier_questions=[{'id':'private-question','supplier_id':'private-supplier','question':'Private sentinel question'}],
                  findings=[{'source_id':'missing-private-source','text':'Private sentinel finding'}],conversation=[{'text':'Private sentinel history'}])
    repo.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?', (json_text(native),view['id']))
    prepared = runner._lead_packet(view['id'],actor)
    assert 'Private sentinel' not in json.dumps(prepared['context'])


def test_exhausted_work_items_do_not_consume_a_lead_decision(client):
    from saqr.workflows.coordination import admit_work
    repo, view, actor, _, delegation = setup(client)
    model=LeadReplay();client.app.state.flow.model=model
    with repo.database.transaction() as con:
        admit_work(repo,con,view['id'],delegation['run_id'],'qualify_supplier',{},key='last-item')
    result=GoalRunner(client.app.state.flow)._delegated_step(view['id'],actor)
    assert result[0]=='needs_buyer' and model.requests==[]
    assert parent(repo,view['id'])['decisions_used']==0


@pytest.mark.parametrize('source_tail',['','\nNamed supplier private eligibility sentinel requires review.'])
def test_lead_commercial_facts_are_source_validated_and_expiry_sensitive(client,source_tail):
    from test_commercial_intelligence import TEXT, offer
    from test_coordination_execution import confirm_quantity
    from saqr.contracts.commercial import CommercialOffer
    repo, view, actor, _, _ = setup(client, max_work_items=2)
    case = view['id']; supplier = confirm_quantity(repo, view, actor)
    from saqr.storage.goal_first import SourcingEntry
    from saqr.storage.working_brief import WorkingBrief
    current = WorkingBrief(repo).projection(case)
    SourcingEntry(repo).settle(case, dict(request_key='settle-initial', expected_draft_version=current['draft_version'], expected_input_version=current['input_version'], document_ids=[]), actor)
    doc = client.post(f'/api/cases/{case}/documents', params={'agent':'commercial_intelligence','capability':'comparison','supplier_id':supplier},
                      files={'file':('authored-offer.txt', (TEXT+source_tail).encode(), 'text/plain')})
    assert doc.status_code == 201, doc.text
    current = WorkingBrief(repo).projection(case)
    SourcingEntry(repo).settle(case, dict(request_key='settle-offer', expected_draft_version=current['draft_version'], expected_input_version=current['input_version'], document_ids=[doc.json()['id']]), actor)
    evidence = repo.add_evidence(case, {'supplier_id':supplier,'document_id':doc.json()['id'],
        'claim_key':'quotation','claim_type':'commercial_terms','value':{},'evidence_status':'supplier_stated',
        'source_label':'Authored offer','passage':TEXT+source_tail,'scope':'quotation'})
    from saqr.controls.operations import acting_as
    with acting_as(actor):
        quote, _ = repo.add_quotation(case, {'supplier_id':supplier,'source_evidence_id':evidence,
            'currency':'AED','commercial':CommercialOffer.model_validate(offer()).model_dump()})
    runner = GoalRunner(client.app.state.flow)
    with acting_as(actor):
        first = runner._lead_packet(case, actor)
    facts = first['context']['commercial_facts']
    assert len(facts) == 1 and facts[0]['facts']['quoted_grand_total'] == '123420'
    assert 'Synthetic supplier' not in json.dumps(first['context'])
    assert TEXT not in json.dumps(first['context'])
    if source_tail:
        assert source_tail.strip() not in json.dumps(first['context'])
        assert facts[0]['analysis']['commercial_action']=='HOLD'
        assert any('Price applicability unresolved' in text for text in facts[0]['analysis']['unknowns'])
    repo.database.execute("UPDATE quotations SET valid_until='2000-01-01T00:00:00+00:00' WHERE id=?", (quote,))
    with acting_as(actor):
        expired = runner._lead_packet(case, actor)
    assert expired['context']['commercial_facts'] == [] and expired['basis'] != first['basis']
    repo.database.execute('UPDATE quotations SET valid_until=NULL WHERE id=?', (quote,))
    repo.database.execute("UPDATE evidence SET valid_until='2000-01-01T00:00:00+00:00' WHERE id=?", (evidence,))
    with acting_as(actor):
        assert runner._lead_packet(case, actor)['context']['commercial_facts'] == []


def test_confirmed_private_evidence_does_not_become_lead_disclosure_permission(client):
    from test_coordination_execution import confirm_quantity
    from saqr.storage.database import json_text
    repo, view, actor, _, _ = setup(client, max_work_items=2)
    case = view['id']; supplier = confirm_quantity(repo, view, actor)
    evidence = repo.add_evidence(case, {'supplier_id':supplier,'claim_key':'quantity',
        'claim_type':'capability','value':2,'evidence_status':'supported',
        'source_label':'Private Research fixture','passage':'Private sentinel quantity 2','scope':'qualification'})
    row = repo.database.fetch_one('SELECT * FROM working_brief_versions WHERE case_id=? ORDER BY version DESC LIMIT 1', (case,))
    facts = json.loads(row['facts_json'])
    facts[0]['sources'] = [{'kind':'evidence','id':evidence,'passage':'Private sentinel quantity 2','page':None}]
    repo.database.execute('UPDATE working_brief_versions SET facts_json=? WHERE case_id=? AND version=?',
        (json_text(facts),case,row['version']))
    packet = GoalRunner(client.app.state.flow)._lead_packet(case, actor)
    assert packet['context']['confirmed_buyer_constraints'] == []
    assert packet['context']['constraints_retained_locally'] == 1
    assert 'Private sentinel' not in json.dumps(packet['context'])


def test_concise_reason_without_claims_still_receives_complete_review(client):
    class Concise(StrategyReplay):
        def complete(self, request):
            response = super().complete(request)
            if request.task == 'lead_decision':
                response.content['claims'] = []
            return response
    model=Concise();client.app.state.flow.model=model
    repo,view,actor,_,_=setup(client);runner=GoalRunner(client.app.state.flow)
    packet=runner._lead_packet(view['id'],actor)
    result=decide(runner.flow,view['id'],packet,current_packet=lambda:runner._lead_packet(view['id'],actor))
    assert result['status']=='reviewed' and result['review']=='complete_text_support'
    assert result['review_receipt']['item_ids']==['reason']
    assert [r.task for r in model.requests]==['lead_decision','lead_review']


def test_selected_option_is_in_complete_review_and_rejection_keeps_only_safe_verdicts(client):
    class Selected(StrategyReplay):
        def complete(self,request):
            response=super().complete(request)
            if request.task=='lead_decision':
                option=json.loads(request.prompt.rsplit('\n',1)[1])['options'][0]
                response.content.update(kind='execute', option_id=option['option_id'])
            else:
                context=json.loads(request.prompt.rsplit('\n',1)[1])
                assert context['selected_option']['option_id'] == context['context']['options'][0]['option_id']
                response.content['reason']={'text_support':'unsupported','reason':'REJECTED-PROSE-SENTINEL'}
            return response
    model=Selected();client.app.state.flow.model=model
    repo,view,actor,_,_=setup(client);runner=GoalRunner(client.app.state.flow)
    from test_coordination_execution import confirm_quantity
    confirm_quantity(repo,view,actor)
    packet=runner._lead_packet(view['id'],actor)
    result=decide(runner.flow,view['id'],packet,current_packet=lambda:runner._lead_packet(view['id'],actor))
    assert result['status']=='withheld' and 'content' not in result
    assert result['validation']['verdicts']['reason']=='unsupported'
    assert result['validation']['review_attempt_id']
    assert 'REJECTED-PROSE-SENTINEL' not in json.dumps(parent(repo,view['id']))
