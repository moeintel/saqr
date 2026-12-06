"""Original bytes and the chosen reading remain bound to native source review."""
from pathlib import Path
from contextlib import contextmanager

import pytest

from integration.test_document_coverage import prepared_case, payload
from saqr.storage.database import read_json, json_text


def test_original_download_returns_only_the_current_retained_case_file(client):
    _, case, document, content = prepared_case(client, constructed=True)
    url = f'/api/cases/{case}/documents/{document}/original'
    result = client.get(url)
    assert result.status_code == 200, result.text
    assert result.content == content.encode()
    assert result.headers['cache-control'] == 'no-store'
    assert 'attachment' in result.headers['content-disposition']
    assert result.headers['x-content-type-options'] == 'nosniff'
    projected = client.get(f'/api/cases/{case}/documents/{document}').json()
    assert projected['original_url'] == url and 'storage_path' not in projected
    assert client.get(f'/api/cases/{case}/documents/document_unknown/original').status_code == 404


def test_changed_original_is_withheld_without_exposing_its_path(client):
    _, case, document, _ = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    row = repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?', (document,))
    Path(row['storage_path']).write_bytes(b'Changed after the retained source hash')
    result = client.get(f'/api/cases/{case}/documents/{document}/original')
    assert result.status_code == 409, result.text
    assert row['storage_path'] not in result.text and 'Changed after' not in result.text


def test_a_different_reading_invalidates_text_review_without_erasing_it(client):
    _, case, document, _ = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    url = f'/api/cases/{case}/working-brief/document-coverage'
    before = client.get(url).json()
    assert client.post(url, json=payload(before)).status_code == 200
    assert client.get(url).json()['complete']
    row = repo.database.fetch_one('SELECT pages_json FROM documents WHERE id=?', (document,))
    pages = read_json(row['pages_json'])
    # The same displayed words do not prove that a changed reading was reviewed.
    pages[0]['reading'] = {'method': 'native_pdf', 'image_text': 'not_read',
                           'original_review_required': True}
    repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?', (json_text(pages), document))
    after = client.get(url).json()
    assert not after['complete'] and after['basis'] != before['basis']
    saved = repo.database.fetch_all('SELECT basis FROM document_coverage_reviews WHERE case_id=?', (case,))
    assert len(saved) == 1 and saved[0]['basis'] == before['basis']
    assert not repo.database.fetch_all('SELECT * FROM model_calls')


def test_selected_reading_cannot_replace_the_audited_upload_selection(client, tmp_path, monkeypatch):
    from integration.test_selected_page_image_reading import _pdf, _fake_ocr
    _, case, _, _ = prepared_case(client, constructed=True)
    source = _pdf(tmp_path, [('Native page one', True), ('Native page two', True)])
    _fake_ocr(monkeypatch)
    result = client.post(f'/api/cases/{case}/documents?image_pages=1',
                         files={'file': ('two-pages.pdf', source.read_bytes(), 'application/pdf')})
    assert result.status_code == 201, result.text
    document = result.json()['id']; repo = client.app.state.repository
    assert repo.verified_document_pages(case, document)
    # Even a reproducible reading must match the selection accepted on upload.
    from saqr.integrations.documents.parser import extract_pages, retained_document_text
    changed = extract_pages(source, 'application/pdf', image_pages=(2,))
    repo.database.execute('UPDATE documents SET pages_json=?,extracted_text=? WHERE id=?',
                          (json_text(changed), retained_document_text(source, 'application/pdf', changed), document))
    assert repo.verified_document_pages(case, document) is None
    assert not repo.database.fetch_all('SELECT * FROM outbox')


def test_selected_image_reading_is_bound_to_upload_and_original_verification(client, tmp_path, monkeypatch):
    from integration.test_selected_page_image_reading import _pdf, _fake_ocr
    _, case, _, _ = prepared_case(client, constructed=True)
    source = _pdf(tmp_path, [('Native price GBP 100.00', True)])
    _fake_ocr(monkeypatch)
    url = f'/api/cases/{case}/documents?request_key=selected-page-upload&image_pages=1'
    file = {'file': ('mixed.pdf', source.read_bytes(), 'application/pdf')}
    response = client.post(url, files=file)
    assert response.status_code == 201, response.text
    document = response.json()['id']
    current = client.get(f'/api/cases/{case}/documents/{document}').json()
    assert current['pages'][0]['reading']['selection'] == 'explicit_page'
    assert current['pages'][0]['reading']['native_text_layer']['text'] == 'Native price GBP 100.00'
    assert current['extracted_text'].count('100.00') == 1
    repo = client.app.state.repository
    assert repo.verified_document_pages(case, document) == current['pages']
    repeated = client.post(url, files=file)
    assert repeated.status_code == 201 and repeated.json()['id'] == document
    changed = client.post(url.removesuffix('&image_pages=1'), files=file)
    assert changed.status_code == 409, changed.text
    assert len(repo.database.fetch_all("SELECT id FROM documents WHERE case_id=? AND filename='mixed.pdf'", (case,))) == 1
    assert not repo.database.fetch_all('SELECT * FROM model_calls')


def test_invalid_page_selection_never_creates_a_document_or_source_operation(client):
    _, case, _, _ = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    before = repo.database.fetch_all('SELECT id FROM documents WHERE case_id=?', (case,))
    response = client.post(f'/api/cases/{case}/documents?image_pages=1,1',
                           files={'file': ('invalid.pdf', b'Not opened', 'application/pdf')})
    assert response.status_code == 409, response.text
    assert repo.database.fetch_all('SELECT id FROM documents WHERE case_id=?', (case,)) == before
    assert not repo.database.fetch_all("SELECT id FROM runtime_operations WHERE kind='source' AND state='active'")


@pytest.mark.parametrize('kind', ['outside_root', 'symlink'])
def test_original_download_does_not_follow_a_relocated_or_linked_source(client, tmp_path, kind):
    _, case, document, content = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    old = Path(repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?', (document,))['storage_path'])
    outside = tmp_path / (document+'-outside.txt'); outside.write_text(content)
    source = outside
    if kind == 'symlink':
        source = old.parent / (document+'-link.txt'); source.symlink_to(outside)
    repo.database.execute('UPDATE documents SET storage_path=? WHERE id=?', (str(source), document))
    response = client.get(f'/api/cases/{case}/documents/{document}/original')
    assert response.status_code == 409 and str(source) not in response.text


def test_original_download_rechecks_the_source_record_after_reading(client, monkeypatch):
    _, case, document, _ = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    source = Path(repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?', (document,))['storage_path'])
    open_file = Path.open

    @contextmanager
    def changed_after_read(path, *args, **kwargs):
        with open_file(path, *args, **kwargs) as stream:
            if path != source or args != ('rb',):
                yield stream
                return
            class ChangedReader:
                def read(self, limit):
                    raw = stream.read(limit)
                    repo.database.execute('UPDATE documents SET sha256=? WHERE id=?', ('0'*64, document))
                    return raw
            yield ChangedReader()

    monkeypatch.setattr(Path, 'open', changed_after_read)
    response = client.get(f'/api/cases/{case}/documents/{document}/original')
    assert response.status_code == 409 and 'changed' in response.text


@pytest.mark.parametrize('kind', ['missing', 'duplicate'])
def test_upload_key_cannot_guess_an_ambiguous_original_reading_receipt(client, kind):
    actor, case, document, content = prepared_case(client, constructed=True)
    repo = client.app.state.repository
    with repo.database.transaction() as con:
        if kind == 'missing':
            con.execute("DELETE FROM audit_log WHERE case_id=? AND event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?", (case, document))
        else:
            repo._audit(con, case, actor, 'document_uploaded', {'document_id':document, 'image_pages':[]})
    response = client.post(f'/api/cases/{case}/documents?request_key=doc-one',
                           files={'file': ('source.txt', content.encode(), 'text/plain')})
    assert response.status_code == 409 and 'receipt needs review' in response.text
    assert len(repo.database.fetch_all('SELECT id FROM documents WHERE case_id=?', (case,))) == 1
