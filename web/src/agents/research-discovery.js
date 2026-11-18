const term = text => String(text).toLowerCase().replace(/\bt[ -]+shirts?\b/g, 'shirts')
  .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

const greeting = /^(?:hi|hello|hey)(?: there)?(?:[.!?,]+|\s+|$)/i;
const wellbeing = /^(?:how (?:are|r) (?:you|u)(?: doing| today| this (?:morning|afternoon|evening))?|how (?:have you been|(?:is|s) it going)|how's it going|how's your day going|what(?:'s| is|s) up)[.!?]*$/i;
const sourcingCue = /^(?:please\s+)?(?:(?:i|we)\s+(?:need|want|am looking for|are looking for)|(?:(?:can|could|would) you\s+)?(?:find|source|search for|look for|recommend)|where can i (?:find|buy))\s+[\p{L}\p{N}]/iu;
const conversation = /^(?:good (?:morning|afternoon|evening)|thanks|thank you|yes|no|why|help|please|plz|stop|wait|retry)[.!?]*$/i;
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
  if (salutation) {
    if (!rest) return 'Hi! What would you like to source?';
    if (!sourcingCue.test(rest)) return 'What product or service would you like me to find?';
  }
  if (!/[\p{L}\p{N}]/u.test(subject) || conversation.test(subject)) {
    return 'What product or service would you like me to find?';
  }
  return null;
}

export function researchRequestGoal(message) {
  const request = message.trim();
  if (researchIntakeReply(request)) return '';
  const subject = request.replace(/\s+(?:please|plz)[.!?]?$/i, '');
  return request.length >= 10 ? request : `Find suppliers for ${subject}`;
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
  if (!chat?.basis || chat.awaiting_event_date || !researchRequestGoal(chat.original)) return chat;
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
