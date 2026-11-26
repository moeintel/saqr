"""Read retained case accounting once and keep unmeasured costs unknown."""
from datetime import datetime

from saqr.controls.budget import budget_view,exact_sum,operating_amount,OperatingAccountingError


def measured_seconds(rows):
    intervals=[]
    for row in rows:
        if not row['finished_at']:continue
        start,end=map(datetime.fromisoformat,(row['started_at'],row['finished_at']))
        if end>=start:intervals.append((start,end))
    if not intervals:return None
    merged=[]
    for start,end in sorted(intervals):
        if merged and start<=merged[-1][1]:merged[-1]=(merged[-1][0],max(end,merged[-1][1]))
        else:merged.append((start,end))
    return round(sum((end-start).total_seconds() for start,end in merged),6)


def case_measurements(repository, case_id):
    repository.require_case(case_id)
    with repository.database.read_snapshot(fresh=True) as con:
        budget=budget_view(con,case_id)
        spans=[dict(r) for r in con.execute('SELECT * FROM operation_spans WHERE case_id=? ORDER BY started_at,id',(case_id,))]
        reservations=budget['reservations']
        try:
            settled=str(exact_sum(operating_amount(r['charged_aed'],derived=True) for r in reservations if r['status']=='settled'))
            held=str(exact_sum(operating_amount(r['charged_aed'],derived=True) for r in reservations if r['status']!='settled'))
        except OperatingAccountingError:settled=held=None
        unmatched=con.execute("SELECT COUNT(*) FROM model_calls WHERE case_id=? AND budget_reservation_id IS NULL AND dispatch_state IN ('attempted','legacy')",(case_id,)).fetchone()[0]
        unlinked=con.execute("SELECT COUNT(*) FROM research_actions WHERE case_id=? AND budget_reservation_id IS NULL AND cost_aed IS NULL",(case_id,)).fetchone()[0]
        stages={stage:{'measured_seconds':measured_seconds([r for r in spans if r['stage']==stage]),
                       'observations':sum(r['stage']==stage for r in spans),
                       'unfinished':sum(r['stage']==stage and r['finished_at'] is None for r in spans)}
                for stage in ('queue','source','model','workflow','external_wait')}
    return {'case_id':case_id,'scope':'All retained case records; separate from the call-table filters',
            'timing':stages,'observed_wall_seconds':measured_seconds(spans),
            'accounting_status':budget['accounting_status'],'accounting_error':budget['accounting_error'],
            'settled_aed':settled,'held_aed':held,'committed_aed':budget['committed_aed'],
            'unlinked_model_costs':unmatched,'unlinked_source_costs':unlinked,
            'needs_reconciliation':budget['needs_reconciliation'],
            'full_cost_aed':None,'unmeasured_costs':['host','storage','shared acquisition allocation','manual review'],
            'notice':'Intervals overlap and are not additive. Only new observations are measured; earlier gaps and unfinished spans stay unknown. Waiting-state time includes polling or buyer delay; it is not measured supplier response time. Each budget reservation is counted once, including failed work.'}
