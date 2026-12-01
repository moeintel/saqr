"""Build a reproducible source handoff from an exact Git commit, never runtime data."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]


def build(output,ref='HEAD',root=ROOT):
    commit=subprocess.check_output(['git','-C',str(root),'rev-parse','--verify','--end-of-options',ref+'^{commit}'],text=True).strip()
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=True)
    target=output/f'Saqr-software-{commit[:8]}.tar.gz'
    if target.exists():raise ValueError('Preserve the previous archive; choose a fresh output directory')
    archive=subprocess.check_output(['git','-C',str(root),'archive','--format=tar',commit])
    with TemporaryDirectory(prefix='saqr-source-package-') as folder:
        stage=(Path(folder)/'Saqr').resolve();stage.mkdir()
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            for member in source.getmembers():
                path=Path(member.name)
                if (path.is_absolute() or '..' in path.parts or set(path.parts)&{'.git','.venv','node_modules'}
                        or path.name in {'.env','operator-token'} or path.suffix in {'.db','.sqlite','.sqlite3'}):
                    raise ValueError('Runtime/private path is not a handoff source: '+member.name)
                if 'var' in path.parts and not member.isdir():
                    if member.name not in {'var/documents/.gitkeep','var/mailbox/.gitkeep','var/outbox/.gitkeep'} or member.size>1 or not member.isfile() or source.extractfile(member).read() not in {b'',b'\n'}:
                        raise ValueError('Only the empty tracked runtime placeholders may be packaged: '+member.name)
            source.extractall(stage,filter='data')
        files=[]
        for path in sorted(stage.rglob('*')):
            if path.is_symlink():
                if not path.resolve().is_relative_to(stage):raise ValueError('A source alias escapes the handoff')
                raw=path.readlink().as_posix().encode();kind='symlink'
            elif path.is_file():raw=path.read_bytes();kind='file'
            else:continue
            files.append({'path':path.relative_to(stage).as_posix(),'kind':kind,'sha256':hashlib.sha256(raw).hexdigest()})
        manifest={'source_commit':commit,'format':'saqr-source-handoff-v1','files':files,
                  'runtime_data_included':False,'credentials_included':False,'model_weights_included':False,
                  'start':'docs/handoff/index.html','GPU_deployment':'excluded','original_locked_sources':'preserved'}
        (stage/'HANDOFF_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
        def clean(info):
            info.uid=info.gid=0;info.uname=info.gname='';info.mtime=0
            return info
        with target.open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as compressed,tarfile.open(fileobj=compressed,mode='w') as package:
            package.add(stage,arcname='Saqr',filter=clean)
    receipt={'archive':target.name,'source_commit':commit,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'source_files':len(files),'bytes':target.stat().st_size,'runtime_data_included':False,'GPU_deployment':'excluded'}
    (output/'PACKAGE.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--ref',default='HEAD');args=parser.parse_args()
    print(json.dumps(build(args.output,args.ref),indent=2))
