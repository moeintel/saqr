"""Case-scoped public follow-up using the existing finite supplier crawler."""

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
import re
from time import sleep
from zoneinfo import ZoneInfo

from pydantic import Field, StrictBool

from saqr.contracts.goal_first import Input
from saqr.contracts.supplier_index import LARGE_SUPPLIER_PAGE_BYTES, ROBOTS_PAGE_BYTES, ShortlistChoiceKey, scope_phrase as _terms
from saqr.controls.access import AccessService
from saqr.controls.budget import (operating_amount,exact_sum,exact_difference,collection_charge,policy_binding,reservation_policy,OperatingAccountingError,budget_view,reserve,settle)
from saqr.controls.operations import RuntimeControl
from saqr.integrations.search.certificate_reader import CERTIFICATE_EXTRACTOR, certificate_profile
from saqr.integrations.search.directory_reader import (
    DETAIL_EXTRACTOR, DIRECTORY_EXTRACTOR, canonical_detail_url, directory_detail_profile, directory_profile,
)
from saqr.integrations.search.supplier_catalogue import (
    CATALOGUE_BYTES, allows_catalogue_page, catalogue_pages, catalogue_passage, catalogue_requests,
    directory_listing, topic_matches,
)
from saqr.integrations.search.supplier_preview import CASE_IMAGE_BYTES, MAX_IMAGE_BYTES, published_rate_note, supplier_facts
from saqr.storage.database import json_digest, read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.working_brief import BriefConflict, workspace
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.workflows.case_web_sources import PAGE_REDIRECTS, discovery_terms, discovery_words, _covers_discovery_terms
from saqr.workflows.unified_research import infer_mode

REQUESTS_PER_SOURCE = 3
BYTES_PER_SOURCE = 1048576
BYTES_PER_DIRECTORY = 3 * BYTES_PER_SOURCE
SECONDS = 45
EVENT = 'research_online_started'
REFINEMENT_EVENT = 'research_online_shortlist_refined'
LEAD_EVENT = 'research_online_lead_saved'
TERMINAL_SAVED = {'diminishing_returns', 'no_candidates', 'answer_ready', 'internal_only'}
CHECKED_SAVED = TERMINAL_SAVED | {'ready_for_qualification'}
FACETS = {
    'iso 9001': ('What kind of audit do you need?', {
        'certification': ('External certification audit', (
            'grants the iso 9001 certification', 'our iso 9001 certification audit',
            'provides iso 9001 certification', 'offers iso 9001 certification', 'conduct iso 9001 certification audits',
        )),
        'internal-audit': ('Internal audit or readiness', ('provides outsourced iso internal audit services',
                                                          'conduct internal audits', 'internal supplier auditing')),
    }),
    'branded shirts': ('How should the design go on the shirts?', {
        'embroidery': ('Embroidery', ('logo embroidery', 'embroidered logo', 'custom embroidery on t shirts',
                                      'professional embroidery for t shirts')),
        'printing': ('Printing', ('screen printing', 'screen printed', 'dtf printing',
                                   'embroider or print your company logo', 'embroider or print your logo',
                                   'we print your logo')),
    }),
}


class Approval(Input):
    expected_basis: str = Field(pattern=r'^[a-f0-9]{64}$')


class CollectionApproval(Approval):
    expected_offer: str = Field(pattern=r'^[a-f0-9]{64}$')
    automatic: StrictBool = False


class Refinement(Approval):
    choice: ShortlistChoiceKey
    industry_code: str | None = Field(default=None, pattern=r'^[1-9][0-9]?$')


class LeadSelection(Approval):
    lead_id: str = Field(pattern=r'^(index_document_[a-f0-9]{16}|[a-f0-9]{64})$')


def _byte_allowance(profile, *, supplier_page_bytes=None, supplier_image_bytes=MAX_IMAGE_BYTES):
    if supplier_page_bytes is not None:
        image_bytes = supplier_image_bytes if profile.comparison_image else 0
        return ROBOTS_PAGE_BYTES + supplier_page_bytes + image_bytes
    if profile.catalogue_paths:
        return CATALOGUE_BYTES
    if directory_profile(profile):
        return BYTES_PER_DIRECTORY
    if profile.comparison_image:
        return BYTES_PER_SOURCE + MAX_IMAGE_BYTES
    return 2 * BYTES_PER_SOURCE if certificate_profile(profile) else BYTES_PER_SOURCE


def _request_allowance(profile, redirects=0):
    return catalogue_requests(profile) if profile.catalogue_paths else REQUESTS_PER_SOURCE + redirects


def _authorized(database, actor, case_id):
    access = AccessService(database)
    principal = access.get_principal(actor)
    return all(access.permits(principal, permission, case_id)[0]
               for permission in ('case:control', 'collection:operate', 'index:read'))


def matching_online_purchases(config, area, language, goal):
    if not (config.enabled and config.collection and config.live_approved):
        return set()
    request = ' ' + _terms(goal) + ' '
    purchases = {source.purchase for source in config.case_online_sources
                 if not config.direct_case_pages or source.id not in config.direct_case_pages.source_ids
                 if source.area.casefold() == area.casefold() and source.language == language
                 and source.permission == 'permitted' and not source.fixture and not source.catalogue_paths}
    return {purchase for purchase in purchases
            if any(' ' + _terms(phrase) + ' ' in request
                   for phrase in (purchase, *config.case_purchase_aliases.get(purchase, [])))}


def reviewed_sources(index, config, area, language, goal):
    purchases = matching_online_purchases(config, area, language, goal)
    if len(purchases) != 1:
        return []
    scopes = []
    for source in config.case_online_sources:
        if config.direct_case_pages and source.id in config.direct_case_pages.source_ids:
            continue
        if (source.catalogue_paths or source.area.casefold() != area.casefold() or source.language != language
                or source.permission != 'permitted' or source.fixture):
            continue
        if source.purchase not in purchases:
            continue
        try:
            current = index.profile(source.id, version=source.version)
        except ValueError:
            continue
        if current == source:
            scopes.append(source)
    if any(certificate_profile(source) for source in scopes):
        details = [source for source in scopes if directory_detail_profile(source)]
        documents = _saved_documents(index.database, details)
        links = {
            (entry['name'].casefold(), entry['reference'], entry['certificate_url'])
            for profile in details if (ident := documents.get(profile.id))
            for entry in _shortlist_sources(index.database, profile, [ident])
        }
        scopes = [
            source for source in scopes if not certificate_profile(source)
            or any((source.label.casefold(), marker, source.seed_urls[0]) in links
                   for marker in source.required_markers)
        ]
    return scopes


def _catalogue_scope(index, config, area, language, goal):
    matches = {}
    for source in config.case_online_sources:
        if (not source.catalogue_paths or source.area.casefold() != area.casefold() or source.language != language
                or source.permission != 'permitted' or source.fixture):
            continue
        try:
            if index.profile(source.id, version=source.version) != source:
                continue
        except ValueError:
            continue
        if source.family == 'directory' and not topic_matches(source.purchase, goal):
            continue
        for term in source.terms:
            if topic_matches(term, goal):
                matches.setdefault(term, []).append(source)
    if len(matches) == 1:
        return next(iter(matches.items()))
    return None, []


def reviewed_online_scope(index, config, area, language, request):
    if not (config.enabled and config.collection and config.live_approved):
        return None, []
    scopes = reviewed_sources(index, config, area, language, request)
    if scopes or matching_online_purchases(config, area, language, request):
        return None, scopes
    return _catalogue_scope(index, config, area, language, request)


def _public_checkpoint(database, case, actor):
    research = case.get('research') or {}
    state = research.get('state') or {}
    pools = (state.get('report_retrieval') or {}).get('pools') or {}
    if (case['status'] == 'stopped' or case['data_label'] != 'user_supplied' or research.get('is_stale')
            or research.get('status') not in CHECKED_SAVED or not pools):
        return None
    access = AccessService(database)
    if not access.permits(access.get_principal(actor), 'case:control', case['id'])[0]:
        return None
    goal = workspace(database, case['id'])
    if not goal or goal['control_state'] != 'active' or goal['input_state'] != 'ready':
        return None
    try:
        if infer_mode(goal['original_goal'] + '\n' + (state.get('goal') or '')) in {'case', 'private', 'saved'}:
            return None
    except ValueError:
        return None
    if state.get('source_mode') in {'case', 'private'} or (
            state.get('source_mode') == 'saved' and not state.get('index_only')):
        return None
    return research, state, pools, goal


def browser_search_available(repository, case, actor):
    """Offer a standalone web search without sending any case data."""
    return _public_checkpoint(repository.database, case, actor) is not None


def _plan(repository, case, actor, *, include_discovered=True):
    database = repository.database
    checkpoint = _public_checkpoint(database, case, actor)
    if not checkpoint:
        return None
    research, state, pools, goal = checkpoint
    report = research.get('report') or {}
    case_limits = (case.get('mandate') or {}).get('public_research')
    if case_limits:
        if (pools.get('public_index', {}).get('status') not in {'results', 'out_of_scope', 'zero'}
                or any(pools.get(pool, {}).get('status') not in {'results', 'zero'}
                       for pool in ('saved_case', 'internal_directory'))):
            return None
    elif (research['status'] not in TERMINAL_SAVED or report.get('suppliers') or state.get('candidates')
          or pools.get('public_index', {}).get('status') not in {'out_of_scope', 'zero'}
          or any(pools.get(pool, {}).get('status') != 'zero' for pool in ('saved_case', 'internal_directory'))):
        return None
    if not _authorized(database, actor, case['id']):
        return None
    index = SupplierIndex(database)
    config_id, config = index.configuration()
    if not (config.enabled and config.collection and config.live_approved):
        return None
    area = state.get('location') or ''
    request = state.get('goal') or ''
    from saqr.workflows.case_web_sources import allowed_page, eligible_supplier_page, zero_cost_case_pages

    direct = config.direct_case_scope(case['id'], actor)
    free_pages = zero_cost_case_pages(config, case_limits) and not direct
    reviewed_urls = ()
    binding = [case['id'], actor, config_id, research['request_key'], case['active_requirement_version'],
               goal['control_version'], goal['input_version'], goal['draft_version']]
    if direct:
        # The reviewed URLs belong to this case and apply only to its matching request.
        if not case_limits:
            return None
        topic = None
        scopes = []
        for profile in config.case_online_sources:
            if profile.id not in direct.source_ids:
                continue
            if (profile.area.casefold() != area.casefold() or profile.language != case['language']
                    or not topic_matches(profile.purchase, request) or not allowed_page(config, profile.seed_urls[0])):
                return None
            try:
                if index.profile(profile.id, version=profile.version) != profile:
                    return None
            except ValueError:
                return None
            scopes.append(profile)
        if len(scopes) != len(direct.source_ids):
            return None
    else:
        topic, scopes = reviewed_online_scope(index, config, area, case['language'], request)
        if free_pages:
            topic = None
            scopes = [p for p in scopes if eligible_supplier_page(config, p)]
            scopes = scopes[:min(3, case_limits['max_requests'] // REQUESTS_PER_SOURCE)]
            if (scopes and case_limits.get('discover_web') and case_limits['max_requests'] > REQUESTS_PER_SOURCE
                    and pools['public_index']['status'] == 'results'):
                from saqr.workflows.research_web_search import public_query

                reviewed_basis = json_digest([*binding, [(p.id, p.version) for p in scopes]])
                if (public_query(goal['original_goal'], area)
                        and not _latest_event(database, case['id'], actor, reviewed_basis, EVENT)):
                    reviewed_urls = tuple(profile.seed_urls[0] for profile in scopes)
                    scopes = []
    if not scopes and include_discovered and config.case_web_pages:
        from saqr.workflows.case_web_sources import plan
        scopes = plan(database, case, actor, config_id, config, research, state, goal,
                      exclude_urls=reviewed_urls)
    if not scopes:
        return None
    if scopes[0].case_discovered:
        # An upgrade must not replace a previously admitted plan or hide its results.
        prior = database.fetch_one("""SELECT detail_json FROM audit_log WHERE case_id=? AND actor=?
            AND event_type=? AND json_extract(detail_json,'$.authority_version')=?
            AND json_extract(detail_json,'$.requirement_version')=?
            AND json_extract(detail_json,'$.goal_versions[0]')=?
            AND json_extract(detail_json,'$.goal_versions[1]')=?
            AND json_extract(detail_json,'$.goal_versions[2]')=? ORDER BY rowid DESC LIMIT 1""",
            (case['id'], actor, EVENT, case['active_authority_version'], case['active_requirement_version'],
             *(goal[key] for key in ('control_version','input_version','draft_version'))))
        if prior:
            recorded = read_json(prior['detail_json'])
            pairs = recorded.get('planned_sources')
            if pairs is None:
                pairs = [[row['source_id'], row['source_version']] for ident in recorded['jobs']
                         if (row := database.fetch_one('SELECT source_id,source_version FROM index_jobs WHERE id=?', (ident,)))]
            current = {(profile.id, profile.version):profile for profile in scopes}
            if pairs and all(tuple(pair) in current for pair in pairs):
                scopes = [current[tuple(pair)] for pair in pairs]
    binding.append([(source.id, source.version) for source in scopes])
    if topic:
        binding.append(topic)
    if direct:
        binding.append('direct-page-photo-v2')
    # The reviewed source profile supplies the public scope. No case text enters collection.
    directory_catalogue = bool(topic and all(profile.family == 'directory' for profile in scopes))
    return {'basis': json_digest(binding), 'config_id': config_id, 'profiles': scopes, 'area': area,
            'scope': scopes[0].purchase if directory_catalogue else topic or scopes[0].purchase,
            'catalogue_term': topic, 'directory_catalogue': directory_catalogue,
            'discovered': scopes[0].case_discovered, 'direct': bool(direct), 'zero_cost_pages': bool(free_pages),
            'supplier_page_bytes': LARGE_SUPPLIER_PAGE_BYTES if direct or free_pages else None,
            'supplier_image_bytes': CASE_IMAGE_BYTES if direct or free_pages else MAX_IMAGE_BYTES,
            'page_redirects': PAGE_REDIRECTS if direct or free_pages else 0,
            'case_limits': case_limits, 'authority_version': case['active_authority_version'],
            'requirement_version': case['active_requirement_version'],
            'goal_versions': [goal[key] for key in ('control_version','input_version','draft_version')]}


def _latest_event(database, case_id, actor, basis, event):
    row = database.fetch_one(
        """SELECT detail_json FROM audit_log WHERE case_id=? AND actor=? AND event_type=?
           AND json_extract(detail_json,'$.basis')=? ORDER BY rowid DESC LIMIT 1""",
        (case_id, actor, event, basis))
    return read_json(row['detail_json']) if row else None


def _service_passage(text, terms, supplier, *, purchase='', required=()):
    """Use the exact line most likely to describe what the supplier offers."""
    phrases = [' ' + _terms(term) + ' ' for term in terms]
    lines = [line.strip().lstrip('- ').strip() for line in text.splitlines()]
    matches = [line for line in lines if 30 <= len(line) <= 500 and not line.startswith('#')
               and any(term in (' ' + _terms(line) + ' ') for term in phrases)]
    if required:
        # A keyword in navigation, a denial or an accessory for the requested item is insufficient.
        topic = r'\b' + r'\s+'.join(re.escape(t.removesuffix('s')) + 's?' for t in required) + r'\b'
        incidental = re.compile(r'\b(?:for|compatible with|used by|designed for|sold to)\s+(?:professional\s+)?' + topic
                                + r'|\b(?:no|without|not|never|do not|cannot|don.t)\s+(?:\w+\s+){0,3}' + topic, re.I)
        matches = [line for line in matches if _covers_discovery_terms(line, required) and not incidental.search(line)]
    if not matches:
        return ''
    identity = _terms(supplier).split()[0]
    scope_terms = set(_terms(purchase).split())
    def score(line):
        words = set(_terms(line).split())
        return (
            len(scope_terms & words),
            identity in words,
            bool(re.search(r'\baudit(?:s|ing)?\b', line, re.I)),
            bool(re.search(r'\b(conducts?|performs?|offers?|provides?|grants?|delivers?|can help)\b', line, re.I)),
            bool(re.search(r'\b(audits?|certification|assessment|services)\b', line, re.I)),
        )
    return max(matches, key=score)


def _facets(scope, config=None):
    reviewed = config.case_purchase_refinements.get(scope) if config else None
    if reviewed:
        return reviewed.question, {option.key: (option.label, option.phrases) for option in reviewed.options}
    return FACETS.get(_terms(scope), ('', {}))


def _published_ids(database, job_id):
    rows = database.fetch_all("SELECT result_json FROM index_urls WHERE job_id=? AND status='inspected'", (job_id,))
    return sorted({ident for row in rows for ident in read_json(row['result_json'], {}).get('published_ids', [])})


def _saved_documents(database, profiles, *, catalogue_term=None, require_comparison_photo=False):
    """Find current public snapshots with completed, scoped crawler receipts."""
    index = SupplierIndex(database)
    saved = {}
    for profile in profiles:
        if profile.catalogue_paths:
            rows = database.fetch_all("""
                SELECT d.id FROM index_documents d JOIN index_jobs j
                 ON j.source_id=d.source_id AND j.source_version=d.source_version
                JOIN index_urls u ON u.job_id=j.id AND u.url=d.url AND u.depth=1
                WHERE d.source_id=? AND d.source_version=? AND d.current=1 AND d.archived=0 AND d.fixture=0
                  AND j.status IN ('completed','partial') AND j.request_key LIKE 'explore-online-%'
                  AND json_extract(j.input_json,'$.catalogue_term')=? AND u.status='inspected'
                  AND d.id IN (SELECT value FROM json_each(u.result_json,'$.published_ids'))
                GROUP BY d.id
                ORDER BY d.created_at DESC, d.id LIMIT ?
                """, (profile.id, profile.version, catalogue_term, catalogue_pages(profile) - 1))
            leads = _shortlist_sources(database, profile, [row['id'] for row in rows],
                                       catalogue_term=catalogue_term)
            if leads:
                document_ids = [lead['document_id'] for lead in leads]
                saved[profile.id] = document_ids if profile.family == 'directory' else document_ids[0]
            continue
        row = database.fetch_one("""
            SELECT d.id, d.content_hash, json_extract(d.document_json, '$.checked_at') AS checked_at
            FROM index_documents d
            WHERE d.source_id=? AND d.source_version=?
              AND (d.url=? OR json_extract(d.document_json, '$.discovery.page_redirect_chain[0]')=?)
              AND d.fixture=0 AND d.archived=0 AND d.current=1
              AND EXISTS (
                SELECT 1 FROM index_jobs j JOIN index_urls u ON u.job_id=j.id
                WHERE j.source_id=d.source_id AND j.source_version=d.source_version
                  AND j.status='completed' AND j.request_key LIKE 'explore-online-%'
                  AND u.url=d.url AND u.status='inspected'
                  AND d.id IN (SELECT value FROM json_each(u.result_json, '$.published_ids'))
              )
            ORDER BY d.created_at DESC, d.id LIMIT 1
            """, (profile.id, profile.version, profile.seed_urls[0], profile.seed_urls[0]))
        if row and index.document_current(row['id'], row['content_hash'], require_current_check=True):
            if require_comparison_photo and profile.comparison_image and not _supplier_photo(
                database, profile, row['id'], row['checked_at'],
            ):
                continue
            saved[profile.id] = row['id']
    return saved


def reviewed_saved_supplier_ids(index, config, area, language, query):
    from saqr.workflows.case_web_sources import eligible_supplier_page

    profiles = [profile for profile in reviewed_sources(index, config, area, language, query)
                if eligible_supplier_page(config, profile)]
    saved = _saved_documents(index.database, profiles)
    by_category = {}
    for profile in profiles:
        if document_id := saved.get(profile.id):
            by_category.setdefault(profile.category, []).append(document_id)
    return by_category


def _supplier_photo(database, profile, document_id, checked_at):
    # The image receipt must belong to this current supplier-page check.
    if not profile.comparison_image:
        return None
    return database.fetch_one("""
        SELECT asset.url, json_extract(asset.result_json, '$.photo_webp') AS thumbnail
          FROM index_urls asset JOIN index_jobs job ON job.id=asset.job_id
          JOIN index_urls page ON page.job_id=job.id AND page.url=asset.parent_url
         WHERE job.source_id=? AND job.source_version=? AND job.request_key LIKE 'explore-online-%'
           AND asset.status='inspected' AND page.status='inspected'
           AND json_extract(asset.request_json, '$.comparison_document')=?
           AND json_type(asset.result_json, '$.photo_webp')='text'
           AND job.updated_at>=?
           AND ? IN (SELECT value FROM json_each(page.result_json, '$.published_ids'))
         ORDER BY job.updated_at DESC LIMIT 1
    """, (profile.id, profile.version, document_id, checked_at, document_id))


def _supplier_comparison(database, profile, hit):
    comparison = supplier_facts(hit.get('original_text', ''), hit['text'])
    if profile.case_discovered and not comparison.get('price'):
        note = published_rate_note(hit['text'], discovery_terms(profile))
        if note:
            comparison['rate_note'] = note
    photo = _supplier_photo(database, profile, hit['id'], hit['checked_at'])
    if photo:
        comparison['photo'] = {'url': photo['url'], 'webp': photo['thumbnail']}
    return comparison


def _partial_excerpts(text, required):
    """Separate literal fragments from different lines. Never combine them into a supplier claim."""
    terms = [t for t in required if t not in {'with','and','the','for','from','our','your'}]
    if len(terms) < 3 or not _covers_discovery_terms(text, terms):
        return []
    candidates = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r'^(?:#+\s*)?(?:related|similar|you may also like|you might also like)\b', line, re.I):
            break
        if not 8 <= len(line) <= 240 or '://' in line or re.search(
                r"\b(?:no|not|without|never|cannot|don.t|discontinued|unavailable|out of stock|compatible with|designed for)\b", line, re.I):
            continue
        hits = {term for term in terms if _covers_discovery_terms(line, [term])}
        if len(hits) >= 2:
            candidates.append((hits, line))
    missing, excerpts = set(terms), []
    # Retain complementary evidence for the item and its modifiers, in complete lines.
    while candidates and missing and len(excerpts) < 3:
        hits, line = max(candidates, key=lambda pair: (len(pair[0] & missing), -len(pair[1])))
        if not hits & missing:
            break
        excerpts.append(line)
        missing -= hits
    return excerpts if len(terms) - len(missing) >= 3 else []


def _shortlist_sources(database, profile, ids, *, choices=None, catalogue_term=None, partials=None):
    index = SupplierIndex(database)
    if not ids:
        return []
    if profile.catalogue_paths:
        if catalogue_term not in profile.terms:
            return []
        hits = index.inventory(category=profile.category, area=profile.area, language=profile.language, ids=ids)
        results = []
        for hit in hits:
            if (hit['source_id'] != profile.id or hit['source_version'] != profile.version
                    or hit['url'] == profile.seed_urls[0] or not allows_catalogue_page(profile, hit['url'])
                    or not index.document_current(hit['id'], hit['content_hash'], require_current_check=True)):
                continue
            if profile.family == 'directory':
                listing = directory_listing(catalogue_term, hit['url'], hit['original_text'])
                if listing and all(_terms(lead['name']) != _terms(listing[0]) for lead in results):
                    name, passage = listing
                    results.append({'id': hit['id'], 'document_id': hit['id'], 'name': name,
                                    'title': hit['title'], 'url': hit['url'], 'source_url': hit['url'],
                                    'source_name': profile.label, 'kind': 'directory',
                                    'product_mentioned': topic_matches(catalogue_term, passage),
                                    'checked_at': hit['checked_at'], 'passage': passage, 'fit': {}})
                continue
            passage = catalogue_passage(catalogue_term, hit['text'])
            if passage:
                return [{'id': hit['id'], 'document_id': hit['id'], 'name': hit['supplier_name'] or profile.label,
                         'title': hit['title'], 'url': hit['url'], 'source_url': hit['url'], 'kind': 'supplier',
                         'checked_at': hit['checked_at'], 'passage': passage, 'fit': {}}]
        return sorted(results, key=lambda lead: not lead['product_mentioned'])
    if certificate_profile(profile):
        hits = index.inventory(category=profile.category, area=profile.area, language=profile.language, ids=ids)
        results = []
        today = datetime.now(ZoneInfo('Asia/Dubai')).date().isoformat()
        for hit in hits:
            cert = hit['discovery'].get('certificate')
            if (hit['source_id'] != profile.id or hit['source_version'] != profile.version
                    or hit['url'] != profile.seed_urls[0] or hit['extractor'] != CERTIFICATE_EXTRACTOR
                    or not cert or not cert['valid_from'] <= today <= cert['valid_until']
                    or not index.document_current(hit['id'], hit['content_hash'], require_current_check=True)):
                continue
            refs = [
                {'code': row['code'], 'label': row['label'], 'coverage': row['coverage'], 'page': row['page'],
                 'excerpt': hit['original_text'][row['start']:row['end']].strip()}
                for row in cert['rows']
            ]
            issuer_end = datetime.combine(date.fromisoformat(cert['valid_until']) + timedelta(days=1), time.min,
                                          ZoneInfo('Asia/Dubai'))
            recheck = min(issuer_end, datetime.fromisoformat(hit['checked_at']) + timedelta(days=profile.max_age_days))
            results.append({**cert, 'kind': 'register_certificate', 'source_url': hit['url'], 'recheck_by': recheck.isoformat(),
                            'document_id': hit['id'], 'rows': refs})
        return results
    if directory_detail_profile(profile):
        hits = index.inventory(category=profile.category, area=profile.area, language=profile.language, ids=ids)
        return [
            {'kind': 'register_detail', 'source_url': hit['url'], 'document_id': hit['id'],
             'checked_at': hit['checked_at'], **hit['discovery']['detail']}
            for hit in hits if hit['source_id'] == profile.id and hit['source_version'] == profile.version
            and hit['url'] == profile.seed_urls[0] and hit['extractor'] == DETAIL_EXTRACTOR
            and hit['discovery'].get('detail')
            and index.document_current(hit['id'], hit['content_hash'], require_current_check=True)
        ]
    if directory_profile(profile):
        hits = index.inventory(category=profile.category, area=profile.area, language=profile.language, ids=ids)
        return [
            {**entry, 'id': json_digest([hit['id'], entry['url']]), 'document_id': hit['id'],
             'source_url': hit['url'], 'title': hit['title'], 'checked_at': hit['checked_at'],
             'kind': 'register', 'passage': entry['scope'], 'source_name': profile.label,
             'fit': {'certification': entry['scope']} if _terms(profile.purchase) == 'iso 9001' else {}}
            for hit in hits if hit['source_id'] == profile.id and hit['source_version'] == profile.version
            and hit['extractor'] == DIRECTORY_EXTRACTOR
            and index.document_current(hit['id'], hit['content_hash'], require_current_check=True)
            for entry in hit['discovery'].get('entries', [])
        ]
    required = discovery_terms(profile) if profile.case_discovered else ()
    query = ' '.join(discovery_words(required)) if required else profile.purchase
    hits = index.search(query, category=profile.category, area=profile.area,
                        language=profile.language, ids=ids, limit=len(ids))
    choices = _facets(profile.purchase)[1] if choices is None else choices
    sources = []
    for hit in hits:
        if (hit['source_id'] != profile.id or hit['source_version'] != profile.version
                or not index.document_current(hit['id'], hit['content_hash'], require_current_check=True)):
            continue
        name = hit['supplier_name'] or profile.label
        fit = {key: passage for key, (_, terms) in choices.items()
               if (passage := _service_passage(hit['text'], terms, name, purchase=profile.purchase))}
        if _terms(profile.purchase) == 'iso 9001' and 'certification' in choices and 'certification' not in fit:
            # This first-party form names the site owner as the certifying body.
            explicit = _service_passage(hit['text'], ['certification body like ' + name], name)
            if explicit:
                fit['certification'] = explicit
        service_terms = [profile.purchase, *profile.terms] if profile.comparison_image else [profile.purchase]
        if required:
            service_terms = discovery_words(required)
        passage = _service_passage(hit['text'], service_terms, name, purchase=profile.purchase, required=required)
        if not required:
            passage = passage or next(iter(fit.values()), '')
        if passage:
            sources.append({'id': hit['id'], 'document_id': hit['id'], 'name': name, 'title': hit['title'],
                            'url': hit['url'], 'source_url': hit['url'], 'kind': 'supplier',
                            'checked_at': hit['checked_at'], 'passage': passage, 'fit': fit,
                            'comparison': _supplier_comparison(database, profile, hit), 'item': profile.purchase,
                            **({'may_review': bool(hit['supplier_name'])} if profile.case_discovered else {})})
        elif required and partials is not None:
            excerpts = _partial_excerpts(hit['text'], required)
            if excerpts:
                partials.append({'id': hit['id'], 'document_id': hit['id'], 'name': name, 'url': hit['url'],
                                 'kind': 'partial', 'checked_at': hit['checked_at'], 'item': profile.purchase,
                                 'excerpts': excerpts, 'may_review': False})
    return sources


def _read_sources(database, job, profile, *, choices=None, partials=None):
    return _shortlist_sources(database, profile, _published_ids(database, job['id']), choices=choices,
                              catalogue_term=job['input'].get('catalogue_term') if profile.catalogue_paths else None, partials=partials)


def _attach_registry_details(sources):
    details = {source['source_url']: source for source in sources if source['kind'] == 'register_detail'}
    certificates = {source['source_url']: source for source in sources if source['kind'] == 'register_certificate'}
    leads = []
    for source in sources:
        if source['kind'] in {'register_detail', 'register_certificate'}:
            continue
        detail = details.get(canonical_detail_url(source['url'])) if source['kind'] == 'register' else None
        if (detail and _terms(detail['name']) == _terms(source['name'])
                and detail['reference'] == source['reference'].removeprefix('Accreditation No. ')):
            source = {**source, 'registry_detail': detail}
            cert = certificates.get(detail['certificate_url'])
            if cert and _terms(cert['name']) == _terms(source['name']) and cert['reference'] == detail['reference']:
                source['certificate_scope'] = cert
        leads.append(source)
    return leads


def _profile_check(profile):
    suffix = ' · registry details' if directory_detail_profile(profile) else ' · certificate PDF' if certificate_profile(profile) else ''
    name = profile.label + suffix
    return {'name': name, 'url': profile.seed_urls[0]}


def _industry_options(sources):
    options = {}
    for source in sources:
        for row in (source.get('certificate_scope') or {}).get('rows', []):
            options.setdefault(row['code'], row['label'])
    return [{'code': code, 'label': options[code]} for code in sorted(options, key=int)]


def _industry_matches(sources, industry_code):
    matches, unknown, absent = [], [], []
    for source in sources:
        certificate = source.get('certificate_scope')
        if not certificate:
            unknown.append({'name': source['name'],
                            'url': (source.get('registry_detail') or {}).get('source_url') or source['url']})
            continue
        row = next((row for row in certificate['rows'] if row['code'] == industry_code), None)
        if row:
            matches.append({**source, 'sector_match': row})
        else:
            absent.append({'name': source['name'], 'url': certificate['source_url']})
    return matches, unknown, absent


def _case_funded(config, plan):
    return config.case_online_collection and bool(plan.get('case_limits'))


def _pending_profiles(plan, saved, config):
    if plan.get('direct'):
        return [profile for profile in plan['profiles'] if profile.id not in saved]
    if _case_funded(config, plan):
        # The saved checkpoint has already settled. An authorized case run
        # checks the reviewed pages again while the prior snapshots stay visible.
        return plan['profiles']
    return [profile for profile in plan['profiles'] if profile.id not in saved and config.window_permits(profile.id)]


def _offer(database, plan, saved):
    _, config = SupplierIndex(database).configuration()
    config.require_operating_prices()
    profiles = _pending_profiles(plan, saved, config)
    if _case_funded(config, plan):
        limits = plan['case_limits']
        demand = sum(_request_allowance(profile, plan.get('page_redirects', 0)) for profile in profiles)
        max_bytes = sum(_byte_allowance(profile, supplier_page_bytes=plan.get('supplier_page_bytes'),
                                        supplier_image_bytes=plan.get('supplier_image_bytes',MAX_IMAGE_BYTES))
                        for profile in profiles)
        max_cost = (Decimal(0) if plan.get('direct') or plan.get('zero_cost_pages') else
                    collection_charge(config.request_cost_aed,config.mib_cost_aed,demand,max_bytes))
        bounded = {'max_requests': min(demand, limits['max_requests']-int(plan['discovered'])), 'max_bytes': max_bytes,
                   'max_cost_aed': str(min(max_cost, operating_amount(limits['max_cost_aed'],derived=True))), 'limited_by': None}
        return {'offer_basis': json_digest([plan['basis'], saved, bounded]), **bounded,
                'offer_sources': [_profile_check(profile) for profile in profiles]}
    jobs = database.fetch_all("""
        SELECT usage_json
        FROM index_jobs WHERE budget_window=? AND json_extract(input_json, '$.fixture')=0
        """, (config.budget_window,))
    usage = [read_json(job['usage_json']) for job in jobs]
    remaining_requests = max(0, config.window_requests - sum(row.get('requests', 0) for row in usage))
    remaining_bytes = max(0, config.window_bytes - sum(
        row.get('bytes', 0) + row.get('reserved_bytes', 0) for row in usage))
    if any(row.get('accounting_error') for row in usage):raise OperatingAccountingError('held_collection_accounting')
    if any(row.get('accounting_overrun') for row in usage):raise OperatingAccountingError('collection_overrun_review_required')
    committed=exact_sum(value for row in usage for value in (row.get('cost_aed'),row.get('reserved_cost_aed')))
    remaining_cost=max(Decimal(0),exact_difference(config.maintenance_budget_aed,committed))
    max_requests = min(sum(_request_allowance(profile) for profile in profiles), remaining_requests)
    max_bytes = min(sum(_byte_allowance(profile) for profile in profiles), remaining_bytes)
    max_cost = min(remaining_cost, collection_charge(config.request_cost_aed,config.mib_cost_aed,max_requests,max_bytes))
    limited_by = None
    if not remaining_requests:
        limited_by = 'requests'
    elif not remaining_bytes:
        limited_by = 'bytes'
    elif not remaining_cost and (config.request_cost_aed or config.mib_cost_aed):
        limited_by = 'cost'
    if limited_by:
        max_requests = max_bytes = 0
        max_cost = Decimal(0)
    limits = {'max_requests': max_requests, 'max_bytes': max_bytes, 'max_cost_aed': str(max_cost),
              'limited_by': limited_by}
    return {'offer_basis': json_digest([plan['basis'], saved, limits]), **limits,
            'offer_sources': [_profile_check(profile) for profile in profiles]}



def _case_crawl_allowance(connection, case_id, config, plan, saved, offer):
    limits = plan['case_limits']
    version = plan['authority_version']
    from saqr.workflows.research_web_search import EVENT as WEB_EVENT, case_public_grant

    grant = case_public_grant(connection, case_id, version, limits)
    if grant is None:
        return None, 'Save the case public-search limits before searching online.'
    expiry = datetime.fromisoformat(grant['created_at']) + timedelta(minutes=limits['minutes'])
    seconds = min(SECONDS, int((expiry - datetime.now(UTC)).total_seconds()))
    if seconds < 20:  # Native collection minimum; never round the deadline up.
        return None, 'The case public-search window has ended or has less than 20 seconds left.'
    profiles = _pending_profiles(plan, saved, config)
    discovery_requests = connection.execute("""SELECT COALESCE(SUM(
        COALESCE(json_extract(detail_json,'$.request_limit'),1)),0) FROM audit_log
        WHERE case_id=? AND event_type=? AND json_extract(detail_json,'$.grant_version')=?""",
        (case_id, WEB_EVENT, grant['version'])).fetchone()[0]
    requests = min(sum(_request_allowance(p, plan.get('page_redirects', 0)) for p in profiles),
                   limits['max_requests'] - discovery_requests, offer['max_requests'])
    supplier_page_bytes = plan.get('supplier_page_bytes')
    byte_bound = sum(_byte_allowance(p, supplier_page_bytes=supplier_page_bytes,
                                    supplier_image_bytes=plan.get('supplier_image_bytes',MAX_IMAGE_BYTES)) for p in profiles)
    try:
        config.require_operating_prices()
        cost = (Decimal(0) if plan.get('direct') or plan.get('zero_cost_pages') else
                collection_charge(config.request_cost_aed,config.mib_cost_aed,requests,byte_bound))
        if not (0 < requests <= min(limits['max_requests'] - discovery_requests, offer['max_requests'])
                and byte_bound <= offer['max_bytes']
                and (_case_funded(config, plan) or cost <= operating_amount(offer['max_cost_aed'],derived=True))):
            reason = ('The reviewed public sources do not fit the case request limit.'
                      if _case_funded(config, plan) else
                      'The reviewed public sources do not fit the case request limit or current collection window.')
            return None, reason
        budget = budget_view(connection, case_id)
        if budget['accounting_status']!='supported':return None,'Accounting unavailable — review required before public collection.'
        if cost > operating_amount(limits['max_cost_aed'],derived=True) or (cost and (
            cost > operating_amount(budget['remaining_aed'],derived=True) or budget['legacy_usage_unknown']
            or any(r['status'] in {'uncertain', 'overrun'} for r in budget['reservations'])
        )):
            return None, 'The reviewed public sources do not fit the available case operating allowance.'
    except OperatingAccountingError as exc:return None,str(exc)
    used_events = (EVENT, EVENT if plan['discovered'] else WEB_EVENT)
    if connection.execute(
        """SELECT 1 FROM audit_log WHERE case_id=? AND event_type IN (?,?)
           AND json_extract(detail_json, '$.grant_version')=? LIMIT 1""",
        (case_id, *used_events, grant['version']),
    ).fetchone():
        return None, 'The current case public-search approval has already been used.'
    admission = {'seconds': seconds, 'cost': cost, 'grant_version': grant['version']}
    if _case_funded(config, plan):
        admission['case_window'] = {
            'id': f"case-public:{case_id}:{grant['version']}",
            'max_requests': requests, 'max_bytes': byte_bound, 'max_cost_aed': str(cost),
            **({'supplier_page_bytes': supplier_page_bytes} if supplier_page_bytes else {}),
            **({'supplier_image_bytes': plan['supplier_image_bytes']} if plan.get('supplier_image_bytes') else {}),
            **({'page_redirects': plan['page_redirects']} if plan.get('page_redirects') else {}),
            **({'direct': True} if plan.get('direct') else {}),
            **({'zero_cost_pages': True} if plan.get('zero_cost_pages') else {}),
        }
    return admission, None


def _automatic_allowed(config, case_id, actor, plan, saved, offer):
    approval = config.approved_case_crawl
    if not approval or (case_id, actor) != (approval.case_id, approval.actor_id):
        return False
    pending = _pending_profiles(plan, saved, config)
    if len(pending) != 1:
        return False
    source, = pending
    request_limit = _request_allowance(source)
    byte_limit = _byte_allowance(source)
    config.require_operating_prices()
    cost_bound=collection_charge(config.request_cost_aed,config.mib_cost_aed,request_limit,byte_limit)
    return ((source.id, source.version) == (approval.source_id, approval.source_version)
            and offer['max_requests'] == request_limit and offer['max_bytes'] == byte_limit
            and operating_amount(offer['max_cost_aed'],derived=True) == cost_bound <= approval.max_cost_aed)


def _run_history(database, case_id, actor):
    rows = database.fetch_all("""
        WITH recent AS (
            SELECT detail_json, created_at, rowid FROM audit_log
            WHERE case_id=? AND actor=? AND event_type=?
            ORDER BY rowid DESC LIMIT 4
        ), attempts AS (
        SELECT recent.created_at, j.status, j.reason, j.usage_json,
               json_extract(s.profile_json, '$.label') AS name,
               recent.rowid AS run_order, selected.key AS source_order,
               ROW_NUMBER() OVER (PARTITION BY j.id ORDER BY recent.rowid DESC) AS receipt_rank
        FROM recent
        JOIN json_each(recent.detail_json, '$.jobs') selected
        JOIN index_jobs j ON j.id=selected.value AND j.actor=?
        JOIN index_sources s ON s.id=j.source_id AND s.version=j.source_version
        ) SELECT * FROM attempts WHERE receipt_rank=1 ORDER BY run_order DESC, source_order
        """, (case_id, actor, EVENT, actor))
    history = []
    for row in rows:
        usage = read_json(row['usage_json'])
        reason = ''
        if 'bounded reading size' in row['reason']:
            reason = 'Page exceeded the read limit'
        elif 'timeout' in row['reason'].casefold() or 'reading time' in row['reason'].casefold():
            reason = 'Page timed out'
        elif 'redirect' in row['reason'].casefold():
            reason = 'Redirect could not be checked within the supplier-page scope'
        elif 'no readable evidence' in row['reason'].casefold():
            reason = 'Page returned no readable supplier evidence'
        elif 'publisher restricts' in row['reason'].casefold():
            reason = 'Publisher restricts automated indexing'
        elif '429' in row['reason']:
            reason = 'Site rate-limited this check'
        elif 'supplier image rejected' in row['reason'].casefold():
            reason = 'Supplier photo failed image validation'
        history.append({
            'name': row['name'], 'status': row['status'], 'at': row['created_at'], 'reason': reason,
            'requests': usage.get('requests', 0), 'bytes': usage.get('bytes', 0),
            'reserved_bytes': usage.get('reserved_bytes', 0),
        })
    return history

def saved_pages(repository, case, actor, online):
    """Display current public evidence already selected for this case. Never renew a search or admit a lead."""
    from saqr.workflows.case_web_sources import eligible_supplier_page
    from saqr.workflows.research_methods import indexed_source_current
    from saqr.workflows.research_order import scope_hash
    from saqr.workflows.unified_retrieval import discovery_areas
    from saqr.workflows.research_subject import case_search, routed_items

    database = repository.database
    with database.read_snapshot() as connection:
        checkpoint = _public_checkpoint(database, case, actor)
        if not checkpoint or not _authorized(database, actor, case['id']):
            return []
        research, state, pools, goal = checkpoint
        access = AccessService(database)
        refinement = (online or {}).get('refinement') or {}
        if (pools.get('public_index', {}).get('status') != 'results' or state.get('directory_actor_id') != actor
                or state.get('directory_invalidated') or refinement.get('choice') not in (None, 'all')
                or not access.permits(access.get_principal(actor), 'research:read', case['id'])[0]):
            return []
        # A corpus update can retire the planning receipt. Only inspect public references
        # still visible in the case report and revalidate each page independently.
        order = state.get('order') or {}
        report = state.get('report_retrieval') or {}
        bound = report.get('context_binding') or {}
        selected = report.get('context_selection') or []
        if not selected or order.get('confirmed') is not True:
            return []
        index = SupplierIndex(database)
        config_id, config = index.configuration(connection)
        scope = scope_hash(repository, case['id'], state)
        if (not config.enabled or bound.get('configuration') != config_id or scope != bound.get('scope_hash')
                or scope != order.get('confirmed_scope_hash') or not any(
                    a['id'] == order.get('retrieval_action_id') and a['kind'] == 'search' and a['status'] == 'completed'
                    and a['request_key'] == order.get('investigation_key') and a['input'].get('scope_hash') == scope
                    for a in research.get('actions', []))):
            return []
        search = case_search(connection, case['id'], goal['original_goal'])
        kinds = dict(zip(routed_items(search), search['kinds'], strict=True))
        shown = [page for key in ('sources', 'partial_sources') for page in (online or {}).get(key, [])]
        seen = {p.get('document_id') for p in shown}
        urls = {p.get('url') for p in shown}
        pages = []
        for ref in state.get('sources', []):
            ident = ref.get('index_document_id')
            if (not ident or ident in seen or ident not in selected or ident != ref.get('retrieval_ref')
                    or ref.get('retrieval_action_id') != order['retrieval_action_id']
                    or ref.get('type') != 'page' or ref.get('fixture') is not False or ref.get('expired')
                    or ref.get('source_family') != 'supplier' or ref.get('url') in urls
                    or not indexed_source_current(database, ref)):
                continue
            profile = index.profile(ref['source_profile_id'], connection, version=ref['source_profile_version'])
            if (not profile.case_discovered or not eligible_supplier_page(config, profile)
                    or profile.area not in discovery_areas(state.get('location'))
                    or profile.purchase not in kinds or profile.language != case['language']):
                continue
            partials = []
            matches = _shortlist_sources(database, profile, [ident], partials=partials)
            for page in matches + partials:
                if (page['id'] != ident or page['url'] != ref.get('url')
                        or page['checked_at'] != ref.get('checked_at')):
                    continue
                page.get('comparison', {}).pop('photo', None)
                if profile.area != state['location']:
                    page['broader_area'] = profile.area
                    page.get('comparison', {}).pop('delivery', None)
                pages.append({**page, 'saved_page': True, 'may_review': False,
                              'service': kinds[profile.purchase] != 'product'})
                seen.add(ident)
                urls.add(page['url'])
        return pages


def project(repository, case, actor):
    database = repository.database
    with database.read_snapshot():
        plan = _plan(repository, case, actor)
        if not plan:
            return None
        profiles = plan['profiles']
        _, config = SupplierIndex(database).configuration()
        prompt, choices = _facets(plan['scope'], config)
        approval = _latest_event(database, case['id'], actor, plan['basis'], EVENT)
        if approval:
            saved = approval.get('saved_documents', {})
            job_refs = approval.get('job_refs')
            if job_refs is None:
                job_refs = dict(zip([profile.id for profile in profiles], approval['jobs'], strict=True))
            collection = SupplierCollection(database)
            jobs = {profile_id: collection.job(ident) for profile_id, ident in job_refs.items()}
            offer = {}
        else:
            saved = _saved_documents(database, profiles, catalogue_term=plan['catalogue_term'],
                                     require_comparison_photo=bool(plan.get('direct') or plan.get('zero_cost_pages')))
            jobs = {}
            try:offer = _offer(database, plan, saved)
            except OperatingAccountingError as exc:offer={'accounting_error':exc.code}
        sources, checks, partials = [], [], []
        for profile in profiles:
            check = _profile_check(profile)
            if profile.id in jobs:
                job = jobs[profile.id]
                sources.extend(_read_sources(database, job, profile, choices=choices, partials=partials))
                checks.append({**check, 'status': job['status'], 'published': job['usage']['published']})
            elif recorded := saved.get(profile.id):
                document_ids = recorded if isinstance(recorded, list) else [recorded]
                index = SupplierIndex(database)
                current = []
                for document_id in document_ids:
                    snapshot = database.fetch_one('SELECT content_hash FROM index_documents WHERE id=?', (document_id,))
                    if snapshot and index.document_current(document_id, snapshot['content_hash'], require_current_check=True):
                        current.append(document_id)
                sources.extend(_shortlist_sources(database, profile, current, choices=choices,
                                                  catalogue_term=plan['catalogue_term'], partials=partials))
                checks.append({**check, 'status': 'saved' if current else 'needs_refresh', 'published': len(current)})
            elif not (_case_funded(config, plan) or config.window_permits(profile.id)):
                checks.append({**check, 'status': 'outside_window', 'published': 0})
        sources = _attach_registry_details(sources)
        statuses = {check['status'] for check in checks}
        if offer.get('offer_sources'):
            status = 'available'
        elif statuses & {'queued', 'running'}:
            status = 'running'
        else:
            status = 'completed' if statuses <= {'saved', 'completed'} else 'partial'
        result = {key: plan[key] for key in ('basis', 'area', 'scope')}
        if offer.get('accounting_error'):
            status='blocked'
            overrun=offer['accounting_error']=='collection_overrun_review_required'
            result.update(accounting_status='overrun' if overrun else 'unsupported',
                          blocked_reason='Known collection overrun — review required before further paid collection.' if overrun else 'Accounting unavailable — review required.',
                          accounting_error=offer['accounting_error'])
        if plan['catalogue_term']:
            result['catalogue'] = True
            if plan['directory_catalogue']:
                result['directory_catalogue'] = True
        if status == 'available':
            result.update(offer)
            if plan['case_limits']:
                with database.read_snapshot() as connection:
                    admission, reason = _case_crawl_allowance(connection, case['id'], config, plan, saved, offer)
                if reason:
                    status = 'blocked'
                    result['blocked_reason'] = reason
                elif admission and RuntimeControl(database).control()['state'] == 'accepting':
                    result['automatic'] = True
            elif (_automatic_allowed(config, case['id'], actor, plan, saved, offer)
                    and RuntimeControl(database).control()['state'] == 'accepting'):
                result['automatic'] = True
        elif approval and approval.get('automatic'):
            result['automatic'] = True
        if choices and sources:
            refinement = _latest_event(database, case['id'], actor, plan['basis'], REFINEMENT_EVENT)
            choice = refinement['choice'] if refinement and refinement['choice'] in choices else 'all'
            industry_code = refinement.get('industry_code') if refinement else None
            options = [{'value': key, 'label': label,
                        'count': sum(key in source['fit'] for source in sources)}
                       for key, (label, _) in choices.items()]
            result['refinement'] = {'question': prompt, 'choice': choice,
                                    'options': [{'value': 'all', 'label': 'Show all leads', 'count': len(sources)}, *options]}
            industries = _industry_options(sources)
            if industries:
                result['industry'] = {'options': industries, 'selected': None}
            if choice != 'all':
                sources = [{**source, 'passage': source['fit'][choice]} for source in sources if choice in source['fit']]
            if choice == 'certification' and industry_code:
                sources, unknown, absent = _industry_matches(sources, industry_code)
                result['industry'] = {'options': industries, 'selected': industry_code, 'unknown': len(unknown),
                                      'absent': len(absent), 'pending_sources': unknown, 'checked_without_sector': absent}
        if plan['discovered'] and sources:
            from saqr.workflows.research_subject import case_search, routed_items
            with database.read_snapshot() as connection:
                search = case_search(connection, case['id'], workspace(database, case['id'])['original_goal'])
            services = {item for item, kind in zip(routed_items(search), search['kinds'], strict=True) if kind != 'product'}
            for source in sources:
                if source.get('item') in services:
                    source['service'] = True
        if partials and not choices:
            result['partial_sources'] = partials
        return {**result, 'status': status, 'checks': checks, 'sources': sources,
                'run_history': _run_history(database, case['id'], actor)}


def refine(repository, case_id, actor, payload):
    database = repository.database
    with database.transaction() as connection, database.bind_reads(connection):
        RuntimeControl(database).require_accepting(connection)
        result = project(repository, repository.get_case_view(case_id), actor)
        if not result or result['basis'] != payload.expected_basis or not result.get('refinement'):
            raise BriefConflict('The shortlist changed. Review the current results before refining.')
        refinement = result['refinement']
        if not any(option['value'] == payload.choice for option in refinement['options']):
            raise ValueError('Choose an option shown for this shortlist')
        industry = result.get('industry') or {}
        if payload.industry_code and (payload.choice != 'certification'
                or not any(row['code'] == payload.industry_code for row in industry.get('options', []))):
            raise ValueError('Choose an industry listed in a current certificate')
        if refinement['choice'] != payload.choice or industry.get('selected') != payload.industry_code:
            repository._audit(connection, case_id, actor, REFINEMENT_EVENT,
                              {'basis': result['basis'], 'choice': payload.choice, 'industry_code': payload.industry_code})
    return {'choice': payload.choice}


def save_lead(repository, case_id, actor, payload):
    """Let a buyer bring a current lead into Qualification for further review."""
    database = repository.database
    with database.transaction() as connection, database.bind_reads(connection):
        RuntimeControl(database).require_accepting(connection)
        case = repository.get_case_view(case_id)
        if case['status'] == 'stopped' or not _authorized(database, actor, case_id):
            raise PermissionError('The active case and source permissions are required to save this lead')
        prior = database.fetch_one("""SELECT detail_json FROM audit_log WHERE case_id=? AND actor=?
            AND event_type=? AND json_extract(detail_json,'$.basis')=?
            AND json_extract(detail_json,'$.lead_id')=? ORDER BY rowid DESC LIMIT 1""",
            (case_id, actor, LEAD_EVENT, payload.expected_basis, payload.lead_id))
        prior = read_json(prior['detail_json']) if prior else None
        result = project(repository, case, actor)
        if not result or result['basis'] != payload.expected_basis:
            if prior:
                return {'id': prior['supplier_id']}
            raise BriefConflict('The case or source scope changed. Check the current shortlist.')
        lead = next((source for source in result['sources'] if source['id'] == payload.lead_id), None)
        if not lead:
            if prior:
                return {'id': prior['supplier_id']}
            raise BriefConflict('The selected lead is no longer in the current shortlist.')
        if lead.get('may_review') is False:
            raise BriefConflict('Confirm the company identity before moving this website into Qualification.')
        detail = lead.get('registry_detail')
        detail_document = detail['document_id'] if detail else None
        sector = lead.get('sector_match')
        certificate = lead.get('certificate_scope') if sector else None
        sector_key = [certificate['document_id'], sector['code']] if certificate else None
        if prior and prior.get('detail_document_id') == detail_document and prior.get('sector') == sector_key:
            return {'id': prior['supplier_id']}
        if result['status'] == 'running':
            raise BriefConflict('Wait for the source checks to finish before saving a lead.')
        registry = lead['kind'] == 'register'
        supplier_id = repository._add_supplier(
            connection, case_id, name=lead['name'], website=lead['url'] if lead['kind'] == 'supplier' else None,
            data_label='permitted_public',
        )
        # Directory facts apply to a listing, and a supplier page speaks for
        # itself. Every retained excerpt enters Qualification as unresolved.
        claims = {'discovery': lead['name'] if registry else lead['passage']}
        if registry:
            claims.update(registry_scope=lead['scope'], registry_listing=lead['reference'],
                          registry_location=lead['location'], registry_status=lead['status'])
        source_label = lead.get('source_name', lead['title'])[:200]
        evidence = [(key, passage, lead['source_url'], source_label, None) for key, passage in claims.items()]
        if detail:
            evidence.extend(('registry_detail_' + key, passage, detail['source_url'], source_label, None)
                            for key, passage in detail['contacts'].items())
        if certificate:
            evidence.append(('registry_certificate_sector', sector['excerpt'],
                             f"{certificate['source_url']}#page={sector['page']}",
                             'EIAC certificate ' + certificate['reference'], sector['page']))
        evidence_ids = []
        for key, passage, source_uri, source_label, page in evidence:
            from saqr.storage.supplier_evidence_links import save_passage
            document_id = (certificate['document_id'] if key == 'registry_certificate_sector'
                           else detail_document if key.startswith('registry_detail_') else lead['document_id'])
            source = dict(id=document_id, index_document_id=document_id, title=source_label,
                          url=source_uri, type='page', retrieved_at=lead.get('checked_at'),
                          valid_until=certificate['recheck_by'] if key == 'registry_certificate_sector' else None)
            evidence_ids.append(save_passage(repository, connection, case_id, supplier_id,
                                              case['active_requirement_version'], source, key=key,
                                              passage=passage, value=passage, page=page))
        repository.record_agent_entry(connection, case_id, 'qualification', 'workflow_handoff',
                                      source_agent='research', reference=supplier_id,
                                      requirement_version=case['active_requirement_version'])
        repository._audit(connection, case_id, actor, LEAD_EVENT, {
            'basis': result['basis'], 'lead_id': lead['id'], 'supplier_id': supplier_id,
            'index_document_id': lead['document_id'], 'evidence_ids': evidence_ids,
            'detail_document_id': detail_document,
            'sector': sector_key,
            'listing_url': lead['url'], 'source_checked_at': lead['checked_at'],
        })
    repository.wake_run(case_id)
    return {'id': supplier_id}


def start(repository, case_id, actor, approval, collection):
    database = repository.database
    with database.transaction() as connection, database.bind_reads(connection):
        RuntimeControl(database).require_accepting(connection)
        if not _authorized(database, actor, case_id):
            raise PermissionError('Online collection requires case control and Collection Operator access.')
        plan = _plan(repository, repository.get_case_view(case_id), actor)
        if not plan or plan['basis'] != approval.expected_basis:
            raise BriefConflict('The saved search or public source scope changed. Review the current case.')
        prior = _latest_event(database, case_id, actor, plan['basis'], EVENT)
        if prior:
            if prior.get('offer_basis') and prior['offer_basis'] != approval.expected_offer:
                raise BriefConflict('This case already approved a different set of public sources.')
            return {**prior, 'idempotent': True}
        topic = plan.get('catalogue_term')
        _, config = SupplierIndex(database).configuration()
        saved_documents = _saved_documents(database, plan['profiles'], catalogue_term=topic,
                                          require_comparison_photo=bool(plan.get('direct') or plan.get('zero_cost_pages')))
        offer = _offer(database, plan, saved_documents)
        if offer['offer_basis'] != approval.expected_offer or not offer['offer_sources']:
            raise BriefConflict('The reviewed public scope changed. Review the latest sources in this case.')
        if not offer['max_requests']:
            raise BriefConflict('The current public collection allowance is used up. Review the limit shown in Explore.')
        admission, reservation = None, None
        if plan['case_limits']:
            admission, reason = _case_crawl_allowance(connection, case_id, config, plan, saved_documents, offer)
            if reason:
                raise BriefConflict(reason)
            if admission['cost']:
                reservation = reserve(connection, case_id, 'public-research-' + plan['basis'],
                                      'public_research', admission['cost'],binding=policy_binding([config.request_cost_aed,config.mib_cost_aed]))
        elif approval.automatic and not _automatic_allowed(config, case_id, actor, plan, saved_documents, offer):
            raise PermissionError('Enable automatic public search in this case’s Working limits.')
        if plan['discovered']:
            index = SupplierIndex(database)
            for profile in plan['profiles']:
                existing = connection.execute('SELECT active FROM index_sources WHERE id=?', (profile.id,)).fetchone()
                if not existing:
                    index.save_profile(profile, actor=actor, connection=connection)
                elif not existing['active'] or index.profile(profile.id, connection) != profile:
                    raise PermissionError('The discovered source profile was withdrawn or changed.')
        job_refs = {
            profile.id: collection.start({
                'source_id': profile.id, 'expected_config_id': plan['config_id'],
                'request_key': 'explore-online-' + json_digest([plan['basis'], profile.id]),
                'max_requests': min(_request_allowance(profile, plan.get('page_redirects', 0)),
                                    admission['case_window']['max_requests']) if admission and admission.get('case_window')
                                else _request_allowance(profile),
                'max_bytes': _byte_allowance(profile, supplier_page_bytes=plan.get('supplier_page_bytes'),
                                             supplier_image_bytes=plan.get('supplier_image_bytes',MAX_IMAGE_BYTES)),
                'max_domains': 1, 'max_pages_per_domain': catalogue_pages(profile) if topic else 1,
                'max_depth': 1 if topic else 0, 'seconds': admission['seconds'] if admission else SECONDS,
                **({'catalogue_term': topic} if topic else {}),
            }, actor=actor, connection=connection,
                case_window=admission.get('case_window') if admission else None)['id']
            for profile in (_pending_profiles(plan, saved_documents, config)[:3]
                            if plan['discovered'] and plan['zero_cost_pages']
                            and len({profile.purchase for profile in plan['profiles']}) == 1
                            else _pending_profiles(plan, saved_documents, config))
        }
        saved = {'basis': plan['basis'], 'jobs': list(job_refs.values()), 'job_refs': job_refs,
                 'planned_sources': [[profile.id, profile.version] for profile in plan['profiles']],
                 'saved_documents': saved_documents, 'offer_basis': offer['offer_basis'],
                 **({'automatic': True} if approval.automatic else {}),
                 **({key: plan[key] for key in ('authority_version','requirement_version','goal_versions')}
                    if admission else {}),
                 **({'reservation': reservation, 'grant_version': admission['grant_version']} if admission else {}),
                 **({'case_window': admission['case_window']} if admission and 'case_window' in admission else {})}
        repository._audit(connection, case_id, actor, EVENT, saved)
        return saved


def case_job_binding(connection, job_id):
    entry = connection.execute("""
        SELECT log.case_id, log.actor, log.detail_json FROM audit_log AS log
        WHERE log.event_type=? AND json_extract(log.detail_json, '$.authority_version') IS NOT NULL
        AND EXISTS (SELECT 1 FROM json_each(log.detail_json, '$.jobs') WHERE value=?)
    """, (EVENT, job_id)).fetchone()
    return (entry['case_id'], entry['actor'], read_json(entry['detail_json'])) if entry else None


def case_job_current(database, connection, binding):
    if not binding:
        return True
    case_id, actor, approval = binding
    case = connection.execute(
        'SELECT status,active_authority_version,active_requirement_version FROM cases WHERE id=?', (case_id,),
    ).fetchone()
    goal = workspace(database, case_id, connection)
    with database.bind_reads(connection):
        return bool(case and case['status'] != 'stopped'
                    and case['active_authority_version'] == approval['authority_version']
                    and case['active_requirement_version'] == approval['requirement_version']
                    and goal and goal['control_state'] == 'active' and goal['input_state'] == 'ready'
                    and [goal[key] for key in ('control_version','input_version','draft_version')] == approval['goal_versions']
                    and _authorized(database, actor, case_id))


def settle_case_collection(connection, binding):
    if not binding or not binding[2]['reservation']:
        return
    approval = binding[2]
    values=[];uncertain=False;error=None
    try:
        reservation=connection.execute('SELECT * FROM budget_reservations WHERE id=?',(approval['reservation'],)).fetchone()
        if not reservation:raise OperatingAccountingError('missing_collection_reservation')
        original=reservation_policy(connection,reservation)
        for ident in approval['jobs']:
            job=connection.execute('SELECT status,lease_token,usage_json,state_json FROM index_jobs WHERE id=?',(ident,)).fetchone()
            if not job or job['status'] not in {'completed','partial','stopped'} or job['lease_token']:return
            usage=read_json(job['usage_json'])
            if usage.get('accounting_error') or read_json(job['state_json'],{}).get('operating_policy')!=original:
                raise OperatingAccountingError('original_collection_accounting_unavailable')
            uncertain |= bool(operating_amount(usage.get('reserved_cost_aed'),derived=True))
            values.append(operating_amount(usage.get('cost_aed'),derived=True))
        total=exact_sum(values)
    except OperatingAccountingError as exc:total=None;error=exc.code;original=None
    settle(connection,approval['reservation'],None if uncertain else total,binding=original,error=error)


def continue_saved_search(repository, case_id, actor, collection):
    case = repository.get_case_view(case_id)
    if not case['mandate'].get('public_research'):
        return
    online = project(repository, case, actor)
    if not online or online['status'] != 'available' or not online.get('automatic'):
        return
    try:
        approved = start(repository, case_id, actor, CollectionApproval(
            expected_basis=online['basis'], expected_offer=online['offer_basis'], automatic=True,
        ), collection)
    except (BriefConflict, PermissionError):
        # A changed case, scope or allowance is shown by the current chat projection.
        return
    if not approved.get('idempotent'):
        drive(repository, case_id, actor, approved, collection)


def _replacement(repository, case_id, actor, approval, collection):
    """Use another admitted result, never retry a failed site or renew its window."""
    database = repository.database
    with database.transaction() as connection, database.bind_reads(connection):
        RuntimeControl(database).require_accepting(connection)
        plan = _plan(repository, repository.get_case_view(case_id), actor)
        if (not plan or not plan['discovered'] or not plan['zero_cost_pages']
                or plan['basis'] != approval['basis'] or plan['authority_version'] != approval.get('authority_version')
                or len({profile.purchase for profile in plan['profiles']}) != 1
                or not _authorized(database, actor, case_id)):
            return None
        current = _latest_event(database, case_id, actor, plan['basis'], EVENT)
        if not current or current['jobs'] != approval['jobs'] or not current.get('case_window'):
            return None
        refs = current['job_refs']
        jobs = [collection.job(ident, connection) for ident in current['jobs']]
        if any(job['status'] not in {'completed', 'partial'} for job in jobs):
            return None
        sources = [source for profile in plan['profiles'] if profile.id in refs
                   for source in _read_sources(database, collection.job(refs[profile.id], connection), profile)]
        if sum(bool(source.get('comparison', {}).get('photo')) for source in sources) >= 3:
            return None
        profile = next((profile for profile in plan['profiles'] if profile.id not in refs), None)
        window = current['case_window']
        usage = [read_json(row['usage_json']) for row in connection.execute(
            'SELECT usage_json FROM index_jobs WHERE budget_window=?', (window['id'],))]
        requests = window['max_requests'] - sum(row['requests'] for row in usage)
        byte_bound = _byte_allowance(profile, supplier_page_bytes=plan['supplier_page_bytes'],
                                     supplier_image_bytes=plan['supplier_image_bytes']) if profile else 0
        remaining_bytes = window['max_bytes'] - sum(row['bytes'] + row.get('reserved_bytes', 0) for row in usage)
        from saqr.workflows.research_web_search import case_public_grant
        grant = case_public_grant(connection, case_id, plan['authority_version'], plan['case_limits'])
        if not grant or grant['version'] != current.get('grant_version'):
            return None
        expiry = datetime.fromisoformat(grant['created_at']) + timedelta(minutes=plan['case_limits']['minutes'])
        seconds = min(SECONDS, int((expiry - datetime.now(UTC)).total_seconds()))
        if not profile or requests < REQUESTS_PER_SOURCE or remaining_bytes < byte_bound or seconds < 20:
            return None
        ident = collection.start({
            'source_id': profile.id, 'expected_config_id': plan['config_id'],
            'request_key': 'explore-online-' + json_digest([plan['basis'], profile.id]),
            'max_requests': min(_request_allowance(profile, plan['page_redirects']), requests),
            'max_bytes': byte_bound, 'max_domains': 1, 'max_pages_per_domain': 1, 'max_depth': 0,
            'seconds': seconds,
        }, actor=actor, connection=connection, case_window=window)['id']
        updated = {**current, 'jobs': [*current['jobs'], ident], 'job_refs': {**refs, profile.id: ident},
                   'replacement_source': profile.id}
        repository._audit(connection, case_id, actor, EVENT, updated)
        return updated


def drive(repository, case_id, actor, approval, collection):
    pending = list(approval['jobs'])
    if not pending:
        return
    while pending:
        remaining = []
        for ident in pending:
            job = collection.job(ident)
            if job['status'] not in {'queued', 'running'}:
                continue
            if RuntimeControl(repository.database).control()['state'] != 'accepting':
                return
            plan = _plan(repository, repository.get_case_view(case_id), actor)
            if not plan or plan['basis'] != approval['basis'] or (
                'authority_version' in approval and plan['authority_version'] != approval['authority_version']
            ):
                collection.control(ident, 'stop', actor=actor, reason='The case or reviewed public scope changed.')
                continue
            if datetime.now(UTC) >= datetime.fromisoformat(job['deadline']):
                collection.control(ident, 'stop', actor=actor, reason='The online search time limit was reached.')
                continue
            job = collection.step(ident)
            if job['status'] in {'queued', 'running'}:
                remaining.append(ident)
        pending = remaining
        if not pending:
            replacement = _replacement(repository, case_id, actor, approval, collection)
            if replacement:
                pending = [ident for ident in replacement['jobs'] if ident not in approval['jobs']]
                approval = replacement
        if pending:
            sleep(.4)
