"""Authored handoff inputs exercise software boundaries, not independent accuracy."""
from pathlib import Path
from saqr.integrations.documents.parser import extract_pages
from saqr.language.extraction.commercial import extract_table_offer,validate_sources
from saqr.agents.commercial_analysis import analyse_offer

FIXTURES=Path(__file__).parents[2]/'docs/handoff/fixtures'


def test_professor_pdf_retains_every_literal_price_and_source_hold():
    pages=extract_pages(FIXTURES/'supported-price-columns.pdf','application/pdf')
    offer=extract_table_offer(pages);validate_sources(offer,pages)
    assert [(line.quantity,line.unit_rate,line.quoted_total)for line in offer.lines]==[
        ('200','410.00','82000.00'),('1','1200.00','1200.00')]
    assert offer.currency=='AED' and offer.quoted_grand_total=='83200.00'
    assert analyse_offer(offer,source_context={})['commercial_action']=='HOLD'


def test_professor_plaintext_does_not_claim_a_successful_pdf_table_read():
    pages=extract_pages(FIXTURES/'fictional-quotation.txt','text/plain')
    offer=extract_table_offer(pages);validate_sources(offer,pages)
    assert not offer.lines
    assert analyse_offer(offer,source_context={})['commercial_action']=='HOLD'


def test_packaged_recovery_source_is_exact_and_contains_only_the_frozen_backend():
    import hashlib,json,tarfile,io
    record=json.loads((FIXTURES.parent/'RECOVERY_SOURCE.json').read_text())
    packed=(FIXTURES.parent/record['archive']).read_bytes()
    assert hashlib.sha256(packed).hexdigest()==record['sha256']
    with tarfile.open(fileobj=io.BytesIO(packed))as source:
        for item in record['files']:
            assert hashlib.sha256(source.extractfile(item['path']).read()).hexdigest()==item['sha256']
        assert all(m.name=='backend' or m.name.startswith('backend/src')for m in source.getmembers())


def test_changed_packaged_predecessor_stops_before_rehearsing(tmp_path,monkeypatch):
    import importlib.util,json,pytest
    root=Path(__file__).parents[2]
    spec=importlib.util.spec_from_file_location('packaged_rehearsal',root/'scripts/rehearse_course_runtime.py')
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    (tmp_path/'HANDOFF_MANIFEST.json').write_text('{}')
    folder=tmp_path/'docs/handoff';folder.mkdir(parents=True)
    record=json.loads((FIXTURES.parent/'RECOVERY_SOURCE.json').read_text())
    (folder/'RECOVERY_SOURCE.json').write_text(json.dumps(record))
    (folder/record['archive']).write_bytes(b'changed software fixture')
    monkeypatch.setattr(tool,'ROOT',tmp_path)
    with pytest.raises(ValueError,match='predecessor bytes changed'):tool.rehearse()


def test_another_packaged_predecessor_cannot_replace_the_pinned_version(tmp_path,monkeypatch):
    import importlib.util,json,pytest
    root=Path(__file__).parents[2]
    spec=importlib.util.spec_from_file_location('packaged_rehearsal_identity',root/'scripts/rehearse_course_runtime.py')
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    (tmp_path/'HANDOFF_MANIFEST.json').write_text('{}')
    folder=tmp_path/'docs/handoff';folder.mkdir(parents=True)
    record=json.loads((FIXTURES.parent/'RECOVERY_SOURCE.json').read_text());record['predecessor']='different'
    (folder/'RECOVERY_SOURCE.json').write_text(json.dumps(record));monkeypatch.setattr(tool,'ROOT',tmp_path)
    with pytest.raises(ValueError,match='predecessor identity changed'):tool.rehearse()
