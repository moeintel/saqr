import pytest

from saqr.workflows.research_subject import validate_subject, validate_items


@pytest.mark.parametrize('message,subject,expected', [
    ('We have an event and need branded cupcakes, pens, and shirts.',
     'branded cupcakes, pens, and shirts', 'branded cupcakes pens and shirts'),
    ('The office is growing; we need warehouse shelving urgently.', 'warehouse shelving', 'warehouse shelving'),
    ('We need mugs. Can you help?', 'mugs', 'mugs'),
])
def test_subject_is_a_short_literal_public_phrase(message,subject,expected):
    assert validate_subject(message,subject)==expected


@pytest.mark.parametrize('message,subject', [
    ('We need mugs for my client', 'mugs'),
    ('Confidential: we need branded shirts', 'branded shirts'),
    ('Need mugs; account 123456', 'mugs'),
    ('Need mugs; name@example.org', 'mugs'),
    ('Need mugs under AED 500', 'mugs'),
    ('We need mugs', 'laptops'),
    ('We need branded pens and red mugs', 'branded mugs'),
    ('hey how r u', 'how r u'),
])
def test_subject_cannot_invent_or_bypass_public_query_privacy(message,subject):
    with pytest.raises(ValueError):
        validate_subject(message,subject)


def test_item_plan_preserves_the_complete_literal_product_list():
    original='We urgently need branded cupcakes, pens, and shirts.'
    assert validate_items(original,'branded cupcakes pens and shirts',['branded cupcakes','pens','shirts']) == [
        'branded cupcakes','pens','shirts']


@pytest.mark.parametrize('items', [
    ['branded cupcakes','pens'], ['branded cupcakes','laptops','shirts'],
    ['shirts','pens','branded cupcakes'], ['branded cupcakes','pens','pens','shirts'],
])
def test_item_plan_rejects_dropped_invented_reordered_and_duplicate_items(items):
    with pytest.raises(ValueError):
        validate_items('We need branded cupcakes, pens, and shirts.','branded cupcakes pens and shirts',items)


@pytest.mark.parametrize('before,after,accept', [
    (['photograpers'], ['photographers'], True),
    (['hsirts','labels'], ['shirts','labels'], True),
    (['interpeters'], ['interpreters'], True),
    (['cordless drils'], ['cordless drills'], True),
    (['laptops'], ['printers'], False),
    (['service'], ['service private'], False),
    (['hsirts','labels'], ['shirts'], False),
    (['hsirts','labels'], ['labels','shirts'], False),
    (['R6'], ['R7'], False),
    (['filters'], ['filters@example.org'], False),
])
def test_search_spelling_is_a_bounded_proposal(before,after,accept):
    from saqr.workflows.research_subject import checked_spelling
    assert bool(checked_spelling(before,after)) == accept


def test_search_language_and_scope_stay_item_specific():
    from saqr.workflows.research_subject import routed_items
    from saqr.workflows.research_web_search import item_query
    assert item_query('technicians','onsite','Ajman')=='technicians Ajman services'
    assert item_query('editors','service','UAE')=='editors UAE services'
    assert item_query('labels','product','Dubai')=='labels Dubai suppliers'
    assert item_query('private labels','service','Dubai') is None
    assert item_query('interpreters','booking','Dubai',occasion=True)=='event interpreters Dubai'
    assert routed_items({'subject':'branded cups and waiters','items':['branded cups','waiters'],
                         'kinds':['product','booking']})==['branded cups','waiters']


def test_relative_day_uses_original_dubai_turn_and_preserves_literal_word():
    from saqr.workflows.research_event import schedule
    stamp='2026-12-30T20:45:00+00:00'
    assert schedule('Tomorrow',stamp)=={'date':'1 January 2027','date_passage':'Tomorrow','deferred':False}
    assert schedule('today',stamp)['date']=='31 December 2026'
    for ambiguous in ['not tomorrow','today or tomorrow','day after tomorrow','maybe tomorrow',
                      'tomorrow will not work','tomorrow or 12 December 2026']:
        assert schedule(ambiguous,stamp) is None


def test_hours_distinguish_item_counts_from_a_time_range():
    from saqr.workflows.research_event import has_hours
    assert not has_hours('We need 2 to 4 technicians tomorrow')
    assert not has_hours('2-3 staff', reply=True)
    assert has_hours('From 9 to 12 in Dubai')
    assert has_hours('Dubai 4–8', reply=True)
    assert has_hours('2-3 staff 13:00 to 17:00')


def test_one_word_admission_and_passages_need_the_actual_item():
    from types import SimpleNamespace
    from saqr.workflows.case_web_sources import discovery_terms, discovery_source_text
    from saqr.workflows.research_online import _service_passage
    terms = discovery_terms(SimpleNamespace(terms=['interpreters'], purchase='interpreters'))
    assert terms == ['interpreters']
    assert discovery_source_text({'text':'Discounts on microphones.'},terms) is None
    assert discovery_source_text({'text':'Rent audio equipment for meetings.'},[]) is None
    for line in ['We sell recording equipment for interpreters.', 'We do not offer interpreters for events.']:
        assert not _service_passage(line,terms,'Test',required=terms)
    line = 'We provide qualified interpreters for events.'
    assert _service_passage(line,terms,'Test',required=terms)==line


def test_distributed_evidence_is_quoted_as_fragments_without_inventing_a_product():
    from saqr.workflows.research_online import _partial_excerpts
    terms = ['ergonomic','office','chairs','with','adjustable','armrests']
    text = 'Ergonomic office chairs\nAdjustable armrests\nSeparate options'
    assert _partial_excerpts(text,terms)==['Ergonomic office chairs','Adjustable armrests']
    assert not _partial_excerpts('Equipment for photographers', ['photographers'])
    assert not _partial_excerpts('We do not sell ergonomic office chairs with adjustable armrests.',terms)
    assert not _partial_excerpts('Office chairs\nAdjustable height',terms)
    assert _partial_excerpts('Insulated water bottles\nLeakproof steel lids', ['insulated','bottles','steel','lids'])


def test_page_starting_rate_requires_named_topic_and_retains_the_whole_condition():
    from saqr.integrations.search.supplier_preview import published_rate_note
    note='Interpreter packages start from AED 800 for a 2-hour session plus travel.'
    assert published_rate_note('Other packages from AED 45.\n'+note,['interpreters'])==note
    assert published_rate_note('Tutors start at GBP 30 per hour.', ['tutors'])=='Tutors start at GBP 30 per hour.'
    assert not published_rate_note('Delivery fee from USD 17.', ['interpreters'])
    assert not published_rate_note('Prices available\nRelated products\nInterpreters from AED 80.', ['interpreters'])
    assert not published_rate_note('Interpreter packages were formerly available from AED 75.', ['interpreters'])
