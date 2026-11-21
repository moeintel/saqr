"""Local comparison of current checked Research pages, without ranking or dispatch."""
import re

from saqr.storage.database import json_digest, read_json
from saqr.storage.working_brief import workspace
from saqr.workflows.research_subject import case_items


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


def _purpose(message):
    """Classify an evidence question, never an instruction to acquire or send."""
    text = message.strip().casefold().replace('’', "'")
    words = set(re.findall(r"[a-z]+", text))
    if _CONTACT.fullmatch(text):
        return 'contacts'
    if _QUESTION.fullmatch(text):
        return 'comparison'
    if re.match(r'^(?:please\s+)?(?:send|email|contact|call|find|search|source|buy|purchase|order|i need|i want|we need|we want)\b', text):
        return None
    referenced = bool(words & {'these', 'those', 'them', 'their', 'they', 'its'}) or bool(
        re.search(r'\b(?:this|that) (?:supplier|vendor|option)|\b(?:the|your) (?:shortlist|selection|choice)', text))
    if not referenced:
        return None
    if words & {'contact', 'contacts', 'phone', 'email', 'whatsapp'}:
        return 'contacts'
    if words & {'price', 'prices', 'pricing', 'cost', 'costs', 'expensive'}:
        return 'price'
    if words & {'delivery', 'deliver', 'shipping', 'location', 'locations', 'where', 'area'}:
        return 'delivery'
    if words & {'why', 'reason', 'reasons', 'basis', 'evidence', 'supports', 'support', 'fit', 'match', 'matches', 'included', 'selected', 'chosen', 'chose'}:
        return 'rationale'
    if words & {'compare', 'comparison', 'best', 'better', 'cheapest', 'fastest', 'choose', 'recommend'}:
        return 'comparison'
    return None


def _facts(source):
    comparison = source.get('comparison') or {}
    facts = {key: comparison[key] for key in ('offering', 'area', 'delivery', 'price') if comparison.get(key)}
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
        'comparison': 'These are the supported leads for each item. The saved pages do not establish a best supplier.',
        'rationale': 'Their checked pages match the items you asked for. Here is what supports including them.',
        'contacts': 'Here are the contact details from their checked pages.',
        'price': 'Here are the listed prices in the saved pages. Unlisted prices and price reasons remain unknown.',
        'delivery': 'Here is the published delivery and location evidence. It does not confirm availability for a particular date.',
    }
    return {'type': 'research_evidence', 'version': 1, 'case_id': case['id'], 'purpose': purpose,
            'context_turn_id': prior['id'] if prior else None, 'support_changed': changed,
            'intro': intros[purpose], 'boundary': _BOUNDARY, 'groups': payload_groups,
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


def reply(repository, actor, thread, message):
    purpose = _purpose(message) if thread['capability'] == 'research' else None
    if not purpose:
        return None
    if not thread['case_id']:
        return {'reply': 'Tell me which suppliers you mean, or open their saved Research case.' if purpose == 'contacts'
                else 'Open the suppliers’ saved Research case so I can compare its checked evidence.'}
    from saqr.workflows import research_online

    database = repository.database
    with database.read_snapshot() as connection:
        case = repository.get_case_view(thread['case_id'])
        online = research_online.project(repository, case, actor) or {}
        prior = _previous_answer(database, thread)
        explicit_reference = re.search(r'\b(?:supplier|suppliers|vendor|vendors|shortlist|selection|choice|options)\b', message, re.I)
        if purpose != 'comparison' and not explicit_reference and not _CONTACT.fullmatch(message.strip()) and (
                not prior or prior['status'] != 'local' or prior['shareable']):
            return None  # A bare pronoun after unrelated model chat has no native evidence referent.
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
        sources, changed = _referenced_sources(prior, sources, case['id'])
        if purpose == 'contacts':
            groups = [('Supplier contacts', sources)]
        else:
            sources = [source for source in sources if source.get('url') and source.get('comparison') and source.get('checked_at')]
            groups = []
        for item in items if purpose != 'contacts' else []:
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
        if purpose == 'comparison':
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
                    if purpose == 'rationale':
                        lines.append('The checked page lists: ' + (facts.get('offering') or 'Product match not established.'))
                    for key, label in (('area','Area'),('delivery','Delivery'),('price','Listed price')):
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
