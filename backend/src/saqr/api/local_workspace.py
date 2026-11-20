"""Explicit local buyer workspace, using the normal API and native controls.

The selected directory is private runtime data, never a frozen code release.
Nothing here activates configuration, resumes work or grants an allowance.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import secrets

from starlette.responses import JSONResponse

from saqr.controls.identity import AuthSettings
from saqr.controls.operations import RuntimeControl
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.model_service.service import UnavailableModelService
from saqr.model_service.local_workspace import configured_buyer_model
from saqr.controls.local_workspace import SELECTION, buyer_case, buyer_write, private_text

DRAFT_ROUTE = re.compile(r'/api/cases/(case_[a-f0-9]{16})/engage/(.+)')
DRAFT_WRITES = {'POST': re.compile(r'supplier_[a-f0-9]+/draft'),
                'PATCH': re.compile(r'supplier_[a-f0-9]+/draft/draft_[a-f0-9]+')}


class LocalBuyerPolicy:
    """Additional local boundary, evaluated AFTER native authentication/access/CSRF."""
    def __init__(self, database, *, operator_token, fixture_case, review_message):
        self.database = database
        self.operator_token = operator_token
        self.fixture_case = fixture_case
        self.review_path = f'/api/cases/{fixture_case}/messages/{review_message}/review'

    def __call__(self, request):
        method, path = request.method, request.url.path
        host, origin = request.headers.get('host'), request.headers.get('origin')
        hosts = {'localhost:4310', '127.0.0.1:4310'}
        if host not in hosts or origin not in {None, 'http://' + host}:
            return JSONResponse({'detail': 'Use the designated loopback address.'}, status_code=403)
        if method == 'POST' and path.endswith('/messages'):
            return JSONResponse({'detail': 'Supplier sending is disabled.'}, status_code=403)
        if method in {'GET', 'HEAD', 'OPTIONS'}:
            return None
        if secrets.compare_digest(request.headers.get('x-saqr-trial-operator', ''), self.operator_token):
            return None
        same_origin = origin == 'http://' + host
        accepting = RuntimeControl(self.database).control()['state'] == 'accepting'
        draft_match = DRAFT_ROUTE.fullmatch(path)
        drafts = (draft_match and method in DRAFT_WRITES
                  and DRAFT_WRITES[method].fullmatch(draft_match[2])
                  and (draft_match[1] == self.fixture_case or buyer_case(self.database, draft_match[1])))
        admitted = same_origin and (
            (method == 'PUT' and path == '/api/settings/preferences')
            # Native Release Owner authorization still owns these two controls.
            or (method == 'POST' and path in {'/api/settings/runtime-control/drain',
                                              '/api/settings/runtime-control/resume'})
            or (method == 'POST' and path == '/api/sourcing-tasks')
            or (method == 'POST' and path == '/api/specialists/chat' and accepting)
            or (method == 'POST' and path == self.review_path and accepting)
            or drafts or buyer_write(self.database, method, path))
        if admitted:
            return None
        return JSONResponse({'detail': 'This action is unavailable in the local buyer workspace.'}, status_code=403)


def create_local_workspace(directory: str | Path):
    """Open the explicitly selected store. No config activation or work dispatch."""
    from saqr.api.app import ROOT, create_app
    from saqr.storage.supplier_index import SupplierIndex
    directory = Path(directory).resolve(strict=True)
    profile = json.loads(private_text(directory / 'workspace.json'))
    if profile.get('version') != 1:
        raise ValueError('Unsupported local workspace profile.')
    if not (directory / 'case.db').is_file():
        raise ValueError('The selected workspace database is missing; refusing an empty replacement.')
    if profile.get('tavily_key_file'):
        key_path = Path(profile['tavily_key_file'])
        if not private_text(key_path).strip():
            raise ValueError('The existing public search credential is empty.')
        os.environ['SAQR_TAVILY_API_KEY_FILE'] = str(key_path)
    app = create_app(database_path=directory / 'case.db', document_path=directory / 'documents',
                     mailbox_path=directory / 'mailbox', web_path=ROOT / 'web' / 'src',
                     model_service=UnavailableModelService(),
                     search_adapter=DisabledSearchAdapter(), local_fixture_intake=True,
                     auth_settings=AuthSettings(environment='development', mode='development'))
    database = app.state.database
    if RuntimeControl(database).snapshot()['state'] != 'draining':
        raise ValueError('The selected workspace must be drained before starting a new owner.')
    fixture_case = private_text(directory / 'case-id').strip()
    if app.state.repository.require_case(fixture_case)['data_label'] != 'development_fixture':
        raise ValueError('The retained local fixture identity does not match.')
    review = database.fetch_one('SELECT id FROM messages WHERE case_id=? AND direction=? AND dedupe_key=?',
        (fixture_case, 'inbound', 'r6-falcon-sdk-followup-buyer-review-2026-11-14'))
    if review is None:
        raise ValueError('The retained reviewed message is missing.')
    token = private_text(directory / 'operator-token').strip()
    if not token:
        raise ValueError('The existing local operator credential is missing.')
    app.state.local_workspace_policy = LocalBuyerPolicy(database, operator_token=token,
        fixture_case=fixture_case, review_message=review['id'])
    app.state.local_research_available = lambda case_id: buyer_case(database, case_id)
    _, control = SupplierIndex(database).configuration()
    app.state.settings.supplier_index_scope = (control.category, control.purchase, control.area, control.language)
    app.state.flow.search = SupplierIndexAdapter(database)
    connection = profile.get('model', {})
    if connection.get('enabled'):
        app.state.flow.model = configured_buyer_model(app.state.repository, connection)
    app.state.local_workspace_directory = directory
    return app
