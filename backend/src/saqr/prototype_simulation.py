"""A bounded fixture-only supplier reply. It never sends or calls a model."""
from hashlib import sha256

from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field

from saqr.controls.provider_data import source_digest


class SimulatedReply(BaseModel):
    model_config = ConfigDict(extra='forbid')
    draft_id: str = Field(min_length=3, max_length=160)


def install_simulation(app):
    app.state.prototype_simulation_available = True
    @app.post('/api/cases/{case_id}/prototype/simulated-reply')
    def simulated_reply(case_id: str, payload: SimulatedReply, request: Request):
        repo = app.state.repository
        case = repo.require_case(case_id)
        if case['data_label'] != 'development_fixture' or case['status'] == 'stopped':
            raise PermissionError('Simulation requires an active constructed prototype case')
        draft = repo.database.fetch_one('SELECT * FROM generation_drafts WHERE id=? AND case_id=?', (payload.draft_id, case_id))
        if not draft or draft['surface'] not in {'rfq', 'clarification'} or draft['status'] not in {'proposed', 'applied'} or not draft['supplier_id'] or not draft['body'].strip():
            raise ValueError('Choose a saved synthetic supplier draft first')
        supplier = repo.require_supplier(case_id, draft['supplier_id'])
        if supplier['data_label'] != 'development_fixture':
            raise PermissionError('Simulation requires a constructed supplier')
        frozen = repo.database.fetch_one('SELECT digest FROM prototype_inputs WHERE case_id=?', (case_id,))
        if not frozen:
            raise PermissionError('This case has no frozen constructed prototype inputs')
        event_id = 'prototype-reply-' + sha256((case_id + ':' + payload.draft_id).encode()).hexdigest()
        previous = repo.database.fetch_one('SELECT case_id,outcome FROM events WHERE event_id=?', (event_id,))
        if previous:
            if previous['case_id'] != case_id:
                raise PermissionError('The simulated event belongs to another case')
            return {'event_id': event_id, 'status': 'duplicate_ignored', 'outcome': previous['outcome']}
        if draft['requirement_version'] != case['active_requirement_version']:
            raise ValueError('The draft belongs to an earlier requirements version; review a current draft')
        def current_synthetic_case(connection):
            principal = app.state.access.get_principal(request.state.principal.id)
            if not app.state.access.permits(principal, 'case:operate', case_id)[0]:
                raise PermissionError('Current case operation access is required')
            current = connection.execute('SELECT data_label,status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
            latest = connection.execute('SELECT * FROM generation_drafts WHERE id=? AND case_id=?', (payload.draft_id, case_id)).fetchone()
            target = connection.execute('SELECT data_label FROM suppliers WHERE id=? AND case_id=?', (draft['supplier_id'], case_id)).fetchone()
            locked = connection.execute('SELECT digest FROM prototype_inputs WHERE case_id=?', (case_id,)).fetchone()
            if not current or current['data_label'] != 'development_fixture' or current['status']=='stopped' or not target or target['data_label']!='development_fixture' or not locked:
                raise PermissionError('The constructed case or supplier is no longer available')
            if not latest or latest['supplier_id'] != draft['supplier_id'] or latest['surface'] not in {'rfq','clarification'} or latest['status'] not in {'proposed','applied'} or not latest['body'].strip():
                raise ValueError('Review the current synthetic supplier draft')
            # A competing request may have committed the same event after the
            # initial read. Its reply changes the source digest, so recognize it
            # under the write lock before checking the original frozen inputs.
            existing = connection.execute('SELECT case_id FROM events WHERE event_id=?', (event_id,)).fetchone()
            if existing:
                if existing['case_id'] != case_id:
                    raise PermissionError('The simulated event belongs to another case')
                return
            if latest['requirement_version'] != current['active_requirement_version']:
                raise ValueError('The draft belongs to an earlier requirements version; review a current draft')
            if locked['digest'] != source_digest(repo, case_id):
                raise PermissionError('The frozen synthetic case inputs changed; simulation is unavailable')
            if latest['context_fingerprint'] != repo.context_fingerprint(case_id, draft['supplier_id']):
                raise ValueError('The draft belongs to earlier case context; review a current draft')
        return app.state.flow.process_event(case_id, event_id=event_id, event_type='supplier_reply', payload={
            'supplier_id': draft['supplier_id'],
            'subject': 'Simulated supplier reply · no message sent',
            'body': 'Simulated reply for a constructed case: quantity 2, unit price AED 100, delivery 5 days. These illustrative terms need buyer review; no real supplier was contacted.'}, _precondition=current_synthetic_case)
