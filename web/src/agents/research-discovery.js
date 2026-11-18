const term = text => String(text).toLowerCase().replace(/\bt[ -]+shirts?\b/g, 'shirts')
  .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

const greeting = /^(?:hi|hello|hey)(?: there)?(?:[.!?,]+|\s+|$)/i;
const wellbeing = /^(?:how (?:are|r) (?:you|u)(?: doing| today| this (?:morning|afternoon|evening))?|how (?:have you been|(?:is|s) it going)|how's it going|how's your day going|what(?:'s| is|s) up)[.!?]*$/i;
const sourcingCue = /^(?:please\s+)?(?:(?:(?:i|we)\s+(?:need|want)(?:\s+to\s+(?:buy|source|order))?|(?:i(?:'m| am)|we(?:'re| are))\s+looking for|looking for)\s+|(?:(?:can|could|would) you\s+)?(?:find|source|look for|search(?: suppliers? for| for))\s+(?:me\s+)?|where can i (?:find|buy)\s+|(?:(?:can|could|would) you\s+)?(?:show me|recommend|give me)\s+(?=(?:a\s+)?(?:suppliers?|vendors?)\b))/iu;
const genericRequest = /^(?:help\b|advice\b|information\b|to\b|you\b|out\b|(?:a\s+|some\s+)?(?:joke|recipe|break|sleep|rest)\b|something\b|(?:a\s+)?(?:suppliers?|vendors?)(?:\s*[.!?]*$|\s+(?:near me|anywhere|in the uae)\s*[.!?]*$))/i;
const supplierScope = /\b(?:suppliers?|vendors?|manufacturers?|distributors?|agencies|agency|branded|custom|wholesale|in bulk|quotation|quotes)\b/i;
const discussion = /^(?:what|why|how|when|where|who|which|tell|explain|do|does|is|are|can|could|would|should|may|will|have|thanks?|please|okay|ok|nice|cool|great|good|stop|wait|show|about)\b/i;
const acknowledgement = /^(?:thanks(?: so much| a lot)?|thank you(?: so much)?|(?:ok|okay|nice|cool|great|sounds good|got it|awesome|perfect)(?:[,. ]+(?:thanks|thank you))?)[.!?]*$/i;
const conversation = /^(?:good (?:morning|afternoon|evening)|yes|no|why|help|please|plz|stop|wait|retry)[.!?]*$/i;
const evidenceQuestion = /^(?:which|what) (?:source|evidence) (?:supports|backs) (?:this|that|it)[.!?]*$/i;

const contactQuestion = /^(?:(?:what(?:'s| is| are|s)|show me|give me|can you (?:show me|give me)|where (?:can i find|is))\s+)?(?:(?:their|its|the supplier(?:'s|s')?)\s+)?(?:(?:contact|cintact)(?:\s+(?:details|info(?:rmation)?|number))?|email(?: address)?|phone(?: number)?|whatsapp(?: number)?)[\s.!?]*$/i;
const contactMethod = /^how (?:can|do) i (?:contact|reach) (?:them|it|the supplier)[\s.!?]*$/i;

export function researchIntakeReply(message, record) {
  const subject = message.trim().replace(/\s+(?:please|plz)[.!?]?$/i, '');
  if (contactQuestion.test(subject) || contactMethod.test(subject)) {
    if (!record) return 'Open a saved Research case to check the suppliers and their contact details.';
    const sources = (record.research_online?.sources || []).filter(source => ['supplier','register'].includes(source.kind));
    if (!sources.length) return 'There are no checked supplier contact details in this case yet. Use the sources in this chat to review any leads.';
    return sources.slice(0, 6).map(source => {
      const contact = source.comparison?.contact || source.registry_detail?.contacts;
      const details = [contact?.email, contact?.phone].filter(Boolean);
      return details.length ? `- **${source.name}** · ${details.join(' · ')}`
        : `- **${source.name}** · No email or phone in the saved source. Open its supplier page or registry entry.`;
    }).join('\n');
  }
  if (evidenceQuestion.test(subject)) return 'Which supplier or result would you like to check?';
  const salutation = subject.match(greeting);
  const rest = salutation ? subject.slice(salutation[0].length).trim() : subject;
  if (wellbeing.test(rest.replace(/’/g, "'").replace(/\s+/g, ' '))) {
    return 'I’m doing well, thanks. What would you like to source?';
  }
  if (acknowledgement.test(rest)) return 'You’re welcome. I’m here if you’d like to continue.';
  if (salutation && !rest) return 'Hi! What would you like to source?';
  if (!/[\p{L}\p{N}]/u.test(subject) || conversation.test(subject)) {
    return 'What product or service would you like me to find?';
  }
  return null;
}

export function researchRequestGoal(message) {
  if (researchIntakeReply(message)) return '';
  const request = message.trim().replace(/’/g, "'").replace(/\s+(?:please|plz)[.!?]?$/i, '');
  const afterGreeting = request.replace(greeting, '').trimStart();
  const cue = afterGreeting.match(sourcingCue);
  if (!cue) return '';
  const remaining = afterGreeting.slice(cue[0].length);
  const sourcingWords = /\b(?:need|want|looking for|buy|source|suppliers?)\b/i;
  if (!sourcingWords.test(cue[0]) && !supplierScope.test(remaining)) return '';
  const topic = remaining
    .replace(/^(?:a\s+)?(?:suppliers?|vendors?)\s+(?:for|of|who (?:sell|make))\s+/i, '').trim();
  if (!/\p{L}/u.test(topic) || genericRequest.test(topic)) return '';
  return afterGreeting === request && /^(?:i|we) (?:need|want)\s/i.test(request)
    ? request
    : `Find suppliers for ${topic}`;
}

export async function resolveResearchMessage(message, {record, ask} = {}) {
  const reply = researchIntakeReply(message, record);
  if (reply) return {reply};
  const goal = researchRequestGoal(message);
  if (goal) return {goal};
  if (ask && message.length <= 1200) {
    const result = await ask(message);
    return {reply: result.reply, suggestion: result.intent === 'sourcing' ? message : ''};
  }
  const topic = message.trim();
  const bare = /^[\p{L}\p{N}][\p{L}\p{N} &+/-]*$/u.test(topic)
    && topic.split(/\s+/).length <= 5 && !discussion.test(topic) && !greeting.test(topic);
  return {
    reply: bare ? 'Would you like me to search suppliers for this?' : 'You can turn on AI chat to ask a question, or tell me what product or service you want me to find.',
    suggestion: bare ? topic : '',
  };
}

export function discoveryScope(config, message, area) {
  const requestedArea = area || (/\b(?:in|to)\s+ad[.!?]?\s*$/i.test(message) ? 'Abu Dhabi' : '');
  const clean = ' ' + term(message) + ' ';
  const profiles = (config?.case_online_sources ?? []).filter(profile =>
    profile.permission === 'permitted' && !profile.fixture && (!requestedArea || profile.area === requestedArea) &&
    [profile.purchase, ...(config.case_purchase_aliases?.[profile.purchase] ?? [])]
      .some(phrase => term(phrase) && clean.includes(' ' + term(phrase) + ' ')));
  const purchases = new Set(profiles.map(profile => profile.purchase));
  const areas = new Set(profiles.map(profile => profile.area));
  return {
    area: requestedArea || (areas.size === 1 ? profiles[0].area : 'UAE'),
    purchase: purchases.size === 1 ? profiles[0].purchase : '',
  };
}

export async function prepareSavedDiscovery(api, id, chat, { remaining = () => {}, fetchIndex = fetch } = {}) {
  if (!chat?.basis || chat.awaiting_event_date || !chat.original?.trim() || researchIntakeReply(chat.original)) return chat;
  remaining();
  const response = await fetchIndex('/api/settings/research-index');
  const config = response.ok ? (await response.json()).configuration : null;
  const scope = discoveryScope(config, chat.original, chat.area);
  const needsNormalizedTopic = scope.purchase && !(' ' + chat.goal.toLowerCase() + ' ')
    .includes(' ' + scope.purchase.toLowerCase() + ' ');
  if (chat.area && !needsNormalizedTopic) return chat;
  const topic = scope.purchase ? ` for ${scope.purchase}` : '';
  const message = `Saqr discovery scope: check suppliers in ${scope.area}${topic}.` +
    (chat.area ? '' : ' The delivery city is still undecided.');
  remaining();
  return api.replyToResearchChat(id, { message });
}

export async function startSavedResearch(api, id, chat, onStart = () => {}) {
  if (!chat?.area || !chat.basis || chat.awaiting_event_date) return false;
  const savedOnly = chat.can_check_saved === true;
  if (!savedOnly && (chat.index_only !== true || chat.blockers?.length !== 0)) return false;
  onStart();
  await api.approveResearchChat(id, {expected_basis:chat.basis, terms_confirmed:false,
    ...(savedOnly ? {saved_records_only:true} : {})});
  return true;
}

const pause = ms => new Promise(resolve => setTimeout(resolve, ms));

async function waitForCase(api, id, pending, remaining, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  let record;
  do {
    remaining();
    record = await api.getCase(id);
    if (!pending(record)) return record;
    await pause(400);
  } while (Date.now() < deadline);
  return record;
}

export async function runSupplierDiscovery(api, message, key, remaining, onCase = () => {}, {fetchIndex} = {}) {
  const goal = researchRequestGoal(message);
  if (!goal) throw new Error('Describe the product or service you want to source.');
  remaining();
  const created = await api.createSourcing({
    goal, request_key: key, entry_capability: 'research', entry_intent: 'specialist_task',
  });
  onCase(created.id);
  const record = await api.getCase(created.id);
  const setup = await prepareSavedDiscovery(api, created.id, record.research_chat, {remaining,fetchIndex});
  if (!await startSavedResearch(api, created.id, setup, remaining)) return record;
  const saved = await waitForCase(api, created.id,
    result => !result.research || ['queued', 'running'].includes(result.research.status), remaining, 12000);
  const online = saved.research_online;
  if (online?.automatic !== true || online.status !== 'available') return saved;
  remaining();
  await api.searchOnline(created.id, { expected_basis: online.basis, expected_offer: online.offer_basis, automatic: true });
  return waitForCase(api, created.id,
    result => ['available', 'running'].includes(result.research_online?.status), remaining, 48000);
}
