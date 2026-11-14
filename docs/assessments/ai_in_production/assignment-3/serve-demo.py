"""Open the recorded states of the isolated photography fixture in Saqr."""
import argparse
import os
import sys
from pathlib import Path
from urllib.parse import urlencode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--snapshots', type=Path, required=True)
    parser.add_argument('--stage', choices=('1', '2', '3', '4'), required=True)
    parser.add_argument('--port', type=int, default=4316)
    args = parser.parse_args()
    source = args.source.resolve()
    stage = args.snapshots.resolve() / args.stage
    database = stage / 'saqr.db'
    documents = stage / 'documents'
    case_file = stage / 'case-id.txt'
    if not database.is_file() or not documents.is_dir() or not case_file.is_file():
        parser.error('Use a complete stage created by verify-demo.py --snapshots.')
    case_id = case_file.read_text(encoding='utf-8').strip()
    if not case_id.startswith('case_') or not case_id[5:].isalnum():
        parser.error('The fixture case identifier is invalid.')
    for key in list(os.environ):
        if key.startswith('SAQR_'):
            del os.environ[key]
    sys.path.insert(0, str(source / 'backend/src'))
    from saqr.api.app import create_app
    from saqr.model_service.service import UnavailableModelService
    import uvicorn

    app = create_app(database_path=database, document_path=documents, mailbox_path=stage / 'mailbox',
                     web_path=source / 'web/src', model_service=UnavailableModelService())
    case = app.state.repository.require_case(case_id)
    if case['data_label'] != 'development_fixture':
        parser.error('This launcher serves constructed fixtures only.')
    query = urlencode({'case': case_id, 'view': 'decision'})
    print(f'Photography fixture stage {args.stage}: http://127.0.0.1:{args.port}/?{query}', flush=True)
    uvicorn.run(app, host='127.0.0.1', port=args.port, log_level='warning')


if __name__ == '__main__':
    main()
