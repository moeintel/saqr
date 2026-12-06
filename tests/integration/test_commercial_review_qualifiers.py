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
    assert len(model.calls)==2 and attribution['prompt_version']==REVIEW_VERSION=='commercial-review-v11-verified-question-batches'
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
    assert len(model.calls)==2 and attribution['prompt_version']==REVIEW_VERSION
    assert inputs['as_of_utc']==now.isoformat()
    assert inputs['native_table_lines']==[line.model_dump(mode='json') for line in fallback.lines]
    assert inputs['native_unresolved']==fallback.unresolved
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
    assert model.request.task=='commercial_extraction' and attribution['prompt_version']=='commercial-extraction-v4-verified-questions'
    validate_sources(result,pages)


def test_zero_questions_preserves_the_complete_table_and_reader_flags_without_case_promotion(repository):
    pages=[*package(),{'page':2,'rows':[],'text':TRIGGER+'\n'+CONDITION}]
    before=deepcopy(pages);fallback=extract_table_offer(pages);case_id=create_case(repository)
    prior={table:repository.database.fetch_all('SELECT * FROM '+table) for table in ('quotations','evidence','outbox')}
    class NoQuestions(ReplayModelService):
        def __init__(self):super().__init__({'commercial_review':{'observations':[]}});self.calls=[]
        def complete(self,request):
            self.calls.append(request)
            return super().complete(request)
    model=NoQuestions()
    result,attribution=extract_offer(model,pages,case_id,repository=repository,operation_key='no-material-question')
    assert len(model.calls)==1 and attribution['prompt_version']==REVIEW_VERSION
    instruction,encoded=model.calls[0].prompt.split('\n',1);inputs=json.loads(encoded)
    assert fallback.unresolved and inputs['native_unresolved']==fallback.unresolved
    assert result.model_dump()==fallback.model_dump() and result.observations==[]
    assert inputs['source_pages']==before==pages
    assert set(model.calls[0].response_schema['properties'])=={'observations'}
    assert model.calls[0].response_schema['properties']['observations']['maxItems']==4
    assert 'Prefer zero to two questions' in instruction and 'empty observations array' in instruction
    assert '15 to 35' not in instruction and 'quota across dimensions' in instruction
    assert 'skip flags resolved there' in instruction and 'financial-eligibility boilerplate' in instruction
    assert 'An issue unknown to the reader is not necessarily absent from the original' in instruction
    for table,rows in prior.items():assert repository.database.fetch_all('SELECT * FROM '+table)==rows


def test_uncertain_column_association_can_be_reviewed_without_guessing_an_item(repository):
    # A flattened page lists two headings before an unnamed adverse clause.
    # The exact broad citation cannot establish the clause's product owner.
    caveat='This equipment has an unresolved certification limitation; see the original product specification.'
    pages=[*package(),{'page':2,'rows':[],'text':'Specification\nBalance frame\nRotating trainer\n'+caveat}]
    before=deepcopy(pages);fallback=extract_table_offer(pages)
    question='Which quoted item does this complete specification caveat apply to, and can you provide a readable current specification?'
    def select(inputs):
        source=next(p for p in inputs['source_passages'] if caveat in p['excerpt'])
        return {'dimension':'need','question':question,'source_ids':[source['source_id']]}
    model=Review(select)
    result,attribution=extract_offer(model,pages,create_case(repository),repository=repository,operation_key='uncertain-column-association')
    instruction,encoded=model.calls[0].prompt.split('\n',1)
    assert 'Never assign an unnamed clause to a product from heading proximity or flattened reading order' in instruction
    assert 'do not name a guessed item or re-ask an explicit inclusion' in instruction
    assert 'Do not invent package labels for separate summaries or cost headings' in instruction
    assert json.loads(encoded)['source_pages']==before==pages
    assert result.observations[0].question==question
    assert caveat in result.observations[0].source.excerpt
    assert result.model_dump(exclude={'observations'})==fallback.model_dump(exclude={'observations'})
    assert len(model.calls)==2 and attribution['prompt_version']==REVIEW_VERSION
    validate_sources(result,pages)


@pytest.mark.parametrize('topic',['payment','historical_schedule'])
def test_direct_decision_questions_retain_complete_conditional_context_without_a_terms_recap(repository,topic):
    clauses={
        'payment':('An advance of 20% is due on acceptance; the remainder is due after receipt unless an agreed exception applies.',
                   'The reduced offer ceases to apply if either payment condition is not met.'),
        'historical_schedule':('If selected, work cannot begin before autumn 2020; the requested completion date is 30 November 2020.',
                               'The schedule also depends on approval and site access.')}
    question={'payment':'Do the complete cited payment conditions fit your purchasing requirements?',
              'historical_schedule':'Please provide current pricing, validity and a schedule with all applicable conditions.'}[topic]
    pages=[*table_pages(),{'page':2,'rows':[],'text':'\n'.join(clauses[topic])}]
    before=deepcopy(pages);fallback=extract_table_offer(pages)
    def select(inputs):
        refs=[next(p['source_id'] for p in inputs['source_passages'] if clause in p['excerpt']) for clause in clauses[topic]]
        assert inputs['native_unresolved']==fallback.unresolved
        return {'dimension':'terms','question':question,'source_ids':list(dict.fromkeys(refs))}
    model=Review(select)
    result,_=extract_offer(model,pages,create_case(repository),repository=repository,operation_key='direct-decision-'+topic)
    observation=result.observations[0];sources=[observation.source,*observation.supporting_sources]
    assert observation.question==question and len(model.calls)==2
    for clause in clauses[topic]:assert any(clause in source.excerpt for source in sources)
    assert result.model_dump(exclude={'observations'})==fallback.model_dump(exclude={'observations'})
    assert pages==before
    validate_sources(result,pages)
