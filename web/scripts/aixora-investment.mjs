import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {editions,coreMap} from '../../docs/design/aixora-five-editions-2026-11-07/content.js';
import {portraitInventory} from '../../docs/design/aixora-five-editions-2026-11-07/portrait.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';

const sha=value=>createHash('sha256').update(value).digest('hex');
// Revise the submission projection while retaining the original manuscript and design edition.
function reviseSubmissionPages(pages){
  return pages.map((page,index)=>{
    let html=page.html;
    if(index===3){
      html=html.replace('Measure the contribution of joint configuration and allocation optimization.',
        'Test joint search against the three controls below.');
      html=html.replace('<div class="boundary">Agentic',
        `<div class="ablation">
          <h3>Isolate joint optimization within C</h3>
          <p>Compare settings-only tuning (fixed GPUs), allocation-only tuning (fixed settings), sequential tuning (settings then GPUs), and joint search. Use a common feasible starting plan and candidate space. Match workload, quality target, host conditions and benchmark GPU-hour budget.</p>
        </div><div class="boundary">Agentic`);
      html=html.replace('Agentic and non-agentic AIXORA use the same underlying optimization methods wherever possible. Workloads, model versions, hardware conditions and measurement methods remain comparable. Repeat where feasible; report uncertainty, failed configurations, optimization overhead and cases with no improvement.',
        'Compare C and D with the same optimizer, workload, model version, host conditions and measurement method. Repeat where feasible. Report uncertainty, failed configurations, optimization overhead and cases with no improvement.');
    }
    if(index===4){
      html=html.replace('PLANNED EXPERIMENTAL ENVIRONMENT','PLANNED ENVIRONMENT · PROVISIONAL BENCHMARKS');
      html=html.replace('Subject to approved access and resource availability. Selected workloads and compatible frameworks; no claim of completed GPU experiments or production-scale operation.',
        `<strong>Fine-tuning</strong> · One language-model job with a fixed dataset, training-token count and held-out loss target.
          <br><strong>Inference</strong> · A fixed request replay with a 95th-percentile latency target.
          <br>Record GPU-hours for both. Model, data, numeric targets and host access are provisional.`);
    }
    if(index===5){
      html=html.replace('<tbody><tr><td>',`<tbody>
        <tr><td><a href="https://www.usenix.org/conference/osdi21/presentation/qiao" target="_blank" rel="noopener">Pollux · OSDI 2021</a></td><td>Jointly tunes training settings and cluster GPU allocation for goodput.</td><td>Can joint recommendations help across training and inference on shared GPUs?</td></tr>
        <tr><td>`);
      html=html.replace('AIXORA builds above existing execution tools. Its advantage remains to be demonstrated; an agent wrapper is not evidence of a new optimization capability.',
        'AIXORA tests whether a recommendation layer can improve training and inference decisions on shared GPUs using existing tools, and whether agents add value over the same optimizer.');
      html=html.replace('</li></ol></div></section>',`</li></ol>
        <ol start="7"><li>Qiao et al., <a href="https://www.usenix.org/conference/osdi21/presentation/qiao" target="_blank" rel="noopener">Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning</a>, OSDI 2021.</li></ol></div></section>`);
    }
    return html===page.html?page:{...page,html};
  });
}
export async function buildAixoraInvestment({check=false}={}){
  const edition=editions.investment;
  const review=new URL('../../docs/design/aixora-five-editions-2026-11-07/',import.meta.url);
  const base=await readFile(new URL('design.css',review),'utf8');
  const portrait=await readFile(new URL('portrait.css',review),'utf8');
  // Same selected paper rules, scoped to the native shadow reader. Fonts are
  // declared globally under unique aliases; the header and Fall fonts are exact.
  let css=base+'\n'+portrait;
  css=css.replace(/@font-face\{[^}]*\}/g,'')
    .replaceAll(':root',':host')
    .replace(/body\.([a-z-]+)/g,'.$1')
    .replace(/(?<![\w-])body\b/g,':host')
    .replaceAll('AixoraDisplay','AixoraInvestmentDisplay')
    .replaceAll('AixoraCinzel','AixoraNoteCinzel')
    .replaceAll('AixoraItalic','AixoraEditorialSerif');
  css+='\n/* Native frame adapter; selected interior rules above remain reproducible. */\n';
  css+=':host{display:block;background:transparent}.sheets.aixora-investment{display:flex;flex-direction:column;align-items:center;gap:28px;margin:0;padding:0;font:14px/1.5 var(--sans)}.aixora-investment>.sheet{position:relative;inset:auto;flex:none;transform:none;width:210mm;height:297mm;scroll-margin-top:80px}.aixora-investment .run-head{height:auto}@media screen{.sheets.aixora-investment{zoom:var(--assignment-screen-scale,1)}}\n';
  const pages=reviseSubmissionPages(edition.pages);
  const revisedDetails={
    'example-inference':'TP=1, 2 replicas | TP=2, 1 replica | TP=4, 1 replica. Illustrative candidates, subject to compatibility checks and benchmarking.',
    'study-matching':'Compare C and D with the same optimizer, workload, model version, host conditions and measurement method. Repeat where feasible. Report uncertainty, failed configurations, optimization overhead and cases with no improvement.'
  };
  const architecture=portraitInventory.map(record=>Object.hasOwn(revisedDetails,record.id)
    ?{...record,reviewText:revisedDetails[record.id]}
    :record);
  const note={name:edition.name,sourceSha256:aixoraDocument.sourceSha256,approvedReview:'dac40310',approvedHeadlineRevision:'docs/design/aixora-headline-2026-11-07/APPROVAL.json',selectedOption:3,
    contentSha256:sha(JSON.stringify(pages)),styleSources:{'design.css':sha(base),'portrait.css':sha(portrait)},
    pages,coverage:coreMap,architecture};
  const js='// Approved option 3 with submission revisions. Regenerate with web/scripts/aixora-investment.mjs.\nexport const aixoraInvestment = '+JSON.stringify(note,null,2)+';\n';
  for(const [name,value] of [['investment-note.js',js],['investment-note.css',css]]){
    const output=new URL('../src/ai-project/assets/aixora/'+name,import.meta.url);
    if(check){if(await readFile(output,'utf8')!==value)throw new Error('AIXORA Investment Memorandum differs from selected review: '+name);}
    else await writeFile(output,value);
  }
  return note;
}
if(process.argv[1]===fileURLToPath(import.meta.url))await buildAixoraInvestment({check:process.argv.includes('--check')});
