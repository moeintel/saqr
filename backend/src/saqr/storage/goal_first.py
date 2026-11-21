"""New-entry adapter and recoverable selected-input settlement."""
from saqr.contracts.roles import CAPABILITY_SQL
from saqr.contracts.goal_first import RESEARCH_DEFAULTS_VERSION, SettleInputs, SourcingCreate, default_public_research
from saqr.controls.access import AccessService
from saqr.controls.operations import AdmissionDenied, actor_for
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.token_counts import token_count_strings
from saqr.storage.working_brief import BriefConflict, WorkingBrief, workspace


class SourcingEntry:
    def __init__(self, repository):
        self.repository = repository
        self.database = repository.database
        self.brief = WorkingBrief(repository)

    def create(self, payload, actor, *, local_fixture_intake=False):
        payload = SourcingCreate.model_validate(payload).model_dump(mode='json')
        # Older creation receipts keep their exact original fingerprint.
        if not payload['retain_conversation']:
            payload.pop('retain_conversation')
        if payload['conversation_id'] is None:
            payload.pop('conversation_id')
        digest = json_digest(payload)
        with self.database.transaction() as con:
            actor = actor_for(self.repository, explicit=actor)
            old = con.execute('SELECT * FROM sourcing_create_requests WHERE actor_id=? AND request_key=?',
                              (actor, payload['request_key'])).fetchone()
            if old:
                accepted = {digest}
                if payload['entry_capability'] == 'brief':
                    accepted.add(json_digest({k: v for k, v in payload.items() if k != 'entry_capability'}))
                    if payload['entry_intent'] == 'brief_only':
                        accepted.add(json_digest({k: v for k, v in payload.items() if k not in {'entry_intent', 'entry_capability'}}))
                if old['payload_digest'] not in accepted:
                    raise BriefConflict('This request key belongs to a different sourcing goal or input selection')
                access = AccessService(self.database)
                if not access.permits(access.get_principal(actor), 'case:view', old['case_id'])[0]:
                    raise PermissionError('Current case access is required to read the saved result')
                return old['case_id']
            if local_fixture_intake and con.execute('SELECT state FROM runtime_control WHERE id=1').fetchone()['state'] != 'accepting':
                raise AdmissionDenied('The local workspace is paused. Keep your wording and try again after it resumes.')
            conversation_id = payload.get('conversation_id')
            if conversation_id:
                from saqr.storage.specialist_conversations import SpecialistConversations
                thread = SpecialistConversations(self.repository).owned(actor, conversation_id,
                    capability=payload['entry_capability'], connection=con)
                if thread['case_id']:
                    raise BriefConflict('Continue this conversation in its saved case instead of creating a second case.')
            goal = payload['goal']
            from saqr.contracts.roles import OWNERS
            # These empty legacy storage fields are compatibility placeholders, never facts.
            # Public Research has the approved finite zero-spend defaults. Other
            # specialist actions, paid AI, supplier sends and completion stay unset.
            research_limits = default_public_research()
            case_id = self.repository.create_case(title=' '.join(goal.split()[:12])[:180],
                description=goal, category='', jurisdiction='', language=payload['language'],
                mandate={'allowed_actions': [], 'allowed_recipients': [], 'max_follow_ups': 0,
                         'max_negotiation_rounds': 0, 'operating_budget': '0', 'purchase_authority': False,
                         'public_research': research_limits},
                completion={}, requirements=[], unresolved=[], entry_agent=OWNERS[payload['entry_capability']],
                entry_capability=payload['entry_capability'], _connection=con)
            AccessService(self.database).grant_case(actor, case_id, 'owner', granted_by=actor, connection=con)
            if payload.get('retain_conversation'):
                from saqr.storage.specialist_conversations import SpecialistConversations
                chats = SpecialistConversations(self.repository)
                conversation_id = conversation_id or chats.create(con, actor, payload['entry_capability'])
                chats.attach(con, actor, conversation_id, case_id, payload['entry_capability'])
                from saqr.storage.repository import new_id
                con.execute('''INSERT INTO specialist_chat_turns
                    (id,conversation_id,case_context_id,request_key,message,intent,status,created_at)
                    VALUES (?,?,?,?,?,'sourcing','local',?)''',
                    (new_id('chat_turn'), conversation_id, case_id, payload['request_key'], goal, utc_now()))
            self.brief.initialize(con, case_id, goal, actor)
            con.execute('UPDATE working_briefs SET initial_attachment_count=?,input_state=? WHERE case_id=?',
                        (payload['initial_attachment_count'], 'awaiting_inputs' if payload['has_initial_attachments'] else 'ready', case_id))
            con.execute('INSERT INTO sourcing_create_requests VALUES (?,?,?,?,?)',
                        (actor, payload['request_key'], digest, case_id, utc_now()))
            self.repository._audit(con, case_id, actor, 'sourcing_goal_saved',
                                   {'mode': 'goal_first_v1', 'entry_intent': payload['entry_intent'],
                                    'initial_attachment_count': payload['initial_attachment_count'], 'authority': 'research_only',
                                    'research_defaults': {'version': RESEARCH_DEFAULTS_VERSION, 'limits': research_limits}})
        return case_id

    def settle(self, case_id, payload, actor):
        payload = SettleInputs.model_validate(payload)

        def apply(con, actor, case, state, body):
            if state['input_version'] != body['expected_input_version']:
                raise BriefConflict('Selected inputs changed. Reload the upload results before finalizing.')
            ids, skipped = body['document_ids'], body['skipped_document_ids']
            if len(ids) != len(set(ids)) or len(skipped) != len(set(skipped)) or not set(skipped) <= set(ids):
                raise ValueError('Select each native document once and skip only a selected document')
            if len(body['failed_uploads']) != len(set(body['failed_uploads'])):
                raise ValueError('Record each failed upload once')
            if (state['initial_attachment_count'] > 0 and not read_json(state['input_manifest_json'])
                    and len(ids) + len(body['failed_uploads']) != state['initial_attachment_count']):
                raise ValueError('Wait for every initially selected file or explicitly record its failed upload')
            if (skipped or body['failed_uploads']) and not body['continue_without_failed']:
                raise ValueError('Explicitly choose to continue without failed or skipped inputs')
            manifest = []
            for ident in ids:
                doc = con.execute('SELECT id,sha256,extraction_status FROM documents WHERE id=? AND case_id=?', (ident, case_id)).fetchone()
                if not doc:
                    raise ValueError('Selected input must be a native document retained in this case')
                if doc['extraction_status'] != 'extracted' and ident not in skipped:
                    raise ValueError('Retry the unreadable file or explicitly continue without it')
                manifest.append({'id': ident, 'sha256': doc['sha256'], 'included': ident not in skipped})
            version = state['input_version'] + 1
            con.execute("UPDATE working_briefs SET input_state='ready',input_version=?,input_manifest_json=?,updated_at=? WHERE case_id=?",
                        (version, json_text({'documents': manifest, 'failed_uploads': body['failed_uploads'],
                                            'continued_without_failed': body['continue_without_failed']}), utc_now(), case_id))
            return {'input_version': version, 'input_state': 'ready'}

        return self.brief._command(case_id, actor, 'settle_inputs', payload, apply)

    def projection(self, case_id):
        state = self.brief.projection(case_id)
        if state is None:
            return None
        case = self.repository.require_case(case_id)
        state['input_manifest'] = read_json(state.pop('input_manifest_json'))
        from saqr.storage.document_coverage import status as coverage_status
        with self.database.read_snapshot() as con:
            state['document_coverage'] = coverage_status(con, case_id)
        state['authority_state'] = ('configured' if case['active_authority_version'] > 1 else
                                    'research_only' if case['mandate'].get('public_research') else 'unconfigured')
        state['category'] = case['category'] or None
        state['jurisdiction'] = case['jurisdiction'] or None
        entry = self.database.fetch_one("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='sourcing_goal_saved' ORDER BY rowid LIMIT 1", (case_id,))
        run = self.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?', (case_id,))
        saved = read_json(run['state_json'], {}) if run else {}
        state['entry_intent'] = saved.get('entry_intent') or (read_json(entry['detail_json'], {}).get('entry_intent', 'legacy_unassigned') if entry else 'legacy_unassigned')
        state['coordination'] = saved.get('coordination')
        if state['coordination']:
            from saqr.workflows.coordination import lifecycle
            state['coordination']['effective_status'] = lifecycle(state['coordination'], paused=state['control_state'] == 'paused')
        state['coordination_history'] = saved.get('coordination_history', [])
        state['statements'] = self.database.fetch_all('SELECT * FROM working_statements WHERE case_id=? ORDER BY rowid', (case_id,))
        state['preparations'] = self.database.fetch_all('SELECT id,status,error,result_json,created_at FROM sourcing_preparations WHERE case_id=? ORDER BY rowid DESC LIMIT 10', (case_id,))
        for item in state['preparations']:
            item['result'] = read_json(item.pop('result_json'))
            attempts = self.database.fetch_all(f'''SELECT id,model_id,prompt_version,status,dispatch_state,usage_state,
                input_units,output_units,reasoning_units,cached_input_units,provider_total_units
                FROM model_calls WHERE case_id=? AND scope_key=? AND origin='case_assistance'
                AND operation_key=? AND task='intake' AND ({CAPABILITY_SQL})='brief' LIMIT 2''', (case_id, case_id, item['id']))
            item['model'] = None
            if len(attempts) == 1:
                model = attempts[0]
                model['attempt_id'] = model.pop('id')
                if model.pop('dispatch_state') == 'not_sent':
                    model['not_sent'] = True
                item['model'] = token_count_strings(model)
            if self.database.fetch_one("SELECT 1 FROM sqlite_master WHERE name='sourcing_preparation_batches'"):
                item['batches'] = self.database.fetch_all('SELECT ordinal,status,error FROM sourcing_preparation_batches WHERE preparation_id=? ORDER BY ordinal', (item['id'],))
                if item['batches']:
                    item['model_attempts'] = [token_count_strings(row) for row in self.database.fetch_all('''
                        SELECT m.id attempt_id,m.model_id,m.prompt_version,m.status,m.dispatch_state,m.usage_state,
                        m.input_units,m.output_units,m.latency_ms,m.created_at FROM model_calls m
                        JOIN sourcing_preparation_batches b ON b.id=m.operation_key
                        WHERE b.preparation_id=? AND m.case_id=? AND m.scope_key=? AND m.origin='case_assistance'
                        ORDER BY b.ordinal''', (item['id'], case_id, case_id))]
        return state
