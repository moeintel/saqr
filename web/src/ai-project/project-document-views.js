import {mountAnlpFinalReport} from './anlp-final-report-view.js';
import {mountSoftwareReview} from '../software-review/view.js';
import {mountProfessorHandoff} from './handoff-view.js';
import {mountRefactorJourney} from './refactor-journey-view.js';
import {projectDocumentHash,projectDocumentSelection} from './project-document-navigation.js?v=20261206-fall-documents';

// Fall documents share the existing lifecycle; no case or model operation.
export function mountProjectDocuments(root,{onNavigate=()=>{},readParams=()=>new URLSearchParams(location.hash.slice(1)),mountReview=mountSoftwareReview,mountHandoff=mountProfessorHandoff,mountJourney=mountRefactorJourney,mountReport=mountAnlpFinalReport}={}) {
  const records={
    'anlp-final-report':{host:root.querySelector('[data-project-anlp-final-report]'),mount:mountReport,value:'report'},
    'software-review':{host:root.querySelector('[data-project-software-review]'),mount:mountReview,value:'overview'},
    'professor-handoff':{host:root.querySelector('[data-project-professor-handoff]'),mount:mountHandoff,value:'status'},
    'refactor-journey':{host:root.querySelector('[data-project-refactor-journey]'),mount:mountJourney,value:'journey'},
  };
  let active='',destroyed=false,epoch=0;
  function valueFor(id) {
    const params=readParams();
    return params.get('project')===id?projectDocumentSelection(id,params):records[id].value;
  }
  async function activate(section) {
    if(destroyed)return;
    const current=++epoch;active=Object.hasOwn(records,section)?section:'';
    for(const [id,record] of Object.entries(records)) {
      record.reader?.setActive(id===active);
      if(id!==active&&record.loading)record.controller.abort();
    }
    const record=records[active];if(!record?.host)return;
    record.value=valueFor(active);
    if(record.reader){record.reader.select(record.value);return;}
    if(record.loading&&!record.controller.signal.aborted)return;
    const id=active,controller=new AbortController();record.controller=controller;
    const owner=record.host.ownerDocument;
    const loading=owner.createElement('p');loading.setAttribute('role','status');loading.textContent='Opening the saved document…';record.host.replaceChildren(loading);
    const pending=Promise.resolve().then(()=>record.mount(record.host,{
      topic:record.value,section:record.value,signal:controller.signal,
      onNavigate:value=>{record.value=value;if(!destroyed&&active===id)onNavigate(projectDocumentHash(id,value));},
    }));
    record.loading=pending;
    try {
      const reader=await pending;
      if(destroyed||controller.signal.aborted||record.loading!==pending){reader.destroy();return;}
      record.reader=reader;
      reader.select(record.value);reader.setActive(active===id);
      if(current===epoch&&active===id)reader.focus();
    } catch(error) {
      if(controller.signal.aborted||destroyed||record.loading!==pending)return;
      const notice=owner.createElement('p');notice.setAttribute('role','alert');notice.textContent=error.message;
      const retry=owner.createElement('button');retry.type='button';retry.textContent='Retry opening document';retry.addEventListener('click',()=>{if(active===id)activate(id);});
      record.host.replaceChildren(notice,retry);
    } finally {if(record.loading===pending)record.loading=null;}
  }
  return {
    activate,
    route(id){return projectDocumentHash(id,valueFor(id));},
    destroy(){destroyed=true;active='';++epoch;for(const record of Object.values(records)){record.controller?.abort();record.reader?.destroy();}},
  };
}
