import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

// Minimal standard DOM movement semantics, including text nodes. The production
// chapter function is executed unchanged; the fixture verifies its text invariant.
class Node {
  constructor(tag=null,text=''){this.tagName=tag;this.nodeType=tag?1:3;this.data=text;this.childNodes=[];this.parentNode=null;this.attributes={};}
  get children(){return this.childNodes.filter(n=>n.nodeType===1);}
  get textContent(){return this.nodeType===3?this.data:this.childNodes.map(n=>n.textContent).join('');}
  setAttribute(k,v){this.attributes[k]=v;}
  matches(selector){return selector==='h2[data-proposal-level="2"]'&&this.tagName==='h2'&&this.attributes['data-proposal-level']==='2';}
  detach(node){if(node.parentNode){const old=node.parentNode;old.childNodes.splice(old.childNodes.indexOf(node),1);node.parentNode=null;}}
  append(node){this.detach(node);this.childNodes.push(node);node.parentNode=this;}
  insertBefore(node,reference){this.detach(node);const at=this.childNodes.indexOf(reference);assert.ok(at>=0);this.childNodes.splice(at,0,node);node.parentNode=this;}
}
const element=(tag,text)=>{const n=new Node(tag);if(text)n.append(new Node(null,text));return n;};
function chapterFunction(){
  const source=readFileSync(new URL('../src/ai-project/project-body.js',import.meta.url),'utf8');
  const hook='  const illustration=(asset,alt)=>{';assert.ok(source.includes(hook));
  const context=vm.createContext({window:{MAAI_PROJECT_WORKSPACE:{mount(){},render(){return '';}}},document:{createElement:tag=>new Node(tag)}});
  vm.runInContext(source.replace(hook,'  window.testChapterWrapper=chapters;\n'+hook),context);
  return context.window.testChapterWrapper;
}

test('desktop chapter wrapping preserves every whitespace and content node in order',()=>{
  const doc=element('article');
  const first=element('h2','1. Product overview');first.id='one';first.setAttribute('data-proposal-level','2');
  const second=element('h2','2. Buyer evidence');second.id='two';second.setAttribute('data-proposal-level','2');
  const picture=element('figure');picture.append(element('img'));
  const nodes=[new Node(null,'\n'),first,new Node(null,'\n'),element('p','First paragraph.'),new Node(null,'\n\n'),element('h3','Subheading'),new Node(null,'\n'),picture,new Node(null,'\n'),second,new Node(null,'\n'),element('p','Another paragraph.'),new Node(null,'\n')];
  nodes.forEach(n=>doc.append(n));const before=doc.textContent;
  chapterFunction()(doc);
  assert.equal(doc.textContent,before,'whitespace must stay between headings, paragraphs and tables');
  const chapters=doc.children.filter(n=>n.tagName==='section');assert.equal(chapters.length,2);
  assert.equal(chapters[0].attributes['aria-labelledby'],'one');assert.equal(chapters[1].attributes['aria-labelledby'],'two');
  assert.equal(picture.parentNode,chapters[0],'existing asset nodes are moved, never regenerated');
  for(const node of nodes)assert.ok(node.parentNode===doc||chapters.includes(node.parentNode),'no source node is discarded');
});
