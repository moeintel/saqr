// The sign-in gate accepts credentials only in a transient form and one request.
export function mountAuthGate(root, status, api, {notice = '', onSignedIn = () => location.reload()} = {}) {
  const doc=root.ownerDocument;
  const node=(tag,text,className)=>{const el=doc.createElement(tag);if(text)el.textContent=text;if(className)el.className=className;return el;};
  const main=node('main',null,'auth-gate');main.dataset.mode=status.login_kind||status.mode||'oidc';
  const panel=node('section');main.append(panel);
  const local=main.dataset.mode==='local';
  panel.append(node('span','SAQR ACCESS','eyebrow'),node('h1',local?(status.ready?'Sign in to Saqr':'Local account setup is required'):(status.ready?'Sign in to continue.':'Identity configuration is required.')));
  const message=node('p',notice||(!status.ready?status.reason||'Create your local account from the private terminal.':''));
  message.setAttribute('role','status');panel.append(message);
  if(status.ready && main.dataset.mode==='local') {
    const form=node('form');form.autocomplete='on';
    const label=node('label','Username');const username=node('input');username.name='username';username.type='text';username.autocomplete='username';username.required=true;username.minLength=3;username.maxLength=32;username.autocapitalize='none';username.spellcheck=false;label.append(username);
    const passwordLabel=node('label','Password');const password=node('input');password.name='password';password.type='password';password.autocomplete='current-password';password.required=true;password.maxLength=256;passwordLabel.append(password);
    const show=node('button','Show password','auth-show');show.type='button';show.setAttribute('aria-pressed','false');show.addEventListener('click',()=>{const visible=password.type==='password';password.type=visible?'text':'password';show.textContent=visible?'Hide password':'Show password';show.setAttribute('aria-pressed',String(visible));});
    const submit=node('button','Sign in','button button-primary');submit.type='submit';
    form.append(label,passwordLabel,show,submit);panel.append(form);
    form.addEventListener('submit',async event=>{
      event.preventDefault();if(submit.disabled)return;
      submit.disabled=true;message.textContent='Signing in…';
      try {const context=await api.localLoginContext();await api.localLogin({username:username.value,password:password.value},context.csrf_token);password.value='';onSignedIn();}
      catch(error){password.value='';password.type='password';show.textContent='Show password';show.setAttribute('aria-pressed','false');message.textContent=error.message||'Sign-in failed. Please try again.';password.focus();}
      finally{submit.disabled=false;}
    });
    const help=node('p','Password recovery is available from the terminal on this computer.','auth-help');panel.append(help);
    queueMicrotask(()=>username.focus());
  } else if(status.login_url) {
    const url=new URL(status.login_url,location.origin);
    if(url.origin===location.origin && ['http:','https:'].includes(url.protocol)) {const a=node('a','Sign in','button button-primary');a.href=url.pathname+'?return_to='+encodeURIComponent(location.pathname+location.search);panel.append(a);}
  } else if(main.dataset.mode==='local') {
    panel.append(node('p','Use saqr-account init in your private local terminal. No email is required.','auth-help'));
  }
  root.replaceChildren(main);root.setAttribute('aria-busy','false');
  return main;
}

// Hide old private data immediately; a failed server logout remains visible.
export async function signOut(root, api, {clear = () => {}, navigate = () => location.assign('/?view=desk')} = {}) {
  clear();
  const doc=root.ownerDocument, main=doc.createElement('main'), panel=doc.createElement('section');
  main.className='auth-gate';main.dataset.mode='local';main.append(panel);
  const message=doc.createElement('p');message.setAttribute('role','status');panel.append(message);
  const retry=doc.createElement('button');retry.type='button';retry.textContent='Retry sign-out';panel.append(retry);
  root.replaceChildren(main);
  async function attempt() {
    retry.disabled=true;message.textContent='Signing out…';
    try {await api.logout();navigate();}
    catch {message.textContent='Sign-out could not be confirmed. Your workspace is hidden. Retry sign-out.';retry.disabled=false;retry.focus();}
  }
  retry.addEventListener('click',attempt);
  await attempt();
}

// Dialogs live outside #app and may contain private drafts or source passages.
export function removePrivateOverlays(doc) {
  for(const dialog of doc.querySelectorAll('dialog'))dialog.remove();
  doc.getElementById('toast')?.remove();
}
