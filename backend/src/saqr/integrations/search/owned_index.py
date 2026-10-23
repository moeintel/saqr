"""Local discovery; this adapter has no external search dependency."""
from saqr.storage.supplier_index import SupplierIndex
from saqr.integrations.search.replay import DisabledSearchAdapter


class SupplierIndexAdapter:
    provider = 'supplier_index'
    local = True

    def __init__(self, database, *, fixture=False):
        self.index=SupplierIndex(database)
        self.fixture=fixture

    def execute(self, kind, *, query='', case_id='', limit=8, full_text=False, ids=None, **_):
        if kind != 'search': raise ValueError('Use the controlled reader for public page inspection')
        _,config=self.index.configuration()
        if not config.enabled and not self.fixture: raise ValueError('Owned discovery is disabled')
        from saqr.storage.database import read_json
        from saqr.workflows.research_intake import area_conflicts
        row=self.index.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case_id,)) if case_id else None
        state=read_json(row['state_json']) if row else {}
        purchase=' '.join((state.get('specific_purchase') or '').casefold().split())
        if (state.get('location') and area_conflicts(config.area,state['location'])) or (state.get('category_group') and state['category_group']!=config.category) or (state.get('language') and state['language']!=config.language) or (purchase and purchase!=' '.join(config.purchase.casefold().split())):
            return {'sources':[],'links':[],'credits':0,'coverage':self.index.snapshot()['coverage'],'search_status':'out_of_scope','notice':'The owned index has no validated coverage for this purchase or area.'}
        snapshot=self.index.snapshot()
        coverage=dict(snapshot['coverage'])
        latest=next((j for j in snapshot['jobs'] if bool(j['input'].get('fixture'))==self.fixture),None)
        if latest:
            coverage['recent_collection']={'job_id':latest['id'],'status':latest['status'],'updated_at':latest['updated_at'],
                'usage':latest['usage'],'coverage':latest['state'].get('coverage',{}),'reason':latest['reason']}
        hits=self.index.search(query,category=config.category,area=config.area,language=config.language,fixture=self.fixture,limit=limit,ids=ids)
        sources=self.sources(hits,full_text=full_text)
        return {'sources':sources,'links':[h['url'] for h in hits],'credits':0,
                'coverage':coverage,
                'notice':'Owned index search. Retained page dates and claim-specific evidence rules apply; qualification remains separate.' if hits else 'No indexed matches in the selected pilot scope. Coverage is incomplete.'}

    def sources(self,hits,*,full_text=True):
        sources=[]
        for hit in hits:
            # A current retained public page is usable only for an eligible claim.
            # Archives and stale records remain leads. Query time is never a read date.
            current=hit['freshness']=='current_for_purpose'
            sources.append({'url':hit['url'],'title':hit['title'],'text':hit['text'] if current or full_text else hit['passage'],'locator':hit['locator'],
                'type':'page' if current else 'search_excerpt','extractor':hit['extractor'],
                'retrieved_at':hit['checked_at'] if current else hit['captured_at'],'captured_at':hit['captured_at'],'checked_at':hit['checked_at'],
                'discovery':hit.get('discovery',{}),'scope_hint':hit.get('scope_hint',''),'service_area_evidence':hit.get('service_area_evidence',''),
                'source_profile_id':hit['source_id'],'source_profile_version':hit['source_version'],
                'index_supplier_id':hit['supplier_id'],'index_document_id':hit['id'],'index_content_hash':hit['content_hash'],
                'source_family':hit['family'],'discovery_route':hit['route'],'freshness':hit['freshness'],
                'bm25_rank':hit.get('rank'),'supplier_name':hit['supplier_name'],'supplier_website':hit['supplier_website'],'fixture':hit['fixture'],
                'retrieval_passage':{'text':hit['passage'],'start':int(hit['locator']),'end':int(hit['locator'])+len(hit['passage'])} if current or full_text else None})
        return sources

    def inventory(self,*,ids=None):
        _,config=self.index.configuration()
        return self.sources(self.index.inventory(category=config.category,area=config.area,language=config.language,fixture=self.fixture,ids=ids))

    def seed_links(self):
        _,config=self.index.configuration()
        return list(dict.fromkeys(url for profile in self.index.snapshot()['profiles'] if profile['permission']=='permitted' and profile['fixture']==self.fixture and profile['category']==config.category and profile['area']==config.area for url in profile['seed_urls']))[:60]


def configured_discovery(database):
    _,config=SupplierIndex(database).configuration()
    return SupplierIndexAdapter(database) if config.enabled else DisabledSearchAdapter()
