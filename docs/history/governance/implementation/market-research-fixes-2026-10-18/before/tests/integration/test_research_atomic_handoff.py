import pytest
from test_market_research_loop import start


def test_candidate_question_failure_rolls_back_all_writes(repository,monkeypatch):
    case,flow,*_=start(repository);done=flow.drive(case);candidate=done['state']['candidates'][0]
    def fail(*args,**kwargs):raise ValueError('Injected question persistence failure')
    monkeypatch.setattr('saqr.workflows.market_research.save_questions',fail)
    with pytest.raises(ValueError,match='Injected'):
        flow.save_candidate(case,**{k:candidate[k] for k in ['source_id','name','website','passage']},handoff_to='qualification')
    assert repository.suppliers(case)==[] and repository.evidence(case)==[]
    assert not repository.database.fetch_one("SELECT id FROM audit_log WHERE case_id=? AND event_type='supplier_added'",(case,))


def test_repeated_handoff_and_worker_wake_are_idempotent(repository,monkeypatch):
    case,flow,*_=start(repository);candidate=flow.drive(case)['state']['candidates'][0]
    wakes=[]
    monkeypatch.setattr(repository,'wake_run',lambda ident:wakes.append((ident,len(repository.evidence(ident)))))
    payload={k:candidate[k] for k in ['source_id','name','website','passage']}
    first=flow.save_candidate(case,**payload,handoff_to='qualification')
    second=flow.save_candidate(case,**payload,handoff_to='qualification')
    assert first==second and len(repository.evidence(case))==1
    entries=repository.database.fetch_all("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='agent_entry'",(case,))
    assert sum('workflow_handoff' in row['detail_json'] for row in entries)==1
    assert all(count==1 for _,count in wakes)


def test_answer_rereads_active_state_after_same_second_interleave(repository,monkeypatch):
    from test_research_methods import candidate_with_questions,evidence
    from saqr.workflows.research_methods import record_answer
    from saqr.storage.database import read_json,json_text
    case,flow,_,_,supplier,question=candidate_with_questions(repository)
    answer=evidence(repository,case,supplier)
    original=repository.require_case
    fired=False
    def interleave(ident):
        nonlocal fired
        value=original(ident)
        if not fired:
            fired=True
            row=repository.database.fetch_one('SELECT state_json,updated_at FROM market_research WHERE case_id=?',(case,))
            state=read_json(row['state_json']);state['phase']='review';state['pending']={'action':'review','batch':0}
            repository.database.execute("UPDATE market_research SET status='running',state_json=?,updated_at=? WHERE case_id=?",(json_text(state),row['updated_at'],case))
        return value
    monkeypatch.setattr(repository,'require_case',interleave)
    with pytest.raises(ValueError,match='Pause research'):record_answer(repository,case,question,answer)
    row=repository.database.fetch_one('SELECT state_json,status FROM market_research WHERE case_id=?',(case,))
    assert row['status']=='running' and read_json(row['state_json'])['phase']=='review'
    assert repository.database.fetch_one('SELECT status FROM unresolved_questions WHERE id=?',(question,))['status']=='open'
