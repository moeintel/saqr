"""Versioned case proposals and exact buyer commands; no models or worker dispatch."""
import sqlite3
import re
from decimal import Decimal
from saqr.contracts.money import (BUDGET_KEYS, admitted, decimal_string, currency_code, source_amount,
                                  MoneyError, restore_legacy_values)
from contextlib import nullcontext
from datetime import UTC, datetime, timedelta

from saqr.contracts.goal_first import AdoptCase, Answer, Confirm, ConfirmationProposal, DraftPatch, Statement, Fact, brief_context, MAX_WORKING_FACTS
from saqr.contracts.schemas import RequirementInput
from saqr.contracts.roles import capability_of
from saqr.controls.access import AccessService
from saqr.controls.operations import actor_for
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id


class BriefConflict(ValueError):
    """A rejected CAS or reused command key leaves all saved state intact."""


def quoted_number(value, passage):
    """Whole numerals or standalone small English cardinals; never infer units."""
    tokens = re.finditer(r'(?<![\w.+−-])(?<!\d,)[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?!\w|[.,]\d)', passage)
    expected = Decimal(str(value))
    if any(Decimal(token[0].replace(',', '').replace('−', '-')) == expected for token in tokens):
        return True
    words = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
    compounds = set(words + 'twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion point minus negative plus and'.split())
    # Only complete standalone cardinals are supported here. Never match four
    # within forty-four, four hundred, minus four or four point five. More
    # complex written numbers retain their exact text instead of guessed rules.
    for match in re.finditer(r'(?<![\w−-])(?:'+'|'.join(words)+r')(?![\w−-])', passage, re.I):
        before = re.search(r'(\w+)\s*$', passage[:match.start()])
        after = re.match(r'\s*(\w+)', passage[match.end():])
        if any(neighbour and neighbour[1].casefold() in compounds for neighbour in (before, after)):
            continue
        if Decimal(words.index(match[0].casefold())) == expected:
            return True
    return False


def workspace(database, case_id, connection=None):
    try:
        row = (connection.execute('SELECT * FROM working_briefs WHERE case_id=?', (case_id,)).fetchone()
               if connection else database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case_id,)))
        return dict(row) if row else None
    except sqlite3.OperationalError as exc:
        if 'no such table' not in str(exc):
            raise
        return None  # Historical migration fixtures have no new-mode state.


def material_binding(database, case_id):
    state = workspace(database, case_id)
    if not state:
        return None
    draft = database.fetch_one('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=?',
                               (case_id, state['draft_version']))
    questions = database.fetch_all('SELECT question_id,version,status,detail_json FROM working_question_versions WHERE case_id=? ORDER BY question_id,version', (case_id,))
    statements = database.fetch_all('SELECT id,body,created_by FROM working_statements WHERE case_id=? ORDER BY rowid', (case_id,)) if database.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='working_statements'") else []
    return dict(mode=state['mode'], original_goal=state['original_goal'], goal_origin=read_json(state['goal_origin_json']),
                draft_version=state['draft_version'], confirmed_requirement_version=state['confirmed_requirement_version'],
                facts=read_json(draft['facts_json']), questions=questions, statements=statements,
                **({key: state[key] for key in ('input_state', 'input_version', 'input_manifest_json', 'control_state')}
                   if 'input_state' in state else {}))


def full_context_fingerprint(repository, case_id):
    """Every working input remains bound to model permission/proposal staleness."""
    return json_digest({'native': repository.context_fingerprint(case_id),
                        'working': material_binding(repository.database, case_id),
                        'control_version': (workspace(repository.database, case_id) or {}).get('control_version')})


def commercial_binding(database, case_id):
    """Unrelated buyer context is not a changed supplier-fit or offer criterion."""
    binding = material_binding(database, case_id)
    if binding is None:
        return None
    questions = {row['question_id']: row for row in binding['questions']}
    result = {'confirmed_requirement_version': binding['confirmed_requirement_version'],
            'control_version': (workspace(database, case_id) or {}).get('control_version'),
            'supplier_facts': [f for f in binding['facts'] if f['role'] == 'supplier_requirement'],
            'questions': [q for q in questions.values() if q['status'] == 'open' and
                          set(read_json(q['detail_json'])['blocks']) & {'qualify_supplier', 'draft_outreach', 'compare_offers'}]}
    from saqr.storage.document_coverage import status as coverage_status
    with database.read_snapshot() as con:
        coverage = coverage_status(con, case_id)
    if coverage['required']:
        result['document_coverage'] = coverage
    return result


def purchase_budget_aed(repository, case_id):
    brief = WorkingBrief(repository).projection(case_id)
    if not brief:
        return None
    budget = brief['context_fields']['purchase_budget']
    value = budget['value']
    if budget['status'] != 'known':
        return None
    if budget.get('value_type') == 'money':
        try:
            cap = decimal_string(value, usable=True, nonnegative=True)
        except ValueError:
            return None
        if budget.get('currency') != 'AED' or budget.get('unit') is not None or len(value.partition('.')[2]) > 2:
            return None
    elif type(value) not in (int, float) or value < 0:
        return None
    # All caps need shared total/comparison proof; legacy sources also retain
    # their original two-place lexical admission below.
    amount = r'(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?'
    quoted_aed = re.compile(rf'\bAED\s+({amount})(?!\w|[.,]\d)|(?<![\w.,+−-])({amount})\s+AED\b', re.I)
    try:
        cap = admitted(Decimal(str(value)))
        exact = format(cap, 'f')
        decimal_string(exact, usable=True, nonnegative=True)
    except ValueError:
        return None
    facts = [fact for fact in brief['facts'] if fact['id'] in budget['fact_ids']]
    for fact in facts:
        if budget.get('value_type') == 'money':
            try:
                Fact.model_validate({**fact, 'state':'proposed'})
            except ValueError:
                return None
        if fact['role'] != 'buyer_fact' or not any(
            source['kind'] in {'goal', 'statement', 'answer', 'document'}
            and (budget.get('value_type') == 'money' or
                 any(Decimal((match[1] or match[2]).replace(',', '')) == cap for match in quoted_aed.finditer(source['passage'])))
            for source in fact['sources']
        ):
            return None
        with repository.database.read_snapshot() as con:
            state = workspace(repository.database, case_id, con)
            if not state:
                return None
            try:
                WorkingBrief(repository)._sources(con, state, {**fact, 'value':exact,
                    'value_type':'money', 'currency':'AED', 'unit':None})
            except ValueError:
                return None
    return format(cap, 'f') if facts else None


def require_goal_open(repository, case_id, connection):
    state = workspace(repository.database, case_id, connection)
    if state:
        actor_for(repository, case_id)
        if state['control_state'] != 'active' or state['input_state'] != 'ready':
            raise BriefConflict('Case work is paused or selected inputs need settlement')
    return state


class WorkingBrief:
    def __init__(self, repository):
        self.repository = repository
        self.database = repository.database

    def initialize(self, connection, case_id, goal, actor):
        """Called only by explicit new-mode creation, in its existing transaction."""
        if not isinstance(goal, str) or not 3 <= len(goal.strip()) <= 10000:
            raise ValueError('Describe a meaningful sourcing goal')
        now = utc_now()
        connection.execute('INSERT INTO working_briefs(case_id,mode,original_goal,goal_origin_json,draft_version,confirmed_requirement_version,created_by,created_at,updated_at) VALUES (?,?,?,?,1,NULL,?,?,?)',
                           (case_id, 'goal_first_v1', goal.strip(), json_text({'kind': 'buyer_statement', 'passage': goal.strip()}), actor, now, now))
        connection.execute('INSERT INTO working_brief_versions VALUES (?,1,?,?,?)',
                           (case_id, '[]', actor, now))

    def adopt(self, case_id, payload, actor):
        """Explicit, version-bound adoption of native case state; never dispatch work.

        Existing requirements keep their original native version and provenance.
        Supplier evidence, questions, conversations and accounting are untouched.
        """
        body = AdoptCase.model_validate(payload).model_dump(mode='json')
        digest = json_digest({'kind': 'adopt', 'payload': body})
        with self.database.transaction() as con:
            case = self.repository.require_case(case_id)
            actor = actor_for(self.repository, case_id, actor)
            if not actor.startswith('fixture:'):
                access = AccessService(self.database)
                if not access.permits(access.get_principal(actor), 'case:control', case_id)[0]:
                    raise PermissionError('Current buyer control is required')
            old = con.execute('SELECT * FROM working_brief_commands WHERE case_id=? AND actor_id=? AND request_key=?',
                              (case_id, actor, body['request_key'])).fetchone()
            if old:
                if old['payload_digest'] != digest:
                    raise BriefConflict('This request key belongs to a different adoption')
                return read_json(old['result_json'])
            if workspace(self.database, case_id, con):
                raise BriefConflict('This case already has a working brief; reload its current state')
            if (case['status'] == 'stopped' or case['active_requirement_version'] != body['expected_native_requirement_version']
                    or case['active_authority_version'] != body['expected_authority_version']
                    or self.repository.context_fingerprint(case_id) != body['expected_context_fingerprint']):
                raise BriefConflict('The case changed. Review its current requirements and authority again.')
            from saqr.workflows.coordination import require_idle
            require_idle(self.repository, con, case_id)
            documents = con.execute('SELECT * FROM documents WHERE case_id=?', (case_id,)).fetchall()
            if len(documents) > 8:
                raise BriefConflict('This case exceeds the eight-document working-brief envelope; retain independent specialist use')
            if any(doc['extraction_status'] != 'extracted' for doc in documents):
                raise BriefConflict('Settle unreadable or pending documents before adopting this case')
            self.initialize(con, case_id, case['description'], actor)
            con.execute("UPDATE working_briefs SET input_state='ready',input_manifest_json=? WHERE case_id=?",
                        (json_text({'documents': [{'id': doc['id'], 'sha256': doc['sha256'],
                                                 'included': capability_of(dict(doc)) == 'brief'} for doc in documents],
                                    'failed_uploads': [], 'continued_without_failed': False}), case_id))
            version = case['active_requirement_version']
            requirements = self.repository.requirement_versions(case_id)[-1]['requirements']
            if len(requirements) > MAX_WORKING_FACTS:
                raise BriefConflict('This case exceeds the working-brief fact limit; retain independent specialist use')
            facts = []
            for rule in requirements:
                facts.append({'id': new_id('fact'), 'key': rule['key'], 'label': rule['label'],
                    'role': 'supplier_requirement', 'value': rule['value'], 'state': 'confirmed',
                    'origin': 'existing_record', 'requirement': rule,
                    **({'value_type':'money','currency':rule.get('currency'),'unit':rule.get('unit')} if rule.get('value_type')=='money' else {}),
                    'sources': [{'kind': 'requirement', 'id': f'{version}:{rule["key"]}',
                                 'passage': json_text(rule), 'page': None}]})
                # The adopted version must remain editable through the same
                # bounded native fact contract; never truncate an existing rule.
                Fact.model_validate({**facts[-1], 'state': 'proposed'})
            con.execute('UPDATE working_brief_versions SET facts_json=? WHERE case_id=? AND version=1',
                        (json_text(facts), case_id))
            con.execute('UPDATE working_briefs SET confirmed_requirement_version=?,goal_origin_json=? WHERE case_id=?',
                        (version if requirements else None, json_text({'kind': 'adopted_case',
                         'passage': case['description'], 'context_fingerprint': body['expected_context_fingerprint']}), case_id))
            run = con.execute('SELECT state_json FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
            if run:
                saved = read_json(run['state_json'], {})
                saved['entry_intent'] = 'specialist_task'
                con.execute("UPDATE case_runs SET state_json=?,status='needs_buyer',reason='Review a finite Lead scope or continue independently.',next_due_at=NULL WHERE case_id=?",
                            (json_text(saved), case_id))
            result = {'case_id': case_id, 'draft_version': 1, 'adopted_requirement_version': version,
                      'entry_intent': 'specialist_task'}
            con.execute('INSERT INTO working_brief_commands VALUES (?,?,?,?,?,?,?)',
                        (case_id, actor, body['request_key'], 'adopt', digest, json_text(result), utc_now()))
            self.repository._audit(con, case_id, actor, 'sourcing_goal_saved',
                                   {'mode': 'goal_first_v1', 'entry_intent': 'specialist_task', 'adopted': True})
            self.repository._audit(con, case_id, actor, 'working_brief_adopt', result)
            self.repository.record_agent_entry(con, case_id, 'brief', 'user_direct_existing', requirement_version=version)
            return result

    def _authorize(self, connection, case_id, actor, *, control=False):
        # The write lock prevents another writer revoking rights before commit.
        self.repository.require_case(case_id)
        case = connection.execute('SELECT * FROM cases WHERE id=?', (case_id,)).fetchone()
        if not case or case['status'] == 'stopped':
            raise BriefConflict('The buyer stopped this case')
        actor = actor_for(self.repository, case_id, actor)
        if not actor.startswith('fixture:'):
            access = AccessService(self.database)
            if not access.permits(access.get_principal(actor), 'case:control' if control else 'case:operate', case_id)[0]:
                raise PermissionError('Current buyer control is required')
        state = workspace(self.database, case_id, connection)
        if not state:
            raise ValueError('This command requires an explicit goal-first case')
        return actor, dict(case), state

    def _command(self, case_id, actor, kind, payload, apply, *, control=False, _connection=None, _precondition=None):
        body = payload.model_dump(mode='json')
        digest = json_digest({'kind': kind, 'payload': body})
        with (nullcontext(_connection) if _connection is not None else self.database.transaction()) as con:
            actor, case, state = self._authorize(con, case_id, actor, control=control)
            old = con.execute('SELECT * FROM working_brief_commands WHERE case_id=? AND actor_id=? AND request_key=?',
                              (case_id, actor, body['request_key'])).fetchone()
            if old:
                historical_digest = None
                if kind == 'delegate_case' and body.get('replaces_run_id') is None:
                    historical_digest = json_digest({'kind': kind, 'payload': {k: v for k, v in body.items() if k != 'replaces_run_id'}})
                if old['payload_digest'] not in {digest, historical_digest}:
                    raise BriefConflict('This request key belongs to a different command or payload')
                return read_json(old['result_json'])
            if _precondition is not None:
                _precondition()
            if state['draft_version'] != body['expected_draft_version']:
                raise BriefConflict('The working brief changed. Reload before applying your saved edit.')
            result = apply(con, actor, case, state, body)
            if kind != 'propose_confirmation':
                from saqr.workflows.goal_runner import queue_check
                queue_check(self.repository, con, case_id, actor)
            con.execute('INSERT INTO working_brief_commands VALUES (?,?,?,?,?,?,?)',
                        (case_id, actor, body['request_key'], kind, digest, json_text(result), utc_now()))
            self.repository._audit(con, case_id, actor, 'working_brief_' + kind,
                                   {'request_key': body['request_key'], 'result': result})
            return result

    def _facts(self, con, case_id, version):
        return read_json(con.execute('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=?', (case_id, version)).fetchone()[0])

    def _save(self, con, state, facts, actor, *, accepted_decision=None):
        version = state['draft_version'] + 1
        con.execute('INSERT INTO working_brief_versions VALUES (?,?,?,?,?)',
                    (state['case_id'], version, json_text(facts), actor, utc_now()))
        con.execute('UPDATE working_briefs SET draft_version=?,updated_at=? WHERE case_id=?', (version, utc_now(), state['case_id']))
        con.execute("UPDATE working_decisions SET status='stale',version=version+1,resolved_at=? WHERE case_id=? AND status='pending' AND (? IS NULL OR id!=?)",
                    (utc_now(), state['case_id'], accepted_decision, accepted_decision))
        return version

    def _sources(self, con, state, fact):
        money_sources = []
        for source in fact['sources']:
            native_money = False
            evidence_context = None
            kind, ident, passage = source['kind'], source['id'], source['passage']
            if kind == 'goal':
                text = state['original_goal'] if ident == state['case_id'] else ''
            elif kind == 'answer':
                row = con.execute('SELECT answer FROM unresolved_questions WHERE id=? AND case_id=?', (ident, state['case_id'])).fetchone()
                text = row[0] if row else ''
            elif kind == 'statement':
                row = con.execute('SELECT body FROM working_statements WHERE id=? AND case_id=?', (ident, state['case_id'])).fetchone()
                text = row[0] if row else ''
            elif kind == 'requirement':
                native_rule = next((rule for version in self.repository.requirement_versions(state['case_id'])
                             for rule in version['requirements']
                             if ident == f'{version["version"]}:{rule["key"]}'), None)
                text = json_text(native_rule) if native_rule else ''
                if fact.get('value_type') == 'money' and native_rule and passage == text:
                    basis = (fact.get('requirement') or {}).get('unit', fact.get('unit'))
                    native_money = native_rule.get('value_type') == 'money' and all(
                        native_rule.get(key) == value for key,value in [('value',fact['value']),('currency',fact.get('currency')),('unit',basis)])
                    if fact.get('requirement'):
                        native_money &= (native_rule.get('operator', 'equals') == fact['requirement'].get('operator', 'equals')
                                         and native_rule.get('tolerance') == fact['requirement'].get('tolerance'))
            elif kind == 'document':
                row = con.execute('SELECT extracted_text,pages_json,extraction_status FROM documents WHERE id=? AND case_id=?', (ident, state['case_id'])).fetchone()
                if not row or row['extraction_status'] != 'extracted':
                    raise ValueError('Use a successfully extracted document retained in this case')
                if fact.get('value_type') == 'money':
                    text = self.repository.reconciled_money_document_text(row, passage, source.get('page'))
                    if text is None:
                        raise ValueError('Money needs consistent complete document text and an unambiguous retained page')
                else:
                    pages = read_json(row['pages_json'], [])
                    text = '\n'.join(p['text'] for p in pages if str(p.get('page')) == source.get('page')) if source.get('page') else row['extracted_text']
            else:
                row = con.execute('SELECT * FROM evidence WHERE id=? AND case_id=?', (ident, state['case_id'])).fetchone()
                if not row or row['evidence_status'] == 'superseded':
                    raise ValueError('Use current native evidence retained in this case')
                if row['valid_until']:
                    expires = datetime.fromisoformat(row['valid_until'])
                    if expires.replace(tzinfo=expires.tzinfo or UTC) <= datetime.now(UTC):
                        raise ValueError('The cited evidence has expired')
                text = row['passage']
                if fact.get('value_type') == 'money' and fact.get('currency') is not None:
                    # Resolve the original behind a buyer-selected evidence
                    # excerpt through the same native supplier source resolver.
                    quotes = [q for q in self.repository.quotations(state['case_id']) if q['source_evidence_id'] == ident]
                    if row['document_id'] or len(quotes) == 1:
                        quote = quotes[0] if len(quotes) == 1 else None
                        selected = dict(row)
                        selected.update(passage=passage, value=dict(value_type='money', case_id=state['case_id'],
                            value=fact['value'], currency=fact['currency'],
                            unit=(fact.get('requirement') or {}).get('unit', fact.get('unit')),
                            requirement_version=self.repository.require_case(state['case_id'])['active_requirement_version'],
                            subject_kind='offer' if quote else 'case', subject_ref=quote['id'] if quote else row['supplier_id']))
                        evidence_context = self.repository.money_source_context(state['case_id'], selected)
            if not text or passage not in text:
                raise ValueError('Fact provenance must quote an exact accessible native passage')
            governing = (evidence_context or {}).get('text', '') if kind == 'evidence' else text
            money_sources.append((source, governing, native_money))
        if fact.get('value_type') == 'money' and fact['value'] is not None:
            decimal_string(fact['value'])
            basis = (fact.get('requirement') or {}).get('unit', fact.get('unit'))
            if fact.get('currency') is None:
                if not any(quoted_number(fact['value'], s['passage']) for s in fact['sources']):
                    raise ValueError('The exact monetary amount needs a retained source; currency remains unresolved')
            elif (not money_sources or len({(s['kind'], s['id'], s.get('page')) for s, _text, _native in money_sources}) != len(money_sources)
                  or not all(native or source_amount(fact['value'], fact['currency'], basis, s['passage'], source=text, buyer=True,
                    operators=((fact['requirement'].get('operator','equals'),) if fact.get('requirement') else
                               ('equals','lte') if fact['key'].casefold() in BUDGET_KEYS else ('equals',)))
                             for s, text, native in money_sources)):
                raise ValueError('Money must preserve the exact source amount, currency, basis and comparison')
            return
        if isinstance(fact['value'], str) and not any(fact['value'] in s['passage'] for s in fact['sources']):
            raise ValueError('A text value must occur in its exact source passage')
        if type(fact['value']) in (int, float) and not any(quoted_number(fact['value'], s['passage']) for s in fact['sources']):
            raise ValueError('A numeric fact must preserve its exact source value')

    def validate_patch(self, con, state, body):
        case_id = state['case_id']
        previous = self._facts(con, case_id, state['draft_version'])
        by_key = {f['key']: f for f in previous}
        if len({f['key'] for f in body['facts']}) != len(body['facts']):
            raise ValueError('Fact keys must be unique')
        facts = []
        for fact in body['facts']:
            old = by_key.get(fact['key'])
            if fact['id'] and (not old or old['id'] != fact['id']):
                raise ValueError('Unknown or cross-case fact identity')
            fact['id'] = old['id'] if old else new_id('fact')
            if fact['state'] != 'unknown' and fact['key'].casefold() in BUDGET_KEYS and (not old or {k:v for k,v in old.items() if k!='state'} != {k:v for k,v in fact.items() if k!='state'}):
                if fact.get('value_type') != 'money':
                    raise MoneyError('Declare purchase-budget Money and its exact source currency; no numeric conversion is accepted', 'unsafe_money_number')
                decimal_string(fact['value'], usable=True, nonnegative=True)
                if len(fact['value'].partition('.')[2]) > 2:
                    raise MoneyError('The purchase cap supports at most two fractional places')
            self._sources(con, state, fact)
            if old and old['state'] == 'confirmed' and {k: v for k, v in old.items() if k != 'state'} == {k: v for k, v in fact.items() if k != 'state'}:
                fact['state'] = 'confirmed'  # Preserve unchanged confirmation; model input cannot grant it.
            facts.append(fact)
        keys = {f['key'] for f in facts}
        if any(q['fact_key'] not in keys for q in body['questions']):
            raise ValueError('Question must refer to a fact in this working version')
        if any(f['state'] == 'unknown' and not any(q['fact_key'] == f['key'] for q in body['questions']) for f in facts):
            raise ValueError('Every unknown fact needs a question')
        current = self._questions(con, case_id)
        identifiers = [q['id'] for q in body['questions'] if q['id']]
        if len(identifiers) != len(set(identifiers)) or any(ident not in current for ident in identifiers):
            raise ValueError('Unknown, duplicate or cross-case question identity')
        return facts

    def patch(self, case_id, payload, actor=None, *, _connection=None, _precondition=None):
        if isinstance(payload, dict):
            with (nullcontext(_connection) if _connection is not None else self.database.read_snapshot()) as con:
                _, _, current = self._authorize(con, case_id, actor)
                if current['draft_version'] == payload.get('expected_draft_version'):
                    payload = {**payload, 'facts': restore_legacy_values(payload.get('facts', []), self._facts(con, case_id, current['draft_version']))}
        payload = DraftPatch.model_validate(payload)

        def apply(con, actor, case, state, body):
            facts = self.validate_patch(con, state, body)
            version = self._save(con, state, facts, actor)
            current = self._questions(con, case_id)
            ids = set()
            for q in body['questions']:
                if q['id'] and q['id'] not in current:
                    raise ValueError('Unknown or cross-case question identity')
                ident = q['id'] or new_id('question')
                if ident in ids:
                    raise ValueError('Question identities must be unique')
                ids.add(ident)
                if not q['id']:
                    con.execute("INSERT INTO unresolved_questions(id,case_id,question,materiality,status,created_at) VALUES (?,?,?,'material','open',?)", (ident, case_id, q['text'], utc_now()))
                q['id'] = ident
                qv = current[ident]['version'] + 1 if ident in current else 1
                status = current[ident]['status'] if ident in current and current[ident]['detail_json'] == json_text(q) and current[ident]['status'] in {'answered', 'deferred'} else 'open'
                con.execute('INSERT INTO working_question_versions VALUES (?,?,?,?,?,?,?,?)',
                            (ident, case_id, qv, version, json_text(q), status, actor, utc_now()))
            for ident, old in current.items():
                if ident not in ids and old['status'] in {'open', 'deferred'}:
                    con.execute('INSERT INTO working_question_versions VALUES (?,?,?,?,?,?,?,?)',
                                (ident, case_id, old['version'] + 1, version, old['detail_json'], 'superseded', actor, utc_now()))
            return {'draft_version': version}

        return self._command(case_id, actor, 'patch', payload, apply, _connection=_connection, _precondition=_precondition)

    def statement(self, case_id, payload, actor=None):
        payload = Statement.model_validate(payload)

        def apply(con, actor, case, state, body):
            ident = new_id('statement')
            con.execute('INSERT INTO working_statements VALUES (?,?,?,?,?)', (ident, case_id, body['message'], actor, utc_now()))
            version = self._save(con, state, self._facts(con, case_id, state['draft_version']), actor)
            return {'statement_id': ident, 'draft_version': version}

        return self._command(case_id, actor, 'statement', payload, apply)

    def _questions(self, con, case_id):
        rows = con.execute('SELECT * FROM working_question_versions WHERE case_id=? ORDER BY version', (case_id,))
        return {row['question_id']: dict(row) for row in rows}

    def answer(self, case_id, question_id, payload, actor=None, *, _precondition=None):
        payload = Answer.model_validate(payload)

        def apply(con, actor, case, state, body):
            row = self._questions(con, case_id).get(question_id)
            if not row:
                raise KeyError('Question not found in this case')
            if row['version'] != body['expected_question_version'] or row['status'] != 'open':
                raise BriefConflict('This question changed. Review the current question before answering.')
            detail = read_json(row['detail_json'])
            if body['defer'] and not detail['deferrable']:
                raise ValueError('This action needs an answer before continuing')
            facts = self._facts(con, case_id, state['draft_version'])
            fact = next((f for f in facts if f['key'] == detail['fact_key']), None)
            if not fact:
                raise BriefConflict('The question no longer belongs to a current fact')
            if not body['defer']:
                value = body['value'] if 'value' in payload.model_fields_set else body['answer']
                if value is None:
                    raise ValueError('An answered fact needs a value; use Not decided where deferral is allowed')
                if body.get('value_type') == 'money':
                    decimal_string(value)
                    if fact['key'].casefold() in BUDGET_KEYS:
                        decimal_string(value, usable=True, nonnegative=True)
                        if len(value.partition('.')[2]) > 2:
                            raise MoneyError('The purchase cap supports at most two fractional places')
                    fact.update(value_type='money', currency=currency_code(body.get('currency')), unit=body.get('unit'))
                elif fact.get('value_type') == 'money' or fact['key'].casefold() in BUDGET_KEYS:
                    raise MoneyError('Answer a monetary question with exact Money and its currency', 'unsafe_money_number')
                fact.update(value=value, state='proposed', origin='buyer_statement', sources=[dict(kind='answer', id=question_id, passage=body['answer'], page=None)])
                if fact['role'] == 'buyer_unknown':
                    fact['role'] = 'buyer_fact'
                if fact.get('requirement'):
                    fact['requirement']['value'] = value
                    if fact.get('value_type') == 'money':
                        fact['requirement'].update(value_type='money', currency=fact.get('currency'), unit=fact.get('unit'))
                    RequirementInput.model_validate(fact['requirement'], strict=True)
                Fact.model_validate(fact)
                if fact.get('value_type') != 'money' and isinstance(value, str) and value not in body['answer']:
                    raise ValueError('The fact value must occur in the recorded answer')
            # An answer is context, never an operational permission or confirmed requirement.
            version = self._save(con, state, facts, actor)
            status = 'deferred' if body['defer'] else 'answered'
            con.execute('INSERT INTO working_question_versions VALUES (?,?,?,?,?,?,?,?)',
                        (question_id, case_id, row['version'] + 1, version, row['detail_json'], status, actor, utc_now()))
            con.execute('UPDATE unresolved_questions SET answer=?,status=?,resolved_at=?,answered_requirement_version=? WHERE id=? AND case_id=?',
                        (body['answer'], 'open' if body['defer'] else 'resolved', None if body['defer'] else utc_now(), case['active_requirement_version'], question_id, case_id))
            if not body['defer']:
                self._sources(con, state, fact)
            return {'draft_version': version, 'question_id': question_id, 'question_version': row['version'] + 1, 'status': status}

        # Include the resource identity in the key digest; a retry cannot answer another question.
        return self._command(case_id, actor, 'answer:' + question_id, payload, apply, _precondition=_precondition)

    def _confirmation(self, con, case_id, state, case, body):
        if (state['confirmed_requirement_version'] != body['expected_confirmed_requirement_version']
                or case['active_requirement_version'] != body['expected_native_requirement_version']):
            raise BriefConflict('The confirmed requirements changed. Review the current diff.')
        ids = body['selected_fact_ids']
        if len(set(ids)) != len(ids):
            raise ValueError('Choose each requirement once')
        facts = self._facts(con, case_id, state['draft_version'])
        selected = [f for f in facts if f['id'] in ids]
        if len(selected) != len(ids) or any(f['role'] != 'supplier_requirement' or not f.get('requirement') or f['state'] == 'unknown' for f in selected):
            raise ValueError('Confirm only current, sourced supplier requirements with a native rule mapping')
        for fact in selected:
            Fact.model_validate({**fact, 'state': 'proposed'})
            self._sources(con, state, fact)
        return facts, selected

    def propose_confirmation(self, case_id, payload, actor=None, *, _precondition=None):
        payload = ConfirmationProposal.model_validate(payload)

        def apply(con, actor, case, state, body):
            self._confirmation(con, case_id, state, case, body)
            params = {k: body[k] for k in ('selected_fact_ids', 'expected_draft_version', 'expected_confirmed_requirement_version', 'expected_native_requirement_version')}
            ident = new_id('decision')
            basis = self.repository.context_fingerprint(case_id)
            con.execute('INSERT INTO working_decisions VALUES (?,?,1,?,?,?,?,?,?,\'pending\',?,?,NULL)',
                        (ident, case_id, 'confirm_requirements', json_text(params), json_digest(params), json_text({'context': basis}), actor,
                         (datetime.now(UTC) + timedelta(hours=24)).isoformat(), actor, utc_now()))
            return {'decision_id': ident, 'decision_version': 1, 'parameters_digest': json_digest(params)}

        return self._command(case_id, actor, 'propose_confirmation', payload, apply, control=True, _precondition=_precondition)

    def confirm(self, case_id, payload, actor=None, *, _precondition=None):
        payload = Confirm.model_validate(payload)

        def apply(con, actor, case, state, body):
            facts, selected = self._confirmation(con, case_id, state, case, body)
            decision = con.execute('SELECT * FROM working_decisions WHERE id=? AND case_id=?', (body['decision_id'], case_id)).fetchone()
            params = {k: body[k] for k in ('selected_fact_ids', 'expected_draft_version', 'expected_confirmed_requirement_version', 'expected_native_requirement_version')}
            if (not decision or decision['version'] != body['expected_decision_version'] or decision['status'] != 'pending'
                    or decision['intended_actor'] != actor or decision['parameters_digest'] != json_digest(params)
                    or datetime.fromisoformat(decision['expires_at']) <= datetime.now(UTC)
                    or read_json(decision['basis_json'])['context'] != self.repository.context_fingerprint(case_id)):
                raise BriefConflict('This decision expired or its action, sources, authority or versions changed')
            requirements = [f['requirement'] for f in selected]
            version = self.repository.write_requirement_revision(con, case_id, requirements, None,
                        body['correction_note'], body['expected_native_requirement_version'], actor=actor)
            for fact in facts:
                if fact['id'] in body['selected_fact_ids']:
                    fact['state'] = 'confirmed'
                elif fact['state'] == 'confirmed':
                    fact['state'] = 'proposed'  # No longer belongs to the exact confirmed set.
            draft_version = self._save(con, state, facts, actor, accepted_decision=decision['id'])
            con.execute('UPDATE working_briefs SET confirmed_requirement_version=? WHERE case_id=?', (version, case_id))
            con.execute("UPDATE working_decisions SET status='accepted',version=version+1,resolved_at=? WHERE id=?", (utc_now(), decision['id']))
            return {'draft_version': draft_version, 'confirmed_requirement_version': version}

        return self._command(case_id, actor, 'confirm_requirements', payload, apply, control=True, _precondition=_precondition)

    def projection(self, case_id):
        self.repository.require_case(case_id)
        state = workspace(self.database, case_id)
        if not state:
            return None
        with self.database.read_snapshot() as con:
            state['facts'] = self._facts(con, case_id, state['draft_version'])
            state['questions'] = [{**read_json(row['detail_json']), 'version': row['version'], 'status': row['status']}
                                  for row in self._questions(con, case_id).values()]
            state['decisions'] = [dict(row) for row in con.execute('SELECT id,version,kind,status,parameters_digest,expires_at FROM working_decisions WHERE case_id=? ORDER BY created_at', (case_id,))]
        state['goal_origin'] = read_json(state.pop('goal_origin_json'))
        state['context_fields'] = brief_context(state['facts'])
        return state
