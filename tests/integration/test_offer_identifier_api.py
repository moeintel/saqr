"""Native fictional document/reply selections retain exact facts and buyer control."""
from copy import deepcopy
import pytest
from saqr.model_service.service import AccountedModelService,ReplayModelService


class SelectionReplay(ReplayModelService):
    commercial_source_selection=True
    reply_source_selection=True
    def __init__(self,packet):
        super().__init__({'commercial_extraction':packet,'clarification':packet});self.calls=[]
    def complete(self,request):
        self.calls.append(request)
        return super().complete(request)


@pytest.mark.parametrize('route',['document','reply'])
@pytest.mark.parametrize('kind',['sku','same_value_id','ordinal','items','kg','ambiguous'])
def test_exact_identifiers_and_units_survive_native_offer_reading_without_actions(client,route,kind):
    case=client.post('/api/demo').json();cid=case['id'];sid=case['suppliers'][0]['id'];base='/api/cases/'+cid
    prefix={'sku':'SKU 7: ','same_value_id':'SKU 2: ','ordinal':'1) ','ambiguous':'1 '}.get(kind,'')
    unit=kind if kind in {'items','kg'} else 'units';extra=bool(prefix)
    row=prefix+'Chair: 2 '+unit+' GBP 100 GBP 200'
    text='GBP\n'+row+'\nSubtotal GBP 200\nGrand total GBP 200 including tax.\nTax GBP 0.\nValid until 2099-12-31 UTC.'
    packet=dict(lines=[dict(source=1,description_source=None,description_cell=None,parent_source=None,
        quantity=int(extra),duration=None,rate=1+int(extra),total=2+int(extra))],
        conditions=[],subtotal_source=2,total_source=3,observations=[])
    raw=packet if route=='document' else dict(kind='quotation',basis=dict(first=1,last=1),changed_terms=[],buyer_requests=[],prerequisites=[],questions=[],offer=packet)
    repo=client.app.state.repository;model=SelectionReplay(raw)
    client.app.state.flow.model=AccountedModelService(repo,model)
    before={t:deepcopy(repo.database.fetch_all('SELECT * FROM '+t)) for t in ['quotations','evidence','outbox','requirement_versions']}
    if route=='document':
        document=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},files={'file':('authored-identity.txt',text.encode(),'text/plain')})
        assert document.status_code==201,document.text
        response=client.post(base+'/agents/commercial_intelligence/analyses',json={'document_id':document.json()['id'],'supplier_id':sid,'request_key':'native-identifier'})
    else:
        event=client.post(base+'/events',json={'event_id':'identity-reply','event_type':'supplier_reply','payload':{'supplier_id':sid,'subject':'Fictional supplier quotation','body':text}})
        assert event.status_code==200,event.text
        message=client.get(base+'/engage/'+sid).json()['messages'][-1]
        response=client.post(base+'/messages/'+message['id']+'/offer-review',json={'request_key':'native-identifier','method':'ai'})
    assert response.status_code==(409 if kind=='ambiguous' else 201),response.text
    assert len(model.calls)==1
    if kind!='ambiguous':
        result=response.json()['body'];line=result['offer']['lines'][0]
        assert line['source']['excerpt']==row and line['description']==row
        assert (line['quantity'],line['unit_rate'],line['quoted_total'])==('2','100','200')
        assert line['unit']==({'items':'item','kg':'kg'}.get(kind,'unit')) and line['rate_basis']=='quantity'
        assert result['assessment']['commercial_action']=='HOLD'
    assert all(repo.database.fetch_all('SELECT * FROM '+t)==rows for t,rows in before.items())
