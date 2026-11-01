"""An isolated synthetic workspace with a durable, finite real-model allowance.

This module is opt-in. Production create_app and configured_model do not load it.
No credential, source text or runtime database belongs in the repository.
"""
from dataclasses import replace
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from threading import RLock

from saqr.controls.provider_data import source_digest
from saqr.model_service.service import (AccountedModelService, ModelUnavailable,
                                        configured_prices, request_cost, model_cost_aed,
                                        valid_usage_count)
from saqr.storage.database import utc_now, json_digest


def validation_prices():
    """Use positive recorded price bounds; an unverified zero is not a budget."""
    prices = configured_prices()
    if any(rate <= 0 for rate in prices):
        raise ValueError('Prototype validation requires positive recorded input and output price bounds')
    return prices


class PrototypeAllowance:
    def __init__(self, repository):
        self.repository = repository
        self.db = repository.database
        self.lock = RLock()
        self._validation_active = ContextVar('prototype_validation', default=False)
        with self.db.transaction() as con:
            con.execute('''CREATE TABLE IF NOT EXISTS prototype_run(
                id INTEGER PRIMARY KEY CHECK(id=1), deadline TEXT NOT NULL,
                limit_aed TEXT NOT NULL, max_requests INTEGER NOT NULL, stopped INTEGER NOT NULL DEFAULT 0)''')
            con.execute('''CREATE TABLE IF NOT EXISTS prototype_inputs(
                case_id TEXT PRIMARY KEY, digest TEXT NOT NULL)''')
            con.execute('''CREATE TABLE IF NOT EXISTS prototype_attempts(
                operation_key TEXT PRIMARY KEY, case_id TEXT NOT NULL, task TEXT NOT NULL,
                reserved_aed TEXT NOT NULL, charged_aed TEXT, status TEXT NOT NULL, created_at TEXT NOT NULL)''')

    def arm_once(self, *, limit_aed='10', max_requests=60, minutes=45):
        if not Decimal('0') < Decimal(limit_aed) <= Decimal('10') or not 1 <= max_requests <= 60 or not 1 <= minutes <= 45:
            raise ValueError('Invalid finite prototype allowance')
        with self.db.transaction() as con:
            con.execute('INSERT INTO prototype_run(id,deadline,limit_aed,max_requests) VALUES (1,?,?,?)',
                        ((datetime.now(UTC) + timedelta(minutes=minutes)).isoformat(), limit_aed, max_requests))

    def approve_synthetic_inputs(self, case_id):
        if self.repository.require_case(case_id)['data_label'] != 'development_fixture':
            raise ValueError('Only explicitly constructed cases belong to this prototype')
        self.db.execute('INSERT INTO prototype_inputs VALUES (?,?)',
                        (case_id, source_digest(self.repository, case_id)))

    def corpus_digest(self):
        # Freeze exact authored source/profile bytes, not just a fixture label.
        return json_digest({table:self.db.fetch_all(f'SELECT * FROM {table} ORDER BY rowid')
                            for table in ('index_sources', 'index_documents', 'index_suppliers')})

    def approve_synthetic_corpus(self):
        self.db.execute('INSERT INTO prototype_inputs VALUES (?,?)', ('@public_index', self.corpus_digest()))

    @contextmanager
    def validation_scope(self):
        """Only the authored runner may dispatch; browser text has no such grant."""
        token = self._validation_active.set(True)
        try:
            yield
        finally:
            self._validation_active.reset(token)

    def snapshot(self):
        run = self.db.fetch_one('SELECT * FROM prototype_run WHERE id=1')
        attempts = self.db.fetch_all('SELECT * FROM prototype_attempts ORDER BY rowid')
        charged = sum((Decimal(row['charged_aed'] or '0') for row in attempts), Decimal(0))
        reserved = sum((Decimal(row['reserved_aed']) for row in attempts if row['status'] != 'settled'), Decimal(0))
        reason = ('Not armed' if not run else 'Stopped' if run['stopped'] else
                  'Allowance expired' if datetime.now(UTC) >= datetime.fromisoformat(run['deadline']) else
                  'Unsettled request needs review' if any(row['status'] in {'uncertain','overrun'} for row in attempts) else
                  'AI request pending' if any(row['status'] != 'settled' for row in attempts) else
                  'Request limit reached' if len(attempts) >= run['max_requests'] else
                  'Cost limit reached' if charged >= Decimal(run['limit_aed']) else 'Ready')
        return {'label': 'Synthetic prototype · real AI · simulated suppliers', 'status': reason,
                'charged_aed': str(charged), 'reserved_aed': str(reserved),
                'requests': len(attempts), 'unsettled_requests': sum(row['status'] != 'settled' for row in attempts),
                'pending_requests': sum(row['status'] == 'pending' for row in attempts),
                'limits': run, 'attempts': attempts}

    def stop(self):
        self.db.execute('UPDATE prototype_run SET stopped=1 WHERE id=1')


class PrototypeModelService(AccountedModelService):
    """The native service plus a whole-run cap, never a replacement provider."""
    def __init__(self, repository, provider, allowance):
        super().__init__(repository, provider)
        self.allowance = allowance

    def execution_blocker(self, *, case_id=None, task=None):
        state = self.allowance.snapshot()['status']
        if state in {'Not armed','Stopped','Allowance expired','Request limit reached','Cost limit reached'}:
            return 'session_closed'
        if state != 'Ready':
            return 'session_busy'
        if not self.allowance._validation_active.get():
            return 'validation_only'
        if case_id is not None:
            saved = self.allowance.db.fetch_one('SELECT digest FROM prototype_inputs WHERE case_id=?', (case_id,))
            if (not saved or self.repository.require_case(case_id)['data_label'] != 'development_fixture'
                    or saved['digest'] != source_digest(self.repository, case_id)):
                return 'session_inputs_changed'
            corpus = self.allowance.db.fetch_one("SELECT digest FROM prototype_inputs WHERE case_id='@public_index'")
            if corpus and corpus['digest'] != self.allowance.corpus_digest():
                return 'session_inputs_changed'
        return None

    def complete(self, request, *, operation_key, origin='case_assistance', reservation_id=None):
        with self.allowance.lock:
            if not self.allowance._validation_active.get():
                raise ModelUnavailable('Model execution is limited to the authored synthetic validation')
            saved = self.allowance.db.fetch_one('SELECT digest FROM prototype_inputs WHERE case_id=?', (request.case_id,))
            if (not saved or self.repository.require_case(request.case_id)['data_label'] != 'development_fixture'
                    or saved['digest'] != source_digest(self.repository, request.case_id)):
                raise ModelUnavailable('Prototype inputs changed or are not approved synthetic data')
            corpus = self.allowance.db.fetch_one("SELECT digest FROM prototype_inputs WHERE case_id='@public_index'")
            if corpus and corpus['digest'] != self.allowance.corpus_digest():
                raise ModelUnavailable('The approved synthetic source corpus changed')
            state = self.allowance.snapshot()
            if state['status'] != 'Ready':
                raise ModelUnavailable('Prototype stopped: ' + state['status'])
            remaining = int((datetime.fromisoformat(state['limits']['deadline']) - datetime.now(UTC)).total_seconds())
            if remaining < 1:
                raise ModelUnavailable('Prototype allowance expired')
            request = replace(request, timeout_seconds=min(request.timeout_seconds or self.timeout_seconds, remaining))
            prices = validation_prices()
            bound = request_cost(request, prices)
            if Decimal(state['charged_aed']) + bound > Decimal(state['limits']['limit_aed']):
                raise ModelUnavailable('The remaining prototype budget cannot cover this bounded request')
            self.allowance.db.execute('INSERT INTO prototype_attempts VALUES (?,?,?,?,NULL,?,?)',
                (operation_key, request.case_id, request.task, str(bound), 'pending', utc_now()))
            try:
                result = super().complete(request, operation_key=operation_key, origin=origin,
                                          reservation_id=reservation_id)
            except Exception as exc:
                observed = getattr(exc, 'attribution', {})
                cost = self._observed_cost(observed, prices)
                native = self.allowance.db.fetch_one(
                    'SELECT status,charged_aed FROM budget_reservations WHERE id=? AND case_id=? AND operation_key=?',
                    (observed.get('budget_reservation_id'), request.case_id, operation_key))
                if native:
                    # Research settles its own reservation after this exception
                    # returns. Complete reported usage can settle the global
                    # envelope now; partial receipts and overruns cannot.
                    research_terminal = origin == 'market_research' and native['status'] == 'reserved' and (
                        observed.get('not_sent') is True or (
                            observed.get('provider_outcome') == 'response'
                            and observed.get('finish_reason') in {'stop','length'}
                            and all(valid_usage_count(observed.get(k)) for k in ('input_units','output_units'))))
                    if native['status'] == 'settled':
                        cost = native['charged_aed']
                    elif not research_terminal:
                        cost = None
                # Unknown charges retain their entire reservation and block reuse.
                self._settle(operation_key, cost)
                raise
            # Research owns its native reservation and settles after this call.
            # Its response therefore need not contain cost_aed. Reported counts
            # still settle the global envelope at the same frozen request rates.
            self._settle(operation_key, self._observed_cost(vars(result), prices))
            return result

    @staticmethod
    def _observed_cost(observed, prices):
        if observed.get('not_sent') is True:
            return '0'
        if observed.get('cost_aed') is not None:
            return observed['cost_aed']
        units = observed.get('input_units'), observed.get('output_units')
        return str(model_cost_aed(prices[0], prices[1], *units)) if all(valid_usage_count(n) for n in units) else None

    def _settle(self, key, cost):
        if cost is not None:
            value = Decimal(cost)
            if value.is_finite() and value >= 0:
                row = self.allowance.db.fetch_one('SELECT reserved_aed FROM prototype_attempts WHERE operation_key=?', (key,))
                status = 'settled' if value <= Decimal(row['reserved_aed']) else 'overrun'
                self.allowance.db.execute('UPDATE prototype_attempts SET charged_aed=?,status=? WHERE operation_key=?', (str(value), status, key))
                return
        self.allowance.db.execute("UPDATE prototype_attempts SET status='uncertain' WHERE operation_key=?", (key,))
