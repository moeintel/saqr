import {writeFile,readFile,copyFile} from 'node:fs/promises';
import {renderAgentBadge} from '../../../web/src/agents/badges.js';
const roles=[['brief','Sourcing Brief Agent'],['research','Market Research Agent'],['qualification','Qualification Agent'],['outreach','Outreach & Negotiation Agent'],['comparison','Commercial Intelligence Agent']];
const records={
  brief:{status:'stopped',active_authority_version:1,mandate:{allowed_actions:[]},requirements:{requirements:[{id:'saved-requirement'}]},questions:[]},
  research:{active_authority_version:1,mandate:{allowed_actions:[]},supplier_count:0,research:{is_stale:false,actions:[]}},
  comparison:{active_authority_version:1,mandate:{allowed_actions:['compare_offers']},quotations:[{supplier_id:'saved-offer'}],conditions:[{status:'unresolved'}]},
};
const states={brief:'stopped',research:'needs_buyer',comparison:'completed'};
const health={model_configured:true,search:{configured:false},mailbox:'sandbox'};
const templates=roles.map(([stage,name])=>{const item=records[stage]?{id:`preview-${stage}`,...records[stage]}:null;const agent={stage,name,assignments:[],current:item?{item,step:{status:states[stage]}}:null};return renderAgentBadge(agent,{health}).replaceAll(/file:[^"\s]*saqr-icon-family-v1\.png/g,'assets/saqr-icon-family-v1.png');});
await writeFile(new URL('assets/quiet-badge-templates.json',import.meta.url),JSON.stringify(templates,null,2));
const sourceRoot=new URL('../../../web/src/',import.meta.url);
for(const [from,to]of [['assets/fonts/LilitaOne-Regular.ttf','LilitaOne-Regular.ttf'],['assets/fonts/LilitaOne-OFL.txt','LilitaOne-OFL.txt'],['assets/saqr-core-icon.png','saqr-core-icon.png'],['icon-library/art/saqr-icon-family-v1.png','saqr-icon-family-v1.png']])await copyFile(new URL(from,sourceRoot),new URL(`assets/${to}`,import.meta.url));
const css=await readFile(new URL('agents/badges.css',sourceRoot),'utf8');
await writeFile(new URL('assets/quiet-badges.css',import.meta.url),css.replaceAll('/src/assets/fonts/','').replaceAll('/src/assets/',''));
