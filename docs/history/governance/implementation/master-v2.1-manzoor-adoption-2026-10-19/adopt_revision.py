"""Apply the fourteen approved Master replacements and narrow authority synchronization.

Never changes course bodies, runtime configuration, live controls or reranking code.
Existing approved versioned sources and their locks remain immutable.
"""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast
import copy
import difflib
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[4]
GOV = Path(__file__).resolve().parent
APP = ROOT / 'web/src/ai-project'
REVIEW = ROOT / 'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal'
OLD = 'SAQR_MASTER_PROPOSAL_V2_0_2026-10-19'
NEW = 'SAQR_MASTER_PROPOSAL_V2_1_2026-10-19'
OLD_PATH = 'docs/reference/' + OLD + '.md'
NEW_PATH = 'docs/reference/' + NEW + '.md'
OLD_LOCK = ROOT / 'docs/governance/reference-v2.0/SOURCE_LOCK.json'
NEW_LOCK = ROOT / 'docs/governance/reference-v2.1/SOURCE_LOCK.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
read_json = lambda p: json.loads(p.read_text())
write_json = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')

approved = read_json(REVIEW / 'changes.json')
old_lock = read_json(OLD_LOCK)
old_md = (ROOT / OLD_PATH).read_text()
assert sha(old_md.encode()) == approved['sourceSha256'] == old_lock['canonicalSha256']
assert len(approved['changes']) == 14
assert not (ROOT / NEW_PATH).exists() and not NEW_LOCK.exists()
assert not (GOV / 'BEFORE.json').exists(), 'Never rerun a partially/completely applied adoption.'

# Reuse only pure rendering/conversion definitions, never execute prior builders.
def pure_definitions(path, names, env):
    tree = ast.parse(path.read_text())
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)
    return env

render_env = pure_definitions(REVIEW / 'build_preview.py', ['inline', 'render'], {'escape': escape, 're': re})
render = lambda text: re.sub(r'<(/?)h([2-6])>', lambda m: '<' + m[1] + 'h' + str(int(m[2])-1) + '>', render_env['render'](text))
md_env = pure_definitions(ROOT / 'docs/reviews/2026-10-19-master-proposal-v2/build_review.py', ['Node', 'Tree', 'descendants', 'md', 'to_md'], {'HTMLParser': HTMLParser, 're': re})
to_md = md_env['to_md']

class Plain(HTMLParser):
    def __init__(self): super().__init__(); self.parts = []
    def handle_data(self, text): self.parts.append(text)
    def handle_starttag(self, tag, attrs):
        if tag in {'p', 'div', 'h3', 'h4', 'tr', 'td', 'th', 'br'}: self.parts.append(' ')
    def handle_endtag(self, tag):
        if tag in {'p', 'div', 'h3', 'h4', 'tr', 'td', 'th'}: self.parts.append(' ')

def plain(html):
    p = Plain(); p.feed(html)
    return re.sub(r'\s+', ' ', ''.join(p.parts)).strip()

class Elements(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.text = text; self.stack = []; self.spans = []
        self.lines = [0]
        for m in re.finditer('\n', text): self.lines.append(m.end())
    def at(self):
        line, col = self.getpos(); return self.lines[line-1] + col
    def handle_starttag(self, tag, attrs):
        if tag not in {'br', 'img', 'col', 'hr', 'meta', 'link', 'input', 'path', 'circle', 'line', 'rect', 'polyline', 'polygon'}:
            self.stack.append((tag, self.at()))
    def handle_startendtag(self, tag, attrs): pass
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                _, start = self.stack[i]; del self.stack[i:]
                end = self.text.index('>', self.at()) + 1
                self.spans.append((tag, start, end)); break

old_reader_path = APP / 'PROJECTS/REQUIREMENTS' / (OLD + '.json')
old_reader = read_json(old_reader_path)
reader = copy.deepcopy(old_reader)
body = old_md
html_changes = []
for change in approved['changes']:
    before, after = change['before'], change['after']
    assert body.count(before) == 1, change['id']
    body = body.replace(before, after, 1)
    n = int(change['section'][1:])
    source = reader['sections'][n-1]['html']
    rendered_before, rendered_after = render(before), render(after)
    target = plain(rendered_before)
    if change['id'] == 'buyer-baseline':
        start = source.index('<h3>What remains to establish</h3>')
        end = len(source)
        assert plain(source[start:end]) == target
        rendered_after = re.sub(r'(<p><strong>Problem statement\.</strong>[\s\S]*?</p>)', r'<div class="statement">\1</div>', rendered_after)
    else:
        parser = Elements(source); parser.feed(source)
        matches = [(tag, a, b) for tag, a, b in parser.spans if tag in {'p', 'div', 'table'} and plain(source[a:b]) == target]
        assert matches, (change['id'], target[:100])
        _, start, end = max(matches, key=lambda x: x[2]-x[1])
    old_html = source[start:end]
    assert source.count(old_html) == 1
    assert plain(rendered_after) == plain(render(after))
    reader['sections'][n-1]['html'] = source[:start] + rendered_after + source[end:]
    html_changes.append(dict(id=change['id'], section=n, before=old_html, after=rendered_after))

# The full HTML projection must convert back to the exact approved source body.
source_parts = list(re.finditer(r'^## (\d+)\. (.+)$', body, re.M))
for i, match in enumerate(source_parts):
    end = source_parts[i+1].start() if i+1 < len(source_parts) else body.index('## References')
    expected = body[match.end():end].strip()
    actual = to_md(reader['sections'][i]['html'])
    assert actual == expected, ('projection/source mismatch', i+1)
assert reader['referencesHtml'] == old_reader['referencesHtml']
assert len(reader['sections']) == 13
assert sha(body.encode()) == read_json(REVIEW/'verification.json')['proposedBodySha256']

# Version/adoption metadata are the only additions to the fourteen approved body edits.
new_md = body.replace('**Reference version:** 2.0 · 19 October 2026.', '**Reference version:** 2.1 · 19 October 2026.', 1)
new_md = new_md.replace('**Reference control:** Active Master approved by the user; v1.10 archived with its original bytes.', '**Reference control:** Active Master approved by the user; v2.0 archived with its original bytes. Master v1.10 remains archived.', 1)
new_hash = sha(new_md.encode())

controlled = [
    'AGENTS.md', 'README.md', 'docs/REPOSITORY_AUTHORITY.md', 'docs/architecture.md',
    'web/src/settings-definition.js',
    'web/src/ai-project/index.html', 'web/src/ai-project/project-data.js',
    'web/src/ai-project/project-workspace.js', 'web/src/ai-project/project-presentation.js',
    'web/src/ai-project/project-body.js', 'web/src/ai-project/sourcing-production-data.js',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',
    'docs/assessments/ai_in_production/proposal-draft.md',
    'web/tests/master-v2-adoption.test.js', 'web/tests/ai-project-copy.test.js',
    'web/tests/course-tab-revision.test.js', 'web/tests/project-body-layout.test.js',
    'web/tests/settings-experience.test.js', 'web/tests/command-refinement.test.js',
    'web/tests/integration-repairs.test.js', 'web/tests/research-final-audit.test.js',
]
before_hashes = {}
for name in controlled:
    p = ROOT / name; dest = GOV / 'before' / name
    dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dest)
    before_hashes[name] = sha(p.read_bytes())
write_json(GOV/'BEFORE.json', before_hashes)
write_json(GOV/'APPROVED_SCOPE.json', dict(
    approved='2026-10-19', userInstruction='ok approved, apply the 14 proposed changes to the active Master Proposal. archive the previous version, keep course text unchanged, and keep reranking marked as planned.',
    review='docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/index.html',
    approvedChanges='docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/changes.json',
    approvedChangesSha256=sha((REVIEW/'changes.json').read_bytes()),
    priorSource=dict(path=OLD_PATH, sha256=approved['sourceSha256']),
    activeSource=dict(path=NEW_PATH, sha256=new_hash, version='2.1'),
    changeIds=[c['id'] for c in approved['changes']],
    scope=['Apply exactly the fourteen approved body replacements and preserve all other body/reference bytes.',
           'Publish Master v2.1, archive v2.0 unchanged, and preserve v1.10 and all original locks.',
           'Synchronize active authority metadata and reader projections; preserve course bodies/questions/protocols and old export bytes.',
           'Keep reranking planned in the Master; leave parallel code/configuration and live controls untouched.'],
    metadataOnlySynchronization=['Settings current-reference path and hash, not runtime behavior.'],
    excluded=['Course body changes, Applied NLP or appendix edits.','New evidence, results, external messages, purchases, data collection or runtime implementation.','Reranking implementation/promotion, assets, CSS/layout and new PDF/PPT exports.']))

# Capture immutable byte checks for styles, assets, exports, old references and concept.
protected = read_json(ROOT/'docs/governance/implementation/master-v2-adoption-2026-10-19/PRESERVATION_BASELINE.json')
protected = {p: sha((ROOT/p).read_bytes()) for p in protected if p not in controlled}
for name in [OLD_PATH, str(OLD_LOCK.relative_to(ROOT)), str(old_reader_path.relative_to(ROOT)),
             'web/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md',
             'docs/reviews/2026-10-19-ai-in-production-revision/index.html',
             'docs/reviews/2026-10-19-master-proposal-v2/index.html',
             'five-agents-concepts.html', 'web/src/ai-project/sourcing-reference-appendix.js']:
    protected[name] = sha((ROOT/name).read_bytes())
write_json(GOV/'PRESERVATION_BASELINE.json', protected)
runtime_paths = []
for base in ['backend/src', 'config', 'evaluations', 'tests']:
    runtime_paths += [p for p in (ROOT/base).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.json','.toml','.md'}]
write_json(GOV/'PARALLEL_CODE_BASELINE.json', {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in runtime_paths})

def replace(name, before, after, count=None):
    p = ROOT/name
    s = p.read_text(); assert before in s, (name, before[:100])
    p.write_text(s.replace(before, after) if count is None else s.replace(before, after, count))

def authority(name):
    p = ROOT/name; s = p.read_text()
    updated = s.replace(OLD+'.md', NEW+'.md').replace('reference-v2.0/SOURCE_LOCK.json','reference-v2.1/SOURCE_LOCK.json')
    updated = updated.replace('Master Proposal v2.0','Master Proposal v2.1').replace('Master v2.0 is the active','Master v2.1 is the active').replace('approved Master v2.0','approved Master v2.1').replace('approved v2.0','approved v2.1').replace('v2.0 / core','v2.1 / core')
    assert s != updated, name
    p.write_text(updated)

archive = ROOT/'docs/reference/archive/v2.0'
archive.mkdir(parents=True, exist_ok=False)
for source, name in [(ROOT/OLD_PATH,OLD+'.md'),(old_reader_path,OLD+'.json'),(OLD_LOCK,'SOURCE_LOCK.json')]:
    shutil.copyfile(source, archive/name)
archive_record = dict(status='archived', archived='2026-10-19', reason='Superseded by the fourteen user-approved Manzoor-feedback revisions in Master v2.1.',
                     retainedVersionedPath=OLD_PATH, archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)), sha256=approved['sourceSha256'],
                     readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(old_reader_path.read_bytes())),
                     sourceLock='docs/governance/reference-v2.0/SOURCE_LOCK.json', preservedLockSha256=sha(OLD_LOCK.read_bytes()),
                     replacedBy=dict(path=NEW_PATH,sha256=new_hash), policy='Original source, projection and lock bytes retained; v2.0 is historical, not the active proposal.')
write_json(archive/'ARCHIVE.json', archive_record)
(ROOT/NEW_PATH).write_text(new_md)
(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(new_md)
reader.update(version='2.1', status='Active Master Proposal approved 19 October 2026; v2.0 archived.', source=NEW_PATH, sourceHash=new_hash,
              approvedReview='docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/index.html', approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)), rerankingStatus='planned')
new_reader_path = APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json')
write_json(new_reader_path, reader)
write_json(GOV/'PROJECTION_REPLACEMENTS.json', html_changes)

idea_path = APP/'PROJECTS/IDEAS/harness-executive-control/project.json'
idea = read_json(idea_path)
old_idea = copy.deepcopy(idea)
full = idea['completeProposal']
full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.1',sourceMarkdown=new_md,sourceHash=new_hash,
            sections=copy.deepcopy(reader['sections']),referencesHtml=reader['referencesHtml'],previousReference=archive_record,
            approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
            exportStatus='Existing PDFs and PPT retain their prior approved versions; v2.1 is the active editable Master. No exports regenerated.')
write_json(idea_path,idea)
bundle_path=APP/'project-data.js'; bundle_text=bundle_path.read_text()
catalog=json.loads(bundle_text.split('window.MAAI_PROJECTS = ',1)[1].rsplit(';',1)[0])
for item in catalog['ideas']:
    if item.get('slug')==idea['slug'] and item.get('collection')=='current': item['completeProposal']=copy.deepcopy(full)
bundle_path.write_text('// Controlled local project catalogue; active Master v2.1, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')

for name in ['AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','docs/architecture.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
    authority(name)
replace('AGENTS.md','Master v1.10 is archived at `docs/reference/archive/v1.10/`; its original versioned source and lock remain preserved.', 'Master v2.0 is archived at `docs/reference/archive/v2.0/`; v1.10 remains archived at `docs/reference/archive/v1.10/`. Original versioned sources and locks remain preserved.', 1)
replace('docs/REPOSITORY_AUTHORITY.md','Course body text and prior export bytes are unchanged.', 'Master v2.0 is archived with its source/projection/lock bytes preserved. Course body text and prior export bytes are unchanged.',1)
replace('web/src/ai-project/index.html','Reference 2.0 · Updated 19 October 2026','Reference 2.1 · Updated 19 October 2026',1)
replace('web/src/ai-project/project-body.js','[data-master-version="2.0"]','[data-master-version="2.1"]',1)
replace('web/src/ai-project/project-presentation.js','<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md">Archived Master v1.10</a>','<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.0</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md">Archived Master v1.10</a>',1)
authority('web/src/ai-project/project-workspace.js')
replace('web/src/ai-project/project-workspace.js','Active Master v2.0 · v1.10 archived','Active Master v2.1 · v2.0 and v1.10 archived',1)
replace('web/src/settings-definition.js',"source: '"+OLD_PATH+"',\n  sha256: '"+approved['sourceSha256']+"',", "source: '"+NEW_PATH+"',\n  sha256: '"+new_hash+"',",1)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read_json(context_path)
for link in context['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD+'.md',NEW+'.md')
        link['note']='Approved active Master v2.1: fourteen Manzoor-feedback revisions; v2.0 and v1.10 preserved in the archive.'
write_json(context_path,context)

# Course sections/questions/protocols remain byte-for-byte equivalent. Only citations move.
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'
production=read_json(production_path);prior_production=copy.deepcopy(production)
production['methodsReference'].update(version='2.1',source=NEW_PATH,sha256=new_hash)
production['methodsReference']['previousReference']=dict(version='2.0',source=OLD_PATH,sha256=approved['sourceSha256'],status='archived; original method provenance retained')
production['methodsReference']['courseBodyStatus']='Course body and assessment protocol unchanged; the current Master reference does not apply its new targets or plans to this course text.'
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.0</a>','>Master Proposal v2.1</a>')
assert production['sections']==prior_production['sections']
write_json(production_path,production)
prod_bundle=APP/'sourcing-production-data.js';text=prod_bundle.read_text()
prod_data=json.loads(text.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[1].rsplit(';',1)[0])
prod_data['methodsReference']=copy.deepcopy(production['methodsReference']);prod_data['referencesHtml']=production['referencesHtml']
prod_data['sourceHash']=sha(production_path.read_bytes())
prod_bundle.write_text(text.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[0]+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(prod_data,ensure_ascii=False,indent=2)+';\n')
replace('docs/assessments/ai_in_production/proposal-draft.md',OLD+'.md',NEW+'.md')
replace('docs/assessments/ai_in_production/proposal-draft.md','[Master Proposal v2.0]','[Master Proposal v2.1]')

assert {k:v for k,v in idea.items() if k!='completeProposal'} == {k:v for k,v in old_idea.items() if k!='completeProposal'}
assert all(sha((ROOT/p).read_bytes())==h for p,h in protected.items())
lock=copy.deepcopy(old_lock)
for key in ['activeCopies','approvedReview']:lock.pop(key,None)
lock.update(status='active Master v2.1 approved by the user; faculty/results/live release separate; reranking remains planned', referenceVersion='2.1',canonicalPath=NEW_PATH,canonicalSha256=new_hash,
            readerProjection=dict(path=str(new_reader_path.relative_to(ROOT)),sha256=sha(new_reader_path.read_bytes())),previousReference=dict(path=OLD_PATH,sha256=approved['sourceSha256']),
            archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
            approvedReview=dict(path=str((REVIEW/'changes.json').relative_to(ROOT)),sha256=sha((REVIEW/'changes.json').read_bytes())),
            previousSourceLock=dict(path=str(OLD_LOCK.relative_to(ROOT)),sha256=sha(OLD_LOCK.read_bytes())),
            courseText='Course bodies/questions/protocols unchanged; current Master citations and authority metadata only synchronized.',
            reranking='Planned in the approved Master; separate implementation work and promotion do not revise that status.')
NEW_LOCK.parent.mkdir(exist_ok=False);write_json(NEW_LOCK,lock)
write_json(GOV/'CHECKS.json',dict(status='applied; verification pending',activeSource=NEW_PATH,sha256=new_hash,approvedReplacementCount=14,exactApprovedBody=True,projectionRoundTripExact=True,courseBodiesUnchanged=True,oldMasterAndLockBytesPreserved=True,rerankingMasterStatus='planned',runtimeOrLiveControlsChanged=False,exportsRegenerated=False))
print(json.dumps(dict(active=NEW_PATH,sha256=new_hash,approvedReplacements=14,archivedV2_0=archive_record['sha256'],courseSectionsChanged=0),indent=2))
