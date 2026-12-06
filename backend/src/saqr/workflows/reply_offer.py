"""Draft an offer from one saved inbound reply; the buyer still records it."""
from saqr.storage.database import json_digest,json_text,read_json,utc_now
from saqr.storage.repository import new_id
from saqr.language.extraction.commercial import extract_offer,extract_table_offer,validate_sources
from saqr.agents.commercial_analysis import analyse_offer
from saqr.workflows.agent_documents import _record_model_call
from saqr.model_service.service import accounted_model


def message(repository,case_id,message_id):
    repository.require_result_read(case_id)
    row=repository.database.fetch_one("SELECT * FROM messages WHERE id=? AND case_id=? AND direction='inbound'",(message_id,case_id))
    if not row:raise KeyError('Saved supplier reply not found in this case')
    repository.require_supplier(case_id,row['supplier_id'])
    return row


def source_binding(source):
    return json_digest({key:source[key] for key in ('id','case_id','supplier_id','direction','subject','body')})


def read(repository,case_id,message_id,request_key):
    from saqr.language.extraction.reply import VERSION
    source=message(repository,case_id,message_id)
    row=repository.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE case_id=? AND message_id=? AND request_key=?',(case_id,message_id,request_key))
    if not row:raise KeyError('Reply offer review not found')
    body=read_json(row['body_json']) if row['body_json'] else None
    model=read_json(row['model_json']) if row['model_json'] else None
    old_interpretation=bool(body and body.get('interpretation') is not None and model
        and model.get('fact_method')=='reply_source_selection' and model.get('prompt_version')!=VERSION)
    current=(not old_interpretation and row['source_sha256']==source_binding(source)
        and row['context_fingerprint']==repository.context_fingerprint(case_id)
        and source['status']=='needs_review' and repository.require_case(case_id)['status']!='stopped')
    result={'id':row['id'],'status':row['status'],'current':current,'message_id':message_id,
        'requirement_version':row['requirement_version'],'body':body if current else None,
        'model':model,
        'error':row['error'] if current else None,
        'notice':'Buyer review required; no supplier message, approval or purchase is performed.' if current else 'The source or case changed; this historical review cannot populate a current offer.'}
    if old_interpretation:
        result['notice']='This reply interpretation used an older review version. Start a new review of the current reply; the earlier result and usage remain saved.'
    repository.require_result_read(case_id)
    latest=message(repository,case_id,message_id)
    if (source_binding(latest)!=row['source_sha256'] or latest['status']!='needs_review'
            or repository.require_case(case_id)['status']=='stopped'
            or row['context_fingerprint']!=repository.context_fingerprint(case_id)):
        result.update(current=False,body=None,error=None,
            notice='The source or case changed; this historical review cannot populate a current offer.')
    return result


def prepare(repository,model,case_id,message_id,payload):
    source=message(repository,case_id,message_id);case=repository.require_case(case_id)
    if case['status']=='stopped' or source['status']!='needs_review':raise ValueError('Only a current saved reply awaiting buyer review can be analysed')
    method=payload['method'];key=payload['request_key']
    fingerprint=json_digest({'message_id':message_id,'method':method})
    context=repository.context_fingerprint(case_id);sha=source_binding(source)
    with repository.database.transaction() as con,repository.database.bind_reads(con):
        repository.require_result_publication(case_id,con)
        old=con.execute('SELECT * FROM reply_offer_reviews WHERE case_id=? AND request_key=?',(case_id,key)).fetchone()
        if old:
            if old['input_fingerprint']!=fingerprint:raise ValueError('This request key has different retained reply inputs')
            if old['status']=='proposed':return read(repository,case_id,message_id,key)
            raise ValueError('This reply request already ran or was interrupted. Inspect it before deliberately starting another review.')
        if context!=repository.context_fingerprint(case_id) or source_binding(message(repository,case_id,message_id))!=sha:
            raise ValueError('Reply or case changed before offer review')
        con.execute('''INSERT INTO reply_offer_reviews(id,case_id,message_id,supplier_id,request_key,input_fingerprint,
            context_fingerprint,source_sha256,requirement_version,status,created_at,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,'pending',?,?)''',(new_id('replyreview'),case_id,message_id,source['supplier_id'],key,fingerprint,
                context,sha,case['active_requirement_version'],utc_now(),utc_now()))
    attribution={};permission_withheld=False
    try:
        pages=[{'page':1,'text':source['body'],'rows':[]}]
        interpretation=None
        if method=='deterministic':
            offer=extract_table_offer(pages);validate_sources(offer,pages)
            attribution={'provider':'deterministic_table_extraction','not_sent':True,'fact_method':'explicit_table'}
        elif getattr(accounted_model(model,repository),'reply_source_selection',False):
            from saqr.language.extraction.reply import extract
            view=repository.get_case_view(case_id)
            interpretation,offer,attribution=extract(model,pages,case_id,repository=repository,operation_key='reply-offer:'+key,
                requirements=view['requirements']['requirements'],
                buyer_questions=[q['question'] for q in view['questions'] if q['status']=='open' and not q['supplier_id']])
        else:
            offer,attribution=extract_offer(model,pages,case_id,repository=repository,operation_key='reply-offer:'+key,
                requirements=repository.requirement_versions(case_id)[-1]['requirements'])
        if attribution.get('failed_attempt'):
            failed=attribution['failed_attempt']
            _record_model_call(repository,case_id,failed,'failed',failed['error'],model=model)
        _record_model_call(repository,case_id,attribution,
            'fallback' if attribution['provider']=='deterministic_table_extraction' else 'succeeded',model=model)
        result={'offer':offer.model_dump() if offer else None,'assessment':analyse_offer(offer,source_context={}) if offer else None,
            'interpretation':interpretation,
            'source_message_id':message_id,'source_sha256':sha}
        body_json=json_text(result);model_json=json_text(attribution)
        with repository.database.transaction() as con,repository.database.bind_reads(con):
            repository.require_result_publication(case_id,con)
            current=message(repository,case_id,message_id)
            if (context!=repository.context_fingerprint(case_id) or source_binding(current)!=sha
                    or current['status']!='needs_review'):raise ValueError('Reply or case changed during analysis; output withheld')
            from saqr.controls.provider_data import ProviderDataPermissions
            try:
                ProviderDataPermissions(repository).require_publication(case_id,model,attribution,
                    tasks={'clarification','commercial_extraction','commercial_review'})
            except PermissionError:
                permission_withheld=True
                raise
            con.execute("UPDATE reply_offer_reviews SET status='proposed',body_json=?,model_json=?,updated_at=? WHERE case_id=? AND request_key=?",
                (body_json,model_json,utc_now(),case_id,key))
            repository._audit(con,case_id,'buyer','reply_offer_proposed',{'message_id':message_id,'request_key':key,'method':method})
    except Exception as exc:
        failed=getattr(exc,'model_attribution',{}) or getattr(exc,'attribution',{}) or attribution
        if failed and not permission_withheld:
            _record_model_call(repository,case_id,failed,'failed','Reply offer review failed native validation or publication.',model=model)
        repository.database.execute("UPDATE reply_offer_reviews SET status='failed',error=?,updated_at=? WHERE case_id=? AND request_key=?",
            ('Offer review failed; no quotation or supplier action was recorded.',utc_now(),case_id,key))
        repository.require_result_read(case_id)
        raise
    return read(repository,case_id,message_id,key)
