"""Local comparison of current checked Research pages, without ranking or dispatch."""
import re

from saqr.storage.database import json_digest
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


def reply(repository, actor, thread, message):
    """Only direct references to this shortlist enter the native evidence path."""
    if thread['capability'] != 'research' or not _QUESTION.fullmatch(message.strip()):
        return None
    if not thread['case_id']:
        return {'reply': 'Open the suppliers’ saved Research case so I can compare its checked evidence.'}
    from saqr.workflows import research_online

    database = repository.database
    with database.read_snapshot() as connection:
        case = repository.get_case_view(thread['case_id'])
        online = research_online.project(repository, case, actor) or {}
        goal = workspace(database, case['id'])
        original = goal['original_goal'] if goal else case['description']
        items = case_items(connection, case['id'], original)
        # Older single-scope cases predate literal item receipts. Their existing
        # native online scope supplies the bound label; never infer a new item.
        if items == [original] and online.get('scope'):
            items = [online['scope']]
        # The native projection already checks source/access/currentness. Do not turn
        # discovery links, saved matches awaiting review or registry listings into fit.
        sources = [source for source in online.get('sources', [])
                   if source.get('kind') == 'supplier' and source.get('url')
                   and source.get('comparison') and source.get('checked_at')]
        groups = []
        for item in items:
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
        # Include immutable source identities and the exact projected support, not only
        # display text, so an equal-looking replacement cannot pass a late recheck.
        return {'reply': '\n'.join(lines), 'evidence_digest': json_digest({
            'case_id': case['id'], 'requirement_version': case['active_requirement_version'],
            'basis': online.get('basis'), 'groups': groups,
        })}
