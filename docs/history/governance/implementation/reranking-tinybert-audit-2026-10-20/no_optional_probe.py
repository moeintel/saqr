"""Run with the backend environment; blocks optional model imports and network.
Only a temporary database is initialized.
"""
import sys,importlib.abc,tempfile,json
from pathlib import Path
from unittest.mock import patch
class NoOptionalModels(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  if fullname.split('.')[0] in {'numpy','fastembed','onnxruntime','tokenizers'}:raise ImportError('Optional model packages absent for this smoke check')
sys.meta_path.insert(0,NoOptionalModels())
with tempfile.TemporaryDirectory() as temp,patch('socket.socket.connect',side_effect=AssertionError('Network blocked')):
 from fastapi.testclient import TestClient
 from saqr.api.app import create_app
 p=Path(temp);app=create_app(database_path=p/'test.db',document_path=p/'documents',mailbox_path=p/'mailbox',web_path=p/'web')
 with TestClient(app) as client:assert client.get('/api/health').status_code==200
 from saqr.contracts.retrieval import RetrievalControl
 assert RetrievalControl().mode=='bm25' and RetrievalControl().reranking.mode=='off'
 candidate=RetrievalControl.model_validate(json.loads((Path(__file__).resolve().parents[4]/'config/reranking-tinybert.example.json').read_text()))
 assert candidate.mode=='bm25' and candidate.reranking.mode=='off'
 assert not any(k.split('.')[0] in {'numpy','fastembed','onnxruntime','tokenizers'} for k in sys.modules)
result={'status':'passed','check':'API initialization and health with all four optional model packages blocked, temporary runtime directories, no reviewed model roots, sockets blocked','mode':'bm25','reranking':'off','optional_modules_imported':False,'candidate_example_validated_without_loading':True,'network_calls':0,'runtime_database_modified':False}
(Path(__file__).resolve().parent/'NO_OPTIONAL_RUNTIME.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
