// A direct view of the existing shared dispatch control. No local on/off flag.
export function bindWorkspaceAiSwitch({root=document,api,canControl=false,onChanged=()=>{}}) {
  const host=root.getElementById('workspace-ai-control');
  const button=root.getElementById('workspace-ai-toggle');
  const label=root.getElementById('workspace-ai-state');
  const feedback=root.getElementById('workspace-ai-feedback');
  let current=null,busy=false,disposed=false,epoch=0,lastChecked=0;
  host.hidden=!canControl;
  const message=text=>{feedback.textContent=text;feedback.hidden=!text;};
  function paint() {
    if(disposed)return;
    button.disabled=busy;
    button.setAttribute('aria-busy',String(busy));
    if(current) {
      const enabled=current.state==='accepting';
      if(current.execution_blocker && current.execution_blocker.code!=='session_busy') {
        button.setAttribute('role','button');button.removeAttribute('aria-checked');
        button.setAttribute('aria-label',current.execution_blocker.title);
        label.textContent='Blocked';
      } else {
        button.setAttribute('role','switch');
        button.setAttribute('aria-checked',String(enabled));
        button.setAttribute('aria-label','AI work');
        label.textContent=enabled?(current.execution_blocker?'Waiting':'On'):'Off';
      }
    } else {
      button.setAttribute('role','button');button.removeAttribute('aria-checked');
      button.setAttribute('aria-label','Check AI work status');
      label.textContent=busy?'Checking…':'Unavailable';
    }
  }
  function accept(value) {
    if(!['accepting','draining'].includes(value?.state)||!Number.isInteger(value.version)||value.version<1)
      throw new Error('AI work status could not be verified.');
    current=value;
  }
  async function refresh({force=true}={}) {
    if(disposed||!canControl||busy||!force&&Date.now()-lastChecked<15000)return;
    const request=++epoch;busy=true;paint();
    try {
      const value=await api.runtimeControl();
      if(disposed||request!==epoch)return;
      accept(value);message(current.execution_blocker?.detail||'');
    } catch(error) {
      if(disposed||request!==epoch)return;
      current=null;message(error.message);
    } finally {if(!disposed&&request===epoch){lastChecked=Date.now();busy=false;paint();}}
  }
  async function toggle() {
    if(disposed||!canControl||busy)return;
    if(!current){await refresh();return;}
    if(current.execution_blocker && !(current.state==='accepting' && current.execution_blocker.code==='session_busy')){
      message(current.execution_blocker.detail);return;
    }
    const action=current.state==='accepting'?'drain':'resume',version=current.version;
    const request=++epoch;busy=true;message('');paint();
    try {
      const value=await api.controlRuntime(action,{expected_version:version,
        reason:`Release Owner selected AI work ${action==='drain'?'off':'on'} using the sidebar switch`});
      if(disposed||request!==epoch)return;
      accept(value);paint();
      // Updating the case only refreshes readiness; never resend a saved draft.
      try {await onChanged(current);} catch {if(!disposed)message('AI work changed. Refresh the case to check its approval and limits.');}
    } catch(error) {
      if(disposed||request!==epoch)return;
      current=null;
      try {accept(await api.runtimeControl());} catch { /* Keep status unknown. */ }
      if(!disposed&&request===epoch)message(error.message);
    } finally {if(!disposed&&request===epoch){lastChecked=Date.now();busy=false;paint();}}
  }
  const focus=()=>refresh();
  if(canControl){button.addEventListener('click',toggle);root.defaultView?.addEventListener('focus',focus);}
  paint();
  return {refresh,destroy(){disposed=true;epoch++;button.removeEventListener('click',toggle);root.defaultView?.removeEventListener('focus',focus);host.hidden=true;message('');}};
}
