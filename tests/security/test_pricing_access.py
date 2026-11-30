"""Pricing obeys native roles, case grants and CSRF, including source reads."""
from conftest import create_case
from test_settings_center import client_for, sign_in
from test_pricing_history import TEXT
from saqr.storage.repository import CaseRepository


def test_pricing_api_keeps_buyer_write_and_case_read_boundaries(tmp_path):
    client=client_for(tmp_path)
    repo=CaseRepository(client.app.state.database)
    case=create_case(repo)
    owner,csrf=sign_in(client,'pricing-owner','buyer',case_id=case,access_level='owner')
    base='/api/cases/'+case
    headers={'X-CSRF-Token':csrf,'X-Saqr-Money-Contract':'decimal-v1'}
    sid=client.post(base+'/suppliers',json={'name':'Fictional supplier'},headers=headers).json()['id']
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},headers=headers,
        files={'file':('fixture.txt',TEXT.encode(),'text/plain')}).json()['id']
    eid=repo.add_evidence(case,dict(supplier_id=sid,document_id=doc,claim_key='product',claim_type='sourcing_claim',
        value={},evidence_status='supported',source_label='Fictional document',passage=TEXT,valid_until='2099-12-31'))
    source=client.get(base+'/pricing/sources/'+eid)
    assert source.status_code==200,source.text
    payload=dict(request_key='new',expected_version=0,kind='product',identity='CAT-001',name='Widget',unit='units',
        specifications={'material':'steel'},source=dict(evidence_id=eid,source_digest=source.json()['source_digest'],
            excerpt=TEXT,reviewed_until='2099-12-31T23:59:59+00:00',complete_source_reviewed=True))
    assert client.post(base+'/pricing/products',json=payload).status_code==403  # CSRF
    assert client.post(base+'/pricing/products',json=payload,headers=headers).status_code==201
    _,csrf=sign_in(client,'pricing-operator','operator',case_id=case,access_level='owner')
    assert client.get(base+'/pricing').status_code==200
    assert client.post(base+'/pricing/products',json=payload,headers={**headers,'X-CSRF-Token':csrf}).status_code==403
    sign_in(client,'pricing-admin','workspace_admin')
    assert client.get(base+'/pricing').status_code==403
    assert client.get(base+'/pricing/sources/'+eid).status_code==403
    sign_in(client,'pricing-unassigned','buyer')
    assert client.get(base+'/pricing/catalogue').status_code==403


def test_original_saved_reuse_checks_destination_viewers_and_unknown_validity(repository):
    from saqr.controls.access import AccessService
    from saqr.controls.operations import acting_as
    from saqr.evidence.controlled_reuse import find_reusable_knowledge
    source,target=create_case(repository),create_case(repository)
    sid=repository.add_supplier(source,name='Fixture source',website=None,data_label='development_fixture')
    repository.add_evidence(source,dict(supplier_id=sid,claim_key='material',claim_type='sourcing_claim',value='steel',
        evidence_status='supported',source_label='Reviewed fixture',passage='Material steel',confidentiality='reusable'))
    access=AccessService(repository.database)
    owner=access.ensure_development_principal()
    viewer=access.upsert_oidc_principal(issuer='fixture',subject='destination',display_name='Viewer',email=None)
    access.assign_role(viewer.id,'buyer',assigned_by=owner.id)
    access.grant_case(viewer.id,target,'view',granted_by=owner.id)
    with acting_as(owner.id):
        assert find_reusable_knowledge(repository,target)==[]
        access.grant_case(viewer.id,source,'view',granted_by=owner.id)
        result=find_reusable_knowledge(repository,target)
        assert len(result)==1 and result[0]['fresh'] is False
        assert result[0]['current_claim'] is False


def test_original_saved_reuse_stops_late_revocation(repository,monkeypatch):
    import pytest
    from saqr.controls.access import AccessService
    from saqr.controls.operations import acting_as
    from saqr.evidence.controlled_reuse import find_reusable_knowledge
    source,target=create_case(repository),create_case(repository)
    sid=repository.add_supplier(source,name='Fixture source',website=None,data_label='development_fixture')
    repository.add_evidence(source,dict(supplier_id=sid,claim_key='material',claim_type='sourcing_claim',value='steel',
        evidence_status='supported',source_label='Reviewed fixture',passage='Material steel',confidentiality='reusable'))
    access=AccessService(repository.database)
    owner=access.ensure_development_principal()
    decode=repository._decode_json_fields
    def interleave(*args):
        result=decode(*args)
        access.revoke_case(owner.id,source)
        return result
    monkeypatch.setattr(repository,'_decode_json_fields',interleave)
    with acting_as(owner.id),pytest.raises(PermissionError):
        find_reusable_knowledge(repository,target)
