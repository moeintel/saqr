import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearch} from '../src/agents/research.js';
import {renderSharedRequirementReview} from '../src/cases/brief-chat.js';
import {renderGoalWorkspace} from '../src/cases/goal-first.js';

test('a long research request is visible in full and never silently becomes an oversized instruction',()=>{
 const text='A'.repeat(4001)+' end';
 const data={id:'case',description:text,category:'',jurisdiction:'',status:'active',requirements:{requirements:[]},suppliers:[],activity:[],research:null,goal_first:{}};
 const html=renderResearch(data,{});
 assert.ok(html.includes(text));
 assert.match(html,/full request is saved above/);
 assert.match(html,/name="goal" required minlength="10" maxlength="4000" rows="2"><\/textarea>/);
});

test('specialist requirement review uses the same version-bound confirmation without delegation',()=>{
 const data={id:'case',status:'active',active_requirement_version:1,requirements:{requirements:[]},goal_first:{draft_version:2,control_state:'active',confirmed_requirement_version:null,permissions:{can_control:true},facts:[{id:'fact-1',key:'quantity',label:'Quantity',role:'supplier_requirement',state:'proposed',value:2,requirement:{key:'quantity',label:'Quantity',value:2,mandatory:true,operator:'equals'}}]}};
 const html=renderSharedRequirementReview(data);
 assert.match(html,/Confirming them does not delegate work/);
 assert.match(html,/id="goal-confirm-form" data-draft-version="2" data-native-version="1"/);
 assert.match(html,/name="fact" value="fact-1"/);
 assert.doesNotMatch(html,/data-case-mode="delegation"/);
 data.documents=[{id:'document-1'}];
 assert.match(renderSharedRequirementReview(data),/Document coverage has not been verified/);
});

test('a working brief with a document does not claim its coverage is verified',()=>{
 const data={id:'case',status:'active',requirements:{requirements:[]},documents:[{id:'doc',filename:'source.txt',extraction_status:'extracted'}],
  suppliers:[],quotations:[],evidence:[],activity:[],agent_conversations:[],mandate:{allowed_actions:[],operating_budget:'0'},completion:{},
  goal_first:{original_goal:'Buy 2 units',draft_version:2,input_version:1,confirmed_requirement_version:null,authority_state:'unconfigured',control_state:'active',input_state:'ready',
   facts:[{id:'f',key:'qty',label:'Quantity',role:'buyer_fact',state:'proposed',value:2,sources:[]}],questions:[],preparations:[],statements:[]}};
 assert.match(renderGoalWorkspace(data),/Document coverage has not been verified/);
});

test('the specialist review editor dispatches exact confirmation without delegation',async t=>{
 const oldDoc=globalThis.document,oldFormData=globalThis.FormData;
 const handlers={};
 globalThis.document={createElement:()=>({setAttribute(){},addEventListener(type,fn){handlers[type]=fn;}})};
 globalThis.FormData=class {constructor(){} *[Symbol.iterator](){yield ['fact','fact-1'];yield ['note','Buyer reviewed'];} getAll(name){return name==='fact'?['fact-1']:[];}get(name){return name==='note'?'Buyer reviewed':null;}};
 t.after(()=>{globalThis.document=oldDoc;globalThis.FormData=oldFormData;});
 const {bindGoalFirst}=await import('../src/cases/goal-first.js');
 const calls=[],data={id:'case',active_requirement_version:1,goal_first:{draft_version:2,input_version:1,confirmed_requirement_version:null}};
 const api={proposeGoalConfirmation:async(id,payload)=>{calls.push(['propose',id,payload]);return {decision_id:'decision-1',decision_version:1};},confirmGoal:async(id,payload)=>calls.push(['confirm',id,payload])};
 bindGoalFirst({api,getCase:()=>data,run:async(_button,_form,fn)=>fn(),refresh:async()=>{},notice:()=>{},isBusy:()=>false,setBusy:()=>{},onClean:()=>{}});
 const form={id:'goal-confirm-form',dataset:{draftVersion:'2',nativeVersion:'1',confirmedVersion:''}};
 await handlers.submit({target:form,submitter:{},stopPropagation(){},preventDefault(){}});
 assert.deepEqual(calls.map(x=>x[0]),['propose','confirm']);
 assert.deepEqual(calls[0][2].selected_fact_ids,['fact-1']);
 assert.equal(calls[1][2].decision_id,'decision-1');
});
