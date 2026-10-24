"""B01.1: inspect native tables on constructed temporary data only.

This report is separate from the product. It accepts no database path, reads no
personal instance, sends no requests and changes no runtime schema or settings.
"""
from __future__ import annotations

import hashlib
import json
import socket
import tempfile
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
BASE = datetime(2026, 10, 23, tzinfo=timezone.utc)


def timestamp(seconds):
    return (BASE + timedelta(seconds=seconds)).isoformat()


def seconds(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError('An observed timestamp must include its UTC offset')
    delta = parsed - BASE
    return Decimal(delta.days * 86400 + delta.seconds) + Decimal(delta.microseconds) / 1_000_000


def amount(value):
    result = Decimal(value)
    if not result.is_finite() or result < 0:
        raise ValueError('Invalid nonnegative AED amount')
    return result


def union(intervals):
    end = None
    total = Decimal(0)
    for start, finish in sorted(intervals):
        if finish < start:
            raise ValueError('Finish precedes start')
        if end is None or start > end:
            total += finish - start
            end = finish
        elif finish > end:
            total += finish - end
            end = finish
    return total


def report(repository, case_id):
    # A denied scope fails before any usage read or aggregation.
    repository.require_case(case_id)
    with repository.database.read_snapshot():
        repository.require_case(case_id)
        models = repository.database.fetch_all('''SELECT id,case_id,origin,operation_key,
          budget_reservation_id,legacy_research_action_id,started_at,finished_at,
          accounting_version,dispatch_state,status,requested_by FROM model_calls WHERE case_id=?''', (case_id,))
        actions = repository.database.fetch_all('''SELECT id,case_id,kind,status,model_call_id,
          budget_reservation_id,cost_aed,started_at,finished_at FROM research_actions WHERE case_id=?''', (case_id,))
        budgets = repository.database.fetch_all('''SELECT id,case_id,status,reserved_aed,
          charged_aed,kind,operation_key FROM budget_reservations WHERE case_id=?''', (case_id,))
        audit = repository.database.fetch_all('''SELECT id,event_type,created_at,detail_json
          FROM audit_log WHERE case_id=? ORDER BY created_at,id''', (case_id,))
    by_model = {row['id']: row for row in models}
    by_budget = {row['id']: row for row in budgets}
    for row in models + actions:
        if row['budget_reservation_id'] and row['budget_reservation_id'] not in by_budget:
            raise ValueError('Unresolved or cross-case reservation link')
    for row in actions:
        if row['model_call_id'] and row['model_call_id'] not in by_model:
            raise ValueError('Unresolved or cross-case model link')
        if row['model_call_id']:
            model = by_model[row['model_call_id']]
            if model['budget_reservation_id'] != row['budget_reservation_id']:
                raise ValueError('Model and research accounting disagree')

    charges = []
    for row in budgets:
        charges.append({'basis': 'budget_reservations', 'id': row['id'],
            'state': 'settled' if row['status'] == 'settled' else 'held_or_uncertain',
            'aed': str(amount(row['charged_aed'])),
            'model_ids': [m['id'] for m in models if m['budget_reservation_id'] == row['id']],
            'research_ids': [a['id'] for a in actions if a['budget_reservation_id'] == row['id']]})
    for row in actions:
        if not row['budget_reservation_id'] and row['cost_aed'] is not None:
            # cost_aed can be a conservative estimate. Never call this a settled invoice.
            charges.append({'basis': 'unreserved_research_estimate', 'id': row['id'],
                'state': 'estimated_not_settled', 'aed': str(amount(row['cost_aed']))})
    known = sum((amount(r['aed']) for r in charges if r['state'] == 'settled'), Decimal(0))
    held = sum((amount(r['aed']) for r in charges if r['state'] == 'held_or_uncertain'), Decimal(0))
    estimates = sum((amount(r['aed']) for r in charges if r['state'] == 'estimated_not_settled'), Decimal(0))
    unlinked_models = [m['id'] for m in models if not m['budget_reservation_id']]
    unknown_research = [a['id'] for a in actions if not a['budget_reservation_id'] and a['cost_aed'] is None]
    stages = {name: [] for name in ('model', 'source', 'workflow', 'external_wait')}
    intervals, unknown_intervals, markers = [], [], {}
    for row in audit:
        if row['event_type'] == 'constructed_timing_marker':
            detail = json.loads(row['detail_json'])
            # These are authored markers in this private fixture, NOT current runtime telemetry.
            markers[detail['key']] = detail
    for row in models:
        if row['legacy_research_action_id'] or row['accounting_version'] < 2:
            unknown_intervals.append({'id': row['id'], 'reason': 'legacy/backfilled duration unverified'})
            continue
        if row['started_at'] and row['finished_at']:
            pair = (seconds(row['started_at']), seconds(row['finished_at']))
            stages['model'].append(pair)
            intervals.append({'id': row['id'], 'stage': 'model', 'start': str(pair[0]), 'end': str(pair[1]), 'basis': 'native_model_timestamps'})
        else:
            unknown_intervals.append({'id': row['id'], 'reason': 'open/interrupted interval; end unknown'})
    for row in actions:
        if row['kind'] == 'model':
            # Model action envelopes overlap the linked attempt. Do not sum them twice.
            if not row['model_call_id']:
                unknown_intervals.append({'id': row['id'], 'reason': 'unlinked model action; no independent stage duration'})
            continue
        if row['kind'] in {'search', 'read', 'map'} and row['started_at'] and row['finished_at']:
            pair = (seconds(row['started_at']), seconds(row['finished_at']))
            stages['source'].append(pair)
            intervals.append({'id': row['id'], 'stage': 'source', 'start': str(pair[0]), 'end': str(pair[1]), 'basis': 'native_research_timestamps'})
        else:
            unknown_intervals.append({'id': row['id'], 'reason': 'unclassified/open source interval'})
    for key, marker in markers.items():
        if key == 'case_window':
            continue
        stage = marker['stage']
        pair = (Decimal(str(marker['start'])), Decimal(str(marker['end'])))
        stages[stage].append(pair)
        intervals.append({'id': key, 'stage': stage, 'start': str(pair[0]), 'end': str(pair[1]), 'basis': 'constructed_fixture_marker_only'})
    all_pairs = [pair for values in stages.values() for pair in values]
    covered = union(all_pairs)
    window = markers.get('case_window')
    if window and any(s < Decimal(str(window['start'])) or e > Decimal(str(window['end'])) for s, e in all_pairs):
        raise ValueError('Observed interval lies outside the declared fixture window')
    wall = Decimal(str(window['end'])) - Decimal(str(window['start'])) if window else None
    stage_union = {name: str(union(values)) for name, values in stages.items()}
    return {'case_reference': case_id, 'data': 'constructed_development_fixture',
        'outcome': window.get('fixture_outcome', 'unjudged') if window else 'unjudged',
        'outcome_basis': 'authored fixture expectation, not independent product-quality judgment',
        'records': {'model_calls': len(models), 'research_actions': len(actions), 'reservations': len(budgets)},
        'time': {'window_seconds': str(wall) if wall is not None else None,
            'known_union_seconds': str(covered), 'unobserved_seconds': str(wall-covered) if wall is not None else None,
            'stage_union_seconds': stage_union,
            'cross_stage_overlap_seconds': str(sum((Decimal(v) for v in stage_union.values()), Decimal(0))-covered),
            'queue_seconds': None, 'intervals': intervals, 'unverified_intervals': unknown_intervals,
            'limits': ['Existing updated_at is not a queue history.', 'Workflow/external-wait markers are constructed here; runtime capture is still missing.',
                'Interval union measures coverage, not causal attribution or complete processing time.']},
        'cost': {'currency': 'AED', 'settled_native_subtotal': str(known), 'held_or_uncertain_liability': str(held),
            'unreserved_research_estimates': str(estimates), 'full_case_cost': None, 'charges_counted_once': charges,
            'unreserved_model_ids': unlinked_models, 'unknown_research_ids': unknown_research,
            'host_source_manual_costs': 'unknown',
            'limits': ['Model cost text has no independent currency contract; do not sum it with AED reservations.',
                'Reservation, model attempt and linked research action may describe one charge, not three.',
                'Held liabilities and estimates are not settled costs. Host/storage/source/reviewer totals remain unknown.']}}


def run():
    socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(AssertionError('No network in fixture report'))
    checks = []
    assert union([(Decimal(4), Decimal(10)), (Decimal(8), Decimal(14))]) == Decimal(10)
    checks.append('overlapping model intervals counted once')
    with tempfile.TemporaryDirectory(prefix='saqr-course-measurement-') as temp:
        database = Database(Path(temp)/'fixture.db'); database.migrate()
        repository = CaseRepository(database)
        cases = []
        def case(label):
            ident = repository.create_case(title='Constructed '+label, description='No real buyer or supplier data.',
                category='fixture', jurisdiction='UAE', language='en', mandate={'operating_budget': '2'},
                completion={}, requirements=[], unresolved=[], data_label='development_fixture')
            cases.append(ident)
            return ident
        def reservation(cid, ident, status, value):
            database.execute('''INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at)
              VALUES (?,?,?,'fixture',?,?,?,?)''', (ident,cid,ident,status,value,value,timestamp(0)))
        def model(cid, ident, res, start, end, *, legacy=False):
            database.execute('''INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,created_at,
              started_at,finished_at,origin,operation_key,budget_reservation_id,accounting_version,dispatch_state,cost)
              VALUES (?,?,'offline_constructed','not_a_real_model','fixture',?,?,?,?,?,?,?,?,?,'999')''',
              (ident,cid,'completed' if end is not None else 'interrupted',timestamp(start),timestamp(start),
               timestamp(end) if end is not None else None,'legacy' if legacy else 'case_assistance',ident,res,1 if legacy else 2,'local'))
        def action(cid, ident, kind, res, start, end, model_id=None, cost=None):
            database.execute('''INSERT INTO research_actions(id,case_id,request_key,kind,status,input_json,
              result_json,budget_reservation_id,model_call_id,cost_aed,started_at,finished_at)
              VALUES (?,?,?,?,'completed','{}','{}',?,?,?,?,?)''',
              (ident,cid,ident,kind,res,model_id,cost,timestamp(start),timestamp(end) if end is not None else None))
        def marker(cid, key, stage, start, end, outcome=None):
            detail={'key':key,'stage':stage,'start':start,'end':end,'fixture_outcome':outcome}
            database.execute('INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at) VALUES (?,?,?, ?,?,?)',
              (cid+key,cid,'fixture','constructed_timing_marker',json.dumps(detail),timestamp(start)))
        complete=case('complete'); partial=case('partial'); interrupted=case('interrupted')
        for cid,label in zip(cases,['usable_complete_fixture','partial_fixture','interrupted_fixture']):
            marker(cid,'case_window','window',0,30,label)
        for ident,status,value in [('c-r1','settled','0.031'),('c-r2','settled','0.019'),('c-r3','settled','0.005'),('c-r4','settled','0.002')]:
            reservation(complete,ident,status,value)
        model(complete,'c-m1','c-r1',4,10);model(complete,'c-m2','c-r2',8,14)
        action(complete,'c-a1','model','c-r1',3,11,'c-m1','0.031')
        action(complete,'c-a2','model','c-r2',7,15,'c-m2','0.019')
        action(complete,'c-a3','read','c-r3',1,5,cost='0.005');action(complete,'c-a4','search','c-r4',14,17,cost='0.002')
        marker(complete,'workflow-a','workflow',0,2);marker(complete,'workflow-b','workflow',16,18)
        marker(complete,'supplier-wait','external_wait',18,25)
        reservation(partial,'p-r1','settled','0.03');reservation(partial,'p-r2','uncertain','0.04')
        model(partial,'p-m1','p-r1',4,8);model(partial,'p-m2','p-r2',12,None)
        model(partial,'p-legacy',None,0,0,legacy=True)
        action(partial,'p-a1','read',None,1,None)
        reservation(interrupted,'i-r1','uncertain','0.1000001')
        reservation(interrupted,'i-r2','settled','0')
        model(interrupted,'i-m1','i-r1',8,None)
        action(interrupted,'i-a1','model','i-r1',7,None,'i-m1')
        results=[report(repository.scoped(set(cases)),cid) for cid in cases]
        assert results[0]['cost']['settled_native_subtotal']=='0.057'
        assert Decimal(results[0]['time']['stage_union_seconds']['model'])==10
        assert Decimal(results[0]['time']['known_union_seconds'])==25
        assert Decimal(results[0]['time']['unobserved_seconds'])==5
        assert results[1]['cost']['held_or_uncertain_liability']=='0.04'
        assert results[1]['cost']['unreserved_model_ids']==['p-legacy']
        assert results[2]['cost']['held_or_uncertain_liability']=='0.1000001'
        assert all(r['cost']['full_case_cost'] is None and r['time']['queue_seconds'] is None for r in results)
        checks += ['exact decimals retained', 'model/action/reservation charge counted once',
            'unknown historic cost and timing remain unknown', 'open/interrupted intervals not invented',
            'settled zero is distinct from unknown full cost', 'complete/partial/interrupted fixtures represented']
        projection={
            'cases':database.fetch_all('SELECT id,data_label FROM cases ORDER BY id'),
            'model_calls':database.fetch_all('SELECT id,case_id,status,origin,operation_key,budget_reservation_id,started_at,finished_at,accounting_version,dispatch_state,cost FROM model_calls ORDER BY id'),
            'research_actions':database.fetch_all('SELECT id,case_id,kind,status,model_call_id,budget_reservation_id,cost_aed,started_at,finished_at FROM research_actions ORDER BY id'),
            'budget_reservations':database.fetch_all('SELECT id,case_id,operation_key,status,charged_aed,reserved_aed FROM budget_reservations ORDER BY id'),
            'fixture_markers':database.fetch_all("SELECT id,case_id,detail_json FROM audit_log WHERE event_type='constructed_timing_marker' ORDER BY id"),
        }
        (OUT/'measurement-fixture-records.json').write_text(json.dumps({'data':'constructed_development_fixture_only','records':projection},indent=2)+'\n')
        try: report(repository.scoped(set()),complete)
        except KeyError: checks.append('denied case rejected before usage aggregation')
        else: raise AssertionError('Denied case leaked into report')
        # A corrupted cross-case link is rejected, not silently joined or counted.
        database.execute('UPDATE research_actions SET model_call_id=? WHERE id=?',('p-m1','c-a1'))
        try: report(repository.scoped({complete}),complete)
        except ValueError: checks.append('cross-case accounting link stops report')
        else: raise AssertionError('Cross-case accounting joined')
        database.execute('UPDATE research_actions SET model_call_id=? WHERE id=?',('c-m1','c-a1'))
        def database_bytes():
            return {suffix:hashlib.sha256(Path(str(database.path)+suffix).read_bytes()).hexdigest()
                for suffix in ('','-wal') if Path(str(database.path)+suffix).exists()}
        stable=database_bytes()
        report(repository.scoped({complete}),complete)
        assert database_bytes()==stable
        checks.append('read-only reporting leaves fixture database bytes unchanged')
    source_paths=['backend/src/saqr/storage/model_usage.py','backend/src/saqr/storage/repository.py',
        'backend/src/saqr/controls/budget.py','backend/migrations/009_market_research.sql',
        'backend/migrations/015_case_budget.sql','backend/migrations/016_model_usage.sql']
    output={'status':'B01.1_constructed_baseline_passed','private_runtime_data_read':False,'network_calls':0,
        'runtime_writes':0,'fixture_database_retained':False,'record_projection':'measurement-fixture-records.json','independent_quality_claim':False,
        'checks':checks,'reports':results,
        'sources':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_paths},
        'next_work':'Freeze D1 measurement definitions before new runtime capture or Usage Analyst changes.'}
    (OUT/'measurement-baseline.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({'status':output['status'],'checks':len(checks),'scenarios':len(results),'runtime_writes':0},indent=2))


if __name__=='__main__':run()
