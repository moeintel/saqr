import test from 'node:test';
import assert from 'node:assert/strict';
import {documentReadingNotice,renderDocumentSource} from '../src/components/source-inspector.js';

test('OCR remains labelled as machine reading and requires original review',()=>{
 const doc={filename:'authored <scan>.pdf',extraction_status:'extracted',extracted_text:'GBP 250',sha256:'example',pages:[{reading:{method:'local_ocr'}}]};
 assert.match(documentReadingNotice(doc),/Review every original page/);
 const html=renderDocumentSource(doc);assert.match(html,/role="status"/);assert.match(html,/confidence is not proof of accuracy/);assert.match(html,/authored &lt;scan&gt;/);
});
test('ordinary text has no invented OCR warning',()=>{
 assert.equal(documentReadingNotice({pages:[{text:'Ordinary source'}]}),'');
 assert.equal(documentReadingNotice({}),'');
});
