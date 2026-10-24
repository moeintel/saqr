"""Authored privacy control proof; temporary native DB, no network or user data."""
from tempfile import TemporaryDirectory
from pathlib import Path
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows.research_methods import final_review_items
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.model_service.service import UnavailableModelService


def run():
    with TemporaryDirectory() as folder:
        db=Database(Path(folder)/'proof.db');db.migrate();repo=CaseRepository(db)
        case=repo.create_case(title='Authored privacy proof',description='No real supplier data',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
        flow=ResearchFlow(repo,UnavailableModelService(),DisabledSearchAdapter())
        state={'goal':'Photography in Dubai','location':'Dubai','unified':{'version':2},'sources':[{
            'id':'private','text':'PRIVATE-CANARY exact internal supplier words','type':'historical_record','title':'Private test source',
            'directory_record_id':'private-record'}],'candidates':[{'name':'PRIVATE-CANARY derived identity','website':'https://private.example/',
            'source_id':'private','passage':'PRIVATE-CANARY exact internal supplier words','summary':'PRIVATE-CANARY derived summary','claims':[],'questions':[]}],
            'findings':[],'coverage':[],'gaps':[],'open_points':[]}
        items,_=final_review_items(state)
        try:flow._review_request(case,state,items)
        except PermissionError:pass
        else:raise AssertionError('Private evidence reached the external review request')
        assert not db.fetch_all('SELECT * FROM model_calls')
        return {'private_final_review_blocked_before_dispatch':True,'network_calls':0,'model_calls':0,'real_supplier_data':False}

if __name__=='__main__':print(run())
