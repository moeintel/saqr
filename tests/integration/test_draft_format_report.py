"""Correction diagnostics reveal no private native binding."""
from test_draft_format_correction import format_flow,hybrid

def test_report_exposes_only_bounded_format_state_and_does_not_grant_handover(hybrid,repository,monkeypatch):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch);v=flow.drive(case)
 assert v['report']['draft_format_correction']=={'status':'validated','maximum':1,'count':1,'message':'Format validation does not establish factual support; complete current evidence review is required.'}
 assert v['report']['status']=='Partial' and not v['report']['recommendation']['handover_available']
 assert not v['report']['recommendation']['qualification_package']
