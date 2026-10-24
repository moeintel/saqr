"""Deterministic source-purpose and date checks; relevance is not authority."""
from datetime import UTC, datetime
import hashlib
import re
from saqr.storage.database import json_text

POLICY_VERSION='research-sources-v5-2026-10-18'


def question_key(text):
    if re.search(r'\bauthori[sz]|\bcertif',text,re.I):return 'authorization'
    if re.search(r'\bregist|\blicen[cs]',text,re.I):return 'registration'
    if re.search(r'\bmembership',text,re.I):return 'membership'
    return ''


def required_family(key):
    # Every purpose in a combined question must be supported by the source role.
    text=re.sub(r'[_-]+',' ',key.casefold())
    groups=[]
    if re.search(r'authori[sz]|certif|reseller',text):groups.append({'issuer','manufacturer'})
    if re.search(r'regist|licen[cs]',text):groups.append({'register','issuer'})
    if 'membership' in text:groups.append({'association'})
    if re.search(r'\binsur|\baccredit',text):groups.append({'issuer'})
    return set.intersection(*groups) if groups else set()


def regulated_purpose(key):
    text=re.sub(r'[_-]+',' ',key.casefold())
    return bool(re.search(r'authori[sz]|certif|reseller|regist|licen[cs]|membership|\binsur|\baccredit',text))


def identifies(text, entity):
    text=' '.join(text.casefold().split());entity=' '.join(entity.casefold().split())
    return bool(entity and re.search(r'(?<!\w)'+re.escape(entity)+r'(?!\w)',text))


def claim_purpose(state, key, text=''):
    rule=next((r for r in (state.get('source_policy') or {}).get('rules',[]) if r['key']==key),{})
    return ' '.join([key,rule.get('label',''),text])


def candidate_checks(state, candidate):
    sources={s['id']:s for s in state.get('sources',[])}
    checks=[source_check(sources.get(candidate['source_id'],{}),'identity',entity=candidate['name'])]
    checks += [source_check(sources.get(c['source_id'],{}),claim_purpose(state,c['claim_key'],c['statement']),entity=candidate['name']) for c in candidate.get('claims',[])]
    return checks


def freshness_days(key):
    return 180 if 'portfolio' in key.casefold() and not regulated_purpose(key) else 30


def source_check(source,key='',*,entity=''):
    if source.get('expired') or source.get('evidence_status') in {'superseded','contradicted'}:
        return {'status':'unresolved','reason':'Expired, superseded or contradicted evidence'}
    if source.get('type') not in {'page','saved_record','recorded_reply'}:
        return {'status':'lead_only','reason':'Discovery or historical input requires current investigation'}
    now=datetime.now(UTC)
    try:
        stamp=datetime.fromisoformat(source.get('retrieved_at') or '')
        stamp=stamp.replace(tzinfo=stamp.tzinfo or UTC)
        expiry=datetime.fromisoformat(source['valid_until']) if source.get('valid_until') else None
        if expiry:expiry=expiry.replace(tzinfo=expiry.tzinfo or UTC)
        maximum=freshness_days(key)
        if stamp>now or (now-stamp).total_seconds()>maximum*86400 or (expiry and expiry<now):
            return {'status':'needs_refresh','reason':'Evidence is outside this question’s date policy'}
    except (ValueError,TypeError):return {'status':'needs_refresh','reason':'Missing or malformed source date'}
    if source.get('type') in {'saved_record','recorded_reply'} and source.get('evidence_status') not in {'supported','supplier_stated'}:
        return {'status':'unresolved','reason':'Saved evidence is not supported or supplier-stated'}
    family=source.get('source_family','supplier')
    if key=='identity' and family not in {'supplier','manufacturer'}:
        return {'status':'lead_only','reason':'Directory or authority records remain leads; inspect the supplier’s own identity source'}
    allowed=required_family(key)
    if regulated_purpose(key) and (not allowed or family not in allowed):
        return {'status':'wrong_source','reason':'This question needs an applicable issuer/register/association source'}
    if allowed and entity and not identifies(source.get('text',''),entity):
        return {'status':'wrong_subject','reason':'Required authority evidence does not identify the candidate'}
    return {'status':'usable','reason':'Source is eligible for this claim purpose; text support and qualification remain separate'}


def policy_snapshot(requirements,goal=''):
    rules=[{'key':r['key'],'label':r.get('label',''),'families':sorted(required_family(r['key']+' '+r.get('label',''))),'mandatory':bool(r.get('mandatory'))} for r in requirements]
    purpose=goal if regulated_purpose(goal) else ''
    return {'version':POLICY_VERSION,'rules':rules,'answer_purpose':purpose,'digest':hashlib.sha256(json_text([POLICY_VERSION,rules,purpose]).encode()).hexdigest()}


def policy_checks(state):
    sources={s['id']:s for s in state.get('sources',[])};checks=[]
    for area in state.get('coverage',[]):
        for key in area.get('requirement_keys',[]) or ['general']:
            outcomes=[source_check(sources[sid],claim_purpose(state,key)) for sid in area.get('source_ids',[]) if sid in sources]
            checks.append({'area':area['area'],'requirement_key':key,'status':'usable' if any(o['status']=='usable' for o in outcomes) else 'unresolved','sources':outcomes})
    for candidate in state.get('candidates',[]):
        for check in candidate_checks(state,candidate):
            checks.append({'candidate':candidate['name'],**check})
    for finding in state.get('findings',[]):
        key=finding['statement'] if regulated_purpose(finding['statement']) else ''
        checks.append({'finding':finding['statement'],'requirement_key':key,**source_check(sources.get(finding['source_id'],{}),key)})
    for resolution in state.get('resolution_history',[]):
        previous=resolution.get('previous')
        purpose=(previous.get('statement') or previous.get('question') or '') if isinstance(previous,dict) else ''
        outcomes=[source_check(sources.get(e['source_id'],{}),purpose) for e in resolution.get('evidence',[])]
        checks.append({'resolution':resolution.get('reason',''),'status':'usable' if outcomes and all(o['status']=='usable' for o in outcomes) else 'unresolved','sources':outcomes})
    for answer in state.get('supplier_questions',[]):
        if answer.get('answer'):
            checks.append({'question':answer['question'],'status':'usable' if answer.get('answer_supported') else 'unresolved'})
    return checks
