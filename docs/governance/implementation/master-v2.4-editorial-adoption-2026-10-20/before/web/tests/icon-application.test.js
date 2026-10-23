import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {mountFamilyIconSlots,bindFamilyIconClicks} from '../src/icon-library/application.js';
import {AGENTS,renderAgentSavedCases} from '../src/agents/workspace.js';
import {renderAgentBadge} from '../src/agents/badges.js';
import {renderAgentSetup,renderAgentMethod} from '../src/agents/conversation.js';
import {renderSheetNavigation} from '../src/agents/working-sheet.js';

test('both outer sidebars name the same generated drawing without changing navigation labels',()=>{
 for(const project of [false,true]) {
  const html=renderWorkspaceNavigation({project});
  const names=[...html.matchAll(/data-saqr-icon="([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(names,['command','cases','suppliers','quotations','evidence','settings','working','method','sources']);
  assert.match(html,/aria-label="Command"/);assert.match(html,/aria-label="Settings"/);
 }
 const slots=['command','cases','suppliers'].map(name=>({dataset:{saqrIcon:name},innerHTML:''}));
 mountFamilyIconSlots({querySelectorAll:()=>slots});
 for(const slot of slots)assert.match(slot.innerHTML,new RegExp(`data-family-icon="${slot.dataset.saqrIcon}"`));
});

test('all five badges, setup sections and workspace sections use fresh IDs for each drawing',()=>{
 const data={status:'active',mandate:{allowed_actions:[]}};
 const html=AGENTS.map(agent=>[
  renderAgentBadge({...agent,assignments:[],current:null}),
  renderAgentSetup(data,agent.stage,{model_configured:true,search:{configured:true}}),
  renderAgentMethod(agent.stage),renderSheetNavigation(agent.stage)
 ].join('')).join('');
 const ids=[...html.matchAll(/filter id="([^"]+)"/g)].map(m=>m[1]);
 assert.ok(ids.length>100);assert.equal(new Set(ids).size,ids.length,'Repeated plugs and setup drawings cannot share color-filter IDs');
 for(const name of ['connections','method','settings','sources','saved','locked'])assert.match(html,new RegExp(`data-family-icon="${name}"`));
 for(const drawing of ['write','scan','verify','letter','balance'])assert.match(html,new RegExp(`data-drawing="${drawing}"`));
 const allIds=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]).filter(id=>id.startsWith('saqr-family-')||id.startsWith('orbit-lens-'));assert.equal(new Set(allIds).size,allIds.length);
 assert.equal((html.match(/class="autonomy-dots"/g)||[]).length,5);
 assert.equal((html.match(/class="avatar-edit-icon"/g)||[]).length,5);
 assert.doesNotMatch(html,/\/assets\/work-icons/);
});

test('conversation choices preserve the saved case action and escaped title with a message symbol',()=>{
 const html=renderAgentSavedCases([{id:'saved',title:'Photos <review>',status:'active',jurisdiction:'Dubai',updated_at:'2026-10-11',conversation_activity:{brief:{status:'completed',updated_at:'2026-10-11'}}}],'brief');
 assert.match(html,/data-case="saved" data-view="agent-brief"/);
 assert.match(html,/data-family-icon="messages"/);assert.match(html,/Photos &lt;review&gt;/);
});

test('click gestures run in capture without delaying the native action; disabled, quiet and Orbit plug controls remain still',()=>{
 const calls=[], handlers={};
 const root={documentElement:{dataset:{},classList:{contains:()=>false}},addEventListener(name,handler,options){handlers[name]=handler;assert.equal(options.capture,true);},removeEventListener(name){delete handlers[name];}};
 const accent={style:{},animate:()=>{throw new Error('Unexpected accent motion');}};
 let orbitPlug=false;
 const svg={closest:()=>orbitPlug?{}:null,dataset:{familyIcon:'connections'},style:{},querySelector:()=>accent,animate(frames,options){calls.push(options);return {playState:'running',effect:{getTiming:()=>options},finished:new Promise(()=>{}),cancel(){calls.push('cancel');}};}};
 const control={matches:selector=>selector.includes(':disabled')?false:false,querySelectorAll:()=>[svg]};
 const event={target:{closest:()=>control},preventDefault(){throw new Error('Action cancelled');},stopPropagation(){throw new Error('Action interrupted');}};
 const previous=globalThis.window;
 globalThis.window={matchMedia:()=>({matches:false})};
 try {
  const dispose=bindFamilyIconClicks(root);
  handlers.click(event);assert.equal(calls.length,1);assert.equal(svg.dataset.motionState,'running');
  orbitPlug=true;handlers.click(event);assert.equal(calls.length,1,'Orbit plugs keep their native action without a click gesture');
  orbitPlug=false;root.documentElement.dataset.projectMotion='quiet';handlers.click(event);
  assert.equal(calls.length,2);assert.equal(calls[1],'cancel');assert.equal(svg.dataset.motionState,'quiet');
  control.matches=selector=>selector.includes(':disabled');handlers.click(event);assert.equal(calls.length,2);
  dispose();assert.equal(handlers.click,undefined);
 } finally {globalThis.window=previous;}
});
