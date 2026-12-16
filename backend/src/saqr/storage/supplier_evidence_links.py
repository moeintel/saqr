"""Review a saved passage in place, keeping its native lineage and every prior version."""
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from urllib.parse import urlsplit

from saqr.controls.operations import ACTOR, actor_for
from saqr.domain.validity import clock, expired, quotation_validity
from saqr.language.matching.facts import (
    NUMBER, bound_value, check_number_and_unit, finite_scalar, measurement_error, unit_name,
)
from saqr.language.matching.supplier_evidence import assessment, purpose
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.document_coverage import status as document_coverage

UNAVAILABLE = "The original source or its permission changed. Review current evidence."


def _digest(row):
    return json_digest([row.get(k) for k in (
        'case_id', 'supplier_id', 'id', 'version', 'source_uri', 'document_id',
        'claim_key', 'passage', 'page', 'observed_at', 'valid_until', 'scope')])


def _append(con, *, case_id, supplier_id, version, key, source, origin, actor, digest,
            fact_id=None, lead_id=None, subject=None, previous=None):
    from saqr.storage.repository import new_id
    ident = new_id('evidence_link')
    con.execute("""INSERT INTO supplier_evidence_links (
        id,case_id,supplier_id,requirement_version,claim_key,source_evidence_id,
        source_version,source_digest,origin_json,fact_evidence_id,lead_evidence_id,
        subject_json,previous_link_id,operation_digest,reviewed_by,recorded_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (ident, case_id, supplier_id, version, key, source['id'], source['version'],
         _digest(source), json_text(origin), fact_id, lead_id, json_text(subject or {}),
         previous, digest, actor, utc_now()))
    return ident


def save_passage(repo, con, case_id, supplier_id, version, source, *, key, passage,
                 value, claim_type="research_claim", page=None):
    """Only the verified research handoff calls this. A matching sentence is not a source ID."""
    uri = source.get('url') or None
    origin = {k: source[k] for k in ('id', 'type', 'source_profile_id', 'source_profile_version',
              'index_document_id', 'index_content_hash', 'case_evidence_id', 'directory_record_id',
              'content_hash', 'source_family', 'fixture') if source.get(k) is not None}
    stamp = source.get('retrieved_at')
    indexed = origin.get('index_document_id')
    if indexed:
        doc = con.execute("""SELECT source_id,source_version,content_hash,document_json
                             FROM index_documents WHERE id=?""", (indexed,)).fetchone()
        if not doc:
            raise ValueError(UNAVAILABLE)
        origin.update(source_profile_id=doc['source_id'], source_profile_version=doc['source_version'],
                      index_content_hash=doc['content_hash'])
        document = read_json(doc['document_json'])
        stamp = document.get('checked_at')
        origin['source_family'] = document.get('family')
    digest = json_digest(['attach', case_id, supplier_id, key, origin, passage, page, uri, stamp,
                          source.get('valid_until')])
    old = con.execute('SELECT source_evidence_id FROM supplier_evidence_links WHERE operation_digest=?',
                      (digest,)).fetchone()
    if old:
        return old[0]
    evidence_id = repo._add_evidence(con, case_id, {
        'supplier_id': supplier_id, 'claim_key': key, 'claim_type': claim_type, 'value': value,
        'evidence_status': 'unresolved', 'source_label': source['title'][:200],
        'source_uri': uri, 'passage': passage, 'scope': 'candidate_only', 'page': page,
        'observed_at': stamp, 'valid_until': source.get('valid_until')})
    row = dict(con.execute('SELECT * FROM evidence WHERE id=?', (evidence_id,)).fetchone())
    _append(con, case_id=case_id, supplier_id=supplier_id, version=version, key=key,
            source=row, origin=origin, actor=ACTOR.get() or 'research', digest=digest)
    return evidence_id


def _authority(database, source, origin, supplier, as_of):
    """Only an active, permitted native profile can supply issuer authority."""
    from saqr.storage.supplier_index import SupplierIndex
    result = {'family': 'supplier', 'verified': False, 'supplier_name': supplier['name']}
    if (origin.get('directory_record_id') or origin.get('source_family') == 'directory'
            or origin.get('type') not in (None, 'page', 'saved_record', 'recorded_reply')):
        return dict(result, blocked="Use a current permitted source for this supplier.")
    if origin.get('case_evidence_id'):
        parent = database.fetch_one('''SELECT id,observed_at,valid_until FROM evidence WHERE id=? AND case_id=? AND supplier_id=?
            AND evidence_status IN ('supported','supplier_stated') AND instr(passage,?)>0''',
            (origin['case_evidence_id'], source['case_id'], source['supplier_id'], source['passage']))
        if not parent or expired(parent['valid_until'], as_of=as_of) or parent['observed_at'] != source.get('observed_at'):
            return dict(result, blocked=UNAVAILABLE)
    profile_id = origin.get('source_profile_id')
    if not profile_id:
        if origin.get('source_family') not in {None, 'supplier'}:
            return dict(result, blocked='Verify the authority and identity of this source.')
        return result
    index = SupplierIndex(database)
    try:
        profile = index.profile(profile_id, version=origin['source_profile_version'])
        host = urlsplit(source.get('source_uri') or '').hostname
        if (not host or profile.family != origin.get('source_family')
                or profile.fixture and supplier['data_label'] != 'development_fixture'):
            raise ValueError(UNAVAILABLE)
        if host not in profile.named_hosts:
            if profile.family != 'supplier' or not index.public_admission(
                    source['source_uri'], source_id=profile.id,
                    source_version=profile.version, fixture=profile.fixture):
                raise ValueError(UNAVAILABLE)
        if origin.get('index_document_id') and not index.document_current(
                origin['index_document_id'], origin.get('index_content_hash'), require_current_check=True):
            raise ValueError(UNAVAILABLE)
        observed = datetime.fromisoformat(source['observed_at'])
        stamp = observed.replace(tzinfo=observed.tzinfo or UTC)
        if not stamp <= as_of <= stamp + timedelta(days=profile.max_age_days):
            raise ValueError(UNAVAILABLE)
    except (KeyError, ValueError, TypeError):
        return dict(result, blocked=UNAVAILABLE)
    return dict(result, family=profile.family, verified=True,
                valid_through=(stamp + timedelta(days=profile.max_age_days)).isoformat())


def attach(database, case_id, rows, *, as_of, requirement_version=None):
    """Enrich the existing view. Do not replace the underlying evidence records."""
    if not rows:
        return rows
    links = database.fetch_all('SELECT * FROM supplier_evidence_links WHERE case_id=? ORDER BY rowid', (case_id,))
    if not links:
        return rows
    if requirement_version is None:
        requirement_version = database.fetch_one(
            'SELECT active_requirement_version FROM cases WHERE id=?', (case_id,))['active_requirement_version']
    suppliers = {s['id']: s for s in database.fetch_all(
        'SELECT id,name,data_label FROM suppliers WHERE case_id=?', (case_id,))}
    by_id = {row['id']: row for row in rows}
    # A screening pool can contain a reviewed fact but not its underlying passage.
    missing = {r['source_evidence_id'] for r in links
               if r['fact_evidence_id'] in by_id and r['source_evidence_id'] not in by_id}
    if missing:
        for row in database.fetch_all('SELECT * FROM evidence WHERE case_id=? AND id IN (SELECT value FROM json_each(?))',
                                      (case_id, json_text(sorted(missing)))):
            by_id[row['id']] = row
    for link in links:
        target = by_id.get(link['fact_evidence_id'] or link['source_evidence_id'])
        if not target:
            continue
        source = by_id.get(link['source_evidence_id'])
        sid = link['supplier_id']
        state = {'blocked': UNAVAILABLE}
        if (source and sid in suppliers and target['supplier_id'] == source['supplier_id'] == sid
                and _digest(source) == link['source_digest']
                and source['evidence_status'] not in ('superseded', 'contradicted')):
            state = _authority(database, source, read_json(link['origin_json']), suppliers[sid], as_of)
            if expired(source.get('valid_until'), as_of=as_of):
                state['blocked'] = 'Source expired. Obtain current evidence.'
        state['revision'] = link['id']
        if link['fact_evidence_id']:
            state['quantity'] = read_json(link['subject_json']).get('quantity')
            if link['requirement_version'] != requirement_version:
                state['blocked'] = 'The requirement changed. Review this fact again.'
            if not state.get('blocked'):
                target['review_source_ids'] = [source['id']]
                lead = by_id.get(link['lead_evidence_id'])
                if (lead and lead['supplier_id'] == sid and lead['claim_key'] == link['claim_key']
                        and target['evidence_status'] in {'supported', 'supplier_stated'}
                        and not expired(target.get('valid_until'), as_of=as_of)):
                    lead['review_resolved'] = target['id']
        target['review_origin'] = state
        if state.get('blocked') == UNAVAILABLE:
            target.update(passage='', source_uri=None, source_label='Source unavailable', value=None)
    return rows


def _check_value(rule, raw, passage):
    value = raw['value']
    if not finite_scalar(rule, value) or unit_name(rule.get('unit')) != unit_name(raw.get('unit')):
        raise ValueError('Check the fact type and unit against the confirmed requirement')
    kind = rule.get('value_type')
    if kind == 'boolean' or rule.get('operator') == 'true':
        if type(value) is not bool:
            raise ValueError('Confirm a true or false fact')
    elif kind == 'number' or rule.get('operator') in ('gte', 'lte'):
        problem = measurement_error(rule, value, passage, reviewing=True)
        if problem:
            raise ValueError(problem)
    elif not isinstance(value, str) or not value.strip() or value not in passage:
        raise ValueError('Select exact text from this passage')


def _bind_value(repo, cid, sid, payload, rule, source, existing, now):
    if existing:
        raw = existing['value']
        if (existing['evidence_status'] not in {'supported', 'supplier_stated'}
                or existing['claim_key'] != rule['key'] or expired(existing.get('valid_until'), as_of=now)
                or not isinstance(raw, dict) or existing['passage'] != source['passage']
                or existing.get('source_uri') != source.get('source_uri')
                or existing.get('page') != source.get('page')
                or existing.get('observed_at') != source.get('observed_at')
                or existing.get('valid_until') != source.get('valid_until')
                or (not source.get('source_uri') and not source.get('document_id'))
                or existing.get('document_id') != source.get('document_id')):
            raise ValueError('Select a current fact with this exact source and requirement')
        raw = dict(raw)
    else:
        raw = payload.fact.model_dump(exclude={'applies_to_quantity'}, exclude_none=True)
        if raw['subject_kind'] != 'company':
            raw.update(case_id=cid, requirement_version=payload.requirement_version)
    _check_value(rule, raw, source['passage'])
    kind = raw.get('subject_kind')
    quantity = payload.fact.applies_to_quantity if payload.fact else None
    quote = None
    if kind == 'offer':
        quote = next((q for q in repo.latest_quotations(cid) if q['supplier_id'] == sid), None)
        if (not quote or quote.get('id') != raw.get('subject_ref')
                or quotation_validity(quote, as_of=now)['status'] in {'expired','unresolved'}):
            raise ValueError('Select the current applicable quotation')
        if existing:
            quantity = quote.get('quantity')
        if quantity is None or quantity != quote.get('quantity'):
            raise ValueError('Confirm the quantity of this exact offer')
        if source.get('scope', '').startswith('offer:') and source['scope'] != 'offer:' + quote['id']:
            raise ValueError('The source belongs to another quotation')
        if rule['key'] in {'lead_time_days', 'minimum_order_quantity', 'quantity'}:
            rules = repo.requirement_versions(cid)[-1]['requirements']
            buyer = next((r for r in rules if r['key'] == 'quantity' and r.get('mandatory')), None)
            if (not buyer or expired(buyer.get('valid_until'), as_of=now)
                    or buyer.get('operator') not in {'equals','gte'} or buyer.get('value') != quantity
                    or unit_name(buyer.get('unit')) != 'unit'):
                raise ValueError('Confirm the same quantity and units in the current request and offer')
            # A condition is never a general order minimum. Use the native quote review for that.
            if rule['key'] == 'minimum_order_quantity':
                raise ValueError('Review an explicit order minimum in the complete quotation')
            if rule['key'] == 'lead_time_days':
                values = sorted(Decimal(x.group()) for x in NUMBER.finditer(source['passage']))
                if values != sorted([Decimal(quantity), Decimal(str(raw['value']))]):
                    raise ValueError('Review one unambiguous quantity and delivery promise together')
                check_number_and_unit(source['passage'], quantity, 'unit')
                check_number_and_unit(source['passage'], raw['value'], 'day')
        scope = 'offer:' + quote['id']
    else:
        if quantity is not None or source.get('scope', '').startswith(('offer:', 'item:')):
            raise ValueError('Keep this source in its exact offer or item context')
        if rule['key'] in {'lead_time_days','minimum_order_quantity','quantity'}:
            raise ValueError('Confirm these terms for an exact offer and quantity')
        scope = kind
    candidate = dict(value=raw, supplier_id=sid, scope=scope)
    bound_value(existing or candidate, case_id=cid, requirement_version=payload.requirement_version, quote=quote)
    return raw, scope, quantity


def review_source(repo, case_id, payload):
    """One authorized review, with transactionally idempotent retries and no automatic decision."""
    with repo.database.transaction() as con, repo.database.bind_reads(con):
        actor = actor_for(repo, case_id)
        repo.require_result_publication(case_id, con)
        case = repo.require_case(case_id)
        sid, version = payload.supplier_id, payload.requirement_version
        supplier = repo.require_supplier(case_id, sid)
        if version != case['active_requirement_version'] or not document_coverage(con, case_id)['complete']:
            raise ValueError('Confirm the current requirements and finish the source review')
        rules = repo.requirement_versions(case_id)[-1]['requirements']
        rule = next((r for r in rules if r['key'] == payload.claim_key), None)
        now = clock()
        if not rule or expired(rule.get('valid_until'), as_of=now) or rule.get('value_type') == 'money':
            raise ValueError('Use a current nonfinancial requirement. Money needs the exact financial source review.')
        items = {e['id']: e for e in repo.evidence(case_id, sid, as_of=now)}
        source = items.get(payload.source_evidence_id)
        lead = items.get(payload.lead_evidence_id)
        existing = items.get(payload.existing_fact_id)
        if not source or payload.lead_evidence_id and not lead or payload.existing_fact_id and not existing:
            raise PermissionError('Select evidence for this supplier in this case')
        if source['scope'] == 'candidate_only' and source['claim_key'] == rule['key'] and not lead:
            raise ValueError('Select the exact lead to resolve with this review')
        if lead and (lead['id'] != source['id'] or lead['claim_key'] != rule['key'] or lead['scope'] != 'candidate_only'
                     or lead['evidence_status'] != 'unresolved' or not lead['passage']):
            raise ValueError('Resolve only the selected open lead for this exact condition')
        if source['version'] != payload.expected_source_version or source['evidence_status'] in {'superseded','contradicted'}:
            raise ValueError('The source has changed. Review the current version')
        if source.get('review_source_ids') or existing and existing['id'] == source['id']:
            raise ValueError('Select the original source rather than a derived fact')
        if source['evidence_status'] == 'unresolved' and not (
                source.get('review_origin') and source['scope'] == 'candidate_only'):
            raise ValueError('An unresolved claim needs a retained Research source')
        if source.get('document_id'):
            doc = repo.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=? AND supplier_id=?',
                                          (source['document_id'], case_id, sid))
            if not repo.reconciled_money_document_text(doc, source['passage'], source.get('page')):
                raise ValueError('Verify this exact passage against its original document')
        # Only this explicit confirmation may turn a retained passage into a proposed scalar.
        check = assessment(dict(source, evidence_status='supported'), purpose(rule),
                           as_of=now, entity=supplier['name'])
        if check['status'] != 'usable':
            raise ValueError(check['reason'])
        raw, scope, quantity = _bind_value(repo, case_id, sid, payload, rule, source, existing, now)
        origin = con.execute("""SELECT origin_json,id FROM supplier_evidence_links
            WHERE source_evidence_id=? AND fact_evidence_id IS NULL""", (source['id'],)).fetchone()
        subject = dict(kind=raw['subject_kind'], ref=raw['subject_ref'], quantity=quantity)
        digest = json_digest(['review', case_id, payload.model_dump(exclude={'expected_context'}), _digest(source)])
        prior = con.execute("""SELECT * FROM supplier_evidence_links
                               WHERE operation_digest=?""", (digest,)).fetchone()
        if prior:
            fact = items.get(prior['fact_evidence_id'])
            if (not fact or fact['evidence_status'] not in ('supplier_stated','supported')
                    or (fact.get('review_origin') or {}).get('blocked')):
                raise ValueError('The earlier review is no longer current')
            repo.require_result_publication(case_id, con)
            return dict(id=fact['id'], link_id=prior['id'], replayed=True)
        if repo.context_fingerprint(case_id, as_of=now) != payload.expected_context:
            raise ValueError('The case changed. Review the latest evidence first')
        if existing and existing.get('review_origin'):
            raise ValueError('Choose a fact without an existing review link')
        if lead and lead.get('review_resolved'):
            raise ValueError('This lead already has a review. Use explicit correction to replace a fact.')
        if not existing:
            for item in items.values():
                if (item['claim_key'] == rule['key'] and item['scope'] == scope and item['value'] == raw
                        and item['passage'] == source['passage'] and item['source_uri'] == source['source_uri']
                        and item['document_id'] == source['document_id']
                        and item['evidence_status'] in ('supplier_stated','supported')):
                    raise ValueError('The same fact is already recorded. Select its existing evidence ID.')
        fact_id = existing['id'] if existing else repo._add_evidence(con, case_id, {
            **{k: source[k] for k in ('supplier_id','document_id','source_label','source_uri','passage',
                                       'page','observed_at','valid_until','confidentiality')},
            'claim_type': 'reviewed_supplier_fact', 'claim_key': rule['key'], 'scope': scope,
            'value': raw, 'evidence_status': 'supported'})
        ident = _append(con, case_id=case_id, supplier_id=sid, version=version, key=rule['key'],
                        source=source, origin=read_json(origin['origin_json']) if origin else {},
                        actor=actor, digest=digest, fact_id=fact_id, subject=subject,
                        lead_id=payload.lead_evidence_id, previous=origin['id'] if origin else None)
        repo._audit(con, case_id, actor, 'supplier_source_reviewed', {
            'link_id': ident, 'source_evidence_id': source['id'], 'fact_evidence_id': fact_id,
            'lead_evidence_id': payload.lead_evidence_id, 'requirement_version': version})
        repo.require_result_publication(case_id, con)
        final_time = clock()
        current = next(x for x in repo.evidence(case_id, sid, as_of=final_time) if x['id']==fact_id)
        if ((current.get('review_origin') or {}).get('blocked') or expired(rule.get('valid_until'), as_of=final_time)
                or assessment(current, purpose(rule), as_of=final_time, entity=supplier['name'])['status'] != 'usable'):
            raise ValueError('Source or requirement expired during review')
    return dict(id=fact_id, link_id=ident, replayed=False)
