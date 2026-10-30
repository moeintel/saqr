"""Historical attribution needs recorded evidence, never inferred missing context."""
import json
from pathlib import Path
import shutil

import pytest

from conftest import create_case
from saqr.storage.database import Database, json_text
from saqr.storage.model_usage import usage_view
from saqr.storage.repository import CaseRepository

MIGRATIONS = Path(__file__).parents[2] / 'backend/migrations'
OLD_TIME = '2000-01-01T00:00:00+00:00'


@pytest.fixture
def history(tmp_path):
    old = tmp_path / 'migrations'
    old.mkdir()
    for path in MIGRATIONS.glob('*.sql'):
        if path.name < '017':
            shutil.copyfile(path, old / path.name)
    db = Database(tmp_path / 'history.db', migrations_path=old)
    db.migrate()
    repo = CaseRepository(db)
    return db, repo, create_case(repo)


def call(db, case, key='call', **changes):
    row = dict(id=key, case_id=case, provider='offline-fixture', model_id='fixture',
               model_version=None, prompt_version='agent-conversation-v2', status='succeeded',
               latency_ms=321, input_units=120, output_units=45, cost=None, created_at=OLD_TIME,
               dispatch_state='legacy', usage_state='reported', origin='legacy')
    row.update(changes)
    db.execute(f"INSERT INTO model_calls ({','.join(row)}) VALUES ({','.join('?' for _ in row)})", tuple(row.values()))
    return {field: row[field] for field in ('provider', 'model_id', 'model_version', 'prompt_version',
                                           'latency_ms', 'input_units', 'output_units', 'cost')}


def source(db, case, metadata, *, key='source', agent='brief', kind='conversation'):
    encoded = metadata if isinstance(metadata, str) else json_text(metadata)
    if kind == 'conversation':
        db.execute('''INSERT INTO agent_conversations
          (id,case_id,agent,request_key,message,model_json,context_fingerprint,status,created_at)
          VALUES (?,?,?,?,'private message',?,'saved','succeeded',?)''',
          (key, case, agent, key, encoded, OLD_TIME))
    elif kind == 'analysis':
        db.execute('''INSERT INTO documents
          (id,case_id,filename,media_type,storage_path,sha256,extracted_text,extraction_status,created_at)
          VALUES (?,?,'offline.txt','text/plain','offline','hash','private document','complete',?)''',
          (key, case, OLD_TIME))
        db.execute('''INSERT INTO agent_analyses
          (id,case_id,agent,document_id,request_key,context_fingerprint,body_json,model_json,status,created_at)
          VALUES (?,?,?,?,?,'saved','{}',?,'recorded',?)''',
          (key, case, agent, key, key, encoded, OLD_TIME))
    else:
        db.execute('''INSERT INTO generation_drafts
          (id,case_id,surface,request_key,context_fingerprint,requirement_version,input_text,status,model_json,created_at,updated_at)
          VALUES (?,?,'brief',?,'saved',1,'private input','applied',?,?,?)''',
          (key, case, key, encoded, OLD_TIME, OLD_TIME))


def original_fields(after, before):
    """The additive accounting migration must not alter a single old value."""
    added = set(after)-set(before)
    assert added == {'accounting_version','request_fingerprint','provider_request_id',
                     'provider_response_id','http_status','provider_outcome','usage_receipt_sha256',
                     'execution_owner_id','interrupted_at','role_contract_version','capability'}
    assert after['accounting_version']==1
    assert after['role_contract_version']==1
    assert all(after[key] is None for key in added-{'accounting_version','role_contract_version'})
    return {key:after[key] for key in before}


def upgrade(db):
    upgraded = Database(db.path)
    upgraded.migrate()
    return CaseRepository(upgraded)


@pytest.mark.parametrize(('kind', 'agent', 'prompt'), [
    ('conversation', 'qualification', 'agent-conversation-v2'),
    ('analysis', 'comparison', 'commercial-review-v2'),
    ('draft', 'brief', 'sourcing-narrative-v1'),
])
def test_unique_saved_metadata_recovers_only_agent_and_records_its_basis(history, kind, agent, prompt):
    db, _, case = history
    metadata = call(db, case, prompt_version=prompt)
    if kind == 'draft':
        metadata.pop('prompt_version')  # Historical drafts omitted this one field.
    source(db, case, metadata, agent=agent, kind=kind)
    before = db.fetch_one("SELECT * FROM model_calls WHERE id='call'")
    repo = upgrade(db)
    after = repo.database.fetch_one("SELECT * FROM model_calls WHERE id='call'")
    assert original_fields(after,before) == {**before, 'agent': agent}
    audit = repo.database.fetch_one("SELECT * FROM audit_log WHERE event_type='usage_agent_recovered'")
    evidence = json.loads(audit['detail_json'])
    assert evidence['previous_agent'] is None and evidence['agent'] == agent
    assert evidence['basis'] == 'saved_record_metadata' and evidence['source_id'] == 'source'
    view = usage_view(repo, days=0)
    assert view['selected']['agent_attribution'] == 'saved_record_metadata'
    assert 'private' not in json.dumps(view) and 'source_id' not in json.dumps(view)
    repo.database.migrate()
    assert repo.database.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='usage_agent_recovered'")['n'] == 1
    assert repo.database.fetch_one('SELECT COUNT(*) n FROM model_calls')['n'] == 1


@pytest.mark.parametrize('ambiguity', ['two_sources', 'conflicting_roles', 'two_calls', 'already_labelled_duplicate'])
def test_metadata_matches_must_be_unique_in_both_directions(history, ambiguity):
    db, _, case = history
    metadata = call(db, case)
    source(db, case, metadata)
    if ambiguity in {'two_sources', 'conflicting_roles'}:
        source(db, case, metadata, key='second', agent='outreach' if ambiguity == 'conflicting_roles' else 'brief')
    else:
        call(db, case, 'second', agent='outreach' if ambiguity == 'already_labelled_duplicate' else None)
    repo = upgrade(db)
    assert repo.database.fetch_one("SELECT agent FROM model_calls WHERE id='call'")['agent'] is None
    assert repo.database.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='usage_agent_recovered'")['n'] == 0


@pytest.mark.parametrize('problem', ['absent_field', 'different_model', 'different_usage', 'unknown_usage',
                                      'boolean_usage', 'invalid_json', 'wrong_case', 'failed_source'])
def test_missing_conflicting_or_invalid_evidence_stays_unattributed(history, problem):
    db, repo, case = history
    metadata = call(db, case)
    if problem == 'absent_field':
        metadata.pop('model_version')
    elif problem == 'different_model':
        metadata['model_id'] = 'other'
    elif problem == 'different_usage':
        metadata['output_units'] += 1
    elif problem == 'unknown_usage':
        metadata['input_units'] = metadata['output_units'] = None
        db.execute("UPDATE model_calls SET input_units=NULL,output_units=NULL,usage_state='unknown'")
    elif problem == 'boolean_usage':
        metadata['input_units'] = True
        db.execute('UPDATE model_calls SET input_units=1')
    elif problem == 'invalid_json':
        metadata = '{'
    source(db, create_case(repo, title='Other case') if problem == 'wrong_case' else case, metadata)
    if problem == 'failed_source':
        db.execute("UPDATE agent_conversations SET status='failed'")
    before = db.fetch_one("SELECT * FROM model_calls WHERE id='call'")
    repo = upgrade(db)
    assert original_fields(repo.database.fetch_one("SELECT * FROM model_calls WHERE id='call'"),before) == before
    view = usage_view(repo, agent='not_recorded', days=0)
    assert view['totals']['calls'] == 1 and view['selected']['agent_attribution'] is None


@pytest.mark.parametrize('prompt', ['sourcing-intake-v1', 'sourcing-intake-v2'])
def test_verified_intake_role_does_not_fill_unknown_tokens_or_missing_case_context(history, prompt):
    db, _, _ = history
    call(db, None, prompt_version=prompt, status='failed', input_units=None, output_units=None, usage_state='unknown')
    before = db.fetch_one("SELECT * FROM model_calls WHERE id='call'")
    repo = upgrade(db)
    assert original_fields(repo.database.fetch_one("SELECT * FROM model_calls WHERE id='call'"),before) == {**before, 'agent': 'brief'}
    view = usage_view(repo, days=0)
    assert view['totals']['unknown'] == view['totals']['failed'] == 1
    assert view['totals']['input_reports'] == view['totals']['output_reports'] == 0
    assert view['selected']['input_units'] is None and view['selected']['output_units'] is None
    assert view['selected']['agent_attribution'] == 'verified_intake_workflow'
    assert all(view['selected'][field] is None for field in ('case_id', 'category', 'requirement_version', 'retry_of', 'task'))


@pytest.mark.parametrize('changes', [
    {'prompt_version': 'sourcing-intake-v3'}, {'created_at': '2999-01-01T00:00:00Z'},
    {'origin': 'case_assistance'}, {'dispatch_state': 'attempted'},
    {'agent': 'outreach'}, {'task': 'unrelated'}, {'operation_key': 'new-operation'},
])
def test_recovery_never_broadens_to_unverified_or_new_calls(history, changes):
    db, _, _ = history
    call(db, None, prompt_version='sourcing-intake-v1', **{k:v for k,v in changes.items() if k != 'prompt_version'})
    if 'prompt_version' in changes:
        db.execute('UPDATE model_calls SET prompt_version=?', (changes['prompt_version'],))
    before = db.fetch_one("SELECT * FROM model_calls WHERE id='call'")
    repo = upgrade(db)
    assert original_fields(repo.database.fetch_one("SELECT * FROM model_calls WHERE id='call'"),before) == before


@pytest.mark.parametrize('explicit_prompt', [False, True])
def test_brief_draft_cannot_identify_an_unverified_narrative_workflow(history, explicit_prompt):
    db, _, case = history
    metadata = call(db, case, prompt_version='unverified-narrative')
    if not explicit_prompt:
        metadata.pop('prompt_version')
    source(db, case, metadata, kind='draft')
    repo = upgrade(db)
    assert repo.database.fetch_one("SELECT agent FROM model_calls WHERE id='call'")['agent'] is None


def test_intake_recovery_does_not_assign_a_case_or_use_current_case_state(history):
    db, _, case = history
    call(db, case, prompt_version='sourcing-intake-v1')
    repo = upgrade(db)
    assert repo.database.fetch_one("SELECT agent FROM model_calls WHERE id='call'")['agent'] is None
