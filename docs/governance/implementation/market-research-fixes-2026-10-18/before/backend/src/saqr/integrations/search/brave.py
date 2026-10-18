"""Discovery candidate for controlled comparison; never selected automatically."""
import httpx
from saqr.integrations.search.public_web import public_url


class BraveSearchAdapter:
    provider = 'brave'
    def __init__(self, api_key, transport=None):
        self.api_key, self.transport = api_key, transport

    def execute(self, kind, *, query='', **_):
        if kind != 'search': raise ValueError('Brave supplies discovery only; use the controlled page reader')
        with httpx.Client(transport=self.transport, timeout=20, follow_redirects=False, trust_env=False) as client:
            with client.stream('GET','https://api.search.brave.com/res/v1/web/search',
                params={'q':query,'count':6,'extra_snippets':'true'},
                headers={'X-Subscription-Token':self.api_key,'Accept':'application/json'}) as response:
                if response.status_code != 200: raise RuntimeError('Brave discovery request failed')
                raw=bytearray()
                for chunk in response.iter_bytes():
                    raw.extend(chunk)
                    if len(raw)>350000: raise ValueError('Search response exceeds the reading limit')
        import json
        body=json.loads(raw)
        sources=[]
        for item in body.get('web',{}).get('results',[])[:6]:
            try: url=public_url(item['url'])
            except (KeyError,ValueError): continue
            text='\n'.join([item.get('description',''),*item.get('extra_snippets',[])])[:12000]
            if text: sources.append({'url':url,'title':item.get('title','')[:240],'text':text,'type':'search_excerpt'})
        return {'sources':sources,'links':[],'credits':None,'notice':'Brave comparison candidate; credits are estimated until provider usage is supplied.'}
