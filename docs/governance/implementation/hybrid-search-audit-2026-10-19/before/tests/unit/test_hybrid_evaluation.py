import importlib.util
import json
from pathlib import Path
import pytest
spec=importlib.util.spec_from_file_location('hybrid_search',Path(__file__).parents[2]/'evaluations/research/hybrid_search.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)

def data():return json.loads((Path(__file__).parents[2]/'evaluations/research/hybrid-search-fixture.json').read_text())

def test_family_duplicate_and_exact_query_leakage_are_rejected():
    for key in ('family_id','near_duplicate_group','text'):
        d=data();d['queries'][-1][key]=d['queries'][0][key]
        with pytest.raises(ValueError,match='leakage'):runner.validate(d)

def test_unjudged_is_not_irrelevant():
    result=runner.metrics([{'index_document_id':'x'}],{'another':3},{'x':{'supplier_id':'unknown'}})
    assert result['unjudged_suppliers']==['unknown'] and result['supplier_precision_at_8'] is None and result['ndcg_at_8'] is None

def test_cluster_bootstrap_groups_paraphrases():
    assert runner.clustered_interval({'one':[.1,.1],'two':[.1,.1]})==pytest.approx([.1,.1])
    assert runner.clustered_interval({}) is None

def test_synthetic_data_never_promotes():
    report=json.loads((Path(__file__).parents[2]/'docs/governance/implementation/hybrid-search-2026-10-19/REAL_ENCODER_FIXTURE_REPORT.json').read_text())
    assert report['language_model_calls']==report['network_calls']==0 and not report['promoted']
    assert not report['independent_labels_verified'] and report['promotion']['remaining_gates']

def test_collection_misses_are_not_vector_retrieval_misses():
    mapping={'in':{'supplier_id':'inside'}}
    r=runner.metrics([],{'inside':3,'outside':3},mapping)
    assert r['collection_misses']==['outside'] and r['retrieval_misses']==['inside'] and r['supplier_recall_at_8']==0
