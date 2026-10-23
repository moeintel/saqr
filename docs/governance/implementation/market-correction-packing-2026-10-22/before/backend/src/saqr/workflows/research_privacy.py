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


def public_context(context,state):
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
    context['source_checks']=[x for x in context.get('source_checks',[]) if x.get('source_id') in ids]
    # Receipt details stay local; only aggregate pool states/counts enter the external context.
    receipt=context.get('retrieval_receipt')
    if receipt and receipt.get('receipt'):
        receipt['receipt']={'pools':{p:{k:v for k,v in x.items() if k in {'status','records_returned','cutoff','actual_method','fallback_reason'}} for p,x in receipt['receipt']['pools'].items()}}
    return context
