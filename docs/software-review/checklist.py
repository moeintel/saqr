"""Render the adopted master checklist without shortening its current items."""
from html import escape


def _text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'Complete checklist requires {key}')
    return escape(value)


def _table(headings, rows):
    return ('<div class="gate-scroll" tabindex="0"><table class="source-comparison project-table">'
            '<thead><tr>' + ''.join('<th scope="col">' + escape(x) + '</th>' for x in headings) +
            '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def complete_current_checklist(status):
    """Absent data preserves earlier editions; incomplete adopted data fails closed.

    Current Done/Remaining records come from the one canonical master projection.
    The seven project groups and 17 delivery areas remain the status's existing
    authoritative records, rather than a second hand-maintained plan.
    """
    checklist = status['current_sprint'].get('full_checklist')
    if checklist is None:
        return ''
    if checklist.get('schema_version') != 'software-review-current-checklist-v1':
        raise ValueError('The complete current checklist schema is unavailable')
    sections = [checklist.get('done'), checklist.get('remaining')]
    if any(not isinstance(rows, list) or not rows for rows in sections):
        raise ValueError('Complete current Done and Remaining records are required')
    ids = [row.get('id') for rows in sections for row in rows]
    if any(not isinstance(value, str) or not value.strip() for value in ids) or len(set(ids)) != len(ids):
        raise ValueError('Every current checklist item needs one unique ID')
    groups, areas = status['remaining_groups'], status['delivery_areas']
    if len(groups) != 7 or len({row['id'] for row in groups}) != 7:
        raise ValueError('All seven current project groups are required')
    if len(areas) != 17 or len({row['area'] for row in areas}) != 17:
        raise ValueError('All 17 current delivery areas are required')

    done = []
    for row in checklist['done']:
        evidence = row.get('evidence')
        if not isinstance(evidence, list) or not evidence:
            raise ValueError('Every completed item needs its recorded evidence')
        links = []
        for source in evidence:
            href = source.get('href', '')
            if not (href.startswith(('/api/documentation/', '/src/')) or
                    href.startswith('https://github.com/moeintel/saqr/')):
                raise ValueError('Checklist evidence must use an explicit public source link')
            links.append('<a href="' + escape(href, quote=True) + '">' + _text(source, 'label') + '</a>')
        done.append('<tr data-current-checklist-item="' + _text(row, 'id') + '"><th scope="row">' +
                    _text(row, 'item') + '</th><td>' + _text(row, 'outcome') + '</td><td>' +
                    ' · '.join(links) + '</td></tr>')
    remaining = [
        '<tr data-current-checklist-item="' + _text(row, 'id') + '"><th scope="row">' +
        _text(row, 'item') + '</th><td>' + _text(row, 'current') + '</td><td>' +
        _text(row, 'next_action') + '</td><td>' + _text(row, 'required_evidence') + '</td></tr>'
        for row in checklist['remaining']
    ]
    group_rows = [
        '<tr data-current-project-group="' + _text(row, 'id') + '"><th scope="row">' +
        _text(row, 'title') + '</th><td>' + _text(row, 'missing') + '</td><td>' +
        _text(row, 'next_action') + '</td><td>' + _text(row, 'required_gate_evidence') + '</td></tr>'
        for row in groups
    ]
    area_rows = [
        '<tr data-current-delivery-area="' + _text(row, 'area') + '"><th scope="row">' +
        _text(row, 'area') + '</th><td>' + _text(row, 'status') + '<p>' +
        _text(row, 'limit') + '</p></td><td>' + _text(row, 'next_action') + '</td><td>' +
        _text(row, 'required_gate_evidence') + '</td></tr>' for row in areas
    ]
    return ('<section class="article-section" id="complete-current-checklist"><h2>Complete current checklist</h2>'
            '<p>Every current item below comes from the single master checklist and its status projection. '
            'The overview is a summary; this table keeps the full actions and required evidence.</p>'
            '<h3>Done · recorded scope and evidence</h3>' + _table(['Item', 'Recorded outcome', 'Evidence'], done) +
            '<h3>Remaining · current actions</h3>' +
            _table(['Item', 'Current position', 'Next action', 'Required evidence'], remaining) +
            '<h3>All seven open project groups</h3>' +
            _table(['Group', 'What is missing', 'Next action', 'Required evidence'], group_rows) +
            '<h3>All 17 delivery and evaluation areas</h3>' +
            _table(['Area', 'Current position and limit', 'Next action', 'Required evidence'], area_rows) +
            '<p class="small">Dated programme history: the 26 November F01–F56 records, 32 architecture '
            'decisions, 19 cleanup dispositions and six release gates retain their original meanings. '
            'They are preserved history, not today’s unfinished tasks or new acceptance evidence.</p></section>')
