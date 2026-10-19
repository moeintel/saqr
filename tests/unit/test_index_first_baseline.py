import importlib.util
from pathlib import Path
from datetime import UTC,datetime
import pytest
spec=importlib.util.spec_from_file_location('index_first_baseline',Path(__file__).parents[2]/'evaluations/research/index_first_baseline.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)


def test_real_bm25_runner_separates_collection_and_keyword_misses():
    docs=[]
    for ident,text in [('exact','Exact Studio provides event photography in Dubai.'),('synonym','Synonym Studio provides camera crew services.')]:
        name='Exact Studio' if ident=='exact' else 'Synonym Studio'
        docs.append({'id':ident,'supplier_id':ident,'supplier_name':name,'supplier_website':f'https://{ident}.example.com/',
            'url':f'https://{ident}.example.com/services','title':name,'text':text,'category':'Marketing & Media','area':'Dubai','captured_at':datetime.now(UTC).isoformat(),'checked_at':None,'archived':True})
    data={'schema_version':'supplier-bm25-v1','reuse_basis':'Synthetic offline fixture only','label_provenance':{'independent':False,'reviewer':'fixture author'},'documents':docs,
        'queries':[{'id':'q1','text':'event photography','category':'Marketing & Media','area':'Dubai','relevant_supplier_ids':['exact','synonym','outside_collection']}]}
    result=runner.evaluate(data,1);row=result['results'][0]
    assert row['ranked_supplier_ids']==['exact']
    assert row['collection_misses']==['outside_collection'] and row['bm25_misses']==['synonym']
    assert row['recall_within_labelled_collection_at_k']==0.5
    assert result['model_calls']==result['network_calls']==0 and result['total_acquisition_and_operating_cost_aed'] is None
    data['documents'][1]['supplier_id']='exact'
    with pytest.raises(ValueError,match='different companies'):runner.evaluate(data,1)


def test_baseline_keeps_actual_runtime_document_cutoff_and_repeatable_ties():
    stamp=datetime.now(UTC).isoformat();docs=[]
    for i in range(9):
        company='first' if i<8 else 'second';name='Fixture Studio Group' if i<8 else 'Another Studio Group'
        docs.append({'id':'d'+str(i),'supplier_id':company,'supplier_name':name,'supplier_website':f'https://{company}.example.com/',
            'url':f'https://{company}.example.com/page-{i}','title':name,'text':name+' provides event photography.',
            'category':'Marketing & Media','area':'Dubai','captured_at':stamp,'archived':True,'checked_at':None})
    data={'schema_version':'supplier-bm25-v1','reuse_basis':'Synthetic offline fixture','documents':docs,
        'queries':[{'id':'q','text':'event photography','category':'Marketing & Media','area':'Dubai','relevant_supplier_ids':['first','second']}]}
    one=runner.evaluate(data);two=runner.evaluate(data)
    assert one['runtime_document_limit']==one['results'][0]['document_hits']==8
    assert one['results'][0]['document_limit_reached']
    assert one['results'][0]['ranked_supplier_ids']==two['results'][0]['ranked_supplier_ids']
