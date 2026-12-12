import {validateHandoffStatus} from './handoff-view.js';

export const proposalStatusStyles=`.proposal-reading-state{box-sizing:border-box;display:grid;grid-template-columns:1.15fr 1fr;gap:24px;margin:0 0 28px;padding:18px 0;border-block:1px solid #d6d8d5;color:#2b2d2f;font:13px/1.6 system-ui,sans-serif}.proposal-reading-state h2{font:650 17px/1.35 system-ui,sans-serif;color:#173b57;margin:5px 0 9px}.proposal-reading-state p{margin:8px 0}.proposal-reading-state .proposal-state-label{font:10px/1.5 ui-monospace,monospace;letter-spacing:.06em;color:#6d6b67}.proposal-reading-state nav{display:flex;flex-wrap:wrap;gap:9px 16px;margin-top:11px;font-size:12px}.proposal-reading-state a{color:#742d3e;text-underline-offset:3px}.proposal-reading-state a:focus-visible{outline:2px solid #742d3e;outline-offset:3px}.proposal-state-error{grid-column:1/-1;padding:12px 14px;border-left:2px solid #89651f;background:#fbf9f4}`;

export function proposalStatusContent(owner,published,origin) {
  const value=validateHandoffStatus(published),node=(tag,text,className)=>{const el=owner.createElement(tag);if(text!==undefined)el.textContent=text;if(className)el.className=className;return el;};
  const left=node('section'),right=node('section');
  left.append(node('p','READING GUIDE','proposal-state-label'),node('h2','Architecture, implementation and evidence'),
    node('p','Read the proposal for the sourcing system and the two academic studies. Refactor Journey links the complete recorded implementation history.'));
  right.append(node('p','PUBLISHED CHECKLIST · '+value.date_label,'proposal-state-label'),node('h2',value.done.length+' Done / '+value.remaining.length+' Remaining'),
    node('p',value.presentation?.intro||value.quality_boundary));
  const links=node('nav');links.setAttribute('aria-label','Proposal evidence and history');
  for(const [label,path]of [['Full master checklist','/src/ai-project/index.html#view=projects&project=software-review&topic=handoff-checklist'],['Refactor Journey','/src/ai-project/index.html#view=projects&project=software-review&topic=journey']]){const a=node('a',label);a.href=new URL(path,origin).href;links.append(a);}right.append(links);
  return [left,right];
}

export function createProposalStatus(owner,origin) {
  const win=owner.defaultView,element=owner.createElement('aside');element.className='proposal-reading-state';element.setAttribute('aria-label','Reading guide and current published checklist');
  let epoch=0,controller=null;
  const message=(text,error=false)=>{const p=owner.createElement('p');p.textContent=text;p.setAttribute('role',error?'alert':'status');if(error)p.className='proposal-state-error';element.replaceChildren(p);};
  async function refresh(){const version=++epoch;controller?.abort();controller=new win.AbortController();message('Loading the current published checklist…');
    try{const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal});if(!response.ok)throw new Error();const value=validateHandoffStatus(await response.json());if(version!==epoch||controller.signal.aborted)return;element.replaceChildren(...proposalStatusContent(owner,value,origin));}
    catch{if(version===epoch&&!controller.signal.aborted)message('Current status is unavailable. Previous counts are withheld; open Professor Handoff to refresh the published checklist.',true);}}
  return {element,refresh,cancel(){++epoch;controller?.abort();message('Open this document to load its current published checklist.');}};
}

export function mountStandaloneProposalStatus(host) {
  if(!host)return;
  const view=createProposalStatus(host.ownerDocument,host.ownerDocument.defaultView.location.origin),style=host.ownerDocument.createElement('style');style.textContent=proposalStatusStyles;host.replaceChildren(style,view.element);view.refresh();
  host.ownerDocument.defaultView.addEventListener('pagehide',()=>view.cancel(),{once:true});
}
