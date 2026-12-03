import test from 'node:test';
import assert from 'node:assert/strict';
import {api,invalidateAuthentication} from '../src/api.js';

test('retained attachment downloads keep the authentication and money boundaries',async()=>{
  const previousFetch=globalThis.fetch;let release;
  const bytes=new Blob(['complete original attachment']);
  globalThis.fetch=async(path,options)=>{
    assert.match(path,/\/cases\/case%20one\/engage\/supplier\/runs\/run\/mail-sources\/source\/parts\/2\.1$/);
    assert.equal(options.credentials,'same-origin');
    assert.equal(options.headers.get('X-Saqr-Money-Contract'),'decimal-v1');
    assert.equal(options.responseType,undefined);
    return {ok:true,status:200,headers:new Headers({'X-Saqr-Money-Contract':'decimal-v1'}),blob:()=>new Promise(resolve=>{release=()=>resolve(bytes);})};
  };
  try {
    const pending=api.mailAttachment('case one','supplier','run','source','2.1');
    await new Promise(resolve=>setImmediate(resolve));
    invalidateAuthentication();release();
    await assert.rejects(pending,error=>error.code==='auth_changed');
    const current=api.mailAttachment('case one','supplier','run','source','2.1');
    await new Promise(resolve=>setImmediate(resolve));release();
    assert.equal(await (await current).text(),'complete original attachment');
  } finally {globalThis.fetch=previousFetch;}
});
