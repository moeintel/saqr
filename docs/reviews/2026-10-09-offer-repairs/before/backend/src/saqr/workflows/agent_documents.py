"""Source-linked commercial offer proposals inside one durable case."""
from __future__ import annotations

from saqr.agents.commercial_analysis import analyse_offer
from saqr.language.extraction.commercial import extract_offer
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.repository import new_id

ROLES = {
    'brief':'Sourcing Brief Agent', 'research':'Market Research Agent',
    'qualification':'Qualification Agent', 'outreach':'Outreach & Negotiation Agent',
    'comparison':'Commercial Intelligence Agent',
}


def get_analysis(repository, case_id, analysis_id):
    repository.require_case(case_id)
    row = repository.database.fetch_one('SELECT * FROM agent_analyses WHERE id=? AND case_id=?',(analysis_id,case_id))
    if not row:
        raise KeyError('Agent analysis not found in this case')
    row['body'] = read_json(row.pop('body_json'))
    row['model'] = read_json(row.pop('model_json'))
    row['is_stale'] = row['context_fingerprint'] != repository.context_fingerprint(case_id)
    return row


def analyse_document(repository, model, case_id, agent, payload):
    if agent != 'comparison':
        raise ValueError('Offer analysis belongs to Commercial Intelligence; use the other agents for their own jobs')
    case = repository.require_case(case_id)
    if case['status'] == 'stopped':
        raise ValueError('Stopped cases cannot run an agent')
    supplier_id = payload.get('supplier_id')
    if supplier_id:
        repository.require_supplier(case_id,supplier_id)
    if agent in {'qualification','outreach','comparison'} and not supplier_id:
        raise ValueError('Choose the supplier this document belongs to')
    document = repository.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?',(payload['document_id'],case_id))
    if not document:
        raise KeyError('Document not found in this case')
    if document.get('supplier_id') and document['supplier_id'] != supplier_id:
        raise PermissionError('Document belongs to another supplier; choose its owner')
    prior = repository.database.fetch_one('SELECT id,agent,document_id,supplier_id FROM agent_analyses WHERE case_id=? AND request_key=?',(case_id,payload['request_key']))
    if prior:
        if prior['agent'] != agent or prior['document_id'] != document['id'] or prior['supplier_id'] != supplier_id:
            raise ValueError('Request key was already used for different agent inputs')
        return get_analysis(repository,case_id,prior['id'])
    pages = read_json(document['pages_json'],[])
    if not pages or not any(p['text'].strip() for p in pages):
        raise ValueError('Document has no readable source pages. Use a text-bearing PDF, DOCX, XLSX, CSV or text file.')
    if sum(len(p['text']) for p in pages) > 150000:
        raise ValueError('Document exceeds this analysis budget. Split it into coherent sections with their conditions.')
    fingerprint = repository.context_fingerprint(case_id)
    requirements = repository.get_case_view(case_id)['requirements']['requirements']
    try:
        offer, attribution = extract_offer(model,pages,case_id,requirements=requirements,buyer_instruction=payload.get('instruction',''))
    except (ValueError, TypeError) as exc:
        repository.database.execute('''INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,error,created_at)
        VALUES (?,?,?,?,'commercial-extraction-v1','failed',?,?)''',
        (new_id('model'),case_id,type(model).__name__,getattr(model,'model_id','unknown'),str(exc)[:800],utc_now()))
        raise
    body = {'offer':offer.model_dump(),'assessment':analyse_offer(offer,repository.evidence(case_id))}
    now, analysis_id = utc_now(),new_id('analysis')
    # Retain observed usage even if the case changes before the proposal can be saved.
    repository.database.execute('''INSERT INTO model_calls(id,case_id,provider,model_id,model_version,prompt_version,status,latency_ms,input_units,output_units,cost,created_at)
        VALUES (?,?,?,?,?,'commercial-extraction-v1',?,?,?,?,?,?)''',
        (new_id('model'),case_id,attribution['provider'],attribution.get('model_id') or 'not_configured',attribution.get('model_version'),
         'fallback' if attribution['provider'] == 'deterministic_table_extraction' else 'succeeded',
         attribution.get('latency_ms'),attribution.get('input_units'),attribution.get('output_units'),attribution.get('cost'),now))
    with repository.database.transaction() as connection:
        if connection.execute('SELECT status FROM cases WHERE id=?',(case_id,)).fetchone()[0] == 'stopped' or fingerprint != repository.context_fingerprint(case_id):
            raise ValueError('Case changed during analysis. Run the agent with current inputs.')
        existing = connection.execute('SELECT id,agent,document_id,supplier_id FROM agent_analyses WHERE case_id=? AND request_key=?',(case_id,payload['request_key'])).fetchone()
        if existing:
            if existing['agent'] != agent or existing['document_id'] != document['id'] or existing['supplier_id'] != supplier_id:
                raise ValueError('Request key was already used for different agent inputs')
            return get_analysis(repository,case_id,existing['id'])
        connection.execute('''INSERT INTO agent_analyses(id,case_id,agent,supplier_id,document_id,request_key,context_fingerprint,body_json,model_json,status,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,'proposed',?)''',(analysis_id,case_id,agent,supplier_id,document['id'],payload['request_key'],fingerprint,json_text(body),json_text(attribution),now))
        repository._audit(connection,case_id,ROLES[agent],'agent_document_analysed',{'analysis_id':analysis_id,'document_id':document['id'],'provider':attribution.get('provider')})
    return get_analysis(repository,case_id,analysis_id)
