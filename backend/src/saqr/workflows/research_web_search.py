"""Finite item searches after the native saved-record checkpoint."""

from datetime import UTC, datetime, timedelta
import re
from urllib.parse import urlsplit

from saqr.controls.operations import AdmissionDenied, RuntimeControl
from saqr.integrations.search import tavily
from saqr.storage.database import json_digest, read_json
from saqr.storage.supplier_index import SupplierIndex

EVENT = 'research_tavily_attempt'
FINISHED = 'research_tavily_result'
SOURCE_POOLS = ('saved_case', 'internal_directory', 'public_index')
TIMEOUT = 12
MONTHLY_CREDITS = 1000


def public_query(original, area):
    # Only a short product or service request can be sent under the case's public-search grant.
    request = re.sub(r'^(?:(?:i|we) (?:need|want|am looking for|are looking for)|'
                     r'(?:please )?(?:find|source)(?: me| suppliers for)?|looking for)\s+', '', original.strip(),
                     count=1, flags=re.I)
    request = request.rstrip('?.!').strip()
    if not 3 <= len(request) <= 100 or len(request.split()) > 12:
        return None
    if not re.fullmatch(r'[^\W_][\w /+&\-]*', request) or re.search(
        r'\b(?:aed|usd|budget|confidential|internal|private|quote|contact|'
        r'our|my|client|account|reference|password|for|under|within|before|by)\b|\d{6}', request, re.I
    ):
        return None
    from saqr.workflows.case_web_sources import product_terms
    from saqr.workflows.research_chat import _area

    if not product_terms(request):
        return None
    region = _area(area)
    if region and not _area(request):
        request += ' ' + region
    return request + ' suppliers'


def item_query(item, kind, area, *, occasion=False, multiple=False):
    query = public_query(item, area)
    if not query:
        return None
    if kind != 'product':
        topic = query.removesuffix(' suppliers')
        if occasion and kind in ('booking', 'onsite') and not re.search(r'\bevents?\b', topic, re.I):
            return 'event ' + topic
        return topic if re.search(r'\bservices?\b', topic, re.I) else topic + ' services'
    if multiple and re.match(r'^(?:branded|custom\w*|printed|promotional|personal\w*)\b', item):
        return query.removesuffix(' suppliers') + ' custom logo suppliers'
    return query


def case_public_grant(connection, case_id, authority_version, limits):
    grant = None
    for row in connection.execute("""
        SELECT version, created_at, json_extract(mandate_json, '$.public_research') AS policy
        FROM authority_versions WHERE case_id=? AND version<=? ORDER BY version DESC
    """, (case_id, authority_version)):
        if read_json(row['policy']) != limits:
            break
        grant = row
    return grant


def web_scope(case, grant, research, goal, *, items=(), kinds=()):
    return [grant['version'], research['request_key'], case['active_authority_version'],
            case['active_requirement_version'],
            [goal[k] for k in ('control_version', 'input_version', 'draft_version')],
            *([{'items': list(items)}] if len(items) > 1 else []),
            *([{'kinds': list(kinds), 'terms': list(items)}] if any(k != 'product' for k in kinds) else [])]


def _current(repository, case, actor, connection):
    from saqr.workflows.research_online import _authorized, _plan, _public_checkpoint

    grant_limits = (case.get('mandate') or {}).get('public_research') or {}
    if not grant_limits.get('discover_web') or grant_limits['max_requests'] < 1:
        return None
    db = repository.database
    config_id, config = SupplierIndex(db).configuration(connection)
    if not (config.enabled and config.collection and config.live_approved and config.case_online_collection):
        return None
    saved = _public_checkpoint(db, case, actor)
    if not saved or not _authorized(db, actor, case['id']):
        return None
    research, state, pools, goal = saved
    allowed = {'zero', 'results'}
    if (any(pools.get(pool, {}).get('status') not in allowed for pool in SOURCE_POOLS[:2])
            or pools.get('public_index', {}).get('status') not in allowed | {'out_of_scope'}):
        return None
    from saqr.workflows.case_web_sources import zero_cost_case_pages
    from saqr.workflows.research_subject import case_search, routed_items
    from saqr.workflows.research_event import event_request
    if (not zero_cost_case_pages(config, grant_limits)
            and ((research.get('report') or {}).get('suppliers') or state.get('candidates'))):
        return None
    if _plan(repository, case, actor, include_discovered=False):
        return None
    grant = case_public_grant(connection, case['id'], case['active_authority_version'], grant_limits)
    if grant is None:
        return None
    expiry = datetime.fromisoformat(grant['created_at']) + timedelta(minutes=grant_limits['minutes'])
    plan = case_search(connection, case['id'], goal['original_goal'])
    if plan['spelling']:
        return None
    items = routed_items(plan)
    scope = web_scope(case, grant, research, goal, items=items, kinds=plan['kinds'])
    from saqr.workflows.case_web_sources import allowed_page
    excluded_domains = set()
    for source in state.get('sources', []):
        document_id=source.get('index_document_id')
        public=connection.execute('SELECT url FROM index_documents WHERE id=? AND fixture=0 AND current=1',
                                  (document_id,)).fetchone() if document_id else None
        if public and allowed_page(config, public['url']):
            host=urlsplit(public['url']).hostname.encode('idna').decode('ascii').removeprefix('www.')
            if re.fullmatch(r'[a-z0-9.-]+',host):
                excluded_domains.add(host)
    occasion = event_request(goal['original_goal'])
    queries = [item_query(item, kind, state.get('location', ''), occasion=occasion, multiple=len(items) > 1)
               for item, kind in zip(items, plan['kinds'], strict=True)]
    return {
        'basis': json_digest([case['id'], actor, config_id, *scope]), 'scope': scope,
        'grant_version': grant['version'], 'expiry': expiry,
        'query': queries[0] if all(queries) else None,
        'items': [{'item': item, 'query': query} for item, query in zip(items, queries, strict=True)],
        'service_items': [item for item, kind in zip(items, plan['kinds'], strict=True) if kind != 'product'],
        'max_requests': grant_limits['max_requests'],
        'exclude_domains': sorted(excluded_domains)[:12] if len(items) == 1 else [],
    }


def _events(connection, case_id, actor, basis):
    rows = connection.execute("""
        SELECT event_type, detail_json FROM audit_log
        WHERE case_id=? AND actor=? AND event_type IN (?,?)
          AND json_extract(detail_json, '$.basis')=?
    """, (case_id, actor, EVENT, FINISHED, basis))
    return {row['event_type']: read_json(row['detail_json']) for row in rows}


def _historical_result(connection, case_id, actor, scope):
    # A configuration revision can change the planning basis without changing
    # the case. Match the original authorization/brief before showing its links.
    finished = {
        detail['basis']: detail for row in connection.execute("""
            SELECT detail_json FROM audit_log
             WHERE case_id=? AND actor=? AND event_type=?
             ORDER BY rowid DESC
        """, (case_id, actor, FINISHED))
        if (detail := read_json(row['detail_json'])).get('links')
    }
    if not finished:
        return None
    for row in connection.execute("SELECT id FROM operating_config_versions WHERE status='superseded'"):
        basis = json_digest([case_id, actor, row['id'], *scope])
        if basis in finished:
            return {**finished[basis], 'historical': True}
    return None


def _month_used(connection):
    month = datetime.now(UTC).strftime('%Y-%m')
    return connection.execute(
        "SELECT COALESCE(SUM(COALESCE(json_extract(detail_json,'$.credit_limit'),1)),0) FROM audit_log WHERE event_type=? AND substr(created_at,1,7)=?",
        (EVENT, month),
    ).fetchone()[0]


def project(repository, case, actor):
    with repository.database.read_snapshot() as connection:
        plan = _current(repository, case, actor, connection)
        if not plan:
            return None
        events = _events(connection, case['id'], actor, plan['basis'])
        if FINISHED in events:
            if plan['service_items']:
                return {**events[FINISHED], 'service_items': plan['service_items']}
            return events[FINISHED]
        if EVENT in events:
            active = connection.execute('SELECT state FROM runtime_operations WHERE id=?',
                                        (events[EVENT]['operation'],)).fetchone()
            return {'status': 'running' if active and active['state'] == 'running' else 'interrupted'}
        historical = _historical_result(connection, case['id'], actor, plan['scope'])
        if historical:
            return historical
        if not tavily.api_key():
            return {'status': 'setup_required'}
        if not plan['query']:
            return {'status': 'needs_public_terms'}
        if len(plan['items']) > plan['max_requests']:
            return {'status': 'insufficient_requests'}
        if plan['expiry'] <= datetime.now(UTC):
            return {'status': 'expired'}
        if _month_used(connection) + len(plan['items']) > MONTHLY_CREDITS:
            return {'status': 'quota_exhausted'}
        return None


def run(repository, case_id, actor, *, search=None, collection=None):
    search = search or tavily.search
    key = tavily.api_key()
    if not key:
        return
    from saqr.workflows.research_online import EVENT as COLLECTION_EVENT

    database = repository.database
    runtime = RuntimeControl(database)
    try:
        with database.transaction() as connection, database.bind_reads(connection):
            plan = _current(repository, repository.get_case_view(case_id), actor, connection)
            if (not plan or not plan['query'] or plan['expiry'] <= datetime.now(UTC)
                    or len(plan['items']) > plan['max_requests']):
                return
            if connection.execute("""
                SELECT 1 FROM audit_log WHERE case_id=? AND event_type IN (?,?)
                  AND json_extract(detail_json, '$.grant_version')=? LIMIT 1
            """, (case_id, EVENT, COLLECTION_EVENT, plan['grant_version'])).fetchone():
                return
            if _month_used(connection) + len(plan['items']) > MONTHLY_CREDITS:
                return
            operation = runtime.acquire(repository, kind='source', key='tavily-' + plan['basis'],
                                        case_id=case_id, actor=actor, units=len(plan['items']), connection=connection)
            repository._audit(connection, case_id, actor, EVENT, {
                'basis': plan['basis'], 'grant_version': plan['grant_version'], 'operation': operation,
                'request_limit': len(plan['items']), 'credit_limit': len(plan['items']), 'max_cost_aed': '0',
                'exclude_domains': plan['exclude_domains'],
                **({'queries': [entry['query'] for entry in plan['items']]} if len(plan['items']) > 1 else {}),
                **({'items': [entry['item'] for entry in plan['items']]} if len(plan['items']) > 1 else {}),
            })
    except AdmissionDenied:
        return

    status, attempted = 'interrupted', 0
    try:
        results, links = [], []
        multiple = len(plan['items']) > 1
        for entry in plan['items']:
            runtime.guard(repository, operation)
            with database.read_snapshot() as connection:
                current = _current(repository, repository.get_case_view(case_id), actor, connection)
            seconds = min(TIMEOUT, (plan['expiry'] - datetime.now(UTC)).total_seconds())
            if not current or current['basis'] != plan['basis'] or seconds < 1:
                return
            attempted += 1
            try:
                found = search(entry['query'], key=key, seconds=seconds,
                    **({'exclude_domains':plan['exclude_domains']} if plan['exclude_domains'] else {}))
                results.append({'item': entry['item'], 'status': 'completed' if found else 'zero',
                                'requests': 1, 'links': found})
                links.extend([{**link, 'item': entry['item']} for link in found] if multiple else found)
            except tavily.SearchUnavailable as exc:
                results.append({'item': entry['item'], 'status': 'failed', 'requests': 1, 'reason': str(exc)})
        failed = any(item['status'] == 'failed' for item in results)
        result = {'status': 'partial' if failed and links else 'failed' if failed else 'completed' if links else 'zero',
                  'links': links}
        if multiple:
            result['items'] = results
        elif failed:
            result['reason'] = results[0]['reason']
        runtime.guard(repository, operation, publication=True)
        with database.transaction() as connection, database.bind_reads(connection):
            current = _current(repository, repository.get_case_view(case_id), actor, connection)
            if (not current or current['basis'] != plan['basis'] or plan['expiry'] <= datetime.now(UTC)
                    or runtime.control(connection)['state'] != 'accepting'):
                return
            repository._audit(connection, case_id, actor, FINISHED, {
                'basis': plan['basis'], 'requests': attempted, **result,
            })
        status = result['status']
    except (AdmissionDenied, PermissionError, KeyError):
        return
    finally:
        if status == 'interrupted' and attempted:
            runtime.finish(operation, state='uncertain')
        elif status == 'failed':
            runtime.finish(operation, state='failed', units=attempted)
        else:
            runtime.finish(operation, state='cancelled' if status == 'interrupted' else 'completed',
                           units=attempted)


    if status in {'completed', 'partial'} and collection is not None:
        from saqr.workflows.research_online import continue_saved_search
        continue_saved_search(repository, case_id, actor, collection)
