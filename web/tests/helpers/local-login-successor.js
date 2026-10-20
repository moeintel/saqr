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
export function localLoginExpected(path, previous) {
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
  return expected;
}
export function localLoginSuccessors(baseline,previous) {
  const next={...previous};
  for(const path of new Set([...Object.keys(manifest.successors),...Object.keys(suppliers.successors),...Object.keys(supplierAudit.successors)])) {
    if(!Object.hasOwn(baseline,path))continue;
    const predecessor=previous[path]?.after??baseline[path];
    next[path]={before:baseline[path],previous_approved_hash:predecessor,after:localLoginExpected(path,predecessor),reason:supplierAudit.successors[path]?.reason||suppliers.successors[path]?.reason||manifest.successors[path].reason};
  }
  return next;
}
