from datetime import UTC, datetime, timedelta

import httpx
import pytest
from types import SimpleNamespace

from saqr.contracts.supplier_index import IndexControl, SourceProfile
from saqr.integrations.search.certificate_reader import _sector_rows, certificate_url_allowed
from saqr.integrations.search.directory_reader import (
    DIRECTORY_URL, MAX_DIRECTORY_BYTES, canonical_detail_url, extract_detail, extract_directory,
)
from saqr.integrations.search.reader import ControlledPageReader
from saqr.storage.database import json_text
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.working_brief import BriefConflict
from saqr.workflows import research_online
from saqr.workflows.research_online import (
    _attach_registry_details, _facets, _industry_matches, _offer, _read_sources, _saved_documents, _service_passage,
)
from saqr.workflows.supplier_collection import SupplierCollection


MARKER = 'Search for Accredited Organizations'
SCOPE = {'area': 'Abu Dhabi', 'terms': ['Quality Management Systems'], 'markers': [MARKER]}


def test_browser_search_requires_a_current_public_eligible_checkpoint(monkeypatch):
    goal = {'control_state': 'active', 'input_state': 'ready', 'original_goal': 'Find storage bins'}
    monkeypatch.setattr(research_online, 'workspace', lambda *_: goal)
    access = SimpleNamespace(get_principal=lambda actor: actor,
                             permits=lambda actor, *_: (actor == 'buyer', ''))
    monkeypatch.setattr(research_online, 'AccessService', lambda _: access)
    repository = SimpleNamespace(database=object())
    state = {'goal': goal['original_goal'], 'source_mode': 'saved', 'index_only': True,
             'report_retrieval': {'pools': {'saved_case': {'status': 'results'}}}}
    research = {'status': 'diminishing_returns', 'state': state}
    case = {'id': 'test-case', 'data_label': 'user_supplied', 'status': 'active', 'research': research}

    available = research_online.browser_search_available
    assert available(repository, case, 'buyer')
    assert not available(repository, case, 'reader')
    assert not available(repository, {**case, 'status': 'stopped'}, 'buyer')
    assert not available(repository, {**case, 'research': None}, 'buyer')
    research['is_stale'] = True
    assert not available(repository, case, 'buyer')
    research['is_stale'] = False
    goal['original_goal'] = 'Find storage bins using saved records. Do not use the web.'
    assert not available(repository, case, 'buyer')
    goal['original_goal'] = 'Find storage bins'
    state['index_only'] = False
    assert not available(repository, case, 'buyer')


def row(name, reference, ident, location, status='Active'):
    return f'''<tr><td>
      <div class="info"><a href="/en/directory-details/?ID={ident}">{name}</a>
        <p>Quality Management Systems</p></div>
      <div class="creation"><p>Accreditation No. <span>{reference}</span></p></div>
      <div class="location"><p>{location}<br>United Arab Emirates</p></div>
      <div class="status"><span>{status}</span></div>
    </td></tr>'''


def directory(*rows):
    return f'<html><h1>{MARKER}</h1><table id="myTable"><tbody>{"".join(rows)}</tbody></table></html>'


def test_directory_projects_matching_entries_without_minting_supplier_identities(repository):
    source = directory(
        row('Example &amp; Partner', 'CB-QMS-123', 'one', 'Office A | AbuDhabi'),
        row('Same heading, different scheme', 'CB-EMS-124', 'two', 'Office B | Abu Dhabi'),
        row('Outside the reviewed city', 'CB-QMS-125', 'three', 'Road C | Dubai'),
        row('Suspended entry', 'CB-QMS-126', 'four', 'Abu Dhabi', status='Suspended'),
    )
    reader = ControlledPageReader(
        transport=httpx.MockTransport(lambda _request: httpx.Response(
            200, text=source, headers={'content-type': 'text/html'})),
        resolver=lambda *_args, **_kwargs: [(None, None, None, None, ('1.1.1.1', 443))],
    )
    checked = reader.execute('directory', url=DIRECTORY_URL, directory=SCOPE)
    assert checked['response_bytes'] == len(source.encode())
    doc, = checked['sources']
    assert len(doc['discovery']['snapshot_sha256']) == 64
    entry, = doc['discovery']['entries']
    assert entry['name'] == 'Example & Partner'
    assert entry['reference'] == 'Accreditation No. CB-QMS-123'
    assert 'Example &amp; Partner' in doc['original_text']
    assert 'ISO 9001' not in doc['text']

    db = repository.database
    index = SupplierIndex(db)
    profile = SourceProfile(id='test-eiac', label='Accreditation directory',
                            kind='trusted_hub', family='register', permission='permitted',
                            permission_basis='Test with a mocked transport only.',
                            purchase='ISO 9001', area=SCOPE['area'], terms=SCOPE['terms'],
                            required_markers=SCOPE['markers'], seed_urls=[DIRECTORY_URL])
    index.save_profile(profile, actor='test')
    captured = datetime.now(UTC).isoformat()
    ident = index.publish(profile.id, {**doc, 'family': 'register',
                                      'captured_at': captured, 'checked_at': captured})
    db.execute('INSERT INTO index_jobs (id,request_key,source_id,source_version,config_id,budget_window,actor,status,input_json,usage_json,deadline,reason,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
               ('directory-test', 'explore-online-directory-test', profile.id, profile.version, 'test', 'test',
                'test', 'completed', '{}', '{}', captured, '', captured, captured))
    with db.transaction() as connection:
        SupplierCollection._enqueue(connection, 'directory-test', DIRECTORY_URL, '', 0)
        connection.execute("UPDATE index_urls SET status='inspected', result_json=? WHERE job_id=?",
                           (json_text({'published_ids': [ident]}), 'directory-test'))
    lead, = _read_sources(db, {'id': 'directory-test'}, profile)
    assert lead['name'] == entry['name'] and lead['kind'] == 'register'
    assert lead['url'] == 'https://eiac.gov.ae/en/directory-details/?ID=one'
    assert lead['source_url'] == DIRECTORY_URL and lead['document_id'] == ident
    assert not db.fetch_all('SELECT * FROM index_suppliers')
    assert _saved_documents(db, [profile]) == {profile.id: ident}
    db.execute("UPDATE index_jobs SET status='partial' WHERE id='directory-test'")
    assert _saved_documents(db, [profile]) == {}
    db.execute("UPDATE index_jobs SET status='completed' WHERE id='directory-test'")
    expired = (datetime.now(UTC) - timedelta(days=profile.max_age_days + 1)).isoformat()
    db.execute("UPDATE index_documents SET document_json=json_set(document_json,'$.checked_at',?) WHERE id=?",
               (expired, ident))
    assert _saved_documents(db, [profile]) == {}
    db.execute("UPDATE index_documents SET document_json=json_set(document_json,'$.checked_at',?) WHERE id=?",
               (captured, ident))
    index.save_profile(profile.model_copy(update={'version': 2, 'permission': 'withdrawn'}), actor='test')
    assert _read_sources(db, {'id': 'directory-test'}, profile) == []
    assert _saved_documents(db, [profile]) == {}


def test_changed_directory_and_oversized_responses_fail_as_checks_not_zero_leads():
    with pytest.raises(ValueError, match='row layout changed'):
        extract_directory(directory('<tr><td>New layout</td></tr>'), url=DIRECTORY_URL, **SCOPE)
    reader = ControlledPageReader(
        transport=httpx.MockTransport(lambda _request: httpx.Response(
            200, content=b'x' * (MAX_DIRECTORY_BYTES + 1), headers={'content-type': 'text/html'})),
        resolver=lambda *_args, **_kwargs: [(None, None, None, None, ('1.1.1.1', 443))],
    )
    with pytest.raises(ValueError, match='bounded reading size'):
        reader.execute('directory', url=DIRECTORY_URL, directory=SCOPE)


def test_printing_evidence_prefers_the_excerpt_that_mentions_the_ordered_item():
    _, options = _facets('branded shirts')
    terms = options['printing'][1]
    broad = 'We embroider or print your logo and finish every garment with woven labels.'
    specific = 'We embroider or print your company logo, staff name and department details on shirts.'
    assert _service_passage(f'{broad}\n{specific}', terms, 'Example Supplier',
                            purchase='branded shirts') == specific


def test_registry_contact_and_certificate_stay_bound_to_the_exact_entry():
    linked = 'https://eiac.gov.ae/en/directory-details/?ID=840&tc=abc123'
    canonical = 'https://eiac.gov.ae/directory-details/?tc=abc123&ID=840'
    assert canonical_detail_url(linked) == canonical
    assert canonical_detail_url(linked + '&redirect=elsewhere') is None
    original = '''<section class="directory-details"><div class="main-info"><h2>Example Supplier</h2></div>
      <div class="infos">Contacts Info<div><h3>Address</h3><p>Example Tower, Abu Dhabi</p></div>
        <div><h3>Phone No.</h3><p>+971 02 000 0000</p></div></div>
      <div class="card-header"><h2>Quality Management Systems</h2>
        <a data-name="CB-QMS-123.pdf" data-file="abc123.pdf">Download Certificate</a>
      </div></section>'''
    detail = extract_detail(original, url=canonical, area='Abu Dhabi', terms=SCOPE['terms'],
                            markers=['Contacts Info'], name='Example Supplier')['discovery']['detail']
    assert detail['contacts']['phone'] == '+971 02 000 0000'
    assert detail['certificate_url'] == 'https://accreditation.eiac.gov.ae/api/return_pdf_file?file_name=abc123.pdf'
    listing = {'kind': 'register', 'name': 'Example Supplier', 'url': linked, 'reference': 'Accreditation No. CB-QMS-123'}
    snapshot = {'kind': 'register_detail', 'source_url': canonical, **detail}
    assert _attach_registry_details([listing, snapshot]) == [{**listing, 'registry_detail': snapshot}]
    assert _attach_registry_details([listing, {**snapshot, 'reference': 'CB-QMS-999'}]) == [listing]
    assert _attach_registry_details([snapshot]) == []
    with pytest.raises(ValueError, match='organization mismatch'):
        extract_detail(original, url=canonical, area='Abu Dhabi', terms=SCOPE['terms'],
                       markers=['Contacts Info'], name='Different Supplier')


def test_sector_rows_keep_continuation_and_limited_scope():
    page = (
        '  IAF Code      NACE Code    Description      Full/Limited    Extent of Scope\n'
        '  34            71, 72       Engineering      Limited         71 except 71.2\n'
        '                             services                         and 71.3\n'
        '  37            85           Education        Full            ---\n'
        '  info@eiac.gov.ae\n'
    )
    limited, education = _sector_rows(page, 0, 3)
    assert limited['label'] == 'Engineering services'
    assert limited['coverage'] == 'limited'
    assert 'and 71.3' in page[limited['start']:limited['end']]
    assert education['code'] == '37' and education['page'] == 3
    with pytest.raises(ValueError, match='no end marker'):
        _sector_rows(page.replace('info@eiac.gov.ae', 'missing footer'), 0, 3)
    base = 'https://accreditation.eiac.gov.ae/api/return_pdf_file?file_name=abc123.pdf'
    assert certificate_url_allowed(base)
    assert not certificate_url_allowed(base + '&redirect=elsewhere')


def test_sector_refinement_distinguishes_unchecked_from_missing_listing():
    limited = {'code': '34', 'label': 'Engineering services', 'coverage': 'limited'}
    sources = [{'name': 'limited', 'certificate_scope': {'rows': [limited]}},
               {'name': 'unchecked', 'url': 'https://unchecked.example.com/'},
               {'name': 'other', 'certificate_scope': {'rows': [{'code': '37'}],
                                                        'source_url': 'https://issuer.example.com/other.pdf'}}]
    matches, unknown, absent = _industry_matches(sources, '34')
    assert matches == [{**sources[0], 'sector_match': limited}]
    assert unknown == [{'name': 'unchecked', 'url': 'https://unchecked.example.com/'}]
    assert absent == [{'name': 'other', 'url': 'https://issuer.example.com/other.pdf'}]


def test_restricted_window_rejects_other_live_sources_before_queueing(repository, monkeypatch):
    def source(ident, url):
        return SourceProfile(id=ident, label=ident, kind='supplier_site', family='supplier',
                             permission='permitted', permission_basis='Synthetic test source',
                             seed_urls=[url])
    allowed = source('approved-source', 'https://approved.example.com/')
    outside = source('other-source', 'https://other.example.com/')
    config = IndexControl(enabled=True, collection=True, live_approved=True, budget_window='test-window',
                          permission_basis='Test fixture', maintenance_budget_aed='1', request_cost_aed='0.001',
                          mib_cost_aed='0.01', case_online_sources=[allowed, outside],
                          window_source_ids=[allowed.id])
    collection = SupplierCollection(repository.database)
    monkeypatch.setattr(collection.index, 'configuration', lambda *_args: ('test', config))
    monkeypatch.setattr(collection.index, 'profile', lambda *_args: outside)
    with pytest.raises(PermissionError, match='window does not authorize'):
        collection.start({'source_id': outside.id, 'request_key': 'restricted-test',
                          'expected_config_id': 'test'}, actor='test')
    assert not repository.database.fetch_all('SELECT id FROM index_jobs')


def test_online_offer_binds_remaining_settled_and_reserved_collection_limits(repository, monkeypatch):
    db = repository.database
    source = SourceProfile(id='scope-budget-check', label='Reviewed supplier', kind='supplier_site', family='supplier',
                           permission='permitted', permission_basis='Synthetic test source',
                           seed_urls=['https://supplier.example.com/'])
    SupplierIndex(db).save_profile(source, actor='authored-test')
    config = IndexControl(enabled=True, collection=True, live_approved=True, budget_window='scope-window',
                          permission_basis='Synthetic review', window_requests=3, window_bytes=1048576,
                          maintenance_budget_aed='0.012', request_cost_aed='0.001', mib_cost_aed='0.01',
                          case_online_sources=[source])
    monkeypatch.setattr(SupplierIndex, 'configuration', lambda *_args: ('config', config))
    stamp = datetime.now(UTC).isoformat()

    def add_job(ident, fixture, usage):
        usage={'cost_aed':'0','reserved_cost_aed':'0',**usage}
        db.execute("""INSERT INTO index_jobs (id,request_key,source_id,source_version,config_id,budget_window,
            actor,status,input_json,usage_json,deadline,reason,created_at,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (ident, ident, source.id, 1, 'config', config.budget_window, 'authored-test', 'partial',
             json_text({'fixture': fixture}), json_text(usage), stamp, '', stamp, stamp))

    plan = {'basis': 'a' * 64, 'profiles': [source]}
    initial = _offer(db, plan, {})
    assert (initial['max_requests'], initial['max_bytes'], initial['max_cost_aed']) == (3, 1048576, '0.012')
    add_job('fixture-window-usage', True, {'requests': 3, 'bytes': 1048576, 'cost_aed': '0.012'})
    assert _offer(db, plan, {}) == initial
    add_job('public-window-usage', False, {'requests': 1, 'bytes': 262144, 'reserved_bytes': 262144,
                                         'cost_aed': '0.003', 'reserved_cost_aed': '0.004'})
    remaining = _offer(db, plan, {})
    assert (remaining['max_requests'], remaining['max_bytes'], remaining['max_cost_aed']) == (2, 524288, '0.005')
    assert remaining['offer_basis'] != initial['offer_basis']
    from conftest import create_case
    case_id = create_case(repository)
    monkeypatch.setattr(research_online, '_authorized', lambda *_: True)
    monkeypatch.setattr(research_online, '_plan', lambda *_: plan)
    with pytest.raises(BriefConflict, match='reviewed public scope changed'):
        research_online.start(repository, case_id, 'authored-test',
                              research_online.CollectionApproval(expected_basis=plan['basis'],
                                                                expected_offer=initial['offer_basis']),
                              SupplierCollection(db))
    assert len(db.fetch_all('SELECT id FROM index_jobs')) == 2
    add_job('cost-reservation', False, {'reserved_cost_aed': '0.005'})
    exhausted = _offer(db, plan, {})
    assert (exhausted['max_requests'], exhausted['limited_by']) == (0, 'cost')
    assert exhausted['offer_basis'] != remaining['offer_basis']
