import {renderAgentBadge} from '/src/agents/badges.js';
import {SOURCING_AGENTS} from '/src/cases/desk.js';
import {applyWorkspaceAppearance} from '/src/components/workspace-appearance.js';
const preferences={agent_personas:{brief:'gen-1',research:'gen-7',qualification:'gen-8',outreach:'gen-6',comparison:'gen-9'}};
const statuses={'Working':'running','Needs you':'needs_buyer','Waiting':'waiting','Saved':'complete','Stopped':'stopped','Queued':'queued'};
function render(){
 const choice=Object.fromEntries([...document.querySelectorAll('select')].map(n=>[n.id,n.value]));
 applyWorkspaceAppearance(choice,document.documentElement);
 document.querySelector('.staff-grid').innerHTML=SOURCING_AGENTS.map((a,i)=>{
  const selected=choice.state==='Mixed'?['Needs you','Working','Saved','Waiting','Stopped'][i]:choice.state;
  const item={id:'synthetic-'+a.stage,title:'Synthetic case',data_label:'development_fixture',status:selected==='Stopped'?'stopped':'active',updated_at:'2026-10-10T12:00:00Z',active_authority_version:1,mandate:{allowed_actions:['draft_rfq','compare_offers']},execution:{case_processing:true,confirmed_executing_role:a.name},requirements:{requirements:[{},{}]},questions:[],supplier_count:3,research:{is_stale:false,actions:[{kind:'read',status:'completed',result:{sources:[{url:'https://example.test/evidence'}]}}]},qualifications:[{supplier_id:'s1',is_stale:false,gates:[{status:'pass'}]}],conditions:[],messages:[{direction:'outbound',status:'draft'}],quotations:[{supplier_id:'s1'}]};
  const step={status:statuses[selected],detail:['Confirm the event location.','Reading supplier service pages.','Current evidence saved.','Waiting for supplier reply.','The buyer stopped this case.'][i],updated_at:item.updated_at};
  const current={item,step};
  return renderAgentBadge({...a,current:selected==='Ready'?null:current,assignments:selected==='Ready'?[]:[current]},{preferences,record:item,health:{model_configured:true,search:{configured:true},mailbox:'sandbox'},unavailable:selected==='Unavailable'});
 }).join('');
}
document.addEventListener('change',render);render();
