"""Run an isolated Saqr prototype. Credentials are read only when --validate is explicit."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import threading

from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.prototype import PrototypeModelService, validation_prices
from saqr.prototype_workspace import workspace, seed, validate, configure_research


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--port',type=int,default=4316)
    parser.add_argument('--seed',action='store_true')
    parser.add_argument('--validate',action='store_true')
    parser.add_argument('--model-env',type=Path)
    parser.add_argument('--limit-aed',default='10')
    parser.add_argument('--max-requests',type=int,default=60)
    parser.add_argument('--minutes',type=int,default=45)
    args=parser.parse_args()
    folder=args.directory.expanduser().absolute()
    root=Path(__file__).resolve().parents[1]
    if folder.is_symlink() or folder.resolve().is_relative_to(root) or (folder.exists() and not (folder/'prototype.json').exists()):
        raise SystemExit('Choose a new private directory outside the repository, or an existing prototype directory.')
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    lock=(folder/'owner.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    # Never inherit private database paths, auth mode, search providers or retrieval activation.
    for key in list(os.environ):
        if key.startswith('SAQR_'): os.environ.pop(key)
    app=workspace(folder,port=args.port)
    if args.seed:
        manifest=seed(app);(folder/'prototype.json').write_text(json.dumps(manifest,indent=2)+'\n')
    else:
        manifest=json.loads((folder/'prototype.json').read_text())
    configure_research(app, manifest)
    if args.validate:
        if not args.model_env: raise SystemExit('--validate requires --model-env; no hidden credential lookup')
        allowed={'SAQR_MODEL_BASE_URL','SAQR_MODEL_API_KEY','SAQR_MODEL_ID',
                 'SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'}
        for line in args.model_env.read_text().splitlines():
            key,sep,value=line.partition('=')
            if sep and key.strip() in allowed: os.environ[key.strip()]=value.strip().strip('\"\'')
        if not all(os.environ.get(k) for k in allowed): raise SystemExit('Model connection and recorded prices are required')
        validation_prices()  # Reject unpriced work before arming the finite clock.
        provider=OpenAICompatibleProvider(base_url=os.environ['SAQR_MODEL_BASE_URL'],
            api_key=os.environ['SAQR_MODEL_API_KEY'],model_id=os.environ['SAQR_MODEL_ID'])
        app.state.prototype.arm_once(limit_aed=args.limit_aed, max_requests=args.max_requests, minutes=args.minutes)
        app.state.flow.model=PrototypeModelService(app.state.repository,provider,app.state.prototype)
        threading.Thread(target=validate,args=(app,manifest,folder/'validation.json'),daemon=True).start()
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=args.port,log_level='warning')


if __name__=='__main__': main()
