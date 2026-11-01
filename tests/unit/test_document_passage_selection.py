"""Native source ranges retain literal text and own identities and controls."""
import pytest

from saqr.workflows.document_preparation import passage_units, passage_proposal


def example():
    text = 'Fixed items\n\t\tProvide Arabic–English coverage.\n\t\tKeep the original files.\n'
    packet = {'segment_id':'segment_example','start':0,'text':text,
              'sources':[{'kind':'document','id':'document_example','page':None,'passage':text}]}
    units = passage_units(packet)
    content = {'facts':[{'start_ref':'p2','end_ref':'p3','label':'Coverage and files',
                         'role':'mandatory_requirement'}],
               'reviewed_segments':['segment_example']}
    return packet, units, content


def test_native_value_and_citation_preserve_bullet_whitespace_without_model_copying():
    packet, units, content = example()
    fact = passage_proposal(content, units).facts[0]
    expected = 'Provide Arabic–English coverage.\n\t\tKeep the original files.'
    assert fact.value == fact.sources[0].passage == expected
    assert expected in packet['sources'][0]['passage']
    assert fact.sources[0].id == 'document_example' and fact.sources[0].page is None
    assert fact.requirement.value == expected and fact.requirement.operator == 'contains'
    assert fact.origin == 'document_extraction' and fact.state == 'proposed'
    assert fact.key == passage_proposal(content, units).facts[0].key


def test_independent_sentences_in_one_paragraph_have_distinct_exact_ranges():
    text='Provide sound. Branded venue signage. Provide cooling; retain 3.5 m clearance.'
    packet={'segment_id':'paragraph','start':0,'text':text,
            'sources':[{'kind':'document','id':'document_sentences','page':None,'passage':text}]}
    units=passage_units(packet)
    assert [u['passage'] for u in units.values()]==[
        'Provide sound.','Branded venue signage.','Provide cooling;','retain 3.5 m clearance.']
    assert all(text[u['start']:u['end']]==u['passage'] for u in units.values())
    content={'facts':[{'start_ref':ref,'end_ref':ref,'label':f'Condition {i}',
                      'role':'mandatory_requirement'} for i,ref in enumerate(units)],
             'reviewed_segments':['paragraph']}
    facts=passage_proposal(content,units).facts
    assert len({f.key for f in facts})==4
    # Relabelling the same exact rule must still expose a duplicate identity.
    content['facts'].append({**content['facts'][0],'label':'Different wording'})
    duplicate=passage_proposal(content,units).facts
    assert duplicate[0].key==duplicate[-1].key


@pytest.mark.parametrize('first,last', [('p999','p3'),(' p2 ','p3'),('P2','p3'),('p3','p2')])
def test_unknown_normalized_or_reversed_selection_is_rejected(first,last):
    _, units, content = example()
    content['facts'][0].update(start_ref=first,end_ref=last)
    with pytest.raises(ValueError,match='unknown, reversed'):
        passage_proposal(content,units)


@pytest.mark.parametrize('override', ['value','sources','key','origin','state','requirement'])
def test_model_cannot_replace_native_data_fields(override):
    _, units, content = example()
    content['facts'][0][override] = 'invented'
    with pytest.raises(ValueError):passage_proposal(content,units)


def test_cross_source_and_non_target_ranges_cannot_rebind_provenance():
    packet,_,content=example()
    packet['sources'].insert(0,{'kind':'goal','id':'goal_example','page':None,'passage':'Buyer goal'})
    units=passage_units(packet)
    content['facts'][0].update(start_ref='p1',end_ref='p3')
    with pytest.raises(ValueError):passage_proposal(content,units)
    content['facts'][0].update(start_ref='p1',end_ref='p1')
    with pytest.raises(ValueError):passage_proposal(content,units)


def test_oversized_ranges_are_rejected_and_catalog_retains_the_tail():
    packet,_,content=example();text='A'*3000+' ORIGINAL TAIL'
    packet['text']=packet['sources'][0]['passage']=text
    units=passage_units(packet)
    assert list(units.values())[-1]['passage'].endswith('ORIGINAL TAIL')
    content['facts'][0].update(start_ref='p1',end_ref='p2')
    with pytest.raises(ValueError,match='bounds'):passage_proposal(content,units)


@pytest.mark.parametrize('purpose,kind,blocks,deferrable', [
    ('availability','clarification',['check_availability'],True),
    ('affordability','clarification',['check_affordability'],True),
    ('requirements','constraint_confirmation',['qualify_supplier','draft_outreach','compare_offers'],False),
    ('operations','operational_approval',['qualify_supplier','draft_outreach','compare_offers'],False),
])
def test_question_intent_uses_native_policy_without_buyer_confirmation(purpose,kind,blocks,deferrable):
    _,units,content=example()
    content['facts'][0].update(role='buyer_unknown',
        question={'text':'Please confirm the working timing.',
                  'reason':'The source explicitly leaves this unconfirmed.','purpose':purpose})
    proposal=passage_proposal(content,units);question=proposal.questions[0];fact=proposal.facts[0]
    assert (question.kind,question.blocks,question.deferrable)==(kind,blocks,deferrable)
    assert question.fact_key==fact.key and fact.state=='unknown' and fact.value is None


def test_unknowns_need_a_question_and_models_cannot_override_its_controls():
    _,units,content=example();content['facts'][0].update(role='buyer_unknown')
    with pytest.raises(ValueError,match='linked material question'):passage_proposal(content,units)
    content['facts'][0]['question']={'text':'Confirm wording.','reason':'Review required.',
                                    'purpose':'availability','deferrable':True}
    with pytest.raises(ValueError):passage_proposal(content,units)


def test_requirement_classification_must_be_explicit_not_a_silent_default():
    _,units,content=example();content['facts'][0].pop('role')
    with pytest.raises(ValueError):passage_proposal(content,units)


def test_one_source_range_can_describe_a_requirement_and_a_separate_unknown():
    _,units,content=example();known=dict(content['facts'][0])
    unknown={**known,'role':'buyer_unknown','label':'Unconfirmed timing',
             'question':{'text':'When will this happen?','reason':'The source states timing is unconfirmed.','purpose':'availability'}}
    content['facts'].append(unknown)
    result=passage_proposal(content,units)
    assert result.facts[0].key!=result.facts[1].key
    assert result.facts[0].sources==result.facts[1].sources
    assert result.questions[0].fact_key==result.facts[1].key


@pytest.mark.parametrize('number,unit,accepted',[(3,'years',True),(2,'years',False),(30,'years',False),(-3,'years',False),(3,'months',False)])
def test_numeric_thresholds_keep_their_exact_number_unit_and_native_comparison(number,unit,accepted):
    text='At least 3 years of continuous trading under the current legal entity.'
    packet={'segment_id':'numeric_segment','start':0,'text':text,
            'sources':[{'kind':'document','id':'document_numeric','page':None,'passage':text}]}
    units=passage_units(packet)
    content={'facts':[{'start_ref':'p1','end_ref':'p1','label':'Trading history',
        'role':'mandatory_requirement','value_type':'number',
        'number':number,'unit':unit,'operator':'gte'}],'reviewed_segments':['numeric_segment']}
    if not accepted:
        with pytest.raises(ValueError,match='exact source number'):passage_proposal(content,units)
    else:
        fact=passage_proposal(content,units).facts[0]
        assert fact.value==3 and fact.requirement.value==3 and fact.requirement.operator=='gte'
        assert fact.requirement.unit=='years' and fact.sources[0].passage==text
        assert fact.state=='proposed'

@pytest.mark.parametrize('role,accepted',[('buyer_fact',True),('mandatory_requirement',False),('preferred_requirement',False)])
def test_context_quantity_does_not_invent_a_supplier_matching_unit(role,accepted):
    text='Planning allocation: 250 graduates.'
    packet={'segment_id':'planning','start':0,'text':text,
            'sources':[{'kind':'document','id':'document_plan','page':None,'passage':text}]}
    content={'facts':[{'start_ref':'p1','end_ref':'p1','label':'Planning allocation','role':role,
                      'value_type':'number','number':250,'operator':'equals'}], 'reviewed_segments':['planning']}
    if accepted:
        fact=passage_proposal(content,passage_units(packet)).facts[0]
        assert fact.value==250 and fact.requirement is None and fact.sources[0].passage==text
    else:
        with pytest.raises(ValueError,match='exact source number'):passage_proposal(content,passage_units(packet))
