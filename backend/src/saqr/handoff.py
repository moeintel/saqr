"""Clean, loopback-only software demonstration using the existing native app.

Fictional data, no external model, no collection, no supplier delivery. Real-model
setup stays on the normal authenticated application path documented in the runbook.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[3]
MARKER='saqr-demonstration.json'


def verify_release(root=ROOT):
    manifest=root/'HANDOFF_MANIFEST.json'
    if not manifest.exists():return {'packaged_release':False}
    data=json.loads(manifest.read_text())
    for item in data['files']:
        path=root/item['path']
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('The delivery package has an invalid source path')
        if item.get('kind')=='symlink':
            if not path.is_symlink():raise ValueError('A source alias changed: '+item['path'])
            raw=os.readlink(path).encode('utf-8')
        else:
            if path.is_symlink() or not path.is_file():raise ValueError('A source file changed: '+item['path'])
            raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=item['sha256']:
            raise ValueError('Delivery source changed: '+item['path'])
    return {'packaged_release':True,'source_commit':data['source_commit'],'verified_files':len(data['files'])}


def doctor():
    with sqlite3.connect(':memory:') as con:con.execute('CREATE VIRTUAL TABLE probe USING fts5(text)')
    if sqlite3.sqlite_version_info<(3,51,3):raise ValueError('Python needs SQLite >=3.51.3 with FTS5; see backend/README.md')
    from saqr.integrations.documents.ocr import engine_identity
    from importlib.util import find_spec
    try:
        if find_spec('pypdfium2') is None:raise ValueError('Install the document-ocr extra for local OCR')
        _,engine=engine_identity();ocr={'available':True,'engine':engine['engine']}
    except (ValueError,OSError) as exc:ocr={'available':False,'notice':str(exc)}
    return {'python':sys.version.split()[0],'sqlite':sqlite3.sqlite_version,'fts5':True,
            'node_available':bool(shutil.which('node')),'local_ocr':ocr,**verify_release()}


def demonstration_app(workspace,port):
    from saqr.api.app import create_app
    from saqr.controls.identity import AuthSettings
    from saqr.controls.operations import acting_as
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    from starlette.responses import JSONResponse
    selected=Path(workspace).expanduser().absolute()
    if selected.is_symlink():raise ValueError('Choose a real private demonstration folder, not a symbolic link')
    workspace=selected.resolve()
    if workspace.exists() and any(workspace.iterdir()) and not (workspace/MARKER).is_file():
        raise ValueError('Choose an empty demonstration folder; existing private stores are never opened')
    workspace.mkdir(mode=0o700,parents=True,exist_ok=True)
    if workspace.is_symlink() or workspace.stat().st_mode&0o077:
        raise ValueError('The demonstration folder must be private to its OS owner (mode 700)')
    original=(workspace/MARKER).read_text() if (workspace/MARKER).exists() else None
    if original:
        marker=json.loads(original)
        if marker.get('version')!=1 or marker.get('mode')!='fictional_no_network':raise ValueError('Unsupported demonstration folder')
        with sqlite3.connect('file:'+str(workspace/'case.db')+'?mode=ro',uri=True) as saved:
            rows=saved.execute('SELECT id,data_label FROM cases').fetchall()
            if not rows or any(label!='development_fixture' for _,label in rows) or marker.get('case_id') not in {i for i,_ in rows}:
                raise ValueError('The selected store is not exclusively the retained fictional demonstration')
    if original:
        from saqr.model_service.lifecycle import owner_has_exited
        owners=(workspace/'model-usage-receipts/owners').glob('*.lock')
        if any(not owner_has_exited(workspace/'case.db',path.stem) for path in owners):
            raise ValueError('This demonstration still has a live or unverified owner; no store was opened')
    app=create_app(database_path=workspace/'case.db',document_path=workspace/'documents',mailbox_path=workspace/'mailbox',
        model_service=UnavailableModelService(),search_adapter=DisabledSearchAdapter(),web_path=ROOT/'web/src',
        auth_settings=AuthSettings(environment='development',mode='development',local_origin=f'http://127.0.0.1:{port}'))
    principal=app.state.access.ensure_development_principal()
    if not original:
        with acting_as(principal.id):case=app.state.flow.create_development_scenario(documents_path=workspace/'documents')
        marker={'version':1,'mode':'fictional_no_network','case_id':case}
        (workspace/MARKER).write_text(json.dumps(marker,indent=2)+'\n')
    case=app.state.repository.require_case(marker['case_id'])
    if case['data_label']!='development_fixture':raise ValueError('The demonstration case is not labelled fictional')
    app.state.demonstration={'label':'Fictional software demonstration · no external AI or supplier delivery',
        'notice':'This workspace demonstrates native software behaviour with authored data. Connect a permitted model through the normal application setup for real language processing; no independent accuracy result is implied.'}
    allowed_hosts={f'127.0.0.1:{port}',f'localhost:{port}'}
    def policy(request):
        host=request.headers.get('host');origin=request.headers.get('origin')
        if host not in allowed_hosts or origin not in {None,'http://'+host}:
            return JSONResponse({'detail':'Use this demonstration’s loopback address.'},status_code=403)
        if request.method in {'GET','HEAD','OPTIONS'}:return None
        path=request.url.path
        if origin!='http://'+host:return JSONResponse({'detail':'Use the same-origin demonstration controls.'},status_code=403)
        if path in {'/api/settings/preferences','/api/settings/runtime-control/drain','/api/settings/runtime-control/resume'}:return None
        if (not path.startswith('/api/cases/'+marker['case_id']+'/') or path.endswith('/messages')
                or any(word in path for word in ['/research','/delegate','/runs','/send'])):
            return JSONResponse({'detail':'This fictional demonstration enables case review only; collection, sending and external AI are disabled.'},status_code=403)
        return None
    app.state.local_workspace_policy=policy
    return app,principal.id,marker


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--doctor',action='store_true')
    parser.add_argument('--workspace',type=Path)
    parser.add_argument('--port',type=int,default=4314)
    parser.add_argument('--resume',action='store_true',help='Explicitly reopen only the fictional demo after normal owner-exit and recovery checks')
    args=parser.parse_args();os.umask(0o077)
    # A release demonstration never inherits an external provider or private store.
    for name in list(os.environ):
        if name.startswith('SAQR_'):os.environ.pop(name)
    try:
        checks=doctor()
        if args.doctor:print(json.dumps(checks,indent=2));return
        if args.workspace is None:parser.error('Supply a new private --workspace folder')
        if not 1024<=args.port<=65535:parser.error('Choose an unprivileged loopback port')
        listener=socket.socket()
        # Reopen after a clean stop even while old connections are in TIME_WAIT.
        # SO_REUSEPORT stays disabled: an active listener must still block startup.
        listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        listener.bind(('127.0.0.1',args.port));listener.listen(128)
        app,actor,marker=demonstration_app(args.workspace,args.port)
        from saqr.controls.operations import RuntimeControl
        from saqr.model_service.lifecycle import execution_owner
        runtime=RuntimeControl(app.state.database)
        runtime.request_shutdown(execution_owner(app.state.database.path),require_exited_owners=True)
        if args.resume:
            current=runtime.snapshot();runtime.resume(actor=actor,reason='Explicit professor demonstration start with fictional data, no external AI, collection or supplier delivery.',expected_version=current['version'])
        print(json.dumps({'demonstration':'fictional_no_network','url':f'http://127.0.0.1:{args.port}/?case={marker["case_id"]}&view=agent-comparison',
                          'runtime':runtime.snapshot()['state'],'workspace':str(args.workspace.resolve()),'checks':checks}),flush=True)
        import uvicorn
        try:uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=args.port,proxy_headers=False,log_level='warning')).run(sockets=[listener])
        finally:runtime.request_shutdown(execution_owner(app.state.database.path));listener.close()
    except (ValueError,OSError) as exc:parser.exit(1,'Saqr handoff check: '+str(exc)+'\n')


if __name__=='__main__':main()
