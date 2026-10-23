"""Explicit real-data activation; defaults and native safeguards stay intact."""
import json
from pathlib import Path
from time import monotonic
import pytest
from saqr.contracts.retrieval import RetrievalControl,RerankingControl
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows.reranking import RerankingSession

ROOT=Path(__file__).parents[2]
NOTE='User explicitly approved all retrieval stages for the local research trial.'


def controls():
    r=json.loads((ROOT/'config/retrieval.example.json').read_text())
    r.update(mode='hybrid',min_similarity=.35,recorded_data_approval=NOTE)
    r['reranking']=json.loads((ROOT/'config/reranking-tinybert.example.json').read_text())['reranking']
    r['reranking'].update(mode='experiment',recorded_data_approval=NOTE)
    return RetrievalControl.model_validate(r)


def test_approval_is_optional_and_old_defaults_serialize_unchanged():
    value=RetrievalControl().model_dump()
    assert 'recorded_data_approval' not in value
    assert 'recorded_data_approval' not in value['reranking']
    assert value['mode']=='bm25' and value['reranking']['mode']=='off'


@pytest.mark.parametrize('kind',['retrieval','reranking'])
@pytest.mark.parametrize('note',['short',' '*30,' '*25+'x'])
def test_invalid_activation_notes_are_rejected(kind,note):
    control=controls();value=(control if kind=='retrieval' else control.reranking).model_dump()
    value['recorded_data_approval']=note
    with pytest.raises(ValueError):(RetrievalControl if kind=='retrieval' else RerankingControl).model_validate(value)


def test_real_hybrid_requires_explicit_approval_and_still_checks_native_inventory(repository):
    c=controls();unapproved=c.model_copy(update={'recorded_data_approval':None})
    _,receipt=HybridRetrieval(repository.database,unapproved,fixture=False).pool('public_index','camera',[],lambda:pytest.fail('Unapproved search opened inventory'))
    assert receipt['actual_method']=='bm25' and 'not approved' in receipt['fallback_reason']
    def revoked():raise PermissionError('Native access revoked')
    with pytest.raises(PermissionError,match='revoked'):
        HybridRetrieval(repository.database,c,fixture=False).pool('public_index','camera',[],revoked)
    _,receipt=HybridRetrieval(repository.database,c,fixture=False).pool('public_index','camera',[],lambda:[])
    assert receipt['actual_method']=='hybrid' and not receipt['fallback_reason']


def test_real_reranking_approval_never_bypasses_action_reservation():
    c=controls().reranking
    s=RerankingSession(c,deadline=monotonic()+5)
    base=[{'id':'one','text':'Public event photography'}]
    out,receipt=s.run('camera',base,base,pool_count=1,fixture=False)
    assert out is base and receipt['actual_stage']=='fallback'
    assert 'reservation' in receipt['reason']


def test_approval_rejects_fixture_artifacts_or_inactive_modes():
    c=controls()
    for value,cls in [(c.model_dump(),RetrievalControl),(c.reranking.model_dump(),RerankingControl)]:
        value['manifest']['fixture']=True
        with pytest.raises(ValueError):cls.model_validate(value)
