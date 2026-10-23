"""External model disclosure boundary for the approved unified workflow.

Private rows are assembled locally. Never infer public permission from missing flags.
"""
from copy import deepcopy


class PrivateContextRequired(ValueError):
    """Old real investigations need a fresh private-processing boundary."""



def public_source(source):
    return bool(not source.get('expired') and not source.get('directory_record_id') and not source.get('source_case_id')
        and not source.get('case_evidence_id') and source.get('source_profile_id') and source.get('url'))


def public_state(state):
    result=deepcopy(state);result['sources']=[s for s in result['sources'] if public_source(s)]
    # Screening diagnostics may contain private actual values and deep excluded
    # references. They are local authority, never language-model input.
    if result.get('report_retrieval'):
        result['report_retrieval'].pop('requirement_screening',None)
    ids={s['id'] for s in result['sources']}
    result['candidates']=[c for c in result['candidates'] if c['source_id'] in ids and all(x['source_id'] in ids for x in c.get('claims',[]))]
    result['findings']=[f for f in result.get('findings',[]) if f['source_id'] in ids]
    result['coverage']=[c for c in result.get('coverage',[]) if c.get('source_ids') and set(c['source_ids'])<=ids]
    for key in ('historical_suppliers','supplier_questions','resolution_history','open_points','gaps','plan_history'):result[key]=[]
    result['focus_question']=state['goal']
    result.pop('last_validation_error',None)
    from saqr.workflows.research_correction import feedback
    result['evidence_correction_feedback']=feedback(state)
    result.pop('evidence_correction',None)
    return result


def review_feedback(state, public):
    """A complete failed-item packet; never forward raw reviewer prose/history."""
    if state.get('phase')!='repair': return None
    from saqr.workflows.research_methods import final_review_items,review_fingerprint
    review=state.get('review') or {}
    if not review.get('complete') or review.get('fingerprint')!=review_fingerprint(state):
        raise PrivateContextRequired('Complete current evidence review is required before correction')
    native_items,_=final_review_items(state)
    public_items,packets=final_review_items(public)
    results=review.get('results',{})
    if set(results)!={item['item_id'] for item in native_items}:
        raise PrivateContextRequired('Complete current evidence review is required before correction')
    by_id={item['item_id']:item for item in public_items}
    ids={source['id'] for source in public['sources'] if public_source(source)}
    issues=[]
    for original in native_items:
        verdict=results[original['item_id']].get('text_support')
        if verdict=='supported': continue
        item=by_id.get(original['item_id'])
        if verdict not in {'unsupported','contradicted','unclear'} or not item or any(
                ref not in packets or packets[ref]['source_id'] not in ids for ref in item['evidence_refs']):
            raise PrivateContextRequired('Correction needs current public-only review items; private material stays local')
        issue={'item_id':item['item_id'],'kind':item['kind'],'text_support':verdict,
               'evidence_refs':item['evidence_refs'],
               'source_ids':sorted({packets[ref]['source_id'] for ref in item['evidence_refs']}),
               'reason':'Current text-support review rejected this item. Reassess it using exact public evidence; preserve unknowns.'}
        # Referenced items have the same public projection that passed the
        # external-review source fence. Unsourced prose is never disclosed.
        if item['evidence_refs']:
            issue['statement']=item['statement']
        issues.append(issue)
    if not issues: raise PrivateContextRequired('Correction requires a rejected current review item')
    return {'version':'public-review-feedback-v1','issues':issues}


def public_context(context,state, *, review_state=None):
    """Allowlisted fields only; derived private names/history cannot bypass source filtering."""
    ids={s['id'] for s in state.get('sources',[]) if public_source(s)}
    context.pop('requirement_screening',None)
    if context.get('report_retrieval'):
        context['report_retrieval'].pop('requirement_screening',None)
    for key in ('buyer_answers','saved_suppliers','historical_suppliers','supplier_questions','resolution_history',
                'review_issues','saved_item_ids','open_points','candidate_questions'):
        context.pop(key,None)
    context['sources']=[s for s in context.get('sources',[]) if s['id'] in ids]
    for key in ('working_findings','candidate_notes'):
        context[key]=[x for x in context.get(key,[]) if x.get('source_id') in ids]
    context['candidate_names']=[c['name'] for c in state.get('candidates',[]) if c['source_id'] in ids]
    context['coverage']=[c for c in context.get('coverage',[]) if c.get('source_ids') and set(c['source_ids'])<=ids]
    context['public_current_read_allowed']=False
    context['public_collection_authorized']=bool((state.get('unified') or {}).get('authorization',{}).get('automatic_public'))
    if not context['public_current_read_allowed']:context['available_links']=[]
    context['gaps']=[]
    context['previous_validation_error']=None
    feedback=state.get('evidence_correction_feedback')
    context['evidence_correction_feedback']=feedback if feedback and all(
        set(i['rejected_source_ids'])<=ids for i in feedback['issues']) else None
    # Reconstruct from native review state, not a caller-supplied packet.
    context.pop('public_review_feedback',None)
    if state.get('phase')=='repair':
        context['public_review_feedback']=review_feedback(review_state or state,state)
    context['source_checks']=[x for x in context.get('source_checks',[]) if x.get('source_id') in ids]
    # Receipt details stay local; only aggregate pool states/counts enter the external context.
    receipt=context.get('retrieval_receipt')
    if receipt and receipt.get('receipt'):
        receipt['receipt']={'pools':{p:{k:v for k,v in x.items() if k in {'status','records_returned','cutoff','actual_method','fallback_reason'}} for p,x in receipt['receipt']['pools'].items()}}
    return context
