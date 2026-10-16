"""Retrieval retains exact essential evidence and removes repeated metadata."""
import pytest
from saqr.workflows.research_retrieval import select_passages
from saqr.workflows.research_methods import evidence_packet, evidence_reference
from conftest import create_case


def source(id='current', **updates):
    return {'id':id,'type':'page','url':'https://example.com','title':'Current services',
        'text':'Conditions apply.\n\nPhotography is available only after confirmation.\n\nValid through October 2026.',
        'original_text':'Unneeded duplicate metadata '*2000, **updates}


def test_selection_pins_conditions_omits_duplicate_metadata_and_keeps_original(repository):
    case = create_case(repository); page = source()
    pinned = {'source_id':page['id'],'passage':'Photography is available only after confirmation.'}
    selected = select_passages(repository.database,case,[page],'Photography',limit=1,pinned=[pinned,pinned])
    assert selected[0]['text'] == pinned['passage']
    assert 'original_text' not in selected[0]
    assert page['original_text'] and selected[0]['evidence_ref'] == evidence_reference(page,pinned['passage'])
    packet = evidence_packet(page,pinned['passage'])
    assert packet['context'] == page['text'] # dates and preceding conditions survive


def test_new_source_text_changes_reference_and_expired_evidence_cannot_be_pinned(repository):
    case = create_case(repository); page = source()
    ref = evidence_reference(page,'Photography')
    assert ref != evidence_reference({**page,'text':page['text']+' New condition.'},'Photography')
    with pytest.raises(ValueError,match='missing or stale'):
        select_passages(repository.database,case,[source(expired=True)],'Photography',pinned=[{'source_id':'current','passage':'Photography'}])
    with pytest.raises(ValueError,match='current exact'):
        evidence_packet(source(valid_until='2000-01-01'),'Photography')


def test_permitted_collection_is_the_only_search_scope(repository):
    case = create_case(repository)
    hidden = source('hidden',text='Secret special services')
    select_passages(repository.database,case,[hidden],'Secret')
    result = select_passages(repository.database,case,[source()],'Secret')
    assert {item['id'] for item in result} == {'current'}
