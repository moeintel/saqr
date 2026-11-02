"""Large authored briefs retain every rule and exact source under the existing bound."""
import json
from copy import deepcopy
from saqr.controls.operations import acting_as
from saqr.storage.working_brief import WorkingBrief
from saqr.workflows.agent_conversation import converse


def large_brief(client, monkeypatch):
    from test_conversation_bound import setup
    case, repo, actor, model, sent = setup(client, monkeypatch, operating_budget='2')
    model._provider.narrative_input_bytes = 128000
    texts = [('Authored condition %03d: ' % i) + 'Preserve the complete stated delivery condition and all qualifiers. ' * 3 for i in range(187)]
    texts = [text.strip() for text in texts]
    upload = client.post(f'/api/cases/{case}/documents', files={'file':('authored.txt','\n'.join(texts).encode(),'text/plain')})
    assert upload.status_code == 201
    state = WorkingBrief(repo).projection(case)
    settled = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={'request_key':'settle-context-input','expected_draft_version':state['draft_version'],'expected_input_version':state['input_version'],'document_ids':[upload.json()['id']]})
    assert settled.status_code == 200, settled.text
    facts=[]
    for i,text in enumerate(texts):
        f={'key':f'condition_{i}','label':f'Authored sourced condition {i}','role':'supplier_requirement' if i<98 else 'buyer_fact','value':text,'origin':'document_extraction','sources':[{'kind':'document','id':upload.json()['id'],'page':None,'passage':text}]}
        if i<98:f['requirement']={'key':f['key'],'label':f['label'],'value':text,'mandatory':True,'operator':'contains','value_type':'text'}
        facts.append(f)
    state=WorkingBrief(repo).projection(case)
    patched=client.patch(f'/api/cases/{case}/working-brief',json={'request_key':'large-source-context','expected_draft_version':state['draft_version'],'facts':facts})
    assert patched.status_code==200,patched.text
    state=WorkingBrief(repo).projection(case)
    payload={'request_key':'source-context-decision','expected_draft_version':state['draft_version'],'expected_confirmed_requirement_version':None,'expected_native_requirement_version':1,'selected_fact_ids':[f['id'] for f in state['facts'] if f['role']=='supplier_requirement']}
    decision=client.post(f'/api/cases/{case}/working-brief/decisions',json=payload)
    assert decision.status_code==200,decision.text
    body=decision.json();payload.update(request_key='confirm-source-context',decision_id=body['decision_id'],expected_decision_version=body['decision_version'],correction_note='Authored offline complete source review')
    confirmed=client.post(f'/api/cases/{case}/working-brief/confirm',json=payload)
    assert confirmed.status_code==200,confirmed.text
    return case,repo,actor,model,sent,upload.json()['id']


def test_large_source_backed_case_conversation_keeps_every_fact_rule_and_citation(client,monkeypatch):
    case,repo,actor,model,sent,document=large_brief(client,monkeypatch)
    before=deepcopy(WorkingBrief(repo).projection(case)['facts'])
    with acting_as(actor):
        turn=converse(repo,model,case,'brief',{'message':'Review the complete current sourced brief.','request_key':'complete-source-conversation'})
    assert turn['status']=='succeeded',turn['error']
    assert len(sent)==1
    prompt=sent[0][0]['messages'][1]['content']
    assert len(prompt.encode())<=128000
    data=json.JSONDecoder().raw_decode(prompt.split('\n',1)[1])[0]['case']
    rules={r['key']:{**data['requirements'].get('rule_defaults',{}),**r} for r in data['requirements']['requirements']}
    restored=[{**data['working_brief']['fact_defaults'], **deepcopy(fact)} for fact in data['working_brief']['facts']]
    for fact in restored:
        fact['sources']=[{**data['working_brief']['source_defaults'],**source} for source in fact['sources']]
    for fact in restored:
        if 'requirement_ref' in fact:fact['requirement']=deepcopy(rules[fact.pop('requirement_ref')])
        if fact.pop('value_ref',None)=='requirement.value':fact['value']=fact['requirement']['value']
        if fact.pop('label_ref',None)=='requirement.label':fact['label']=fact['requirement']['label']
        for source in fact['sources']:
            if source.get('passage_ref')=='fact.value':source.pop('passage_ref');source['passage']=fact['value']
    assert restored==before
    assert len(restored)==187 and len(rules)==98
    assert document in data['allowed_citation_ids']
    assert WorkingBrief(repo).projection(case)['facts']==before
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n']==0


def test_references_preserve_different_rules_qualifiers_and_native_inputs():
    from saqr.workflows.agent_conversation import shared_brief_facts
    native={'key':'scope','value':'4 chairs','mandatory':True}
    facts=[{'key':'scope','value':'4 chairs','requirement':{**native,'mandatory':False},'sources':[{'kind':'document','id':'doc-authored','page':'1','passage':'4 chairs only if the optional scope is approved.'}]},
           {'key':'exact','value':'Exact Café text\nwith spacing.','requirement':None,'sources':[{'kind':'document','id':'doc-authored','page':'1','passage':'Exact Café text\nwith spacing.'}]}]
    before=deepcopy(facts)
    result=shared_brief_facts(facts,[native])
    assert result[0]==facts[0]  # A same key cannot erase a different policy or qualifier.
    assert result[1]['value']==before[1]['sources'][0]['passage']
    assert result[1]['sources'][0]=={'kind':'document','id':'doc-authored','page':'1','passage_ref':'fact.value'}
    assert facts==before


def test_shared_rule_metadata_retains_every_difference_and_type():
    from saqr.workflows.agent_conversation import shared_requirement_fields
    rules=[{'key':'one','label':'One','value':4,'mandatory':True,'unit':'hours','weight':None},
           {'key':'two','label':'Two','value':4,'mandatory':False,'unit':'days','weight':None}]
    before=deepcopy(rules)
    common,rows=shared_requirement_fields(rules)
    assert common=={'weight':None}
    assert [{**common,**row} for row in rows]==before
    assert rules==before
    assert shared_requirement_fields([])==({},[])


def test_local_size_rejection_does_not_create_unknown_spending(client, monkeypatch):
    from saqr.controls.budget import budget_view
    case, repo, actor, model, sent, document = large_brief(client, monkeypatch)
    model._provider.narrative_input_bytes = 100
    with acting_as(actor):
        failed = converse(repo, model, case, 'brief', {'message': 'Review the complete sourced brief.', 'request_key': 'local-size-hold'})
    assert failed['status'] == 'failed' and failed['model']['not_sent'] is True
    assert sent == []
    with repo.database.read_snapshot() as connection:
        assert budget_view(connection, case)['legacy_usage_unknown'] is False
    model._provider.narrative_input_bytes = 128000
    with acting_as(actor):
        result = converse(repo, model, case, 'brief', {'message': 'Review the complete sourced brief.', 'request_key': 'deliberate-corrected-context'})
    assert result['status'] == 'succeeded', result['error']
    assert len(sent) == 1
    # An attempted legacy request remains unknown; the local exemption cannot erase it.
    repo.database.execute("UPDATE model_calls SET dispatch_state='attempted' WHERE case_id=? AND dispatch_state='not_sent'", (case,))
    with repo.database.read_snapshot() as connection:
        assert budget_view(connection, case)['legacy_usage_unknown'] is True


def test_exact_reference_never_substitutes_a_different_json_numeric_type():
    from saqr.workflows.agent_conversation import shared_brief_facts
    from saqr.storage.database import json_text
    native = {'key': 'quantity', 'label': 'Quantity', 'value': 1, 'mandatory': True}
    fact = {'key': 'quantity', 'label': 'Quantity', 'value': 1.0,
            'requirement': {**native, 'value': 1.0},
            'sources': [{'kind': 'document', 'id': 'authored', 'page': '1', 'passage': '1.0 item'}]}
    assert json_text(shared_brief_facts([fact], [native])) == json_text([fact])
