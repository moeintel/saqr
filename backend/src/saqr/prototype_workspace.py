"""Authored synthetic inputs, executed by the existing Saqr workflows."""
import json
from datetime import UTC, datetime

from saqr.controls.identity import AuthSettings
from saqr.controls.operations import acting_as
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.model_service.service import UnavailableModelService
from saqr.prototype import PrototypeAllowance
from saqr.storage.database import json_text, read_json

RESEARCH_PROTOCOL = 'unified-synthetic-v1'
ROBOT_CATEGORY = 'Research & Labs'
ROBOT_PURCHASE = 'Research robot arms'
ROBOT_TEXT = ('Cedar Automation Lab supplies fictional R6 Scholar research robot arms in Abu Dhabi. '
              'Each arm has a 5 kg payload, 910 mm reach and a ROS 2 Jazzy SDK. '
              'Stock and commissioning dates require a written quotation. This is constructed prototype data.')


def workspace(folder, *, port=4316):
    from saqr.api.app import create_app
    app = create_app(database_path=folder/'saqr.db', document_path=folder/'documents',
        mailbox_path=folder/'mailbox', model_service=UnavailableModelService(),
        search_adapter=DisabledSearchAdapter(),
        auth_settings=AuthSettings(environment='development', mode='development',
                                   local_origin=f'http://127.0.0.1:{port}'))
    app.state.prototype = PrototypeAllowance(app.state.repository)
    from saqr.prototype_simulation import install_simulation
    install_simulation(app)
    return app


def seed(app):
    repo = app.state.repository
    if repo.database.fetch_one('SELECT id FROM cases LIMIT 1'):
        raise ValueError('Seed requires a new empty synthetic workspace')
    actor = app.state.access.ensure_development_principal().id
    app.state.settings.ensure_initial_config(actor)
    config = repo.database.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    values = read_json(config['config_json']); values['goal_first_entry'] = True
    # Exercise the same unified Research path as the product. Only the input
    # corpus is constructed; retrieval, schemas and complete review stay native.
    values.setdefault('integrations', {}).setdefault('supplier_index', {}).update(
        category=ROBOT_CATEGORY, purchase=ROBOT_PURCHASE, area='Abu Dhabi')
    repo.database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(values), config['id']))
    cases = {}
    from saqr.contracts.roles import OWNERS
    for capability, title in [('brief','Lead · synthetic chair sourcing'),
                              ('qualification','Qualification · synthetic supplier checks'),
                              ('comparison','Compare · synthetic chair offers'),
                              ('outreach','Engage · synthetic quotation clarification')]:
        case = app.state.flow.create_development_scenario()
        app.state.access.grant_case(actor, case, 'owner', granted_by=actor)
        # This newly constructed fixture has no imported/private data or history.
        repo.database.execute('UPDATE cases SET title=? WHERE id=?', (title, case))
        with repo.database.transaction() as con:
            repo.record_agent_entry(con, case, capability,
                                    'user_direct_new', requirement_version=1)
        view = repo.get_case_view(case)
        mandate = {**view['mandate'], 'operating_budget': '10', 'allowed_actions': ['draft_rfq','compare_offers','clarify_terms']}
        repo.revise_authority(case, mandate, view['completion'], 'Approved synthetic prototype only; no external effects.', view['active_authority_version'])
        cases[capability] = case
    case = repo.create_case(title='Explore · synthetic R6 Scholar robot arms',
        description='Find two R6 Scholar research robot arms with the ROS 2 Jazzy SDK for delivery and commissioning in Abu Dhabi. Confirm stock and the commissioning timeline.',
        category=ROBOT_PURCHASE, jurisdiction='Abu Dhabi', language='en',
        mandate={'allowed_actions': ['draft_rfq','compare_offers'], 'allowed_recipients': [],
                 'operating_budget': '10', 'max_follow_ups': 0, 'max_negotiation_rounds': 0, 'purchase_authority': False},
        completion={'minimum_qualified_suppliers': 1, 'minimum_comparable_quotes': 1},
        requirements=[], unresolved=[], data_label='development_fixture',
        entry_agent=OWNERS['research'], entry_capability='research')
    app.state.access.grant_case(actor, case, 'owner', granted_by=actor)
    cases['research'] = case
    repo.add_evidence(case, {'claim_key':'synthetic_robot_catalog',
        'claim_type':'capability', 'value':None, 'evidence_status':'supplier_stated',
        'source_label':'Fictional Cedar Automation Lab catalog',
        'source_uri':'https://cedar-automation.example/', 'passage':ROBOT_TEXT,
        'scope':'research', 'confidentiality':'case'})
    from saqr.storage.supplier_index import SupplierIndex
    from saqr.storage.database import utc_now
    index = SupplierIndex(repo.database)
    index.save_profile({'id':'prototype-cedar-robot-arms', 'label':'Constructed supplier page',
        'kind':'trusted_hub', 'family':'supplier', 'permission':'permitted',
        'permission_basis':'Authored synthetic fixture only; no remote acquisition or real supplier permission.',
        'category':ROBOT_CATEGORY, 'area':'Abu Dhabi', 'fixture':True,
        'seed_urls':['https://cedar-automation.example/']}, actor=actor)
    index.publish('prototype-cedar-robot-arms', {'url':'https://cedar-automation.example/',
        'title':'Cedar Automation Lab', 'supplier_name':'Cedar Automation Lab',
        'supplier_website':'https://cedar-automation.example/', 'text':ROBOT_TEXT,
        'family':'supplier', 'captured_at':utc_now(), 'checked_at':utc_now()})
    configure_research(app, {'research_protocol':RESEARCH_PROTOCOL})
    app.state.prototype.approve_synthetic_corpus()
    # Adopt constructed Lead inputs before freezing them. Validation must never
    # reapprove a case that a browser edit or upload may have changed meanwhile.
    from saqr.storage.working_brief import WorkingBrief
    view = repo.get_case_view(cases['brief'])
    brief = WorkingBrief(repo)
    brief.adopt(view['id'], {'request_key':'prototype-adopt',
        'expected_context_fingerprint':view['context_fingerprint'],
        'expected_native_requirement_version':view['active_requirement_version'],
        'expected_authority_version':view['active_authority_version']}, actor)
    # Adoption alone does not establish disclosure provenance. Construct the
    # buyer statement and exact native confirmation before the model allowance.
    wording = 'Source 200 ergonomic task chairs meeting EN 1335 for delivery within 10 days.'
    statement = brief.statement(view['id'], {'request_key':'prototype-buyer-statement',
        'expected_draft_version':brief.projection(view['id'])['draft_version'], 'message':wording}, actor)
    brief.patch(view['id'], {'request_key':'prototype-buyer-constraints',
        'expected_draft_version':brief.projection(view['id'])['draft_version'],
        'facts':[{'key':rule['key'], 'label':rule['label'], 'role':'supplier_requirement',
            'value':rule['value'], 'state':'proposed', 'origin':'buyer_statement', 'requirement':rule,
            'sources':[{'kind':'statement','id':statement['statement_id'],'passage':wording}]}
            for rule in view['requirements']['requirements']], 'questions':[]}, actor)
    state = brief.projection(view['id'])
    command = {'request_key':'prototype-propose-confirmation', 'expected_draft_version':state['draft_version'],
        'expected_confirmed_requirement_version':state['confirmed_requirement_version'],
        'expected_native_requirement_version':view['active_requirement_version'],
        'selected_fact_ids':[fact['id'] for fact in state['facts']]}
    decision = brief.propose_confirmation(view['id'], command, actor)
    confirmation = {**command, **decision, 'request_key':'prototype-confirm-constraints',
        'expected_decision_version':decision['decision_version'],
        'correction_note':'Authored synthetic buyer confirms these exact constructed constraints.'}
    confirmation.pop('parameters_digest'); confirmation.pop('decision_version')
    brief.confirm(view['id'], confirmation, actor)
    for case in cases.values():
        app.state.prototype.approve_synthetic_inputs(case)
    return {'actor': actor, 'cases': cases, 'research_protocol':RESEARCH_PROTOCOL,
            'data': 'All suppliers, requests, offers and source text are synthetic.'}


def configure_research(app, manifest):
    """Reopening old prototypes preserves their original disabled-source path."""
    if manifest.get('research_protocol') == RESEARCH_PROTOCOL:
        from saqr.integrations.search.owned_index import SupplierIndexAdapter
        app.state.flow.search = SupplierIndexAdapter(app.state.repository.database, fixture=True)


def validate(app, manifest, report_path):
    """One finite validation. Failure is retained; there is no automatic retry."""
    repo, flow = app.state.repository, app.state.flow
    actor, cases = manifest['actor'], manifest['cases']
    results = []

    def step(name, case, fn):
        try:
            with app.state.prototype.validation_scope(), acting_as(actor):
                result = fn()
            # Interpret terminal native state, never success merely because no exception escaped.
            terminal = result[-1] if isinstance(result, list) and result else result
            status = terminal.get('status') if isinstance(terminal, dict) else None
            completed = status in {'succeeded','decision_ready','proposed','complete','ready_for_qualification','answer_ready'}
            if name == 'Native qualification':
                assessments = result.get('assessments', []) if isinstance(result, dict) else []
                completed = bool(assessments) and all(
                    isinstance(item, dict) and item.get('qualification_status') in {'qualified','failed','unknown'}
                    for item in assessments)
            blocked = status in {'failed','blocked','withheld','uncertain','unavailable'}
            reviewed_partial = (status == 'diminishing_returns' and isinstance(terminal, dict)
                                and (terminal.get('state', {}).get('review') or {}).get('complete')
                                and terminal.get('state', {}).get('review_current'))
            results.append({'step': name, 'case': case, 'status': 'completed' if completed else 'partial' if reviewed_partial else 'blocked' if blocked else 'needs_buyer' if status == 'needs_buyer' else 'incomplete', 'result': result})
        except Exception as exc:
            results.append({'step': name, 'case': case, 'status': 'blocked', 'reason': str(exc)})
        report_path.write_text(json.dumps({'steps': results, 'allowance': app.state.prototype.snapshot()}, indent=2, default=str)+'\n')

    from saqr.workflows.agent_conversation import converse
    for capability, question in [
        ('brief', 'Explain a sourcing strategy for this synthetic case, including the next buyer decision.'),
        ('qualification', 'Explain which current mandatory conditions need further evidence. Do not infer a pass.'),
        ('comparison', 'Explain the native comparison and the open costs. Do not invent amounts.'),
        ('outreach', 'Propose a concise supplier clarification about the unresolved delivery terms.')]:
        case = cases[capability]
        step(capability+' independent AI', case, lambda c=case, cap=capability, q=question:
             converse(repo, flow.model, c, cap, {'request_key':'prototype-independent-'+cap, 'message':q}))

    case = cases['qualification']
    step('Native qualification', case, lambda: flow.qualify_case(case))
    case = cases['comparison']
    step('Native commercial comparison', case, lambda: flow.compare_case(case))
    case = cases['outreach']
    supplier = repo.get_case_view(case)['suppliers'][0]['id']
    step('Unsent supplier draft', case, lambda: flow.generate_draft(case,
         {'surface':'rfq','supplier_id':supplier,'request_key':'prototype-rfq'}))

    # Delegate only the already confirmed constructed constraints.
    from saqr.storage.working_brief import WorkingBrief
    from saqr.workflows.coordination import delegate
    from saqr.workflows.goal_runner import GoalRunner
    case = cases['brief']
    def coordinated():
        view = repo.get_case_view(case)
        state = WorkingBrief(repo).projection(case)
        delegate(repo, case, {'request_key':'prototype-delegation',
            'expected_draft_version':state['draft_version'], 'expected_input_version':state['input_version'],
            'expected_control_version':state['control_version'],
            'expected_native_requirement_version':view['active_requirement_version'],
            'expected_authority_version':view['active_authority_version'],
            'scope':'Check supplier qualification, compare current offers and prepare unsent quotation requests within the synthetic case. Return unresolved decisions to the buyer.',
            'actions':['qualify_supplier','compare_offers','draft_outreach'],
            'deadline':app.state.prototype.snapshot()['limits']['deadline'],
            'max_decisions':4, 'max_work_items':5}, actor)
        outcomes=[]
        for _ in range(8):
            result=GoalRunner(flow).advance(case); outcomes.append(result)
            if result['status'] != 'queued': break
        return outcomes
    step('Lead autonomous native coordination', case, coordinated)

    case = cases['outreach']
    def simulated_reply():
        draft = repo.database.fetch_one("SELECT * FROM generation_drafts WHERE case_id=? AND request_key='prototype-rfq'", (case,))
        if not draft or draft['status'] != 'proposed':
            return {'status':'blocked', 'reason':'An accepted unsent draft is required before the simulated reply.'}
        event = flow.process_event(case, event_id='prototype-simulated-reply', event_type='supplier_reply',
            payload={'supplier_id':draft['supplier_id'],
                'subject':'Simulated supplier reply · terms need review',
                'body':'Constructed reply: delivery will take 14 days. Please review this change before proceeding.'})
        # Receipt is native and idempotent. It is deliberately not a buyer review,
        # quotation acceptance, sent message or permission to continue model work.
        return {'status':'needs_buyer', 'event':event,
                'reason':'The simulated reply is saved for review; no terms or buyer decision were accepted.'}
    step('Simulated supplier reply', case, simulated_reply)

    case = cases['research']
    def research():
        from saqr.contracts.research import ResearchStart
        seed_case = repo.require_case(case)
        config = repo.database.fetch_one("SELECT config_json FROM operating_config_versions WHERE status='active'")
        index_scope = read_json(config['config_json'])['integrations']['supplier_index']
        envelope = app.state.prototype.snapshot()['limits']
        minutes = 10 if not envelope else min(15, int((datetime.fromisoformat(envelope['deadline']) - datetime.now(UTC)).total_seconds() // 60))
        if minutes < 1:
            raise ValueError('The original prototype deadline leaves no Research window')
        payload = ResearchStart(goal=seed_case['description'],
            location=seed_case['jurisdiction'],source_mode='saved' if manifest.get('research_protocol') == RESEARCH_PROTOCOL else 'case',automatic_public=False,
            category_group=index_scope['category'],specific_purchase=index_scope['purchase'],
            request_key='prototype-research',max_requests=12,minutes=minutes,max_cost_aed='3')
        flow.research.start(case, payload.model_dump(mode='json'), actor)
        return flow.research.drive(case)
    step('Autonomous research on saved synthetic sources', case, research)
    return results
