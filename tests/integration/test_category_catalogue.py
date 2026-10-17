"""The shared catalogue is metadata; original records and authority survive it."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import shutil
import pytest
from PIL import Image
from conftest import create_case
from saqr.storage.catalogue import Catalogue
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository


def values(**extra):
    return dict(name='New category',description='Buyer maintained',accent='#276a76',sort_order=20,archived=False,artwork_asset_id=None,expected_version=None,**extra)


def test_registry_rename_archive_and_version_guard_preserve_case_wording(repository):
    case=create_case(repository)
    cat=Catalogue(repository.database)
    original=repository.get_case_view(case)
    saved=cat.save(values())
    repository.assign_category(case,saved['id'],1)
    assert repository.require_case(case)['category']=='test-category'
    changed=cat.save({**values(), 'name':'Renamed category','expected_version':1},saved['id'])
    current=repository.get_case_view(case)
    assert current['category_name']=='Renamed category'
    assert cat.resolve_name('New category')=='Renamed category'
    assert current['requirements']==original['requirements']
    assert current['mandate']==original['mandate']
    assert current['category_version']==2
    with pytest.raises(ValueError,match='changed'):
        repository.assign_category(case,None,1)
    with pytest.raises(ValueError,match='changed'):
        cat.save({**values(),'expected_version':1},saved['id'])
    with pytest.raises(ValueError,match='Archive'):
        cat.remove(saved['id'],2)
    cat.save({**values(),'name':changed['name'],'archived':True,'expected_version':2},saved['id'])
    assert 'Renamed category' not in cat.names()
    assert repository.require_case(case)['category_metadata']['archived_at']
    with pytest.raises(ValueError,match='active'):
        repository.assign_category(case,saved['id'],2)
    assert repository.portfolio(data_class='fixture',category_id=saved['id'])['total']==1


def test_category_duplicate_and_unused_removal(repository):
    cat=Catalogue(repository.database)
    saved=cat.save(values())
    with pytest.raises(ValueError,match='already exists'):
        cat.save({**values(),'name':' new CATEGORY '})
    cat.remove(saved['id'],1)
    assert saved['id'] not in {c['id'] for c in cat.categories()}


def test_serials_are_transactional_monotonic_and_do_not_change_on_sort(repository):
    with ThreadPoolExecutor(max_workers=6) as workers:
        ids=list(workers.map(lambda n:create_case(repository,title=f'Case {n}'),range(12)))
    refs={cid:repository.require_case(cid)['display_reference'] for cid in ids}
    assert len(set(refs.values()))==12
    assert set(refs.values())=={f'PR-{n:03d}' for n in range(1,13)}
    repository.database.execute('DELETE FROM cases WHERE id=?',(ids[0],))
    new=create_case(repository)
    assert repository.require_case(new)['display_reference']=='PR-013'
    assert all(c['display_reference']==refs[c['id']] for c in repository.list_cases() if c['id'] in refs)


def test_upgrade_keeps_original_records_and_only_maps_exact_names(tmp_path):
    migrations=Path(__file__).parents[2]/'backend/migrations';old=tmp_path/'old';old.mkdir()
    for path in migrations.glob('*.sql'):
        if path.name<'020':shutil.copy2(path,old/path.name)
    db=Database(tmp_path/'old.db',old);db.migrate();repo=CaseRepository(db)
    first=create_case(repo);second=create_case(repo)
    db.execute("UPDATE cases SET category='End-User IT' WHERE id=?",(first,))
    before={r['id']:r for r in db.fetch_all('SELECT * FROM cases')}
    req=db.fetch_all('SELECT * FROM requirement_versions')
    db.migrations_path=migrations;db.migrate();db.migrate()
    for row in db.fetch_all('SELECT * FROM cases'):
        assert {k:row[k] for k in before[row['id']]}==before[row['id']]
    assert req==db.fetch_all('SELECT * FROM requirement_versions')
    assert repo.require_case(first)['category_id']=='cat-01'
    assert repo.require_case(second)['category_id'] is None
    assert len(Catalogue(db).categories())==14


def test_artwork_is_validated_reencoded_and_case_scoped(client,tmp_path):
    case=client.post('/api/demo').json();cid=case['id']
    supplier=client.post(f'/api/cases/{cid}/suppliers',json={'name':'Recorded supplier'}).json()
    raw=BytesIO();Image.new('RGBA',(32,32),'navy').save(raw,format='PNG')
    bad=client.post('/api/catalogue-assets',files={'file':('fake.png',b'<svg/>','image/png')})
    assert bad.status_code==409
    assert client.post('/api/catalogue-assets',files={'file':('huge.png',b'x'*1_500_001,'image/png')}).status_code==409
    response=client.post('/api/catalogue-assets',params={'case_id':cid},files={'file':('logo.png',raw.getvalue(),'image/png')})
    assert response.status_code==201
    asset=response.json()
    assert client.get(asset['url']).headers['content-type']=='image/png'
    assigned=client.put(f'/api/cases/{cid}/suppliers/{supplier["id"]}/logo',json={'logo_asset_id':asset['id'],'expected_version':1})
    assert assigned.status_code==200
    assert assigned.json()['logo_version']==2
    assert client.put(f'/api/cases/{cid}/suppliers/{supplier["id"]}/logo',json={'logo_asset_id':None,'expected_version':1}).status_code==409
    rows=client.get('/api/portfolio/suppliers',params={'data_class':'fixture'}).json()['items']
    assert next(r for r in rows if r['id']==supplier['id'])['logo_url']==asset['url']
    assert supplier['qualification_status']==assigned.json()['qualification_status']
    reference=next(r for r in rows if r['id']==supplier['id'])['display_reference']
    matches=client.get('/api/portfolio/suppliers',params={'data_class':'fixture','q':reference}).json()
    assert [r['id'] for r in matches['items']]==[supplier['id']]
    assert client.post('/api/categories',json={**values(),'artwork_asset_id':asset['id']}).status_code==409


def test_registry_drives_runtime_and_research_menus(client):
    response=client.post('/api/categories',json=values())
    assert response.status_code==201
    assert 'New category' in client.get('/api/runtime-status').json()['research_categories']
    assert 'New category' in client.get('/api/settings/administration').json()['operations']['research_categories']
    category=response.json()
    assert client.patch('/api/categories/'+category['id'],json={**values(),'archived':True,'expected_version':1}).status_code==200
    assert 'New category' not in client.get('/api/runtime-status').json()['research_categories']
