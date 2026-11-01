"""Bounded schema diagnostics without model text, source IDs or source values."""
from jsonschema.exceptions import ValidationError

# Only application-owned vocabulary can appear in a persisted diagnostic.
FIELDS = frozenset('''action kind plan candidates findings finding_updates coverage
coverage_updates open_points open_point_updates removals retrieval_assessment
retrieval_action_id next_step conditions request_key area status source_refs
source_id evidence_ref quote_ref supplier_key candidate_ref name website summary
claims claim_key statement passage questions question requirement_key gap_owner
facts role label start_ref end_ref value_type number boolean operator unit purpose
reviewed_segments
rationale outcome reason items text_support buyer_question option_id basis'''.split())
KEYWORDS = frozenset('''type required additionalProperties enum const minItems maxItems
uniqueItems minLength maxLength pattern minimum maximum anyOf oneOf allOf contains
minContains maxContains maxProperties minProperties falseSchema'''.split())


def schema_diagnostic(error):
    if not isinstance(error, ValidationError):
        return {'code':'schema_resolution'}
    keyword = error.validator if error.validator in KEYWORDS else 'schema'
    path = ['item' if isinstance(part, int) else part if part in FIELDS else 'field'
            for part in list(error.absolute_path)[:12]]
    result = {'code':'response_schema', 'keyword':keyword, 'path':path}
    if keyword == 'required' and isinstance(error.instance, dict):
        result['missing_fields'] = [field for field in error.validator_value
                                    if field in FIELDS and field not in error.instance][:12]
    return result
