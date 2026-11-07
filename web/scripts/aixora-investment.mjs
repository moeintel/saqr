import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {editions,coreMap} from '../../docs/design/aixora-five-editions-2026-11-07/content.js';
import {portraitInventory} from '../../docs/design/aixora-five-editions-2026-11-07/portrait.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';

const sha=value=>createHash('sha256').update(value).digest('hex');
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
  const note={name:edition.name,sourceSha256:aixoraDocument.sourceSha256,approvedReview:'dac40310',approvedHeadlineRevision:'docs/design/aixora-headline-2026-11-07/APPROVAL.json',selectedOption:3,
    contentSha256:sha(JSON.stringify(edition.pages)),styleSources:{'design.css':sha(base),'portrait.css':sha(portrait)},
    pages:edition.pages,coverage:coreMap,architecture:portraitInventory};
  const js='// Approved option 3 with the approved headline revision. Regenerate with web/scripts/aixora-investment.mjs.\nexport const aixoraInvestment = '+JSON.stringify(note,null,2)+';\n';
  for(const [name,value] of [['investment-note.js',js],['investment-note.css',css]]){
    const output=new URL('../src/ai-project/assets/aixora/'+name,import.meta.url);
    if(check){if(await readFile(output,'utf8')!==value)throw new Error('AIXORA Investment Memorandum differs from selected review: '+name);}
    else await writeFile(output,value);
  }
  return note;
}
if(process.argv[1]===fileURLToPath(import.meta.url))await buildAixoraInvestment({check:process.argv.includes('--check')});
