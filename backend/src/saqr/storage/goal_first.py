"""New-entry adapter and recoverable selected-input settlement."""
from saqr.contracts.goal_first import SettleInputs, SourcingCreate
from saqr.controls.access import AccessService
from saqr.controls.operations import actor_for
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.token_counts import token_count_strings
from saqr.storage.working_brief import BriefConflict, WorkingBrief, workspace


class SourcingEntry:
    def __init__(self, repository):
        self.repository = repository
        self.database = repository.database
        self.brief = WorkingBrief(repository)

    def create(self, payload, actor):
        payload = SourcingCreate.model_validate(payload).model_dump(mode='json')
        digest = json_digest(payload)
        with self.database.transaction() as con:
            actor = actor_for(self.repository, explicit=actor)
            old = con.execute('SELECT * FROM sourcing_create_requests WHERE actor_id=? AND request_key=?',
                              (actor, payload['request_key'])).fetchone()
            if old:
                if old['payload_digest'] != digest:
                    raise BriefConflict('This request key belongs to a different sourcing goal or input selection')
                access = AccessService(self.database)
                if not access.permits(access.get_principal(actor), 'case:view', old['case_id'])[0]:
                    raise PermissionError('Current case access is required to read the saved result')
                return old['case_id']
            goal = payload['goal']
            # These empty legacy storage fields are compatibility placeholders, never facts.
            # Native authority is explicitly non-executable; there are no inferred completion targets.
            case_id = self.repository.create_case(title=' '.join(goal.split()[:12])[:180],
                description=goal, category='', jurisdiction='', language=payload['language'],
                mandate={'allowed_actions': [], 'allowed_recipients': [], 'max_follow_ups': 0,
                         'max_negotiation_rounds': 0, 'operating_budget': '0', 'purchase_authority': False},
                completion={}, requirements=[], unresolved=[], _connection=con)
            AccessService(self.database).grant_case(actor, case_id, 'owner', granted_by=actor, connection=con)
            self.brief.initialize(con, case_id, goal, actor)
            con.execute('UPDATE working_briefs SET initial_attachment_count=?,input_state=? WHERE case_id=?',
                        (payload['initial_attachment_count'], 'awaiting_inputs' if payload['has_initial_attachments'] else 'ready', case_id))
            con.execute('INSERT INTO sourcing_create_requests VALUES (?,?,?,?,?)',
                        (actor, payload['request_key'], digest, case_id, utc_now()))
            self.repository._audit(con, case_id, actor, 'sourcing_goal_saved',
                                   {'mode': 'goal_first_v1', 'initial_attachment_count': payload['initial_attachment_count'], 'authority': 'unconfigured'})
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
            if not read_json(state['input_manifest_json']) and len(ids) + len(body['failed_uploads']) != state['initial_attachment_count']:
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
        state['authority_state'] = 'configured' if case['active_authority_version'] > 1 else 'unconfigured'
        state['category'] = case['category'] or None
        state['jurisdiction'] = case['jurisdiction'] or None
        state['statements'] = self.database.fetch_all('SELECT * FROM working_statements WHERE case_id=? ORDER BY rowid', (case_id,))
        state['preparations'] = self.database.fetch_all('SELECT id,status,error,result_json,created_at FROM sourcing_preparations WHERE case_id=? ORDER BY rowid DESC LIMIT 10', (case_id,))
        for item in state['preparations']:
            item['result'] = read_json(item.pop('result_json'))
            attempts = self.database.fetch_all('''SELECT id,model_id,prompt_version,status,dispatch_state,usage_state,
                input_units,output_units,reasoning_units,cached_input_units,provider_total_units
                FROM model_calls WHERE case_id=? AND scope_key=? AND origin='case_assistance'
                AND operation_key=? AND task='intake' AND agent='brief' LIMIT 2''', (case_id, case_id, item['id']))
            item['model'] = None
            if len(attempts) == 1:
                model = attempts[0]
                model['attempt_id'] = model.pop('id')
                if model.pop('dispatch_state') == 'not_sent':
                    model['not_sent'] = True
                item['model'] = token_count_strings(model)
        return state
