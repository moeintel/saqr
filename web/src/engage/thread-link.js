export function supplierThreadParams(dataLabel, supplierId, messageId, caseId) {
  const params = new URLSearchParams({view:'engage', folder:'inbox', thread:supplierId});
  if (messageId) params.set('record',messageId);
  params.set('data_class', dataLabel==='development_fixture'?'fixture':'recorded');
  if (caseId) params.set('case_id',caseId);
  return params;
}

export function visibleThreadSupplier(caseData, supplier) {
  return caseData.data_label==='development_fixture'||supplier.data_label!=='development_fixture';
}
