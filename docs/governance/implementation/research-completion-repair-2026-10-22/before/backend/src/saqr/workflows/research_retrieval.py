"""Question-led passages from already permission-filtered research sources."""
import re
from saqr.workflows.research_methods import evidence_reference


class ResearchContextLimit(ValueError):
    """Essential research context cannot fit the existing input allowance."""


def passages(text, size=2200):
    for offset in range(0, len(text), size - 400):
        yield offset, text[offset:offset + size]


def compact_receipt(receipt):
    if not receipt:return None
    return {'context_binding':receipt['context_binding'],'context_selection':receipt['context_selection'],
        'pools':{key:{'status':pool['status'],'records_returned':pool['records_returned'],'cutoff':pool['cutoff'],
            **{k:v for k,v in (pool.get('retrieval') or {}).items() if k in {'actual_method','requested_method','fallback_reason','context_policy','coverage'}},
            **({'reranking':{k:v for k,v in pool['retrieval']['reranking'].items() if k in {'requested_stage','actual_stage','reason','known_pairs','uncertain_pairs','wall_ms'}}} if (pool.get('retrieval') or {}).get('reranking') else {})}
            for key,pool in receipt['pools'].items()},'limitation':receipt['limitation'],
        **({'requirement_screening':receipt['requirement_screening']} if receipt.get('requirement_screening') else {})}


def select_passages(database, case_id, sources, question, limit=5, pinned=(), retrieval_action_id=None, compact_contained=False):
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
    fields = {'retrieval_ref','bm25_rank','directory_record_id', 'directory_binding', 'directory_actor_id', 'directory_case_id', 'directory_kind', 'directory_scope', 'id', 'url', 'title', 'type', 'retrieved_at', 'valid_until', 'evidence_status',
              'supplier_name', 'supplier_website', 'request_conditions_match', 'source_family',
              'discovery_route','checked_at','index_document_id','index_content_hash'}
    selected = [{**{key: value for key, value in by_id[row['source_id']].items() if key in fields},
                 'text': row['passage'], 'locator': 'characters ' + row['locator']} for row in rows]
    if retrieval_action_id:
        # Use only this checkpoint's exact native winning windows, never an older query's winners.
        current=[]
        for source in sources:
            if source.get('expired') or source.get('retrieval_action_id')!=retrieval_action_id:continue
            window=source.get('retrieval_passage')
            if not window:continue
            a,b=window['start'],window['end']
            if a<0 or b<=a or source['text'][a:b]!=window['text']:
                raise ValueError('Retrieved source window no longer matches its original text')
            current.append({**{k:v for k,v in source.items() if k in fields},'text':window['text'],'locator':f'characters {a}:{b}'})
        private=[s for s in current if s.get('directory_record_id')]
        public=[s for s in current if s.get('index_document_id')]
        other=[s for s in current if s not in private and s not in public]
        # Keep both pools represented under the unchanged five-passage allowance.
        selected=private[:max(2,limit-len(public))]
        selected+=public[:limit-len(selected)]
        selected+=other[:limit-len(selected)]
    if not selected:
        selected = [{**{k: v for k, v in source.items() if k in fields},
                     'text': source['text'][:2200], 'locator': 'characters 0'} for source in sources[-limit:] if not source.get('expired')]
    # Pin active claims/conflicts first, without truncating an essential quotation.
    required = []
    for item in pinned:
        source = by_id.get(item['source_id'])
        if not source or source.get('expired') or item['passage'] not in source['text']:
            raise ValueError('Pinned evidence is missing or stale')
        required.append({**{k: v for k, v in source.items() if k in fields},
                         'text': item['passage'], 'locator': 'retained exact quotation'})
    candidates = required + selected
    if compact_contained:
        # A containing exact passage represents the smaller quote without
        # joining text, changing its source, or losing a required qualification.
        packed, seen = [], set()
        by_source = {}
        for item in candidates:
            by_source.setdefault(item['id'], {}).setdefault(item['text'], item)
        required_keys = set()
        for index, item in enumerate(candidates):
            enclosing = max((other for other in by_source[item['id']].values() if item['text'] in other['text']),
                            key=lambda other: len(other['text']))
            key = (enclosing['id'], enclosing['text'])
            if index < len(required): required_keys.add(key)
            if key not in seen: packed.append(enclosing); seen.add(key)
        if len(required_keys) > limit:
            raise ResearchContextLimit('Essential correction quotations exceed the passage allowance')
        candidates = packed
    result, seen = [], set()
    for item in candidates:
        key = (item['id'], item['text'])
        if key in seen: continue
        if len(result) >= (limit if compact_contained else max(limit, len(required))): break
        item['evidence_ref'] = evidence_reference(by_id[item['id']], item['text'])
        result.append(item); seen.add(key)
    return result
