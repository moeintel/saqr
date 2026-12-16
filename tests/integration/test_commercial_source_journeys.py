"""Adversarial and valid upload → review → record → compare journeys (offline)."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
from hashlib import sha256

from saqr.storage.database import utc_now
import pytest

from saqr.model_service.service import ReplayModelService
from test_integrity_remediation import sourcing_case, fact, structured_offer, requirement


def source(text):
    return {'page':1, 'excerpt':text}


OBSERVED = '2026-01-01T00:00:00+00:00'
UNTIL = '2099-12-31T00:00:00+00:00'


def financial_pair(client, *, tco=False, prices=('100','110'), minimum=2, period='annual'):
    repo, cid, base, first = sourcing_case(client, [dict(key='available',label='Available',value=True,mandatory=True,operator='true')])
    completion = {'minimum_qualified_suppliers':minimum,'minimum_comparable_quotes':minimum}
    if tco:
        completion['tco'] = {'years':3,'components':[{'key':'maintenance','label':'Maintenance','period':period}]}
    from saqr.contracts.schemas import CompletionInput
    completion=CompletionInput.model_validate(completion).model_dump()
    # Native fixture creation sets the existing declared completion contract.
    repo.database.execute('UPDATE cases SET completion_json=? WHERE id=?',(json.dumps(completion),cid))
    second = client.post(base+'/suppliers',json={'name':'Premium fictional supplier'}).json()['id']
    for sid, price in zip((first,second),prices):
        repo.add_evidence(cid,dict(supplier_id=sid,claim_key='available',claim_type='availability',value=True,
            evidence_status='supported',source_label='Fictional availability',passage='Available.',observed_at=utc_now()))
        raw, text = financial_offer(price)
        doc=retained_document(client,base,sid,text)
        evidence = repo.add_evidence(cid,dict(supplier_id=sid,document_id=doc,claim_key='quotation',claim_type='commercial_terms',
            value={},evidence_status='supplier_stated',source_label='Fictional quotation',passage=text))
        response=client.post(base+'/quotations',json={'supplier_id':sid,'commercial':raw,'source_evidence_id':evidence})
        assert response.status_code==201,response.text
    return repo,cid,base,(first,second)


def financial_offer(price, quantity='1'):
    total=str(Decimal(price)*Decimal(quantity))
    clause=f'Goods: {quantity} units at AED {price} each, total {total}.'
    end=f'Valid until {UNTIL}.'
    observed='Observed at: '+OBSERVED
    text='\n'.join(('AED',clause,'Tax AED 0.',f'Grand total AED {total} including tax.',end,observed))
    raw=dict(currency='AED',currency_source=source('AED'),quoted_grand_total=total,
        quoted_total_basis='including_tax',total_source=source(f'Grand total AED {total} including tax.'),
        lines=[dict(id='goods',category='Goods',description='Goods',quantity=quantity,unit='units',rate_basis='quantity',
                    unit_rate=price,quoted_total=total,source=source(clause))],
        charges=[dict(description='Tax',kind='tax',amount='0',source=source('Tax AED 0.'))],
        conditions=[dict(kind='validity',text=end,source=source(end)),dict(kind='other',text=observed,source=source(observed))])
    return raw,text


def retained_document(client, base, sid, text):
    response=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},
        files={'file':('fictional-financial.txt',text.encode(),'text/plain')})
    assert response.status_code==201,response.text
    return response.json()['id']


def cost_record(client, base, sid, amount, *, period='annual', included=False, text=None, raw_wire=None, **changes):
    price=f'AED {amount}'+(' per year' if period=='annual' else '')
    inclusion=('included in quotation'+(' for 3 years' if period=='annual' else '')) if included else 'additional to quotation'
    text=text or f'Maintenance: {price}; {inclusion}.\nObserved at: {OBSERVED}\nValid until: {UNTIL}'
    doc=retained_document(client,base,sid,text)
    payload=dict(supplier_id=sid,document_id=doc,claim_key='maintenance',claim_type='lifecycle_cost',
        value=dict(amount=amount,currency='AED',period=period,included_in_offer=included),
        evidence_status='supported',source_label='Fictional maintenance statement',passage=text,
        observed_at=OBSERVED,valid_until=UNTIL,scope='offer:'+next(q['id'] for q in client.app.state.repository.latest_quotations(base.split('/')[-1]) if q['supplier_id']==sid),**changes)
    if raw_wire:
        payload['value']['amount']='RAW_WIRE_LITERAL'
        wire=json.dumps(payload).replace('"RAW_WIRE_LITERAL"',raw_wire)
        response=client.post(base+'/evidence',content=wire,headers={'Content-Type':'application/json'})
    else:
        response=client.post(base+'/evidence',json=payload)
    assert response.status_code==201,response.text
    return response.json()


def benchmark_record(client, base, sid, *, price='90', document=None, passage='No price is stated.', **changes):
    payload=dict(supplier_id=sid,document_id=document,claim_key='benchmark-goods',claim_type='commercial_benchmark',
        value=dict(line_id='goods',unit='units',quantity='1',duration=None,currency='AED',unit_rate=price,
            equivalent_scope_confirmed=True,observed_at=OBSERVED,observation_type='quotation',comparison_basis='Same Goods and exact native charging dimensions'),
        evidence_status='supported',source_label='Fictional benchmark',passage=passage,observed_at=OBSERVED,valid_until=UNTIL)
    payload.update(changes)
    response=client.post(base+'/evidence',json=payload)
    assert response.status_code==201,response.text
    return response.json()


def native_benchmark(client, base):
    sid=client.post(base+'/suppliers',json={'name':'Fictional benchmark origin'}).json()['id']
    raw,text=financial_offer('90')
    doc=retained_document(client,base,sid,text)
    eid=client.post(base+'/evidence',json=dict(supplier_id=sid,document_id=doc,claim_key='quotation',claim_type='commercial_terms',
        value={},evidence_status='supplier_stated',source_label='Native complete origin',passage=text)).json()['id']
    quote=client.post(base+'/quotations',json={'supplier_id':sid,'commercial':raw,'source_evidence_id':eid})
    assert quote.status_code==201,quote.text
    record=benchmark_record(client,base,sid,document=doc,passage=raw['lines'][0]['source']['excerpt'])
    return record,doc,raw,text


@pytest.mark.parametrize('bad',['unsupported string','unsupported number','cropped conditional','page conflict','aggregate conflict','expired','wrong currency','wrong period','missing inclusion','wrong supplier','numeric wire'])
def test_native_lifecycle_source_integrity_positive_and_negative(client,bad):
    repo,cid,base,sids=financial_pair(client,tco=True,minimum=1)
    good=cost_record(client,base,sids[0],'20')
    cost_record(client,base,sids[1],'5',included=True)
    before=client.post(base+'/compare').json()
    assert before['status']=='decision_ready' and before['recommendation']['supplier_id']==sids[1], before
    assert [Decimal(r['tco']['total']) for r in before['comparison']]==[Decimal('160'),Decimal('110')]
    original=deepcopy(repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,)))
    changes={'supersedes_id':good['id'],'version':2}
    text=None;amount='20';wire=None
    if bad.startswith('unsupported'):text='Technical support is available. No maintenance price is stated.'
    if bad=='unsupported number':amount=20.0
    if bad=='cropped conditional':text='Maintenance: AED 20 per year; additional to quotation.\nOnly available with a separate paid contract.\nObserved at: '+OBSERVED+'\nValid until: '+UNTIL
    if bad=='numeric wire':wire='0.10000000000000001';amount='0.10000000000000001'
    bad_record=cost_record(client,base,sids[0],amount,text=text,raw_wire=wire,**changes)
    if bad in {'page conflict','aggregate conflict'}:
        field='pages_json' if bad=='page conflict' else 'extracted_text'
        value=json.dumps([{'page':1,'text':'No maintenance price.'}]) if field=='pages_json' else 'No maintenance price.'
        repo.database.execute(f'UPDATE documents SET {field}=? WHERE id=?',(value,bad_record['document_id']))
    if bad in {'wrong currency','wrong period','missing inclusion'}:
        value=bad_record['value'];value[{'wrong currency':'currency','wrong period':'period','missing inclusion':'included_in_offer'}[bad]]={'wrong currency':'USD','wrong period':'one_time','missing inclusion':None}[bad]
        repo.database.execute('UPDATE evidence SET value_json=? WHERE id=?',(json.dumps(value),bad_record['id']))
    if bad=='expired':repo.database.execute('UPDATE evidence SET valid_until=? WHERE id=?',('2000-01-01',bad_record['id']))
    if bad=='wrong supplier':repo.database.execute('UPDATE documents SET supplier_id=? WHERE id=?',(sids[1],bad_record['document_id']))
    if bad=='cropped conditional':repo.database.execute('UPDATE evidence SET passage=? WHERE id=?',('Maintenance: AED 20 per year; additional to quotation.',bad_record['id']))
    view=repo.get_case_view(cid);assert view['latest_decision_package']['is_stale']
    after=client.post(base+'/compare');assert after.status_code==200,after.text
    result=after.json();assert result['status']=='incomplete' and result['recommendation']['supplier_id'] is None
    assert all(r['ranking'] is None for r in result['comparison'])
    row=next(r for r in result['comparison'] if r['supplier_id']==sids[0])
    assert row['tco']['total'] is None and row['commercial_action']=='HOLD' and row['ranking'] is None
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE id=?',(original[0]['id'],))==original
    assert repo.get_case_view(cid)['latest_decision_package']['recommendation']['supplier_id'] is None
    assert not repo.database.fetch_all('SELECT * FROM model_calls') and not repo.database.fetch_all('SELECT * FROM outbox')


def test_raw_json_precision_is_retained_without_authoritative_ranking(client):
    repo,cid,base,sids=financial_pair(client,tco=True,prices=('100','100'),period='one_time')
    literal='0.10000000000000001';other='0.100000000000000005'
    good=cost_record(client,base,sids[0],literal,period='one_time')
    cost_record(client,base,sids[1],other,period='one_time')
    before=client.post(base+'/compare').json()
    assert before['status']=='decision_ready' and before['recommendation']['supplier_id']==sids[1], before
    bad=cost_record(client,base,sids[0],literal,period='one_time',raw_wire=literal,supersedes_id=good['id'],version=2)
    assert type(bad['value']['amount']) is float and bad['value']['amount']==0.1
    assert repo.evidence(cid)[0]['value']['amount']==0.1
    after=client.post(base+'/compare').json()
    assert after['status']=='incomplete' and after['recommendation']['supplier_id'] is None
    row=next(r for r in before['comparison'] if r['supplier_id']==sids[0])
    assert Decimal(row['tco']['total'])==Decimal('100.10000000000000001')


@pytest.mark.parametrize('bad',['no source price','numeric','missing origin','missing supplier','cropped condition','unknown governing clause','page conflict','aggregate conflict','wrong currency','wrong basis','purchase claim','withdrawn source','invented item scope'])
def test_native_benchmark_requires_complete_origin_without_blocking_supported_quotes(client,bad):
    repo,cid,base,sids=financial_pair(client)
    record,doc,raw,text=native_benchmark(client,base)
    before=client.post(base+'/compare').json()
    priced=next(r for r in before['comparison'] if r['supplier_id']==sids[0])
    assert priced['commercial']['benchmarks'][0]['conditional_opportunity']=='10.00'
    assert before['status']=='decision_ready'
    value=deepcopy(record['value'])
    if bad=='numeric':value['unit_rate']=90.0
    if bad=='wrong currency':value['currency']='USD'
    if bad=='wrong basis':value['unit']='hours'
    if bad=='purchase claim':value['observation_type']='purchase'
    repo.database.execute('UPDATE evidence SET value_json=? WHERE id=?',(json.dumps(value),record['id']))
    if bad=='missing origin':repo.database.execute('UPDATE evidence SET document_id=NULL WHERE id=?',(record['id'],))
    if bad=='missing supplier':repo.database.execute('UPDATE evidence SET supplier_id=NULL WHERE id=?',(record['id'],))
    if bad in {'no source price','cropped condition','unknown governing clause','page conflict','aggregate conflict'}:
        full='This supplier states no price.' if bad=='no source price' else text+('\nMembers receive this price.' if bad=='unknown governing clause' else '\nOnly if another service is purchased.')
        pages=json.dumps([{'page':1,'text':full}])
        if bad!='aggregate conflict':repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?',(pages,doc))
        if bad!='page conflict':repo.database.execute('UPDATE documents SET extracted_text=? WHERE id=?',(full,doc))
    if bad=='withdrawn source':
        source_eid=repo.financial_source_contexts(cid)[record['id']]['source_evidence_id']
        repo.database.execute("UPDATE evidence SET evidence_status='unresolved' WHERE id=?",(source_eid,))
    if bad=='invented item scope':
        quote=repo.latest_quotations(cid)[-1]
        quote=next(q for q in repo.latest_quotations(cid) if q['supplier_id']==record['supplier_id'])
        altered=deepcopy(quote['commercial']);altered['lines'][0]['description']='Different goods'
        repo.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?',(json.dumps(altered),quote['id']))
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    after=client.post(base+'/compare').json()
    assert after['status']=='decision_ready'  # Optional benchmarks do not invalidate valid offers.
    for row in after['comparison']:
        assert not row.get('commercial',{}).get('benchmarks')
    assert repo.get_case_view(cid)['latest_decision_package']['comparison']==after['comparison']


@pytest.mark.parametrize('amount',['0','0.000','1000000000000','0.000000000001'])
@pytest.mark.parametrize('period',['annual','one_time'])
def test_supported_native_cost_boundaries_preserve_original_formulas(client,amount,period):
    repo,cid,base,sids=financial_pair(client,tco=True,period=period)
    first=cost_record(client,base,sids[0],amount,period=period)
    cost_record(client,base,sids[1],amount,period=period)
    result=client.post(base+'/compare').json()
    assert result['status']=='decision_ready',result
    row=next(r for r in result['comparison'] if r['supplier_id']==sids[0])
    assert Decimal(row['tco']['total'])==Decimal(100)+Decimal(amount)*(3 if period=='annual' else 1)
    assert repo.database.fetch_one('SELECT value_json FROM evidence WHERE id=?',(first['id'],))['value_json']==json.dumps(first['value'],ensure_ascii=False,separators=(',',':'),sort_keys=True)


@pytest.mark.parametrize('bad',['0.0000000000001','1000000000001','1.1111111111111111111111111111','-1',False,None,'NaN','1e2'])
def test_unsupported_monetary_inputs_remain_documentary_and_hold(client,bad):
    repo,cid,base,sids=financial_pair(client,tco=True)
    good=cost_record(client,base,sids[0],'0')
    cost_record(client,base,sids[1],'0')
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    cost_record(client,base,sids[0],bad,supersedes_id=good['id'],version=2)
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete' and result['recommendation']['supplier_id'] is None
    assert all(row['ranking'] is None for row in result['comparison'])


def test_current_offer_version_and_horizon_are_required_without_rewriting_history(client):
    repo,cid,base,sids=financial_pair(client,tco=True)
    first=cost_record(client,base,sids[0],'0')
    cost_record(client,base,sids[1],'5',included=True)
    good=client.post(base+'/compare').json();assert good['status']=='decision_ready'
    raw,text=financial_offer('100');doc=retained_document(client,base,sids[0],text)
    eid=repo.add_evidence(cid,dict(supplier_id=sids[0],document_id=doc,claim_key='quotation',claim_type='commercial_terms',value={},
        evidence_status='supported',source_label='Explicit revised native source',passage=text))
    quote=client.post(base+'/quotations',json={'supplier_id':sids[0],'commercial':raw,'source_evidence_id':eid})
    assert quote.status_code==201,quote.text
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    result=client.post(base+'/compare').json();assert result['status']=='incomplete'
    cost_record(client,base,sids[0],'0',supersedes_id=first['id'],version=2)
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    case=repo.require_case(cid);completion=deepcopy(case['completion']);completion['tco']['years']=3.5
    repo.revise_authority(cid,case['mandate'],completion,'Buyer changed the declared lifecycle horizon',case['active_authority_version'])
    assert client.post(base+'/compare').json()['status']=='incomplete'  # Included 3 years cannot cover 3.5.
    assert len(repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,)))==4


def test_all_benchmark_publication_consumers_use_the_same_native_origin(client):
    repo,cid,base,sids=financial_pair(client)
    benchmark,doc,_,_=native_benchmark(client,base)
    raw,text=financial_offer('100')
    target=retained_document(client,base,sids[0],text)
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    response=client.post(base+'/agents/comparison/analyses',json={'supplier_id':sids[0],'document_id':target,'request_key':'benchmark-positive-native'})
    assert response.status_code==201,response.text
    original=deepcopy(response.json());assert original['body']['assessment']['benchmarks'][0]['conditional_opportunity']=='10.00'
    recorded=client.post(base+'/agent-analyses/'+original['id']+'/record',json={'offer':raw,'review_note':'Reviewed complete native benchmark and target sources'})
    assert recorded.status_code==201,recorded.text
    stored=repo.database.fetch_one('SELECT body_json FROM agent_analyses WHERE id=?',(original['id'],))
    assert json.loads(stored['body_json'])['assessment']['benchmarks'][0]['conditional_opportunity']=='10.00'
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    repo.database.execute('UPDATE documents SET pages_json=?,extracted_text=? WHERE id=?',(json.dumps([{'page':1,'text':'No price is stated.'}]),'No price is stated.',doc))
    assert client.get(base+'/agent-analyses/'+original['id']).json()['is_stale']
    assert repo.database.fetch_one('SELECT body_json FROM agent_analyses WHERE id=?',(original['id'],))==stored
    fresh=client.post(base+'/agents/comparison/analyses',json={'supplier_id':sids[0],'document_id':target,'request_key':'benchmark-negative-native'})
    assert fresh.status_code==201,fresh.text
    assert fresh.json()['body']['assessment']['benchmarks']==[]
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']==[]
    second=client.post(base+'/agent-analyses/'+fresh.json()['id']+'/record',json={'offer':raw,'review_note':'Retained unsupported benchmark; no financial reuse'})
    assert second.status_code==201,second.text
    saved=repo.database.fetch_one('SELECT body_json FROM agent_analyses WHERE id=?',(fresh.json()['id'],))
    assert json.loads(saved['body_json'])['assessment']['benchmarks']==[]


@pytest.mark.parametrize('value',[True,False,None,7,0.125,'plain text',[1,'two'],{'score':3.75,'quantity':2}])
def test_legacy_generic_nonfinancial_evidence_keeps_its_types(client,value):
    repo,cid,base,sids=financial_pair(client)
    # Existing money-contract negotiation still rejects old mutation clients.
    previous=deepcopy(repo.evidence(cid))
    client.headers.pop('X-Saqr-Money-Contract')
    payload=dict(supplier_id=sids[0],claim_key='authored-general',claim_type='sourcing_claim',
        value=value,evidence_status='unresolved',source_label='Fictional general observation',passage='General source observation.')
    rejected=client.post(base+'/evidence',json=payload)
    assert rejected.status_code==409 and rejected.json()['code']=='money_contract_required'
    assert repo.evidence(cid)==previous
    client.headers['X-Saqr-Money-Contract']='decimal-v1'
    response=client.post(base+'/evidence',json=payload)
    assert response.status_code==201,response.text
    assert response.json()['value']==value and type(response.json()['value']) is type(value)
    native=next(e for e in repo.evidence(cid) if e['id']==response.json()['id'])
    assert native['value']==value and type(native['value']) is type(value)


@pytest.mark.parametrize('corruption',['file changed','forged retained extraction'])
def test_original_native_bytes_govern_benchmark_authority(client,corruption):
    repo,cid,base,sids=financial_pair(client)
    record,doc,raw,text=native_benchmark(client,base)
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    stored=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(doc,))
    content=b'Original source states no price.'
    Path(stored['storage_path']).write_bytes(content)
    if corruption=='forged retained extraction':
        repo.database.execute('UPDATE documents SET sha256=? WHERE id=?',(sha256(content).hexdigest(),doc))
    # In the second scenario hash and file agree, but both retained price
    # representations still falsely claim the original source said AED 90.
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    result=client.post(base+'/compare').json()
    assert result['status']=='decision_ready'
    assert all(not r.get('commercial',{}).get('benchmarks') for r in result['comparison'])


def test_unclassified_native_source_tail_cannot_hide_behind_a_matching_excerpt(client):
    repo,cid,base,sids=financial_pair(client)
    old,_,raw,text=native_benchmark(client,base)
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    complete=text+'\nMembers receive this price.'
    doc=retained_document(client,base,old['supplier_id'],complete)
    eid=repo.add_evidence(cid,dict(supplier_id=old['supplier_id'],document_id=doc,claim_key='quotation',claim_type='commercial_terms',
        value={},evidence_status='supported',source_label='Complete original with governing tail',passage=complete))
    quote=client.post(base+'/quotations',json={'supplier_id':old['supplier_id'],'commercial':raw,'source_evidence_id':eid})
    assert quote.status_code==201,quote.text  # Existing structured admission does not classify this wording.
    new=benchmark_record(client,base,old['supplier_id'],document=doc,passage=raw['lines'][0]['source']['excerpt'],supersedes_id=old['id'],version=2)
    context=repo.financial_source_contexts(cid)[new['id']]
    assert context['text']==complete  # Full original was reconstructed, not lost through a file mismatch.
    result=client.post(base+'/compare').json()
    assert result['status']=='decision_ready'
    assert all(not r.get('commercial',{}).get('benchmarks') for r in result['comparison'])


def test_unverified_cost_conflicts_stay_visible_without_rejecting_verified_decimal_equivalence(client):
    repo,cid,base,sids=financial_pair(client,tco=True,minimum=1)
    cost_record(client,base,sids[0],'20')
    cost_record(client,base,sids[0],'20.0')
    cost_record(client,base,sids[1],'0')
    positive=client.post(base+'/compare').json()
    assert positive['status']=='decision_ready'
    first=next(r for r in positive['comparison'] if r['supplier_id']==sids[0])
    assert Decimal(first['tco']['total'])==Decimal('160')
    cost_record(client,base,sids[0],'80',text='This source states no maintenance price.')
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete'
    first=next(r for r in result['comparison'] if r['supplier_id']==sids[0])
    assert first['tco']['total'] is None
    assert any('needs reviewed evidence' in reason for reason in first['unknowns'])
    assert all(r['ranking'] is None for r in result['comparison'])


@pytest.mark.parametrize('defect',['governing tail','original bytes'])
def test_benchmark_verifies_both_complete_native_price_sources_in_every_consumer(client,defect):
    repo,cid,base,sids=financial_pair(client)
    native_benchmark(client,base)
    raw,text=financial_offer('100')
    positive=retained_document(client,base,sids[0],text)
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    good=client.post(base+'/agents/comparison/analyses',json={'supplier_id':sids[0],'document_id':positive,'request_key':'both-sides-positive'})
    assert good.status_code==201,good.text
    assert good.json()['body']['assessment']['benchmarks'][0]['conditional_opportunity']=='10.00'
    saved=client.post(base+'/agent-analyses/'+good.json()['id']+'/record',json={'offer':raw,'review_note':'Complete original positive source on both sides'})
    assert saved.status_code==201,saved.text
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    complete=text+'\nMembers receive this price.' if defect=='governing tail' else text
    doc=retained_document(client,base,sids[0],complete)
    eid=repo.add_evidence(cid,dict(supplier_id=sids[0],document_id=doc,claim_key='quotation',claim_type='commercial_terms',
        value={},evidence_status='supported',source_label='Native target source',passage=complete))
    quote=client.post(base+'/quotations',json={'supplier_id':sids[0],'commercial':raw,'source_evidence_id':eid})
    assert quote.status_code==201,quote.text
    if defect=='original bytes':
        original=repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?',(doc,))
        Path(original['storage_path']).write_text(text+'\nMembers receive this price.')
    current=client.post(base+'/compare').json()
    assert all(not r.get('commercial',{}).get('benchmarks') for r in current['comparison'] if r['supplier_id']==sids[0])
    analysis=client.post(base+'/agents/comparison/analyses',json={'supplier_id':sids[0],'document_id':doc,'request_key':'both-sides-negative'})
    assert analysis.status_code==201,analysis.text
    assert analysis.json()['body']['assessment']['benchmarks']==[]
    recorded=client.post(base+'/agent-analyses/'+analysis.json()['id']+'/record',json={'offer':raw,'review_note':'No benchmark authority from unsupported target source'})
    assert recorded.status_code==201,recorded.text
    stored=repo.database.fetch_one('SELECT body_json FROM agent_analyses WHERE id=?',(analysis.json()['id'],))
    assert json.loads(stored['body_json'])['assessment']['benchmarks']==[]
    assert all(not r.get('commercial',{}).get('benchmarks') for r in client.post(base+'/compare').json()['comparison'] if r['supplier_id']==sids[0])


def test_reviewed_native_message_origin_is_preserved_and_rechecked(client):
    repo,cid,base,sids=financial_pair(client)
    old,_,raw,text=native_benchmark(client,base)
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    sid=old['supplier_id']
    response=client.post(base+'/events',json={'event_id':'fictional-native-benchmark-reply','event_type':'supplier_reply',
        'payload':{'supplier_id':sid,'subject':'Fictional revised quotation','body':text}})
    assert response.status_code==200,response.text
    message=next(m for m in repo.get_case_view(cid)['messages'] if m['supplier_id']==sid)
    review=client.post(base+'/messages/'+message['id']+'/review',json={'note':'Reviewed the complete native body and source dates','quotation':{'supplier_id':sid,'commercial':raw}})
    assert review.status_code==200,review.text
    quote=next(q for q in repo.latest_quotations(cid) if q['supplier_id']==sid)
    row=benchmark_record(client,base,sid,passage=raw['lines'][0]['source']['excerpt'],scope='offer:'+quote['id'],supersedes_id=old['id'],version=2)
    assert repo.financial_source_contexts(cid)[row['id']]['message_id']==message['id']
    assert client.post(base+'/compare').json()['comparison'][0]['commercial']['benchmarks']
    repo.database.execute('UPDATE messages SET body=? WHERE id=?',(text+'\nA later price condition.',message['id']))
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    result=client.post(base+'/compare').json()
    assert all(not r.get('commercial',{}).get('benchmarks') for r in result['comparison'])
    assert not repo.database.fetch_all('SELECT * FROM outbox') and not repo.database.fetch_all('SELECT * FROM model_calls')


@pytest.mark.parametrize('extra',[{'operator':'gte'},{'tolerance':'5'},{'case_id':'another-case'},{'unit':'hour'},{'subject_ref':'another-offer'}])
def test_uncontrolled_financial_dimensions_are_not_silently_stripped(client,extra):
    repo,cid,base,sids=financial_pair(client,tco=True)
    old=cost_record(client,base,sids[0],'0');cost_record(client,base,sids[1],'0')
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    value={**old['value'],**extra}
    new=client.post(base+'/evidence',json={key:val for key,val in {**old,'value':value,'version':2,'supersedes_id':old['id']}.items() if key not in {'id','case_id','created_at'}})
    assert new.status_code==201,new.text
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete' and result['recommendation']['supplier_id'] is None
    assert all(r['ranking'] is None for r in result['comparison'])


def test_native_recorded_day_preserves_the_explicit_source_calendar_date(client):
    repo,cid,base,sids=financial_pair(client,tco=True)
    complete=f'Maintenance: AED 20 per year; additional to quotation.\nObserved at: 2026-01-01T00:30:00+04:00\nValid until: {UNTIL}'
    cost_record(client,base,sids[0],'20',text=complete)
    cost_record(client,base,sids[1],'5',included=True)
    result=client.post(base+'/compare').json()
    assert result['status']=='decision_ready',result
    assert result['recommendation']['supplier_id']==sids[1]
    source=next(e for e in repo.evidence(cid) if e['supplier_id']==sids[0] and e['claim_key']=='maintenance')
    assert source['observed_at']==OBSERVED and '+04:00' in source['passage']


def test_version_bound_historical_quotation_can_remain_a_dated_benchmark(client):
    repo,cid,base,sids=financial_pair(client)
    row,doc,raw,text=native_benchmark(client,base)
    before=client.post(base+'/compare').json();assert before['comparison'][0]['commercial']['benchmarks']
    origin=repo.financial_source_contexts(cid)[row['id']]['quotation_id']
    updated,body=financial_offer('95');new_doc=retained_document(client,base,row['supplier_id'],body)
    eid=repo.add_evidence(cid,dict(supplier_id=row['supplier_id'],document_id=new_doc,claim_key='quotation',claim_type='commercial_terms',value={},
        evidence_status='supported',source_label='Later native quotation version',passage=body))
    quote=client.post(base+'/quotations',json={'supplier_id':row['supplier_id'],'commercial':updated,'source_evidence_id':eid})
    assert quote.status_code==201,quote.text
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    context=repo.financial_source_contexts(cid)[row['id']]
    assert context['quotation_id']==origin and context['quotation_revision']==1
    current=client.post(base+'/compare').json()
    observation=current['comparison'][0]['commercial']['benchmarks'][0]
    assert observation['benchmark_rate']=='90' and observation['observation_type']=='quotation'
    assert 'not a supplier commitment or realized saving' in observation['outcome']


def test_itemized_reply_records_exact_requirement_evidence_atomically(client):
    sdk = dict(key='sdk', label='SDK', value='ROS 2 Jazzy SDK', value_type='text',
               mandatory=True, operator='contains')
    repo, cid, base, sid = sourcing_case(client, [sdk])
    offer, body = structured_offer()
    clause = 'ROS 2 Jazzy SDK included.'
    body += '\n' + clause
    response = client.post(base+'/events', json={'event_id':'authored-sdk-reply', 'event_type':'supplier_reply',
        'payload':{'supplier_id':sid, 'subject':'Simulated offer', 'body':body}})
    assert response.status_code == 200
    message = repo.get_case_view(cid)['messages'][0]
    review = base+'/messages/'+message['id']+'/review'
    payload = dict(note='Reviewed the quoted charges and SDK passage.',
        quotation={'supplier_id':sid, 'commercial':offer}, expected_requirement_version=1,
        requirement_evidence=[{'requirement_key':'sdk', 'value':'ROS 2 Jazzy SDK', 'passage':clause}])
    rejected = deepcopy(payload)
    rejected['requirement_evidence'][0]['passage'] = 'ROS 2 Jazzy SDK supplied without restrictions.'
    assert client.post(review, json=rejected).status_code == 409
    rejected['requirement_evidence'][0]['passage'] = 'ROS 2 Jazzy SDK'
    assert client.post(review, json=rejected).status_code == 409
    assert not repo.quotations(cid) and not repo.evidence(cid)
    assert repo.get_case_view(cid)['messages'][0]['status'] == 'needs_review'
    assert client.post(review, json={**payload, 'expected_requirement_version':2}).status_code == 409
    response = client.post(review, json=payload)
    assert response.status_code == 200, response.text
    view = response.json()
    quote = view['quotations'][0]
    evidence = next(e for e in view['evidence'] if e['claim_key']=='sdk')
    assert evidence['scope'] == 'offer:'+quote['id'] and evidence['passage'] == clause
    decision = client.post(base+'/compare').json()
    assert decision['status'] == 'decision_ready'
    assert decision['comparison'][0]['total'] == '400.00'
    assert client.post(review, json=payload).status_code == 409
    assert len(repo.quotations(cid)) == 1

    revised_offer = deepcopy(offer)
    line = '4 units 125 rate 500 total'
    total = 'Grand total 500 including tax'
    revised_offer['lines'][0].update(unit_rate='125', quoted_total='500', source=source(line))
    revised_offer.update(quoted_grand_total='500', total_source=source(total))
    revised_body = '\n'.join(('AED', line, 'Tax 0% on subtotal', total, clause))
    assert client.post(base+'/events', json={'event_id':'authored-sdk-revised-reply', 'event_type':'supplier_reply',
        'payload':{'supplier_id':sid, 'subject':'Simulated revised offer', 'body':revised_body}}).status_code == 200
    pending = repo.get_case_view(cid)
    assert pending['latest_decision_package']['is_stale']
    hold = client.post(base+'/compare').json()
    assert hold['status'] == 'incomplete' and hold['recommendation']['commercial_action'] == 'HOLD'
    assert any('supplier reply needs buyer review' in reason for reason in hold['comparison'][0]['unknowns'])

    revised_message = next(m for m in pending['messages'] if m['status']=='needs_review')
    accepted = client.post(base+'/messages/'+revised_message['id']+'/review',
        json={**payload, 'quotation':{'supplier_id':sid, 'commercial':revised_offer}})
    assert accepted.status_code == 200, accepted.text
    current = client.post(base+'/compare').json()
    assert current['status'] == 'decision_ready'
    assert current['comparison'][0]['quote_revision'] == 2
    assert current['comparison'][0]['total'] == '500.00'
    assert current['comparison'][0]['gates'][0]['status'] == 'pass'
    assert not repo.database.fetch_all('SELECT * FROM outbox')


def open_offer():
    raw, text = structured_offer()
    text = text.replace('\nGrand total 400 including tax', '')
    raw.update(quoted_grand_total=None, total_source=None, quoted_total_basis='unknown')
    return raw, text


def analyse(client, raw, text, key='source-journey', setup=None):
    repo, cid, base, sid = setup or sourcing_case(client)
    if setup is None: fact(repo, cid, sid)
    client.app.state.flow.model = ReplayModelService({'commercial_extraction':raw})
    upload = client.post(base+'/documents', params={'agent':'comparison','supplier_id':sid},
        files={'file':('authored-offer.txt',text.encode(),'text/plain')})
    assert upload.status_code == 201, upload.text
    response = client.post(base+'/agents/comparison/analyses', json={
        'document_id':upload.json()['id'], 'supplier_id':sid, 'request_key':key})
    return repo, cid, base, response


@pytest.mark.parametrize('mutation', [
    'missing price', 'missing fee', 'fee as discount', 'tax as amount',
    'duplicate tax', 'duplicate price', 'fragment price', 'collapsed fields',
    'missing discount', 'wrong percentage base', 'compound fee and tax',
    'compound tax percent and amount', 'repeated fee in one clause',
])
def test_semantic_changes_cannot_publish_a_comparable_offer(client, mutation):
    raw, text = open_offer()
    if mutation == 'missing price': text += '\nAdditional service 1 unit 50 rate 50 total'
    elif mutation == 'missing fee': text += '\nManagement fee AED 50'
    elif mutation == 'missing discount': text += '\nDiscount AED 50'
    elif mutation == 'fee as discount':
        text += '\nManagement fee AED 50'
        raw['charges'].append(dict(kind='discount',description='Management',amount='50',source=source('Management fee AED 50')))
    elif mutation == 'tax as amount':
        text = text.replace('Tax 0% on subtotal','Tax 5% on subtotal')
        raw['charges'] = [dict(kind='tax',description='Tax',amount='5',source=source('Tax 5% on subtotal'))]
    elif mutation == 'duplicate tax': raw['charges'] *= 2
    elif mutation == 'duplicate price': raw['lines'].append({**raw['lines'][0], 'id':'duplicate'})
    elif mutation == 'fragment price': raw['lines'][0].update(quantity=None,unit=None,rate_basis='fixed',quoted_total=None,source=source('100 rate'))
    elif mutation == 'collapsed fields':
        text = text.replace('4 units 100 rate 400 total','Quantity 4 units; rate 100; total 400')
        raw['lines'][0].update(quantity=None,unit=None,rate_basis='fixed',quoted_total=None,source=source('Quantity 4 units; rate 100; total 400'))
    elif mutation == 'wrong percentage base': raw['charges'][0]['base'] = 'subtotal_plus_fees'
    else:
        clause = {'compound fee and tax':'Management fee AED 50 and tax AED 20',
                  'compound tax percent and amount':'Tax 5% on subtotal, amount AED 50',
                  'repeated fee in one clause':'Management fee AED 50 plus fee AED 50'}[mutation]
        text += '\n'+clause
        raw['charges'].append(dict(kind='tax' if mutation == 'compound tax percent and amount' else 'fee',
            description='Compound charge',amount='50',source=source(clause)))
    repo, cid, base, result = analyse(client,raw,text)
    assert result.status_code == 409, result.text
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(cid,))
    assert not repo.quotations(cid)
    assert repo.database.fetch_one('SELECT count(*) AS n FROM model_calls')['n'] == 1


def test_master_photography_revisions_restart_and_current_requirements(client):
    """Master §3.2 / Appendix D: four hours → unknown travel → supported 5,775."""
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from saqr.workflows.case_flow import CaseFlow
    requirements=[requirement(2,unit='photographers') | {'key':'quantity','label':'Photographers'},
                  requirement(5,unit='hours') | {'key':'coverage_hours','label':'Hours per photographer'}]
    setup=sourcing_case(client,requirements);repo,cid,base,sid=setup
    prior_hours=None
    for revision,hours,travel,status in [(1,4,False,'incomplete'),(2,5,False,'incomplete'),(3,5,True,'decision_ready')]:
        clause=f'2 photographers {hours} hours 500 rate {2*hours*500} total'
        raw=dict(currency='AED',currency_source=source('AED'),
            lines=[dict(id='photography',category='Photography',description='Photographers',quantity='2',duration=str(hours),
                unit='hours',rate_basis='quantity_duration',unit_rate='500',quoted_total=str(2*hours*500),source=source(clause))],
            charges=[dict(kind='tax',description='Mock tax',percent='5',base='subtotal',base_status='stated',source=source('Tax 5% on subtotal'))],conditions=[])
        text='AED\n'+clause+'\nTax 5% on subtotal'
        if travel:
            line='Travel fixed price AED 500'
            text+='\n'+line
            raw['lines'].append(dict(id='travel',category='Travel',description='Travel',rate_basis='fixed',unit_rate='500',quoted_total='500',source=source(line)))
        else:
            term='Travel at cost.';text+='\n'+term
            raw['conditions']=[dict(kind='other',text=term,source=source(term))]
        _,_,_,response=analyse(client,raw,text,key=f'photo-{revision}',setup=setup)
        assert response.status_code == 201,response.text
        saved=client.post(base+'/agent-analyses/'+response.json()['id']+'/record',json={'offer':raw,'review_note':'Reviewed exact photographer count, coverage and travel wording'})
        assert saved.status_code == 201,saved.text
        quote=saved.json()['id']
        # This is an explicit authored buyer source review, not an automatic model verdict.
        prior_hours=repo.add_evidence(cid,dict(supplier_id=sid,claim_key='coverage_hours',claim_type='commercial_terms',
            value={'value':hours,'unit':'hours','subject_kind':'offer','subject_ref':quote,'case_id':cid,'requirement_version':1},
            evidence_status='supplier_stated',source_label=f'Authored quotation {revision}',passage=clause,scope='offer:'+quote,
            supersedes_id=prior_hours))
        compared=client.post(base+'/compare')
        assert compared.status_code == 200,compared.text
        package=compared.json();assert package['status'] == status,package
        gates={g['key']:g for g in package['comparison'][0]['gates']}
        assert gates['quantity']['status'] == 'pass'
        assert gates['coverage_hours']['status'] == ('fail' if hours==4 else 'pass')
        if revision == 2:
            assert package['completion']['qualified_supplier_count'] == 1
            assert package['completion']['comparable_offer_count'] == 0
        if travel: assert package['comparison'][0]['total'] == '5775.00'
    assert sorted(q['revision'] for q in repo.quotations(cid)) == [1,2,3]
    before_calls=repo.database.fetch_all('SELECT * FROM model_calls')
    fresh=CaseRepository(Database(repo.database.path))
    replacement=CaseFlow(fresh,model=client.app.state.flow.model,search=client.app.state.flow.search,mailbox=client.app.state.mailbox)
    assert replacement.compare_case(cid)['status'] == 'decision_ready'
    assert fresh.database.fetch_all('SELECT * FROM model_calls') == before_calls
    fresh.revise_requirements(cid,[requirements[0],{**requirements[1],'value':6}],None,'Buyer needs six hours',1)
    assert fresh.get_case_view(cid)['latest_decision_package']['is_stale']
    assert replacement.compare_case(cid)['status'] == 'incomplete'
    assert len(fresh.quotations(cid)) == 3
    assert fresh.database.fetch_all('SELECT * FROM model_calls') == before_calls
    assert not fresh.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('clause', [
    'Venue hire excluded.', 'Subject to availability.', 'Delivery date to be confirmed.',
    'Travel at cost.', 'Additional transport extra.', 'Price applies if access is confirmed.',
])
def test_material_terms_cannot_be_hidden_by_model_classification(client, clause):
    raw, text = open_offer()
    text += '\n'+clause
    raw['conditions'] = [dict(kind='other',text=clause,source=source(clause))]
    repo, cid, base, result = analyse(client,raw,text)
    assert result.status_code == 201, result.text
    assert result.json()['body']['assessment']['commercial_action'] == 'HOLD'
    recorded = client.post(base+'/agent-analyses/'+result.json()['id']+'/record',
        json={'offer':raw,'review_note':'Retained full source; unresolved condition'})
    assert recorded.status_code == 201, recorded.text
    package = client.post(base+'/compare').json()
    assert package['status'] != 'decision_ready'
    assert not package['comparison'][0]['eligible']


@pytest.mark.parametrize('scenario,total', [
    ('baseline','400.00'), ('fee','450.00'), ('discount','350.00'),
    ('percentage tax','420.00'), ('fixed tax','420.00'),
    ('fee and tax','472.50'), ('duplicate source occurrences','800.00'),
    ('separate price','450.00'), ('payment terms','400.00'),
    ('labelled numeric row','400.00'),
])
def test_valid_source_complete_journey_and_idempotent_record(client, scenario, total):
    raw, text = open_offer()
    if scenario in {'fee','discount','fee and tax'}:
        kind = 'discount' if scenario == 'discount' else 'fee'
        clause = f'{kind.title()} AED 50'
        text += '\n'+clause
        raw['charges'].append(dict(kind=kind,description=kind,amount='50',source=source(clause)))
    if scenario in {'percentage tax','fee and tax','fixed tax'}:
        clause = 'Tax AED 20' if scenario == 'fixed tax' else 'Tax 5% on subtotal plus fees' if scenario == 'fee and tax' else 'Tax 5% on subtotal'
        text = text.replace('Tax 0% on subtotal',clause)
        raw['charges'][0] = dict(kind='tax',description='Tax',source=source(clause),
            **({'amount':'20'} if scenario == 'fixed tax' else {'percent':'5','base':'subtotal_plus_fees' if scenario == 'fee and tax' else 'subtotal','base_status':'stated'}))
    if scenario in {'duplicate source occurrences','separate price'}:
        line = deepcopy(raw['lines'][0]);line['id']='second'
        if scenario == 'separate price':
            clause='Additional fixed service price AED 50'
            line.update(quantity=None,unit=None,rate_basis='fixed',unit_rate='50',quoted_total='50',source=source(clause))
        text += '\n'+line['source']['excerpt']; raw['lines'].append(line)
    if scenario == 'payment terms':
        clause='Payment due on delivery.';text += '\n'+clause
        raw['conditions']=[dict(kind='other',text=clause,source=source(clause))]
    if scenario == 'labelled numeric row':
        clause='Quantity 4 units; rate 100; total 400'
        text=text.replace(raw['lines'][0]['source']['excerpt'],clause);raw['lines'][0]['source']=source(clause)
    repo, cid, base, result = analyse(client,raw,text)
    assert result.status_code == 201, result.text
    path=base+'/agent-analyses/'+result.json()['id']+'/record'
    payload={'offer':raw,'review_note':'All source fields and conditions retained'}
    first=client.post(path,json=payload)
    assert first.status_code == 201, first.text
    repeated=client.post(path,json=payload)
    assert repeated.status_code == 201, repeated.text
    assert first.json()['id'] == repeated.json()['id']
    assert len(repo.quotations(cid)) == 1
    package=client.post(base+'/compare').json()
    assert package['status'] == 'decision_ready', package
    assert package['comparison'][0]['total'] == total
    assert repo.database.fetch_one('SELECT count(*) AS n FROM model_calls')['n'] == 1
