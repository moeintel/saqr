import test from 'node:test';
import assert from 'node:assert/strict';
import {mountAuthGate,signOut,removePrivateOverlays} from '../src/auth.js';
import {api,setAuthenticationHandler,invalidateAuthentication} from '../src/api.js';

function documentFixture(){
  const all=[];
  const doc={createElement(tag){const node={tag,ownerDocument:doc,dataset:{},children:[],attrs:{},handlers:{},value:'',textContent:'',append(...xs){this.children.push(...xs);},replaceChildren(...xs){this.children=xs;},setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,h){this.handlers[k]=h;},focus(){this.focused=true;}};all.push(node);return node;}};
  const root=doc.createElement('root');return {root,all};
}

test('local auth gate accepts no email and keeps password in a transient form',async()=>{
  const {root,all}=documentFixture();let sent=null;let signed=false;
  mountAuthGate(root,{ready:true,login_kind:'local'},{localLoginContext:async()=>({csrf_token:'once'}),localLogin:async(body,csrf)=>{sent={body,csrf};}},{onSignedIn:()=>{signed=true;}});
  const inputs=all.filter(n=>n.tag==='input');assert.deepEqual(inputs.map(n=>n.name),['username','password']);
  const password=inputs[1],username=inputs[0];assert.equal(password.autocomplete,'current-password');assert.equal(username.autocomplete,'username');
  username.value='moe';password.value='temporary fake passphrase';
  await all.find(n=>n.tag==='form').handlers.submit({preventDefault(){}});
  assert.equal(sent.csrf,'once');assert.equal(sent.body.username,'moe');assert(signed);assert.equal(password.value,'');
  assert.equal(root.attrs['aria-busy'],'false');
});

test('failed login clears password, preserves username and shows actionable error',async()=>{
  const {root,all}=documentFixture();mountAuthGate(root,{ready:true,login_kind:'local'},{localLoginContext:async()=>({csrf_token:'once'}),localLogin:async()=>{throw Error('Incorrect username or password.');}});
  const [username,password]=all.filter(n=>n.tag==='input');username.value='moe';password.value='temporary fake passphrase';
  await all.find(n=>n.tag==='form').handlers.submit({preventDefault(){}});
  assert.equal(password.value,'');assert.equal(username.value,'moe');assert(password.focused);
  assert(all.some(n=>n.attrs.role==='status'&&n.textContent==='Incorrect username or password.'));
});

test('missing setup has no registration or password form',()=>{
  const {root,all}=documentFixture();mountAuthGate(root,{ready:false,login_kind:'local',setup_required:true},{});
  assert(!all.some(n=>n.tag==='form'));assert(all.some(n=>n.textContent.includes('saqr-account init')));
});

test('a login context header is not replaced by an old session CSRF cookie',async()=>{
  const previousFetch=globalThis.fetch,previousDocument=globalThis.document;
  globalThis.document={cookie:'saqr_csrf=old-session-csrf'};
  globalThis.fetch=async(_path,options)=>{assert.equal(options.headers.get('X-CSRF-Token'),'pre-login-token');return {ok:true,status:200,json:async()=>({authenticated:true})};};
  try{await api.localLogin({username:'moe',password:'fake passphrase'},'pre-login-token');}
  finally{globalThis.fetch=previousFetch;globalThis.document=previousDocument;}
});

test('late API data is discarded after authentication changes',async()=>{
  const previousFetch=globalThis.fetch;let release;
  globalThis.fetch=()=>new Promise(resolve=>{release=resolve;});
  try{const pending=api.authStatus();invalidateAuthentication();release({ok:true,status:200,json:async()=>({private:'old response'})});await assert.rejects(pending,e=>e.code==='auth_changed');}
  finally{globalThis.fetch=previousFetch;}
});

test('an expired session invokes the single auth boundary handler',async()=>{
  const previousFetch=globalThis.fetch;let ended=0;setAuthenticationHandler(()=>{ended++;});
  globalThis.fetch=async()=>({ok:false,status:401,json:async()=>({code:'authentication_required',detail:'Session expired'})});
  try{await assert.rejects(api.authStatus(),e=>e.status===401);assert.equal(ended,1);}
  finally{globalThis.fetch=previousFetch;setAuthenticationHandler(()=>{});}
});


test('failed logout hides private data and offers retry without claiming success',async()=>{
  const {root,all}=documentFixture();let attempts=0,cleared=0,navigated=0;
  const logout=async()=>{if(++attempts===1)throw Error('network');};
  await signOut(root,{logout},{clear:()=>cleared++,navigate:()=>navigated++});
  assert.equal(cleared,1);assert.equal(navigated,0);
  assert(all.some(n=>n.textContent.includes('could not be confirmed')));
  const retry=all.find(n=>n.tag==='button');assert.equal(retry.disabled,false);
  await retry.handlers.click();assert.equal(navigated,1);
});


test('logout removes private source dialogs and draft overlays outside the app root',()=>{
  const overlays=[{remove(){this.removed=true;}},{remove(){this.removed=true;}}];
  const toast={remove(){this.removed=true;}};
  removePrivateOverlays({querySelectorAll:selector=>{assert.equal(selector,'dialog');return overlays;},getElementById:id=>id==='toast'?toast:null});
  assert(overlays.every(n=>n.removed));assert(toast.removed);
});
