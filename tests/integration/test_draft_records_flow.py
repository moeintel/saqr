"""Authored complete native draft/correction/re-review through declared record decoding."""
from copy import deepcopy
import json
from saqr.model_service.providers import draft_records,openai_compatible as provider
from saqr.model_service.service import ModelResponse
from saqr.workflows.market_research import research_view
from test_request_candidate_contract import current_flow,hybrid
from test_flat_draft_completion import lead


def record_text(c):
    """Explicit test producer; never used for runtime repair or imported output."""
    c=deepcopy(c);assessment=c.pop('retrieval_assessment');suppliers=c.pop('candidates');out=[]
    repeated={k:c.pop(v,[]) for k,v in draft_records.LISTS.items()}
    out.append({'record':'header',**c});conditions=assessment.pop('conditions')
    out.append({'record':'assessment',**assessment})
    out.extend({'record':'condition',**x} for x in conditions)
    for kind,values in repeated.items():out.extend({'record':kind,**x} for x in values)
    for index,c in enumerate(suppliers):
        claims=c.pop('claims',[]);assert not c.pop('questions',[]);key=f's{index+1}'
        out.append({'record':'supplier','supplier_key':key,**c})
        out.extend({'record':'claim','supplier_key':key,**x} for x in claims)
    out.append({'record':'end'})
    return '\n'.join(map(json.dumps,out))


def test_complete_record_draft_format_correction_substantive_correction_and_full_rereview(hybrid,repository,monkeypatch):
    case,flow,calls=current_flow(hybrid,repository,monkeypatch);p=flow.model._provider;original=p._complete
    draft=[];rejected=[];wire_calls=[];review_calls=[];corrections=[]
    def complete(request,**kwargs):
        ctx=json.loads(request.prompt.rsplit('\n',1)[1])
        if request.task=='research_plan' and ctx['phase']=='repair':
            response=draft[0];body=deepcopy(response.content);corrections.append(request)
            body['candidates']=[lead(c['quote_ref'],name=c['name'],candidate_ref=c['candidate_ref'],summary='Corrected supplier-stated event photography lead; capability remains unconfirmed.',claims=[{**x,'statement':'The supplier states event photography services.'} for x in c['claims']]) for c in ctx['working_candidates']]
            body['open_points']=[]
        else:
            response=original(request,**kwargs);body=deepcopy(response.content)
            if request.task=='research_plan':
                source=next(s for s in ctx['sources'] if s.get('supplier_name')=='Example Studio');ref=source['quote_refs'][0]['ref']
                body['candidates']=[lead(ref,candidate_ref='',summary='Supplier-stated event photography lead; not qualified.',claims=[{'claim_key':'service','statement':'The supplier states event photography services.','source_id':source['id'],'quote_ref':ref}])]
                draft.append(ModelResponse(body,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units))
            else:
                review_calls.append(request)
                item=next((i for i in ctx['items'] if i['kind']=='candidate_summary'),None) if not rejected else None
                if item:
                    rejected.append(item['item_id']);body['items'][item['item_id']].update(text_support='unclear',reason='Authored engineering challenge; exact supplier correction required.')
        if request.task=='research_plan':
            assert request.response_schema[draft_records.KEY]==draft_records.VERSION
            assert request.prompt_version in {'market-research-structured-v8-records-native','market-research-correction-v7-records-native'}
            wire=record_text(body);decoded=draft_records.decode_records(wire,request.response_schema,loads=lambda line:json.loads(line,object_pairs_hook=provider._unique_object,parse_constant=provider._invalid_constant))
            # Absent optional native arrays are declared empty lists on the wire.
            assert decoded=={**{k:[] for k in draft_records.LISTS.values()},**body}
            provider._local_response_schema(request.response_schema).validate(decoded);wire_calls.append(wire);body=decoded
        return ModelResponse(body,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
    monkeypatch.setattr(p,'_complete',complete)
    before=research_view(repository,case);result=flow.drive(case);state=result['state']
    assert result['status']=='diminishing_returns',result['reason']
    assert state['review']['complete'] and state['review_current'] and state['repair_cycles']==1
    assert state['draft_format_correction']['status']=='validated' and len(corrections)==1
    assert len(state['candidates'])==1 and state['candidates'][0]['summary'].startswith('Corrected')
    assert len(state['candidate_history'])==1 and len(review_calls)>=4 and len(wire_calls)==2
    assert state['deadline']==before['state']['deadline'] and state['limits']==before['state']['limits']
    assert not result['report']['recommendation']['handover_available']
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')
