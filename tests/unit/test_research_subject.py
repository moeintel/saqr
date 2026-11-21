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
