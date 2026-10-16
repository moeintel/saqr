ALTER TABLE model_calls ADD COLUMN agent TEXT;
ALTER TABLE model_calls ADD COLUMN task TEXT;
ALTER TABLE model_calls ADD COLUMN category TEXT;
ALTER TABLE model_calls ADD COLUMN requirement_version INTEGER;
ALTER TABLE model_calls ADD COLUMN origin TEXT NOT NULL DEFAULT 'legacy';
ALTER TABLE model_calls ADD COLUMN scope_key TEXT NOT NULL DEFAULT '';
ALTER TABLE model_calls ADD COLUMN operation_key TEXT;
ALTER TABLE model_calls ADD COLUMN requested_by TEXT;
ALTER TABLE model_calls ADD COLUMN retry_of TEXT REFERENCES model_calls(id);
ALTER TABLE model_calls ADD COLUMN started_at TEXT;
ALTER TABLE model_calls ADD COLUMN finished_at TEXT;
ALTER TABLE model_calls ADD COLUMN timeout_seconds INTEGER;
ALTER TABLE model_calls ADD COLUMN dispatch_state TEXT NOT NULL DEFAULT 'legacy';
ALTER TABLE model_calls ADD COLUMN usage_state TEXT NOT NULL DEFAULT 'unknown';
ALTER TABLE model_calls ADD COLUMN finish_reason TEXT;
ALTER TABLE model_calls ADD COLUMN reasoning_units INTEGER;
ALTER TABLE model_calls ADD COLUMN cached_input_units INTEGER;
ALTER TABLE model_calls ADD COLUMN provider_total_units INTEGER;
ALTER TABLE model_calls ADD COLUMN usage_flags_json TEXT NOT NULL DEFAULT '[]';
ALTER TABLE model_calls ADD COLUMN legacy_research_action_id TEXT;
ALTER TABLE research_actions ADD COLUMN model_call_id TEXT REFERENCES model_calls(id);

UPDATE model_calls SET started_at=created_at, finished_at=created_at,
    dispatch_state=CASE
      WHEN provider='development_replay' THEN 'local'
      WHEN provider IN ('deterministic_table_extraction','UnavailableModelService') THEN 'not_sent'
      ELSE 'legacy' END,
    usage_state=CASE
      WHEN typeof(input_units)='integer' AND input_units>=0 AND typeof(output_units)='integer' AND output_units>=0 THEN 'reported'
      WHEN (typeof(input_units)='integer' AND input_units>=0) OR (typeof(output_units)='integer' AND output_units>=0) THEN 'partial'
      ELSE 'unknown' END;

UPDATE model_calls SET input_units=NULL WHERE typeof(input_units)!='integer' OR input_units<0;
UPDATE model_calls SET output_units=NULL WHERE typeof(output_units)!='integer' OR output_units<0;

INSERT INTO model_calls
 (id,case_id,provider,model_id,model_version,prompt_version,status,latency_ms,input_units,output_units,cost,created_at,budget_reservation_id,
  agent,task,origin,scope_key,operation_key,started_at,finished_at,dispatch_state,usage_state,legacy_research_action_id)
 SELECT 'usage_'||a.id,a.case_id,
  COALESCE(json_extract(a.result_json,'$.model.provider'),'not_recorded'),
  COALESCE(json_extract(a.result_json,'$.model.model_id'),'Not recorded'),
  json_extract(a.result_json,'$.model.model_version'),
  COALESCE(json_extract(a.input_json,'$.prompt_version'),'Not recorded'),a.status,
  json_extract(a.result_json,'$.model.latency_ms'),
  CASE WHEN json_type(a.result_json,'$.model.input_units')='integer' AND json_extract(a.result_json,'$.model.input_units')>=0 THEN json_extract(a.result_json,'$.model.input_units') END,
  CASE WHEN json_type(a.result_json,'$.model.output_units')='integer' AND json_extract(a.result_json,'$.model.output_units')>=0 THEN json_extract(a.result_json,'$.model.output_units') END,
  json_extract(a.result_json,'$.model.cost'),a.started_at,a.budget_reservation_id,
  'research',CASE json_extract(a.input_json,'$.action') WHEN 'review' THEN 'research_review' WHEN 'intake' THEN 'research_intake' ELSE 'research_plan' END,
  'market_research',a.case_id,a.id,a.started_at,a.finished_at,
  CASE WHEN json_extract(a.result_json,'$.model.provider')='development_replay' THEN 'local' ELSE 'legacy' END,
  CASE
   WHEN json_type(a.result_json,'$.model.input_units')='integer' AND json_extract(a.result_json,'$.model.input_units')>=0
    AND json_type(a.result_json,'$.model.output_units')='integer' AND json_extract(a.result_json,'$.model.output_units')>=0 THEN 'reported'
   WHEN (json_type(a.result_json,'$.model.input_units')='integer' AND json_extract(a.result_json,'$.model.input_units')>=0)
     OR (json_type(a.result_json,'$.model.output_units')='integer' AND json_extract(a.result_json,'$.model.output_units')>=0) THEN 'partial'
   ELSE 'unknown' END,a.id
 FROM research_actions a WHERE a.kind='model';

UPDATE research_actions SET model_call_id='usage_'||id WHERE kind='model';
CREATE UNIQUE INDEX model_usage_operation ON model_calls(origin,scope_key,operation_key) WHERE operation_key IS NOT NULL;
CREATE UNIQUE INDEX model_usage_legacy_research ON model_calls(legacy_research_action_id) WHERE legacy_research_action_id IS NOT NULL;
CREATE INDEX model_usage_case_time ON model_calls(case_id,created_at,id);
CREATE INDEX model_usage_owner_time ON model_calls(requested_by,created_at,id);
