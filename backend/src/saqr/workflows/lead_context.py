"""Permitted Lead inputs. Derived private material never becomes buyer input by relabelling it."""
from saqr.contracts.roles import capability_of
from saqr.storage.database import read_json
from saqr.storage.working_brief import WorkingBrief


def buyer_context(repository, case_id):
    brief = WorkingBrief(repository).projection(case_id)
    versions = repository.database.fetch_all(
        'SELECT version,facts_json FROM working_brief_versions WHERE case_id=? ORDER BY version', (case_id,))
    history = {row['version']: read_json(row['facts_json'], []) for row in versions}

    def safe(fact, version, visited=frozenset()):
        identity = (version, fact['key'])
        if identity in visited or not fact.get('sources'):
            return False
        visited = visited | {identity}
        try:
            with repository.database.read_snapshot() as con:
                WorkingBrief(repository)._sources(con, {'case_id': case_id, 'original_goal': brief['original_goal']}, fact)
        except (ValueError, KeyError, TypeError):
            return False
        for source in fact['sources']:
            kind = source['kind']
            if kind in {'goal', 'statement'}:
                continue  # Exact native buyer input; not imported evidence.
            if kind == 'document':
                doc = repository.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?', (source['id'], case_id))
                if doc and capability_of(doc) == 'brief':
                    continue
            if kind == 'answer':
                # Answering a private-derived question does not declassify its lineage.
                questions = repository.database.fetch_all(
                    'SELECT * FROM working_question_versions WHERE case_id=? AND question_id=? AND draft_version<?',
                    (case_id, source['id'], version))
                originals = [(row['draft_version'], next((f for f in history.get(row['draft_version'], [])
                              if f['key'] == read_json(row['detail_json'])['fact_key']), None)) for row in questions]
                if originals and all(original and safe(original, v, visited) for v, original in originals):
                    continue
            # Native adopted requirements and evidence stay local until their
            # original disclosure lane is established; confirmation is not that proof.
            return False
        return True

    facts = {fact['key']: fact for fact in brief['facts']}
    allowed = {key for key, fact in facts.items() if safe(fact, brief['draft_version'])}
    questions = []
    for question in brief['questions']:
        if question['status'] != 'open' or question['fact_key'] not in allowed:
            continue
        lineage = repository.database.fetch_all(
            'SELECT draft_version,detail_json FROM working_question_versions WHERE case_id=? AND question_id=?',
            (case_id, question['id']))
        if all(any(f['key'] == read_json(row['detail_json'])['fact_key'] and safe(f, row['draft_version'])
                   for f in history.get(row['draft_version'], [])) for row in lineage):
            questions.append(question['text'])
    constraints = [fact['requirement'] for key, fact in facts.items()
                   if key in allowed and fact['state'] == 'confirmed' and fact.get('requirement')]
    return brief, constraints, sorted(set(questions))
