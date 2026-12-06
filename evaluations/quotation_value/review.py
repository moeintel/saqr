"""Draft-only local review packets. No provider, network, parser or runtime store."""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
from random import SystemRandom
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
DRAFT = 'DRAFT_NOT_APPROVED_OR_FROZEN'
ARMS = ('ai', 'fallback')
STATUSES = ('completed', 'failed', 'unsupported', 'unstarted')
FACT_OUTCOMES = ('supported', 'missing', 'contradicted', 'unclear', 'unmeasurable')
QUESTION_OUTCOMES = ('met', 'not_met', 'unclear', 'unmeasurable')
NOTICE = ('Arm labels are withheld; writing style or embedded native metadata may reveal treatment. '
          'Names, declarations and complete forms do not certify human independence, blinding, '
          'source completeness or semantic correctness. No execution authority or quality pass.')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{name} must be nonempty text')


def _hash(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def _keys(value, required, name):
    if not isinstance(value, dict) or set(value) != set(required):
        raise ValueError(f'{name} has missing or unknown fields')


def _ids(items, name):
    if not isinstance(items, list):
        raise ValueError(f'{name} must be a list')
    result = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f'{name} contains a non-object')
        _text(item.get('id'), name + ' ID')
        if item['id'] in result:
            raise ValueError(f'Duplicate {name} ID')
        result[item['id']] = item
    return result


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON object key')
        result[key] = value
    return result


def load(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Nonfinite JSON')))


def save(path, value):
    """Explicit new private outputs only; never overwrite a receipt or write data into Git."""
    path = Path(path).resolve()
    if path.is_relative_to(ROOT):
        raise ValueError('Keep source/review packets outside the repository')
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with open(path, 'x', encoding='utf-8', opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
        stream.write(text)


def draft():
    return load(Path(__file__).with_name('protocol.json'))


def _citation(citation, source):
    _keys(citation, ('page', 'excerpt'), 'Citation')
    if type(citation['page']) is not int:
        raise ValueError('Citation page must be an integer')
    _text(citation['excerpt'], 'Citation excerpt')
    if not any(p['page'] == citation['page'] and citation['excerpt'] in p['text']
               for p in source['pages']):
        raise ValueError('Reference must quote an exact provided source page/excerpt')


def _references(items, source, name):
    values = _ids(items, name)
    for item in values.values():
        _keys(item, ('id', 'text', 'source'), name)
        _text(item['text'], name + ' text')
        _citation(item['source'], source)
    return values


def validate_manifest(data):
    template = draft()
    _keys(data, template, 'Draft manifest')
    if (data['schema_version'] != template['schema_version'] or data['status'] != DRAFT
            or data['execution_authority'] is not False or data['threshold_status'] != 'PROPOSED_ONLY'):
        raise ValueError('This tool accepts only unapproved, unfrozen drafts with no execution authority')
    if type(data['version']) is not int or data['version'] < 1:
        raise ValueError('Use a positive draft version')
    if data['predecessor_digest'] is not None and not _hash(data['predecessor_digest']):
        raise ValueError('Invalid predecessor digest')
    if data['version'] > 1 and data['predecessor_digest'] is None:
        raise ValueError('A successor draft must name its predecessor digest')
    if data['stages'] != template['stages']:
        raise ValueError('Do not silently change the three declared stages')
    for field in ('objective', 'selection_rules', 'review_guide'):
        _text(data[field], field)
    _keys(data['implementation'], ('revision', 'source_hashes', 'model_revision'), 'Implementation')
    if not isinstance(data['implementation']['source_hashes'], dict) or any(
            not isinstance(k, str) or not k or not _hash(v)
            for k, v in data['implementation']['source_hashes'].items()):
        raise ValueError('Invalid implementation source hashes')
    _keys(data['baseline'], ('description', 'competence_evidence'), 'Baseline')
    contamination = _ids(data['contamination'], 'contamination')
    for item in contamination.values():
        _keys(item, ('id', 'original_sha256', 'url', 'exposure', 'note'), 'Contamination')
        if item['original_sha256'] is not None and not _hash(item['original_sha256']):
            raise ValueError('Invalid contamination source hash')
        if item['exposure'] not in ('known_development', 'previously_exposed', 'failed_candidate'):
            raise ValueError('Unknown contamination classification')
        _text(item['note'], 'Exposure note')
    if any(contamination.get(x['id']) != x for x in template['contamination']):
        raise ValueError('Preserve known exposures and failed candidate history')
    reviewers = _ids(data['reviewers'], 'reviewer')
    for reviewer in reviewers.values():
        _keys(reviewer, ('id', 'declared_kind', 'role', 'evidence_note'), 'Reviewer declaration')
        if reviewer['declared_kind'] not in ('human', 'assistant', 'unknown'):
            raise ValueError('Declare reviewer provenance without certifying it')
        _text(reviewer['role'], 'Reviewer role'); _text(reviewer['evidence_note'], 'Reviewer evidence note')
    sources = _ids(data['sources'], 'source'); seen_hashes = set()
    for source in sources.values():
        _keys(source, ('id', 'stage', 'original_sha256', 'original_path', 'url', 'origin',
                      'permission_basis', 'template_family', 'original_page_count', 'pages',
                      'reference_facts', 'critical_fact_ids', 'question_criteria', 'coverage_note'), 'Source')
        if source['stage'] not in data['stages'] or source['origin'] not in ('authored_fixture', 'public', 'permitted_recorded'):
            raise ValueError('Declare source stage and actual origin')
        if not _hash(source['original_sha256']) or source['original_sha256'] in seen_hashes:
            raise ValueError('Invalid or duplicate original source hash')
        seen_hashes.add(source['original_sha256'])
        for field in ('permission_basis', 'template_family', 'coverage_note'):
            _text(source[field], field)
        path = Path(source['original_path'])
        if not path.is_absolute() or not path.is_file() or path.stat().st_size > 64 * 1024 * 1024:
            raise ValueError('Provide an explicit local original file within the 64 MiB bound')
        if sha256(path.read_bytes()).hexdigest() != source['original_sha256']:
            raise ValueError('Original source bytes changed')
        pages = source['pages']; count = source['original_page_count']
        if (type(count) is not int or not 1 <= count <= 200 or not isinstance(pages, list)
                or len(pages) != count or any(not isinstance(p, dict) or type(p.get('page')) is not int
                                             or not isinstance(p.get('text'), str) for p in pages)
                or sorted(p['page'] for p in pages) != list(range(1, count + 1))):
            raise ValueError('Provide every declared source page once; no hidden truncation')
        if sum(len(p['text'].encode()) for p in pages) > 2 * 1024 * 1024:
            raise ValueError('Provided page packet exceeds 2 MiB; never truncate it silently')
        facts = _references(source['reference_facts'], source, 'reference fact')
        _references(source['question_criteria'], source, 'question criterion')
        critical = source['critical_fact_ids']
        if (not isinstance(critical, list) or any(not isinstance(x, str) for x in critical)
                or len(set(critical)) != len(critical) or not set(critical) <= set(facts)):
            raise ValueError('Critical omissions must refer to distinct declared reference facts')
        if source['stage'] != 'development' and any(
                x['id'] == source['id'] or x['original_sha256'] == source['original_sha256']
                or (x['url'] and x['url'] == source['url']) for x in contamination.values()):
            raise ValueError('Known/exposed/failed candidate material cannot be silently admitted as unseen')
    digest(data)  # Reject non-JSON/nonfinite values in native structure and draft settings.
    return sources


def bind(data):
    validate_manifest(data)
    return {'schema_version': 'quotation-value-bound-draft-v1', 'manifest': deepcopy(data),
            'manifest_digest': digest(data), 'notice': NOTICE}


def _bound(bound):
    _keys(bound, ('schema_version', 'manifest', 'manifest_digest', 'notice'), 'Bound draft')
    if bound['schema_version'] != 'quotation-value-bound-draft-v1' or bound['manifest_digest'] != digest(bound['manifest']):
        raise ValueError('Source/reference/draft manifest binding changed')
    return validate_manifest(bound['manifest'])


def _outputs(bound, outputs):
    sources = _bound(bound)
    if not sources:
        raise ValueError('An empty draft cannot create a review pack')
    _keys(outputs, ('schema_version', 'manifest_digest', 'records'), 'Output packet')
    if outputs['schema_version'] != 'quotation-value-outputs-v1' or outputs['manifest_digest'] != bound['manifest_digest']:
        raise ValueError('Outputs belong to a different source/reference draft')
    rows = _ids(outputs['records'], 'output'); pairs = set()
    for row in rows.values():
        _keys(row, ('id', 'source_id', 'arm', 'status', 'native_output', 'failure_reason'), 'Native output')
        pair = row['source_id'], row['arm']
        if row['source_id'] not in sources or row['arm'] not in ARMS or pair in pairs:
            raise ValueError('Duplicate, unknown or unpaired source/arm output')
        pairs.add(pair)
        if row['status'] not in STATUSES:
            raise ValueError('Declare completed, failed, unsupported or unstarted output')
        if row['status'] == 'completed' and row['native_output'] is None:
            raise ValueError('A completed output needs its complete retained native body')
        if row['status'] != 'completed':
            _text(row['failure_reason'], 'Failure/unsupported/unstarted reason')
    if pairs != {(source, arm) for source in sources for arm in ARMS}:
        raise ValueError('Every source requires both AI and fallback, including failed/unstarted outputs')
    digest(outputs)
    return sources, rows


def _record(source, output, review_id):
    packet = {k: deepcopy(v) for k, v in source.items() if k != 'original_path'}
    return {'review_id': review_id, 'source_packet': packet, 'status': output['status'],
            'native_output': deepcopy(output['native_output']), 'failure_reason': output['failure_reason']}


def make_pack(bound, outputs):
    sources, rows = _outputs(bound, outputs); records = []; assignments = []
    for output in rows.values():
        ident = 'review-' + uuid4().hex
        records.append(_record(sources[output['source_id']], output, ident))
        assignments.append({'review_id': ident, 'output_id': output['id']})
    SystemRandom().shuffle(records)
    pack = {'schema_version': 'quotation-value-review-pack-v1', 'manifest_digest': bound['manifest_digest'],
            'outputs_digest': digest(outputs), 'records': records, 'notice': NOTICE}
    key = {'schema_version': 'quotation-value-custodian-key-v1', 'bound_draft': deepcopy(bound),
           'outputs': deepcopy(outputs), 'assignments': assignments, 'pack_digest': digest(pack)}
    return pack, key


def check_pack(pack, key):
    _keys(key, ('schema_version', 'bound_draft', 'outputs', 'assignments', 'pack_digest'), 'Custodian key')
    if key['schema_version'] != 'quotation-value-custodian-key-v1' or digest(pack) != key['pack_digest']:
        raise ValueError('Review packet/output binding changed')
    _keys(pack, ('schema_version', 'manifest_digest', 'outputs_digest', 'records', 'notice'), 'Review packet')
    sources, outputs = _outputs(key['bound_draft'], key['outputs'])
    if (pack['schema_version'] != 'quotation-value-review-pack-v1'
            or pack['manifest_digest'] != key['bound_draft']['manifest_digest']
            or pack['outputs_digest'] != digest(key['outputs'])):
        raise ValueError('Review source/output binding changed')
    assignments = {}; used = set()
    for item in key['assignments']:
        _keys(item, ('review_id', 'output_id'), 'Custodian assignment')
        if item['review_id'] in assignments or item['output_id'] in used or item['output_id'] not in outputs:
            raise ValueError('Duplicate or unknown custodian assignment')
        assignments[item['review_id']] = outputs[item['output_id']]; used.add(item['output_id'])
    records = {}
    for item in pack['records']:
        ident = item.get('review_id')
        if ident in records or ident not in assignments:
            raise ValueError('Duplicate or unknown anonymous review ID')
        output = assignments[ident]
        if item != _record(sources[output['source_id']], output, ident):
            raise ValueError('Anonymous source/native output was altered')
        records[ident] = item
    if set(records) != set(assignments) or used != set(outputs):
        raise ValueError('Every failed and completed output needs an anonymous record')
    return records, assignments


def review_template(pack):
    return {'schema_version': 'quotation-value-judgments-v1', 'pack_digest': digest(pack), 'reviewer_id': '',
            'records': [{'review_id': r['review_id'], 'fact_decisions': [
                {'id': f['id'], 'outcome': None, 'reason': ''} for f in r['source_packet']['reference_facts']],
                'critical_omissions': [], 'question_decisions': [
                    {'id': q['id'], 'outcome': None, 'reason': ''} for q in r['source_packet']['question_criteria']],
                'additional_claims': [], 'whole_output_note': ''} for r in pack['records']], 'notice': NOTICE}


def _decisions(items, expected, outcomes):
    values = _ids(items, 'judgment')
    if set(values) != set(expected):
        raise ValueError('Judge every declared reference/question criterion, including failed outputs')
    for item in values.values():
        _keys(item, ('id', 'outcome', 'reason'), 'Judgment')
        if item['outcome'] not in outcomes:
            raise ValueError('An explicit judgment outcome is required')
        _text(item['reason'], 'Judgment reason')
    return values


def summarize(pack, key, review):
    records, assignments = check_pack(pack, key)
    _keys(review, ('schema_version', 'pack_digest', 'reviewer_id', 'records', 'notice'), 'Review judgments')
    if review['schema_version'] != 'quotation-value-judgments-v1' or review['pack_digest'] != digest(pack):
        raise ValueError('Review is not bound to the exact anonymous packet')
    reviewers = _ids(key['bound_draft']['manifest']['reviewers'], 'reviewer')
    if review['reviewer_id'] not in reviewers:
        raise ValueError('Retain a declared reviewer identity/provenance; it does not certify a human')
    judged = {}
    for item in review['records']:
        if item.get('review_id') in judged:
            raise ValueError('Duplicate review judgment ID')
        judged[item.get('review_id')] = item
    if set(judged) != set(records):
        raise ValueError('Missing failed/completed output reviews')
    counts = {arm: {'outputs': {x: 0 for x in STATUSES}, 'facts': {x: 0 for x in FACT_OUTCOMES},
                    'question_criteria': {x: 0 for x in QUESTION_OUTCOMES}, 'critical_omissions': 0,
                    'additional_unsupported_or_contradicted': 0, 'additional_critical_errors': 0} for arm in ARMS}
    for ident, item in judged.items():
        _keys(item, ('review_id', 'fact_decisions', 'critical_omissions', 'question_decisions',
                     'additional_claims', 'whole_output_note'), 'Output review')
        record = records[ident]; source = record['source_packet']; counter = counts[assignments[ident]['arm']]
        facts = _decisions(item['fact_decisions'], [x['id'] for x in source['reference_facts']], FACT_OUTCOMES)
        questions = _decisions(item['question_decisions'], [x['id'] for x in source['question_criteria']], QUESTION_OUTCOMES)
        omissions = item['critical_omissions']
        expected = {x for x in source['critical_fact_ids'] if facts[x]['outcome'] == 'missing'}
        if not isinstance(omissions, list) or len(set(omissions)) != len(omissions) or set(omissions) != expected:
            raise ValueError('Critical omissions must match the explicit missing critical-fact judgments')
        if not isinstance(item['additional_claims'], list):
            raise ValueError('Retain all reviewed extra factual claims')
        for claim in item['additional_claims']:
            _keys(claim, ('text', 'outcome', 'critical', 'source'), 'Additional claim')
            _text(claim['text'], 'Additional factual claim')
            if claim['outcome'] not in ('supported', 'unsupported', 'contradicted', 'unclear') or type(claim['critical']) is not bool:
                raise ValueError('Declare the extra claim finding and criticality')
            if claim['source'] is not None:
                _citation(claim['source'], source)
            elif claim['outcome'] == 'supported':
                raise ValueError('Supported extra claims need exact source references')
            wrong = claim['outcome'] in ('unsupported', 'contradicted')
            counter['additional_unsupported_or_contradicted'] += int(wrong)
            counter['additional_critical_errors'] += int(wrong and claim['critical'])
        _text(item['whole_output_note'], 'Whole-output review note, including extra claims and question usefulness')
        counter['outputs'][record['status']] += 1
        counter['critical_omissions'] += len(omissions)
        for fact in facts.values():counter['facts'][fact['outcome']] += 1
        for question in questions.values():counter['question_criteria'][question['outcome']] += 1
    return {'schema_version': 'quotation-value-draft-counts-v1', 'status': DRAFT,
            'manifest_digest': key['bound_draft']['manifest_digest'], 'pack_digest': digest(pack),
            'review_digest': digest(review), 'declared_reviewer': deepcopy(reviewers[review['reviewer_id']]),
            'review_records_complete': True, 'counts': counts, 'independent_quality': 'NOT_ESTABLISHED',
            'product_gate_verdict': 'NOT_EVALUATED', 'execution_authority': False,
            'limits': NOTICE + ' These are declared judgment counts, not F1, independent gold, approved thresholds or a semantic quality pass. Unavailable failed bodies can be unmeasurable rather than invented zero raw accuracy.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__); commands = parser.add_subparsers(dest='command', required=True)
    command = commands.add_parser('draft'); command.add_argument('--output', required=True)
    command = commands.add_parser('bind'); command.add_argument('--input', required=True); command.add_argument('--output', required=True)
    command = commands.add_parser('pack'); command.add_argument('--manifest', required=True); command.add_argument('--outputs', required=True); command.add_argument('--output-dir', required=True)
    for name in ('check', 'summary'):
        command = commands.add_parser(name); command.add_argument('--pack', required=True); command.add_argument('--key', required=True)
        if name == 'summary':command.add_argument('--review', required=True); command.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    if args.command == 'draft':save(args.output, draft())
    elif args.command == 'bind':save(args.output, bind(load(args.input)))
    elif args.command == 'pack':
        pack, key = make_pack(load(args.manifest), load(args.outputs)); folder = Path(args.output_dir).resolve()
        if folder.is_relative_to(ROOT):raise ValueError('Keep review packet and custodian key outside Git')
        folder.mkdir(parents=True, exist_ok=False, mode=0o700)
        save(folder/'review-pack.json', pack); save(folder/'custodian-key.json', key)
        save(folder/'review-template.json', review_template(pack))
    elif args.command == 'check':
        records, _ = check_pack(load(args.pack), load(args.key))
        print(json.dumps({'bound_output_records': len(records), 'independent_quality': 'NOT_ESTABLISHED', 'execution_authority': False}))
    else:save(args.output, summarize(load(args.pack), load(args.key), load(args.review)))


if __name__ == '__main__':
    main()
