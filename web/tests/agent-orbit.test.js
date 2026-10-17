import test from 'node:test';
import assert from 'node:assert/strict';
import {orbitGeometry,renderAgentOrbit} from '../src/agents/orbit.js';
import {agentPortfolio,renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentBadge,badgeMetrics,badgeWork} from '../src/agents/badges.js';

test('both approved placements fit the board and retain specialist order',()=>{
 for(const layout of ['compact','original']){
  const g=orbitGeometry(layout);assert.equal(g.nodes.length,5);
  assert.ok(g.nodes.every(n=>n.x>=0&&n.x+n.w<=968&&n.y>=0&&n.y+n.h<=g.height));
  assert.deepEqual(g.nodes.map(n=>n.i),[0,1,2,3,4]);
 }
 assert.ok(orbitGeometry('compact').height<orbitGeometry('original').height);
});
test('shorter badge placements keep the specialists and central hub separate',()=>{
 const overlaps=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h;
 for(const layout of ['compact','original']){
  const {nodes,centerY,hubSize}=orbitGeometry(layout);
  const hub={x:(968-hubSize)/2,y:centerY-hubSize/2,w:hubSize,h:hubSize};
  for(const [i,node]of nodes.entries()){
   assert.ok(!overlaps(node,hub),`${layout}: specialist ${i+1} clears the hub`);
   for(const other of nodes.slice(i+1))assert.ok(!overlaps(node,other),`${layout}: specialist badges remain separate`);
  }
 }
});
test('both connected-seal options share one live badge set and one connection per specialist',()=>{
 const agents=agentPortfolio([]),badges=agents.map(a=>renderAgentBadge(a));
 const html=renderAgentOrbit(badges);
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,5);
 for(const control of ['badge-launch','badge-metrics','badge-work','badge-autonomy','avatar-edit-icon'])assert.equal((html.match(new RegExp(`class="${control}"`,'g'))||[]).length,5);
 assert.doesNotMatch(html,/<ellipse|orbit-spoke|orbit-track/);
 assert.equal((html.match(/class="connection"/g)||[]).length,10);
 for(let role=1;role<=5;role++)assert.equal((html.match(new RegExp(`class="orbit-route" data-role="${role}"`,'g'))||[]).length,2);
 assert.equal((html.match(/class="hub-seal"/g)||[]).length,2);
});
test('approved badge order keeps steps, original role captions and actionable saved figures',()=>{
 const steps=['Define','Explore','Qualify','Engage','Decide'];
 for(const [index,agent] of agentPortfolio([]).entries()){
  const html=renderAgentBadge(agent),work=badgeWork(agent);
  assert.match(html,new RegExp(`>${steps[index]}</h2>`));
  const caption=html.match(/class="badge-caption">([\s\S]*?)<\/p>/)?.[1].replace(/<[^>]+>/g,'');
  assert.equal(caption,agent.name.replace('&','&amp;'));
  assert.ok(html.indexOf('class="badge-metrics"')<html.indexOf('class="badge-caption"'));
  assert.ok(html.indexOf('class="avatar-edit-icon"')<html.indexOf('class="badge-tools"'));
  assert.equal((html.match(/data-desk-agent=/g)||[]).length,1);
  assert.doesNotMatch(html,/↗|autonomy-caption/);
  assert.match(html,new RegExp(`data-work-state="${work.label}"`));
  assert.deepEqual(badgeMetrics(agent.stage,null).map(m=>m.value),[0,0]);
 }
});


test('the Orbit panel contains both layout buttons without duplicating badges',()=>{
 const html=renderSourcingDesk([]),start=html.indexOf('<div class="agent-orbit-viewport"'),header=html.slice(start,html.indexOf('<div class="agent-orbit"',start));
 assert.ok(start>=0);
 assert.doesNotMatch(html.slice(html.indexOf('<section class="command-specialists"'),start),/data-agent-orbit-choice=/);
 assert.equal((header.match(/data-agent-orbit-choice=/g)||[]).length,2);
 assert.match(header,/role="group" aria-label="Agent Orbit layout"/);
 assert.match(header,/data-agent-orbit-choice="compact"[^>]*>Compact Orbit<\/button>/);
 assert.match(header,/data-agent-orbit-choice="original"[^>]*>Original Orbit<\/button>/);
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,5);
});


test('both placements read Define, Explore, Engage above Qualify, Decide',()=>{
 for(const layout of ['compact','original']){
  const {nodes}=orbitGeometry(layout),top=[nodes[0],nodes[1],nodes[3]],bottom=[nodes[2],nodes[4]];
  assert.ok(top.every(n=>n.y===top[0].y));
  assert.ok(bottom.every(n=>n.y===bottom[0].y&&n.y>top[0].y+top[0].h));
  assert.ok(top[0].x<top[1].x&&top[1].x<top[2].x);
  assert.ok(bottom[0].x<bottom[1].x);
 }
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 const keyboardOrder=[...html.matchAll(/class="staff-badge(?: is-working)?"[^>]*data-agent-stage="([^"]+)"/g)].map(m=>m[1]);
 assert.deepEqual(keyboardOrder,['brief','research','outreach','qualification','comparison']);
});
