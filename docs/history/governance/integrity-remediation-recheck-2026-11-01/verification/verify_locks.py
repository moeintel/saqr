import hashlib,json
from pathlib import Path
root=Path('/Users/moe/.codex/worktrees/saqr-integrity-remediation')
results=[]
for source in ['docs/governance/reference-v3.0/SOURCE_LOCK.json','docs/governance/reference-v2.9/SOURCE_LOCK.json','docs/design/architecture-style/STYLE_LOCK.json','brand/BRAND_LOCK.json']:
    path=root/source; checks=[]
    def check(filename,digest):
        candidates=[root/filename,path.parent/filename]
        target=next((p for p in candidates if p.is_file()),None)
        actual=hashlib.sha256(target.read_bytes()).hexdigest() if target else None
        checks.append({'path':str(target.relative_to(root)) if target else filename,'matches':actual==digest,'expected':digest,'actual':actual})
    def walk(value):
        if isinstance(value,dict):
            filename=value.get('path') or value.get('file')
            digest=value.get('sha256')
            if isinstance(filename,str) and isinstance(digest,str):
                check(filename,digest)
            if 'canonicalPath' in value and 'canonicalSha256' in value:
                check(value['canonicalPath'],value['canonicalSha256'])
            for key,child in value.items():
                if '/' in key and isinstance(child,str) and len(child)==64 and all(c in '0123456789abcdef' for c in child):
                    check(key,child)
            for child in value.values():walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    walk(json.loads(path.read_text()))
    results.append({'lock':source,'checked':len(checks),'matched':sum(c['matches'] for c in checks),'checks':checks})
Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2))
for result in results:print(json.dumps({k:v for k,v in result.items() if k!='checks'})); print(json.dumps([c for c in result['checks'] if not c['matches']]))
