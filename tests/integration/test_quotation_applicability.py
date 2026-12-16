"""Whole native quotations govern financial use; authored offline controls only."""
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from xml.sax.saxutils import escape

from saqr.storage.database import utc_now
import pytest

from saqr.model_service.service import ReplayModelService
from test_commercial_source_journeys import financial_offer, source, financial_pair
from test_integrity_remediation import sourcing_case


CONDITIONS = [
    'Members receive this price.',
    'This price covers orders of 100 units or more.',
    'The stated rate requires full prepayment.',
    'This rate covers the combined hardware and service bundle only.',
    'This price is reserved for deliveries to Dubai.',
    'New customers receive the displayed rate.',
    'The promotional price ends on 2020-01-01.',
    'Minimum purchase: AED 5000.',
    'Eligibility depends on an approved partner account.',
    'Standard buyers pay AED 200 instead.',
]


def upload(client, base, sid, text, form='txt', *, footnote=None, second_page=None):
    """Create complete original bytes and use the actual upload endpoint."""
    data = BytesIO()
    if form == 'pdf':
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        writer = PdfWriter()
        for content in [text, *([second_page] if second_page else [])]:
            page = writer.add_blank_page(width=612, height=792)
            font = DictionaryObject({NameObject('/Type'):NameObject('/Font'),
                NameObject('/Subtype'):NameObject('/Type1'), NameObject('/BaseFont'):NameObject('/Helvetica')})
            page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'):
                DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
            escaped = [row.replace('\\','\\\\').replace('(','\\(').replace(')','\\)') for row in content.splitlines()]
            stream = DecodedStreamObject()
            stream.set_data(('BT /F1 8 Tf 12 TL 30 750 Td\n' + '\nT*\n'.join('('+row+') Tj' for row in escaped) + '\nET').encode())
            page[NameObject('/Contents')] = writer._add_object(stream)
        writer.write(data)
        media = 'application/pdf'
    elif form == 'docx':
        def xml(content):
            return '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+''.join(
                '<w:p><w:r><w:t>'+escape(row)+'</w:t></w:r></w:p>' for row in content.splitlines())+'</w:body></w:document>'
        with ZipFile(data,'w') as archive:
            archive.writestr('word/document.xml', xml(text))
            if footnote:
                archive.writestr('word/footnotes.xml', xml(footnote))
        media = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    else:
        data.write(text.encode())
        media = 'text/plain'
    response = client.post(base+'/documents', params={'agent':'comparison','supplier_id':sid},
        files={'file':('complete-quotation.'+form, data.getvalue(), media)})
    assert response.status_code == 201, response.text
    return response.json()['id']


def prepare(client, *, requirements=None, quantity='1'):
    repo,cid,base,sid = sourcing_case(client, requirements or [dict(key='available',label='Available',
        value=True,mandatory=True,operator='true')])
    if requirements is None:
        repo.add_evidence(cid,dict(supplier_id=sid,claim_key='available',value=True,
            claim_type='availability',evidence_status='supported',source_label='Authored source',passage='Available.',observed_at=utc_now()))
    raw,text = financial_offer('100',quantity=quantity)
    return repo,cid,base,sid,raw,text


def record(client, repo, cid, base, sid, raw, did, *, passage=None):
    doc = repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(did,))
    eid = repo.add_evidence(cid,dict(supplier_id=sid,document_id=did,claim_key='quotation',claim_type='commercial_terms',
        value={},evidence_status='supported',source_label='Complete native quotation',
        passage=passage or doc['extracted_text']))
    return client.post(base+'/quotations',json={'supplier_id':sid,'commercial':raw,'source_evidence_id':eid})


@pytest.mark.parametrize('form',['txt','pdf','docx'])
@pytest.mark.parametrize('recorded',[False,True])
@pytest.mark.parametrize('clause',CONDITIONS)
def test_whole_source_terms_never_become_unconditional_prices(client,form,recorded,clause):
    repo,cid,base,sid,raw,text = prepare(client)
    text += '\n'+clause
    if recorded:
        raw['conditions'].append(dict(kind='other',text=clause,source=source(clause)))
    did = upload(client,base,sid,text,form)
    saved = record(client,repo,cid,base,sid,raw,did,passage=raw['lines'][0]['source']['excerpt'])
    # Existing field/charge/validity reconciliation can reject a contradictory
    # extraction earlier; unfamiliar nonnumeric terms must remain inspectable.
    if saved.status_code == 409:
        assert not repo.quotations(cid)
        assert client.get(base+'/documents/'+did).status_code == 200
        return
    assert saved.status_code == 201, saved.text
    result = client.post(base+'/compare').json()
    row = result['comparison'][0]
    assert result['status'] == 'incomplete' and result['recommendation']['supplier_id'] is None
    assert row['commercial_action'] == 'HOLD' and row['total'] is None and row['ranking'] is None
    assert clause in '\n'.join(row['unknowns'])
    assert any(flag.get('source',{}).get('excerpt') == clause for flag in row['commercial']['flags'] if flag.get('source'))
    assert repo.get_case_view(cid)['latest_decision_package']['recommendation']['supplier_id'] is None
    assert client.post(base+'/qualify').json()['assessments'][0]['qualification_status'] == 'qualified'
    assert len(repo.quotations(cid)) == 1
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM model_calls')


@pytest.mark.parametrize('form',['txt','pdf','docx'])
def test_unconditional_original_with_harmless_metadata_still_qualifies(client,form):
    repo,cid,base,sid,raw,text = prepare(client)
    text = 'Quotation\nReference: Q-123\nEmail: supplier@example.net\nPhone: +971 50 123 4567\n'+text+'\nName:\nStamp/Signature'
    did = upload(client,base,sid,text,form)
    assert record(client,repo,cid,base,sid,raw,did).status_code == 201
    result = client.post(base+'/compare').json()
    assert result['status'] == 'decision_ready',result
    assert result['comparison'][0]['total'] == '100.00'
    assert result['recommendation']['supplier_id'] == sid


@pytest.mark.parametrize('minimum,expected',[('8','decision_ready'),('11','incomplete')])
def test_minimum_quantity_needs_current_exact_buyer_requirement(client,minimum,expected):
    rule=dict(key='quantity',label='Order quantity',value='10',value_type='number',unit='units',mandatory=True,operator='equals')
    repo,cid,base,sid,raw,text = prepare(client,requirements=[rule],quantity='10')
    clause=f'Minimum order quantity: {minimum} units.'
    raw['conditions'].append(dict(kind='other',text=clause,source=source(clause)))
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code == 201
    result=client.post(base+'/compare').json()
    assert result['status'] == expected,result
    if expected=='decision_ready':
        assert result['comparison'][0]['total']=='1000.00'
        original=deepcopy(repo.get_case_view(cid)['latest_decision_package'])
        repo.revise_requirements(cid,[{**rule,'value':'7'}],None,'Buyer quantity changed',1)
        assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
        assert client.post(base+'/compare').json()['status']=='incomplete'
        assert repo.database.fetch_one('SELECT recommendation_json FROM decision_packages WHERE id=?',(original['id'],))['recommendation_json'] == json.dumps(original['recommendation'],separators=(',',':'),sort_keys=True)


@pytest.mark.parametrize('location',['pdf second page','docx footnote'])
def test_governing_tail_outside_selected_page_cannot_disappear(client,location):
    repo,cid,base,sid,raw,text=prepare(client)
    clause=CONDITIONS[0]
    did=upload(client,base,sid,text,'pdf' if location.startswith('pdf') else 'docx',
        second_page=clause if location.startswith('pdf') else None,footnote=clause if location.startswith('docx') else None)
    assert record(client,repo,cid,base,sid,raw,did,passage=raw['lines'][0]['source']['excerpt']).status_code == 201
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete'
    assert clause in '\n'.join(result['comparison'][0]['unknowns'])


def test_applicability_blocks_ranking_around_otherwise_qualified_supplier(client):
    repo,cid,base,sids=financial_pair(client,minimum=1)
    before=client.post(base+'/compare').json()
    assert before['status']=='decision_ready'
    history=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
    raw,text=financial_offer('100')
    did=upload(client,base,sids[0],text+'\n'+CONDITIONS[0])
    assert record(client,repo,cid,base,sids[0],raw,did).status_code==201
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    result=client.post(base+'/compare').json()
    assert result['recommendation']['supplier_id'] is None
    assert all(row['ranking'] is None for row in result['comparison'])
    assert all(not row['eligible'] for row in result['comparison'])
    assert result['completion']['comparable_offer_count']==0
    assert result['completion']['qualified_supplier_count']==2
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE id=?',(history[0]['id'],))==history
    # Append an unconditional revision; no historical package or quote is edited.
    did=upload(client,base,sids[0],text)
    assert record(client,repo,cid,base,sids[0],raw,did).status_code==201
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    assert len(repo.quotations(cid))==4


def test_document_proposal_record_and_direct_compare_share_the_policy(client):
    repo,cid,base,sid,raw,text=prepare(client)
    clause=CONDITIONS[0]
    did=upload(client,base,sid,text+'\n'+clause)
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    analysis=client.post(base+'/agents/comparison/analyses',json=dict(document_id=did,supplier_id=sid,request_key='condition-review'))
    assert analysis.status_code==201,analysis.text
    body=analysis.json()['body']['assessment']
    assert body['commercial_action']=='HOLD' and clause in '\n'.join(body['unknowns'])
    aid=analysis.json()['id']
    saved=client.post(base+'/agent-analyses/'+aid+'/record',json=dict(offer=raw,review_note='Retain complete original; eligibility unresolved'))
    assert saved.status_code==201,saved.text
    stored=json.loads(repo.database.fetch_one('SELECT body_json FROM agent_analyses WHERE id=?',(aid,))['body_json'])
    assert stored['assessment']['commercial_action']=='HOLD'
    assert clause in '\n'.join(stored['assessment']['unknowns'])
    assert client.post(base+'/compare').json()['recommendation']['supplier_id'] is None


@pytest.mark.parametrize('corruption',['original','aggregate','pages','missing native origin','stored interpretation'])
def test_ordinary_quotes_require_intact_full_originals_without_benchmark_or_tco(client,corruption):
    repo,cid,base,sid,raw,text=prepare(client)
    did=upload(client,base,sid,text)
    saved=record(client,repo,cid,base,sid,raw,did)
    assert saved.status_code==201
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    history=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
    doc=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(did,))
    if corruption=='original':Path(doc['storage_path']).write_text(text+'\n'+CONDITIONS[0])
    elif corruption=='aggregate':repo.database.execute('UPDATE documents SET extracted_text=? WHERE id=?',(text+'\n'+CONDITIONS[0],did))
    elif corruption=='pages':repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?',(json.dumps([dict(page=1,text=text+'\n'+CONDITIONS[0])]),did))
    elif corruption=='stored interpretation':
        wrong=deepcopy(raw);wrong['lines'][0]['unit_rate']='99'
        repo.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?',(json.dumps(wrong),saved.json()['id']))
    else:repo.database.execute('UPDATE evidence SET document_id=NULL WHERE id=?',(repo.latest_quotations(cid)[0]['source_evidence_id'],))
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    assert client.post(base+'/compare').json()['recommendation']['supplier_id'] is None
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE id=?',(history[0]['id'],))==history


@pytest.mark.parametrize('basis',['quantity','fixed'])
def test_extracted_description_cannot_absorb_an_eligibility_sentence(client,basis):
    repo,cid,base,sid,raw,text=prepare(client)
    old=raw['lines'][0]['source']['excerpt']
    label='Members receive this price'
    clause=label+(': 1 units at AED 100 each, total 100.' if basis=='quantity' else ' fixed price AED 100')
    raw['lines'][0].update(description=label,source=source(clause),rate_basis=basis)
    if basis=='fixed':raw['lines'][0].update(quantity=None,unit=None)
    did=upload(client,base,sid,text.replace(old,clause))
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['recommendation']['supplier_id'] is None
    assert clause in '\n'.join(result['comparison'][0]['unknowns'])


def test_unparsed_table_description_does_not_attest_price_applicability():
    from saqr.language.extraction.commercial import extract_table_offer, validate_sources, price_applicability_issues
    rows=[['1','Goods'],['Members receive this price','1','1','Unit','100','100'],['Grand total','100']]
    records=[dict(text=' | '.join(cells),cells=[dict(text=value) for value in cells]) for cells in rows]
    pages=[dict(page=1,rows=records,text='AED\n'+'\n'.join(row['text'] for row in records)+'\nTax AED 0.')]
    offer=extract_table_offer(pages)
    validate_sources(offer,pages)
    assert any('Members receive this price' in row['excerpt'] for row in price_applicability_issues(offer,pages))


def test_expired_buyer_quantity_cannot_prove_a_minimum_condition(client):
    rule=dict(key='quantity',label='Order quantity',value='10',value_type='number',unit='units',
        mandatory=True,operator='equals',valid_until='2000-01-01T00:00:00+00:00')
    repo,cid,base,sid,raw,text=prepare(client,requirements=[rule],quantity='10')
    clause='Minimum order quantity: 8 units.'
    raw['conditions'].append(dict(kind='other',text=clause,source=source(clause)))
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['recommendation']['supplier_id'] is None
    assert clause in '\n'.join(result['comparison'][0]['commercial']['unknowns'])


def test_long_unresolved_text_remains_intact_without_a_citation_overflow(client):
    repo,cid,base,sid,raw,text=prepare(client)
    clause='Eligibility '+('requires retained source review; '*500)
    assert len(clause)>15000
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare')
    assert result.status_code==200,result.text
    row=result.json()['comparison'][0]
    assert row['commercial_action']=='HOLD' and row['total'] is None
    assert clause.strip() in '\n'.join(row['unknowns'])


def test_every_active_analysis_consumer_supplies_the_source_authority_boundary():
    import ast
    root=Path(__file__).resolve().parents[2]/'backend/src/saqr'
    calls=[]
    for path in root.rglob('*.py'):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='analyse_offer':
                calls.append((path,node.lineno))
                assert any(keyword.arg=='source_context' for keyword in node.keywords), (path,node.lineno)
    assert calls


@pytest.mark.parametrize('change',['predecessor assessment','original tamper'])
def test_saved_document_assessment_before_any_quote_is_rechecked_without_rewrite(client,change):
    from saqr.agents.commercial_analysis import analyse_offer
    from saqr.contracts.commercial import CommercialOffer
    repo,cid,base,sid,raw,text=prepare(client)
    did=upload(client,base,sid,text+'\n'+CONDITIONS[0])
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    response=client.post(base+'/agents/comparison/analyses',json=dict(document_id=did,supplier_id=sid,request_key='old-document-assessment'))
    assert response.status_code==201,response.text
    aid=response.json()['id']
    body=response.json()['body']
    # Restore the predecessor arithmetic-only assessment in a fictional store.
    # The complete source is untouched; no prior native quotation exists.
    if change=='predecessor assessment':
        body['assessment']=analyse_offer(CommercialOffer.model_validate(raw))
        repo.database.execute('UPDATE agent_analyses SET body_json=? WHERE id=?',(json.dumps(body),aid))
    else:
        document=repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?',(did,))
        Path(document['storage_path']).write_text(text+'\nA changed original requires review.')
    before=repo.database.fetch_one('SELECT * FROM agent_analyses WHERE id=?',(aid,))
    current=client.get(base+'/agent-analyses/'+aid)
    assert current.status_code==200,current.text
    assert current.json()['is_stale']
    assert repo.database.fetch_one('SELECT * FROM agent_analyses WHERE id=?',(aid,))==before
    assert not repo.quotations(cid)


def test_original_changed_after_calculation_cannot_publish_a_document_assessment(client,monkeypatch):
    repo,cid,base,sid,raw,text=prepare(client)
    did=upload(client,base,sid,text)
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    original=type(repo).require_result_publication
    calls=[]
    def tamper(self,case_id,connection):
        original(self,case_id,connection)
        calls.append(case_id)
        document=self.database.fetch_one('SELECT storage_path FROM documents WHERE id=?',(did,))
        Path(document['storage_path']).write_text(text+'\n'+CONDITIONS[0])
    monkeypatch.setattr(type(repo),'require_result_publication',tamper)
    response=client.post(base+'/agents/comparison/analyses',json=dict(document_id=did,supplier_id=sid,request_key='late-source-change'))
    assert response.status_code==409,response.text
    assert calls==[cid]
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(cid,))
    assert not repo.quotations(cid)


@pytest.mark.parametrize('change',['none','unit case','unrecognized unit','different model','different location','eligibility sentence','description absorbs condition','goal mention only'])
def test_labelled_model_price_and_scope_require_confirmed_buyer_requirements(client,change):
    rule=dict(key='quantity',label='Order quantity',value='2',value_type='number',unit='arms',mandatory=True,operator='equals')
    if change=='unit case':rule['unit']='ARMS'
    if change=='unrecognized unit':rule['unit']='Arm'
    model=dict(key='model',label='Requested model',value='X7 Scholar' if change=='different model' else 'R6 Scholar',value_type='text',mandatory=True,operator='contains')
    location=dict(key='location',label='Delivery location',value='Dubai' if change=='different location' else 'Abu Dhabi',value_type='text',mandatory=True,operator='contains')
    repo,cid,base,sid,raw,_text=prepare(client,requirements=[rule] if change=='goal mention only' else [rule,model,location],quantity='2')
    request='Buy 2 R6 Scholar robot arms for Abu Dhabi.'
    if change=='different model':request='Buy 2 X7 Scholar robot arms for Abu Dhabi.'
    if change=='different location':request='Buy 2 R6 Scholar robot arms for Dubai.'
    repo.database.execute('UPDATE cases SET description=? WHERE id=?',(request,cid))
    description='R6 Scholar arms' if change!='description absorbs condition' else 'R6 Members receive this price arms'
    clause=description+': quantity 2 arms, unit rate AED 100, line total AED 200.'
    total='Subtotal AED 200; grand total AED 200 including tax.'
    raw['lines'][0].update(description=description,unit='arms',source=source(clause))
    raw.update(quoted_subtotal='200',total_source=source(total))
    text='\n'.join(('Authored supplier synthetic quotation.','AED',clause,'Tax AED 0.',total,
        'Lead time: 30 days.','Delivery and commissioning in Abu Dhabi included.',
        raw['conditions'][0]['text'],raw['conditions'][1]['text']))
    if change=='eligibility sentence':text+='\n'+CONDITIONS[0]
    did=upload(client,base,sid,text)
    saved=record(client,repo,cid,base,sid,raw,did)
    assert saved.status_code==201
    for key,value,passage in [('model',description.removesuffix(' arms'),clause),('location','Abu Dhabi','Delivery and commissioning in Abu Dhabi included.')]:
        repo.add_evidence(cid,dict(supplier_id=sid,document_id=did,claim_key=key,claim_type='commercial_terms',
            value=dict(value=value,unit=None,subject_kind='offer',subject_ref=saved.json()['id'],case_id=cid,requirement_version=1),
            evidence_status='supplier_stated',source_label='Current complete quotation',passage=passage,scope='offer:'+saved.json()['id']))
    result=client.post(base+'/compare').json()
    assert result['status']==('decision_ready' if change in {'none','unit case'} else 'incomplete'),result
    if change in {'none','unit case'}:
        assert result['comparison'][0]['total']=='200.00'
        repo.revise_requirements(cid,[rule,{**model,'value':'X7 Scholar'},location],None,'Buyer changed the confirmed model',1)
        assert client.get(base).json()['latest_decision_package']['is_stale']
        assert client.post(base+'/compare').json()['recommendation']['supplier_id'] is None
    else:
        assert result['recommendation']['supplier_id'] is None
        assert not result['comparison'][0]['eligible']


def test_supplier_name_cannot_attest_that_a_governing_sentence_is_metadata(client):
    repo,cid,base,sid,raw,text=prepare(client)
    clause=CONDITIONS[0]
    repo.database.execute('UPDATE suppliers SET name=? WHERE id=?',(clause,sid))
    did=upload(client,base,sid,clause+'\n'+text)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete' and result['recommendation']['supplier_id'] is None
    assert clause in '\n'.join(result['comparison'][0]['unknowns'])


@pytest.mark.parametrize('route',['event','buyer review'])
@pytest.mark.parametrize('condition',['none','omitted','recorded'])
def test_native_reply_origins_share_complete_condition_authority(client,route,condition):
    repo,cid,base,sid,raw,text=prepare(client)
    clause=CONDITIONS[0]
    if condition!='none':
        text+='\n'+clause
    if condition=='recorded':
        raw['conditions'].append(dict(kind='other',text=clause,source=source(clause)))
    quote=dict(supplier_id=sid,currency='AED',commercial=raw)
    payload=dict(supplier_id=sid,body=text)
    if route=='event':
        payload['quotation']=quote
    reply=client.post(base+'/events',json=dict(event_id='native-condition-reply',event_type='supplier_reply',payload=payload))
    assert reply.status_code==200,reply.text
    message=next(m for m in repo.get_case_view(cid)['messages'] if m['direction']=='inbound')
    if route=='buyer review':
        reviewed=client.post(base+'/messages/'+message['id']+'/review',json=dict(note='Retain complete supplier terms.',quotation=quote))
        assert reviewed.status_code==200,reviewed.text
    current=repo.latest_quotations(cid)[0]
    context=repo.financial_source_contexts(cid)[current['id']]
    assert context['message_id']==message['id'] and context['text']==text
    assert client.post(base+'/events',json=dict(event_id='native-condition-reply',event_type='supplier_reply',payload=payload)).json()['status']=='duplicate_ignored'
    assert len(repo.quotations(cid))==1
    result=client.post(base+'/compare').json()
    assert result['status']==('decision_ready' if condition=='none' else 'incomplete'),result
    assert result['recommendation']['supplier_id']==(sid if condition=='none' else None)
    assert client.post(base+'/qualify').json()['assessments'][0]['qualification_status']=='qualified'
    if condition!='none':
        assert clause in '\n'.join(result['comparison'][0]['unknowns'])
    before=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
    repo.database.execute("UPDATE messages SET body=body||' Changed after review.' WHERE id=?",(message['id'],))
    assert repo.get_case_view(cid)['latest_decision_package']['is_stale']
    assert current['id'] not in repo.financial_source_contexts(cid)
    assert client.post(base+'/compare').json()['recommendation']['supplier_id'] is None
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE id=?',(before[-1]['id'],))==[before[-1]]
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM model_calls')


def test_buyer_location_label_cannot_attest_a_governing_eligibility_sentence(client):
    repo,cid,base,sid,raw,text=prepare(client)
    # Even an explicitly saved buyer requirement cannot turn arbitrary supplier
    # prose into a supported location declaration or establish membership.
    rules=repo.requirement_versions(cid)[-1]['requirements']
    repo.revise_requirements(cid,[*rules,dict(key='location',label='Location',value='Members receive this price',
        value_type='text',mandatory=False,operator='contains')],None,'Authored misleading location label',1)
    did=upload(client,base,sid,text+'\n'+CONDITIONS[0])
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['recommendation']['supplier_id'] is None
    assert CONDITIONS[0] in '\n'.join(result['comparison'][0]['unknowns'])


@pytest.mark.parametrize('stated,expected',[('1 units','decision_ready'),('100 units','incomplete'),('1 boxes','incomplete')])
def test_retained_order_quantity_must_agree_with_the_priced_quantity_and_unit(client,stated,expected):
    repo,cid,base,sid,raw,text=prepare(client)
    clause='Order quantity: '+stated+'.'
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['status']==expected,result
    assert client.post(base+'/qualify').json()['assessments'][0]['qualification_status']=='qualified'
    if expected=='incomplete':
        assert result['recommendation']['supplier_id'] is None
        assert result['comparison'][0]['total'] is None
        assert clause in '\n'.join(result['comparison'][0]['unknowns'])


@pytest.mark.parametrize('declaration,expected',[('100','decision_ready'),('999','incomplete'),('100 including tax','incomplete')])
def test_every_retained_before_tax_declaration_agrees_with_existing_calculation(client,declaration,expected):
    repo,cid,base,sid,raw,text=prepare(client)
    clause='Total before tax AED '+declaration+'.'
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['status']==expected,result
    assert result['comparison'][0]['commercial']['before_tax']=='100.00'
    if expected=='incomplete':
        assert result['comparison'][0]['total'] is None
        assert clause in '\n'.join(result['comparison'][0]['unknowns'])
        assert result['recommendation']['supplier_id'] is None


@pytest.mark.parametrize('heading,governing',[('Goods',False),('goods',False),('Members receive this price.',True)])
def test_table_category_label_cannot_attest_an_unresolved_price_condition(heading,governing):
    from saqr.language.extraction.commercial import extract_table_offer,validate_sources,price_applicability_issues
    columns=['Description','Quantity','Duration','Unit','Rate','Total']
    if heading=='goods':columns=[cell.casefold() for cell in columns]
    rows=[columns,['1',heading],['goods' if heading=='goods' else 'Goods','1','1','Unit','100','100'],['Grand total','100']]
    records=[dict(text=' | '.join(cells),cells=[dict(text=value) for value in cells]) for cells in rows]
    pages=[dict(page=1,rows=records,text='AED\n'+'\n'.join(row['text'] for row in records)+'\nTax AED 0.')]
    offer=extract_table_offer(pages)
    validate_sources(offer,pages)
    issues=price_applicability_issues(offer,pages)
    assert bool(issues)==governing
    assert any(row['excerpt']=='1 | '+heading for row in issues)==governing


@pytest.mark.parametrize('declared,expected',[('1.005','decision_ready'),('1.01','decision_ready'),('1.006','incomplete')])
def test_before_tax_source_preserves_existing_final_cent_rounding_without_rounding_source_facts(client,declared,expected):
    repo,cid,base,sid,_raw,_text=prepare(client)
    raw,text=financial_offer('0.335',quantity='3')
    clause='Total before tax AED '+declared+'.'
    did=upload(client,base,sid,text+'\n'+clause)
    assert record(client,repo,cid,base,sid,raw,did).status_code==201
    result=client.post(base+'/compare').json()
    assert result['status']==expected,result
    assert result['comparison'][0]['commercial']['before_tax']=='1.01'
    assert repo.latest_quotations(cid)[0]['commercial']['quoted_grand_total']=='1.005'
    if expected=='incomplete':
        assert clause in '\n'.join(result['comparison'][0]['unknowns'])
        assert result['recommendation']['supplier_id'] is None
