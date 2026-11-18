"""Adversarial and valid upload → review → record → compare journeys (offline)."""
from copy import deepcopy

import pytest

from saqr.model_service.service import ReplayModelService
from test_integrity_remediation import sourcing_case, fact, structured_offer, requirement


def source(text):
    return {'page':1, 'excerpt':text}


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
