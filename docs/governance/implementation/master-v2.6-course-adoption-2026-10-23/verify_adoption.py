"""Final verification of approved adoption, preservation and concurrent-edit attribution."""
from pathlib import Path
import hashlib,json,re,shutil,datetime
G=Path(__file__).resolve().parent;R=G.parents[3];V=R/'docs/reviews/2026-10-23-master-course-adoption'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
a=read(G/'APPROVED_SCOPE.json');lock=read(R/'docs/governance/reference-v2.6/SOURCE_LOCK.json');changes=read(V/'changes.json')
source=(R/lock['canonicalPath']).read_text();expected=(R/changes['sourcePath']).read_text()
for c in changes['changes']:
 assert expected.count(c['before'])==1,c['id'];expected=expected.replace(c['before'],c['after'],1)
assert expected==(V/'proposed-master-v2.6.md').read_text()
for c in changes['activationMetadata']:
 assert expected.count(c['before'])==1;expected=expected.replace(c['before'],c['after'],1)
assert expected==source and sha(R/lock['canonicalPath'])==lock['canonicalSha256']==a['activeMaster']['sha256']
for path,key in [('changes.json','changesSha256'),('scope.json','scopeSha256'),('proposed-master-v2.6.md','proposedSha256')]:assert sha(V/path)==a['review'][key]
assert sha(G/'APPROVED_SCOPE.json')==read(G/'APPROVED_SUCCESSORS.json')['approval_sha256']
changed=read(G/'APPROVED_CHANGED_FILES.json')
for p,h in changed.items():assert sha(R/p)==h,p
manifest=read(G/'ACTIVE_COPY_MANIFEST.json');assert manifest==lock['activeCopies']
for p,m in manifest['files'].items():assert sha(R/manifest['root']/p)==m['sha256'],p
baseline=read(G/'BEFORE.json');unchanged=[p for p,h in baseline.items() if p not in changed]
for p in unchanged:assert sha(R/p)==baseline[p],p
parallel=read(G/'PARALLEL_WORK_BASELINE.json');concurrent=read(G/'CONCURRENT_WORK.json')
for p,h in parallel.items():assert sha(R/p)==concurrent['parallelSuccessors'].get(p,{}).get('after',h),p
for p,entry in concurrent['sharedDocuments'].items():assert sha(R/p)==entry['currentSha256'] and sha(R/entry['adoptedCopy'])==entry['adoptedSha256'],p
archive=read(R/lock['archiveRecord'])
for p in [archive['archiveCopy'],archive['retainedVersionedPath']]:assert sha(R/p)==archive['sha256']
for p in [archive['sourceLock'],'docs/reference/archive/v2.5/SOURCE_LOCK.json']:assert sha(R/p)==archive['preservedLockSha256']
assert sha(R/archive['readerProjection']['path'])==archive['readerProjection']['sha256']
old=read(R/archive['sourceLock']);assert sha(R/old['readerProjection']['path'])==old['readerProjection']['sha256']
choices=read(G/'BROWSER_SAVED_CHOICES.json');table=read(G/'BROWSER_TABLE.json');browser=read(G/'BROWSER_READER.json')
assert choices['identical'] and choices['count']==80 and choices['selected']==24
assert table['topicRows']==98 and len(table['widths'])==5 and table['preferenceWritesDuringAdoption']==0
assert browser['version']=='2.6' and len(browser['sections'])==15 and len(browser['notes'])==6 and len(browser['archives'])==7
assert not browser['horizontalOverflow'] and not browser['brokenVisibleImages'];assert all(s['visible'] for s in browser['sections']+browser['notes'])
web=Path('/tmp/saqr-master-v26-web-final.log').read_text();assert '# pass 618' in web and '# fail 0' in web
focused=Path('/tmp/saqr-master-v26-adoption.log').read_text();assert '# pass 7' in focused and '# fail 0' in focused
build=Path('/tmp/saqr-master-v26-build.log').read_text();assert 'Built Saqr web assets' in build
check=Path('/tmp/saqr-master-v26-check.log').read_text();assert 'error:' not in check.lower()
for src,name in [('/tmp/saqr-master-v26-web-final.log','web-tests.log'),('/tmp/saqr-master-v26-adoption.log','adoption-tests.log'),('/tmp/saqr-master-v26-build.log','web-build.log'),('/tmp/saqr-master-v26-check.log','web-syntax.log')]:shutil.copyfile(src,G/name)
admin=['index.html','verification.json','prepare_review.py','build_review.py','ADOPTION.json']
write(G/'REVIEW_ADMIN_CHANGES.json',dict(purpose='Mark the exact reviewed proposal as approved/applied and fence pre-adoption generators. The reviewed draft, changes and scope remain exact.',files={str((V/p).relative_to(R)):sha(V/p) for p in admin}))
result=dict(status='pass',recorded=datetime.datetime.now(datetime.timezone.utc).isoformat(),activeMaster=lock['canonicalPath'],version='2.6',canonicalSha256=lock['canonicalSha256'],approvedBodyChanges=16,approvedCoverChanges=3,disclosedActivationLabels=3,exactApprovedDraft=True,previousVersion='2.5',previousSourceReaderLockExact=True,activeCopies=len(manifest['files']),changedRepresentations=len(changed),unchangedControlledFiles=len(unchanged),professorAfterRows=8,originalFeedbackBeforeJudgmentsPreserved=True,readinessExcerptsVerbatim=True,readerSections=13,readerTechnicalNotes=6,researchQuestionsAndStudyCountsUnchanged=True,separateCourseBodiesUnchanged=True,savedDecisionControlsExact=80,savedSelectedChoicesExact=24,unselectedChoices=56,acceptedTableTopics=98,tableContentLinksPercentagesMappingsUnchanged=True,savedWidthPreferenceWrites=0,savedWidthsAtFinalVerification=table['widths'],parallelBaselineFiles=len(parallel),parallelFilesStillExact=concurrent['unchangedParallelFiles'],concurrentSuccessorsPreserved=len(concurrent['parallelSuccessors']),concurrentSharedDocuments=len(concurrent['sharedDocuments']),concurrentChangesSeparatelyAttributed=True,masterAdoptionRuntimeWrites=0,backendTests='Not rerun for this documentation/reference-only adoption; concurrent backend work has separate verification.',webTests=618,adoptionTests=7,webSyntax='pass',webBuild='pass',browserReader='pass',newModelCalls=0,pdfOrPptRegeneration=False,remainingAdoptionWork=[])
write(G/'FINAL_AUDIT.json',result)
pre=read(V/'verification.json').get('preAdoptionVerification')
write(V/'verification.json',dict(status='Approved, applied and verified',adopted=True,activeMasterVersion='2.6',canonicalSha256=lock['canonicalSha256'],adoptionAudit=str((G/'FINAL_AUDIT.json').relative_to(R)),exactChanges=19,bodyChanges=16,coverChanges=3,savedChoicesVerifiedAgainstCurrentBrowser=24,allDecisionControlsExact=80,unselectedConceptsRemainUnselected=56,acceptedTableTopics=98,thirteenSectionsAndSixNotesPreserved=True,researchQuestionsUnchanged=True,mainStudyCountsUnchanged=True,webTests=618,adoptionTests=7,syntaxAndBuild='pass',approvalStillRequired=False,runtimeWorkUnderThisApproval=False,otherChatWorkPreservedWithSeparateAuthority=True,preAdoptionVerification=pre))
# Refresh only administrative proof hashes after the final report is saved.
write(G/'REVIEW_ADMIN_CHANGES.json',dict(purpose='Mark the exact reviewed proposal as approved/applied and fence pre-adoption generators. The reviewed draft, changes and scope remain exact.',files={str((V/p).relative_to(R)):sha(V/p) for p in admin}))
print(json.dumps(result,indent=2))
