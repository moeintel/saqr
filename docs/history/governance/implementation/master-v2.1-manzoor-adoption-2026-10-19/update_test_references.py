"""Keep historical adoption tests historical; test active references against v2.1."""
from pathlib import Path
R=Path(__file__).resolve().parents[4]
T=R/'web/tests'

def replace(name,old,new,count=None):
    p=T/name;s=p.read_text();assert old in s,(name,old[:80]);p.write_text(s.replace(old,new) if count is None else s.replace(old,new,count))

manifest="docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json"
changed="docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/APPROVED_CHANGED_FILES.json"
replace('ai-project-copy.test.js',"const snapshot = JSON.parse", "Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../"+manifest+"', import.meta.url))).files);\nconst snapshot = JSON.parse",1)
replace('ai-project-copy.test.js','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19','SAQR_MASTER_PROPOSAL_V2_1_2026-10-19')
replace('ai-project-copy.test.js',"referenceVersion,'2.0'","referenceVersion,'2.1'")
replace('ai-project-copy.test.js','/Reference 2.0/','/Reference 2.1/')
replace('ai-project-copy.test.js','reference-v2.0/SOURCE_LOCK.json','reference-v2.1/SOURCE_LOCK.json')
replace('settings-experience.test.js','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19','SAQR_MASTER_PROPOSAL_V2_1_2026-10-19')
replace('integration-repairs.test.js',r'/Locked Master Proposal v2\.0/',r'/Locked Master Proposal v2\.1/')
replace('integration-repairs.test.js','/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19/','/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19/')

for name in ['course-tab-revision.test.js','project-body-layout.test.js']:
    needle="const adopted=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/APPROVED_CHANGED_FILES.json',root)));"
    if needle in (T/name).read_text():
        replace(name,needle,needle+"\n  Object.assign(adopted,JSON.parse(readFileSync(new URL('"+changed+"',root))));")
replace('project-body-layout.test.js','Object.assign(manifest.files,adopted.files);','Object.assign(manifest.files,adopted.files);\n  Object.assign(manifest.files,JSON.parse(readFileSync(new URL(\''+manifest+'\',root))).files);',1)
replace('command-refinement.test.js',"const adopted=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json',import.meta.url)));", "const adopted=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json',import.meta.url)));\n  Object.assign(adopted.files,JSON.parse(readFileSync(new URL('../../"+manifest+"',import.meta.url))).files);",1)

# v2.0 remains a valid dated adoption. Its assertions read the preserved v2.0 inputs,
# while the new test separately verifies the current v2.1 reader and exact changes.
p=T/'master-v2-adoption.test.js';s=p.read_text()
s=s.replace("const read=(path,base=root)","const successor=new URL('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/',root);\nconst read=(path,base=root)",1)
s=s.replace('function load({before=false}={}){','function load({before=false,historical=false}={}){',1)
old="const source=file=>before&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(file)?read('before/web/src/ai-project/'+file,gov):read(file,app);"
new="const source=file=>historical&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(file)?read('before/web/src/ai-project/'+file,successor):before&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(file)?read('before/web/src/ai-project/'+file,gov):read(file,app);"
assert old in s;s=s.replace(old,new,1)
s=s.replace("test('the active reader and canonical Master preserve all approved thirteen sections'", "test('the historical v2.0 reader and canonical Master preserve their approved thirteen sections'",1)
s=s.replace('const {idea,workspace}=load();','const {idea,workspace}=load({historical:true});',1)
s=s.replace('const embedded=load();','const embedded=load({historical:true});',1)
s=s.replace('const old=load({before:true}),current=load();','const old=load({before:true}),current=load({historical:true});',1)
s=s.replace("read('docs/assessments/ai_in_production/proposal-draft.md'),originalCourse", "read('before/docs/assessments/ai_in_production/proposal-draft.md',successor),originalCourse",1)
s=s.replace("test('Settings and the current reference metadata point to the adopted authority'", "test('preserved v2.0 Settings and reference metadata identify their dated authority'",1)
s=s.replace("const definition=read('web/src/settings-definition.js');", "const definition=read('before/web/src/settings-definition.js',successor);",1)
s=s.replace("const {production}=load();", "const {production}=load({historical:true});",1)
for name in ['AGENTS.md','docs/REPOSITORY_AUTHORITY.md','README.md']:
    s=s.replace("assert.match(read('"+name+"'),", "assert.match(read('before/"+name+"',successor),",1)
p.write_text(s)
print('Active-pointer assertions updated; v2.0 adoption assertions retained as historical checks.')
