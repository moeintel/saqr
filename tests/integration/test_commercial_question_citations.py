"""Question citations retain every selected original without changing money."""
from copy import deepcopy
import json

import pytest

from conftest import create_case
from integration.test_commercial_intelligence import table_pages
from integration.test_commercial_advisory_currentness import draft, saved_rows
from saqr.contracts.commercial import CommercialObservation, CommercialOffer, CommercialReviewQuestion
from saqr.language.extraction.commercial import REVIEW_VERSION, QUESTION_REVIEW_VERSION, extract_offer, extract_table_offer, validate_sources
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.storage.database import read_json, json_text


def pages():
    return [*table_pages(),
        {'page':2,'text':'Contract description: Year 1 true-up.','rows':[]},
        {'page':3,'text':'Prepared for: Authored Town Council.','rows':[]}]


class Review(ReplayModelService):
    def __init__(self, select):
        super().__init__({});self.select=select;self.calls=[]

    def complete(self, request):
        self.calls.append(request)
        inputs=json.loads(request.prompt.split('\n',1)[1])
        if request.prompt_version==QUESTION_REVIEW_VERSION:
            return ModelResponse({'items':{key:dict(text_support='supported',materiality='material',source_association='supported')
                for key in inputs['questions']}},'development_replay','fixture','1',0,1,1)
        return ModelResponse({'observations':[self.select(inputs)]},'development_replay','fixture','1',0,1,1)


def chosen(inputs):
    passages=inputs['source_passages']
    primary=next(p for p in passages if p['excerpt'].startswith('Lunch'))
    supports=[next(p for p in passages if p['page']==page) for page in (2,3)]
    return {'dimension':'quantity','question':'Please confirm the Council quantity for this Year 1 true-up?',
            'source_ids':[p['source_id'] for p in [primary,*supports]]}


def run(repository, model, key='question-citations', source_pages=None):
    return extract_offer(model,source_pages or pages(),create_case(repository),repository=repository,operation_key=key)


def test_multiple_native_passages_cover_separate_term_and_customer_context(repository):
    model=Review(chosen);offer,attribution=run(repository,model)
    question=offer.observations[0]
    assert question.source.excerpt=='Lunch | 170 | 2 | Day | 180 | 61200'
    assert [s.model_dump() for s in question.supporting_sources]==[
        {'page':2,'excerpt':'Contract description: Year 1 true-up.'},
        {'page':3,'excerpt':'Prepared for: Authored Town Council.'}]
    validate_sources(offer,pages())
    assert offer.model_dump(exclude={'observations'})==extract_table_offer(pages()).model_dump(exclude={'observations'})
    assert len(model.calls)==2 and attribution['prompt_version']==REVIEW_VERSION=='commercial-review-v11-verified-question-batches'
    schema=model.calls[0].response_schema['$defs']['CommercialReviewQuestion']
    inputs=json.loads(model.calls[0].prompt.split('\n',1)[1])
    assert schema['properties']['source_ids']['items']['enum']==[p['source_id'] for p in inputs['source_passages']]
    assert 'source_ids' in schema['required'] and 'source_id' not in schema['properties']
    assert inputs['source_pages']==pages()
    assert 'every supplier/document factual premise' in model.calls[0].prompt


@pytest.mark.parametrize('change',['unknown','missing','empty','duplicate','too_many','old_field','invented_excerpt'])
def test_malformed_reference_selection_is_rejected_without_another_call(repository,change):
    def select(inputs):
        item=chosen(inputs)
        if change=='unknown':item['source_ids'].append('not-a-current-native-source')
        elif change=='missing':del item['source_ids']
        elif change=='empty':item['source_ids']=[]
        elif change=='duplicate':item['source_ids'].append(item['source_ids'][0])
        elif change=='too_many':item['source_ids']=['source_'+str(n) for n in range(1,10)]
        elif change=='old_field':item={'dimension':item['dimension'],'question':item['question'],'source_id':item['source_ids'][0]}
        else:item['source']={'page':2,'excerpt':'A model-authored replacement'}
        return item
    model=Review(select)
    with pytest.raises(ValueError):run(repository,model)
    assert len(model.calls)==1
    assert not repository.database.fetch_all('SELECT * FROM agent_analyses')
    assert not repository.database.fetch_all('SELECT * FROM quotations')
    assert not repository.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('source_ids',[['a'],list('abcdefgh')])
def test_reference_count_admits_one_through_eight_distinct_ids(source_ids):
    item=CommercialReviewQuestion(dimension='terms',question='Please confirm?',source_ids=source_ids)
    assert item.source_ids==source_ids


def test_eight_current_native_references_bind_without_truncation(repository):
    def select(inputs):
        return {'dimension':'terms','question':'Please confirm these quoted terms?',
                'source_ids':[p['source_id'] for p in inputs['source_passages'][:8]]}
    source_pages=[*pages(),{'page':4,'text':'Additional original contract context.','rows':[]}]
    model=Review(select);offer,_=run(repository,model,source_pages=source_pages)
    inputs=json.loads(model.calls[0].prompt.split('\n',1)[1])
    assert len(inputs['source_passages'])>=8
    refs=[offer.observations[0].source,*offer.observations[0].supporting_sources]
    assert [s.model_dump() for s in refs]==[{k:p[k] for k in ('page','excerpt')} for p in inputs['source_passages'][:8]]
    validate_sources(offer,source_pages)


def test_native_validation_rejects_duplicate_refs_even_on_an_already_typed_offer(repository):
    offer,_=run(repository,Review(chosen))
    offer.observations[0].supporting_sources.append(offer.observations[0].source)
    with pytest.raises(ValueError,match='same source passage twice'):validate_sources(offer,pages())


@pytest.mark.parametrize('mutation',['unknown_page','unknown_excerpt','changed_whitespace','duplicate_primary','duplicate_support','over_bound'])
def test_every_supporting_original_and_duplicate_is_validated(repository,mutation):
    offer,_=run(repository,Review(chosen));raw=offer.model_dump();item=raw['observations'][0]
    if mutation=='unknown_page':item['supporting_sources'][0]['page']=99
    elif mutation=='unknown_excerpt':item['supporting_sources'][0]['excerpt']='Invented contract'
    elif mutation=='changed_whitespace':item['supporting_sources'][0]['excerpt']='Contract  description: Year 1 true-up.'
    elif mutation=='duplicate_primary':item['supporting_sources'].append(deepcopy(item['source']))
    elif mutation=='duplicate_support':item['supporting_sources'].append(deepcopy(item['supporting_sources'][0]))
    else:item['supporting_sources']=[{'page':n,'excerpt':'Native source'} for n in range(2,10)]
    with pytest.raises(ValueError):validate_sources(CommercialOffer.model_validate(raw),pages())


def test_historical_single_source_payload_retains_primary_and_empty_supports():
    raw={'dimension':'terms','question':'Please confirm?', 'source':{'page':1,'excerpt':'Original clause'}}
    before=deepcopy(raw);item=CommercialObservation.model_validate(raw)
    assert raw==before and item.source.model_dump()==raw['source'] and item.supporting_sources==[]


def test_v4_review_remains_history_and_a_new_key_runs_current_review_once(client):
    client.app.state.flow.model=ReplayModelService({'commercial_review':{'observations':[]}})
    repo,actor,cid,base,doc,analysis=draft(client,method='ai')
    prior=saved_rows(repo,cid)[0];old_model=read_json(prior['model_json'])
    old_model['prompt_version']='commercial-review-v4-exact-source-questions'
    repo.database.execute('UPDATE agent_analyses SET model_json=? WHERE id=?',(json_text(old_model),analysis['id']))
    history=saved_rows(repo,cid);calls=repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,))
    payload={'capability':'comparison','method':'ai','document_id':doc,'supplier_id':analysis['supplier_id'],'request_key':'authored-advisory-review'}
    old=client.post(base+'/agents/commercial_intelligence/analyses',json=payload)
    assert old.status_code==201 and old.json()['is_stale'] is True
    assert saved_rows(repo,cid)==history
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,))==calls
    fresh=client.post(base+'/agents/commercial_intelligence/analyses',json={**payload,'request_key':'fresh-current-supporting-citations'})
    assert fresh.status_code==201 and fresh.json()['is_stale'] is False
    assert fresh.json()['model']['prompt_version']==REVIEW_VERSION
    assert fresh.json()['body']['assessment']['commercial_action']=='HOLD'
    assert len(repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,)))==len(calls)+1
    assert repo.database.fetch_one('SELECT body_json,model_json FROM agent_analyses WHERE id=?',(analysis['id'],))=={k:history[0][k] for k in ('body_json','model_json')}
    assert not repo.quotations(cid) and not repo.database.fetch_all('SELECT * FROM outbox')
