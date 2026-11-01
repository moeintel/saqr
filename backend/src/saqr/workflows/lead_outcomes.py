"""Typed native outcomes for coordination; never import another agent's prose."""
from saqr.storage.database import json_digest


def supplier_ref(supplier_id):
    return 'supplier_' + json_digest(supplier_id)[:20]


def native_outcomes(repository, case_id, permitted_requirement_keys, *, constraints_withheld=False):
    view = repository.get_case_view(case_id)
    # A verdict can disclose its private supporting input even without a quote.
    # Keep that entire outcome lane local, including aggregate counts and reasons.
    if constraints_withheld or any(e.get('confidentiality') == 'private' for e in view['evidence']):
        return {'visibility': 'retained_locally', 'qualifications': [], 'comparison': None}
    qualifications = []
    for item in view['qualifications']:
        current = not item['is_stale']
        qualifications.append({
            'supplier_ref': supplier_ref(item['supplier_id']),
            'current': current,
            'status': item['qualification_status'] if current else 'needs_recheck',
            'conditions': [{'key': gate['key'], 'status': gate['status']}
                           for gate in item['gates']
                           if current and gate['key'] in permitted_requirement_keys],
        })
    package = view['latest_decision_package']
    comparison = None if not package else {
        'current': not package['is_stale'],
        'status': package['status'] if not package['is_stale'] else 'needs_recheck',
        'buyer_decision_required': True,
    }
    if comparison and not package['is_stale'] and package['recommendation'].get('completion'):
        counts = package['recommendation']['completion']
        comparison['completion'] = {key: counts[key] for key in (
            'qualified_supplier_count', 'comparable_offer_count',
            'minimum_qualified_suppliers', 'minimum_comparable_quotes')}
    return {'visibility': 'native_status_only', 'qualifications': qualifications, 'comparison': comparison}
