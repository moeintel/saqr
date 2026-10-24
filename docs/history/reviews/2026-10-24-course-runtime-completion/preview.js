import {renderSourceSummary} from '../../../web/src/comparisons/table.js?rev=course-runtime-20261024';
import {renderCaseMeasurements} from '../../../web/src/components/usage-analyst.js?rev=course-runtime-20261024';
const response=await fetch('./ui-fixture.json');if(!response.ok)throw new Error('Preview fixture unavailable');
const data=await response.json();document.querySelector('#preview').innerHTML=renderSourceSummary(data.summary)+renderCaseMeasurements(data.measurements);
document.querySelector('.source-summary').open=true;
document.addEventListener('click',event=>{
 const button=event.target.closest('button[data-evidence]');if(!button)return;
 const source=data.summary.sources.find(s=>s.id===button.dataset.evidence);if(!source)return;
 const dialog=document.querySelector('#source');dialog.querySelector('pre').textContent=source.passage;dialog.showModal();
});
