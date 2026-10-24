// A later explicitly approved change is an exact successor, never a skipped check.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const gov=new URL('../../../docs/governance/implementation/local-username-login-2026-10-20/',import.meta.url);
const manifest=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',gov),'utf8'));
const approval=readFileSync(new URL('APPROVAL.json',gov));
assert.equal(createHash('sha256').update(approval).digest('hex'),manifest.approval_sha256);
const auditGov=new URL('../../../docs/governance/implementation/local-login-audit-2026-10-20/',import.meta.url);
const audit=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',auditGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVED_SCOPE.json',auditGov))).digest('hex'),audit.approval_sha256);
const supplierGov=new URL('../../../docs/governance/implementation/suppliers-page-2026-10-20/',import.meta.url);
const suppliers=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',supplierGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',supplierGov))).digest('hex'),suppliers.approval_sha256);
const supplierAuditGov=new URL('../../../docs/governance/implementation/suppliers-page-audit-2026-10-20/',import.meta.url);
const supplierAudit=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',supplierAuditGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',supplierAuditGov))).digest('hex'),supplierAudit.approval_sha256);
const compactGov=new URL('../../../docs/governance/implementation/compact-suppliers-completion-plan-2026-10-20/',import.meta.url);
const compact=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',compactGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',compactGov))).digest('hex'),compact.approval_sha256);
const finishGov=new URL('../../../docs/governance/implementation/saqr-finish-execution-2026-10-20/',import.meta.url);
const finish=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',finishGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',finishGov))).digest('hex'),finish.approval_sha256);
const finalGov=new URL('../../../docs/governance/implementation/completion-audit-2026-10-21/',import.meta.url);
const finalAudit=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',finalGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',finalGov))).digest('hex'),finalAudit.approval_sha256);
const activationGov=new URL('../../../docs/governance/implementation/market-research-activation-2026-10-21/',import.meta.url);
const activation=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',activationGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',activationGov))).digest('hex'),activation.approval_sha256);
const unifiedGov=new URL('../../../docs/governance/implementation/unified-research-v2-2026-10-21/',import.meta.url);
const unified=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',unifiedGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',unifiedGov))).digest('hex'),unified.approval_sha256);
const validationGov=new URL('../../../docs/governance/implementation/public-validation-2026-10-21/',import.meta.url);
const validation=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',validationGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',validationGov))).digest('hex'),validation.approval_sha256);
const repairGov=new URL('../../../docs/governance/implementation/public-findings-fix-2026-10-21/',import.meta.url);
const repair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',repairGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',repairGov))).digest('hex'),repair.approval_sha256);
const evidenceGov=new URL('../../../docs/governance/implementation/evidence-correction-2026-10-21/',import.meta.url);
const evidence=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',evidenceGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',evidenceGov))).digest('hex'),evidence.approval_sha256);
const reportGov=new URL('../../../docs/governance/implementation/report-issues-fix-2026-10-21/',import.meta.url);
const reportRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',reportGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',reportGov))).digest('hex'),reportRepair.approval_sha256);
const screenGov=new URL('../../../docs/governance/implementation/requirement-screening-2026-10-21/',import.meta.url);
const preexisting=JSON.parse(readFileSync(new URL('PREEXISTING_CONTEXT.json',screenGov),'utf8'));
const styleGov=new URL('../../../docs/governance/implementation/architecture-style-lock-2026-10-21/',import.meta.url);
const style=JSON.parse(readFileSync(new URL('SNAPSHOT_SUCCESSORS.json',styleGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',styleGov))).digest('hex'),style.approval_sha256);
const screening=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',screenGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',screenGov))).digest('hex'),screening.approval_sha256);
const consistencyGov=new URL('../../../docs/governance/implementation/report-consistency-2026-10-22/',import.meta.url);
const consistency=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',consistencyGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',consistencyGov))).digest('hex'),consistency.approval_sha256);
const validationRepairGov=new URL('../../../docs/governance/implementation/market-validation-repairs-2026-10-22/',import.meta.url);
const validationRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',validationRepairGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',validationRepairGov))).digest('hex'),validationRepair.approval_sha256);
assert.equal(createHash('sha256').update(readFileSync(new URL('ADDITIONAL_APPROVAL.json',validationRepairGov))).digest('hex'),validationRepair.additional_approval_sha256);
const correctionPackingGov=new URL('../../../docs/governance/implementation/market-correction-packing-2026-10-22/',import.meta.url);
const correctionPacking=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',correctionPackingGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',correctionPackingGov))).digest('hex'),correctionPacking.approval_sha256);
const freshSavedGov=new URL('../../../docs/governance/implementation/fresh-saved-validation-2026-10-22/',import.meta.url);
const freshSaved=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',freshSavedGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',freshSavedGov))).digest('hex'),freshSaved.approval_sha256);
const findingIdentityGov=new URL('../../../docs/governance/implementation/finding-identity-feedback-2026-10-22/',import.meta.url);
const findingIdentity=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',findingIdentityGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',findingIdentityGov))).digest('hex'),findingIdentity.approval_sha256);
const longSourceGov=new URL('../../../docs/governance/implementation/long-source-review-2026-10-22/',import.meta.url);
const longSource=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',longSourceGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',longSourceGov))).digest('hex'),longSource.approval_sha256);
const scanGov=new URL('../../../docs/governance/implementation/scan-response-repair-2026-10-22/',import.meta.url);
const scanRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',scanGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',scanGov))).digest('hex'),scanRepair.approval_sha256);
const coverageGov=new URL('../../../docs/governance/implementation/open-coverage-repair-2026-10-22/',import.meta.url);
const coverageRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',coverageGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',coverageGov))).digest('hex'),coverageRepair.approval_sha256);
const completionGov=new URL('../../../docs/governance/implementation/research-completion-repair-2026-10-22/',import.meta.url);
const completionRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',completionGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',completionGov))).digest('hex'),completionRepair.approval_sha256);
const agentGov=new URL('../../../docs/governance/implementation/agent-completion-repair-2026-10-22/',import.meta.url);
const agentRepair=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',agentGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',agentGov))).digest('hex'),agentRepair.approval_sha256);
const answerPhaseGov=new URL('../../../docs/governance/implementation/ifm-answer-phase-2026-10-22/',import.meta.url);
const answerPhase=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',answerPhaseGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',answerPhaseGov))).digest('hex'),answerPhase.approval_sha256);
const draftLatencyGov=new URL('../../../docs/governance/implementation/ifm-draft-latency-2026-10-22/',import.meta.url);
const draftLatency=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',draftLatencyGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',draftLatencyGov))).digest('hex'),draftLatency.approval_sha256);
const ifmGatewayGov=new URL('../../../docs/governance/implementation/ifm-gateway-repair-2026-10-22/',import.meta.url);
const ifmGateway=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',ifmGatewayGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',ifmGatewayGov))).digest('hex'),ifmGateway.approval_sha256);
const ifmLocalGov=new URL('../../../docs/governance/implementation/ifm-local-json-schema-2026-10-22/',import.meta.url);
const ifmLocal=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',ifmLocalGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',ifmLocalGov))).digest('hex'),ifmLocal.approval_sha256);
const savedCompletionGov=new URL('../../../docs/governance/implementation/saved-research-completion-2026-10-22/',import.meta.url);
const savedCompletion=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',savedCompletionGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',savedCompletionGov))).digest('hex'),savedCompletion.approval_sha256);
assert.equal(createHash('sha256').update(readFileSync(new URL('CORRECTION_BOUNDARY_APPROVAL.json',savedCompletionGov))).digest('hex'),savedCompletion.correction_boundary_approval_sha256);
const keyedQuotesGov=new URL('../../../docs/governance/implementation/keyed-quote-repair-2026-10-22/',import.meta.url);
const keyedQuotes=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',keyedQuotesGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',keyedQuotesGov))).digest('hex'),keyedQuotes.approval_sha256);
const keyedContinuation=JSON.parse(readFileSync(new URL('CONTINUATION_SUCCESSORS_2026-10-23.json',keyedQuotesGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('CONTINUATION_APPROVAL_2026-10-23.json',keyedQuotesGov))).digest('hex'),keyedContinuation.approval_sha256);
const accountingRecovery=JSON.parse(readFileSync(new URL('RECOVERY_SUCCESSORS_2026-10-23.json',keyedQuotesGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('RECOVERY_APPROVAL_2026-10-23.json',keyedQuotesGov))).digest('hex'),accountingRecovery.approval_sha256);
const reviewDeadlineGov=new URL('../../../docs/governance/implementation/ifm-review-deadline-2026-10-23/',import.meta.url);
const reviewDeadline=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',reviewDeadlineGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',reviewDeadlineGov))).digest('hex'),reviewDeadline.approval_sha256);
const reviewResult=JSON.parse(readFileSync(new URL('FINAL_RESULT_SUCCESSORS.json',reviewDeadlineGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',reviewDeadlineGov))).digest('hex'),reviewResult.approval_sha256);
const draftFormatGov=new URL('../../../docs/governance/implementation/draft-format-repair-2026-10-23/',import.meta.url);
const draftFormat=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',draftFormatGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',draftFormatGov))).digest('hex'),draftFormat.approval_sha256);
const draftFormatResult=JSON.parse(readFileSync(new URL('FINAL_RESULT_SUCCESSORS.json',draftFormatGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',draftFormatGov))).digest('hex'),draftFormatResult.approval_sha256);
const nativeReviewGov=new URL('../../../docs/governance/implementation/native-review-basis-2026-10-23/',import.meta.url);
const nativeReview=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',nativeReviewGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',nativeReviewGov))).digest('hex'),nativeReview.approval_sha256);
const nativeReviewResult=JSON.parse(readFileSync(new URL('FINAL_RESULT_SUCCESSORS.json',nativeReviewGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',nativeReviewGov))).digest('hex'),nativeReviewResult.approval_sha256);
const completeSourceGov=new URL('../../../docs/governance/implementation/complete-source-review-2026-10-23/',import.meta.url);
const completeSource=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',completeSourceGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',completeSourceGov))).digest('hex'),completeSource.approval_sha256);
const completeSourceResult=JSON.parse(readFileSync(new URL('FINAL_RESULT_SUCCESSORS.json',completeSourceGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',completeSourceGov))).digest('hex'),completeSourceResult.approval_sha256);
const flatDraftGov=new URL('../../../docs/governance/implementation/flat-draft-readiness-2026-10-23/',import.meta.url);
const flatDraft=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',flatDraftGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',flatDraftGov))).digest('hex'),flatDraft.approval_sha256);
const flatDraftResult=JSON.parse(readFileSync(new URL('FINAL_RESULT_SUCCESSORS.json',flatDraftGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',flatDraftGov))).digest('hex'),flatDraftResult.approval_sha256);
const ifmStreamGov=new URL('../../../docs/governance/implementation/ifm-stream-delivery-2026-10-23/',import.meta.url);
const ifmStream=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',ifmStreamGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',ifmStreamGov))).digest('hex'),ifmStream.approval_sha256);
const requestCandidateGov=new URL('../../../docs/governance/implementation/request-candidate-contract-2026-10-23/',import.meta.url);
const requestCandidate=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',requestCandidateGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',requestCandidateGov))).digest('hex'),requestCandidate.approval_sha256);
const draftRecordsGov=new URL('../../../docs/governance/implementation/draft-records-2026-10-23/',import.meta.url);
const draftRecords=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',draftRecordsGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',draftRecordsGov))).digest('hex'),draftRecords.approval_sha256);
const masterCourseGov=new URL('../../../docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/',import.meta.url);
const masterCourse=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',masterCourseGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVED_SCOPE.json',masterCourseGov))).digest('hex'),masterCourse.approval_sha256);
const productionAlignmentGov=new URL('../../../docs/governance/implementation/production-v2.6-alignment-2026-10-23/',import.meta.url);
const productionAlignment=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',productionAlignmentGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',productionAlignmentGov))).digest('hex'),productionAlignment.approval_sha256);
export function localLoginExpected(path, previous) {
  // An active-copy manifest can already name this exact approved successor.
  if(productionAlignment.successors[path]?.after===previous)return previous;
  if(masterCourse.successors[path]?.after===previous){
    const next=productionAlignment.successors[path];
    if(!next)return previous;
    assert.equal(next.before,previous,path+' Production companion approved predecessor');
    assert.match(next.after,/^[a-f0-9]{64}$/);assert.ok(next.reason?.trim());return next.after;
  }
  const entry=manifest.successors[path];
  let expected=previous;
  if(entry){
    assert.equal(entry.before,previous,path+' local-login approved predecessor');
    assert.match(entry.after,/^[a-f0-9]{64}$/);assert.ok(entry.reason?.trim());expected=entry.after;
  }
  const next=audit.successors[path];
  if(next){
    assert.equal(next.before,expected,path+' login audit approved predecessor');
    assert.match(next.after,/^[a-f0-9]{64}$/);assert.ok(next.reason?.trim());expected=next.after;
  }
  const page=suppliers.successors[path];
  if(page){assert.equal(page.before,expected,path+' supplier page approved predecessor');assert.match(page.after,/^[a-f0-9]{64}$/);assert.ok(page.reason?.trim());expected=page.after;}
  const fixed=supplierAudit.successors[path];
  if(fixed){assert.equal(fixed.before,expected,path+' supplier audit approved predecessor');assert.match(fixed.after,/^[a-f0-9]{64}$/);assert.ok(fixed.reason?.trim());expected=fixed.after;}
  const line=compact.successors[path];
  if(line){assert.equal(line.before,expected,path+' compact table approved predecessor');assert.match(line.after,/^[a-f0-9]{64}$/);assert.ok(line.reason?.trim());expected=line.after;}
  const executed=finish.successors[path];
  if(executed){assert.equal(executed.before,expected,path+' finish execution approved predecessor');assert.match(executed.after,/^[a-f0-9]{64}$/);assert.ok(executed.reason?.trim());expected=executed.after;}
  const final=finalAudit.successors[path];
  if(final){assert.equal(final.before,expected,path+' completion audit approved predecessor');assert.match(final.after,/^[a-f0-9]{64}$/);assert.ok(final.reason?.trim());expected=final.after;}
  const active=activation.successors[path];
  if(active){assert.equal(active.before,expected,path+' explicit research activation predecessor');assert.match(active.after,/^[a-f0-9]{64}$/);assert.ok(active.reason?.trim());expected=active.after;}
  const current=unified.successors[path];
  if(current){assert.equal(current.before,expected,path+' unified v2 predecessor');assert.match(current.after,/^[a-f0-9]{64}$/);assert.ok(current.reason?.trim());expected=current.after;}
  const checked=validation.successors[path];
  if(checked){assert.equal(checked.before,expected,path+' public validation documentation predecessor');assert.match(checked.after,/^[a-f0-9]{64}$/);assert.ok(checked.reason?.trim());expected=checked.after;}
  const repaired=repair.successors[path];
  if(repaired){assert.equal(repaired.before,expected,path+' public findings repair predecessor');assert.match(repaired.after,/^[a-f0-9]{64}$/);assert.ok(repaired.reason?.trim());expected=repaired.after;}
  const corrected=evidence.successors[path];
  if(corrected){assert.equal(corrected.before,expected,path+' evidence correction predecessor');assert.match(corrected.after,/^[a-f0-9]{64}$/);assert.ok(corrected.reason?.trim());expected=corrected.after;}
  const reported=reportRepair.successors[path];
  if(reported){assert.equal(reported.before,expected,path+' four report issue predecessor');assert.match(reported.after,/^[a-f0-9]{64}$/);assert.ok(reported.reason?.trim());expected=reported.after;}
  for(const [name,manifest] of [['pre-existing user-confirmed context',preexisting],['architecture style lock',style],['requirement-screening implementation',screening],['complete report review',consistency],['market validation repairs',validationRepair],['bounded public review correction',correctionPacking],['fresh saved-only validation results',freshSaved],['finding identity and public-safe syntax feedback',findingIdentity],['complete long-source review',longSource],['scan response repair',scanRepair],['open coverage wording',coverageRepair],['three completion repairs',completionRepair],['evidence-role completion repair',agentRepair],['IFM final-answer review phase',answerPhase],['IFM draft deadline and schema',draftLatency],['Hosted IFM gateway and vector workers',ifmGateway],['IFM buffered JSON and local full schema',ifmLocal],['Saved research and derived coverage',savedCompletion],['Explicit quotation keys and bounded review',keyedQuotes],['Observed saved-only continuation',keyedContinuation],['Audited accounting recovery and final continuation',accountingRecovery],['IFM review deadline and buffered observation',reviewDeadline],['Observed IFM native result',reviewResult],['Bounded initial-draft format correction',draftFormat],['Observed draft-format native result',draftFormatResult],['Native reviewer evidence ownership',nativeReview],['Observed native review result',nativeReviewResult],['Complete-source review first',completeSource],['Observed complete-source test result',completeSourceResult],['Flat supplier draft and native completion',flatDraft],['Observed flat-draft result',flatDraftResult],['IFM streamed research delivery',ifmStream],['Request facts and supplier corrections',requestCandidate],['Declared IFM draft records',draftRecords],['Approved Master v2.6 course adoption',masterCourse],['Approved v2.6 Production companion',productionAlignment]]){
    const entry=manifest.successors[path];
    if(entry){assert.equal(entry.before,expected,path+' '+name+' predecessor');assert.match(entry.after,/^[a-f0-9]{64}$/);assert.ok(entry.reason?.trim());expected=entry.after;}
  }
  return expected;
}
export function localLoginSuccessors(baseline,previous) {
  const next={...previous};
  for(const path of new Set([...Object.keys(manifest.successors),...Object.keys(suppliers.successors),...Object.keys(supplierAudit.successors),...Object.keys(compact.successors),...Object.keys(finish.successors),...Object.keys(finalAudit.successors),...Object.keys(activation.successors),...Object.keys(unified.successors),...Object.keys(validation.successors),...Object.keys(repair.successors),...Object.keys(evidence.successors),...Object.keys(reportRepair.successors),...Object.keys(preexisting.successors),...Object.keys(style.successors),...Object.keys(screening.successors),...Object.keys(consistency.successors),...Object.keys(validationRepair.successors),...Object.keys(correctionPacking.successors),...Object.keys(freshSaved.successors),...Object.keys(findingIdentity.successors),...Object.keys(longSource.successors),...Object.keys(scanRepair.successors),...Object.keys(coverageRepair.successors),...Object.keys(completionRepair.successors)])) {
    if(!Object.hasOwn(baseline,path))continue;
    const predecessor=previous[path]?.after??baseline[path];
    next[path]={before:baseline[path],previous_approved_hash:predecessor,after:localLoginExpected(path,predecessor),reason:completionRepair.successors[path]?.reason||coverageRepair.successors[path]?.reason||scanRepair.successors[path]?.reason||longSource.successors[path]?.reason||findingIdentity.successors[path]?.reason||freshSaved.successors[path]?.reason||correctionPacking.successors[path]?.reason||validationRepair.successors[path]?.reason||consistency.successors[path]?.reason||screening.successors[path]?.reason||style.successors[path]?.reason||preexisting.successors[path]?.reason||reportRepair.successors[path]?.reason||evidence.successors[path]?.reason||repair.successors[path]?.reason||validation.successors[path]?.reason||unified.successors[path]?.reason||activation.successors[path]?.reason||finalAudit.successors[path]?.reason||finish.successors[path]?.reason||compact.successors[path]?.reason||supplierAudit.successors[path]?.reason||suppliers.successors[path]?.reason||manifest.successors[path].reason};
  }
  return next;
}
