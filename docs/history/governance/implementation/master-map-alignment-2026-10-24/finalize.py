"""Close this approval only after the required commands have actually passed."""
from pathlib import Path
from html import escape
import difflib,hashlib,json,re,shutil,subprocess

RECORD=Path(__file__).resolve().parent
ROOT=RECORD.parents[3]
OUT=Path('/Users/moe/.codex/visualizations/2026/10/24/01a16d59-53fc-7a50-a219-9af07f162213/master-map-alignment-review')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
dump=lambda p,o:p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
codes=load(RECORD/'CHECK_EXIT_CODES.json')
assert all(value==0 for value in codes.values()),codes
backend=(RECORD/'backend-tests.log').read_text()
web=(RECORD/'web-tests.log').read_text()
b=re.search(r'(\d+) passed(?:, (\d+) warnings)? in ([\d.]+)s',backend)
w=re.search(r'# tests (\d+)\s+# suites \d+\s+# pass (\d+)\s+# fail (\d+)',web)
assert b and w and w[1]==w[2] and w[3]=='0'
checks=dict(backend=dict(passed=int(b[1]),warnings=int(b[2] or 0),seconds=float(b[3]),command='cd backend && uv run pytest'),web=dict(passed=int(w[2]),failed=0,commands=['npm run check','npm test','npm run build']),focused_initial=12,focused_current_authority=26)
assert checks['backend']['passed']==1884 and checks['web']['passed']==667
scope=load(RECORD/'SCOPE.json')
scope['status']='Complete: approved alignment and naming amendment applied and verified'
scope['verification_sync']='VERIFICATION_SYNC.json'
scope['full_checks']='FINAL_AUDIT.json'
map_verification=ROOT/'docs/course-map/2026-10-24/VERIFICATION.json'
review_static=load(RECORD/'REVIEW_VERIFICATION.json')
published=dict(status='Approved alignment applied and verified',date='2026-10-24',source_commit_at_approval=scope['sourceCommit'],approval_record='docs/governance/implementation/master-map-alignment-2026-10-24/APPROVAL.json',master_version='2.7',master_sha256=sha(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md'),topic_rows=98,changed_application_rows=42,naming_rows=78,rendered_fields_checked=1274,local_map_links_checked=2698,protected_originals=336,choices_relationships_and_dated_percentages='preserved exactly',names=['Abu Jafar','Prof. Manzoor','Prof. Artem'],checks=checks,optional_navigation='unchanged',original_review_verification='docs/governance/implementation/master-map-alignment-2026-10-24/REVIEW_VERIFICATION.json',evidence_boundary='These are document/software checks; independent quality, faculty approval, supplier qualification and target deployment remain separate.',runtime_actions=0,pdf_exports=0,git_publication=False)
dump(map_verification,published)
scope['new_files']['docs/course-map/2026-10-24/VERIFICATION.json']=sha(map_verification)
dump(RECORD/'SCOPE.json',scope)
subprocess.run(['python3',str(RECORD/'verify_alignment.py')],cwd=ROOT,check=True)
with (RECORD/'focused-final.log').open('w') as f:
 subprocess.run(['node','--test','web/tests/master-map-alignment.test.js'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
checks['focused_final']=4

audit=dict(status='complete',date='2026-10-24',approved_scope='Master v2.7 and current course-map alignment, exact required synchronization and the explicit naming correction.',approval='APPROVAL.json',naming_amendment='NAMING_AMENDMENT.json',source_commit_at_approval=scope['sourceCommit'],master=dict(version='2.7',canonical='docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md',source_lock='docs/governance/reference-v2.7/SOURCE_LOCK.json',sha256=published['master_sha256']),course_map=dict(path='course-map.html',rows=98,application_rows_updated=42,naming_rows_updated=78,dated_percentage_baseline='2026-10-23; exact original values, parts and statuses retained'),checks=checks,preservation=load(RECORD/'SCOPE_VERIFICATION.json'),approved_text_comparison='APPROVED_TEXT_COMPARISON.json',rendered_check='BROWSER_CHECK.json',initial_web_failure='web-tests.initial.log retains two obsolete v2.6 assertions. Their exact originals and current-version synchronization are recorded in VERIFICATION_SYNC.json.',final_verification_metadata='Only the public map verification receipt and scope status were finalized after full checks; a final direct four-test pass verifies all final hashes. Code, Master wording and map wording were unchanged after the successful full run.',excluded=['Optional PDF-button target change','Optional course-map serving/route change','PDF/PPT generation','Old locked source/reader/lock or original review edits','Study counts, targets, budgets and assessment protocol changes','Runtime configuration, migration, provider permission or live/model/GPU/collection/supplier/purchase actions','Git commit/push'],current_names=['Abu Jafar','Prof. Manzoor','Prof. Artem'],faculty_approval_inferred=False)
dump(RECORD/'FINAL_AUDIT.json',audit)

# Exact product/document/test changes, including additive versioned sources.
diff=''
for name in sorted([*scope['files'],*scope['new_files']]):
 before=(RECORD/'before'/name).read_text() if name in scope['files'] else ''
 after=(ROOT/name).read_text()
 diff+='diff --git a/'+name+' b/'+name+'\n'
 if name not in scope['files']:diff+='new file mode 100644\n'
 for line in difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+name if name in scope['files'] else '/dev/null',tofile='b/'+name):
  diff+=line if line.endswith('\n') else line+'\n\\ No newline at end of file\n'
(RECORD/'FINAL_SOURCE_AND_TEST.diff').write_text(diff)
inventory=dict(existing_files=scope['files'],new_source_files=scope['new_files'],audit_files=sorted(str(p.relative_to(ROOT)) for p in RECORD.rglob('*') if p.is_file()),unchanged_protected=336,optional_navigation='unchanged')
dump(RECORD/'FINAL_FILES.json',inventory)

# Keep the reviewed comparison intact, then show an honest execution result.
prior=OUT/'index.at-approval.html'
if not prior.exists():shutil.copyfile(OUT/'index.html',prior)
theme=Path('/Users/moe/.codex/themes/commercial-centre/reference.css').read_text()
style='main{max-width:1000px;margin:auto;padding:28px}header{padding:0 0 20px}h1{font-size:30px}h2{font-size:19px;color:#173b57}.state{font:13px monospace;color:#173b57}.facts{display:flex;gap:30px;padding:16px 0;border-bottom:1px solid #d6d8d5}.facts strong{font-size:27px;color:#173b57;display:block}.facts span{font-size:14px;color:#6d6b67}table{width:100%;border-collapse:collapse;margin:20px 0}td,th{padding:14px 10px;text-align:left;vertical-align:top;border-bottom:1px solid #d6d8d5}th{color:#173b57;width:26%}a{color:#742d3e}.links{display:flex;gap:24px;flex-wrap:wrap;font-size:16px}p{font-size:16px;line-height:1.55}.note{font-size:14px;color:#6d6b67}'
html='<!doctype html><html lang="en"><meta charset="utf-8"><title>Saqr · Alignment complete</title><style>'+theme+style+'</style><main><header><p class="eyebrow">SAQR / APPROVED ALIGNMENT / 24 OCTOBER 2026</p><h1>Master and course map aligned</h1><p class="state">APPLIED · ALL REQUIRED CHECKS PASSED</p></header><div class="facts"><span><strong>v2.7</strong>Active editable Master</span><span><strong>98</strong>Course topics preserved</span><span><strong>'+str(checks['backend']['passed'])+'</strong>Backend tests passed</span><span><strong>'+str(checks['web']['passed'])+'</strong>Web tests passed</span></div><table><tr><th>Master</th><td>Current trial, GPU, software, local-instance and NLP records are synchronized.</td></tr><tr><th>Course map</th><td>42 application rows updated. Saved choices and the dated 23 October percentage baseline remain exact.</td></tr><tr><th>Names</th><td>Current wording uses <strong>Abu Jafar</strong>, <strong>Prof. Manzoor</strong> and <strong>Prof. Artem</strong>.</td></tr><tr><th>History</th><td>336 protected sources unchanged. Master v2.6, original locks and the previous map are preserved.</td></tr></table><div class="links"><a href="applied-master.html">Open Master v2.7</a><a href="applied-course-map.html">Open updated course map</a><a href="execution-result.json">Verification record</a><a href="index.at-approval.html">Reviewed before/after</a></div><p>Web syntax and build also passed. The PDF button, course-map route and export files are unchanged.</p><p class="note">No runtime action, new model/GPU trial, supplier message, purchase, PDF generation or Git publishing. Existing independent-quality and deployment gates remain open.</p></main></html>'
(OUT/'index.html').write_text(html)
(RECORD/'COMPLETION.html').write_text(html)
dump(OUT/'execution-result.json',audit)
shutil.copyfile(map_verification,OUT/'applied-verification.json')
shutil.copyfile(ROOT/'docs/course-map/2026-10-24/map.json',OUT/'applied-map.json')
subprocess.run(['python3',str(RECORD/'verify_alignment.py')],cwd=ROOT,check=True)
inventory['audit_files']=sorted(str(p.relative_to(ROOT)) for p in RECORD.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
dump(RECORD/'FINAL_FILES.json',inventory)
print(json.dumps(dict(status='complete',backend=checks['backend']['passed'],web=checks['web']['passed'],protected=336,optional_navigation='unchanged',git='not committed or pushed'),indent=2))
