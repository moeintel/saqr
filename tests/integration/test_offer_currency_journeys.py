"""Single-currency offer grounding across extraction, native recording and reuse."""
import pytest
from saqr.contracts.commercial import CommercialOffer
from saqr.language.extraction.commercial import validate_sources, extract_table_offer
from saqr.storage.database import json_text
from test_commercial_source_journeys import analyse
from test_integrity_remediation import sourcing_case, fact, structured_offer, record_offer


def different_currency(field, code):
    raw,text=structured_offer()
    if field=='line':
        before=raw['lines'][0]['source']['excerpt'];after=before.replace('100 rate',f'{code} 100 rate')
        text=text.replace(before,after);raw['lines'][0]['source']['excerpt']=after
    elif field=='charge':
        text=text.replace('Tax 0% on subtotal',f'Tax {code} 0')
        raw['charges']=[dict(kind='tax',description='Tax',amount='0',source={'page':1,'excerpt':f'Tax {code} 0'})]
    elif field=='total':
        before=raw['total_source']['excerpt'];after=before.replace('400',f'400 {code}')
        text=text.replace(before,after);raw['total_source']['excerpt']=after
    else:text+='\nCurrency: '+code
    return raw,text


@pytest.mark.parametrize('field',['line','charge','total','header'])
@pytest.mark.parametrize('code',['USD','JPY','INR'])
def test_conflicting_source_currency_cannot_be_recorded_as_a_single_currency(client,field,code):
    raw,text=different_currency(field,code)
    repo,cid,base,result=analyse(client,raw,text)
    assert result.status_code==409,result.text
    assert 'currenc' in result.text.lower()
    assert not repo.quotations(cid)
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(cid,))
    assert repo.database.fetch_one('SELECT count(*) n FROM model_calls')['n']==1


@pytest.mark.parametrize('code',['AED','USD','EUR','JPY','INR'])
@pytest.mark.parametrize('fixed_tax',[False,True])
def test_consistent_source_currency_keeps_supported_native_journey(client,code,fixed_tax):
    raw,text=structured_offer();text=text.replace('AED',code)
    raw['currency']=code;raw['currency_source']['excerpt']=code
    before=raw['lines'][0]['source']['excerpt'];after=before.replace('100 rate',f'{code} 100 rate')
    text=text.replace(before,after);raw['lines'][0]['source']['excerpt']=after
    text+='\nCurrency: '+code
    if fixed_tax:
        text=text.replace('Tax 0% on subtotal',f'Tax {code} 0')
        raw['charges']=[dict(kind='tax',description='Tax',amount='0',source={'page':1,'excerpt':f'Tax {code} 0'})]
    repo,cid,base,result=analyse(client,raw,text)
    assert result.status_code==201,result.text
    saved=client.post(base+'/agent-analyses/'+result.json()['id']+'/record',json={'offer':raw,'review_note':'Reviewed exact source currency and all terms'})
    assert saved.status_code==201,saved.text
    package=client.post(base+'/compare').json()
    assert package['status']=='decision_ready',package
    assert package['comparison'][0]['currency']==code
    assert package['comparison'][0]['total']=='400.00'


@pytest.mark.parametrize('symbol,currency,valid',[('$','AED',False),('€','USD',False),('$','USD',True),('€','EUR',True),('₹','INR',True)])
def test_price_symbols_need_the_recorded_currency(symbol,currency,valid):
    raw,text=structured_offer();raw['currency']=currency;raw['currency_source']['excerpt']=currency;text=text.replace('AED',currency)
    before=raw['lines'][0]['source']['excerpt'];after=before.replace('100 rate',symbol+'100 rate');text=text.replace(before,after);raw['lines'][0]['source']['excerpt']=after
    if valid:validate_sources(CommercialOffer.model_validate(raw),[{'page':1,'text':text}])
    else:
        with pytest.raises(ValueError,match='currenc'):validate_sources(CommercialOffer.model_validate(raw),[{'page':1,'text':text}])


def test_explicit_table_cannot_copy_its_own_conflicting_currency():
    from test_commercial_intelligence import table_pages
    pages=table_pages();pages[0]['text']='AED\n'+pages[0]['text']+'\nCurrency: USD'
    raw=extract_table_offer(pages)
    with pytest.raises(ValueError,match='currenc'):validate_sources(raw,pages)


def test_native_writer_and_historical_reuse_share_currency_checks(client):
    repo,cid,base,sid=sourcing_case(client);fact(repo,cid,sid)
    raw,text=different_currency('line','USD')
    with pytest.raises(ValueError,match='currenc'):record_offer(repo,cid,sid,raw,text)
    clean,clean_text=structured_offer();qid,_=record_offer(repo,cid,sid,clean,clean_text)
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    # Authored predecessor fixture: preserve a formerly admitted conflicting offer.
    source=repo.quotations(cid)[0]['source_evidence_id']
    repo.database.execute('UPDATE evidence SET passage=? WHERE id=?',(text,source))
    repo.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?',(json_text(raw),qid))
    result=client.post(base+'/compare').json()
    assert result['status']=='incomplete'
    assert not result['comparison'][0]['eligible']
    assert any('currenc' in str(x).lower() for x in result['comparison'][0]['unknowns'])
    assert result['comparison'][0]['total'] is None
    assert len(repo.quotations(cid))==1


@pytest.mark.parametrize('code',['FOO','TBD','XXX'])
def test_unknown_or_placeholder_currency_never_establishes_comparability(client,code):
    raw,text=structured_offer();text=text.replace('AED',code);raw['currency']=code;raw['currency_source']['excerpt']=code
    _,_,_,result=analyse(client,raw,text)
    assert result.status_code==409,result.text
    assert 'currenc' in result.text.lower()


@pytest.mark.parametrize('prefix,currency,valid',[('USD $','USD',True),('USD $','CAD',False),('US$','CAD',False),('CN¥','JPY',False),('CA$','CAD',True)])
def test_prefixed_symbols_do_not_silently_change_currency(prefix,currency,valid):
    raw,text=structured_offer();text=text.replace('AED',currency);raw['currency']=currency;raw['currency_source']['excerpt']=currency
    before=raw['lines'][0]['source']['excerpt'];after=before.replace('100 rate',prefix+'100 rate');raw['lines'][0]['source']['excerpt']=after;text=text.replace(before,after)
    if valid:validate_sources(CommercialOffer.model_validate(raw),[{'page':1,'text':text}])
    else:
        with pytest.raises(ValueError,match='currenc'):validate_sources(CommercialOffer.model_validate(raw),[{'page':1,'text':text}])


@pytest.mark.parametrize('clause',['Extra service JPY 50','Extra service JPY50','Extra service $50','Extra service AED50'])
def test_omitted_currency_amount_cannot_disappear_from_an_offer(client,clause):
    raw,text=structured_offer();text+='\n'+clause
    repo,cid,_,result=analyse(client,raw,text)
    assert result.status_code==409,result.text
    assert not repo.quotations(cid)
