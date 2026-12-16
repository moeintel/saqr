"""Supplier Intelligence, with synthetic data and the real case transaction boundary."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import sqlite3

import pytest
from pydantic import ValidationError

from saqr.contracts.research import ResearchDecision, RetrievalAssessment
from saqr.contracts.schemas import SourceReview
from saqr.storage.supplier_evidence_links import review_source, save_passage
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.market_research import research_view
from test_research_methods import start, fixture_assessment, review_saved_state
from test_supplier_index import profile
from test_supplier_evidence_consistency import WARRANTY, AUTHORITY


def example(repo, requirement=WARRANTY):
    cid = repo.create_case(
        title="Chairs", description="Check the supplier against the current order.",
        category="Marketing & Media", jurisdiction="Dubai", language="en",
        mandate={"allowed_actions": ["compare_offers"], "purchase_authority": False},
        completion={"minimum_comparable_quotes": 1, "minimum_qualified_suppliers": 1},
        requirements=[requirement], unresolved=[], data_label="development_fixture",
    )
    sid = repo.add_supplier(cid, name="Fictional Chairs", website=None, data_label="development_fixture")
    return cid, sid


def passage(repo, cid, sid, text='Fictional Chairs offers a 3 year warranty.', *,
            name='terms', key='warranty_years', family='supplier', stamp=None, **fields):
    source = dict(id=name, title='Terms', type='page', url='https://example.com/' + name,
                  retrieved_at=stamp or datetime.now(UTC).isoformat(), source_family=family, **fields)
    with repo.database.transaction() as con, repo.database.bind_reads(con):
        return save_passage(repo, con, cid, sid, 1, source, key=key, passage=text, value=text)


def review(repo, cid, sid, eid, **changes):
    request = dict(operation='review_source', supplier_id=sid, claim_key='warranty_years',
                   source_evidence_id=eid, expected_source_version=1, requirement_version=1,
                   expected_context=repo.context_fingerprint(cid), lead_evidence_id=eid,
                   fact=dict(subject_kind='company', subject_ref=sid, value=3))
    return SourceReview.model_validate({**request, **changes})


def qualify(repo, cid):
    return CaseFlow(repo).qualify_case(cid)['assessments'][0]


@pytest.mark.parametrize('same', [True, False])
@pytest.mark.parametrize('reverse', [True, False])
def test_two_sources_survive_repeated_handoff(repository, same, reverse):
    case, flow, *_ = start(repository)
    flow.step(case)
    state = research_view(repository, case)['state']
    title = 'Example Studio provides photography in Abu Dhabi.'
    words = 'Example Studio can deliver in 5 days.'
    other = words if same else 'Example Studio delivery takes 5 days.'
    state['sources'] = [
        dict(id=key, type='page', url='https://example.com/' + key, title=key.title(),
             source_family='supplier', text=title + ' ' + text, retrieved_at=datetime.now(UTC).isoformat())
        for key, text in [('services', words), ('shipping', other)]]
    claims = [dict(claim_key='lead_time_days', statement=text, source_id=key, passage=text)
              for key, text in [('services', words), ('shipping', other)]]
    decision = ResearchDecision.model_validate(dict(action='finish', outcome='ready_for_qualification',
        findings=[dict(statement=title, source_id='services', passage=title)],
        rationale='Controlled test of two sources.', plan=['Capability'],
        coverage=[dict(area='Capability', status='investigated', requirement_keys=['lead_time_days'],
                       source_ids=['services', 'shipping'])],
        candidates=[dict(name='Example Studio', website='https://example.com/services',
            source_id='services', passage=title, summary='Supplier states five days.', fit='potential',
            claims=claims[::-1] if reverse else claims)]))
    ctx = dict(retrieval_receipt={'action_id': state['order']['retrieval_action_id']},
               research_conditions=state['research_conditions'], sources=state['sources'])
    decision.retrieval_assessment = RetrievalAssessment.model_validate(
        fixture_assessment(decision.model_dump(), ctx)['retrieval_assessment'])
    flow._apply_decision(case, state, decision)
    current = review_saved_state(repository, case, flow, state)
    args = {k: current['candidates'][0][k] for k in ('source_id', 'name', 'website', 'passage')}
    supplier = flow.save_candidate(case, **args, handoff_to='qualification')
    initial = repository.evidence(case)
    assert flow.save_candidate(case, **args, handoff_to='qualification') == supplier
    assert repository.evidence(case) == initial and len(repository.suppliers(case)) == 1
    saved = [r for r in initial if r['claim_key'] == 'lead_time_days']
    assert {s['source_uri'] for s in saved} == {'https://example.com/services', 'https://example.com/shipping'}
    assert len(saved) == 2 and all(s['evidence_status'] == 'unresolved' for s in saved)


def test_confirm_and_retry_use_one_fact_and_retain_lead(repository):
    cid, sid = example(repository)
    source = passage(repository, cid, sid)
    assert qualify(repository, cid)['qualification_status'] == 'unknown'
    request = review(repository, cid, sid, source)
    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: review_source(repository, cid, request), range(2)))
    assert len({r['id'] for r in results}) == 1
    assert sorted(r['replayed'] for r in results) == [False, True]
    view = repository.get_case_view(cid)
    assert view['suppliers'][0]['qualification_is_stale']
    assert len(view['evidence']) == 2
    assert next(r for r in view['evidence'] if r['id'] == source)['evidence_status'] == 'unresolved'
    result = qualify(repository, cid)
    assert result['qualification_status'] == 'qualified'
    assert set(result['gates'][0]['evidence_ids']) == {source, results[0]['id']}
    assert CaseFlow(repository).compare_case(cid)['completion']['qualified_supplier_count'] == 1
    assert not repository.database.fetch_all("SELECT * FROM model_calls")
    assert not repository.database.fetch_all("SELECT * FROM outbox")
    with pytest.raises(sqlite3.IntegrityError):
        repository.database.execute('DELETE FROM supplier_evidence_links WHERE case_id=?', (cid,))


def test_unknown_or_conflicting_evidence_still_blocks(repository):
    cid, sid = example(repository)
    first = passage(repository, cid, sid)
    second = passage(repository, cid, sid, "Fictional Chairs offers a 2 year warranty.", name='other')
    review_source(repository, cid, review(repository, cid, sid, first))
    assert qualify(repository, cid)['qualification_status'] == 'unknown'
    review_source(repository, cid, review(repository, cid, sid, second,
                  fact=dict(subject_kind='company', subject_ref=sid, value=2)))
    assert 'conflict' in qualify(repository, cid)['gates'][0]['explanation']


@pytest.mark.parametrize('wrong', ['supplier', 'source', 'version', 'number', 'unit', 'claim', 'context'])
def test_inapplicable_or_misbound_review_cannot_write(repository, wrong):
    cid, sid = example(repository)
    eid = passage(repository, cid, sid)
    other = repository.add_supplier(cid, name='Different supplier', website=None)
    cases = dict(supplier={'supplier_id': other}, source={'expected_source_version': 2},
        version={'requirement_version': 2}, number={'fact': dict(value=9, subject_kind='company',subject_ref=sid)},
        unit={'fact': dict(value=3, unit='months',subject_kind='company',subject_ref=sid)},
        claim={'claim_key': 'discovery'}, context={'expected_context':'0'*64})
    request = review(repository, cid, sid, eid, **cases[wrong])
    with pytest.raises((ValueError, PermissionError)):
        review_source(repository, cid, request)
    assert len(repository.evidence(cid)) == 1
    assert not repository.database.fetch_all('SELECT * FROM supplier_evidence_links WHERE fact_evidence_id IS NOT NULL')


def test_manufacturer_proof_requires_current_native_authority_and_correct_entity(repository):
    cid, sid = example(repository, AUTHORITY)
    index = SupplierIndex(repository.database)
    profile(index, family='manufacturer', seed_urls=['https://example.com/'])
    eid = passage(repository, cid, sid, 'Fictional Chairs is an authorized distributor.',
                  family='manufacturer', key='authorized_distributor',
                  source_profile_id='photo-hub', source_profile_version=1)
    req = review(repository, cid, sid, eid, claim_key='authorized_distributor',
                 fact=dict(value=True, subject_kind='company', subject_ref=sid))
    review_source(repository, cid, req)
    assert qualify(repository, cid)['qualification_status'] == 'qualified'
    profile(index, version=2, permission='withdrawn', family='manufacturer', seed_urls=['https://example.com/'])
    v = repository.get_case_view(cid)
    assert v['suppliers'][0]['qualification_is_stale']
    assert not any(e['passage'] for e in v['evidence'])
    assert qualify(repository, cid)['qualification_status'] == 'unknown'
    with pytest.raises(ValueError):
        review_source(repository, cid, req)


@pytest.mark.parametrize('kind', ['label-only', 'wrong-name', 'wrong-host', 'expired'])
def test_claimed_family_never_supplies_authority(repository, kind):
    cid, sid = example(repository, AUTHORITY)
    fields = {}
    if kind != 'label-only':
        profile(SupplierIndex(repository.database), family='manufacturer',
                seed_urls=['https://other.example.com/' if kind=='wrong-host' else 'https://example.com/'])
        fields.update(source_profile_id='photo-hub', source_profile_version=1)
    if kind=='expired':
        fields['valid_until'] = (datetime.now(UTC)-timedelta(days=1)).isoformat()
    name = 'Another Company' if kind == 'wrong-name' else 'Fictional Chairs'
    eid = passage(repository, cid, sid, name + ' is an authorized distributor.',
                  family='manufacturer', key='authorized_distributor', **fields)
    req = review(repository, cid, sid, eid, claim_key='authorized_distributor',
                 fact=dict(value=True, subject_kind='company', subject_ref=sid))
    with pytest.raises(ValueError):
        review_source(repository, cid, req)
    with pytest.raises(ValidationError):
        SourceReview.model_validate({**req.model_dump(), 'source_family':'issuer'})


@pytest.mark.parametrize("text", [
    "Fictional Chairs offers a 3 month warranty.",
    "Fictional Chairs provides a warranty for 3 chairs.",
    "Fictional Chairs offers a 2 year warranty and delivery in 3 days.",
    "Fictional Chairs offers a 2 year or 3 year warranty.",
])
def test_retained_measurement_needs_the_correct_number_and_unit(repository, text):
    cid, sid = example(repository)
    eid = passage(repository, cid, sid, text)
    with pytest.raises(ValueError, match="exact number"):
        review_source(repository, cid, review(repository, cid, sid, eid))
    assert len(repository.evidence(cid)) == 1
    assert qualify(repository, cid)["qualification_status"] == "unknown"


def test_generic_condition_cannot_hide_an_insurance_claim(repository):
    rule = dict(AUTHORITY, key="protective_cover", label="Protective cover")
    cid, sid = example(repository, rule)
    eid = passage(repository, cid, sid, "Fictional Chairs says it carries insurance.", key=rule["key"])
    request = review(repository, cid, sid, eid, claim_key=rule["key"],
                     fact=dict(subject_kind="company", subject_ref=sid, value=True))
    with pytest.raises(ValueError, match="issuer"):
        review_source(repository, cid, request)
    assert len(repository.evidence(cid)) == 1
    assert qualify(repository, cid)["qualification_status"] == "unknown"
