"""Admission and planning for supplier pages returned by a case's web search."""
import re
from decimal import Decimal
from saqr.controls.budget import operating_amount,collection_charge,exact_multiply,OperatingAccountingError
from urllib.parse import unquote, urlsplit

from saqr.contracts.supplier_index import SourceProfile
from saqr.integrations.search.public_web import public_url
from saqr.storage.database import json_digest, read_json

# Search results and social/marketplace listings remain discovery links.
_EXCLUDED = {
    'amazon.com', 'amazon.ae', 'alibaba.com', 'aliexpress.com', 'noon.com', 'ebay.com',
    'facebook.com', 'instagram.com', 'linkedin.com', 'tiktok.com', 'youtube.com',
    'reddit.com', 'google.com', 'bing.com', 'wikipedia.org', 'pinterest.com', 'tradeling.com',
    'tradeindia.com', 'indiamart.com', 'made-in-china.com', 'globalsources.com',
}
_RESTRICTED = re.compile(r'(?:^|/)(?:cart|checkout|login|signin|register|account|admin|api|search|privacy|terms)(?:/|$)', re.I)
PAGE_REDIRECTS = 2


def supplier_page_url(profile, url, chain=()):
    """A canonical page stays on the exact reviewed HTTPS origin and retains its entry URL."""
    if url in profile.seed_urls and not chain:
        return True
    if (not isinstance(chain, (list, tuple)) or not 2 <= len(chain) <= PAGE_REDIRECTS + 1
            or any(not isinstance(item, str) for item in chain)
            or chain[0] not in profile.seed_urls or chain[-1] != url or len(set(chain)) != len(chain)):
        return False
    origin = urlsplit(chain[0])
    try:
        return all(public_url(item) == item and urlsplit(item).scheme == 'https'
                   and urlsplit(item).netloc == origin.netloc for item in chain)
    except ValueError:
        return False


def allowed_page(config, url):
    recipe = config.automatic_discovery
    if not (config.case_web_pages and config.case_online_collection
            and recipe.public_site_rule == 'public_sites_with_exceptions'):
        return False
    try:
        clean = public_url(url)
        parts = urlsplit(clean)
    except ValueError:
        return False
    host = parts.hostname
    return (clean == url and parts.scheme == 'https' and parts.port is None
            and not parts.query and not _RESTRICTED.search(unquote(parts.path))
            and not any(host == blocked or host.endswith('.' + blocked)
                        for blocked in _EXCLUDED | set(recipe.deny_hosts)))


def zero_cost_case_pages(config, limits):
    return bool(config.case_zero_cost_pages and limits and operating_amount(limits['max_cost_aed'],derived=True).is_zero())


def eligible_supplier_page(config, profile):
    return (profile.kind == 'supplier_site' and profile.family == 'supplier'
            and profile.permission == 'permitted' and not profile.fixture and not profile.catalogue_paths
            and len(profile.seed_urls) == 1 and allowed_page(config, profile.seed_urls[0]))


def admission_version(config, profile):
    recipe = config.automatic_discovery
    return json_digest([profile.id, profile.version, recipe.version,
                        recipe.public_site_rule, recipe.public_site_basis, recipe.deny_hosts])


_GENERIC_PRODUCT_TERMS = {
    'branded', 'custom', 'customized', 'customised', 'printed', 'personalized', 'personalised',
    'promotional', 'need', 'want', 'the', 'and', 'supplier', 'suppliers', 'vendor', 'vendors',
    'find', 'source', 'search', 'looking', 'please', 'how', 'are', 'you', 'your', 'what',
    'hello', 'hey', 'there', 'doing', 'going', 'today', 'thanks', 'thank', 'have', 'been',
}


def product_terms(topic):
    return tuple(dict.fromkeys(
        word for word in re.findall(r'[^\W_]{3,}', topic.casefold()) if word not in _GENERIC_PRODUCT_TERMS
    ))


_CUSTOMIZATION = {
    'brand', 'branded', 'branding', 'custom', 'customised', 'customized',
    'personalised', 'personalized', 'printed', 'printing', 'logo',
}


def _covers_discovery_terms(text, terms):
    words = set(re.findall(r'[^\W_]+', text.casefold()))
    for term in terms:
        if term in words:
            continue
        if term in _CUSTOMIZATION and words & _CUSTOMIZATION:
            continue
        singular = term.removesuffix('s')
        if len(singular) >= 3 and not term.endswith('ss') and {singular, singular + 's'} & words:
            continue
        return False
    return True


def discovery_terms(profile):
    # SourceProfile removes duplicates, including the repeated term for a single-word topic.
    return profile.terms[1:] or [profile.purchase]


def discovery_words(terms):
    """Literal variants for the same singular/plural forms accepted by page admission."""
    return list(dict.fromkeys(word for term in terms for word in (
        (term, term.removesuffix('s'), term.removesuffix('s') + 's')
        if len(term.removesuffix('s')) >= 3 and not term.endswith('ss') else (term,))))


def discovery_source_text(source, terms):
    if not terms:
        return None
    text = source['text']
    if _covers_discovery_terms(text, terms):
        return text
    original = source.get('original_text')
    if original:
        from lxml import html

        page = html.fromstring(original)
        description = page.find('.//meta[@name="description"]')
        if description is not None:
            content = description.get('content', '').strip()
            if 30 <= len(content) <= 500 and _covers_discovery_terms(content, terms):
                return content + '\n' + text
    return None


def saved_product_terms(query):
    from saqr.workflows.research_chat import _area
    from saqr.workflows.research_web_search import public_query

    request = public_query(query.splitlines()[0], '') if query.strip() else None
    if not request:
        return ()
    topic = request.removesuffix(' suppliers')
    region = _area(topic)
    if region:
        topic = re.sub(r'\b' + re.escape(region) + r'\b', '', topic, flags=re.I)
    return product_terms(topic)

def _supplier_host(url):
    try:
        return (urlsplit(url).hostname or '').removeprefix('www.')
    except ValueError:
        return ''


def plan(database, case, actor, config_id, config, research, state, goal, *, exclude_urls=()):
    from saqr.workflows.research_online import BYTES_PER_SOURCE, REQUESTS_PER_SOURCE
    from saqr.workflows.research_web_search import FINISHED, case_public_grant, public_query, web_scope
    from saqr.integrations.search.supplier_preview import MAX_IMAGE_BYTES

    limits = (case.get('mandate') or {}).get('public_research') or {}
    if not (config.case_web_pages and limits.get('discover_web')):
        return []
    with database.read_snapshot() as connection:
        from saqr.workflows.research_subject import case_search, routed_items
        search = case_search(connection, case['id'], goal['original_goal'])
        if search['spelling']:
            return []
        items = routed_items(search)
        grant = case_public_grant(connection, case['id'], case['active_authority_version'], limits)
        if not grant:
            return []
        basis = json_digest([case['id'], actor, config_id, *web_scope(case, grant, research, goal, items=items, kinds=search['kinds'])])
        row = connection.execute("""
            SELECT detail_json FROM audit_log WHERE case_id=? AND actor=? AND event_type=?
              AND json_extract(detail_json,'$.basis')=?
              AND json_extract(detail_json,'$.status') IN ('completed','partial')
        """, (case['id'], actor, FINISHED, basis)).fetchone()
        if not row:
            return []
        result = read_json(row['detail_json'])
        whole_count = min(6,
                          (limits['max_requests'] - result['requests']) // REQUESTS_PER_SOURCE)
        try:
            config.require_operating_prices()
            max_unit_cost=collection_charge(config.request_cost_aed,config.mib_cost_aed,REQUESTS_PER_SOURCE,BYTES_PER_SOURCE+MAX_IMAGE_BYTES)
            if max_unit_cost and not zero_cost_case_pages(config,limits):
                limit=operating_amount(limits['max_cost_aed'],derived=True)
                whole_count=max(n for n in range(whole_count+1) if exact_multiply(max_unit_cost,n)<=limit)
        except OperatingAccountingError:return []
        if whole_count < 1:
            return []
        groups = []
        for item, kind in zip(items, search['kinds'], strict=True):
            query = public_query(item, '')
            if not query:
                return []
            topic = query.removesuffix(' suppliers')
            links = [link for link in result['links'] if len(items) == 1 or link.get('item') == item]
            if kind != 'product':
                # Prioritize actual service mentions without treating titles as evidence.
                words = product_terms(topic)
                links.sort(key=lambda link: not _covers_discovery_terms(link.get('title', ''), words))
            groups.append((topic, links))
        # One candidate per item first, then additional already-admitted search links.
        candidates = [(topic, links[rank]) for rank in range(6) for topic, links in groups if rank < len(links)]
        profiles, origins = [], set()
        excluded = {_supplier_host(url) for url in exclude_urls}
        if len(items) == 1 and zero_cost_case_pages(config, limits):
            excluded.update(_supplier_host(source['url']) for source in state.get('sources', [])
                            if source.get('index_document_id') and source.get('url'))
        for topic, link in candidates:
            url = link['url']
            if not allowed_page(config, url):
                continue
            host = _supplier_host(url)
            if host in excluded or (topic, host) in origins:
                continue
            origins.add((topic, host))
            terms = list(dict.fromkeys(word for word in re.findall(r'[^\W_]+', topic.casefold()) if len(word) >= 3))
            if not terms:
                continue
            area = state['location']
            identity = json_digest([url, topic, area, case['language'], config.automatic_discovery.version,
                                    config.automatic_discovery.public_site_basis, config.automatic_discovery.deny_hosts])
            profiles.append(SourceProfile(
                id='case-web-' + identity[:32], label=host, kind='supplier_site', family='supplier',
                area=area, language=case['language'], category='Public supplier discovery', purchase=topic,
                seed_urls=[url], terms=[topic, *terms], permission='permitted',
                permission_basis='Current public-site rule. Exact HTTPS page and same-origin product image subject to robots and publisher directives.',
                comparison_image=True, case_discovered=True,
            ))
            if len(profiles) == whole_count:
                break
        return profiles
