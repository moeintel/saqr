"""Isolated desktop verification server. Never reads the user's case database."""
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
import argparse
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.service import ReplayModelService


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--empty", action="store_true")
    args.add_argument("--port", type=int, default=4318)
    options = args.parse_args()
    root = Path(__file__).resolve().parents[3]
    with TemporaryDirectory(prefix="saqr-ui-repairs-") as temp:
        directory = Path(temp)
        app = create_app(database_path=directory/"fixture.db", document_path=directory/"documents",
            mailbox_path=directory/"mailbox", web_path=root/"web/src",
            auth_settings=AuthSettings(environment="development",mode="development"),
            search_adapter=ReplaySearchAdapter([]), model_service=ReplayModelService({
                "brief":{"text":"Fixture brief: 100 people, dinner, AV and stage. Delivery date requires confirmation.","source_ids":[]},
                "research_plan":{"action":"clarify","rationale":"Please confirm the event venue.","plan":["Event delivery"],"gaps":["Venue confirmation required"]},
            }))
        if not options.empty:
            repo = app.state.repository
            case = repo.create_case(title="Audit fixture · event suppliers",description="Find an events company for 100 people with dinner, AV and a stage.",
                category="event services",jurisdiction="Abu Dhabi, UAE",language="en",data_label="user_supplied",
                mandate={"allowed_actions":["draft_rfq"],"allowed_recipients":[],"max_follow_ups":0,"max_negotiation_rounds":0,"purchase_authority":False},
                completion={"minimum_comparable_quotes":1},requirements=[
                    {"key":"lead_time_days","label":"Maximum delivery time","value":10,"operator":"lte","mandatory":True,"unit":"days"}],
                unresolved=["What is the delivery date?"])
            supplier = repo.add_supplier(case,name="Fixture Events",website="https://fixture.example")
            repo.add_evidence(case,dict(supplier_id=supplier,claim_key="lead_time_days",claim_type="capability",value=5,evidence_status="supported",
                source_label="Synthetic supplier statement",passage="Fixture supplier states a five-day lead time."))
            app.state.flow.qualify_case(case)
            app.state.flow.research.start(case,dict(goal="Find companies for 100 people with dinner, AV and a stage",location="Abu Dhabi",depth="quick",
                request_key="fixture-research",max_requests=12,minutes=15))
            print(f"Fixture case: {case}",flush=True)
        uvicorn.run(app,host="127.0.0.1",port=options.port,log_level="warning")
