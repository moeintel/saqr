"""Question-led passages from already permission-filtered research sources."""
import re


def passages(text, size=2200):
    for offset in range(0, len(text), size - 400):
        yield offset, text[offset:offset + size]


def select_passages(database, case_id, sources, question, limit=5):
    terms = list(dict.fromkeys(re.findall(r'[^\W_]{3,}', question.lower(), re.UNICODE)))[:32]
    by_id = {source['id']: source for source in sources}
    with database.transaction() as connection:
        connection.execute('DELETE FROM research_passages WHERE case_id=?', (case_id,))
        connection.executemany('INSERT INTO research_passages(case_id,source_id,locator,passage) VALUES (?,?,?,?)',
            ((case_id, source['id'], str(offset), passage) for source in sources
             if not source.get('expired') for offset, passage in passages(source['text'])))
        rows = []
        if terms:
            query = ' OR '.join('"' + term.replace('"', '""') + '"' for term in terms)
            rows = connection.execute('SELECT source_id,locator,passage FROM research_passages WHERE research_passages MATCH ? AND case_id=? ORDER BY bm25(research_passages),rowid DESC LIMIT ?',
                                      (query, case_id, limit)).fetchall()
    order = {source['id']: index for index, source in enumerate(sources)}
    rows = sorted(rows, key=lambda row: (order[row['source_id']], int(row['locator'])))
    selected = [{**{key: value for key, value in by_id[row['source_id']].items() if key not in {'text', 'original_text'}},
                 'text': row['passage'], 'locator': 'characters ' + row['locator']} for row in rows]
    if not selected:
        selected = [{**{k: v for k, v in source.items() if k not in {'text', 'original_text'}},
                     'text': source['text'][:2200], 'locator': 'characters 0'} for source in sources[-limit:] if not source.get('expired')]
    return selected
