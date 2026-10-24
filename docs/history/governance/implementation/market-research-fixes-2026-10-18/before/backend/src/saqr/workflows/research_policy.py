"""Deterministic source-purpose and date checks; relevance is not authority."""
from datetime import UTC, datetime
import hashlib
import re
from saqr.storage.database import json_text

POLICY_VERSION='research-sources-v2-2026-10-18'
ISSUER_KEYS={'authorization','manufacturer_authorization','authorized_reseller','certification','certificate'}
REGISTER_KEYS={'registration','registered_company','trade_license','licence','license'}


def question_key(text):
    if re.search(r'\bauthori[sz]|\bcertif',text,re.I):return 'authorization'
    if re.search(r'\bregist|\blicen[cs]',text,re.I):return 'registration'
    if re.search(r'\bmembership',text,re.I):return 'membership'
    return ''


def required_family(key):
    key=key.casefold().replace('-','_')
    if key in ISSUER_KEYS or 'authorization' in key or 'certificat' in key:return {'issuer','manufacturer'}
    if key in REGISTER_KEYS or 'registration' in key:return {'register','issuer'}
    if 'membership' in key:return {'association'}
    return set()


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
        maximum=180 if 'portfolio' in key else 30
        if stamp>now or (now-stamp).total_seconds()>maximum*86400 or (expiry and expiry<now):
            return {'status':'needs_refresh','reason':'Evidence is outside this question’s date policy'}
    except (ValueError,TypeError):return {'status':'needs_refresh','reason':'Missing or malformed source date'}
    if source.get('type') in {'saved_record','recorded_reply'} and source.get('evidence_status') not in {'supported','supplier_stated'}:
        return {'status':'unresolved','reason':'Saved evidence is not supported or supplier-stated'}
    family=source.get('source_family','supplier')
    allowed=required_family(key)
    if allowed and family not in allowed:
        return {'status':'wrong_source','reason':'This question needs an applicable issuer/register/association source'}
    if allowed and entity and entity.casefold() not in source.get('text','').casefold():
        return {'status':'wrong_subject','reason':'Required authority evidence does not identify the candidate'}
    return {'status':'usable','reason':'Source is eligible for this claim purpose; text support and qualification remain separate'}


def policy_snapshot(requirements,goal=''):
    rules=[{'key':r['key'],'families':sorted(required_family(r['key'])),'mandatory':bool(r.get('mandatory'))} for r in requirements]
    purpose=question_key(goal)
    return {'version':POLICY_VERSION,'rules':rules,'answer_purpose':purpose,'digest':hashlib.sha256(json_text([POLICY_VERSION,rules,purpose]).encode()).hexdigest()}


def policy_checks(state):
    sources={s['id']:s for s in state.get('sources',[])};checks=[]
    for area in state.get('coverage',[]):
        for key in area.get('requirement_keys',[]) or ['general']:
            outcomes=[source_check(sources[sid],key) for sid in area.get('source_ids',[]) if sid in sources]
            checks.append({'area':area['area'],'requirement_key':key,'status':'usable' if any(o['status']=='usable' for o in outcomes) else 'unresolved','sources':outcomes})
    for candidate in state.get('candidates',[]):
        for claim in candidate.get('claims',[]):
            check=source_check(sources.get(claim['source_id'],{}),claim['claim_key'],entity=candidate['name'])
            checks.append({'candidate':candidate['name'],'requirement_key':claim['claim_key'],**check})
    for finding in state.get('findings',[]):
        key=question_key(finding['statement'])
        if key:
            checks.append({'finding':finding['statement'],'requirement_key':key,**source_check(sources.get(finding['source_id'],{}),key)})
    return checks
