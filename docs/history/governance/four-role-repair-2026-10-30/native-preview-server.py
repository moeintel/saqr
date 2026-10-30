from pathlib import Path
import socket
import uvicorn
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings
from saqr.storage.database import read_json,json_text
from saqr.model_service.service import ReplayModelService
ROOT=Path('/Users/moe/.codex/worktrees/saqr-four-role-refactor/Saqr')
DATA=Path('/tmp/saqr-four-role-repair-ui')
# Isolated native API. No copied private data, credentials, external providers or collection.
app=create_app(database_path=DATA/'synthetic.db',document_path=DATA/'documents',mailbox_path=DATA/'mailbox',web_path=ROOT/'web/src',model_service=ReplayModelService({}),auth_settings=AuthSettings(environment='development',mode='development',local_origin='http://127.0.0.1:4327'))
principal=app.state.access.ensure_development_principal();app.state.settings.ensure_initial_config(principal.id)
row=app.state.database.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
config=read_json(row['config_json']);config['goal_first_entry']=True
app.state.database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),row['id']))
def no_external(*args,**kwargs):
    raise RuntimeError('External network disabled in synthetic UI verification')
socket.socket.connect=no_external
if __name__=='__main__': uvicorn.run(app,host='127.0.0.1',port=4327,access_log=False)
