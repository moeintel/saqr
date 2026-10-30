"""Passive domain prerequisites. Native execution guards always recheck admission."""
from datetime import UTC, datetime

SUPPORTED = frozenset({'edit_brief', 'parse_attachment', 'summarize_attachment', 'lookup_records', 'explore_records',
                       'check_availability', 'check_affordability', 'qualify_supplier',
                       'draft_outreach', 'draft_clarification', 'compare_offers', 'save_candidates'})
DISABLED = frozenset({'external_collection', 'dispatch_supplier', 'purchase', 'award',
                      'private_external_sharing', 'deployment'})


def evaluate_action(snapshot, actor, action, current_time=None):
    """Snapshot must come from current native reads, never model-supplied flags.

    Missing native proof fails closed. Eligibility creates no reservation, grant,
    supplier verdict, network request or queue. Time is explicit for expiry tests.
    """
    now = current_time or datetime.now(UTC)
    blockers = []

    def require(condition, code, detail, related=None):
        if not condition:
            blockers.append(dict(code=code, detail=detail, question_or_decision_id=related))

    require(bool(actor) and snapshot.get('can_operate') is True, 'case_access',
            'A current account with case operating access is required.')
    require(not snapshot.get('stopped', True), 'case_stopped', 'This case is stopped.')
    if action in DISABLED:
        require(False, 'capability_disabled', 'This action remains disabled in this delivery.')
    elif action not in SUPPORTED:
        require(False, 'unsupported_action', 'No supported native action is available for this request.')
    else:
        if action != 'edit_brief':
            require(not snapshot.get('paused', True), 'case_paused', 'Resume this case before continuing work.')
            require(snapshot.get('inputs_settled') is True, 'inputs_pending', 'Settle selected inputs before preparing work.')
        if action in {'parse_attachment', 'summarize_attachment'}:
            require(snapshot.get('accessible_attachment') is True, 'attachment_required', 'Choose a saved accessible attachment.')
        if action == 'summarize_attachment':
            assistance = snapshot.get('ai_assistance') or {}
            require(assistance.get('can_send') is True, 'ai_blocked',
                    (assistance.get('blockers') or [{'detail': 'Current AI admission checks are required.'}])[0]['detail'])
        if action in {'lookup_records', 'explore_records', 'save_candidates'}:
            require(snapshot.get('useful_query') is True, 'query_required', 'A useful bounded research query is required.')
            require(snapshot.get('research_scope_confirmed') is True, 'research_scope_required',
                    'Confirm the exact research scope and finite limits first.')
            if action in {'lookup_records', 'explore_records'}:
                require(snapshot.get('research_window_open') is True, 'original_research_limits',
                        'The original research deadline and request allowance must be verified before continuing.')
            if action == 'explore_records':
                require(snapshot.get('index_checkpoint_current') is True, 'index_checkpoint_required',
                        'A current native index-first checkpoint is required before research planning.')
            require(snapshot.get('source_policy_current') is True, 'source_policy_required', 'Current source policy and access checks are required.')
            require(snapshot.get('research_accounting_ready') is True, 'research_accounting',
                    'Current research accounting must be verified; reconcile existing usage before continuing.')
        if action == 'save_candidates':
            require(snapshot.get('index_checkpoint_current') is True, 'index_checkpoint_required', 'A current native index-first checkpoint is required for handoff.')
            require(snapshot.get('reviewed_candidates_current') is True, 'complete_review_required',
                    'A complete current native evidence review is required; candidate count is not readiness.')
        if action in {'qualify_supplier', 'draft_outreach', 'draft_clarification', 'compare_offers', 'check_availability', 'check_affordability'}:
            require(snapshot.get('confirmed_requirements_current') is True, 'confirmed_requirements_required',
                    'Confirm the current purchasing constraints before this action.')
        if action in {'qualify_supplier', 'draft_outreach', 'draft_clarification'}:
            require(snapshot.get('supplier_available') is True, 'supplier_required', 'A current native supplier record is required.')
        if action == 'draft_outreach':
            require(snapshot.get('draft_authority') is True, 'draft_authority_required', 'Current native draft authority is required.')
            assistance = snapshot.get('draft_assistance') or {}
            require(assistance.get('can_send') is True, 'draft_ai_blocked',
                    (assistance.get('blockers') or [{'detail': 'Current AI setup, data permission and operating allowance are required for a draft.'}])[0]['detail'])
        if action == 'draft_clarification':
            require(snapshot.get('clarification_authority') is True, 'clarification_authority_required',
                    'Current native clarification authority is required.')
            assistance = snapshot.get('clarification_assistance') or {}
            require(assistance.get('can_send') is True, 'clarification_ai_blocked',
                    (assistance.get('blockers') or [{'detail': 'Exact clarification task permission and allowance are required.'}])[0]['detail'])
        if action == 'compare_offers':
            require(snapshot.get('compare_authority') is True, 'compare_authority_required', 'Current native comparison authority is required.')
            require(snapshot.get('quotations_available') is True, 'quotations_required', 'Current native quotations are required; incomplete comparisons remain partial.')
        if action == 'check_availability':
            require(snapshot.get('confirmed_date') is True, 'date_required', 'A confirmed date is required for an availability claim.')
            require(snapshot.get('availability_evidence') is True, 'availability_evidence_required', 'Current supplier evidence must support availability.')
        if action == 'check_affordability':
            require(snapshot.get('purchase_budget_known') is True, 'purchase_budget_required', 'A purchase budget is required for an affordability claim.')
            require(snapshot.get('affordability_evidence') is True, 'affordability_evidence_required', 'Current complete costs must support affordability.')
        if action != 'edit_brief':
            for question in snapshot.get('questions', []):
                if question.get('status') != 'open':
                    continue
                if not question.get('mapped') or action in question.get('blocks', []):
                    require(False, 'buyer_question', question.get('reason') or 'A material buyer question needs review.', question.get('id'))

    return dict(action=action, eligible=not blockers, blockers=blockers,
                basis_versions=snapshot.get('basis_versions', {}), evaluated_at=now.isoformat(),
                required_confirmation=next((b for b in blockers if b['code'] in
                    {'confirmed_requirements_required', 'research_scope_required'}), None))
