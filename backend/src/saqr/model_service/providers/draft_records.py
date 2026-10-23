"""Declared IFM draft records: lossless assembly, never malformed-JSON repair."""
from copy import deepcopy
from jsonschema import ValidationError

KEY = 'x-saqr-draft-wire'
VERSION = 'records-v2'
# Every absent repeated record means an empty mutation list, not deleted saved work.
LISTS = {'finding':'findings', 'finding_update':'finding_updates',
         'open_point':'open_points', 'open_point_update':'open_point_updates',
         'coverage':'coverage', 'coverage_update':'coverage_updates', 'removal':'removals'}


def _shape(schema):
    props = schema.get('properties', {})
    if (schema.get(KEY) != VERSION or schema.get('type') != 'object'
            or props.get('candidates', {}).get('type') != 'array'
            or 'outcome' in props or 'candidate_ref' not in schema.get('$defs', {}).get('ResearchCandidate', {}).get('required', [])
            or any(name not in props for name in (*LISTS.values(), 'retrieval_assessment'))):
        raise ValueError('Draft records require the complete current flat native contract')
    return props, schema['$defs']['ResearchCandidate']


def wire_schema(schema):
    """Describe each short record using the same frozen field definitions."""
    props, candidate = _shape(schema)
    header = {k:deepcopy(v) for k,v in props.items() if k not in {*LISTS.values(), 'candidates', 'retrieval_assessment'}}
    def row(kind, fields, required):
        return {'type':'object', 'properties':{'record':{'const':kind}, **fields},
                'required':['record', *required], 'additionalProperties':False}
    def object_schema(ref):
        return deepcopy(schema['$defs'][ref.rsplit('/', 1)[-1]])
    assessment = object_schema('#/$defs/RetrievalAssessment')
    ap = {k:v for k,v in assessment['properties'].items() if k != 'conditions'}
    supplier = {k:deepcopy(v) for k,v in candidate['properties'].items() if k not in {'claims', 'questions'}}
    supplier['supplier_key'] = {'type':'string', 'pattern':r'^s[1-8]$'}
    condition = object_schema('#/$defs/RetrievalCondition')
    claim = object_schema('#/$defs/ResearchClaim')
    rows = [row('header', header, ['action','rationale','plan']),
            row('assessment', ap, [k for k in assessment['required'] if k != 'conditions']),
            {'allOf':[row('condition', condition.get('properties', {}), condition.get('required', [])),
                      {**condition, 'additionalProperties':True}]},
            row('supplier', supplier, ['supplier_key', *[k for k in candidate['required'] if k not in {'claims','questions'}]]),
            row('claim', {'supplier_key':{'type':'string','pattern':r'^s[1-8]$'}, **claim['properties']}, ['supplier_key', *claim['required']])]
    # Conditional RetrievalCondition branches are kept intact; add the discriminator
    # to each branch so strict additionalProperties rejects no legitimate row.
    if 'anyOf' in condition:
        rows[2] = {'anyOf':[row('condition', c['properties'], c['required']) for c in condition['anyOf']]}
        # Conditions also carry native key-specific constraints at canonical validation.
    for kind,name in LISTS.items():
        item = props[name]['items']; item = object_schema(item['$ref']) if '$ref' in item else item
        rows.append(row(kind, item['properties'], item['required']))
    rows.append(row('end', {}, []))
    # Include only referenced definitions, so the wire instruction does not
    # duplicate the entire canonical contract inside every request.
    result={'anyOf':rows};needed=set();pending=[rows]
    while pending:
        item=pending.pop()
        if isinstance(item,list):pending.extend(item)
        elif isinstance(item,dict):
            ref=item.get('$ref')
            if isinstance(ref,str) and ref.startswith('#/$defs/'):
                name=ref.rsplit('/',1)[-1]
                if name not in needed:
                    needed.add(name);definition=deepcopy(schema['$defs'][name])
                    result.setdefault('$defs',{})[name]=definition;pending.append(definition)
            pending.extend(item.values())
    return result


INSTRUCTION = (
    'Return JSON RECORDS, exactly one compact JSON object per line. No outer object/array, Markdown, blank lines or explanation. '
    'First header: record=header plus action, rationale, exact native plan, and any non-list draft fields you need. '
    'Second assessment: record=assessment plus retrieval_action_id, next_step and reason; do NOT nest conditions. '
    'Then one record=condition per confirmed research_conditions key, with its exact request_key, area, status, source_refs, reason and gap_owner. '
    'Use record=finding_update/open_point_update for explicit mutations; unchanged saved work is retained. '
    'Use record=supplier with supplier_key=s1..s8 and the exact supplier fields, candidate_ref and quote_ref; NO claims/questions arrays. '
    'For each claim emit a separate record=claim with the SAME supplier_key and that claim\'s own exact fields/source_id/quote_ref. '
    'Place claims after their supplier. New suppliers have candidate_ref=""; updates copy an existing candidate_ref exactly. '
    'Every retained public supplier and its retained claim keys must be explicitly addressed during correction. '
    'Never emit derived outcome, coverage, questions or supplier qualification. '
    'Last record MUST be exactly {"record":"end"}. Do not emit a row count; Saqr counts records and validates required native IDs itself. '
    'Every line must independently match one row in the following wire schema. Saqr assembles the complete canonical decision '
    'and validates its FULL original schema and exact native IDs/evidence before accepting ANY of it. '
    'An absent repeated record means an empty mutation list; it does not remove saved material. '
)


def decode_records(text, schema, *, loads):
    """Reject incomplete/ambiguous batches; construct only explicitly declared fields."""
    props, candidate = _shape(schema)
    lines = text.strip().split('\n')
    if not 3 <= len(lines) <= 255:
        raise ValidationError('Draft record batch is incomplete or exceeds its bound')
    # No row is accepted on its own. The provider validates this complete wire
    # schema and canonical object before producing a ModelResponse.
    from jsonschema import Draft202012Validator
    from referencing import Registry
    validator = Draft202012Validator(wire_schema(schema), registry=Registry())
    records = []
    for line in lines:
        value = loads(line)
        validator.validate(value)
        records.append(value)
    if (records[0]['record'] != 'header' or records[1]['record'] != 'assessment'
            or records[-1] != {'record':'end'}):
        raise ValidationError('Draft records need one header, assessment and fixed final end marker')
    result = {k:[] for k in LISTS.values()}
    result.update(candidates=[])
    result.update({k:v for k,v in records[0].items() if k != 'record'})
    result['retrieval_assessment'] = {k:v for k,v in records[1].items() if k != 'record'}
    result['retrieval_assessment']['conditions'] = []
    suppliers = {}; conditions = set(); claim_keys = set()
    for row in records[2:-1]:
        kind = row['record']; value = {k:v for k,v in row.items() if k != 'record'}
        if kind == 'condition':
            if value['request_key'] in conditions:
                raise ValidationError('Duplicate draft condition')
            conditions.add(value['request_key'])
            result['retrieval_assessment']['conditions'].append(value)
        elif kind == 'supplier':
            key = value.pop('supplier_key')
            if key in suppliers:
                raise ValidationError('Duplicate draft supplier key')
            suppliers[key] = {**value, 'claims':[], 'questions':[]}
            result['candidates'].append(suppliers[key])
        elif kind == 'claim':
            key = value.pop('supplier_key'); identity = (key, value['claim_key'])
            if key not in suppliers or identity in claim_keys:
                raise ValidationError('Orphan or duplicate draft claim')
            claim_keys.add(identity); suppliers[key]['claims'].append(value)
        elif kind in LISTS:
            result[LISTS[kind]].append(value)
        else:
            raise ValidationError('Unexpected header, assessment or end inside a draft batch')
    return result
