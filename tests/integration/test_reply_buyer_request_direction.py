"""Offline native reply direction and preserved old review history/identity."""
from copy import deepcopy
import json
import pytest
from saqr.language.extraction.reply import VERSION
from saqr.model_service.service import AccountedModelService,ReplayModelService
from saqr.storage.database import json_text,read_json
from test_reply_offer_review import setup

TEXT='Please confirm artwork size.\nWe need the final drawing before quoting.\nWe can deliver in 20 days.'
PACKET=dict(kind='clarification',basis=dict(first=0,last=1),changed_terms=[],
    buyer_requests=[dict(first=0,last=1)],prerequisites=[],questions=[dict(source=2,dimension='terms',question='Can you confirm your earliest delivery date?')],offer=None)


class DirectionReplay(ReplayModelService):
    reply_source_selection=True
    def __init__(self,packet):super().__init__({'clarification':packet});self.calls=[]
    def complete(self,request):
        self.calls.append(request)
        assert request.prompt_version==VERSION
        assert 'buyer_requests' in request.response_schema['required']
        assert 'TO THE SUPPLIER' in request.prompt and 'BUYER' in request.prompt
        assert json.loads(request.prompt.split('\n',1)[1])['source_pages']==[dict(page=1,text=TEXT,rows=[])]
        return super().complete(request)


def ready(tmp_path,packet=None):
    client,base,sid,message,url=setup(tmp_path);repo=client.app.state.repository
    repo.database.execute('UPDATE messages SET body=? WHERE id=?',(TEXT,message['id']))
    model=DirectionReplay(deepcopy(packet or PACKET));client.app.state.flow.model=AccountedModelService(repo,model)
    return client,base,message,url,repo,model


def facts(repo):
    return {table:deepcopy(repo.database.fetch_all('SELECT * FROM '+table)) for table in ['quotations','evidence','outbox','requirement_versions','unresolved_questions']}


def test_native_reply_draft_copies_supplier_buyer_requests_without_applying_or_sending(tmp_path):
    client,base,message,url,repo,model=ready(tmp_path);before=facts(repo);payload=dict(request_key='direction-v3',method='ai')
    response=client.post(url,json=payload);assert response.status_code==201,response.text
    result=response.json();interpretation=result['body']['interpretation']
    assert interpretation['buyer_requests'][0]['text']=='\n'.join(TEXT.splitlines()[:2])
    assert interpretation['questions'][0]['source']['excerpt']==TEXT.splitlines()[2]
    assert interpretation['status']=='buyer_review_required' and result['body']['offer'] is None
    assert len(model.calls)==1 and facts(repo)==before
    assert repo.database.fetch_one('SELECT status FROM messages WHERE id=?',(message['id'],))['status']=='needs_review'
    assert client.post(url,json=payload).json()['id']==result['id'] and len(model.calls)==1


def test_overlapping_buyer_and_supplier_question_is_rejected_once_without_native_fact_change(tmp_path):
    packet=deepcopy(PACKET);packet['questions'][0]['source']=0
    client,base,message,url,repo,model=ready(tmp_path,packet);before=facts(repo);payload=dict(request_key='direction-overlap',method='ai')
    response=client.post(url,json=payload);assert response.status_code==409,response.text
    assert 'cannot also' in response.json()['detail']
    row=repo.database.fetch_one('SELECT status,body_json FROM reply_offer_reviews')
    assert row['status']=='failed' and row['body_json'] is None and len(model.calls)==1 and facts(repo)==before
    assert client.post(url,json=payload).status_code==409 and len(model.calls)==1


def test_old_v2_interpretation_requires_new_review_without_rewriting_or_reusing_old_key(tmp_path):
    client,base,message,url,repo,model=ready(tmp_path)
    first=client.post(url,json=dict(request_key='old-v2-key',method='ai'));assert first.status_code==201,first.text
    row=repo.database.fetch_one('SELECT * FROM reply_offer_reviews');body=read_json(row['body_json']);body['interpretation'].pop('buyer_requests')
    attribution=read_json(row['model_json']);attribution['prompt_version']='reply-understanding-v2-buyer-context'
    repo.database.execute('UPDATE reply_offer_reviews SET body_json=?,model_json=? WHERE id=?',(json_text(body),json_text(attribution),row['id']))
    preserved=repo.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE id=?',(row['id'],));calls=repo.database.fetch_all('SELECT * FROM model_calls');before=facts(repo)
    old=client.get(url+'/old-v2-key').json()
    assert old['current'] is False and old['body'] is None and 'older review version' in old['notice']
    repeated=client.post(url,json=dict(request_key='old-v2-key',method='ai')).json()
    assert repeated['id']==row['id'] and not repeated['current'] and repeated['body'] is None and len(model.calls)==1
    assert repo.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE id=?',(row['id'],))==preserved
    assert repo.database.fetch_all('SELECT * FROM model_calls')==calls and facts(repo)==before
    fresh=client.post(url,json=dict(request_key='fresh-v3-key',method='ai'));assert fresh.status_code==201,fresh.text
    assert fresh.json()['current'] and fresh.json()['body']['interpretation']['buyer_requests']
    assert len(model.calls)==2 and fresh.json()['model']['prompt_version']==VERSION
    assert repo.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE id=?',(row['id'],))==preserved and facts(repo)==before


@pytest.mark.parametrize('provider,fact_method',[('deterministic_table_extraction','explicit_table'),('openai_compatible','source_selection')])
def test_financial_only_or_local_fallback_history_keeps_existing_current_rules(tmp_path,provider,fact_method):
    client,base,sid,message,url=setup(tmp_path);repo=client.app.state.repository
    first=client.post(url,json=dict(request_key='financial-history',method='deterministic' if provider=='deterministic_table_extraction' else 'ai'))
    assert first.status_code==201,first.text
    row=repo.database.fetch_one('SELECT * FROM reply_offer_reviews');body=read_json(row['body_json'])
    assert body['interpretation'] is None and body['offer'] is not None
    attribution=read_json(row['model_json']);attribution.update(provider=provider,fact_method=fact_method,prompt_version='older-financial-only')
    repo.database.execute('UPDATE reply_offer_reviews SET body_json=?,model_json=? WHERE id=?',(json_text(body),json_text(attribution),row['id']))
    result=client.get(url+'/financial-history').json();assert result['current'] and result['body'] is not None
