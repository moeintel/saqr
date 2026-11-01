"""Disposable native UI verification; no provider or private runtime data."""
from pathlib import Path
import json
import socket
import tempfile
import uvicorn
from saqr.api.app import create_app
from saqr.model_service.service import ReplayModelService
from saqr.controls.operations import acting_as

root = Path('/Users/moe/.codex/worktrees/saqr-integrity-remediation')
out = Path(__file__).parent
with tempfile.TemporaryDirectory(prefix='saqr-integrity-ui-') as scratch:
    scratch = Path(scratch)
    app = create_app(database_path=scratch/'saqr.db', document_path=scratch/'documents',
                     mailbox_path=scratch/'mailbox', web_path=root/'web/src',
                     model_service=ReplayModelService({}))
    actor = app.state.access.ensure_development_principal().id
    with acting_as(actor):
        case_id = app.state.flow.create_development_scenario()
    sock = socket.socket(); sock.bind(('127.0.0.1', 0)); sock.listen(128)
    port = sock.getsockname()[1]
    (out/'ui-server.json').write_text(json.dumps({'port':port,'case_id':case_id,'fixture_directory':str(scratch)}))
    uvicorn.Server(uvicorn.Config(app, host='127.0.0.1', port=port, log_level='warning')).run(sockets=[sock])
