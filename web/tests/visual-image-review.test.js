import test from 'node:test';
import assert from 'node:assert/strict';
import {renderVisualReview} from '../src/agents/workspace.js';

const source={document_id:'document_fixture',page:2};
const analysis=(changes={})=>({body:{visual_review:{status:'automatically_checked_advisory',notice:'Review the complete original.',images:[source],readings:[{source,readability:'partial',observations:[{kind:'prerequisite',observation:'Access clearance is conditional; responsibility is not stated.',visible_text:'Clearance required if the larger unit is selected.'}]}],...changes}}});

test('visual readings preserve the complete conditional wording and explicit authority limits',()=>{
  const html=renderVisualReview(analysis());
  assert.ok(html.includes('Clearance required if the larger unit is selected.'));
  assert.ok(html.includes('AI reading of visible text · check the original'));
  assert.ok(html.includes('Item association and responsibility remain unverified.'));
  assert.ok(html.includes('<strong>HOLD:</strong>'));
  assert.ok(html.includes('Original page 2 · partial'));
  assert.ok(html.includes('data-document="document_fixture"'));
});

test('fallback never presents an image interpretation or a missing supplier term',()=>{
  const html=renderVisualReview(analysis({status:'not_read',readings:[]}));
  assert.ok(html.includes('Images not interpreted · fallback selected'));
  assert.ok(html.includes('No image meaning was assessed.'));
  assert.ok(html.includes('Missing machine text does not establish a missing supplier term.'));
  assert.ok(!html.includes('AI interpretation:</strong>'));
});

test('image-model prose and references are escaped without creating markup or prices',()=>{
  const html=renderVisualReview(analysis({notice:'<script>alert(1)</script>',readings:[{source:{page:1,document_id:'" onclick="bad'},readability:'partial',observations:[{kind:'drawing',observation:'<img src=x onerror=bad>',visible_text:'<b>100</b>'}]}]}));
  assert.ok(!html.includes('<script>')&&!html.includes('<img')&&!html.includes('<b>100</b>'));
  assert.ok(html.includes('&lt;b&gt;100&lt;/b&gt;'));
  assert.ok(html.includes('not exact')||html.includes('not independent'));
  assert.ok(!html.includes('data-offer-field'));
});

test('legacy text-only reviews do not acquire a visual assessment',()=>{
  assert.equal(renderVisualReview({body:{offer:{lines:[]}}}),'');
});
