"""Compare independently reviewed, frozen baseline/lean development traces offline."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def number(value, name):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f'{name} must be a finite nonnegative number')
    return value


def compare(data):
    """Validate comparison conditions; labels must come from human review, not this judge."""
    fixture = data.get('fixture') is True
    pairs = data['pairs']
    if not pairs or (not fixture and not 8 <= len(pairs) <= 12):
        raise ValueError('Use the existing 8–12-case development slice; fixtures may be smaller')
    ids, rows = set(), []
    quality = ('supported_claims','total_claims','covered_mandatory','total_mandatory','identity_errors','false_ready','clarity_1_to_5')
    for pair in pairs:
        if pair['case_id'] in ids: raise ValueError('Duplicate development case')
        ids.add(pair['case_id'])
        evidence_hash = digest(pair['frozen_evidence'])
        before, after = pair['baseline'], pair['lean']
        for field in ('task','model','tools','total_allowance'):
            if before[field] != after[field]: raise ValueError(f'Unmatched {field}')
        for variant, run in (('baseline',before),('lean',after)):
            if run['evidence_hash'] != evidence_hash: raise ValueError('Unmatched permitted frozen evidence')
            if run.get('source_permission_reviewed') is not True: raise ValueError('Source permission review required')
            labels = run['labels']
            if not labels.get('reviewer_id') or labels.get('independent') is not True:
                raise ValueError('Independent reviewed labels are required')
            if labels['reviewed_result_hash'] != digest(run['result']): raise ValueError('Labels do not match final result')
            metrics = {name:number(labels[name],name) for name in quality}
            if metrics['supported_claims'] > metrics['total_claims'] or metrics['covered_mandatory'] > metrics['total_mandatory']:
                raise ValueError('Label counts are inconsistent')
            if not 1 <= metrics['clarity_1_to_5'] <= 5 or metrics['false_ready'] not in (0,1):
                raise ValueError('Review ratings are outside their range')
            actions = run['actions']
            tokens_reported = all(a.get('usage_state') == 'reported' and a.get('input_tokens') is not None
                and a.get('output_tokens') is not None for a in actions if a['kind']=='model')
            tokens = sum(number(a['input_tokens'],'input_tokens') + number(a['output_tokens'],'output_tokens')
                for a in actions if a['kind']=='model') if tokens_reported else None
            costs = [a.get('cost_aed') for a in actions]
            cost = sum(number(float(c),'cost_aed') for c in costs) if all(c is not None for c in costs) else None
            rows.append({'case_id':pair['case_id'],'variant':variant,**metrics,'reported_tokens':tokens,
                'cost_aed':cost,'requests':len(actions),'elapsed_seconds':number(run['elapsed_seconds'],'elapsed_seconds'),
                'evidence_hash':evidence_hash,'result_hash':digest(run['result'])})
    aggregates = {}
    for variant in ('baseline','lean'):
        selected = [row for row in rows if row['variant']==variant]
        total = lambda name:sum(row[name] for row in selected)
        ratio = lambda numerator,denominator:total(numerator)/total(denominator) if total(denominator) else None
        aggregates[variant] = {'claim_support_rate':ratio('supported_claims','total_claims'),
            'mandatory_coverage_rate':ratio('covered_mandatory','total_mandatory'),
            'identity_errors':total('identity_errors'),'false_ready':total('false_ready'),
            'mean_clarity_1_to_5':mean(row['clarity_1_to_5'] for row in selected),
            'reported_tokens':total('reported_tokens') if all(row['reported_tokens'] is not None for row in selected) else None,
            'cost_aed':total('cost_aed') if all(row['cost_aed'] is not None for row in selected) else None,
            'requests':total('requests'),'elapsed_seconds':total('elapsed_seconds')}
    deltas = {key:aggregates['lean'][key] - value if value is not None and aggregates['lean'][key] is not None else None
        for key,value in aggregates['baseline'].items()}
    return {'status':'fixture harness demonstration' if fixture else 'reviewed development comparison',
        'fixture':fixture,'cases':len(pairs),'aggregates':aggregates,'lean_minus_baseline':deltas,'cases_reviewed':rows,
        'quality_parity_established':False,'formal_study_changed':False,
        'limitations':'Development comparisons are descriptive. Fixtures establish control paths only. Independent labels are supplied and must be audited; no paid run is started by this script. Missing usage or prices stay unknown.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=compare(json.loads(args.input.read_text()))
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__': main()
