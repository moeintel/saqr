"""Native documentation serves paired delivery and exact PDF under authentication."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import zipfile

import pytest

from fastapi.testclient import TestClient

from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings, SESSION_COOKIE

ROOT = Path(__file__).parents[2]
PDF = 'docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf'
PDF_SHA = '87da0e5f9c5ff0eb1ac920276ee98fdd2b420b25d04e6fdf958962722f457a7a'


@pytest.mark.parametrize('edition_date', ['2026-12-07-v3', '2026-12-07-v2', '2026-12-07', '2026-12-06-v6', '2026-12-06-v5', '2026-12-06-v4', '2026-12-06-v3', '2026-12-06-v2', '2026-12-06', '2026-12-05'])
def test_native_package_and_original_pdf_are_authenticated_exact_and_read_only(tmp_path, edition_date):
    STATUS = f'docs/reference/fall-2026-software-status-{edition_date}/'
    EXPORT = f'docs/exports/fall-2026-status-{edition_date}/'
    PACKAGE = EXPORT + 'saqr-proposal-and-current-status.zip'
    settings = AuthSettings(environment='production', mode='oidc', issuer='https://identity.invalid',
                            client_id='constructed', client_secret='constructed-not-real',
                            redirect_uri='https://saqr.invalid/api/auth/callback', cookie_secure=True)
    app = create_app(database_path=tmp_path / 'case.db', document_path=tmp_path / 'documents',
                     mailbox_path=tmp_path / 'mailbox', web_path=ROOT / 'web/src', auth_settings=settings)
    with TestClient(app, base_url='https://saqr.invalid') as client:
        targets = [PACKAGE, EXPORT + 'EXPORT.json', PDF] + [STATUS + name for name in ('index.html', 'status.json', 'status.txt', 'ADOPTION.json')] + ['docs/handoff/' + name for name in ('README.txt', 'LICENSES.json', 'ACCURACY_REVIEW.json')]
        for target in targets:
            assert client.get('/api/documentation/' + target).status_code == 401
        access = app.state.access
        principal = access.upsert_oidc_principal(issuer=settings.issuer, subject='document-fixture',
                                               display_name='Constructed document reader', email=None)
        session, _, _ = app.state.identity.issue_session(principal)
        client.cookies.set(SESSION_COOKIE, session)
        for target in targets:
            response = client.get('/api/documentation/' + target)
            assert response.status_code == 200, target
            assert response.content == (ROOT / target).read_bytes(), target
            assert response.headers['cache-control'] == 'no-store'
            assert response.headers['x-frame-options'] == 'DENY'
        package = client.get('/api/documentation/' + PACKAGE)
        assert package.headers['content-type'].startswith('application/zip')
        record = json.loads((ROOT / EXPORT / 'EXPORT.json').read_bytes())
        assert sha256(package.content).hexdigest() == record['sha256']
        with zipfile.ZipFile(BytesIO(package.content)) as archive:
            assert len(archive.namelist()) == 7
            assert sha256(archive.read(Path(PDF).name)).hexdigest() == PDF_SHA
        for target, prefix in ((PACKAGE, b'PK\x03\x04'), (PDF, b'%PDF-')):
            response = client.get('/api/documentation/' + target, headers={'Range': f'bytes=0-{len(prefix)-1}'})
            assert response.status_code == 206 and response.content == prefix
        for target in ('var/saqr.db', 'var/mailbox/', 'var/model-usage-receipts/', 'docs/proposal-status/build.py'):
            assert client.get('/api/documentation/' + target).status_code == 404
        for table in ('cases', 'model_calls', 'outbox', 'budget_reservations'):
            assert app.state.database.fetch_one(f'SELECT COUNT(*) n FROM {table}')['n'] == 0
