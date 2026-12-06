"""Parser semantics invalidate current authority, never rewrite saved history."""
import pytest
from test_commercial_source_journeys import financial_pair


@pytest.mark.parametrize('previous_revision',['2026-12-01-reviewed-ocr-and-price-columns-r22','2026-12-06-offer-reply-source-frames-r23','2026-12-06-ocr-citations-prerequisites-r24','2026-12-06-material-decisions-image-pages-r25','2026-12-06-specific-decisions-verified-terms-r26','2026-12-06-uncertain-item-association-r27'])
def test_older_structured_results_and_source_permissions_need_current_review(client,monkeypatch,previous_revision):
    from saqr.storage import repository as storage
    from saqr.controls.provider_data import source_digest
    repo,cid,base,_=financial_pair(client)
    original=storage.json_digest
    def predecessor(value):
        if isinstance(value,dict) and value.get('commercial_controls_revision')=='2026-12-06-verified-question-batches-r28':
            value={**value,'commercial_controls_revision':previous_revision}
        return original(value)
    with monkeypatch.context() as old:
        old.setattr(storage,'json_digest',predecessor)
        previous=source_digest(repo,cid)
        assert client.post(base+'/compare').status_code==200
    packages=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
    quotes=repo.quotations(cid);calls=repo.database.fetch_all('SELECT * FROM model_calls')
    assert source_digest(repo,cid)!=previous
    assert client.get(base).json()['latest_decision_package']['is_stale']
    assert repo.quotations(cid)==quotes and repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))==packages
    assert repo.database.fetch_all('SELECT * FROM model_calls')==calls
    assert not repo.database.fetch_all('SELECT * FROM outbox')
