"""Evidence-bound research screening. Relevance never grants qualification.

Only native, permitted facts can exclude an exact subject. Public prose and
unbound historical values remain leads. This module opens no model or network.
"""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation
from time import monotonic

from saqr.contracts.research import RequirementScreenReceipt, RequirementScreenCheck
from saqr.contracts.goal_first import MAX_WORKING_FACTS
from saqr.language.matching.gates import evaluate_gate
from saqr.storage.database import json_digest, json_text, read_json
from saqr.storage.vector_index import source_id
from saqr.workflows.research_policy import claim_purpose
from saqr.language.matching.facts import measurement_error, unit_name, value_signature
from saqr.language.matching.supplier_evidence import assessment

POLICY = 'requirement-screen-v1'
MAX_SOURCES = 5000
MAX_FACTS = 10000
SCREEN_SECONDS = .050


class ScreeningUnavailable(RuntimeError):
    pass


def enabled(state):
    return state.get('mode', 'suppliers') == 'suppliers' and (
        state.get('unified', {}).get('authorization', {}).get('requirement_screening') == POLICY)


def current(receipt):
    if not receipt or receipt.get('policy_version') != POLICY or receipt.get('status') != 'complete':
        return False
    try:
        stamp = datetime.fromisoformat(receipt['valid_until']) if receipt.get('valid_until') else None
        return stamp is None or stamp.replace(tzinfo=stamp.tzinfo or UTC) > datetime.now(UTC)
    except (ValueError, TypeError):
        return False


def pool_name(source):
    return 'internal_directory' if source.get('directory_record_id') else 'saved_case' if source.get('case_evidence_id') else 'public_index'


def subject(source):
    return str(source.get('directory_supplier_id') or source.get('case_supplier_id') or source.get('index_supplier_id') or '')


def selected_check(state, source):
    """Only the current exact retained selection can grant screened handover."""
    receipt = state.get('report_retrieval', {}).get('requirement_screening')
    if not current(receipt) or state.get('order',{}).get('receipt_current') is not True:
        return None
    if receipt.get('requirement_version')!=state.get('requirement_version') or receipt.get('confirmed_scope_hash')!=state.get('order',{}).get('confirmed_scope_hash'):
        return None
    entries = receipt.get('pools', {}).get(pool_name(source), {}).get('selected', [])
    return next((entry for entry in entries if entry['source_ref'] == source_id(source)), None)


def identity_matches(source, candidate):
    from saqr.storage.repository import normalize_identity, supplier_website
    if not candidate:return True
    if source.get('supplier_name') and normalize_identity(source['supplier_name'])!=normalize_identity(candidate.get('name') or ''):return False
    if source.get('supplier_website') and supplier_website(source['supplier_website'])!=supplier_website(candidate.get('website') or ''):return False
    return True


def handover_allowed(state, source, candidate=None):
    if not enabled(state):
        return not state.get('unified')
    item = selected_check(state, source)
    return bool(item is not None and identity_matches(source,candidate) and not any(c['mandatory'] and c['status'] == 'fail' for c in item['checks']))


def unknown_check(rule, reason='No admissible, exactly bound structured fact is available'):
    return {'requirement_key': rule['key'], 'label': rule['text'], 'mandatory': bool(rule.get('mandatory')),
            'operator': rule.get('operator') or 'equals', 'expected': rule.get('expected'), 'actual': None,
            'unit': rule.get('unit'), 'actual_unit': None, 'status': 'unknown', 'reason': reason,
            'source_refs': [], 'fact_refs': [], 'exclusion_applied': False}


def compare(rule, value, unit, *, source_ref, fact_ref, as_of=None):
    """Reuse the existing comparator only after explicit type/unit validation."""
    result = unknown_check(rule)
    result.update(actual=value, actual_unit=unit, source_refs=[source_ref], fact_refs=[fact_ref])
    expected = rule.get('expected')
    kind = rule.get('value_type') or ('boolean' if isinstance(expected, bool) else 'number' if isinstance(expected, (int, float)) else 'text' if isinstance(expected, str) else '')
    expected_unit = unit_name(rule.get('unit'))
    actual_unit = unit_name(unit)
    if expected_unit != actual_unit:
        result['reason'] = 'Units are missing or different; no conversion or assumption was applied'
        return result
    if kind == 'number':
        try:
            if isinstance(value, bool) or not isinstance(value, (str, int, float)):
                raise ValueError
            if not Decimal(str(value)).is_finite():
                raise ValueError
        except (InvalidOperation, ValueError, TypeError):
            result['actual'] = None
            result['reason'] = 'A finite supported numeric value is required'
            return result
    elif kind == 'boolean' and not isinstance(value, bool):
        result['reason'] = 'A native Boolean value is required; text was not interpreted as confirmation'
        return result
    elif kind == 'text' and not isinstance(value, str):
        result['reason'] = 'A native text value is required'
        return result
    elif kind not in {'number', 'boolean', 'text'}:
        result['reason'] = 'The confirmed rule needs an explicit supported scalar type'
        return result
    allowed = {'number': {'equals', 'gte', 'lte'}, 'boolean': {'equals', 'true'}, 'text': {'equals', 'contains'}}
    if result['operator'] not in allowed[kind]:
        result['reason'] = 'The operator does not match the confirmed value type'
        return result
    requirement = {'key': rule['key'], 'label': rule['text'], 'value': expected, 'value_type': kind,
                   **{k: rule.get(k) for k in ('operator', 'unit', 'tolerance', 'valid_until') if rule.get(k) is not None}}
    try:
        gate = evaluate_gate(requirement, value, fact_ref, as_of=as_of)
        result.update(status=gate.status.value, reason=gate.explanation)
    except (ValueError, TypeError, InvalidOperation, OverflowError):
        result['reason'] = 'The recorded values cannot be compared safely'
    return result


def combine(rule, checks):
    if not checks:
        return unknown_check(rule)
    first = deepcopy(checks[0])
    first['source_refs'] = list(dict.fromkeys(ref for c in checks for ref in c['source_refs']))[:8]
    first['fact_refs'] = list(dict.fromkeys(ref for c in checks for ref in c['fact_refs']))[:8]
    def signature(c):
        value = c['actual']
        unit = unit_name(c.get('actual_unit'))
        if rule.get('value_type') == 'number' or type(rule.get('expected')) in (int, float):
            return value_signature(value, unit), c['status']
        return json_text([value, unit, c['status']])
    if any(c['status'] == 'unknown' for c in checks) or len({signature(c) for c in checks}) != 1:
        first.update(status='unknown', actual=None, reason='Current facts conflict or cannot be compared in the same exact context')
    return first


class RequirementScreen:
    """One bounded action-local selection; no durable store or authority of its own."""
    def __init__(self, database, state, case_id, *, deadline):
        self.database = database; self.state = state; self.case_id = case_id
        self.as_of = datetime.now(UTC)
        self.started = monotonic(); self.deadline = min(deadline, self.started + SCREEN_SECONDS)
        self.rules = [r for r in state.get('research_conditions', []) if r['key'].startswith('req:')]
        self.rules_by_key = {r['key'].removeprefix('req:'): r for r in self.rules}
        self.groups = {}; self.local = {}; self.sources = {}; self.expiries = []
        self.receipt = {'policy_version': POLICY, 'status': 'complete', 'reason': '',
                        'requirement_version': state['requirement_version'],
                        'confirmed_scope_hash': state.get('order', {}).get('confirmed_scope_hash', ''),
                        'pools': {}, 'valid_until': None, 'wall_ms': 0}

    def _time(self):
        if monotonic() >= self.deadline:
            raise ScreeningUnavailable('Mandatory screening exceeded its bounded local allowance; no partial exclusions applied')

    def _native_rows(self, pool, sources):
        if not sources or not self.rules:
            return []
        ids = [s.get('directory_record_id') if pool == 'internal_directory' else s.get('case_evidence_id') for s in sources]
        keys = json_text(list(self.rules_by_key))
        if pool == 'internal_directory':
            return self.database.fetch_all('''SELECT d.id AS screen_source_id,e.* FROM directory_records d
                LEFT JOIN directory_references r ON r.record_id=d.id AND r.relation='Evidence ID'
                LEFT JOIN directory_records original ON original.id=r.target_id
                JOIN evidence e ON e.id=coalesce(d.source_evidence_id,original.source_evidence_id)
                WHERE d.id IN (SELECT value FROM json_each(?))
                AND e.claim_key IN (SELECT value FROM json_each(?)) LIMIT 10001''', (json_text(ids), keys))
        if pool == 'saved_case':
            return self.database.fetch_all('''SELECT id AS screen_source_id,e.* FROM evidence e
                WHERE id IN (SELECT value FROM json_each(?)) AND claim_key IN (SELECT value FROM json_each(?)) LIMIT 10001''', (json_text(ids), keys))
        return []

    def _fact(self, pool, row, source):
        rule = self.rules_by_key[row['claim_key']]
        if pool=='internal_directory' and not (source.get('supplier_name') and source.get('supplier_website')):
            return
        purpose = claim_purpose(self.state, row['claim_key'], rule['text'])
        source_type = 'saved_record' if row['case_id'] == self.case_id else 'historical_record'
        if not row['supplier_id'] or row.get('review_resolved'):
            return
        raw = read_json(row['value_json'])
        check_source = assessment(dict(row, value=raw), purpose, as_of=self.as_of, source_type=source_type,
                entity=(row.get('review_origin') or {}).get('supplier_name') or source.get('supplier_name') or '')
        if check_source['status'] != 'usable':
            return
        unit = None; scope = row['scope']; target = subject(source)
        value = raw; kind = 'company'; ref = row['supplier_id']
        if isinstance(raw, dict):
            # Native evidence accepts structured values already; this is a narrow,
            # explicit binding, not a new schema or free-text extraction rule.
            allowed = {'value', 'unit', 'subject_kind', 'subject_ref', 'case_id', 'requirement_version'}
            if set(raw) - allowed or not {'value', 'subject_kind', 'subject_ref'} <= raw.keys(): return
            value = raw['value']; unit = raw.get('unit')
            kind = raw['subject_kind']; ref = raw['subject_ref']
            if kind == 'company':
                if scope != 'company' or ref != row['supplier_id']: return
            elif kind in {'item', 'offer', 'case'}:
                if raw.get('case_id') != self.case_id or type(raw.get('requirement_version')) is not int or raw.get('requirement_version') != self.state['requirement_version']: return
                if kind == 'case':
                    if scope != 'case' or ref != row['supplier_id']: return
                elif scope != kind + ':' + str(ref): return
                # Item/offer facts apply to this exact evidence subject, never
                # to every product or page of its supplier.
                if kind in {'item', 'offer'}:target = 'source:' + source_id(source)
            else: return
        elif scope != 'company':
            return
        if not target or unit is not None and not isinstance(unit, str): return
        if not isinstance(value, (str, bool, int, float)) or isinstance(value, str) and len(value) > 600: return
        check = compare(rule, value, unit, source_ref=source_id(source), fact_ref=row['id'], as_of=self.as_of)
        problem = measurement_error(rule, value, row.get('passage'))
        if problem:
            check.update(status='unknown', actual=None, reason=problem)
        self.groups.setdefault((pool, target, rule['key']), []).append(check)
        stamp = datetime.fromisoformat(check_source['valid_through'])
        dates = [stamp]
        for value in (row['valid_until'], rule.get('valid_until')):
            if value:
                parsed = datetime.fromisoformat(value); parsed = parsed.replace(tzinfo=parsed.tzinfo or UTC)
                if parsed > datetime.now(UTC): dates.append(parsed)
        expiry=min(dates).astimezone(UTC).isoformat()
        self.expiries.append(expiry)
        check.update(subject_kind=kind, subject_ref=str(ref), observed_at=row['observed_at'], valid_until=expiry)

    def describe(self, pool, source):
        ref = source_id(source); checks = []
        for rule in self.rules:
            values = self.groups.get((pool, subject(source), rule['key']), []) + self.groups.get((pool, 'source:' + ref, rule['key']), [])
            check = combine(rule, values)
            check['exclusion_applied'] = bool(check['mandatory'] and check['status'] == 'fail')
            checks.append(RequirementScreenCheck.model_validate(check).model_dump())
        return {'source_ref': ref, 'subject_ref': subject(source), 'checks': checks}

    def select(self, pools, *, blocked_reason=''):
        self.sources = pools; result = {}
        try:
            if blocked_reason: raise ScreeningUnavailable(blocked_reason)
            if len(self.rules) > MAX_WORKING_FACTS: raise ScreeningUnavailable('Too many confirmed screening rules')
            for rule in self.rules:
                if rule.get('valid_until'):
                    expiry=datetime.fromisoformat(rule['valid_until']);expiry=expiry.replace(tzinfo=expiry.tzinfo or UTC)
                    if expiry<=datetime.now(UTC):raise ScreeningUnavailable('A confirmed requirement expired; buyer review is required')
                    self.expiries.append(expiry.astimezone(UTC).isoformat())
            for pool, sources in pools.items():
                self._time()
                if len(sources) > MAX_SOURCES: raise ScreeningUnavailable('Screening source inventory exceeds its bound')
                by_id = {source_id(s): s for s in sources}
                rows = self._native_rows(pool, sources)
                if len(rows) > MAX_FACTS: raise ScreeningUnavailable('Screening fact inventory exceeds its bound')
                from saqr.storage.supplier_evidence_links import attach
                attach(self.database, self.case_id, [r for r in rows if r['case_id'] == self.case_id],
                       as_of=self.as_of, requirement_version=self.state['requirement_version'])
                for i, row in enumerate(rows):
                    if i % 16 == 0: self._time()
                    self._fact(pool, row, by_id[row['screen_source_id']])
            identities={(p,'source:'+source_id(s)):subject(s) for p,ss in pools.items() for s in ss}
            for (pool,target,key),checks in list(self.groups.items()):
                company=identities.get((pool,target))
                company_key=(pool,company,key)
                if company and company_key in self.groups:
                    rule=next(r for r in self.rules if r['key']==key)
                    merged=combine(rule,[*self.groups[company_key],*checks])
                    if merged['status']=='unknown':self.groups[company_key]=[merged]
            # Compute failures only for subjects which have actual native facts;
            # do not allocate 40 unknown checks for every imported directory row.
            failed = set()
            for (pool, target, key), checks in self.groups.items():
                self._time(); rule = next(r for r in self.rules if r['key'] == key)
                company = identities.get((pool,target))
                # Decide from the same complete context displayed in describe.
                # A failing item cannot bypass a conflicting/unknown company
                # fact and then appear as an Unknown exclusion in the receipt.
                company_checks = self.groups.get((pool,company,key),[]) if company else []
                check = combine(rule, [*company_checks,*checks])
                if rule.get('mandatory') and check['status'] == 'fail': failed.add((pool, target))
            for pool, sources in pools.items():
                kept = [s for s in sources if (pool, subject(s)) not in failed and (pool, 'source:' + source_id(s)) not in failed]
                kept_ids = {source_id(s) for s in kept}
                excluded = [s for s in sources if source_id(s) not in kept_ids]
                result[pool] = kept
                self.receipt['pools'][pool] = {'examined_sources': len(sources), 'excluded_sources': len(excluded),
                    'selection_digest': json_digest(sorted(kept_ids)),
                    'excluded': [self.describe(pool, s) for s in excluded[:40]], 'exclusions_cutoff': len(excluded) > 40, 'selected': []}
            self._time()
            self.receipt['valid_until'] = min(self.expiries) if self.expiries else None
        except (ScreeningUnavailable, ValueError, TypeError, KeyError, InvalidOperation) as exc:
            # Fail open for discovery, closed for screened readiness. Native
            # permission exceptions are deliberately not caught here.
            result = pools; self.groups = {}
            self.receipt.update(status='incomplete', reason=str(exc)[:600], valid_until=None)
            self.receipt['pools'] = {p: {'examined_sources': len(ss), 'excluded_sources': 0,
                'selection_digest': json_digest(sorted(source_id(s) for s in ss)),
                'excluded': [], 'exclusions_cutoff': False, 'selected': []} for p, ss in pools.items()}
        self.receipt['wall_ms'] = round((monotonic() - self.started) * 1000, 3)
        return result

    def finish(self, rows):
        for pool, sources in rows.items():
            if pool in self.receipt['pools']:
                self.receipt['pools'][pool]['selected'] = [self.describe(pool, s) for s in sources[:8]]
        if self.receipt['status'] == 'complete' and not current(self.receipt):
            raise ValueError('Screening facts expired before publication; search again')
        return RequirementScreenReceipt.model_validate(self.receipt).model_dump()
