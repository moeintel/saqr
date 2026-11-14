"""Supplier confirmations stay prospective in the Research completion review."""
from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json

from saqr.storage.database import json_text, read_json
from test_draft_format_correction import format_flow, hybrid


def test_completion_rationale_is_reviewed_again_after_correction(hybrid, repository, monkeypatch):
    case_id, flow, calls = format_flow(hybrid, repository, monkeypatch, max_requests=40)
    row = flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case_id,))
    state = read_json(row['state_json'])
    state.update(remaining_seconds=3600, deadline=(datetime.now(UTC) + timedelta(hours=1)).isoformat())
    flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?', (json_text(state), case_id))
    provider = flow.model._provider
    original = provider._complete
    rationale = 'Ask suppliers to confirm their service area and current availability.'
    drafts = []

    def answer(request, **kwargs):
        response = original(request, **kwargs)
        context = json.loads(request.prompt.rsplit('\n', 1)[1])
        if request.task == 'research_plan':
            assert 'name the material terms suppliers still need to confirm' in request.prompt
            assert 'open supplier confirmations are recorded for review' not in request.prompt
            drafts.append(context['phase'])
            content = {**response.content, 'rationale': rationale}
            if context['phase'] != 'repair':
                source = context['sources'][0]
                content['finding_updates'] = [{'item_id':'', 'statement':'The public fixture describes photography services.',
                                               'evidence_ref':source['quote_refs'][0]['ref']}]
            return replace(response, content=content)

        for item in context['items']:
            if item['kind'] == 'completion_rationale':
                assert item['statement'] == rationale
        if len(drafts) == 1:
            for item in context['items']:
                if item['evidence_refs']:
                    response.content['items'][item['item_id']].update(
                        text_support='unclear', reason='Fixture trigger for the single complete re-review.')
                    break
        return response

    monkeypatch.setattr(provider, '_complete', answer)
    result = flow.drive(case_id)

    assert drafts == ['research', 'repair'], result['reason']
    assert result['state']['review_current']
    assert result['state']['repair_cycles'] == 1
    assert result['state']['completion_proposal']['rationale'] == rationale
    assert sum(request.task == 'research_plan' for request, _ in calls) == 3
    assert not flow.database.fetch_all('SELECT * FROM outbox')
