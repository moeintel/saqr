import json,pytest
from pathlib import Path
class Capture:
 def pytest_collection_finish(self,session):
  Path(__file__).with_name('backend-collection.json').write_text(json.dumps([i.nodeid for i in session.items],indent=2)+'\n')
raise SystemExit(pytest.main(['--collect-only','-q'],plugins=[Capture()]))
