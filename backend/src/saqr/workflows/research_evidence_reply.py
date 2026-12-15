"""Local comparison of current checked Research pages, without ranking or dispatch."""
import re

from saqr.storage.database import json_digest, read_json
from saqr.storage.working_brief import workspace
from saqr.workflows.research_subject import case_items
from saqr.workflows import research_memory


_SUPPLIERS = r'(?:supplier|suppliers|vendor|vendors|option|options)'
_ITEMS = r'(?:\s+for\s+(?:each|every|these|those|the)\s+(?:item|items|product|products|request))?'
_QUESTION = re.compile(
    r'(?:please\s+)?(?:'
    r'which\s+(?:of\s+)?(?:these\s+|those\s+|the\s+)?' + _SUPPLIERS +
    r'\s+(?:is|are|looks?|seems?)\s+(?:the\s+)?(?:best|better|cheapest|fastest)' + _ITEMS +
    r'|which\s+(?:of\s+)?(?:these\s+|those\s+|the\s+)?' + _SUPPLIERS +
    r'\s+(?:would\s+you\s+recommend|should\s+i\s+(?:choose|pick|use))' + _ITEMS +
    r'|who\s+(?:would\s+you\s+recommend|is\s+(?:the\s+)?best)' + _ITEMS +
    r'|(?:can\s+you\s+)?compare\s+(?:these|those|the)\s+' + _SUPPLIERS + _ITEMS +
    r'|how\s+do\s+(?:these|those|the)\s+' + _SUPPLIERS + r'\s+compare'
    r')[?.! ]*', re.I)


_CONTACT = re.compile(r"(?:what(?:s| is| are|'s)|show me|give me|can you (?:show|give) me|how (?:can|do) i (?:contact|reach))?\s*(?:(?:their|its|them|the supplier(?:s|'s)?)\s*)?(?:contacts?|cintact|email|phone|whatsapp)(?:\s+(?:details|info|information|address|number))?[?.! ]*", re.I)
_BOUNDARY = 'A match explains inclusion. It does not establish supplier quality, cheapest price, availability or a delivery promise.'


def supplied_offer(message):
    """Recognize buyer-supplied offer analysis before interpreting pronouns as page references."""
    terms = re.search(r'\b(?:quotes?|quotations?|offers?|bids?|proposals?|estimates?|invoices?)\b', message, re.I)
    figures = re.search(r'(?:[$€£]\s*\d|\b[A-Z]{3}\s*\d|\d[\d,.]*\s*(?:%|(?i:per|each)\b|[A-Z]{3}\b))', message)
    analysis = re.search(r'\b(?:compar\w*|calculat\w*|review|analy[sz]e|check|totals?|cheaper|pay|pasted|below|above|breakdown|maths?)\b', message, re.I)
    if re.match(r'^(?:(?:can|could|would) you\s+)?(?:please\s+)?(?:find|source|search|send|request|contact|order|buy)\b', message.strip(), re.I):
        return False
    return bool(terms and analysis and (figures or re.search(r'\b(?:pasted|attached|below|above)\b', message, re.I)))


_SAVED_PAGES = re.compile(r'\b(?:saved|previously checked|earlier) (?:public )?(?:pages?|results?|sources?|matches|links?)\b', re.I)


_COMBINED = re.compile(r"\b(?:(?:one|single|same) (?:supplier|vendor|company|provider)|"
                       r"split (?:it|the order)|(?:cover|supply|do|provide|handle) (?:both|all (?:the )?items))\b", re.I)
_MENTION = re.compile(r"\b(?:mentions?|offers?|includes?|lists?|provides?|supports?|features?|"
                      r"specif(?:y|ies)|say about|show|says?|comes? with|has|have)\b", re.I)
_REFERENT = re.compile(r"\b(?:(?:the|which|any|those|these|this|that) (?:[\w-]+ ){0,4}"
                       r"(?:supplier|vendor|company|listing|page|provider|option)s?|"
                       r"who (?:offers|provides|mentions|lists|includes)|any of (?:them|these|those))\b", re.I)
_INSTALL = re.compile(r"\binstall(?:s|ed|er|ers|ation|ations|ing)?\b", re.I)


def _purpose(message):
    """Classify an evidence question, never an instruction to acquire or send."""
    text = message.strip().casefold().replace('’', "'")
    words = set(re.findall(r"[a-z]+", text))
    if supplied_offer(message):
        return None
    if _CONTACT.fullmatch(text):
        return 'contacts'
    if _QUESTION.fullmatch(text):
        return 'comparison'
    if re.match(r'^(?:(?:can|could|would) you\s+)?(?:please\s+)?(?:send|email|contact|call|find|search|source|buy|purchase|order|book|place|message)\b', text):
        return None
    if research_memory.revision(text):
        return 'refinement'
    if re.match(r'^(?:i|we) (?:only|now) (?:need|want)\b', text) and re.search(r'\b(?:now|instead|same)\b', text):
        return 'refinement'
    if re.match(r'^(?:i need|i want|we need|we want)\b', text):
        return None
    # Match the kind of follow-up, independently of the purchase vocabulary.
    if re.search(r'\b(?:optional|no longer (?:need|required|necessary)|can wait|can drop|can skip|flexible on|'
                 r'can (?:relax|extend)|what if (?:i|we|the|they)|how about instead|not (?:essential|required)|instead of|'
                 r'change (?:the |my |our )?(?:quantity|deadline|date|location|specification|size)|can be flexible)\b', text):
        return 'refinement'
    referenced = bool(words & {'these', 'those', 'them', 'their', 'they', 'its', 'ones', 'both', 'either'}) or bool(
        re.search(r'\b(?:this|that) (?:supplier|vendor|option)|\b(?:the|your) (?:shortlist|selection|choice)|'
                  r'\b(?:my|our|the|your) (?:results|suppliers|options|matches|vendors|leads)|'
                  r'\b(?:pages|results|links|sources) (?:you|we) (?:checked|found|saved)|'
                  r'\b(?:for (?:my|our|this) (?:request|case|order|needs?|event)|on (?:the|your) list)\b', text))
    saved_reference = _SAVED_PAGES.search(text)
    if _COMBINED.search(text):
        return 'comparison'
    if re.fullmatch(r'(?:what about |how about |any )?(?:a )?(?:minimum order(?: quantity)?|lead time|stock)[?.! ]*', text):
        return 'availability'
    if re.fullmatch(r'(?:what about |how about |any )?(?:local )?(?:delivery|shipping|installation)[?.! ]*', text):
        return 'delivery'
    if (_REFERENT.search(text) or re.match(r'^(?:do|does|can|will|is|are) (?:it|any|anyone)\b', text)) and (
            _MENTION.search(text) or _INSTALL.search(text)):
        referenced = True
    # "How much" can be a measurement. Prefer the actual object of the question.
    measurement = re.search(r"\bhow much\s+(?!(?:are|is|do|does|did|would|will|could|can|for|to|money|per|each|should)\b)[a-z]+", text)
    if measurement or (referenced and words & {'warranty','guarantee','specification','specifications',
            'specs','pack','size','capacity','dimensions','weight','materials','listings','listed'}):
        if not words & {'price','prices','pricing','rate','rates','cost','costs','charge','charges'}:
            return 'specification'
    if not referenced and not saved_reference:
        if re.match(r'^(?:are any (?:available|in stock)|who can (?:deliver|supply|provide)|how (?:soon|quickly) can|any in stock)\b', text):
            return 'availability'
        if re.match(r"^(?:how much|what(?:'s| is) the (?:cost|price|total)|any (?:prices|rates))\b", text):
            return 'price'
        if re.match(r'^(?:any availability|available (?:on|for|tomorrow|today)|can anyone (?:provide|supply|deliver))\b', text):
            return 'availability'
        return None
    if words & {'contact', 'contacts', 'phone', 'email', 'whatsapp'}:
        return 'contacts'
    price = bool(words & {'price','prices','pricing','rate','rates','cost','costs','expensive','total','charge','charges'}) or 'how much' in text
    delivery = bool(words & {'delivery','deliver','shipping','ship','location','locations','where','area','arrive'})
    availability = bool(words & {'available','availability','stock','provide','supply','accommodate','capacity','book','free','handle','meet','fulfil','fulfill'}) or bool(
        re.search(r'\b(?:can|could|would) (?:they|these|either|both|any of them) (?:do|make|cover|manage|take)\b', text))
    if _INSTALL.search(text) and not price:
        return 'delivery'
    if availability or (delivery and price):
        return 'availability'
    if price:
        return 'price'
    if delivery:
        return 'delivery'
    if _MENTION.search(text) and not words & {'why', 'evidence', 'reason', 'fit', 'match'}:
        return 'specification'
    if words & {'why', 'reason', 'reasons', 'basis', 'evidence', 'supports', 'support', 'fit', 'match', 'matches', 'included', 'selected', 'chosen', 'chose','specs','features','requirements','suitable','have'}:
        return 'rationale'
    if words & {'compare', 'comparison', 'best', 'better', 'cheapest', 'fastest', 'choose', 'recommend', 'prefer','pick','recommendation'}:
        return 'comparison'
    if re.search(r'\b(?:would|will|does|do|can|could|is|are)\b', text) and re.search(r'\b(?:work|enough|possible|ready|sufficient|time|deadline|soon)\b', text):
        return 'availability'
    return 'rationale' if saved_reference else None


def _facts(source):
    comparison = source.get('comparison') or {}
    facts = {key: comparison[key] for key in ('offering', 'area', 'delivery', 'price') if comparison.get(key)}
    if source.get('saved_page'):
        facts['saved_page'] = True
        if source.get('broader_area'):
            facts['broader_area'] = source['broader_area']
            facts.pop('delivery', None)
    if source.get('service'):
        facts.pop('delivery', None)
        facts['service'] = True
        if source.get('passage'):
            facts['offering'] = source['passage']
    if comparison.get('rate_note'):
        facts['rate_note'] = comparison['rate_note']
    if source.get('kind') == 'partial':
        facts['partial'] = True
        facts['excerpts'] = source['excerpts']
    contact = comparison.get('contact') or (source.get('registry_detail') or {}).get('contacts') or {}
    if contact:
        facts['contact'] = {key: contact[key] for key in ('email', 'phone', 'address') if contact.get(key)}
    return facts


def _snapshot(source):
    return {'id': source.get('id'), 'document_id': source.get('document_id'), 'name': source['name'], 'item': source.get('item'),
            'url': source.get('url'), 'checked_at': source.get('checked_at'), 'facts': _facts(source)}


def _previous_answer(database, thread):
    return database.fetch_one("""SELECT id,reply,shareable,status,reply_content_json FROM specialist_chat_turns
        WHERE conversation_id=? AND case_context_id=? AND status IN ('local','succeeded') AND reply IS NOT NULL
        AND CASE WHEN json_valid(reply_content_json)
            THEN coalesce(json_extract(reply_content_json, '$.type'), '') <> 'research_note' ELSE 1 END
        ORDER BY rowid DESC LIMIT 1""", (thread['id'], thread['case_id']))


def _referenced_sources(prior, sources, case_id):
    """Resolve native identities; old native prose uses exact URL/check references only."""
    if not prior or prior['status'] != 'local' or prior['shareable']:
        return sources, False
    content = read_json(prior['reply_content_json'])
    if content:
        if not isinstance(content, dict) or content.get('type') != 'research_evidence' or content.get('version') != 1 or content.get('case_id') != case_id:
            raise ValueError('The saved evidence context is unavailable. Review the case sources.')
        try:
            refs = [source for group in content['groups'] for source in group['sources']]
            if any(not isinstance(ref.get('id'), str) or not isinstance(ref.get('snapshot_digest'), str) for ref in refs):
                raise ValueError('Invalid source reference')
        except (KeyError, TypeError, AttributeError, ValueError) as error:
            raise ValueError('The saved evidence references are unavailable. Review the case sources.') from error
        ids = [source['id'] for source in sources if source.get('id')]
        if len(ids) != len(set(ids)):
            raise ValueError('The current supplier source identities are ambiguous. Review the case sources.')
        current = {source.get('id'): source for source in sources if source.get('id')}
        selected = [current[ref['id']] for ref in refs if ref.get('id') in current
                    and json_digest(_snapshot(current[ref['id']])) == ref['snapshot_digest']]
        return selected, bool(content.get('support_changed')) or len(selected) != len(refs)
    refs = re.findall(r'^Source: (https://\S+) · checked ([^\n]+)$', prior['reply'], re.M)
    if not refs:
        return sources, False
    selected = []
    for url, checked_at in refs:
        matches = [source for source in sources if source.get('url') == url and source.get('checked_at') == checked_at]
        if len(matches) == 1:
            selected.append(matches[0])
    return selected, len(selected) != len(refs)


def _content(case, purpose, groups, online, prior, changed):
    payload_groups = []
    for item, sources in groups:
        rows = []
        for source in sources:
            if not source.get('id') or not source.get('url') or not source.get('checked_at'):
                continue  # Older registry projections still keep their complete plain reply.
            snapshot = _snapshot(source)
            rows.append({**snapshot, 'snapshot_digest': json_digest(snapshot)})
        payload_groups.append({'item': item, 'sources': rows})
    intros = {
        'refinement': 'Here is what the saved pages show for the revised request. Supplier fit remains open. The original brief is unchanged. No new search ran.',
        'availability': 'The checked pages do not confirm the requested quantity or timing. Any published rate is a guide, not a quote for your request.',
        'comparison': 'These are the supported leads for each item. The saved pages do not establish a best supplier.',
        'specification': 'Here is the published wording. A missing specification or warranty is unconfirmed. A listing alone cannot establish a match.',
        'rationale': 'Their checked pages match the items you asked for. Here is what supports including them.',
        'contacts': 'Here are the contact details from their checked pages.',
        'price': 'Here are the listed prices in the saved pages. Unlisted prices and price reasons remain unknown.',
        'delivery': 'Here is the published delivery and location evidence. It does not confirm availability for a particular date.',
    }
    partial = sum(s.get('kind') == 'partial' for _, rows in groups for s in rows)
    count = sum(len(rows) for _, rows in groups)
    summary = intros[purpose]
    if purpose != 'contacts':
        if not count:
            summary = ('I found no current page evidence for this question. ' +
                       ('Some public checks were incomplete.' if online.get('status') == 'partial' else 'Supplier fit remains open.'))
            if purpose == 'refinement':
                summary += ' Your proposed change is saved in chat. The brief and search are unchanged.'
        elif partial:
            if partial == count and purpose in ('delivery', 'availability'):
                summary = 'These pages mention some requested features. They do not confirm the full specification, quantity or timing.'
            elif partial == count and purpose in ('comparison','rationale','price'):
                summary = 'The pages support parts of your request. No complete match or comparable quote is confirmed.'
            else:
                summary += ' The excerpts below cover only part of your request.'
        reused = sum(bool(s.get('saved_page')) for _, rows in groups for s in rows)
        if reused:
            summary += f' This includes {reused} saved ' + ('page.' if reused == 1 else 'pages.')
        rates = sum(bool(s.get('comparison', {}).get('rate_note')) for _, rows in groups for s in rows)
        if rates and purpose in ('price','availability','comparison'):
            summary += f' {rates} ' + ('page gives a starting rate.' if rates == 1 else 'pages give starting rates.')
        if any(s.get('service') for _, rows in groups for s in rows):
            if purpose == 'delivery':
                summary = 'A published area does not confirm service at your location or availability for your time.'
            elif purpose in ('comparison','price','rationale','refinement'):
                summary += ' Availability for the requested time still needs supplier confirmation.'
        if any(s.get('broader_area') for _, rows in groups for s in rows):
            summary += ' UAE-wide results do not confirm delivery or service in your area.'
        if purpose == 'refinement' and count:
            summary += ' Ask the supplier to confirm the revised requirements and timing in writing.'
    return {'type': 'research_evidence', 'version': 1, 'case_id': case['id'], 'purpose': purpose,
            'context_turn_id': prior['id'] if prior else None, 'support_changed': changed,
            'intro': summary, 'boundary': _BOUNDARY, 'groups': payload_groups,
            'scope_basis': online.get('basis')}


def _comparison_text(groups):
    """Preserve the previous saved wording; structured views use the same native facts."""
    lines = ['These saved pages support a shortlist, not a proven best supplier. '
             'They do not establish comparative quality, cheapest price or fastest delivery.']
    for item, matches in groups:
        lines.extend(['', f'**{item}**'])
        if not matches:
            lines.append('No current checked supplier page for this item. Saved matches and search links alone cannot establish fit.')
            continue
        for source in matches:
            facts = source['comparison']
            lines.append(f"- **{source['name']}**")
            lines.extend(f"{label}: {facts.get(key) or unknown}" for key, label, unknown in (
                ('offering', 'Products', 'Not established by the checked page'),
                ('area', 'Area', 'Not established by the checked page'),
                ('delivery', 'Delivery', 'Not established by the checked page'),
                ('price', 'Listed price', 'Not listed on the checked page'),
            ))
            lines.append(f"Source: {source['url']} · checked {source['checked_at']}")
        lines.append('One checked lead; no supplier comparison establishes a winner.' if len(matches) == 1
                     else 'No comparable qualified offers here establish a winner between these leads.')
    lines.extend(['', 'Confirm the required quantity, specifications and delivery deadline, then review supplier fit '
                  'and comparable offers before final selection. This reply only reads saved evidence.'])
    return '\n'.join(lines)


def _focus_items(message, items):
    """Resolve an explicit item by its distinctive words, never its order in a list."""
    def tokens(value):
        return {word.removesuffix('s') for word in re.findall(r"[\w-]+", value.casefold()) if len(word) > 2}
    terms = tokens(message)
    labels = [(item, tokens(item)) for item in items]
    return {item for item, words in labels if any(
        sum(word in other for _, other in labels) == 1 for word in terms & words)}


def _topics(message):
    """Use the buyer's terms and keep separate conditions separate."""
    terms = {}
    for question in re.split(r'[.?!;]', message):
        marker = _MENTION.search(question) or re.search(r"\b(?:they|it) \w+ (?=our |my |a |an )", question, re.I)
        if not marker:
            continue
        for fragment in re.split(r',|\s+(?:and|or|plus)\s+', question[marker.end():].strip(), flags=re.I):
            topic = re.split(r'\s+(?:for|in|at|on|with|by|before|after)\s+', fragment.strip(), maxsplit=1, flags=re.I)[0]
            topic = re.sub(r'^(?:(?:an?|the|our|their|my|both|also)\s+)+', '', topic, flags=re.I).strip()
            if not topic or len(topic.split()) > 6 or len(topic) > 70 or re.search(
                    r"\b(?:they|it|them|i|we|that|these|those|which|actually|deliver|ship|can|do|is|are|does)\b", topic, re.I):
                continue
            if _INSTALL.search(topic):
                terms['installation'] = _INSTALL
            else:
                terms[topic.casefold()] = re.compile(r'(?<!\w)' + re.escape(topic) + r'(?!\w)', re.I)
    if _INSTALL.search(message):
        terms['installation'] = _INSTALL
    return terms


def _answer_focus(message, purpose, groups):
    """Describe only what the displayed, bound passages say. Never infer a term from a supplier name."""
    if purpose == 'availability' and re.search(r'\b(?:minimum order|lead time)\b', message, re.I):
        return 'Check the minimum order and lead time directly before relying on a listing.'
    if purpose == 'comparison' and _COMBINED.search(message):
        return 'These listings do not confirm one supplier can fulfil the whole order. Check each item separately.'
    if purpose in ('price', 'availability') and re.search(r'\b(?:per|each|included|includes?)\b', message, re.I):
        return 'Verify the price unit and any delivery fee before using a listed amount as the order total.'
    if purpose not in {'specification', 'delivery', 'rationale'}:
        return ''
    topics = _topics(message)
    if len(topics) > 8:
        return 'Please check the requirements in smaller groups so each can be tied to its wording.'
    answers = []
    for topic, pattern in topics.items():
        matches = []
        for _, pages in groups:
            for page in pages:
                facts = _facts(page)
                wording = [facts.get(key) for key in ('offering', 'area', 'delivery')]
                wording.extend(facts.get('excerpts', []))
                if any(part and pattern.search(part) for part in wording):
                    matches.append(page['name'])
        if matches:
            answers.append(f'“{topic}” is mentioned by ' + ', '.join(dict.fromkeys(matches)) + '.')
        else:
            answers.append(f'The displayed wording leaves “{topic}” unconfirmed.')
    return '\n'.join(answers)


def reply(repository, actor, thread, message):
    purpose = _purpose(message) if thread['capability'] == 'research' else None
    if not purpose:
        return None
    if not thread['case_id']:
        if purpose not in ('comparison', 'contacts') or (purpose == 'comparison' and not _QUESTION.fullmatch(message.strip())):
            return None  # No case to supply a referent. The existing chat handles advice and pasted text.
        return {'reply': 'Tell me which suppliers you mean, or open their saved Research case.' if purpose == 'contacts'
                else 'Open the suppliers’ saved Research case so I can compare its checked evidence.'}
    from saqr.workflows import research_online

    database = repository.database
    with database.read_snapshot() as connection:
        case = repository.get_case_view(thread['case_id'])
        online = research_online.project(repository, case, actor) or {}
        saved = research_online.saved_pages(repository, case, actor, online)
        prior = _previous_answer(database, thread)
        explicit_reference = re.search(r'\b(?:supplier|suppliers|vendor|vendors|shortlist|selection|choice|options)\b', message, re.I)
        # The first result cards come from the case, not a specialist turn. Later answers
        # remain pinned to their own snapshots. An unrelated conversation breaks that link.
        displayed = bool(saved or online.get('sources') or online.get('partial_sources') or online.get('checks')
                         or online.get('status') in {'running', 'completed', 'blocked', 'partial'})
        if not explicit_reference and not _CONTACT.fullmatch(message.strip()) and not _QUESTION.fullmatch(message.strip()):
            if purpose != 'refinement' and ((prior and (prior['status'] != 'local' or prior['shareable']))
                                            or (not prior and not displayed)):
                return None
        if not saved and not prior and online.get('status') == 'running' and not online.get('sources') and not online.get('partial_sources'):
            return {'reply': 'The page checks are still running. No supplier has been confirmed yet. I’ll keep the results here as they arrive.'}
        goal = workspace(database, case['id'])
        original = goal['original_goal'] if goal else case['description']
        items = case_items(connection, case['id'], original)
        # Older single-scope cases predate literal item receipts. Their existing
        # native online scope supplies the bound label; never infer a new item.
        if items == [original] and online.get('scope'):
            items = [online['scope']]
        # The native projection already checks source/access/currentness. Do not turn
        # discovery links, saved matches awaiting review or registry listings into fit.
        sources = [source for source in online.get('sources', []) if source.get('kind') in (
            {'supplier', 'register'} if purpose == 'contacts' else {'supplier'})]
        if purpose != 'contacts':
            sources.extend(s for s in online.get('partial_sources', []) if s.get('kind') == 'partial')
        saved = [s for s in saved if purpose != 'contacts' or s['kind'] == 'supplier']
        focus = _focus_items(message, items) if purpose not in {'comparison', 'contacts', 'refinement'} else set()
        available = sources + saved
        sources, changed = _referenced_sources(prior, available, case['id'])
        # A named different item can use its own case sources. A pronoun stays
        # pinned to the answer, and changed evidence never gets a substitute.
        if focus and prior and not changed and not re.search(r'\b(?:those|these|they|them|their|either)\b', message, re.I):
            previous = {g['item'] for g in (read_json(prior['reply_content_json']) or {}).get('groups', [])}
            if previous:
                sources.extend(s for s in available if s.get('item') in focus - previous)
        # Keep pronouns pinned. A new comparison of the case can include additional
        # eligible saved pages, but never replace changed or missing support.
        refresh = purpose in {'comparison', 'refinement'} and not re.search(
            r'\b(?:their|them|they|these|those|both|either)\b', message, re.I)
        if prior and not changed and (refresh or _SAVED_PAGES.search(message)):
            included = {s['id'] for s in sources}
            sources.extend(s for s in saved if s['id'] not in included)
        if purpose == 'contacts':
            groups = [('Supplier contacts', sources)]
        else:
            sources = [s for s in sources if s.get('url') and s.get('checked_at')
                       and (s.get('comparison') or (s.get('kind') == 'partial' and s.get('excerpts')))]
            groups = []
        for item in items if purpose != 'contacts' else []:
            if focus and item not in focus:
                continue
            seen, matches = set(), []
            for source in sources:
                if str(source.get('item') or '').casefold() != item.casefold() and not (
                        len(items) == 1 and not source.get('item')):
                    continue
                identity = source.get('document_id') or source.get('id') or source['url']
                if identity in seen:
                    continue
                seen.add(identity)
                matches.append(source)
            groups.append((item, matches))

        content = _content(case, purpose, groups, online, prior, changed)
        focus_answer = _answer_focus(message, purpose, groups)
        if focus_answer:
            content['intro'] = focus_answer + '\n\n' + content['intro']
        if purpose == 'refinement':
            preview = research_memory.preview(database, thread, message)
            if preview:
                content['intro'] = preview + '\n\n' + content['intro']
        if purpose == 'specification' and any(rows for _, rows in groups):
            request = research_memory.details(database, thread)
            if request and not request[1] and (not focus_answer or re.search(r'\b(?:pack|size|weight|volume)\b', message, re.I)):
                content['intro'] += ' ' + research_memory.check_sizes(request[0], groups)
        if purpose == 'comparison' and not focus_answer and all(
                not s.get('saved_page') and not s.get('service') and s['kind'] != 'partial' and not s['comparison'].get('rate_note')
                for _, rows in groups for s in rows):
            text = _comparison_text(groups)
        elif purpose == 'contacts':
            text = '\n'.join(f"- {source['name']} · " + (' · '.join(str(value) for key, value in
                (_facts(source).get('contact') or {}).items() if key in {'email','phone'})
                or 'No email or phone in the checked page. Use Supplier page in the comparison.') for source in sources)
            if not sources:
                text = 'There are no checked supplier contacts in this case yet. The sources and any required next step are in Research details.'
        else:
            lines = [content['intro']]
            for group in content['groups']:
                lines.extend(['', '**' + group['item'] + '**'])
                if not group['sources']:
                    lines.append('No current checked page supports this item in the referenced answer.')
                for source in group['sources']:
                    facts = source['facts']
                    lines.append('- **' + source['name'] + '**')
                    if facts.get('saved_page'):
                        lines.append('From the saved public pages in this case.')
                        if facts.get('broader_area'):
                            lines.append('UAE-wide page. Local service and delivery are unconfirmed.')
                    if facts.get('partial'):
                        lines.append('Partial match only. These excerpts may describe different options.')
                        lines.extend(facts['excerpts'])
                    if not facts.get('partial') and (purpose in {'rationale', 'specification'} or purpose == 'delivery' or facts.get('service')):
                        lines.append('The checked page lists: ' + (facts.get('offering') or 'Product match not established.'))
                    for key, label in (('area','Area'),('delivery','Delivery'),('price','Listed price')):
                        if key == 'delivery' and facts.get('service'):
                            lines.append('Availability: Unconfirmed')
                            continue
                        if key == 'price' and facts.get('rate_note') and purpose != 'delivery':
                            lines.append('Published rate wording: ' + facts['rate_note'])
                            if not facts.get('price'):
                                continue
                        if purpose == 'price' and key != 'price' or purpose == 'delivery' and key == 'price':
                            continue
                        lines.append(label + ': ' + (facts.get(key) or 'Not established by the checked page'))
                    lines.append('Source: ' + source['url'] + ' · checked ' + source['checked_at'])
            lines.extend(['', _BOUNDARY])
            text = '\n'.join(lines)
        if changed:
            text = 'Some support from the earlier answer changed or is unavailable. No replacement supplier was inferred.\n\n' + text
        # Include immutable source identities and the exact projected support, not only
        # display text, so an equal-looking replacement cannot pass a late recheck.
        structured = sum(len(group['sources']) for group in content['groups']) == sum(len(rows) for _, rows in groups)
        return {'reply': text, **({'content': content} if structured else {}), 'evidence_digest': json_digest({
            'case_id': case['id'], 'requirement_version': case['active_requirement_version'],
            'basis': online.get('basis'), 'groups': groups,
        })}
