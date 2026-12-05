"""Native fictional quote recording must not refresh a supplier source date."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from saqr.model_service.service import ReplayModelService
from saqr.workflows.research_methods import prepare_records, refresh_answers, answer_source, review_fingerprint, record_answer
from saqr.workflows.research_order import source_fingerprint
from saqr.workflows.research_policy import source_check
from saqr.workflows.research_quotation_source import projection


def original(date, until):
    source = lambda text: {'page':1, 'excerpt':text}
    line, tax, total = 'Goods: 1 unit 100 each 100 total', 'Tax AED 0.', 'Grand total AED 100 including tax.'
    clauses = ([('other', 'Quotation date: '+date)] if date else []) + [('validity', 'Valid until '+until+'.')]
    text = '\n'.join(['AED', line, tax, total, *(t for _,t in clauses)])
    offer = dict(currency='AED', currency_source=source('AED'), quoted_grand_total='100', total_source=source(total),
        lines=[dict(id='goods', description='Goods', category='Goods', quantity='1', unit='unit', rate_basis='quantity',
                    unit_rate='100', quoted_total='100', source=source(line))],
        charges=[dict(kind='tax', description='Tax', amount='0', source=source(tax))],
        conditions=[dict(kind=kind, text=text, source=source(text)) for kind,text in clauses])
    return offer,text


def recorded(client, *, route='document', date=None, until='2099-12-31T00:00:00+00:00', case=None, key='currentness'):
    case = case or client.post('/api/demo').json()
    cid, sid = case['id'], case['suppliers'][0]['id']
    base = '/api/cases/'+cid
    offer,text = original(date,until)
    client.app.state.flow.model = ReplayModelService({'commercial_extraction':offer})
    if route == 'document':
        response = client.post(base+'/documents', params={'agent':'comparison','supplier_id':sid},
            files={'file':('fictional-quote.txt',text.encode(),'text/plain')})
        assert response.status_code == 201,response.text
        response = client.post(base+'/agents/commercial_intelligence/analyses',
            json={'document_id':response.json()['id'],'supplier_id':sid,'request_key':key})
        assert response.status_code == 201,response.text
        analysis = response.json()
        response = client.post(base+'/agent-analyses/'+analysis['id']+'/record',
            json={'offer':analysis['body']['offer'],'review_note':'Reviewed exact fictional source and its dates.'})
        assert response.status_code == 201,response.text
    else:
        response = client.post(base+'/events',json={'event_id':key,'event_type':'supplier_reply',
            'payload':{'supplier_id':sid,'subject':'Fictional quote','body':text}})
        assert response.status_code == 200,response.text
        message = client.get(base+'/engage/'+sid).json()['messages'][-1]
        response = client.post(base+'/messages/'+message['id']+'/review',
            json={'note':'Reviewed exact original reply and dates.','quotation':{'supplier_id':sid,'commercial':offer}})
        assert response.status_code == 200,response.text
    repo = client.app.state.repository
    quote = next(q for q in repo.latest_quotations(cid) if q['supplier_id']==sid)
    evidence = next(e for e in repo.evidence(cid) if e['id']==quote['source_evidence_id'])
    return case,quote,evidence


def saved(repo,cid,eid):
    return next(s for s in prepare_records(repo,cid,include_directory=False,full_inventory=True,this_case_only=True)[0] if s['id']==eid)


@pytest.mark.parametrize('route',['document','reply'])
@pytest.mark.parametrize('scenario',['expired','undated','stale_date','current'])
def test_original_dates_and_validity_control_native_research_not_record_time(client,route,scenario):
    today = datetime.now(UTC).date().isoformat()
    date = None if scenario=='undated' else '2020-01-01' if scenario in {'expired','stale_date'} else today
    until = '2020-01-01T00:00:00+00:00' if scenario=='expired' else '2099-12-31T00:00:00+00:00'
    case,quote,evidence = recorded(client,route=route,date=date,until=until)
    repo=client.app.state.repository
    before=repo.database.fetch_one('SELECT * FROM evidence WHERE id=?',(evidence['id'],))
    result=saved(repo,case['id'],evidence['id'])
    assert result['retrieved_at']==date
    assert result['retrieved_at']!=evidence['created_at']
    assert result['valid_until']==until
    expected='usable' if scenario=='current' else 'needs_refresh' if scenario=='stale_date' else 'lead_only'
    assert source_check(result,'product availability')['status']==expected
    assert source_check(answer_source(evidence,repo),'product availability')['status']==expected
    assert result['quotation_origin']['quotation_id']==quote['id']
    assert repo.database.fetch_one('SELECT * FROM evidence WHERE id=?',(evidence['id'],))==before
    assert repo.database.fetch_all('SELECT * FROM outbox')==[]


def state_for(source):
    return dict(sources=[deepcopy(source)],supplier_questions=[],findings=[],historical_suppliers=[],candidates=[],coverage=[])


def test_unchanged_current_quotation_keeps_its_derived_bindings(client):
    case,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat())
    repo=client.app.state.repository
    state=state_for(saved(repo,case['id'],evidence['id']))
    refresh_answers(repo,case['id'],state)
    bindings=(review_fingerprint(state),source_fingerprint(state),state['sources'][0]['case_evidence_binding'])
    refresh_answers(repo,case['id'],state)
    assert source_check(state['sources'][0])['status']=='usable'
    assert not state.get('directory_invalidated')
    assert bindings==(review_fingerprint(state),source_fingerprint(state),state['sources'][0]['case_evidence_binding'])


def test_time_only_native_expiry_invalidates_projection_and_review_without_history_write(client,monkeypatch):
    now=datetime.now(UTC)
    until=(now+timedelta(minutes=1)).isoformat()
    case,quote,evidence=recorded(client,date=now.date().isoformat(),until=until)
    repo=client.app.state.repository
    state=state_for(saved(repo,case['id'],evidence['id']))
    before=repo.database.fetch_one('SELECT * FROM evidence WHERE id=?',(evidence['id'],))
    bindings=(review_fingerprint(state),source_fingerprint(state))
    monkeypatch.setattr('saqr.domain.validity.clock',lambda:now+timedelta(minutes=2))
    refresh_answers(repo,case['id'],state)
    assert state['sources'][0]['quotation_origin']['status']=='expired'
    assert source_check(state['sources'][0])['status']!='usable'
    assert state['directory_invalidated']
    assert bindings!=(review_fingerprint(state),source_fingerprint(state))
    assert repo.database.fetch_one('SELECT * FROM evidence WHERE id=?',(evidence['id'],))==before


def test_new_native_revision_keeps_old_source_as_a_lead_and_invalidates_old_binding(client):
    today=datetime.now(UTC).date().isoformat()
    case,first,evidence=recorded(client,date=today)
    repo=client.app.state.repository
    state=state_for(saved(repo,case['id'],evidence['id']))
    before=deepcopy(repo.quotations(case['id']))
    _,second,current_evidence=recorded(client,date=today,case=case,key='new-native-revision')
    refresh_answers(repo,case['id'],state)
    old=state['sources'][0]
    assert old['quotation_origin']['status']=='superseded'
    assert old['text']==evidence['passage'] and source_check(old)['status']=='lead_only'
    assert state['directory_invalidated']
    assert source_check(saved(repo,case['id'],current_evidence['id']))['status']=='usable'
    assert second['revision']==first['revision']+1
    assert next(q for q in repo.quotations(case['id']) if q['id']==first['id'])==next(q for q in before if q['id']==first['id'])


def test_changed_original_bytes_withhold_current_source_even_when_retained_text_is_unchanged(client):
    case,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat())
    repo=client.app.state.repository
    source=saved(repo,case['id'],evidence['id'])
    assert source_check(source)['status']=='usable'
    document=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(evidence['document_id'],))
    Path(document['storage_path']).write_text('Different fictional original')
    result=saved(repo,case['id'],evidence['id'])
    assert result['quotation_origin']['status']=='unresolved' and result['retrieved_at'] is None
    assert source_check(result)['status']=='lead_only'
    assert result['quotation_origin']['binding']!=source['quotation_origin']['binding']


def test_case_rights_precede_any_quotation_origin_read(client,monkeypatch):
    case,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat())
    repo=client.app.state.repository.scoped(set())
    original_fetch=repo.database.fetch_all
    def checked(sql,*args,**kwargs):
        if 'FROM quotations' in sql:pytest.fail('Origin body must not precede current source-case access')
        return original_fetch(sql,*args,**kwargs)
    monkeypatch.setattr(repo.database,'fetch_all',checked)
    with pytest.raises((PermissionError,KeyError)):projection(repo,evidence)


def test_saved_operator_never_replaces_an_established_unauthorized_reader(client):
    from saqr.controls.operations import acting_as
    case,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat())
    repo=client.app.state.repository
    owner=client.app.state.access.ensure_development_principal().id
    with acting_as('unassigned-source-reader'):
        with pytest.raises(PermissionError):projection(repo,evidence,principal_id=owner)


def test_unsupported_source_timestamp_keeps_unknown_instead_of_assuming_a_timezone(client):
    date=datetime.now(UTC).strftime('%Y-%m-%dT00:00:00')
    case,_,evidence=recorded(client,date=date)
    result=saved(client.app.state.repository,case['id'],evidence['id'])
    assert result['retrieved_at'] is None and result['quotation_origin']['status']=='date_unknown'
    assert source_check(result)['status']=='lead_only'


def test_flat_native_expiry_cannot_mask_expiry_in_complete_original(client):
    case,quote,evidence=recorded(client,date=datetime.now(UTC).date().isoformat(),until='2020-01-01T00:00:00+00:00')
    repo=client.app.state.repository
    # Isolated predecessor fixture: old flat records remain readable. Their
    # later flat field must not replace the retained complete-source expiry.
    repo.database.execute('UPDATE quotations SET commercial_json=NULL,valid_until=? WHERE id=?',
        ('2099-12-31T00:00:00+00:00',quote['id']))
    result=saved(repo,case['id'],evidence['id'])
    assert result['quotation_origin']['status']=='expired'
    assert result['valid_until']=='2020-01-01T00:00:00+00:00'
    assert source_check(result)['status']=='lead_only'


@pytest.mark.parametrize('scenario',['current','undated','expired'])
def test_native_supplier_question_accepts_only_a_current_known_quote_origin(client,scenario):
    from test_research_methods import candidate_with_questions
    repo=client.app.state.repository
    cid,_,_,_,sid,qid=candidate_with_questions(repo)
    case=repo.get_case_view(cid)
    date=None if scenario=='undated' else datetime.now(UTC).date().isoformat()
    until='2020-01-01T00:00:00+00:00' if scenario=='expired' else '2099-12-31T00:00:00+00:00'
    _,_,evidence=recorded(client,route='reply',date=date,until=until,case=case)
    assert evidence['supplier_id']==sid
    response=client.post('/api/cases/'+cid+'/agents/research/questions/'+qid+'/answer',json={'evidence_id':evidence['id']})
    assert response.status_code==(200 if scenario=='current' else 409),response.text
    saved_question=repo.database.fetch_one('SELECT * FROM unresolved_questions WHERE id=?',(qid,))
    assert saved_question['status']==('resolved' if scenario=='current' else 'open')


def test_late_origin_change_rolls_back_native_answer_publication(client,monkeypatch):
    from test_research_methods import candidate_with_questions
    from saqr.workflows import research_methods
    repo=client.app.state.repository
    cid,_,_,_,_,qid=candidate_with_questions(repo)
    _,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat(),case=repo.get_case_view(cid))
    document=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(evidence['document_id'],))
    original_answer_source=research_methods.answer_source
    calls=[]
    def changed(*args,**kwargs):
        calls.append(True)
        if len(calls)==2:Path(document['storage_path']).write_text('Changed fictional original before publication')
        return original_answer_source(*args,**kwargs)
    monkeypatch.setattr(research_methods,'answer_source',changed)
    with pytest.raises(ValueError,match='changed or expired'):
        record_answer(repo,cid,qid,evidence['id'])
    assert repo.database.fetch_one('SELECT status FROM unresolved_questions WHERE id=?',(qid,))['status']=='open'
    assert repo.database.fetch_all("SELECT * FROM audit_log WHERE event_type='research_answer_recorded' AND case_id=?",(cid,))==[]


def test_demo_same_text_evidence_keeps_exact_identity_and_stable_origin_bindings(client):
    case=client.post('/api/demo').json()
    cid=case['id'];base='/api/cases/'+cid;repo=client.app.state.repository
    before=repo.database.fetch_all('SELECT * FROM evidence WHERE case_id=?',(cid,))
    repeated=[e['id'] for e in before if e['passage']=='Quoted chair model states compliance with EN 1335.']
    assert len(repeated)==2  # Different fixture suppliers, identical source wording.
    response=client.post(base+'/agents/research/start',json={
        'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi',
        'request_key':'exact-demo-origin','max_requests':12,'minutes':5})
    assert response.status_code==200,response.text
    bindings=None
    for _ in range(2):
        research=client.get(base).json()['research']
        assert research['status']=='internal_only'
        assert research['usage']['requests']==1 and research['usage']['model_units']==0
        assert [action['kind'] for action in research['actions']]==['search']
        assert research['actions'][0]['result']['retrieval']['pools']['public_index']['status']=='disabled'
        sources=research['state']['sources']
        assert all(s['id']==s['case_evidence_id'] for s in sources if s.get('case_evidence_id'))
        assert set(repeated)<={s['id'] for s in sources}
        quotes=[s for s in sources if s.get('quotation_origin')]
        assert quotes and all(source_check(s)['status']=='lead_only' for s in quotes)
        current=[(s['id'],s.get('quotation_origin'),s.get('case_evidence_binding')) for s in sources]
        assert bindings is None or current==bindings
        bindings=current
    assert repo.database.fetch_all('SELECT * FROM evidence WHERE case_id=?',(cid,))==before
    assert repo.database.fetch_all('SELECT * FROM outbox')==[]


def test_document_origin_access_and_verification_keep_fresh_bounded_reads(client,monkeypatch):
    from contextlib import contextmanager
    case,_,evidence=recorded(client,date=datetime.now(UTC).date().isoformat())
    repo=client.app.state.repository;original_snapshot=repo.database.read_snapshot;opened=[]
    @contextmanager
    def snapshot(**kwargs):
        if repo.database._read_connection.get() is None or kwargs.get('fresh'):
            opened.append(kwargs)
        with original_snapshot(**kwargs) as connection:
            yield connection
    monkeypatch.setattr(repo.database,'read_snapshot',snapshot)
    assert projection(repo,evidence)['quotation_origin']['status']=='current'
    assert opened and max(item.get('timeout',10) for item in opened)<=.05
    assert sum(bool(item.get('fresh')) for item in opened)>=4
