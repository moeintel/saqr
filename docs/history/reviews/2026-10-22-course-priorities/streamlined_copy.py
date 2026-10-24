"""Concise display wording. Course text, facts and recommendation values stay fixed.

Only grammatical framing is shortened here. Conditions, uncertainty and all
material technical statements remain in place. The audit retains full wording.
"""

PREFIXES = {
    'has': [('I have ', '')],
    'missing': [('I have not yet ', 'Not '), ('I have not ', 'Not '),
                ('I still need ', ''), ('I need ', ''), ('I lack ', ''), ('There is no ', 'No ')],
    'plan-action': [('I plan to ', ''), ('I would ', '')],
    'value': [('This should ', 'Could '), ('This may ', 'May '), ('This could ', 'Could ')],
    'leave-out': [('I am not ', 'Not '), ('I am deferring ', 'Defer '), ('I am leaving ', 'Leave ')],
}


OVERRIDES = {
    ('01.01', 'has'): 'Durable cases and five-role workflow code. Earlier research handover passed; the newest review is incomplete.',
    ('01.02', 'has'): 'Structured model replies, input limits and full-source review code. The newest review hit its output limit.',
    ('01.03', 'has'): 'Call/search time and token usage are recorded. Output-limit failures now have a distinct cause.',
    ('01.07', 'has'): 'Versioned settings, model manifests, source bindings and test records. Code changes invalidate frozen comparisons.',
    ('02.07', 'has'): 'Usage Analyst already shows each attempt, failures and uncertain usage.',
    ('03.05', 'has'): 'TinyBERT runs locally through ONNX Runtime on CPU; real research tests exercised it.',
    ('04.06', 'has'): 'Local restart/accounting recovery checks retain uncertain usage. The newest real research run stopped visibly.',
    ('06.05', 'has'): 'Model-manifest checks, CPU retrieval timings and usage records. Review effort changed within the same online model.',
    ('07.01', 'has'): 'Bounded research/collection jobs, workers and saved waiting states. These app controls do not schedule a GPU cluster.',
    ('07.03', 'has'): 'Case budgets, action/time caps and pre-dispatch checks. The latest trial retained prior charges.',
    ('08.01', 'has'): 'Replaceable online Model Service, local CPU retrieval and a local container recipe.',
    ('08.07', 'has'): 'Hybrid search, vectors, TinyBERT, screening and exact-source review/packing code are implemented and exercised locally.',
    ('08.09', 'has'): 'Distinct timeout, input, output-limit and validation failures. Accounting/history guards and newest offline regressions pass.',
    ('10.03', 'missing'): 'A chosen pilot host, repeatable setup and a safe recovery rehearsal there.',
    ('11.01', 'has'): 'Reported tokens, nullable cache/reasoning counts, reservations and unknown usage are retained. Free quota does not fill missing costs.',
    ('11.03', 'has'): 'Usage Analyst already groups attempts by agent, task and case, including failures and retry lineage.',
    ('12.02', 'has'): 'Version/access checks, leases and stale-publication/handover guards. Regression tests cover concurrent buyer controls.',
    ('12.04', 'has'): 'Mandates, sandbox templates, durable outbox and uncertain-send reconciliation. Raw inbound replies still need review.',
    ('13.02', 'has'): 'Case/source permissions and private-local retrieval. Latest test: owner-only access and no private-source transmission.',
    ('13.05', 'has'): 'Evaluation tools and real-trial records. Latest implementation tests passed; real-model validation failed.',
}


def compact(key, name, text):
    if (key, name) in OVERRIDES:
        return OVERRIDES[key, name]
    for before, after in PREFIXES.get(name, []):
        if text.startswith(before):
            text = after + text[len(before):]
            return text[0].upper() + text[1:]
    return text


LABELS = {'use': 'Use in Saqr', 'class': 'Try in class', 'later': 'Later'}
