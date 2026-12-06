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

test('reader disagreements are explicit source context, escaped and never extra financial values',()=>{
 const doc={filename:'scan.pdf',pages:[{page:2,reading:{method:'local_ocr',alternate_readings:[{primary_text:['GBP 250.00'],alternate_text:'<script>GBP 750</script>'}]}}]};
 const html=renderDocumentSource(doc);
 assert.match(html,/Reader disagreements.*\(1\)/);assert.match(html,/not extra prices or accepted supplier terms/);
 assert.match(html,/Page 2/);assert.match(html,/main reading: <q>GBP 250.00/);
 assert.match(html,/&lt;script&gt;GBP 750&lt;\/script&gt;/);assert.doesNotMatch(html,/<script>/);
});
test('legacy and malformed alternative metadata do not invent disagreements',()=>{
 assert.doesNotMatch(renderDocumentSource({pages:[{reading:{alternate_readings:{}}}]}),/Reader disagreements/);
});

test('mixed pages disclose unread images and keep the chosen native layer separate',()=>{
 const doc={filename:'mixed.pdf',original_url:'/api/cases/case_a/documents/document_b/original',extracted_text:'Image reading: 1500 mm',pages:[
  {page:1,reading:{method:'native_pdf',image_text:'not_read',original_review_required:true}},
  {page:2,reading:{method:'local_ocr',selection:'explicit_page',native_text_layer:{text:'Native <layer> GBP 100'}}}
 ]};
 const html=renderDocumentSource(doc);
 assert.match(html,/images whose text has not been read/);
 assert.match(html,/Download retained original file/);
 assert.match(html,/Native text from selected pages · comparison only/);
 assert.match(html,/not a second price list/);
 assert.match(html,/Native &lt;layer&gt; GBP 100/);
 assert.doesNotMatch(html,/<details|<script|Native <layer>/);
});

test('original download links stay inside the native case document boundary',()=>{
 for(const original_url of ['javascript:alert(1)','https://outside.example/original','/private/case.db']){
  assert.doesNotMatch(renderDocumentSource({original_url,pages:[]}),/Download retained original/);
 }
});
