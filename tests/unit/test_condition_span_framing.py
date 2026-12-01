"""Capacity framing preserves every exact clause and cannot swallow typed facts."""
import pytest
from saqr.language.extraction.commercial import _pack_unknown_conditions


def clauses(kind='other',percent=None):
    return [{'kind':kind,'text':f'Unclassified clause {i:03d}.','percent':percent,
             'source':{'page':1,'excerpt':f'Unclassified clause {i:03d}.'}} for i in range(101)]


def test_framing_keeps_every_clause_inside_exact_original_spans():
    original=clauses();text='\n'.join(c['text'] for c in original)
    packed,changed=_pack_unknown_conditions(original,[{'page':1,'text':text}])
    assert changed and len(packed)==100
    assert all(c['text'] in text and c['source']['excerpt']==c['text'] for c in packed)
    assert all(any(c['text'] in row['text'] for row in packed) for c in original)


def test_framing_cannot_cross_an_intervening_price_or_percentage():
    original=clauses();text=original[0]['text']+'\nVAT 5% on subtotal.\n'+'\n'.join(c['text'] for c in original[1:])
    packed,_=_pack_unknown_conditions(original,[{'page':1,'text':text}])
    assert packed[0]==original[0]
    assert all('VAT' not in row['text'] for row in packed)
    assert all(any(c['text'] in row['text'] for row in packed) for c in original)


@pytest.mark.parametrize('kind,percent',[('validity',None),('advance','5'),('other','5')])
def test_typed_or_percentage_conditions_are_not_packed(kind,percent):
    original=clauses(kind,percent);text='\n'.join(c['text'] for c in original)
    packed,changed=_pack_unknown_conditions(original,[{'page':1,'text':text}])
    assert not changed and packed==original and len(packed)==101
