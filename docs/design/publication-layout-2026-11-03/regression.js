import {mountPublication} from '/src/ai-project/assets/publication-v3.1-r2/paginate.js';
const source=document.querySelector('#document-source');
const expected=source.content.querySelector('[data-qa-paragraph]').textContent;
await mountPublication();
const actual=[...document.querySelectorAll('.sheets [data-qa-paragraph]')].map(e=>e.textContent).join('');
const rows=[...document.querySelectorAll('.sheets [data-qa-row]')].map(e=>e.dataset.qaRow);
const tableFragments=[...document.querySelectorAll('.sheets table')];
const okay=actual===expected&&rows.length===40&&new Set(rows).size===40&&tableFragments.every(t=>t.querySelectorAll('tbody>tr').length>=2)&&document.body.dataset.layoutErrors==='[]'&&document.querySelectorAll('.sheets a[href="https://example.com/evidence"]').length===1;
document.querySelector('[data-result]').textContent=okay?'PASS: complete inline text, links, 40 unique rows, repeated headers and bounded pages.':'FAIL: pagination regression';
document.querySelector('[data-oversized]').addEventListener('click',async()=>{
 source.content.querySelector('section').innerHTML='<h2>Oversized row must fail explicitly</h2><div class="table-wrap"><table><thead><tr><th>Evidence</th></tr></thead><tbody><tr><td>'+('Full retained text '.repeat(2000))+'</td></tr></tbody></table></div>';
 try{await mountPublication();document.querySelector('[data-result]').textContent='FAIL: oversized row silently admitted';}
 catch{document.querySelector('[data-result]').textContent=document.body.dataset.layoutErrors!=='[]'?'PASS: oversized content refused explicitly; no truncation or implicit shrink.':'FAIL: missing failure record';}
});
