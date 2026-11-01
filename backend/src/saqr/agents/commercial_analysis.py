"""Deterministic offer amounts, commercial questions and evidence checks."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, UTC
from decimal import Decimal, ROUND_HALF_UP
import re

from saqr.contracts.commercial import CommercialOffer, material_source_conditions
from saqr.domain.validity import quotation_validity


def money(value):
    return str(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) if value is not None else None


def analyse_offer(offer: CommercialOffer, benchmarks: list[dict] | None = None, *, as_of=None, validity=None) -> dict:
    unknowns = list(offer.unresolved)
    validity = validity or quotation_validity({'commercial': offer.model_dump()}, as_of=as_of)
    if validity['status'] in {'expired', 'unresolved'}:
        unknowns.append(validity['reason'])
    flags = []
    lines = []
    categories = defaultdict(lambda: Decimal(0))
    subtotal = Decimal(0)
    complete = True
    for item in [*offer.lines, *offer.charges]:
        material = material_source_conditions(item.source.excerpt)
        if material:
            unknowns.append(f'Clarify {", ".join(sorted(material))}: {item.source.excerpt}')

    def flag(code, text, source=None, severity='Medium', question=None):
        flags.append({'code':code,'severity':severity,'text':text,'source':source.model_dump() if source else None,'question':question})

    assumptions = offer.buyer_assumptions
    currency = offer.currency or (assumptions.currency if assumptions else None)
    if not offer.currency:
        if currency:
            unknowns.append(f'Buyer assumes {currency} for planning; supplier currency confirmation is required')
        else:
            unknowns.append('Currency is not explicitly stated')
    if assumptions and assumptions.delivery_date:
        unknowns.append(f'Buyer plans delivery on {assumptions.delivery_date}; supplier confirmation of this deadline is required')
    for line in offer.lines:
        amount = None
        formula = None
        if line.rate_basis == 'component':
            state = 'Included component; no separate amount allocated'
        else:
            rate = Decimal(line.unit_rate) if line.unit_rate is not None else None
            quantity = Decimal(line.quantity) if line.quantity is not None else None
            duration = Decimal(line.duration) if line.duration is not None else None
            if line.rate_basis == 'fixed':
                amount = rate if rate is not None else Decimal(line.quoted_total) if line.quoted_total is not None else None
                formula = 'Fixed quoted amount'
            elif line.rate_basis == 'quantity' and rate is not None and quantity is not None:
                amount = quantity*rate
                formula = f'{line.quantity} × {line.unit_rate}'
            elif line.rate_basis == 'quantity_duration' and rate is not None and quantity is not None and duration is not None:
                amount = quantity*duration*rate
                formula = f'{line.quantity} × {line.duration} × {line.unit_rate}'
            state = 'Calculated' if amount is not None else 'Unresolved charging basis'
            if amount is None:
                complete = False
                unknowns.append(f'{line.description}: charging basis or amount is unresolved')
            else:
                subtotal += amount
                categories[line.category] += amount
                if line.quoted_total is not None and money(amount) != money(Decimal(line.quoted_total)):
                    unknowns.append(f'{line.description}: stated and recalculated amounts differ')
                    flag('arithmetic_mismatch',f'{line.description}: quoted {line.quoted_total}, calculated {money(amount)}',line.source,'High','Please reconcile the quoted line amount with its quantities and rate.')
            if line.allowance:
                flag('allowance',f'{line.description} is an allowance; its contents and settlement basis need confirmation.',line.source,question=f'Please specify what {line.description} includes and how any adjustment will be agreed.')
        lines.append({**line.model_dump(),'calculated_total':money(amount),'formula':formula,'state':state})
    if not offer.lines:
        complete = False
        unknowns.append('No priced service lines are recorded')
    if complete and offer.quoted_subtotal is not None and money(subtotal) != money(Decimal(offer.quoted_subtotal)):
        unknowns.append('Quoted subtotal does not match the recalculated lines')
        flag('subtotal_mismatch','Quoted subtotal does not match the recalculated lines.',offer.total_source,'High')
    fee_total = Decimal(0)
    discount_total = Decimal(0)
    charge_results = []
    for charge in [c for c in offer.charges if c.kind != 'tax']:
        amount = Decimal(charge.amount) if charge.amount is not None else None
        if charge.percent is not None:
            if charge.base == 'subtotal' and complete:
                amount = subtotal*Decimal(charge.percent)/100
            else:
                unknowns.append(f'{charge.description}: percentage calculation base is unresolved')
        if amount is None:
            complete = False
            unknowns.append(f'{charge.description}: charge amount is unresolved')
        elif charge.kind == 'discount':
            discount_total += amount
        else:
            fee_total += amount
        if charge.percent is not None and charge.base_status != 'stated':
            unknowns.append(f'{charge.description}: confirm the percentage base')
        charge_results.append({**charge.model_dump(),'calculated_amount':money(amount),'derived_ratio_to_subtotal':str(amount/subtotal) if amount is not None and subtotal else None})
    before_tax = subtotal+fee_total-discount_total if complete else None
    if before_tax is not None and before_tax < 0:
        unknowns.append('Discounts exceed the supported subtotal and fees; confirm the charging basis')
        flag('negative_total', 'Discounts produce a negative payable amount.', severity='High')
        before_tax = None
    tax_total = Decimal(0)
    taxes = [c for c in offer.charges if c.kind == 'tax']
    tax_complete = True
    for charge in taxes:
        amount = Decimal(charge.amount) if charge.amount is not None else None
        base = subtotal if charge.base == 'subtotal' and complete else before_tax if charge.base == 'subtotal_plus_fees' else None
        if charge.percent is not None and base is not None:
            amount = base*Decimal(charge.percent)/100
        if amount is None:
            tax_complete = False
            unknowns.append(f'{charge.description}: tax amount or base is unresolved')
        else:
            tax_total += amount
        if charge.percent is not None and charge.base_status != 'stated':
            unknowns.append(f'{charge.description}: calculation assumes the tax base; confirm with supplier')
        charge_results.append({**charge.model_dump(),'calculated_amount':money(amount)})
    if not taxes:
        unknowns.append('Tax treatment is not explicitly recorded')
    payable = before_tax + tax_total if before_tax is not None and tax_complete else None
    expected_total = before_tax if offer.quoted_total_basis == 'before_tax' else payable if offer.quoted_total_basis == 'including_tax' and taxes else None
    if offer.quoted_grand_total is not None:
        if offer.quoted_total_basis == 'unknown':
            unknowns.append('Confirm whether the quoted grand total includes tax')
        elif expected_total is not None and money(expected_total) != money(Decimal(offer.quoted_grand_total)):
            unknowns.append('Quoted grand total does not reconcile with its stated tax basis')
            flag('grand_total_mismatch','Quoted grand total does not reconcile with its stated tax basis.',offer.total_source,'High')
    for condition in offer.conditions:
        questions = {
            'advance':'Please confirm the advance-payment base, remaining milestones and any agreed protection.',
            'exclusion':'Please confirm whether the excluded or optional scope is required and provide its additional cost.',
            'cancellation':'Please clarify cancellation/postponement exposure, third-party commitments, caps and evidence of incurred costs.',
            'availability':'Please confirm availability for the required dates.',
            'ownership':'Please identify rented items, retained assets and any ownership exceptions.',
            'start':'Please confirm the production-start trigger and the resulting schedule.',
            'delivery':'Please confirm the delivery deadline and the event that starts its clock.',
            'validity':'Please confirm the quotation validity and expiry.',
        }
        flag(condition.kind,condition.text,condition.source,question=questions.get(condition.kind))
        material = material_source_conditions(condition.text) | ({condition.kind} & {'exclusion','availability','delivery','start'})
        if material:
            unknowns.append(f'Clarify {", ".join(sorted(material))}: {condition.text}')
    management = [l for l in offer.lines if l.rate_basis != 'component' and re.search(r'manager|director|coordina',l.description,re.I)]
    management_fee = next((c for c in offer.charges if c.kind == 'fee' and 'manage' in c.description.lower()),None)
    if management_fee and management:
        flag('potential_management_overlap','Management fee and separately priced management roles coexist; overlap has not been established.',management_fee.source,question='Please distinguish the management fee from the separately priced management roles and explain any shared scope.')
    for observation in offer.observations:
        flag(f'proposed_{observation.dimension}',observation.question,observation.source,question=observation.question)
    benchmark_results = []
    for observation in benchmarks or []:
        # Reuse only supported, permitted case evidence with explicit equivalence.
        if observation.get('evidence_status') != 'supported' or observation.get('claim_type') != 'commercial_benchmark':
            continue
        value = observation.get('value') or {}
        if not isinstance(value,dict) or value.get('equivalent_scope_confirmed') is not True or not value.get('observed_at'):
            continue
        try:
            observed = datetime.fromisoformat(value['observed_at'])
            if observed.replace(tzinfo=observed.tzinfo or UTC) > datetime.now(UTC): continue
            if observation.get('valid_until'):
                expiry = datetime.fromisoformat(observation['valid_until'])
                if expiry.replace(tzinfo=expiry.tzinfo or UTC) < datetime.now(UTC): continue
        except (ValueError,TypeError):
            continue
        line = next((l for l in offer.lines if l.id == value.get('line_id')),None)
        if not line or line.rate_basis == 'component' or not offer.currency or value.get('currency') != offer.currency or value.get('unit') != line.unit or str(value.get('quantity')) != str(line.quantity) or str(value.get('duration')) != str(line.duration):
            continue
        if value.get('observation_type') not in {'quotation','purchase'} or not value.get('comparison_basis'):
            continue
        try:
            rate = Decimal(str(value.get('unit_rate')))
            quoted = Decimal(line.unit_rate)
            if not rate.is_finite() or rate <= 0: continue
        except (TypeError,ValueError,ArithmeticError):
            continue
        difference = quoted-rate
        multiplier = Decimal(1) if line.rate_basis == 'fixed' else Decimal(line.quantity or '1')*(Decimal(line.duration or '1') if line.rate_basis == 'quantity_duration' else 1)
        benchmark_results.append({'line_id':line.id,'evidence_id':observation['id'],'observed_at':value['observed_at'],'observation_type':value['observation_type'],'comparison_basis':value['comparison_basis'],'benchmark_rate':str(rate),'quoted_rate':str(quoted),'difference_percent':str(difference/rate*100),'conditional_opportunity':money(max(difference,Decimal(0))*multiplier),'outcome':'Historical comparable observation; not a supplier commitment or realized saving'})
    payable = before_tax+tax_total if before_tax is not None and tax_complete else None
    return {'validity':validity,'lines':lines,'category_totals':{k:money(v) for k,v in categories.items()},'known_subtotal':money(subtotal),'quoted_total_basis':offer.quoted_total_basis,'quoted_subtotal':offer.quoted_subtotal,'subtotal_complete':complete,'charges':charge_results,'before_tax':money(before_tax),'tax':money(tax_total) if taxes and tax_complete else None,'conditional_total':money(payable),'currency':currency,'supplier_currency':offer.currency,'buyer_assumptions':assumptions.model_dump() if assumptions else None,'unknowns':list(dict.fromkeys(unknowns)),'flags':flags,'questions':list(dict.fromkeys([f['question'] for f in flags if f.get('question')]+unknowns)),'benchmarks':benchmark_results,'benchmark_status':'Supported comparable observations available' if benchmark_results else 'No verified comparable benchmark available','commercial_action':'HOLD' if unknowns else 'NEGOTIATE' if flags else 'APPROVE','buyer_authority':'APPROVE recommends buyer approval; no award, purchase or supplier message is executed.'}
