"""Seal only the exact backend predecessor used by the existing recovery regression."""
from pathlib import Path
import gzip,hashlib,io,json,subprocess,tarfile

ROOT=Path(__file__).resolve().parents[2]
PREDECESSOR='f80d53692a0f4afb2fcee9b693924affaae254c9'


def build():
    archive=subprocess.check_output(['git','-C',str(ROOT),'archive',PREDECESSOR,'backend/src'])
    files=[]
    with tarfile.open(fileobj=io.BytesIO(archive))as source:
        for item in source.getmembers():
            assert item.name=='backend' or item.name.startswith('backend/src')
            if item.isfile():files.append({'path':item.name,'sha256':hashlib.sha256(source.extractfile(item).read()).hexdigest()})
    here=Path(__file__).resolve().parent;name='test-recovery-predecessor.tar.gz'
    raw=gzip.compress(archive,mtime=0);(here/name).write_bytes(raw)
    record={'predecessor':PREDECESSOR,'purpose':'Exact backend/src predecessor for the existing isolated recovery regression; no runtime dependency.','archive':name,'sha256':hashlib.sha256(raw).hexdigest(),'files':files}
    (here/'RECOVERY_SOURCE.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'bytes':len(raw),'source_files':len(files),'sha256':record['sha256']}))


if __name__=='__main__':build()
