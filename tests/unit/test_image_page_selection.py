"""Explicit image-page selection is finite and unambiguous."""
import pytest

from saqr.integrations.documents.parser import UnsupportedDocument, parse_image_pages


def test_explicit_image_pages_parse_only_a_finite_positive_unique_list():
    assert parse_image_pages('') == ()
    assert parse_image_pages(' 7, 2,20 ') == (7, 2, 20)
    assert parse_image_pages(','.join(map(str, range(1, 21)))) == tuple(range(1, 21))


@pytest.mark.parametrize('value', [None, 1, '0', '-1', '01', '1.0', '1-3', '1,,2',
                                  '1,', '1,1', '١', ','.join(map(str, range(1, 22)))])
def test_explicit_image_pages_reject_ambiguous_or_unbounded_selection(value):
    with pytest.raises(UnsupportedDocument):
        parse_image_pages(value)

