"""Declared Brief records: complete strict rows, then the unchanged native schema."""
from copy import deepcopy
from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry


def _parts(schema):
    props=schema.get('properties',{})
    advisory='reply' in props
    if advisory:
        patch=props.get('proposed_patch',{})
        choices=patch.get('anyOf',[])
        proposal=next((v for v in choices if v.get('type')=='object' and 'facts' in v.get('properties',{})),{})
        fields=proposal.get('properties',{})
        if set(props)-{'reply','source_ids','proposed_patch','conversation_title'} or not {'reply','source_ids','proposed_patch'}<=set(props):
            raise ValueError('Brief records require the exact native advisory contract')
    else:
        fields=props
        if set(props)!={'facts','questions'}:raise ValueError('Brief records require the exact native preparation contract')
    if any(fields.get(k,{}).get('type')!='array' for k in ['facts','questions']):
        raise ValueError('Brief records require native fact and question arrays')
    return advisory,props,fields


def wire_schema(schema):
    advisory,props,fields=_parts(schema)
    def row(kind,values):
        return {'type':'object','properties':{'record':{'const':kind},**deepcopy(values)},
                'required':['record',*values],'additionalProperties':False}
    rows=[row('fact',{'fact':fields['facts']['items']}),row('question',{'question':fields['questions']['items']}),row('end',{})]
    if advisory:
        rows.extend([row('reply',{k:props[k] for k in ['reply','source_ids']}),row('proposal',{'present':{'type':'boolean'}})])
        if 'conversation_title' in props:rows.append(row('title',{'title':props['conversation_title']}))
    return {'anyOf':rows,'$defs':deepcopy(schema.get('$defs',{}))}


def instruction(schema):
    advisory,props,_=_parts(schema)
    common=('Return compact JSON RECORDS: exactly one complete JSON object per line. No outer object/array, Markdown fences, blank lines or prose outside records. '
        'Escape line breaks inside JSON strings as \\n. Never emit raw line breaks within a string. '
        'A fact row is {"record":"fact","fact":<one complete native fact>}; a question row is {"record":"question","question":<one complete native question>}. '
        'Copy exact native source IDs and source passages. Preserve every required native field; never invent IDs or evidence. '
        'Last row MUST be exactly {"record":"end"}, with no count. '
        'Saqr accepts nothing until every row and the entire assembled original native schema validate. ')
    if advisory:
        common+=('First row MUST be {"record":"reply","reply":"your helpful answer","source_ids":[]}. '
            'Then exactly one {"record":"proposal","present":false} when no brief change is proposed, or present=true followed by the full proposed fact/question rows. '
            'With present=false emit no fact/question rows. A complete proposal replaces the proposed_patch value only; the buyer still reviews it. ')
        if 'conversation_title' in props:common+='Include exactly one {"record":"title","title":"short case title"} before end. '
    else:common+='Emit all proposed fact rows, then any question rows, then end. Fact/question id must be null; native commands assign identities. '
    return common+'Each line must match this row schema: '


def decode_records(text,schema,*,loads):
    advisory,props,_=_parts(schema)
    lines=text.strip().split('\n')
    if not 1<=len(lines)<=65:raise ValidationError('Brief record batch is incomplete or exceeds its bound')
    validator=Draft202012Validator(wire_schema(schema),registry=Registry())
    records=[]
    for line in lines:
        row=loads(line);validator.validate(row);records.append(row)
    if records[-1]!={'record':'end'} or any(r['record']=='end' for r in records[:-1]):
        raise ValidationError('Brief records require exactly one final end marker')
    result={'facts':[],'questions':[]};reply=None;proposal=None;title=None;keys=set();questions=set();question_seen=False
    if advisory and (not records or records[0]['record']!='reply'):
        raise ValidationError('Brief advisory requires its reply first')
    for row in records[:-1]:
        kind=row['record']
        if kind=='reply':
            if reply is not None:raise ValidationError('Duplicate Brief reply')
            reply={k:row[k] for k in ['reply','source_ids']}
        elif kind=='proposal':
            if proposal is not None:raise ValidationError('Duplicate Brief proposal presence')
            proposal=row['present']
        elif kind=='title':
            if title is not None:raise ValidationError('Duplicate Brief title')
            title=row['title']
        elif kind=='fact':
            fact=row['fact'];key=fact['key']
            if key in keys or question_seen or advisory and proposal is not True:
                raise ValidationError('Duplicate, out-of-order or undeclared Brief fact')
            keys.add(key);result['facts'].append(fact)
        elif kind=='question':
            question_seen=True;question=row['question'];key=question['fact_key']
            if key in questions or advisory and proposal is not True:
                raise ValidationError('Duplicate or undeclared Brief question')
            questions.add(key);result['questions'].append(question)
    if advisory:
        if reply is None or proposal is None:raise ValidationError('Missing Brief reply or proposal presence')
        result={**reply,'proposed_patch':result if proposal else None}
        if 'conversation_title' in props:
            if title is None:raise ValidationError('Missing Brief title')
            result['conversation_title']=title
    return result
