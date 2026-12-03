"""Complete MIME text and explicit holds; no network or supplier actions."""
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
import hashlib

import pytest

from saqr.integrations.mailbox.mime import attachment_bytes, project
from saqr.integrations.mailbox.smtp_imap import incoming


def message(text, *, subtype='plain'):
    mail=EmailMessage(policy=policy.SMTP)
    mail['From']='supplier@example.test';mail['To']='buyer@example.test'
    mail['Message-ID']='<offer@example.test>';mail['In-Reply-To']='<request@example.test>'
    mail['Subject']='Revised quotation'
    mail.set_content(text,subtype=subtype,charset='utf-8')
    return mail


def read(mail):
    return incoming(mail.as_bytes(),maximum=262144,expected_sender='supplier@example.test',
                    own_address='buyer@example.test',reply_ids=['<request@example.test>'])


def test_simple_html_preserves_amounts_negation_and_every_table_cell_without_network():
    mail=message('<html><body><p>AED 1,200.50 &amp; tax.</p><table><tr><th>Quantity</th><th>Unit</th></tr><tr><td>12</td><td>each</td></tr></table><p>Installation is not included.</p></body></html>',subtype='html')
    source=read(mail)
    assert not source['source_review_required']
    assert 'AED 1,200.50 & tax.' in source['text']
    assert source['text'].split()==['AED','1,200.50','&','tax.','Quantity','Unit','12','each','Installation','is','not','included.']
    assert source['mime']['complete_inventory'] and source['mime']['parts'][0]['media_type']=='text/html'
    assert source['sha256']==hashlib.sha256(mail.as_bytes()).hexdigest()


def test_agreeing_alternatives_keep_exact_plain_body_and_conflicting_terms_are_held():
    mail=message('AED 100 per item.\nDelivery is not included.')
    mail.add_alternative('<p>AED 100 per item.</p><p>Delivery is not included.</p>',subtype='html')
    assert read(mail)['text']=='AED 100 per item.\r\nDelivery is not included.\r\n'
    assert len(read(mail)['mime']['parts'])==2
    mail.get_payload()[1].set_content('<p>AED 100 per item.</p><p>Delivery is included.</p>',subtype='html')
    changed=read(mail)
    assert changed['source_review_required'] and changed['text'] is None
    assert 'disagree' in changed['review_reason']


@pytest.mark.parametrize('html',[
    '<p style="display:none">Not included</p><p>Included</p>',
    '<p>Price</p><img src="https://private.example.test/terms">',
    '<p>Price</p><script>hiddenTerms()</script>',
    '<a href="https://example.test/terms">Standard terms</a>',
    '<p><s>AED 100</s> AED 200</p>',
    '<p>AED 10<sup>2</sup></p>',
    '<p>Price<!-- extra exclusions --></p>',
    '<p>Unclosed amount AED 100',
    '<table><tr><td>AED 100</tr></td></table>',
])
def test_uncertain_html_never_becomes_an_automatic_reply_source(html):
    source=read(message(html,subtype='html'))
    assert source['source_review_required'] and source['text'] is None


def test_attachment_inventory_and_exact_part_bytes_keep_same_named_revisions_distinct():
    mail=message('See both complete revised offers. They have different terms.')
    first=b'%PDF fixture one\x00exact original'
    second=b'%PDF fixture two\x00different original'
    for data in (first,second):mail.add_attachment(data,maintype='application',subtype='pdf',filename='offer.pdf')
    source=read(mail)
    assert source['source_review_required'] and source['text'] is None
    parts=[part for part in source['mime']['parts'] if part['attachment']]
    assert [part['filename'] for part in parts]==['offer.pdf','offer.pdf']
    assert parts[0]['sha256']!=parts[1]['sha256']
    parsed=BytesParser(policy=policy.default).parsebytes(mail.as_bytes())
    assert [attachment_bytes(parsed,part['path']) for part in parts]==[first,second]
    with pytest.raises(ValueError,match='Only a retained attachment'):attachment_bytes(parsed,'1')
    with pytest.raises(KeyError):attachment_bytes(parsed,'99')


def test_no_hidden_part_truncation_or_ambiguous_mixed_body_promotion():
    mail=message('First body')
    mail.make_mixed()
    mail.attach(message('Second body'))
    source=read(mail)
    assert source['source_review_required'] and source['text'] is None
    assert 'non-alternative' in source['review_reason']
    for _ in range(40):mail.attach(message('Further complete body'))
    source=read(mail)
    assert source['source_review_required'] and not source['mime']['complete_inventory']
    assert source['mime']['parts']==[]


def test_malformed_transfer_and_duplicate_mime_headers_are_not_decoded_as_facts():
    raw=message('Fixture body').as_bytes().replace(b'Content-Transfer-Encoding: 7bit',b'Content-Transfer-Encoding: unknown')
    source=project(BytesParser(policy=policy.default).parsebytes(raw))
    assert 'Unsupported MIME transfer' in source['reason'] and source['text'] is None
    raw=message('Fixture body').as_bytes().replace(b'Content-Transfer-Encoding: 7bit',b'Content-Transfer-Encoding: base64')
    source=project(BytesParser(policy=policy.default).parsebytes(raw))
    assert source['reason'] and source['text'] is None
    raw=message('Fixture body').as_bytes().replace(b'Content-Type:',b'Content-Type: text/html\r\nContent-Type:',1)
    source=project(BytesParser(policy=policy.default).parsebytes(raw))
    assert 'Duplicate MIME' in source['reason'] and source['text'] is None
