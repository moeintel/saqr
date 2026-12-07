"""Authored image/replay and offline wire controls; no independent quality claims."""
from dataclasses import replace
from io import BytesIO
import base64
import json
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from saqr.api.app import create_app
from saqr.model_service.service import ModelRequest,ModelResponse,ReplayModelService,ModelUnavailable,request_input_bound,request_cost
from saqr.model_service.images import ModelImage
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.language.extraction.commercial_images import IMAGE_VERSION,IMAGE_REVIEW_VERSION
from saqr.storage.database import json_text
PASS={'text_support':'supported','materiality':'material','source_association':'supported'}
IMAGE_PASS={'text_support':'supported','materiality':'material','image_match':'same_image','coverage':'complete','missing_details':[]}

def pixels():
    image=Image.new('RGB',(120,60),'white');out=BytesIO();image.save(out,'PNG');image.close();return out.getvalue()

class ImageReplay(ReplayModelService):
    image_input=True
    commercial_source_selection=True
    def __init__(self,mutate=None):super().__init__({});self.requests=[];self.mutate=mutate
    def complete(self,request):
        self.requests.append(request)
        if request.prompt_version==IMAGE_REVIEW_VERSION:
            packet=json.loads(request.prompt.rsplit('\n',1)[1]);result={'items':{key:dict(IMAGE_PASS if key.startswith('image') else PASS) for key in packet['questions']}}
        else:
            result={'lines':[],'conditions':[],'subtotal_source':None,'total_source':None,'observations':[],
                'visual_findings':[{'image':i,'readability':'partial','observations':[{'kind':'drawing',
                    'observation':'Authored replay of an unresolved drawing note; original review required.',
                    'visible_text':None}]} for i in range(len(request.images))]}
        if self.mutate:result=self.mutate(request,result)
        return ModelResponse(result,'development_replay','fixture','1',1,13,7)

def prepare(tmp_path,model=None):
    provider=model or ImageReplay();app=create_app(database_path=tmp_path/'case.db',document_path=tmp_path/'documents',mailbox_path=tmp_path/'mail',web_path=tmp_path/'web',model_service=provider)
    client=TestClient(app,headers={'X-Saqr-Money-Contract':'decimal-v1'});case=client.post('/api/demo').json();base='/api/cases/'+case['id'];supplier=case['suppliers'][0]['id']
    result=client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},files={'file':('drawing.png',pixels(),'image/png')})
    assert result.status_code==201,result.text
    source=client.get(base+'/documents/'+result.json()['id']).json()
    assert source['extracted_text']=='' and source['pages'][0]['text']==''
    return client,provider,base,{'document_id':result.json()['id'],'supplier_id':supplier,'request_key':'image-review-new'}

def test_native_two_stage_image_review_retains_same_pixels_HOLD_and_no_quote(tmp_path):
    client,model,base,payload=prepare(tmp_path);result=client.post(base+'/agents/comparison/analyses',json=payload)
    assert result.status_code==201,result.text
    value=result.json();visual=value['body']['visual_review'];assessment=value['body']['assessment']
    assert visual['status']=='automatically_checked_advisory' and visual['readings'][0]['item_association']=='unverified'
    assert assessment['commercial_action']=='HOLD' and assessment['conditional_total'] is None and assessment['lines']==[]
    assert len(model.requests)==2 and model.requests[0].images==model.requests[1].images
    assert [r.prompt_version for r in model.requests]==[IMAGE_VERSION,IMAGE_REVIEW_VERSION]
    assert all(r.retry_of is None for r in model.requests) and model.requests[0].images[0].data
    assert value['model']['question_review']['image_count']==1
    verdict=model.requests[1].response_schema['properties']['items']['properties']['image1']
    assert 'image_match' in verdict['required'] and 'source_association' not in verdict['properties']
    assert 'Commercial item identity and responsibility remain unverified' in model.requests[1].prompt
    assert client.get(base+'/agent-analyses/'+value['id']).json()['is_stale'] is False
    rows=client.app.state.repository.database.fetch_all('SELECT * FROM model_calls')
    assert len(rows)==2 and all(row['provider']=='development_replay' for row in rows)
    assert base64.b64encode(model.requests[0].images[0].data).decode() not in json.dumps(rows)
    assert client.post(base+'/agent-analyses/'+value['id']+'/record',json={'offer':value['body']['offer'],'review_note':'No supported priced lines.'}).status_code==409

def test_explicit_fallback_never_calls_model_or_claims_pixel_interpretation(tmp_path):
    client,model,base,payload=prepare(tmp_path);result=client.post(base+'/agents/comparison/analyses',json={**payload,'method':'deterministic'})
    assert result.status_code==201,result.text
    value=result.json();assert model.requests==[] and value['body']['visual_review']['status']=='not_read'
    assert value['body']['visual_review']['readings']==[] and value['body']['assessment']['commercial_action']=='HOLD'
    assert value['model']['not_sent'] is True


@pytest.mark.parametrize('coverage,missing', [
    ('incomplete',['Dimensions and conditional installation note omitted']),
    ('unclear',[]), ('complete',['Diameter is unreadable']),
])
def test_supported_but_incomplete_visual_reading_is_withheld_without_retry(tmp_path,coverage,missing):
    def mutate(request,value):
        if request.prompt_version==IMAGE_REVIEW_VERSION:
            value['items']['image1'].update(coverage=coverage,missing_details=missing)
        return value
    client,model,base,payload=prepare(tmp_path,ImageReplay(mutate))
    result=client.post(base+'/agents/comparison/analyses',json=payload)
    assert result.status_code==409 and 'withheld' in result.text.lower()
    assert len(model.requests)==2 and all(r.retry_of is None for r in model.requests)
    assert client.app.state.repository.database.fetch_all('SELECT * FROM agent_analyses')==[]
    assert len(client.app.state.repository.database.fetch_all('SELECT * FROM model_calls'))==2
    assert client.app.state.repository.database.fetch_all('SELECT * FROM outbox')==[]


def test_image_verifier_requires_coverage_even_when_all_supplied_claims_are_supported(tmp_path):
    def mutate(request,value):
        if request.prompt_version==IMAGE_REVIEW_VERSION:
            value['items']['image1']=dict(PASS)
        return value
    client,model,base,payload=prepare(tmp_path,ImageReplay(mutate))
    assert client.post(base+'/agents/comparison/analyses',json=payload).status_code==409
    request=model.requests[1]
    required=request.response_schema['properties']['items']['properties']['image1']['required']
    assert {'coverage','missing_details'} <= set(required)
    assert 'generic description' in request.prompt and 'omissions independently of support' in request.prompt

@pytest.mark.parametrize('mutation',[
    lambda v:{**v,'visual_findings':[]},lambda v:{**v,'visual_findings':v['visual_findings']*2},
    lambda v:{**v,'visual_findings':[{**v['visual_findings'][0],'image':3}]}])
def test_invalid_image_selection_withholds_without_retry(tmp_path,mutation):
    client,model,base,payload=prepare(tmp_path,ImageReplay(lambda r,v:mutation(v) if r.prompt_version==IMAGE_VERSION else v))
    result=client.post(base+'/agents/comparison/analyses',json=payload);assert result.status_code==409,result.text
    assert len(model.requests)==1 and client.app.state.repository.database.fetch_all('SELECT * FROM agent_analyses')==[]

@pytest.mark.parametrize('verdict',[{**IMAGE_PASS,'text_support':'unclear'},{**IMAGE_PASS,'image_match':'unclear'},{**IMAGE_PASS,'image_match':'other_image'},{**IMAGE_PASS,'materiality':'redundant'},None])
def test_visual_findings_always_need_complete_review_even_without_questions(tmp_path,verdict):
    def mutate(r,v):return ({'items':{'image1':verdict}} if verdict is not None else {'items':{}}) if r.prompt_version==IMAGE_REVIEW_VERSION else v
    client,model,base,payload=prepare(tmp_path,ImageReplay(mutate));result=client.post(base+'/agents/comparison/analyses',json=payload)
    assert result.status_code==409,result.text
    assert len(model.requests)==2 and client.app.state.repository.database.fetch_all('SELECT * FROM agent_analyses')==[]
    assert 'withheld' in result.text.lower()

def test_unsupported_model_is_blocked_without_silent_substitution(tmp_path):
    model=ImageReplay();model.image_input=False;client,model,base,payload=prepare(tmp_path,model)
    result=client.post(base+'/agents/comparison/analyses',json=payload)
    assert result.status_code==409 and model.requests==[] and client.app.state.repository.database.fetch_all('SELECT * FROM agent_analyses')==[]

def image_request(**changes):
    image=ModelImage('document_fixture',1,'a'*64,'image/png',pixels(),120,60)
    return replace(ModelRequest('commercial_extraction','Authored source evidence',{'type':'object','properties':{},'additionalProperties':False},prompt_version=IMAGE_VERSION,case_id='case_fixture',agent='commercial_intelligence',capability='comparison',images=(image,)),**changes)

def test_OpenAI_exact_inline_pixels_and_unchanged_text_wire():
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline');req=image_request();body=provider.request_body(req);parts=body['messages'][1]['content']
    assert parts[0]=={'type':'text','text':req.prompt} and parts[1]['text'].endswith(req.images[0].metadata()['id'])
    url=parts[2]['image_url']['url'];assert base64.b64decode(url.split(',',1)[1])==req.images[0].data
    assert url.startswith('data:image/png;base64,') and parts[2]['image_url']['detail']=='high'
    text=replace(req,images=());textbody=provider.request_body(text)
    assert textbody['messages'][1]['content']==text.prompt and textbody['store'] is False and body['store'] is False
    with pytest.raises(ModelUnavailable):OpenAICompatibleProvider(base_url='http://127.0.0.1',api_key='offline',model_id='fixture').request_body(req)

def test_pixel_bound_is_shared_by_cost_and_units_without_changing_text_cost():
    req=image_request();text=replace(req,images=());assert request_input_bound(req)-request_input_bound(text)==req.images[0].input_units_bound
    assert req.images[0].input_units_bound>=req.images[0].width*req.images[0].height*4
    from decimal import Decimal
    assert request_cost(req,(Decimal('1'),Decimal('1')))-request_cost(text,(Decimal('1'),Decimal('1')))==Decimal(req.images[0].input_units_bound)/Decimal(1000000)
    assert request_input_bound(text)==len(text.prompt.encode())+len(json_text(text.response_schema).encode())+2048

def test_oversize_full_image_request_is_rejected_as_unsent():
    with pytest.raises(ModelUnavailable,match='transport bound') as failure:OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(image_request(prompt='x'*1000000))
    assert failure.value.attribution['not_sent'] is True

def test_mutable_or_duplicate_pixels_rejected():
    req=image_request()
    with pytest.raises(ValueError):replace(req,images=[req.images[0]])
    with pytest.raises(ValueError):replace(req,images=req.images*2)
    with pytest.raises(ValueError):replace(req.images[0],data=bytearray(pixels()))
