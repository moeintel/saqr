from copy import deepcopy

import pytest

from saqr.contracts.engagement import TurnSelection, NON_COMMITMENT
from saqr.language.engagement import compose,available_positions


POSITION=dict(id='target',action='request_revision',subject='Revised offer request',purpose='Request the approved commercial position',
              body=NON_COMMITMENT+'\n\nCould you offer AED 20 per item, with the original mandatory conditions unchanged?',max_uses=2)
PLAN=dict(positions=[POSITION],allow_source_questions=True,allow_reply_quotes=True,question_topics=['delivery','warranty'])
SLOTS=[{'message_id':'supplier-reply','excerpt':'Delivery is 12 days, subject to prior written site access.'}]


def draft(parts):return TurnSelection(decision='send',position_id=None,source_slots=[0],draft=parts)


def test_composed_negotiation_uses_exact_approved_value_and_source_clause():
    result=compose(PLAN,draft([{'kind':'position','position_id':'target'},
        {'kind':'question','source_slot':0,'topic':'delivery','question':'explain'}]),[POSITION],SLOTS)
    assert result['action']=='request_revision' and result['position_id']=='target'
    assert result['body'].startswith(NON_COMMITMENT+'\n\n')
    assert 'AED 20 per item' in result['body'] and '> '+SLOTS[0]['excerpt'] in result['body']
    assert 'Please explain the conditions and exclusions' in result['body']
    assert available_positions(PLAN,[{'position_id':'target'}])==[POSITION]
    assert available_positions(PLAN,[{'position_id':'target'},{'position_id':'target'}])==[]


def test_questions_only_cannot_invent_values_or_disclose_supplier_text_without_approval():
    plan={**PLAN,'allow_reply_quotes':False}
    result=compose(plan,draft([{'kind':'question','source_slot':0,'topic':'delivery','question':'complete_terms'}]),[],SLOTS)
    assert result['position_id'] is None and result['action']=='clarify_terms'
    assert '12' not in result['body'] and SLOTS[0]['excerpt'] not in result['body']
    assert 'complete delivery terms' in result['body']
    with pytest.raises(ValueError):
        TurnSelection.model_validate({'decision':'send','position_id':None,'source_slots':[0],
                                     'draft':[{'kind':'question','source_slot':0,'topic':'delivery','question':'explain','body':'We accept your offer.'}]})


@pytest.mark.parametrize('parts',[
    [{'kind':'position','position_id':'unapproved'}],
    [{'kind':'question','source_slot':0,'topic':'price','question':'confirm'}],
    [{'kind':'question','source_slot':1,'topic':'delivery','question':'explain'}],
    [{'kind':'position','position_id':'target'},{'kind':'position','position_id':'target'}],
    [{'kind':'question','source_slot':0,'topic':'delivery','question':'confirm'}]*2,
])
def test_unapproved_or_ambiguous_composition_is_rejected(parts):
    with pytest.raises(ValueError):compose(PLAN,draft(parts),[POSITION],SLOTS)


def test_whole_source_clause_is_not_cropped_to_fit_or_cleaned_for_delivery():
    for text in ['x'*4001,'Hidden \u202e contract text']:
        with pytest.raises(ValueError,match='safely quoted'):
            compose(PLAN,draft([{'kind':'question','source_slot':0,'topic':'delivery','question':'explain'}]),[],[{'message_id':'reply','excerpt':text}])
