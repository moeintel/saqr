-- Reconstruct historical agent labels only. Tokens and other missing context stay untouched.
-- Successful sources must carry the same complete response metadata as the call ledger.
CREATE TEMP TABLE usage_agent_sources AS
 SELECT 'agent_conversations' source_table,id source_id,case_id,agent,model_json metadata
 FROM agent_conversations WHERE status='succeeded' AND json_valid(model_json)
 UNION ALL
 SELECT 'agent_analyses',id,case_id,agent,model_json
 FROM agent_analyses WHERE status IN ('proposed','recorded') AND json_valid(model_json)
 UNION ALL
 SELECT 'generation_drafts',id,case_id,'brief',model_json
 FROM generation_drafts WHERE surface='brief' AND status IN ('proposed','applied') AND json_valid(model_json);

-- Match against every call, including already-labelled calls, to reject duplicate identities.
-- No timestamp proximity, case phase, current category or token-size heuristics are used.
CREATE TEMP TABLE usage_agent_matches AS
 SELECT m.id model_call_id,s.source_table,s.source_id,s.agent
 FROM model_calls m JOIN usage_agent_sources s ON m.case_id=s.case_id
 WHERE s.agent IN ('brief','research','qualification','outreach','comparison')
 AND m.status='succeeded'
 AND json_type(s.metadata,'$.provider')='text' AND json_extract(s.metadata,'$.provider')!=''
 AND json_type(s.metadata,'$.model_id')='text' AND json_extract(s.metadata,'$.model_id')!=''
 AND json_type(s.metadata,'$.model_version') IS NOT NULL
 AND json_type(s.metadata,'$.cost') IS NOT NULL
 AND json_type(s.metadata,'$.latency_ms')='integer' AND json_extract(s.metadata,'$.latency_ms')>=0
 AND json_type(s.metadata,'$.input_units')='integer' AND json_extract(s.metadata,'$.input_units')>=0
 AND json_type(s.metadata,'$.output_units')='integer' AND json_extract(s.metadata,'$.output_units')>=0
 AND m.provider IS json_extract(s.metadata,'$.provider')
 AND m.model_id IS json_extract(s.metadata,'$.model_id')
 AND m.model_version IS json_extract(s.metadata,'$.model_version')
 AND m.latency_ms IS json_extract(s.metadata,'$.latency_ms')
 AND m.input_units IS json_extract(s.metadata,'$.input_units')
 AND m.output_units IS json_extract(s.metadata,'$.output_units')
 AND m.cost IS json_extract(s.metadata,'$.cost')
 AND (
   (s.source_table!='generation_drafts' AND json_type(s.metadata,'$.prompt_version')='text'
       AND m.prompt_version=json_extract(s.metadata,'$.prompt_version'))
   OR (s.source_table='generation_drafts' AND m.prompt_version IN ('sourcing-narrative-v1','sourcing-narrative-v2-bounded')
       AND (json_type(s.metadata,'$.prompt_version') IS NULL OR m.prompt_version=json_extract(s.metadata,'$.prompt_version')))
 );

CREATE TEMP TABLE usage_agent_recovery AS
 SELECT x.*,'saved_record_metadata' basis
 FROM usage_agent_matches x JOIN model_calls m ON m.id=x.model_call_id
 WHERE m.agent IS NULL AND m.origin='legacy' AND m.dispatch_state='legacy'
 AND m.operation_key IS NULL AND m.retry_of IS NULL AND m.legacy_research_action_id IS NULL
 AND julianday(m.created_at)<=(SELECT julianday(applied_at) FROM schema_migrations WHERE version='016_model_usage')
 AND (SELECT COUNT(*) FROM usage_agent_matches other WHERE other.model_call_id=x.model_call_id)=1
 AND (SELECT COUNT(*) FROM usage_agent_matches other WHERE other.source_table=x.source_table AND other.source_id=x.source_id)=1;

-- These exact historical prompt versions were defined only by the pre-case intake task.
-- This proves the workflow role, not a case, owner, category, retry or missing token count.
INSERT INTO usage_agent_recovery
 SELECT m.id,'historical_workflow',m.prompt_version,'brief','verified_intake_workflow'
 FROM model_calls m
 WHERE m.agent IS NULL AND m.task IS NULL AND m.case_id IS NULL
 AND m.origin='legacy' AND m.dispatch_state='legacy' AND m.status IN ('succeeded','failed')
 AND m.operation_key IS NULL AND m.retry_of IS NULL AND m.legacy_research_action_id IS NULL
 AND m.prompt_version IN ('sourcing-intake-v1','sourcing-intake-v2')
 AND julianday(m.created_at)<=(SELECT julianday(applied_at) FROM schema_migrations WHERE version='016_model_usage')
 AND NOT EXISTS (SELECT 1 FROM usage_agent_matches x WHERE x.model_call_id=m.id);

-- Durable provenance uses the existing audit log. Source prose and response bodies are not copied.
INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at)
 SELECT 'usage_attribution_'||r.model_call_id,m.case_id,'system','usage_agent_recovered',
 json_object('model_call_id',r.model_call_id,'previous_agent',NULL,'agent',r.agent,
             'basis',r.basis,'source_table',r.source_table,'source_id',r.source_id),
 strftime('%Y-%m-%dT%H:%M:%S+00:00','now')
 FROM usage_agent_recovery r JOIN model_calls m ON m.id=r.model_call_id;

UPDATE model_calls SET agent=(SELECT r.agent FROM usage_agent_recovery r WHERE r.model_call_id=model_calls.id)
 WHERE id IN (SELECT model_call_id FROM usage_agent_recovery) AND agent IS NULL;

DROP TABLE usage_agent_recovery;
DROP TABLE usage_agent_matches;
DROP TABLE usage_agent_sources;
