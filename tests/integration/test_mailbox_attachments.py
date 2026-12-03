"""Attachment review uses exact retained bytes and the existing document route."""
import base64
import sqlite3

import pytest

from test_mailbox_controls import seed
from test_mailbox_journey import flow_with_transport, fixture
from saqr.controls.operations import acting_as
from saqr.storage.database import read_json
from saqr.workflows.engagement import EngagementRuns
from saqr.workflows.outbox import deliver_pending


def received_attachment(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,template,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    data=b'AED 1,200.50 per item. Quantity 12 each.\nDelivery and installation are not included.\n'
    with acting_as(actor):
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='waiting'
        assert deliver_pending(repo,flow.mailbox)[0]['status']=='sent'
        native=repo.database.fetch_one('SELECT provider_id FROM outbox WHERE case_id=?',(cid,))
        mail=fixture.BytesParser(policy=fixture.policy.default).parsebytes(fixture.reply(template,reference=native['provider_id']))
        mail.add_attachment(data,maintype='text',subtype='plain',filename='revised-offer.txt')
        state.inbox[b'10']=mail.as_bytes()
        assert flow.mailbox.poll_run(flow,run)['status']=='escalated'
    source=repo.database.fetch_one('SELECT * FROM mailbox_messages WHERE run_id=?',(run,))
    part=next(part for part in read_json(source['parsed_json'])['mime']['parts'] if part['attachment'])
    url=f'/api/cases/{cid}/engage/{sid}/runs/{run}/mail-sources/{source["id"]}/parts/{part["path"]}'
    return repo,actor,cid,sid,run,flow,state,source,part,url,data


def test_attachment_download_and_native_case_document_are_exact_idempotent_and_unapproved(client,monkeypatch,tmp_path):
    repo,actor,cid,sid,run,flow,state,source,part,url,data=received_attachment(client,monkeypatch,tmp_path)
    assert source['status']=='review_required' and not repo.latest_quotations(cid)
    assert not repo.database.fetch_all("SELECT * FROM messages WHERE direction='inbound'")
    download=client.get(url)
    assert download.status_code==200 and download.content==data
    assert download.headers['content-type']=='application/octet-stream'
    assert download.headers['content-security-policy'].endswith('; sandbox')
    assert "object-src 'none'" in download.headers['content-security-policy']
    assert download.headers['cache-control']=='no-store'
    assert download.headers['x-content-type-options']=='nosniff'
    options={'agent':'commercial_intelligence','capability':'comparison','supplier_id':sid,
             'request_key':f'mail-part-{source["id"]}-{part["path"]}-{part["sha256"]}'}
    first=client.post(f'/api/cases/{cid}/documents',params=options,files={'file':('revised-offer.txt',download.content,'text/plain')})
    assert first.status_code==201,first.text
    second=client.post(f'/api/cases/{cid}/documents',params=options,files={'file':('revised-offer.txt',download.content,'text/plain')})
    assert second.status_code==201 and second.json()['id']==first.json()['id']
    document=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(first.json()['id'],))
    assert document['supplier_id']==sid and document['capability']=='comparison'
    assert document['extracted_text']==data.decode()
    assert not repo.latest_quotations(cid) and len(state.sent)==1
    with acting_as(actor):
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    view=client.get(f'/api/cases/{cid}/engage/{sid}/runs').json()
    assert view['runs'][0]['mail_sources'][0]['parts']==read_json(source['parsed_json'])['mime']['parts']
    assert client.get(url.rsplit('/',1)[0]+'/1').status_code==409
    assert client.get(url.rsplit('/',1)[0]+'/99').status_code==404


def test_attachment_read_rechecks_native_source_hash_and_case_scope(client,monkeypatch,tmp_path):
    repo,actor,cid,sid,run,flow,state,source,part,url,data=received_attachment(client,monkeypatch,tmp_path)
    wrong=url.replace('/engage/'+sid+'/', '/engage/not-this-supplier/')
    assert client.get(wrong).status_code==403
    wrong=url.replace('/mail-sources/'+source['id']+'/', '/mail-sources/not-this-source/')
    assert client.get(wrong).status_code==404
    # Native original rows are immutable, so the integrity boundary itself is
    # tested by the database rather than by repairing a corrupt body in place.
    with pytest.raises(sqlite3.IntegrityError,match='immutable'):
        repo.database.execute('UPDATE mailbox_messages SET original_rfc822=? WHERE id=?',(b'changed',source['id']))
    assert client.get(url).content==data


def test_forged_decoded_projection_cannot_publish_a_native_inbound_source(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,template,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    with acting_as(actor):
        EngagementRuns(flow).step(cid,sid,run)
        deliver_pending(repo,flow.mailbox)
        native=repo.database.fetch_one('SELECT provider_id FROM outbox WHERE case_id=?',(cid,))
        raw=fixture.reply(template,reference=native['provider_id'])
        source=fixture.incoming(raw,maximum=262144,expected_sender='supplier@example.test',own_address='buyer@example.test',reply_ids=[native['provider_id']])
        source['text']='Forged accepted offer; no exclusions.'
        class ForgedAdapter:
            def poll(self,**kwargs):return {'status':'received','messages':[source]}
        flow.mailbox.adapter_factory=lambda *args,**kwargs:ForgedAdapter()
        with pytest.raises(ValueError,match='projection differs'):flow.mailbox.poll_run(flow,run)
    assert not repo.database.fetch_all('SELECT * FROM mailbox_messages')
    assert not repo.database.fetch_all("SELECT * FROM messages WHERE direction='inbound'")
    receipt=read_json(repo.database.fetch_one("SELECT receipt_json FROM mailbox_operations WHERE kind='poll'")['receipt_json'])
    assert base64.b64decode(receipt['messages'][0]['original_base64'])==raw
