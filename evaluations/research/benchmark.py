"""Private offline benchmark preparation. No app writes, network or model loading."""
import argparse
from contextlib import closing
from datetime import datetime, UTC
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import sqlite3
import tempfile
from time import monotonic
from copy import deepcopy
import os

HERE = Path(__file__).resolve().parent
POOLS = ('internal_directory', 'public_index')
LEGACY_SCOPE = {'service': 'event photography', 'category': 'Marketing & Media', 'area': 'Dubai', 'language': 'en'}
R6_SCOPE = {'service': 'R6 Scholar robot arms', 'category': 'Research Robotics', 'area': 'Abu Dhabi', 'language': 'en'}
INTAKE_SCOPES = {'dubai-photography-intake-v1': LEGACY_SCOPE, 'r6-scholar-intake-v1': R6_SCOPE}
COMMON_REQUEST_FIELDS = ('original_request', 'request_origin', 'location', 'required_services', 'deliverables',
                         'budget_aed', 'must_haves', 'exclusions')
R6_REQUEST_FIELDS = ('product_model', 'delivery_required_by', 'order_quantity', 'delivery_and_commissioning_window')
LEGACY_REQUEST_FIELDS = ('event_type', 'event_date', 'coverage_hours', 'turnaround')


def label_scope(labels):
    declared = labels.get('benchmark_scope', LEGACY_SCOPE)
    if declared != LEGACY_SCOPE and declared != R6_SCOPE:
        raise ValueError('Unknown offline benchmark scope')
    return declared


def require_frozen_scope(labels, index_scope, case):
    expected = label_scope(labels)
    dimensions = (expected['category'], expected['area'], expected['language'])
    if (index_scope.category, index_scope.area, index_scope.language) != dimensions:
        raise ValueError('Frozen index scope does not match the declared offline benchmark')
    if expected == R6_SCOPE and index_scope.purchase != expected['service']:
        raise ValueError('Frozen index purchase must match the R6 Scholar benchmark')
    if (case['category'], case['jurisdiction'], case['language']) != dimensions:
        raise ValueError('Frozen case scope needs explicit benchmark confirmation')


def private_path(value):
    path = Path(value).expanduser().resolve()
    if any((p / '.git').exists() for p in (path, *path.parents)):
        raise ValueError('Private benchmark inputs/reports must stay outside every Git checkout')
    return path


def save(path, data):
    path = private_path(path); path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w', encoding='utf-8') as f:
        f.write(content)
    path.chmod(0o600)
    return path


def replace_saved(path, data):
    if Path(path).is_symlink(): raise ValueError('Do not follow a report symlink')
    path = private_path(path)
    if not path.is_file(): raise ValueError('Create the private report before checkpointing it')
    content = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    fd, name = tempfile.mkstemp(prefix='.saqr-report-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            handle.write(content); handle.flush(); os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def load(path):
    def unique(pairs):
        result = {}
        for key,value in pairs:
            if key in result: raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    def nonfinite(value): raise ValueError('Non-finite JSON number: ' + value)
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=nonfinite)


def readonly(path, *, timeout=.05):
    path = Path(path).expanduser().resolve(strict=True)
    c = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=timeout)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA query_only=ON')
    return c


def backup(source, destination, *, deadline=None):
    end = min(monotonic()+30, deadline) if deadline is not None else monotonic()+30
    if monotonic() >= end: raise TimeoutError('Read-only backup has no remaining allowance')
    destination = private_path(destination)
    if destination.exists(): raise ValueError('Snapshot destination already exists')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.touch(mode=0o600, exist_ok=False)
    try:
        with closing(readonly(source,timeout=min(.05,max(0,end-monotonic())))) as src, closing(sqlite3.connect(destination)) as dst:
            def progress(status, remaining, total):
                if monotonic() >= end: raise TimeoutError('Read-only backup exceeded its original finite allowance (at most 30 seconds)')
            src.backup(dst, pages=256, progress=progress, sleep=.01); dst.execute('PRAGMA journal_mode=DELETE')
    except Exception:
        destination.unlink(missing_ok=True); raise
    return {'snapshot': str(destination), 'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
            'source_opened_readonly': True, 'app_migrated_or_modified': False}


def inventory(database):
    """Owner-authorized local metadata inspection; never a case-reuse permission grant."""
    with closing(readonly(database)) as c:
        c.execute('BEGIN')
        tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        def rows(sql): return [dict(r) for r in c.execute(sql)]
        def count(table): return c.execute('SELECT count(*) FROM ' + table).fetchone()[0] if table in tables else None
        result = {'schema_version': 'supplier-benchmark-inventory-v1', 'inspected_at': datetime.now(UTC).isoformat(),
                  'database': str(Path(database).resolve()), 'metadata_only': True, 'source_opened_readonly': True,
                  'case_reuse_authorized': False, 'network_calls': 0,
                  'counts': {t: count(t) for t in ('cases', 'suppliers', 'evidence', 'directory_records',
                             'index_documents', 'embedding_builds', 'public_passage_vectors', 'directory_passage_vectors')}}
        for table in ('cases', 'suppliers', 'directory_records'):
            result[table + '_classes'] = rows('SELECT data_label,count(*) count FROM ' + table + ' GROUP BY data_label') if table in tables else []
        result['directory_sections'] = rows('SELECT kind,data_label,archived,count(*) count FROM directory_records GROUP BY kind,data_label,archived') if 'directory_records' in tables else []
        result['public_document_classes'] = rows('SELECT fixture,current,count(*) count FROM index_documents GROUP BY fixture,current') if 'index_documents' in tables else []
        suppliers = rows("SELECT id,name,website,case_id,qualification_status FROM suppliers WHERE data_label='user_supplied'") if 'suppliers' in tables else []
        for supplier in suppliers:
            supplier['synthetic_hint'] = bool(re.search(r'\b(synthetic|fixture|demo|UI audit)\b', supplier['name'], re.I) or
                re.search(r'https?://(?:[^/]+\.)?example\.(?:com|org|net)(?:/|$)', supplier['website'] or '', re.I))
            supplier['photography_fit_verified'] = False
        result['recorded_supplier_candidates'] = suppliers
        cases = rows("SELECT id,title,description,category,jurisdiction,language,status FROM cases WHERE data_label='user_supplied'") if 'cases' in tables else []
        result['photography_request_leads'] = [r for r in cases if re.search(r'photo|commenc', r['title'] + ' ' + r['description'], re.I)]
        result['confirmed_pilot_case_count'] = sum(r['category'] == 'Marketing & Media' and r['jurisdiction'] == 'Dubai' and r['language'] == 'en' and r['status'] != 'stopped' for r in result['photography_request_leads'])
        result['recorded_evidence_types'] = rows("SELECT e.claim_type,e.evidence_status,count(*) count FROM evidence e JOIN cases c ON c.id=e.case_id WHERE c.data_label='user_supplied' GROUP BY e.claim_type,e.evidence_status") if {'evidence', 'cases'} <= tables else []
        result['historical_photography_document_leads'] = []
        if {'documents', 'cases'} <= tables:
            for doc in rows("SELECT d.id,d.filename,d.case_id,d.extracted_text,d.extraction_status FROM documents d JOIN cases c ON c.id=d.case_id WHERE c.data_label='user_supplied'"):
                if re.search(r'event photograph|photography|photographer', doc.pop('extracted_text') or '', re.I):
                    doc.update(current_dubai_scope_verified=False, source_date_inferred=False)
                    result['historical_photography_document_leads'].append(doc)
        if 'operating_config_versions' in tables:
            row = c.execute("SELECT config_json FROM operating_config_versions WHERE status='active'").fetchone()
            cfg = json.loads(row[0]) if row else {}
            result['runtime_controls'] = {'retrieval': cfg.get('retrieval', {}).get('mode', 'bm25'),
                'reranking': cfg.get('retrieval', {}).get('reranking', {}).get('mode', 'off'),
                'mailbox_enabled': cfg.get('integrations', {}).get('mailbox', {}).get('enabled'),
                'search_enabled': cfg.get('integrations', {}).get('search', {}).get('enabled'),
                'external_actions': cfg.get('release', {}).get('external_actions')}
        result['limitations'] = ['A user_supplied label is not independent proof of a real supplier.',
            'Synthetic hints exclude nothing automatically and never relabel native records.',
            'Counts are not deduplicated eligible suppliers, permission checks, current evidence or benchmark judgments.',
            'Only the explicitly supplied database was inspected; older backups are history, not additional current data.']
        return result


def check(data):
    scope = INTAKE_SCOPES.get(data.get('schema_version'))
    if scope is None or data.get('scope') != scope:
        raise ValueError('Use the exact scope of a supported benchmark intake template')
    errors = []; gaps = []; registries = {}
    for kind in ('requests', 'suppliers', 'evidence', 'judgments', 'reviewers'):
        if not isinstance(data.get(kind), list) or len(data[kind]) > 10000: raise ValueError('Use bounded ' + kind + ' rows')
        if any(not isinstance(r, dict) for r in data[kind]): raise ValueError('Use object rows for ' + kind)
    for kind, key in (('requests', 'request_id'), ('suppliers', 'supplier_id'), ('evidence', 'evidence_id'), ('reviewers', 'reviewer_id')):
        ids = [r.get(key) for r in data[kind]]
        if any(not isinstance(i, str) or not i.strip() for i in ids) or len(ids) != len(set(ids)):
            errors.append(kind + ': missing or duplicate IDs')
        registries[kind] = {r.get(key): r for r in data[kind] if isinstance(r.get(key), str)}
    families = {}; duplicates = {}; queries = {}; native = {}; grades = set()
    for request in data['requests']:
        key = request.get('request_id')
        if not isinstance(request.get('original_request'),str): errors.append(str(key)+': original request must be text')
        query=request.get('search_query') or request.get('original_request')
        if not isinstance(query,str) or not 1<=len(query)<=2000: errors.append(str(key)+': search query must be 1..2000 characters')
        budget=request.get('budget_aed')
        if budget is not None:
            try:
                if not isinstance(budget,str) or not Decimal(budget).is_finite() or Decimal(budget)<0: raise ValueError()
            except (InvalidOperation,ValueError): errors.append(str(key)+': budget must be a nonnegative exact decimal string or null')
        if request.get('request_origin') not in ('actual', 'reconstructed', 'challenge'): gaps.append(str(key) + ': request origin missing')
        if request.get('split') not in ('dev', 'test'): gaps.append(str(key) + ': dev/test split missing')
        if request.get('query_confirmed') is not True: gaps.append(str(key) + ': exact search query needs confirmation')
        for field in ('family_id', 'near_duplicate_group', 'original_request', 'location', 'must_haves'):
            if not request.get(field): gaps.append(str(key) + ': ' + field + ' missing')
        for field, registry in (('family_id', families), ('near_duplicate_group', duplicates)):
            value = request.get(field)
            if value is not None and not isinstance(value, str): errors.append(field + ': use a string'); continue
            if value in registry and registry[value] != request.get('split'): errors.append(field + ': split leakage')
            if value: registry[value] = request.get('split')
        text = ' '.join(str(request.get('search_query') or request.get('original_request', '')).casefold().split())
        if text in queries and queries[text] != request.get('split'): errors.append('Exact request split leakage')
        queries[text] = request.get('split')
        if request.get('location') != scope['area']:
            issues = errors if scope == R6_SCOPE else gaps
            issues.append(f"{key}: {scope['area']} scope requires confirmation")
    for supplier in data['suppliers']:
        if not supplier.get('supplier_name'): gaps.append(str(supplier.get('supplier_id')) + ': supplier name missing')
        if supplier.get('data_class') != 'recorded': gaps.append(str(supplier.get('supplier_id')) + ': real data class unconfirmed')
    for evidence in data['evidence']:
        key = str(evidence.get('evidence_id'))
        if evidence.get('supplier_id') not in registries['suppliers']: errors.append(key + ': unknown supplier')
        if evidence.get('pool') not in POOLS: gaps.append(key + ': native collection missing')
        ident = evidence.get('native_source_id')
        if not ident: gaps.append(key + ': native source mapping missing')
        elif ident in native and native[ident] != (evidence.get('supplier_id'), evidence.get('pool')): errors.append(key + ': conflicting native source mapping')
        else: native[ident] = (evidence.get('supplier_id'), evidence.get('pool'))
        for field in ('original_reference', 'reuse_basis'):
            if not evidence.get(field): gaps.append(key + ': ' + field + ' missing')
        if not evidence.get('source_observed_at'): gaps.append(key + ': original source date unknown; do not invent it')
        if evidence.get('data_class') != 'recorded': gaps.append(key + ': real source class unconfirmed')
    for judgment in data['judgments']:
        triple = (judgment.get('request_id'), judgment.get('supplier_id'), judgment.get('pool'))
        if triple in grades: errors.append('Duplicate supplier/request/collection judgment')
        grades.add(triple)
        if triple[0] not in registries['requests'] or triple[1] not in registries['suppliers'] or triple[2] not in POOLS:
            errors.append('Judgment references unknown request/supplier/collection')
        value = judgment.get('relevance_0_to_3')
        if value is not None and (type(value) is not int or not 0 <= value <= 3): errors.append('Relevance must be integer 0..3 or null for unknown')
        if value is not None and (judgment.get('reviewer_id') not in registries['reviewers'] or not judgment.get('reason')):
            errors.append('A grade requires an identified human reviewer and reason')
        refs = judgment.get('supporting_evidence_refs', [])
        if any(r not in registries['evidence'] or registries['evidence'][r].get('supplier_id') != triple[1] or registries['evidence'][r].get('pool') != triple[2] for r in refs):
            errors.append('Judgment supporting evidence is absent or belongs to another supplier/collection')
        if value is not None and not refs: gaps.append('Graded judgment lacks supporting source references')
    for name, count, target in (('starter requests', len(data['requests']), 5), ('starter suppliers', len(data['suppliers']), 15)):
        if count < target: gaps.append(f'{name}: have {count}, need at least {target}')
    if not data.get('reuse_basis'): gaps.append('Dataset reuse basis missing')
    if not data['evidence']: gaps.append('No saved supplier evidence supplied')
    if not data['reviewers']: gaps.append('No human reviewers identified')
    if not data['judgments']: gaps.append('No independent judgments supplied')
    for field in ('intended_host','expected_collection_size','expected_concurrency','acceptable_wait_ms','review_budget_hours','private_access_scope'):
        if data.get('environment',{}).get(field) is None: gaps.append('Operating expectation missing: '+field)
    return {'schema_version': 'supplier-benchmark-preflight-v1', 'errors': sorted(set(errors)),
            'gaps': sorted(set(gaps)), 'counts': {k: len(data[k]) for k in ('requests', 'suppliers', 'evidence', 'judgments', 'reviewers')},
            'dev_families': sum(v == 'dev' for v in families.values()), 'test_families': sum(v == 'test' for v in families.values()),
            'template_structurally_valid': not errors, 'independent_labels_verified': False,
            'native_permissions_verified': False, 'promoted': False}


def labels(data):
    status = check(data)
    if status['errors']: raise ValueError('; '.join(status['errors']))
    is_r6 = data['scope'] == R6_SCOPE
    request_fields = R6_REQUEST_FIELDS if is_r6 else LEGACY_REQUEST_FIELDS
    sources = {e['native_source_id']: {'supplier_id': e['supplier_id'], 'pool': e['pool']} for e in data['evidence'] if e.get('native_source_id')}
    queries = []
    for request in data['requests']:
        context = {k: request.get(k) for k in (*COMMON_REQUEST_FIELDS, *request_fields)}
        query = {'id': request['request_id'], 'text': request.get('search_query') or request.get('original_request', ''),
                 'request_context': context, 'query_confirmed': request.get('query_confirmed') is True,
                 'family_id': request.get('family_id', ''), 'near_duplicate_group': request.get('near_duplicate_group', ''),
                 'split': request.get('split'), 'judgments': {p: {} for p in POOLS}, 'evidence': []}
        for grade in data['judgments']:
            if grade['request_id'] != request['request_id'] or grade.get('relevance_0_to_3') is None: continue
            query['judgments'][grade['pool']][grade['supplier_id']] = grade['relevance_0_to_3']
            for evidence in grade.get('condition_evidence', []):
                original = next((e for e in data['evidence'] if e['evidence_id'] == evidence.get('evidence_id')), None)
                if not original or original.get('supplier_id') != grade['supplier_id'] or original.get('pool') != grade['pool'] or not original.get('native_source_id'):
                    raise ValueError('Condition evidence requires its exact supplier/native collection mapping')
                if not evidence.get('exact_excerpt') or not evidence.get('condition_key'): raise ValueError('Condition evidence needs exact excerpt and condition key')
                query['evidence'].append({'source_id': original['native_source_id'], 'passage': evidence['exact_excerpt'],
                                          'condition': evidence['condition_key'], 'critical': bool(evidence.get('critical', False))})
        queries.append(query)
    return {'schema_version': 'native-reranking-v1', 'reuse_basis': data.get('reuse_basis') or '',
            'primary_base': 'hybrid', 'split': 'dev', 'sources': sources, 'queries': queries,
            **({'benchmark_scope': deepcopy(R6_SCOPE)} if is_r6 else {}),
            'label_provenance': {'independent': False, 'blinded': False, 'reviewer': '', 'synthetic': False,
                                 'notice': 'Custodian must verify and record provenance; compilation grants no authority.'}}


def review_pack(snapshot, label_data, actor, case_id, seed):
    """Original native rights precede every source read; no fixture import or models."""
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from saqr.storage.directory import InternalDirectory
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.storage.supplier_index import SupplierIndex
    from saqr.storage.vector_index import source_id
    from reranking import FrozenWork, validate
    if 'benchmark_scope' in label_data:
        validate(label_data)
    if len(label_data.get('queries', [])) > 200: raise ValueError('Use at most 200 review requests')
    with tempfile.TemporaryDirectory(prefix='saqr-benchmark-review-') as folder:
        target = Path(folder) / 'frozen.db'; backup(snapshot, target)
        db = Database(target); repo = CaseRepository(db); case = repo.require_case(case_id); directory = InternalDirectory(db, actor)
        guard = FrozenWork(db, actor, case_id); guard.guard()
        if case['status'] == 'stopped': raise PermissionError('Use an active permitted review case')
        _, scope = SupplierIndex(db).configuration()
        require_frozen_scope(label_data, scope, case)
        fixture = case['data_label'] == 'development_fixture'
        inventory = {'internal_directory': directory.research_inventory(case_id=case_id, fixture=fixture, category=scope.category, area=scope.area),
                     'public_index': SupplierIndexAdapter(db, fixture=fixture).inventory()}
        rng = random.Random(seed); packs = []; key = {}
        for q in label_data['queries']:
            for pool in POOLS:
                grouped = {}
                for source in inventory[pool]:
                    native = source_id(source); mapping = label_data['sources'].get(native)
                    if not mapping or mapping['pool'] != pool: raise ValueError('Every native eligible source needs its original supplier/pool mapping')
                    grouped.setdefault(mapping['supplier_id'], []).append(source)
                order = list(grouped); rng.shuffle(order)
                for supplier in order:
                    ident = 'review-' + str(len(key) + 1).zfill(6)
                    key[ident] = {'request_id': q['id'], 'request_hash': hashlib.sha256(q['text'].encode()).hexdigest(),
                        'context_hash': hashlib.sha256(json.dumps(q.get('request_context'), sort_keys=True).encode()).hexdigest(),
                        'supplier_id': supplier, 'pool': pool,
                        'source_hashes': {source_id(s): hashlib.sha256(s['text'].encode()).hexdigest() for s in grouped[supplier]}}
                    packs.append({'review_id': ident, 'request': q['text'], 'buying_need': deepcopy(q.get('request_context')), 'pool': pool,
                        'sources': [{'native_source_id': source_id(s), **{k: s.get(k) for k in ('text', 'url', 'locator', 'source_observed_at', 'observed_at', 'valid_until')}} for s in grouped[supplier]],
                        'relevance_0_to_3': None, 'condition_evidence': [], 'reviewer_id': '', 'reviewed_at': '', 'reason': ''})
        guard.guard(candidates=inventory['internal_directory'])
        return {'schema_version': 'blinded-supplier-review-v1', 'seed': seed, 'items': packs,
                'method_scores_and_ranks_hidden': True, 'human_review_completed': False}, key


def apply_reviews(pack, key, draft):
    """Keep original ratings in the pack; conflicting ratings require adjudication."""
    if pack.get('schema_version') != 'blinded-supplier-review-v1': raise ValueError('Use the blinded review pack')
    result = deepcopy(draft); queries = {q['id']: q for q in result['queries']}; seen = set()
    for item in pack['items']:
        ident = item['review_id']
        if ident in seen or ident not in key: raise ValueError('Unknown/duplicate review item')
        seen.add(ident); binding = key[ident]; q = queries.get(binding['request_id'])
        if not q or hashlib.sha256(item['request'].encode()).hexdigest() != binding['request_hash'] or item['request'] != q['text'] or item['pool'] != binding['pool']:
            raise ValueError('Review request/collection binding changed')
        if item.get('buying_need') != q.get('request_context') or hashlib.sha256(json.dumps(item.get('buying_need'), sort_keys=True).encode()).hexdigest() != binding['context_hash']:
            raise ValueError('Review buying-need conditions changed')
        sources = {s['native_source_id']: s['text'] for s in item['sources']}
        if {s: hashlib.sha256(t.encode()).hexdigest() for s, t in sources.items()} != binding['source_hashes']:
            raise ValueError('Review source evidence changed')
        grade = item.get('relevance_0_to_3')
        if grade is None: continue
        if type(grade) is not int or not 0 <= grade <= 3 or not item.get('reviewer_id') or not item.get('reason') or not item.get('reviewed_at'):
            raise ValueError('Grade requires integer 0..3, human reviewer, date and reason')
        old = q['judgments'][binding['pool']].get(binding['supplier_id'])
        if old is not None and old != grade: raise ValueError('Conflicting human ratings require explicit adjudication; retain both originals')
        q['judgments'][binding['pool']][binding['supplier_id']] = grade
        for e in item.get('condition_evidence', []):
            if not e.get('condition') or not e.get('passage') or e['source_id'] not in sources or e['passage'] not in sources[e['source_id']]:
                raise ValueError('Condition label must cite an exact original source passage')
            if e not in q['evidence']: q['evidence'].append(deepcopy(e))
    if seen != set(key): raise ValueError('Review pack is incomplete; retain all unjudged items as null')
    result['label_provenance']['notice'] = 'Human provenance/custody still requires independent verification; original packs retain ratings and reasons.'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__); commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('init'); p.add_argument('--workspace', required=True)
    p.add_argument('--study', choices=('r6-scholar', 'dubai-photography'), default='r6-scholar')
    p = commands.add_parser('check'); p.add_argument('--intake', required=True); p.add_argument('--output', required=True)
    p = commands.add_parser('labels'); p.add_argument('--intake', required=True); p.add_argument('--output', required=True)
    p = commands.add_parser('inventory'); p.add_argument('--database', required=True); p.add_argument('--output', required=True)
    p = commands.add_parser('snapshot'); p.add_argument('--database', required=True); p.add_argument('--output', required=True)
    p = commands.add_parser('apply-reviews'); p.add_argument('--reviews', required=True); p.add_argument('--key', required=True)
    p.add_argument('--labels', required=True); p.add_argument('--output', required=True)
    p = commands.add_parser('reviews'); p.add_argument('--snapshot', required=True); p.add_argument('--labels', required=True)
    p.add_argument('--actor', required=True); p.add_argument('--case-id', required=True); p.add_argument('--seed', type=int, default=41); p.add_argument('--workspace', required=True)
    args = parser.parse_args()
    if args.command == 'init':
        dest = private_path(args.workspace)
        if dest.exists(): raise ValueError('Use a new private workspace; existing files are never overwritten')
        dest.mkdir(parents=True, mode=0o700)
        templates = HERE / 'benchmark-templates'
        if args.study == 'r6-scholar':
            templates /= 'r6-scholar'
        for name in ('intake.json', 'protocol.json', 'field-guide.json'):
            shutil.copyfile(templates / name, dest / name); (dest / name).chmod(0o600)
        print(json.dumps({'workspace': str(dest), 'state': 'empty templates; no imported data'})); return
    if args.command == 'check': report = check(load(args.intake))
    elif args.command == 'labels': report = labels(load(args.intake))
    elif args.command == 'inventory': report = inventory(args.database)
    elif args.command == 'apply-reviews': report = apply_reviews(load(args.reviews), load(args.key), load(args.labels))
    elif args.command == 'snapshot':
        report = backup(args.database, args.output); print(json.dumps(report)); return
    elif args.command == 'reviews':
        dest = private_path(args.workspace)
        if dest.exists(): raise ValueError('Use a new private review workspace')
        dest.mkdir(parents=True, mode=0o700)
        pack, key = review_pack(args.snapshot, load(args.labels), args.actor, args.case_id, args.seed)
        save(dest / 'review-pack.json', pack); save(dest / 'custodian-key.json', key)
        print(json.dumps({'workspace': str(dest), 'review_items': len(pack['items'])})); return
    target = save(args.output, report)
    print(json.dumps({'output': str(target), 'promoted': False}))


if __name__ == '__main__': main()
