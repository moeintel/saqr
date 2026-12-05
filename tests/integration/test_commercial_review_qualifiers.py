"""The review successor retains complete qualifiers without changing financial facts."""
import json
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from conftest import create_case
from integration.test_commercial_intelligence import table_pages, TEXT, offer as plain_offer
from integration.test_commercial_question_citations import Review
from unit.test_offer_source_frames import package
from saqr.language.extraction.commercial import REVIEW_VERSION, extract_offer, extract_table_offer, validate_sources
from saqr.model_service.service import ModelResponse, ReplayModelService


TRIGGER='Settlement is due on acceptance/release, unless an agreed exception applies.'
CONDITION='The adjustment applies only if the stated requirement is met; otherwise the original terms remain unchanged.'


def test_current_request_preserves_ambiguous_triggers_and_source_visibility_limits(repository):
    pages=[*table_pages(),{'page':2,'rows':[],'text':'\n'.join([
        TRIGGER,CONDITION,'A referenced illustration contains additional specifications.'])}]
    def select(inputs):
        refs=[next(p['source_id'] for p in inputs['source_passages'] if clause in p['excerpt'])
              for clause in (TRIGGER,CONDITION)]
        return {'dimension':'terms','question':'Please clarify these stated triggers and exceptions: "'+TRIGGER+'" "'+CONDITION+'"',
                'source_ids':list(dict.fromkeys(refs))}
    model=Review(select)
    offer,attribution=extract_offer(model,pages,create_case(repository),repository=repository,operation_key='complete-qualified-review')
    assert len(model.calls)==1 and attribution['prompt_version']==REVIEW_VERSION=='commercial-review-v7-current-table-context'
    request=model.calls[0];instruction,encoded=request.prompt.split('\n',1);inputs=json.loads(encoded)
    assert inputs['source_pages']==pages
    for term in ['condition','exception','trigger','deadline','alternative']:
        assert term in instruction
    assert 'Do not narrow, broaden or resolve ambiguous source wording' in instruction
    assert 'quote the complete relevant wording or ask for clarification without asserting a paraphrased term' in instruction
    assert 'Never infer that the original document lacks information merely because it is absent from the machine text' in instruction
    assert 'ask for clarification without asserting their absence from the original document' in instruction
    # No supplier, example quotation or known development phrase is a special rule.
    for example in ['Year 1','Grassguard','delivery/installation','Brown','Sovereign']:
        assert example not in instruction
    schema=request.response_schema
    assert set(schema['properties'])=={'observations'}
    ids=schema['$defs']['CommercialReviewQuestion']['properties']['source_ids']
    assert ids['minItems']==1 and ids['maxItems']==8
    assert ids['items']['enum']==[p['source_id'] for p in inputs['source_passages']]
    observation=offer.observations[0]
    sources=[observation.source,*observation.supporting_sources]
    for clause in (TRIGGER,CONDITION):
        assert clause in observation.question
        assert any(clause in source.excerpt for source in sources)
    validate_sources(offer,pages)
    assert offer.model_dump(exclude={'observations'})==extract_table_offer(pages).model_dump(exclude={'observations'})


def test_native_operational_clock_and_existing_grouping_are_explicit_review_context(repository,monkeypatch):
    import saqr.language.extraction.commercial as commercial
    pages=package();before=deepcopy(pages);fallback=extract_table_offer(pages)
    now=datetime(2032,2,3,4,5,6,tzinfo=UTC)
    monkeypatch.setattr(commercial,'clock',lambda:now)
    def select(inputs):
        source=next(p for p in inputs['source_passages'] if 'Exercise bundle:' in p['excerpt'])
        return {'dimension':'need','question':'Please confirm this package meets the intended buyer need?',
                'source_ids':[source['source_id']]}
    model=Review(select)
    result,attribution=extract_offer(model,pages,create_case(repository),repository=repository,operation_key='native-current-table-context')
    request=model.calls[0];instruction,encoded=request.prompt.split('\n',1);inputs=json.loads(encoded)
    assert len(model.calls)==1 and attribution['prompt_version']==REVIEW_VERSION
    assert inputs['as_of_utc']==now.isoformat()
    assert inputs['native_table_lines']==[line.model_dump(mode='json') for line in fallback.lines]
    parent=next(line for line in inputs['native_table_lines'] if line['description']=='Exercise bundle:')
    children=[line for line in inputs['native_table_lines'] if line['parent_id']==parent['id']]
    assert len(children)==3 and all(line['unit_rate'] is None and line['quoted_total'] is None for line in children)
    assert parent['quoted_total']=='600.00' and parent['unit_rate'] is None
    assert inputs['source_pages']==before==pages
    assert now.isoformat() not in json.dumps(inputs['source_pages'])
    assert 'not a source issue date' in instruction and 'must never fill an unknown source date' in instruction
    assert 'not original truth, buyer approval or financial eligibility' in instruction
    assert 'if original source passages show a real conflict, cite them' in instruction
    assert 'Treat past deadlines as historical' in instruction
    assert result.model_dump(exclude={'observations'})==fallback.model_dump(exclude={'observations'})
    assert request.response_schema['$defs']['CommercialReviewQuestion']['properties']['source_ids']['items']['enum']==[p['source_id'] for p in inputs['source_passages']]


def test_non_table_extraction_receives_no_new_clock_or_parsed_context(repository,monkeypatch):
    import saqr.language.extraction.commercial as commercial
    pages=[{'page':1,'text':TEXT,'rows':[]}]
    assert not extract_table_offer(pages).lines
    monkeypatch.setattr(commercial,'clock',lambda:pytest.fail('Only explicit-table review needs the new context'))
    class Capture(ReplayModelService):
        def complete(self,request):
            self.request=request
            return ModelResponse(plain_offer(),'development_replay','fixture','1',0,1,1)
    model=Capture({})
    result,attribution=extract_offer(model,pages,create_case(repository),repository=repository,operation_key='unchanged-non-table-context')
    inputs=json.loads(model.request.prompt.split('\n',1)[1])
    assert set(inputs)=={'buyer_requirements','open_buyer_questions','buyer_instruction','source_pages','supplier_conditions_to_retain'}
    assert inputs['source_pages']==pages
    assert model.request.task=='commercial_extraction' and attribution['prompt_version']=='commercial-extraction-v3-shared-pages'
    validate_sources(result,pages)
