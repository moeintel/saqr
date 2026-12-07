import {renderChatChoices} from '../agents/conversation.js';
import {escapeHtml as e} from '../comparisons/table.js';
import {handleReplyOfferClick, itemizedReplyOffer, renderReplyOffer, populateReplyOffer, replyReviewStatus, populateReplyInterpretation, invalidateReplyAssessment} from '../cases/reply-offer.js?v=20261207-native-assessment-warnings';
import {quotedTotalChange} from '../cases/quotation-revision.js';
import {supplierThreadParams} from './thread-link.js';
import {renderEngagement,addEngagementPosition,engagementPayload,engagementPermissionPayload} from './mandate.js';

export const folders = {action:'Needs action', inbox:'All threads', quotations:'Quotations', review:'Needs review', drafts:'Drafts'};
const supportedFolder = value => Object.hasOwn(folders, value);
const names = {quotation:'Quotation recorded', draft:'Proposed wording', message:'Correspondence',engagement:'Conversation needs buyer review'};
const fullTime = new Intl.DateTimeFormat('en-AE',{dateStyle:'medium',timeStyle:'short'});
const shortDate = new Intl.DateTimeFormat('en-AE',{day:'numeric',month:'short'});
const shortTime = new Intl.DateTimeFormat('en-AE',{hour:'numeric',minute:'2-digit'});
const amountFormat = new Intl.NumberFormat('en-AE',{maximumFractionDigits:2});
const time = value => value ? fullTime.format(new Date(value)) : '';
const listTime = value => value ? (new Date(value).toDateString()===new Date().toDateString()?shortTime:shortDate).format(new Date(value)) : '';
const initials = name => name.split(/\s+/).slice(0,2).map(word=>word[0]).join('').toUpperCase();
const money = (value, currency) => value != null && currency ? `${e(currency)} ${amountFormat.format(value)}` : 'Amount unresolved';

export function groupEngageThreads(items, group) {
  const groups = new Map();
  for (const item of items) {
    const key = group==='case' ? item.case_id : JSON.stringify(item.supplier_group);
    if (!groups.has(key)) {
      groups.set(key, {label:group==='case' ? item.case_title : item.supplier_name, items:[]});
    }
    groups.get(key).items.push(item);
  }
  return [...groups.values()];
}
function renderList(items, group, selected) {
  return groupEngageThreads(items,group).map(({label,items:rows})=>`
    <section class="engage-group"><h3>${e(label)}</h3>
    ${rows.map(row=>{
      const next = row.pending?'Review supplier reply':row.engagement_attention?'Review conversation controls':row.has_draft?'Continue unsent draft':row.subject||names[row.latest_kind];
      return `<button type="button" class="engage-thread" data-thread="${e(row.id)}" aria-current="${row.id===selected}">
        <span class="engage-avatar" aria-hidden="true">${e(initials(row.supplier_name))}</span><span class="engage-thread-copy">
        <span class="engage-row"><strong>${e(group==='case'?row.supplier_name:row.case_title)}</strong><time title="${e(time(row.sort_time))}">${e(listTime(row.sort_time))}</time></span>
        <small>${e(next||'Conversation')}</small></span></button>`;
    }).join('')}</section>`).join('');
}

function offerValidity(offer) {
  const validity=offer.validity;
  if (validity?.status==='unresolved') return '<span title="'+e(validity.reason)+'">Needs clarification</span>';
  if (!validity?.effective_valid_until) return 'Unstated';
  const date=e(time(validity.effective_valid_until));
  return validity.status==='expired'?`Expired <small>${date}</small>`:date;
}

export function renderQuotationRegister(items, dataClass) {
  if (!items.length) return '';
  return `<div class="engage-offer-scroll"><table class="engage-offer-table">
    <caption class="sr-only">Current quotation revisions by case and supplier</caption>
    <thead><tr><th scope="col">Supplier</th><th scope="col">Case</th><th scope="col">Quoted total</th>
      <th scope="col">Lead time</th><th scope="col">Validity</th><th scope="col">Open</th></tr></thead>
    <tbody>${items.map(row=>{
      const offer=row.offer;
      const decisionUrl=new URLSearchParams({case:row.case_id,view:'decision'});
      const replyUrl=supplierThreadParams(dataClass==='fixture'?'development_fixture':'user_supplied',row.supplier_id,offer.source_message_id);
      const revisionsUrl=new URLSearchParams({case:row.case_id,view:'suppliers',supplier:row.supplier_id,quotation:offer.id});
      const total=offer.quoted_grand_total==null?'Total unstated':money(offer.quoted_grand_total,offer.currency);
      const revisionChange=quotedTotalChange(offer,offer.prior_quote);
      return `<tr id="engage-offer-${e(offer.id)}">
        <th scope="row">${e(row.supplier_name)}<small>QT-${e(String(offer.serial_number).padStart(3,'0'))} · v${e(offer.revision)}</small></th>
        <td><strong>${e(row.case_reference)}</strong><small>${e(row.case_title)}</small></td>
        <td><strong>${total}</strong>${offer.quoted_grand_total==null&&offer.unit_price!=null&&offer.currency?
          `<small>${money(offer.unit_price,offer.currency)} / unit</small>`:''}${revisionChange?
          `<small class="engage-offer-revision">v${e(offer.prior_quote.revision)} → v${e(offer.revision)} · ${e(revisionChange)}</small>`:''}</td>
        <td>${offer.lead_time_days==null?'Unstated':e(offer.lead_time_days)+' days'}</td>
        <td>${offerValidity(offer)}</td>
        <td><div class="engage-offer-actions">
          ${offer.source_message_id?`<a href="?${e(replyUrl)}">Original reply</a>`:'<span>Reply unlinked</span>'}
          <a href="?${e(revisionsUrl)}" data-offer-history="${e(offer.id)}">Revisions</a>
          <a href="?${e(decisionUrl)}">Decision</a>
        </div></td>
      </tr>`;
    }).join('')}</tbody></table></div>`;
}

export function renderQuotationHistory(thread, offerId, dataClass) {
  const quotes=thread.quotations;
  const decision=new URLSearchParams({case:thread.case_id,view:'decision'});
  return `<h2 id="engage-history-title">${e(thread.supplier_name)} · Revisions</h2>
    <p class="engage-history-case">${e(thread.case_reference)} · ${e(thread.case_title)}</p>
    <ol class="engage-history-list">${quotes.map((quote,index)=>{
      const prior=quotes[index+1];
      const change=quotedTotalChange(quote,prior);
      const record=new URLSearchParams({case:thread.case_id,view:'suppliers',supplier:thread.supplier_id,quotation:quote.id});
      const reply=supplierThreadParams(dataClass==='fixture'?'development_fixture':'user_supplied',thread.supplier_id,quote.source_message_id,thread.case_id);
      return `<li${quote.id===offerId?' class="engage-history-selected"':''}>
        <div><strong>Revision ${e(quote.revision)}${index===0?' · Current':''}</strong><small>${e(time(quote.created_at))}</small></div>
        <div><strong>${quote.quoted_grand_total==null?'Total unstated':money(quote.quoted_grand_total,quote.currency)}</strong>
          ${change?`<small>${e(change)}</small>`:''}${quote.lead_time_days==null?'':`<small>${e(quote.lead_time_days)} days</small>`}</div>
        <div class="engage-offer-actions">${quote.source_message_id?`<a href="?${e(reply)}">Original reply</a>`:''}
          <a href="?${e(record)}">Offer details</a></div>
      </li>`;
    }).join('')}</ol><p class="engage-history-decision"><a href="?${e(decision)}">Open case decision →</a></p>`;
}

function quoteCard(quote, thread) {
  const type=quote.id===thread.quotations[0]?.id?'Current quote':'Earlier revision';
  const quoteUrl=new URLSearchParams({case:thread.case_id,view:'suppliers',supplier:thread.supplier_id,quotation:quote.id});
  return `<div class="engage-inline-offer"><div><strong>${money(quote.quoted_grand_total,quote.currency)}</strong>
    <small>${type} · v${e(quote.revision)}${quote.lead_time_days==null?'':' · '+e(quote.lead_time_days)+' days'}</small></div>
    <a href="?${e(quoteUrl)}" data-engage-case="quotation" data-quote="${e(quote.id)}">View quotation ↗</a></div>`;
}
function messageBody(body, excerpts) {
  const boundary=body.indexOf('\n',240);
  const compact=excerpts && body.length>480;
  return {compact, text:compact?body.slice(0,boundary>0&&boundary<400?boundary:240):body};
}
function renderMessage(message, thread, target, showAll) {
  const outbound=message.direction==='outbound';
  const sender=outbound?'You':thread.supplier_name;
  const quoted=thread.quotations.filter(quote=>quote.source_message_id===message.id);
  const {compact,text}=messageBody(message.body,!showAll&&message.id!==target);
  return `<article tabindex="-1" class="engage-message conversation-turn ${outbound?'outbound':''}" data-message="${e(message.id)}">
    <span class="engage-avatar" aria-hidden="true">${e(initials(sender))}</span>
    <div class="engage-message-content">
      <p class="engage-chat-caption"><strong>${e(sender)}</strong><time title="${e(time(message.sent_at||message.created_at))}">${e(shortTime.format(new Date(message.sent_at||message.created_at)))}</time>
      ${outbound&&message.status!=='sent'?`<small>${e(message.status.replaceAll('_',' '))}</small>`:
        !outbound&&message.status==='reviewed'?'<small>Reviewed</small>':''}</p>
      <div class="engage-bubble">${message.subject?`<strong class="engage-message-subject">${e(message.subject)}</strong>`:''}
      <div class="engage-message-body">${e(text)}${compact?'…':''}</div>
      ${quoted.map(quote=>quoteCard(quote,thread)).join('')}</div>
      ${compact?`<details class="engage-original"><summary>Original ${outbound?'message':'reply'}</summary><div class="engage-message-body">${e(message.body)}</div></details>`:''}
    </div></article>`;
}
function renderReview(thread, message) {
  return `<form id="engage-review" class="engage-editor" data-message="${e(message)}" novalidate>
    <label>Review note (required)<textarea name="note" rows="2" required minlength="3" maxlength="1000"
      aria-describedby="engage-review-error" placeholder="What did you verify or leave open?"></textarea></label>
    <p id="engage-review-error" class="engage-error" role="alert" hidden></p>
    ${renderReplyOffer(thread.requirements,message,{prepare:true})}
    <div class="engage-card-actions"><button type="button" class="engage-button" data-close-action>Cancel</button>
      <button type="submit" class="engage-button engage-primary">Mark reviewed</button></div>
  </form>`;
}
function draftLabel(draft) {
  return draft.surface==='rfq'?'RFQ':'Reply';
}
function renderDock(thread, panel, target) {
  const pending=thread.messages.filter(message=>message.direction==='inbound'&&message.status==='needs_review');
  const draft=panel?.id&&thread.drafts.find(item=>item.id===panel.id);
  if (panel?.type==='review'&&thread.can_write) return renderReview(thread,panel.id);
  if (thread.can_write&&(panel?.type==='reply'||(panel?.type==='draft'&&draft))) {
    return `<form id="engage-compose" class="engage-editor engage-text-composer" novalidate>
      <label>${draft?(draft.surface==='rfq'?'Unsent RFQ to':'Unsent reply to'):'Reply to'} ${e(thread.supplier_name)}
        <textarea name="body" rows="3" required maxlength="20000" aria-describedby="engage-compose-error"
          placeholder="Write your reply…">${e(draft?.body||'')}</textarea></label>
      <p id="engage-compose-error" class="engage-error" role="alert" hidden></p>
      <div class="engage-dock-actions"><small>Supplier sending disabled</small><div class="engage-card-actions">
        <button class="engage-button" type="button" data-close-action>Close</button>
        <button class="engage-button engage-primary" type="submit">Save draft</button></div></div>
    </form>`;
  }
  if (panel?.type==='draft'&&draft) {
    return `<div class="engage-draft-preview"><strong>Unsent ${draftLabel(draft)}</strong>
      <div class="engage-message-body">${e(draft.body)}</div>
      <button class="engage-button" type="button" data-close-action>Close draft</button></div>`;
  }
  const next=pending.find(message=>message.id===target)||pending[0], first=thread.drafts[0];
  const alternateDrafts=thread.drafts.slice(1);
  const canReview=Boolean(next&&thread.can_write);
  const status=!thread.can_write?(thread.workspace_paused?'Workspace paused':'Read-only conversation'):
    next?'Supplier reply needs review':first?`Unsent ${draftLabel(first)}`:'Supplier sending disabled';
  const reviewAction=canReview?`<button class="engage-button engage-primary" type="button" data-review="${e(next.id)}">Review reply</button>`:'';
  const draftAction=first?`<button class="engage-button${canReview?'':' engage-primary'}" type="button" data-edit-draft="${e(first.id)}">${thread.can_write?'Continue draft':'View draft'}</button>`:'';
  const replyAction=!canReview&&!first&&thread.can_write?
    '<button class="engage-button engage-primary" type="button" data-compose-reply>Reply</button>':'';
  return `${canReview&&first?renderChatChoices('Open items',[
    {title:'Review reply',detail:'Check the offer and record what’s still open',attributes:`data-review="${e(next.id)}"`},
    {title:'Continue draft',detail:`Open your unsent ${draftLabel(first).toLowerCase()}`,attributes:`data-edit-draft="${e(first.id)}"`},
  ]):`<div class="engage-dock-actions"><div><strong>${e(status)}</strong>
    ${canReview?'<p>Check the offer and record what’s still open.</p>':!thread.can_write&&first?`<p>Unsent ${draftLabel(first)}</p>`:''}</div>
    <div class="engage-card-actions">${reviewAction}${draftAction}${replyAction}</div></div>`}
    ${alternateDrafts.length?`<details class="engage-draft-picker"><summary>Saved drafts (${alternateDrafts.length})</summary>
      ${alternateDrafts.map(item=>`<button class="engage-button" type="button" data-edit-draft="${e(item.id)}">${draftLabel(item)} · ${e(time(item.updated_at))}</button>`).join('')}</details>`:''}`;
}
function renderReader(thread,{target,panel}) {
  const linkedQuotes=new Set(thread.messages.map(message=>message.id));
  const quotes=thread.quotations.filter(quote=>!linkedQuotes.has(quote.source_message_id));
  const decision=new URLSearchParams({case:thread.case_id,view:'decision'});
  return `<header class="engage-reader-head"><div><h2>${e(thread.supplier_name)}</h2>
      <small>${e(thread.case_reference)} · ${e(thread.case_title)}</small></div>
      ${thread.engagement||thread.engagementError?'<button class="engage-button" type="button" data-engagement-open>Conversation controls</button>':''}
      <a href="?${e(decision)}">Case decision ↗</a>
    </header>
    <div class="engage-timeline" role="region" aria-label="Supplier conversation"><div class="engage-flow">
    ${renderEngagement(thread.engagement,thread.engagementError)}
    ${thread.messages.map((message,index)=>{
      const day=message.created_at.slice(0,10);
      const prior=thread.messages[index-1]?.created_at.slice(0,10);
      return (day!==prior?`<div class="engage-date">${e(shortDate.format(new Date(message.created_at)))}</div>`:'')+
        renderMessage(message,thread,target,panel?.type==='review'&&message.id===panel.id);
    }).join('')||'<p class="engage-empty">No supplier messages recorded.</p>'}
    ${quotes.length?`<section class="engage-records"><h3>Recorded quotations</h3>${quotes.map(quote=>quoteCard(quote,thread)).join('')}</section>`:''}
    </div></div>
    <footer class="engage-dock"><div class="engage-flow" data-action-dock>${renderDock(thread,panel,target)}</div></footer>`;
}

export function createEngageInbox(root,{api,navigateCase,canNavigate,dirty,busy,onNavigation,onCount,saved}) {
  let view, listRequest, threadRequest, historyRequest, searchTimer, pendingDraft;
  const find = select => root.querySelector(select);
  function stop() {
    listRequest?.abort();
    threadRequest?.abort();
    historyRequest?.abort();
    clearTimeout(searchTimer);
    pendingDraft=null;
    view=null;
  }
  function reset(folder, options) {
    const input = options.query || '';
    view={folder:supportedFolder(folder)?folder:'action', group:options.group==='supplier'?'supplier':'case',
      dataClass:options.dataClass==='fixture'?'fixture':'recorded', query:input, selected:options.selected||null,
      target:options.target||null, caseId:folder==='inbox'&&options.selected?options.caseId||null:null,
      items:[], cursor:null, total:0, thread:null, panel:null};
    const quotations=view.folder==='quotations';
    root.innerHTML=`<section class="engage-inbox ${quotations?'engage-register':''}" aria-label="${quotations?'Quotation register':'Engage inbox'}">
      <aside class="engage-queue" aria-labelledby="engage-queue-title">
      <div class="engage-queue-controls"><div class="engage-queue-head"><h2 id="engage-queue-title"></h2>
      <button class="engage-button engage-quiet" type="button" data-engage-refresh title="Refresh saved ${quotations?'offers':'correspondence'}">Refresh</button></div>
      <div class="engage-view-row"><div class="engage-view-controls" role="group" aria-label="Engage views">
      ${['action','inbox','quotations'].map(key=>`<button type="button" class="engage-button" data-local-folder="${key}">${folders[key]}</button>`).join('')}
      </div></div>
      <input class="engage-search" type="search" placeholder="Search ${quotations?'offers':'conversations'}" maxlength="200" aria-label="Search ${quotations?'offers':'conversations'}">
      <div class="engage-queue-tools"><span id="engage-result-count"></span>
      ${quotations?'':`<label class="engage-group-label">Group by <select data-engage-group aria-label="Group by">
        <option value="case">Case</option><option value="supplier">Supplier</option></select></label>`}</div></div>
      <div class="engage-thread-list"></div></aside>
      ${quotations?`<dialog class="engage-history" aria-labelledby="engage-history-title">
        <form method="dialog"><button class="engage-button" aria-label="Close revisions" autofocus>Close</button></form>
        <div class="engage-history-body"></div></dialog>`:'<section class="engage-reader" aria-label="Reading pane"></section>'}
    </section>`;
    find('.engage-search').value=input;
    if (find('[data-engage-group]')) find('[data-engage-group]').value=view.group;
  }
  async function open(folder='action', options={}) {
    stop();
    reset(folder,options);
    onCount(null);
    onNavigation(view,options.navigate?'push':'replace');
    await list();
  }
  function paintList(error) {
    find('#engage-queue-title').textContent=folders[view.folder];
    const quotations=view.folder==='quotations';
    const noun=quotations?'current offer':'conversation';
    find('#engage-result-count').textContent=error?'':`${view.total} ${noun}${view.total===1?'':'s'}`;
    const list=find('.engage-thread-list');
    const top=list.scrollTop;
    list.innerHTML=error?`<p class="engage-empty" role="alert">${e(error)}</p>`:
      ((quotations?renderQuotationRegister(view.items,view.dataClass):renderList(view.items,view.group,view.selected))||
        `<p class="engage-empty">${view.folder==='action'&&!view.query?'You’re caught up. Open All threads to browse.':view.folder==='review'&&!view.query?'No replies need review.':`No ${noun}s match this view.`}</p>`)+
      (view.cursor?'<button class="engage-button engage-more" type="button" data-engage-more>Load more</button>':'');
    list.scrollTop=top;
    root.querySelectorAll('[data-local-folder]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.localFolder===view.folder)));
  }
  async function list({append=false, reload=false}={}) {
    const current=view;
    listRequest?.abort();
    if (!append) threadRequest?.abort();
    const request=listRequest=new AbortController();
    find('#engage-queue-title').textContent=folders[current.folder];
    if (!append) find('.engage-thread-list').innerHTML=`<p class="engage-empty" role="status">Loading ${current.folder==='quotations'?'offers':'conversations'}…</p>`;
    try {
      const result=await api.engageInbox({data_class:current.dataClass,folder:current.folder,q:current.query,
        ...(append?{cursor:current.cursor}:{})},request.signal);
      if (request.signal.aborted || view!==current) return;
      const rows=append?new Map(current.items.map(row=>[row.id,row])):new Map();
      for (const row of result.items) rows.set(row.id,row);
      current.items=[...rows.values()];
      current.cursor=result.next_cursor;
      current.total=result.total;
      onCount(result.counts.replies_needing_review+(result.counts.conversations_needing_attention||0));
      if (current.folder==='quotations') {
        current.selected=null;
        paintList();
        onNavigation(current,'replace');
        return;
      }
      let kept=rows.get(current.selected);
      if (!append&&!kept&&!current.caseId&&!current.query&&(current.target||current.selected)) {
        const locate=await api.engageInbox({data_class:current.dataClass,folder:current.folder,
          q:current.selected||current.target,limit:1},request.signal);
        if (request.signal.aborted||view!==current) return;
        kept=locate.items.find(row=>!current.selected||row.id===current.selected);
        if (kept) current.items=[kept,...current.items];
      }
      if (current.caseId && current.selected) {
        kept=current.items.find(row=>row.id===current.selected&&row.case_id===current.caseId)
          || {id:current.selected,case_id:current.caseId,supplier_id:current.selected};
      }
      const missingTarget=Boolean(current.selected&&current.target&&!kept);
      const row=kept||(!missingTarget&&current.items[0]);
      if (current.selected!==row?.id) current.panel=null;
      current.selected=row?.id||null;
      paintList();
      onNavigation(current,'replace');
      if (row) {
        if (!kept||!current.thread||reload) await readThread(row);
      } else {
        current.thread=null;
        find('.engage-reader').innerHTML=missingTarget
          ? '<p class="engage-empty" role="status">This conversation is unavailable. Select a conversation to continue.</p>'
          : '<p class="engage-empty">Choose a conversation to read the thread.</p>';
      }
    } catch(error) {
      if (request.signal.aborted || view!==current) return;
      current.items=[]; current.cursor=null; current.thread=null;
      current.selected=null;
      onCount(null);
      find('.engage-reader')?.replaceChildren();
      paintList(error.message);
    }
  }
  async function readThread(row) {
    threadRequest?.abort();
    const request=threadRequest=new AbortController();
    const current=view, reader=find('.engage-reader');
    current.thread=null;
    reader.innerHTML='<p class="engage-empty" role="status">Loading conversation…</p>';
    try {
      const thread=await api.engageThread(row.case_id,row.supplier_id,request.signal);
      if(api.engagementRuns) {
        try {thread.engagement=await api.engagementRuns(row.case_id,row.supplier_id,request.signal);}
        catch(error) {if(request.signal.aborted)throw error;thread.engagementError=error.message;}
      }
      if (request.signal.aborted||view!==current||current.selected!==row.id) return;
      current.thread=thread;
      reader.innerHTML=renderReader(thread,current);
      const timeline=find('.engage-timeline');
      timeline.scrollTop=timeline.scrollHeight;
      if (current.target) {
        const message=[...timeline.querySelectorAll('.engage-message')].find(node=>node.dataset.message===current.target);
        if (message) {
          timeline.scrollTop+=message.getBoundingClientRect().top-timeline.getBoundingClientRect().top;
          message.focus({preventScroll:true});
        }
      } else if (current.caseId) {
        reader.querySelector('h2')?.setAttribute('tabindex','-1');
        reader.querySelector('h2')?.focus({preventScroll:true});
      }
    } catch(error) {
      if (request.signal.aborted||view!==current) return;
      reader.innerHTML=`<p class="engage-empty" role="alert">${e(error.message)}</p>`;
    }
  }
  function select(row) {
    if (!row||view.selected===row.id||!canNavigate()) return;
    dirty(false);
    pendingDraft=null;
    view.target=null;
    view.caseId=null;
    view.panel=null;
    view.selected=row.id;
    paintList();
    onNavigation(view,'replace');
    readThread(row);
    [...root.querySelectorAll('[data-thread]')].find(button=>button.dataset.thread===row.id)?.focus({preventScroll:true});
  }
  function setPanel(panel, focus=true) {
    view.panel=panel;
    const dock=find('[data-action-dock]');
    dock.innerHTML=renderDock(view.thread,panel,view.target);
    if (panel?.type==='review') {
      const message=[...root.querySelectorAll('.engage-message')].find(item=>item.dataset.message===panel.id);
      const original=message?.querySelector('.engage-original');
      if (original) original.open=true;
      message?.scrollIntoView({block:'nearest'});
    }
    if (focus) (dock.querySelector('textarea')||dock.querySelector('button'))?.focus({preventScroll:true});
  }
  async function openQuotationHistory(link) {
    const row=view.items.find(item=>item.offer?.id===link.dataset.offerHistory);
    if(!row||!canNavigate())return;
    const current=view, dialog=find('.engage-history'),body=dialog.querySelector('.engage-history-body');
    historyRequest?.abort();
    const request=historyRequest=new AbortController();
    body.innerHTML='<h2 id="engage-history-title">Quotation revisions</h2><p role="status">Loading saved revisions…</p>';
    dialog.addEventListener('close',()=>{
      request.abort();
      if (link.isConnected) link.focus({preventScroll:true});
    },{once:true});
    dialog.showModal();
    try {
      const thread=await api.engageThread(row.case_id,row.supplier_id,request.signal);
      if(request.signal.aborted||!dialog.open||view!==current)return;
      body.innerHTML=renderQuotationHistory(thread,row.offer.id,current.dataClass);
    } catch(error) {
      if(request.signal.aborted||!dialog.open||view!==current)return;
      body.innerHTML=`<h2 id="engage-history-title">Quotation revisions</h2><p role="alert">${e(error.message)}</p>`;
    }
  }
  async function prepareReplyOffer(button) {
    const current=view, thread=current.thread, form=button.form;
    if (!thread?.can_write||!form) return;
    const method=form.elements.reply_review_method.value;
    const identity=`saqr:reply-offer:${thread.case_id}:${form.dataset.message}:${method}`;
    const status=form.querySelector('[data-reply-offer-status]');
    const fresh=form.querySelector('[data-new-reply-offer-review]');
    let key;
    try {key=sessionStorage.getItem(identity);} catch { /* The form retains its request if storage is unavailable. */ }
    key=key||form.dataset[`reviewKey${method}`]||crypto.randomUUID();
    if(button===fresh) key=crypto.randomUUID();
    form.dataset[`reviewKey${method}`]=key;
    try {sessionStorage.setItem(identity,key);} catch { /* Never repeat implicitly after a failed request. */ }
    const controls=[...root.querySelectorAll('button,input,textarea,select')].filter(control=>!control.disabled);
    busy(true);form.setAttribute('aria-busy','true');controls.forEach(control=>{control.disabled=true;});
    invalidateReplyAssessment(form,null,'A new review was requested. Previous amounts and warnings are hidden until a current draft returns.');
    status.textContent='Preparing source-linked offer facts…';
    try {
      const review=await api.prepareReplyOffer(thread.case_id,form.dataset.message,{request_key:key,method});
      if(view!==current||!form.isConnected) return;
      if(!review.current||!review.body) throw new Error(review.notice||'This offer review is no longer current.');
      if(review.requirement_version!==thread.requirement_version) throw new Error('Case requirements changed. Refresh the conversation before reviewing this offer.');
      populateReplyInterpretation(form,review.body.interpretation);
      populateReplyOffer(form,review.body.offer||{lines:[],charges:[],conditions:[],unresolved:[],observations:[]},review.body.assessment);
      status.textContent=replyReviewStatus(review,method);
      fresh.hidden=false;
    } catch(error) {
      if(view===current&&form.isConnected){status.textContent=error.message;fresh.hidden=false;}
    } finally {
      busy(false);form.removeAttribute('aria-busy');
      controls.forEach(control=>{if(control.isConnected)control.disabled=false;});
    }
  }
  root.addEventListener('click',event=>{
    if (!view) return;
    if (busy()) { if (event.target.closest('a')) event.preventDefault(); return; }
    const historyLink=event.target.closest('a[data-offer-history]');
    if(historyLink) {
      if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
      event.preventDefault();
      return openQuotationHistory(historyLink);
    }
    const link=event.target.closest('[data-engage-case]');
    if (link) {
      if (event.metaKey||event.ctrlKey||event.shiftKey||event.altKey) return;
      event.preventDefault();
      navigateCase(view.thread,link.dataset.quote);
      return;
    }
    const button=event.target.closest('button');
    if (!button) return;
    if(button.hasAttribute('data-engagement-open')) {
      const panel=find('.engagement-panel'),timeline=find('.engage-timeline');
      if(panel&&timeline)timeline.scrollTop+=panel.getBoundingClientRect().top-timeline.getBoundingClientRect().top-8;
      return;
    }
    if(button.hasAttribute('data-engagement-add')) {
      try {addEngagementPosition(button.closest('form'));dirty(true);}
      catch(error) {saved(error.message);}
      return;
    }
    if(button.dataset.engagementStep) return engagementAction(button);
    if(button.dataset.engagementRevoke) return engagementAction(button);
    if(button.dataset.mailImport) return importMailAttachment(button);
    if(button.matches('[data-prepare-reply-offer],[data-new-reply-offer-review]')) return prepareReplyOffer(button);
    const {thread,review:reviewId,localFolder,editDraft}=button.dataset;
    if (thread) return select(view.items.find(row=>row.id===thread));
    if (localFolder) return folder(localFolder);
    if (button.hasAttribute('data-engage-more')&&view.cursor) return list({append:true});
    if (button.hasAttribute('data-engage-refresh')&&canNavigate()) {
      dirty(false);
      pendingDraft=null;
      view.panel=null;
      return list({reload:true});
    }
    if (reviewId&&view.thread?.can_write) return setPanel({type:'review',id:reviewId});
    if (editDraft) return setPanel({type:'draft',id:editDraft});
    if (button.hasAttribute('data-compose-reply')) return setPanel({type:'reply'});
    if (button.hasAttribute('data-close-action')&&canNavigate()) {
      dirty(false);
      return setPanel(null);
    }
    handleReplyOfferClick(event);
  });
  root.addEventListener('keydown',event=>{
    const button=event.target.closest('[data-thread]');
    if (!view||!button||!['ArrowUp','ArrowDown'].includes(event.key)) return;
    const order=[...root.querySelectorAll('[data-thread]')];
    const target=order[order.indexOf(button)+(event.key==='ArrowDown'?1:-1)];
    const next=target&&view.items.find(row=>row.id===target.dataset.thread);
    if (next) {event.preventDefault();select(next);}
  });
  root.addEventListener('change',event=>{
    if (!view||!event.target.matches('[data-engage-group]')) return;
    view.group=event.target.value;
    paintList();
    onNavigation(view,'replace');
  });
  root.addEventListener('input',event=>{
    if (!view) return;
    const reviewForm=event.target.closest('#engage-review');
    if(reviewForm)invalidateReplyAssessment(reviewForm,event.target);
    if (!event.target.matches('.engage-search')) {if(event.target.closest('#engage-compose,#engage-review,#engage-mandate,[data-engagement-control],[data-engagement-permission],[data-engagement-reconcile]'))dirty(true);return;}
    clearTimeout(searchTimer);
    const query=event.target.value.trim();
    searchTimer=setTimeout(()=>{
      if (!view||!canNavigate()) {if(view)event.target.value=view.query;return;}
      dirty(false);
      view.query=query;view.target=null;view.caseId=null;view.selected=null;view.panel=null;
      list();
    },220);
  });
  root.addEventListener('submit',async event=>{
    if(view && (event.target.id==='engage-mandate'||event.target.dataset?.engagementControl||event.target.dataset?.engagementPermission||event.target.dataset?.engagementReconcile)) {
      event.preventDefault();
      return engagementAction(event.target,event.submitter);
    }
    if (!view||!['engage-compose','engage-review'].includes(event.target.id)) return;
    event.preventDefault();
    if (!view?.thread||busy()) return;
    const current=view, thread=current.thread, form=event.target;
    const errorBox=form.querySelector('.engage-error');
    const isDraft=form.id==='engage-compose';
    const field=isDraft?form.elements.body:form.elements.note;
    const text=field.value.trim();
    const missing=isDraft?!text:text.length<3;
    errorBox.hidden=true;
    field.removeAttribute('aria-invalid');
    if (missing||text.length>field.maxLength) {
      errorBox.textContent=missing
        ? (isDraft?'Enter wording for this draft.':'Enter a review note of at least three characters.')
        : `Use ${field.maxLength} characters or fewer.`;
      errorBox.hidden=false;
      field.setAttribute('aria-invalid','true');
      field.focus();
      return;
    }
    const controls=[...root.querySelectorAll('button,input,textarea,select')].filter(control=>!control.disabled);
    const editing=isDraft&&current.panel?.type==='draft'?thread.drafts.find(item=>item.id===current.panel.id):null;
    busy(true);
    form.setAttribute('aria-busy','true');
    controls.forEach(control=>{control.disabled=true;});
    try {
      if (isDraft) {
        if (editing) {
          await api.editEngageDraft(thread.case_id,thread.supplier_id,editing.id,{body:text,edit_token:editing.edit_token});
        } else {
          if (!pendingDraft||pendingDraft.body!==text||pendingDraft.supplier!==thread.supplier_id)
            pendingDraft={body:text,supplier:thread.supplier_id,request_key:crypto.randomUUID()};
          await api.saveEngageDraft(thread.case_id,thread.supplier_id,{body:text,request_key:pendingDraft.request_key});
        }
        pendingDraft=null;
        saved('Draft saved. It remains unsent.');
      } else {
        const offer=event.submitter?.hasAttribute('data-save-itemized-offer')
          ?itemizedReplyOffer(form,thread.supplier_id,thread.requirement_version):{};
        await api.reviewMessage(thread.case_id,form.dataset.message,{note:text,...offer});
        saved(offer.quotation?'Reviewed offer saved. Refresh the case comparison.':'Reply reviewed.');
      }
      if (view!==current) return;
      dirty(false);
      current.panel=isDraft?null:{type:'reply'};
      if (!isDraft&&['action','review'].includes(current.folder)) {
        current.folder='inbox';
        onNavigation(current,'replace');
      }
      await list({reload:true});
      (find('[data-action-dock] textarea')||find('[data-action-dock] button'))?.focus({preventScroll:true});
    } catch(error) {
      if (view===current) {errorBox.textContent=error.message;errorBox.hidden=false;}
    } finally {
      busy(false);
      form.removeAttribute('aria-busy');
      controls.forEach(control=>{if(control.isConnected)control.disabled=false;});
    }
  });
  async function importMailAttachment(button) {
    if(!view?.thread||busy()||!canNavigate())return;
    const current=view,thread=current.thread;
    const run=thread.engagement?.runs.find(row=>row.id===button.dataset.run);
    const source=run?.mail_sources.find(row=>row.id===button.dataset.source);
    const part=source?.parts.find(row=>row.path===button.dataset.mailImport&&row.attachment);
    if(!part||!thread.engagement.can_operate)return;
    const controls=[...root.querySelectorAll('button,input,textarea,select')].filter(c=>!c.disabled);
    busy(true);controls.forEach(c=>{c.disabled=true;});
    try {
      const blob=await api.mailAttachment(thread.case_id,thread.supplier_id,run.id,source.id,part.path);
      const bytes=await blob.arrayBuffer();
      const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
      if(blob.size!==part.size||digest!==part.sha256)throw new Error('The attachment changed; refresh the complete original email before adding it.');
      const file=new File([bytes],part.filename||'email-attachment.bin',{type:part.media_type});
      const document=await api.uploadDocument(thread.case_id,file,{agent:'comparison',supplier_id:thread.supplier_id,
        request_key:`mail-part-${source.id}-${part.path}-${part.sha256}`});
      if(view!==current)return;
      dirty(false);
      saved(document.extraction_status==='extracted'?'Attachment added to this case. Review its original and complete text in Comparison; the conversation remains held.':`Attachment retained in this case; ${document.extraction_status}. The conversation remains held.`);
    } catch(error) {
      if(view===current)saved(error.message);
    } finally {busy(false);controls.forEach(c=>{if(c.isConnected)c.disabled=false;});}
  }

  async function engagementAction(element,submitter) {
    if(!view?.thread||busy())return;
    const current=view,thread=current.thread;
    const box=element.querySelector('.engage-error')||find('[data-engagement-error]');
    box.hidden=true;
    if(element.tagName==='FORM'&&!element.reportValidity())return;
    const controls=[...root.querySelectorAll('button,input,textarea,select')].filter(c=>!c.disabled);
    let payload;
    try {
      if(element.id==='engage-mandate') {
        payload=engagementPayload(element,thread.engagement,'pending');
        const digest=JSON.stringify(payload);
        if(element.dataset.inputs!==digest){element.dataset.inputs=digest;element.dataset.requestKey=crypto.randomUUID();}
        payload.request_key=element.dataset.requestKey;
      } else if(element.dataset.engagementControl) {
        const values=Object.fromEntries(new FormData(element));
        payload={expected_version:Number(element.dataset.version),action:submitter.value,reason:values.reason,approve_current_context:Boolean(values.approve_current_context)};
      } else if(element.dataset.engagementPermission) {
        const run=thread.engagement.runs.find(r=>r.id===element.dataset.run);
        payload=engagementPermissionPayload(element,thread.engagement,run,'pending');
        const digest=JSON.stringify(payload);
        if(element.dataset.inputs!==digest){element.dataset.inputs=digest;element.dataset.requestKey=crypto.randomUUID();}
        payload.request_key=element.dataset.requestKey;
      } else if(element.dataset.engagementReconcile) {
        const values=Object.fromEntries(new FormData(element));
        payload={request_key:'pending',expected_version:Number(element.dataset.version),operation_id:element.dataset.operation,reason:values.reason};
        const digest=JSON.stringify(payload);
        if(element.dataset.inputs!==digest){element.dataset.inputs=digest;element.dataset.requestKey=crypto.randomUUID();}
        payload.request_key=element.dataset.requestKey;
      }
      busy(true);
      controls.forEach(c=>{c.disabled=true;});
      if(element.id==='engage-mandate') {
        const created=await api.startEngagement(thread.case_id,thread.supplier_id,payload);
        if(!payload.start_paused)await api.stepEngagement(thread.case_id,thread.supplier_id,created.id);
      } else if(element.dataset.engagementControl) {
        await api.controlEngagement(thread.case_id,thread.supplier_id,element.dataset.engagementControl,payload);
      } else if(element.dataset.engagementPermission) {
        await api.approveEngagementPermission(thread.case_id,thread.supplier_id,element.dataset.run,element.dataset.engagementPermission,payload);
      } else if(element.dataset.engagementRevoke) {
        await api.revokeEngagementPermission(thread.case_id,thread.supplier_id,element.dataset.run,element.dataset.engagementRevoke,element.dataset.approval);
      } else if(element.dataset.engagementReconcile) {
        await api.reconcileEngagement(thread.case_id,thread.supplier_id,element.dataset.engagementReconcile,payload);
      } else {
        await api.stepEngagement(thread.case_id,thread.supplier_id,element.dataset.engagementStep);
      }
      if(view!==current)return;
      dirty(false);
      await readThread({id:thread.supplier_id,case_id:thread.case_id,supplier_id:thread.supplier_id});
      saved('Conversation state saved.');
    } catch(error) {
      if(view===current){box.textContent=error.message;box.hidden=false;}
    } finally {
      busy(false);
      controls.forEach(c=>{if(c.isConnected)c.disabled=false;});
    }
  }
  function folder(name) {
    if (!view||!supportedFolder(name)||!canNavigate()||view.folder===name) return;
    dirty(false);
    return open(name,{...view,query:'',target:null,navigate:true});
  }
  return {open,folder,stop};
}
