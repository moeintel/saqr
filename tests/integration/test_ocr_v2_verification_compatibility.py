"""Additive OCR geometry must not retire exact saved v2 financial sources."""
from copy import deepcopy
import importlib
import json

import pytest

from conftest import create_case
from test_goal_first_intake import enable
from ocr_fixtures import scan_bytes
from saqr.controls.operations import acting_as


LINE='Quantity 2 units. Price GBP 100.00.'
TEXT=LINE+'\nWarranty 12 months.'
COMMON_READING={'method':'local_ocr','original_review_required':True,
    'engine':'authored-reader','engine_sha256':'1'*64,'data_sha256':'2'*64,
    'renderer_version':'authored-renderer','language':'eng','render_dpi':250,
    'segmentation_modes':[3,6],'alternate_readings':[],
    'selection':'explicit_page','native_text_layer':{'text':'','rows':[]}}
# Independent static source editions: no compatibility/projection helper creates
# the expected v2 representation, and no test compares only a helper's output.
V2={'page':1,'label':'Page 1 · OCR draft','text':TEXT,
    'rows':[{'y':300,'text':LINE,'cells':[{'x':20,'y':300,'text':LINE,'confidence':91}]},
            {'y':260,'text':'Warranty 12 months.','cells':[{'x':20,'y':260,'text':'Warranty 12 months.','confidence':92}]}],
    'reading':{**COMMON_READING,'version':2}}
V3={'page':1,'label':'Page 1 · OCR draft','text':TEXT,
    'rows':[{'y':300,'text':LINE,'cells':[{'x':20,'y':300,'text':LINE,'confidence':91,'width':180,'height':12}]},
            {'y':260,'text':'Warranty 12 months.','cells':[{'x':20,'y':260,'text':'Warranty 12 months.','confidence':92,'width':100,'height':12}]}],
    'reading':{**COMMON_READING,'version':3,'layout_geometry':{
        'advisory_only':True,'coordinates':'pdf_page_points','product_ownership':'unverified',
        'status':'ambiguous','reasons':['fewer_than_two_separate_images'],
        'image_objects':[{'id':'image_0','bounds':[0,0,400,400],'matrix':[400,0,0,400,0,0]}],
        'regions':[],'unassigned_cells':[[0,0],[1,0]]}}}


@pytest.fixture
def document(client,monkeypatch):
    repo=client.app.state.repository;actor=enable(client);case=create_case(repo)
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    app=importlib.import_module('saqr.api.app');parser=importlib.import_module('saqr.integrations.documents.parser')

    def upload(retained=V2,fresh=V3):
        monkeypatch.setattr(app,'extract_pages',lambda *a,**k:deepcopy([retained]))
        response=client.post(f'/api/cases/{case}/documents?image_pages=1',
            files={'file':('authored-ocr.pdf',scan_bytes(TEXT),'application/pdf')})
        assert response.status_code==201,response.text
        ident=response.json()['id'];before=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(ident,))
        assert json.loads(before['pages_json'])==[retained]
        calls=[]
        def reread(path,media,**options):
            assert path.is_file() and media=='application/pdf' and options=={'image_pages':(1,)}
            pages=deepcopy([fresh]);calls.append({'before':deepcopy(pages),'pages':pages})
            return pages
        monkeypatch.setattr(parser,'extract_pages',reread)
        return ident,before,calls
    return client,repo,actor,case,upload


def verified(document,retained=V2,fresh=V3):
    client,repo,actor,case,upload=document;ident,before,calls=upload(retained,fresh)
    with acting_as(actor):result=repo.verified_document_pages(case,ident)
    assert all(call['pages']==call['before'] for call in calls)
    after=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(ident,))
    assert after==before
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    return result,calls


def test_saved_v2_still_verifies_after_additive_v3_reread_and_returns_raw_v2(document):
    result,calls=verified(document)
    assert len(calls)==1
    assert result==[V2]
    assert result[0]['reading']['version']==2 and 'layout_geometry'not in result[0]['reading']
    assert all('width'not in c and 'height'not in c for r in result[0]['rows']for c in r['cells'])


@pytest.mark.parametrize('page',[V2,V3],ids=['saved-v2-native','saved-v3-native'])
def test_unchanged_native_source_edition_still_verifies_exactly(document,page):
    result,calls=verified(document,page,page)
    assert result==[page] and len(calls)==1


@pytest.mark.parametrize('mutation',[
    lambda p:p.update(text=TEXT+'Changed source word.'),
    lambda p:p['rows'][0]['cells'][0].update(text=LINE+' Changed'),
    lambda p:p['rows'][0]['cells'][0].update(x=21),
    lambda p:p['rows'][0].update(y=301),
    lambda p:p['rows'][0]['cells'][0].update(confidence=90),
    lambda p:p['reading']['alternate_readings'].append({'alternate_text':'Other source'}),
    lambda p:p['reading'].update(engine='different-engine'),
    lambda p:p['reading'].update(engine_sha256='3'*64),
    lambda p:p['reading'].update(data_sha256='4'*64),
    lambda p:p['reading'].update(renderer_version='different-renderer'),
    lambda p:p['reading']['native_text_layer'].update(text='Changed native source'),
    lambda p:p['reading'].update(original_review_required=False),
],ids=['page-word','cell-word','cell-position','row-position','confidence','alternatives',
       'engine','engine-hash','language-data','renderer','native-layer','original-review'])
def test_legacy_compatibility_does_not_normalize_other_source_differences(document,mutation):
    fresh=deepcopy(V3);mutation(fresh)
    assert verified(document,V2,fresh)[0]is None


@pytest.mark.parametrize('mutation',[
    lambda p:p['rows'][0]['cells'][0].update(width=181),
    lambda p:p['rows'][0]['cells'][0].update(height=13),
    lambda p:p['reading']['layout_geometry']['image_objects'][0].update(bounds=[0,0,399,400]),
    lambda p:p['reading']['layout_geometry'].update(product_ownership='accepted'),
],ids=['word-width','word-height','image-geometry','ownership-tamper'])
def test_current_v3_keeps_full_native_geometry_equality(document,mutation):
    fresh=deepcopy(V3);mutation(fresh)
    assert verified(document,V3,fresh)[0]is None


@pytest.mark.parametrize('retained_version,fresh_version',[(1,3),('2',3),(2.0,3),(None,3),(True,3),(2,4),(2,3.0),(3,2)])
def test_only_exact_native_v2_to_v3_is_a_compatibility_case(document,retained_version,fresh_version):
    retained,fresh=deepcopy(V2),deepcopy(V3)
    retained['reading']['version']=retained_version;fresh['reading']['version']=fresh_version
    assert verified(document,retained,fresh)[0]is None


@pytest.mark.parametrize('change',['missing','wrong'],ids=['missing-selection-audit','wrong-selection-audit'])
def test_selected_page_audit_still_precedes_any_reread(document,change):
    client,repo,actor,case,upload=document;ident,before,calls=upload()
    if change=='missing':repo.database.execute("DELETE FROM audit_log WHERE event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?",(ident,))
    else:repo.database.execute("UPDATE audit_log SET detail_json=json_set(detail_json,'$.image_pages',json('[2]')) WHERE event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?",(ident,))
    with acting_as(actor):assert repo.verified_document_pages(case,ident)is None
    assert calls==[] and repo.database.fetch_one('SELECT pages_json FROM documents WHERE id=?',(ident,))['pages_json']==before['pages_json']


def test_original_byte_change_still_rejects_before_the_reader(document):
    from pathlib import Path
    client,repo,actor,case,upload=document;ident,before,calls=upload()
    source=Path(before['storage_path']);source.write_bytes(source.read_bytes()+b'authored tamper')
    with acting_as(actor):assert repo.verified_document_pages(case,ident)is None
    assert calls==[]


def test_unrelated_actor_is_denied_before_source_read(document):
    client,repo,actor,case,upload=document;ident,_,calls=upload()
    other=client.app.state.access.upsert_oidc_principal(issuer='urn:test',subject='ocr-unrelated',display_name='Authored other actor',email=None)
    client.app.state.access.assign_role(other.id,'buyer',assigned_by=actor)
    with acting_as(other.id),pytest.raises(PermissionError):repo.verified_document_pages(case,ident)
    assert calls==[]
