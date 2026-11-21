"""Failed native checks retain their receipts while admitted alternatives use the same window."""
from datetime import datetime, timedelta

import httpx
import pytest

from saqr.storage.database import read_json
from saqr.workflows.research_web_search import tavily
from test_new_case_research_defaults import configure_pages, create, start_saved


@pytest.mark.parametrize('failure', ['decode', 'rate_limit', 'publisher'])
def test_alternatives_keep_the_original_case_window_and_failed_receipt(client, monkeypatch, tmp_path, failure):
    db = configure_pages(client, monkeypatch, tmp_path)
    calls, searches = [], []
    def search(query, **kwargs):
        searches.append(query)
        return [{'title':'Custom branded mugs', 'url':f'https://mugs{i}.example.net/mugs'} for i in range(6)]
    class Reader:
        def execute(self, kind, *, url, **kwargs):
            calls.append((kind,url))
            if kind == 'robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}], 'response_bytes':22}
            if kind == 'supplier_image':
                if 'mugs0.' in url and url.endswith('/mugs.webp'):
                    return {'response_bytes':1800, 'photo_error':'Synthetic invalid image' if failure=='decode' else 'Publisher restricts retention',
                            'photo_alternative_allowed':failure=='decode'}
                return {'photo':'YWJjZA==','response_bytes':8}
            if 'mugs0.' in url and failure=='rate_limit':
                raise httpx.HTTPStatusError('Rate limited', request=httpx.Request('GET',url),
                    response=httpx.Response(429,headers={'Retry-After':'3600'}))
            text='We print branded mugs with your logo.\nOur office is based in Dubai.\nWe deliver across the UAE.\nFrom AED 12 per piece.'
            markup='<h1>Branded mugs</h1><img alt="Mugs" src="/mugs.webp"><img alt="Ceramic mugs" src="/ceramic-mugs.webp">'
            return {'sources':[{'url':url,'title':'Branded mugs','text':text,'original_text':markup}], 'response_bytes':len(markup)}
    monkeypatch.setattr(tavily,'search',search)
    client.app.state.online_collection_reader = Reader()
    view,_ = create(client,goal='i need branded mugs')
    result = start_saved(client,view['id'])
    sources = result['research_online']['sources']
    assert sum(bool(source['comparison'].get('photo')) for source in sources) == 3
    assert result['research_online']['status'] == 'partial'  # The original failure is preserved.
    assert len(searches)==1 and len(calls)+1<=20
    image0=[url for kind,url in calls if kind=='supplier_image' and 'mugs0.' in url]
    assert image0 == (['https://mugs0.example.net/mugs.webp','https://mugs0.example.net/ceramic-mugs.webp'] if failure=='decode'
                      else [] if failure=='rate_limit' else ['https://mugs0.example.net/mugs.webp'])
    jobs=db.fetch_all('SELECT * FROM index_jobs ORDER BY rowid')
    assert len(jobs)==(3 if failure=='decode' else 4)
    assert len({job['budget_window'] for job in jobs})==1
    history=result['research_online']['run_history']
    assert len(history)==len(jobs), 'A replacement receipt must not duplicate prior usage in Run & usage'
    assert sum(row['requests'] for row in history)==sum(read_json(job['usage_json'])['requests'] for job in jobs)
    grant=db.fetch_one('SELECT created_at FROM authority_versions WHERE case_id=? AND version=1',(view['id'],))
    expiry=datetime.fromisoformat(grant['created_at'])+timedelta(minutes=30)
    assert all(datetime.fromisoformat(job['deadline'])<=expiry for job in jobs)
    assert all(read_json(job['input_json'])['seconds']<=45 for job in jobs)
    assert db.fetch_one("SELECT 1 FROM index_urls WHERE status='failed'")
    if failure=='rate_limit':
        origin=db.fetch_one("SELECT next_at FROM index_origins WHERE origin='live:https://mugs0.example.net'")
        assert datetime.fromisoformat(origin['next_at']) > datetime.fromisoformat(jobs[0]['deadline'])
    assert result['active_authority_version']==1
    assert result['mandate']['public_research']==view['mandate']['public_research']
    before=len(calls)
    client.get('/api/cases/'+view['id']).raise_for_status()
    assert len(calls)==before
    assert not db.fetch_all('SELECT * FROM outbox')


def test_existing_three_source_plan_keeps_its_results_after_upgrade(client, monkeypatch, tmp_path):
    from saqr.workflows import case_web_sources
    db = configure_pages(client, monkeypatch, tmp_path)
    calls=[]
    monkeypatch.setattr(tavily,'search',lambda *_a,**_k:[
        {'title':'Branded mugs', 'url':f'https://mugs{i}.example.net/mugs'} for i in range(6)])
    class Reader:
        def execute(self,kind,*,url,**kwargs):
            calls.append((kind,url))
            if kind=='robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}], 'response_bytes':22}
            if kind=='supplier_image':
                return {'photo':'YWJjZA==','response_bytes':8}
            return {'sources':[{'url':url,'title':'Custom branded mugs',
                'text':'We print branded mugs with your logo. We deliver across the UAE.',
                'original_text':'<h1>Branded mugs</h1><img alt="Mugs" src="/mugs.webp">'}], 'response_bytes':100}
    client.app.state.online_collection_reader=Reader()
    original=case_web_sources.plan
    with monkeypatch.context() as older:
        older.setattr(case_web_sources,'plan',lambda *a,**k:original(*a,**k)[:3])
        view,_=create(client,goal='i need branded mugs')
        before=start_saved(client,view['id'])['research_online']
    db.execute("UPDATE audit_log SET detail_json=json_remove(detail_json,'$.planned_sources') WHERE case_id=? AND event_type='research_online_started'",(view['id'],))
    count=len(calls)
    after=client.get('/api/cases/'+view['id']).raise_for_status().json()['research_online']
    assert after['basis']==before['basis']
    assert after['sources']==before['sources'] and len(after['sources'])==3
    assert len(calls)==count and len(db.fetch_all('SELECT * FROM index_jobs'))==3
