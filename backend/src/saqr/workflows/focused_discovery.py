"""Bounded observed-link priorities. Location alone never establishes supplier relevance."""
from urllib.parse import urlsplit,unquote
import re


def link_priority(url,label,terms):
    """Rank the configured service phrases before broad photography navigation."""
    def words(value):
        value=re.sub(r'photograph(?:y|er|ers|ic)?','photograph',unquote(value).casefold())
        return ' '.join(re.findall(r'[^\W_]+',value))
    cue=words(urlsplit(url).path+' '+urlsplit(url).hostname+' '+label)
    phrases=[words(t) for t in terms if len(words(t).split())>1]
    if any(p in urlsplit(url).path.casefold() for p in ('/profiles/','/profile/','/creators/','/creator/','/company/','/supplier/')):return 120
    if any(p and p in cue for p in phrases):return 110
    target=set(' '.join(phrases).split())
    if phrases and any(t in cue.split() and t not in target for t in ('shop','print','education','workshop','course','exhibition','blog','news','beauty','ecommerce','product')):return 30
    if label.strip().casefold()=='website' or 'visit website' in label.casefold() or any(p in urlsplit(url).path.casefold() for p in ('/profiles/','/profile/','/creators/','/creator/','/company/','/supplier/')):return 95
    return 70


def robots_redirect(url,location,chain=()):
    from urllib.parse import urljoin
    from saqr.integrations.search.public_web import public_url
    if not location.strip():raise ValueError('Robots redirect has no target')
    chain=list(chain) or [public_url(url)]
    try:target=public_url(urljoin(url,location))
    except ValueError as exc:raise ValueError('Robots redirect rejected: '+str(exc)) from None
    if target in chain or len(chain)>=4:raise ValueError('Robots redirect loop or three-hop limit')
    if urlsplit(url).scheme=='https' and urlsplit(target).scheme!='https':raise ValueError('Robots redirect cannot downgrade HTTPS')
    return target,chain+[target]


def prioritized_links(origin,links,labels,terms):
    from saqr.integrations.search.public_web import public_url
    normalized_labels={}
    for raw,label in labels.items():
        try:normalized_labels[public_url(raw)]=label
        except ValueError:continue
    labels=normalized_labels
    host=urlsplit(origin).hostname;result=[];seen=set()
    for raw in links[:500]:
        try:url=public_url(raw)
        except ValueError:continue
        if url in seen:continue
        seen.add(url);parts=urlsplit(url);cue=(unquote(parts.path)+' '+parts.hostname+' '+labels.get(url,'')).casefold()
        if any(x in parts.path.casefold() for x in ('/privacy','/terms','/login','/cart','/checkout','/register','/sign-in','/cookies','/cookie-policy')):continue
        if parts.hostname in {'facebook.com','www.facebook.com','instagram.com','www.instagram.com','youtube.com','www.youtube.com','linkedin.com','www.linkedin.com','twitter.com','x.com'}:continue
        service=any(t.casefold() in cue for t in terms) or any(t in cue for t in ('photograph','photo studio','photo coverage','videograph'))
        outward=parts.hostname!=host
        label=' '.join(labels.get(url,'').casefold().split())
        profile_link=not outward and any(p in parts.path.casefold() for p in ('/profiles/','/profile/','/creators/','/creator/','/company/','/supplier/'))
        website_link=label=='website' or 'visit website' in label or label.startswith('visit ')
        if not service and not profile_link and not (outward and website_link):continue
        result.append((-link_priority(url,labels.get(url,''),terms),url))
    # Round-robin domains before second pages so navigation does not monopolize the cap.
    result.sort();ordered=[]
    for score in sorted({score for score,_ in result}):
        domains={}
        for rank,url in result:
            if rank==score:domains.setdefault(urlsplit(url).hostname,[]).append(url)
        for i in range(3):
            for group in domains.values():
                if i<len(group):ordered.append(group[i])
    return ordered[:100]


def sitemap_urls(body,url):
    """Only bounded, same-host XML locations; dates and priority are never evidence."""
    from xml.etree import ElementTree
    from saqr.integrations.search.public_web import public_url
    if len(body)>350000 or b'<!DOCTYPE' in body.upper() or b'<!ENTITY' in body.upper():raise ValueError('Unsafe or oversized sitemap')
    root=ElementTree.fromstring(body)
    if root.tag.rsplit('}',1)[-1] not in {'urlset','sitemapindex'}:raise ValueError('Unsupported sitemap root')
    result=[]
    for node in root.iter():
        if len(result)>=100:break
        if node.tag.rsplit('}',1)[-1]!='loc' or not node.text:continue
        try:target=public_url(node.text.strip())
        except ValueError:continue
        if urlsplit(target).hostname==urlsplit(url).hostname and target not in result:result.append(target)
    return {'urls':result,'nested':root.tag.rsplit('}',1)[-1]=='sitemapindex'}
