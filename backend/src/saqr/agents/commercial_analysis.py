"""Deterministic offer amounts, commercial questions and evidence checks."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, UTC
from decimal import Decimal
from saqr.contracts.money import admitted, cents, decimal_string, financial_context, MoneyPrecision, ratio, source_amount, SOURCE_NUMBER, PRICE_UNIT
import re

from saqr.contracts.commercial import CommercialOffer, material_source_conditions
from saqr.domain.validity import quotation_validity


def money(value):
    return cents(value)


def financial_observation(row, contexts, amount_key, *, as_of=None):
    """Generic records stay readable; only native-bound exact facts grant money authority."""
    context = (contexts or {}).get(row.get('id'))
    value = row.get('value')
    if (not context or not isinstance(value, dict)
            or context['evidence_id'] != row.get('id')
            or context['supplier_id'] != row.get('supplier_id')
            or context['case_id'] != row.get('case_id')
            or context['version'] != row.get('version', 1)
            or row.get('evidence_status') not in {'supported', 'supplier_stated'}):
        raise ValueError('complete current native financial source is not verified')
    allowed = ({'unit_rate','line_id','unit','quantity','duration','currency','equivalent_scope_confirmed',
                'observed_at','observation_type','comparison_basis'} if amount_key == 'unit_rate' else
               {'amount','currency','period','included_in_offer'})
    if set(value) - allowed:
        raise ValueError('financial dimensions or context fields outside the supported contract remain unresolved')
    if amount_key == 'amount' and type(value.get('included_in_offer')) is not bool:
        raise ValueError('cost inclusion must be explicit, not numerically coerced')
    result = decimal_string(value.get(amount_key), usable=True, nonnegative=True)
    now = as_of or datetime.now(UTC)
    observed = value.get('observed_at') if amount_key == 'unit_rate' else row.get('observed_at')
    if not isinstance(observed, str) or not observed:
        raise ValueError('the source observation date is unresolved')
    # A recorded timestamp or upload time is not a supplier's observation date.
    stamp = datetime.fromisoformat(observed)
    stamp = stamp.replace(tzinfo=stamp.tzinfo or UTC)
    source_stamp = datetime.fromisoformat(context['observed_at'])
    # The existing native TCO form records "observed on" as a UTC calendar day.
    # Retain that precision; verify the full source instant separately, never
    # replace it with the form's midnight encoding or upload time.
    day_only = (amount_key == 'amount' and stamp.utcoffset().total_seconds() == 0
                and not (stamp.hour or stamp.minute or stamp.second or stamp.microsecond)
                and stamp.date() == source_stamp.date())
    if (not day_only and stamp > now) or source_stamp > now or not (source_stamp == stamp or day_only):
        raise ValueError('the financial observation date is not supported by its complete source')
    for expiry in (row.get('valid_until'), context.get('valid_until')):
        if expiry:
            until = datetime.fromisoformat(expiry)
            if until.replace(tzinfo=until.tzinfo or UTC) < now:
                raise ValueError('financial source has expired')
    return result, context


def lifecycle_observation(row, contexts, component, *, years, as_of=None):
    """Use complete, closed cost declarations, never a selected monetary fragment."""
    cost, context = financial_observation(row, contexts, 'amount', as_of=as_of)
    declaration = context.get('costs', {}).get(component['key'])
    value = row['value']
    if (not declaration or decimal_string(declaration['amount'], usable=True) != cost
            or any(declaration[key] != value.get(key) for key in ('currency','period','included_in_offer'))
            or declaration['period'] != component['period']):
        raise ValueError('exact cost, period and inclusion are not supported by the complete source')
    if declaration['period'] == 'annual' and declaration['included_in_offer'] and declaration.get('coverage_years') != years:
        raise ValueError('the included annual cost does not cover the declared lifecycle horizon')
    return cost


def _exact_price_row(item, currency):
    """Positive point-price grammar over a complete source row and explicit item."""
    text = item.source.excerpt.strip()
    prefix = item.description+': '
    if not text.startswith(prefix):
        raise ValueError('the item description is not explicit in its complete price row')
    text = text[len(prefix):]
    if item.rate_basis == 'fixed':
        exact = source_amount(item.unit_rate, currency, None, text)
    elif item.rate_basis in {'quantity', 'quantity_duration'}:
        quantity = rf'(?P<quantity>{SOURCE_NUMBER})\s+{PRICE_UNIT}'
        if item.rate_basis == 'quantity_duration':
            quantity += rf'\s+(?P<duration>{SOURCE_NUMBER})\s+{PRICE_UNIT}'
        match = re.fullmatch(rf'{quantity}\s+(?:at\s+)?(?:{re.escape(currency)}\s+)?(?P<rate>{SOURCE_NUMBER})\s+(?:rate|each),?\s+(?:total\s+(?P<before>{SOURCE_NUMBER})|(?P<after>{SOURCE_NUMBER})\s+total)\.?', text, re.I)
        exact = bool(match)
        if match:
            fields = [('quantity',item.quantity),('rate',item.unit_rate),
                      ('before' if match['before'] else 'after',item.quoted_total)]
            if item.rate_basis == 'quantity_duration':
                fields.append(('duration',item.duration))
            exact = all(value is not None and Decimal(match[key].replace(',','').replace('−','-')) == Decimal(value) for key,value in fields)
    else:
        exact = False
    if not exact:
        raise ValueError('the complete native price row does not establish an exact point price')


def verified_offer_source(origin, context, *, as_of=None):
    """Verify every governing row, sharing native CommercialOffer field checks.

    Unknown wording stays documentary. A model's condition classification, item
    description or a cropped price fragment cannot expand this closed policy.
    """
    from saqr.language.extraction.commercial import validate_sources
    validate_sources(origin, context['pages'])
    if analyse_offer(origin, as_of=as_of, source_context=context)['unknowns']:
        raise ValueError('the source quotation has unresolved commercial terms')
    allowed_rows = {origin.currency}
    for item in origin.lines:
        _exact_price_row(item, origin.currency)
        allowed_rows.add(item.source.excerpt.strip())
    for charge in origin.charges:
        text = charge.source.excerpt.strip()
        if not re.fullmatch(rf'(?:VAT|Tax|Fee|Discount) (?:{re.escape(origin.currency)} {SOURCE_NUMBER}|{SOURCE_NUMBER}% on subtotal(?: plus fees)?)\.', text, re.I):
            raise ValueError('the complete financial charge clause needs review')
        allowed_rows.add(text)
    observed = []
    for condition in origin.conditions:
        text = condition.text.strip()
        date = re.fullmatch(r'(?:Observed at|Quotation date|Issued at): (.+)', text)
        if date:
            value = datetime.fromisoformat(date[1])
            if value.tzinfo is None and not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', date[1]):
                raise ValueError('the source observation timezone is unresolved')
            if value.replace(tzinfo=value.tzinfo or UTC) > (as_of or datetime.now(UTC)):
                raise ValueError('the source observation is in the future')
            observed.append(text)
        elif condition.kind != 'validity' and text != 'Payment due on delivery.':
            raise ValueError('financial governing conditions are not positively verified')
        allowed_rows.add(text)
    if len(observed) > 1:
        raise ValueError('conflicting source observation dates need review')
    for row in context['text'].splitlines():
        row = row.strip()
        if not row or row in allowed_rows:
            continue
        if re.fullmatch(rf'(?:Grand total|Subtotal) (?:{re.escape(origin.currency)} )?{SOURCE_NUMBER}(?: including tax)?\.', row):
            continue
        raise ValueError('the complete financial source contains an unverified governing clause')


def _benchmark_rate(observation, contexts, offer, line, *, as_of=None, source_context=None):
    rate, context = financial_observation(observation, contexts, 'unit_rate', as_of=as_of)
    if observation['value'].get('observation_type') != 'quotation' or not context.get('offer'):
        raise ValueError('a permitted version-bound native quotation origin is required; purchase history is not inferred')
    origin = CommercialOffer.model_validate(context['offer'])
    verified_offer_source(origin, context, as_of=as_of)
    if not source_context:
        raise ValueError('the complete current target quotation source is not verified')
    verified_offer_source(offer, source_context, as_of=as_of)
    from saqr.language.matching.facts import unit_name
    fields = ('description', 'category', 'rate_basis', 'allowance')
    matching = [item for item in origin.lines if all(getattr(item, key) == getattr(line, key) for key in fields)
                and unit_name(item.unit) == unit_name(line.unit)
                and all((getattr(item,key) is None and getattr(line,key) is None) or
                        (getattr(item,key) is not None and getattr(line,key) is not None and
                         Decimal(getattr(item,key)) == Decimal(getattr(line,key))) for key in ('quantity','duration'))
                and item.unit_rate is not None and decimal_string(item.unit_rate, usable=True) == rate]
    # Equivalence labels alone cannot establish the item, price basis or terms.
    def terms(record):
        return [c.text for c in record.conditions if c.kind != 'validity'
                and not re.fullmatch(r'(?:Observed at|Quotation date|Issued at): .+', c.text)]
    if (len(matching) != 1 or origin.currency != offer.currency or terms(origin) != terms(offer)
            or [(c.kind,c.amount,c.percent,c.base,c.base_status) for c in origin.charges]
               != [(c.kind,c.amount,c.percent,c.base,c.base_status) for c in offer.charges]):
        raise ValueError('native quotation item, charging basis or commercial terms are not equivalent')
    return rate


def _analyse_offer(offer: CommercialOffer, benchmarks: list[dict] | None = None, *, as_of=None, validity=None, financial_source_contexts=None, source_context=None, review_pages=None) -> dict:
    as_of = as_of or datetime.now(UTC)
    from saqr.language.extraction.quote_review import review_tables
    review = review_tables(offer, (source_context or {}).get('pages') or review_pages)
    from saqr.language.extraction.pdf_quote import COLUMNS_NOTICE, CONTEXT_NOTICE, DELIVERY, confirmed_scope
    context = source_context or {}
    checked = confirmed_scope(offer, context.get('pages'), context.get('supplier_name'), context.get('requirements', ()))
    unknowns = [reason for reason in offer.unresolved if not checked or reason not in (COLUMNS_NOTICE, CONTEXT_NOTICE)]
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
    conflicts = review.get('inventory', {}).get('conflicts', [])
    inconsistent_tax = review.get('tax_check', {}).get('agrees') is False
    blocked = bool(review.get('overlaps') or review.get('missed') or conflicts or inconsistent_tax
                   or review.get('allocations'))
    if blocked:
        # Never price two representations of the same scope as separate work.
        # Keep all source rows and their calculations for buyer reconciliation.
        complete = False
        categories.clear()
        subtotal = Decimal(0)
        if review.get('allocations'):
            unknowns.append('Room capacities in the priced rows differ from the section headings. Confirm the allocation.')
        if inconsistent_tax:
            unknowns.append('The printed tax amount, rate and totals disagree. Request a corrected breakdown.')
        if review.get('overlaps'):
            unknowns.append('Overlapping price schedules. Confirm which schedule applies before adding costs.')
        if review.get('missed'):
            unknowns.append('Some possible price rows need review against the original.')
        for conflict in conflicts:
            unknowns.append(f"Confirm inventory item {conflict['item']}: listed {conflict['listed']}, priced {conflict['priced']}.")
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
        charge_results.append({**charge.model_dump(),'calculated_amount':money(amount),'derived_ratio_to_subtotal':str(ratio(amount, subtotal)) if amount is not None and subtotal else None})
    before_tax = subtotal+fee_total-discount_total if complete else None
    if before_tax is not None and before_tax < 0:
        unknowns.append('Discounts exceed the supported subtotal and fees; confirm the charging basis')
        flag('negative_total', 'Discounts produce a negative payable amount.', severity='High')
        before_tax = None
    tax_total = Decimal(0)
    taxes = [c for c in offer.charges if c.kind == 'tax']
    tax_complete = True
    from saqr.language.extraction.commercial import complete_charge_source
    for charge in taxes:
        if not complete_charge_source(charge.source.excerpt.strip().lstrip('-*• ').strip(), offer.currency):
            reason = 'Tax applicability unresolved: ' + charge.source.excerpt
            unknowns.append(reason)
            flag('tax_applicability_unresolved', reason, charge.source, 'High',
                 question='Please clarify the quoted tax condition, the evidence or decision it depends on, '
                          'and the tax amount or rate if that condition is not met.')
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
    zero_tax_equivalent = bool(taxes and tax_complete and before_tax is not None and tax_total == 0
        and all(c.percent is None and c.amount is not None and Decimal(c.amount) == 0
                and not material_source_conditions(c.source.excerpt) for c in taxes)
        and not any(material_source_conditions(c.text) for c in offer.conditions))
    if zero_tax_equivalent:
        from saqr.language.extraction.commercial import validate_charge
        try:
            for charge in taxes:
                if not complete_charge_source(charge.source.excerpt.strip().lstrip('-*• ').strip(), offer.currency):
                    zero_tax_equivalent = False
                    break
                validate_charge(charge)
        except ValueError:
            zero_tax_equivalent = False
    zero_tax_basis_note = 'Quoted grand-total tax inclusion is not classified; explicit zero tax does not change the payable amount.'
    expected_total = before_tax if offer.quoted_total_basis == 'before_tax' or zero_tax_equivalent else payable if offer.quoted_total_basis == 'including_tax' and taxes else None
    if offer.quoted_grand_total is not None:
        if offer.quoted_total_basis == 'unknown':
            unknowns.append(zero_tax_basis_note if zero_tax_equivalent else 'Confirm whether the quoted grand total includes tax')
        if expected_total is not None and money(expected_total) != money(Decimal(offer.quoted_grand_total)):
            reason = ('Quoted grand total does not reconcile with the supported amount and explicit zero tax'
                      if zero_tax_equivalent and offer.quoted_total_basis == 'unknown' else
                      'Quoted grand total does not reconcile with its stated tax basis')
            unknowns.append(reason)
            flag('grand_total_mismatch',reason + '.',offer.total_source,'High')
    for condition in offer.conditions:
        questions = {
            'advance':'Please confirm the advance-payment base, remaining milestones and any agreed protection.',
            'exclusion':'Please confirm whether the excluded or optional scope is required and provide its additional cost.',
            'cancellation':'Please clarify cancellation/postponement exposure, third-party commitments, caps and evidence of incurred costs.',
            'availability':'Please confirm availability for the required dates.',
            'ownership':'Please identify rented items, retained assets and any ownership exceptions.',
            'start':'Please confirm the production-start trigger and the resulting schedule.',
            'delivery':'Please confirm the delivery deadline and the event that starts its clock.',
            'validity':None if validity['status'] == 'valid' else 'Please confirm the quotation validity and expiry.',
        }
        material = material_source_conditions(condition.text) | ({condition.kind} & {'exclusion','availability','delivery','start'})
        if (condition.source.page,condition.text) in checked and DELIVERY.fullmatch(condition.text):
            questions['delivery'] = None
            material = material - {'delivery'}
        flag(condition.kind,condition.text,condition.source,question=questions.get(condition.kind))
        if material:
            unknowns.append(f'Clarify {", ".join(sorted(material))}: {condition.text}')
    if source_context is not None:
        from saqr.language.extraction.commercial import price_applicability_issues
        if not source_context.get('pages'):
            reason = 'Price applicability unresolved: the complete current permitted native quotation original is not verified.'
            unknowns.append(reason)
            flag('price_applicability_unresolved', reason, None, 'High')
        else:
            for source in price_applicability_issues(offer, source_context['pages'], as_of=as_of,
                    validity_timezone=source_context.get('validity_timezone'),
                    supplier_name=source_context.get('supplier_name'), requirements=source_context.get('requirements', ()),
                    calculated_before_tax=before_tax):
                reason = 'Price applicability unresolved: ' + source['excerpt']
                unknowns.append(reason)
                from saqr.contracts.commercial import SourceLocation
                # The full unresolved text remains above even when it exceeds
                # the existing citation-field bound. Never truncate it to grant
                # price authority or fail an otherwise readable assessment.
                citation = SourceLocation.model_validate(source) if len(source['excerpt']) <= 15000 else None
                flag('price_applicability_unresolved', reason, citation, 'High',
                     question='Please provide complete unconditional terms or current source-backed proof that this price applies to the buyer’s case.')
    management = [l for l in offer.lines if l.rate_basis != 'component' and re.search(r'manager|director|coordina',l.description,re.I)]
    management_fee = next((c for c in offer.charges if c.kind == 'fee' and 'manage' in c.description.lower()),None)
    if management_fee and management:
        flag('potential_management_overlap','Management fee and separately priced management roles coexist; overlap has not been established.',management_fee.source,question='Please distinguish the management fee from the separately priced management roles and explain any shared scope.')
    for observation in offer.observations:
        flag(f'proposed_{observation.dimension}',observation.question,observation.source,question=observation.question)
    benchmark_results = []
    for observation in benchmarks or []:
        # The native source, not this retained documentary label, grants authority.
        if observation.get('evidence_status') != 'supported' or observation.get('claim_type') != 'commercial_benchmark':
            continue
        value = observation.get('value') or {}
        if not isinstance(value,dict) or value.get('equivalent_scope_confirmed') is not True or not value.get('observed_at'):
            continue
        try:
            observed = datetime.fromisoformat(value['observed_at'])
            if observed.replace(tzinfo=observed.tzinfo or UTC) > as_of: continue
            if observation.get('valid_until'):
                expiry = datetime.fromisoformat(observation['valid_until'])
                if expiry.replace(tzinfo=expiry.tzinfo or UTC) < as_of: continue
        except (ValueError,TypeError):
            continue
        line = next((l for l in offer.lines if l.id == value.get('line_id')),None)
        if not line or line.rate_basis == 'component' or not offer.currency or value.get('currency') != offer.currency or value.get('unit') != line.unit or str(value.get('quantity')) != str(line.quantity) or str(value.get('duration')) != str(line.duration):
            continue
        if value.get('observation_type') != 'quotation' or not value.get('comparison_basis'):
            continue
        try:
            rate = _benchmark_rate(observation, financial_source_contexts, offer, line, as_of=as_of, source_context=source_context)
            quoted = Decimal(line.unit_rate)
            if not rate.is_finite() or rate <= 0: continue
        except (TypeError,ValueError,ArithmeticError):
            continue
        try:
            with financial_context():
                difference = quoted-rate
                multiplier = Decimal(1) if line.rate_basis == 'fixed' else Decimal(line.quantity or '1')*(Decimal(line.duration or '1') if line.rate_basis == 'quantity_duration' else 1)
                result = {'line_id':line.id,'evidence_id':observation['id'],'observed_at':value['observed_at'],'observation_type':value['observation_type'],'comparison_basis':value['comparison_basis'],'benchmark_rate':str(rate),'quoted_rate':str(quoted),'difference_percent':str(ratio(difference, rate)*100),'conditional_opportunity':money(max(difference,Decimal(0))*multiplier),'outcome':'Historical comparable observation; not a supplier commitment or realized saving'}
            benchmark_results.append(result)
        except (MoneyPrecision, ArithmeticError, ValueError):
            continue  # Unsupported optional benchmark math cannot invalidate the offer.
    payable = before_tax+tax_total if before_tax is not None and tax_complete else None
    benchmark_status = ('Supported comparable observations available' if benchmark_results else
        'Benchmark observations retained but unsupported for financial comparison' if any(
            row.get('claim_type') == 'commercial_benchmark' for row in benchmarks or []) else
        'No verified comparable benchmark available')
    return {**({'table_review':review} if review else {}),'validity':validity,'lines':lines,'category_totals':{k:money(v) for k,v in categories.items()},'known_subtotal':None if blocked else money(subtotal),'quoted_total_basis':offer.quoted_total_basis,'quoted_subtotal':offer.quoted_subtotal,'subtotal_complete':complete,'charges':charge_results,'before_tax':money(before_tax),'tax':money(tax_total) if taxes and tax_complete else None,'conditional_total':money(payable),'currency':currency,'supplier_currency':offer.currency,'buyer_assumptions':assumptions.model_dump() if assumptions else None,'unknowns':list(dict.fromkeys(unknowns)),'flags':flags,'questions':list(dict.fromkeys([f['question'] for f in flags if f.get('question')]+[text for text in unknowns if text != zero_tax_basis_note])),'benchmarks':benchmark_results,'benchmark_status':benchmark_status,'commercial_action':'HOLD' if unknowns else 'NEGOTIATE' if flags else 'APPROVE','buyer_authority':'APPROVE recommends buyer approval; no award, purchase or supplier message is executed.'}


def analyse_offer(offer: CommercialOffer, benchmarks: list[dict] | None = None, *, as_of=None, validity=None, financial_source_contexts=None, source_context=None, review_pages=None) -> dict:
    """Calculate an offer; native publishers supply resolved context or {}.

    Omitting context is arithmetic-only use, not native financial authority.
    """
    try:
        for value in [offer.quoted_subtotal, offer.quoted_grand_total,
                      *(v for line in offer.lines for v in (line.unit_rate, line.quoted_total, line.quantity, line.duration)),
                      *(v for charge in offer.charges for v in (charge.amount, charge.percent))]:
            if value is not None:
                admitted(Decimal(value))
        with financial_context():
            return _analyse_offer(offer, benchmarks, as_of=as_of, validity=validity, financial_source_contexts=financial_source_contexts, source_context=source_context, review_pages=review_pages)
    except MoneyPrecision as exc:
        reason = str(exc)
        return {'validity': validity or quotation_validity({'commercial': offer.model_dump()}, as_of=as_of),
                'lines': [{**line.model_dump(), 'calculated_total':None, 'formula':None,
                           'state':'Unsupported monetary precision'} for line in offer.lines],
                'category_totals':{}, 'known_subtotal':None, 'quoted_total_basis':offer.quoted_total_basis,
                'quoted_subtotal':offer.quoted_subtotal, 'subtotal_complete':False,
                'charges':[{**charge.model_dump(), 'calculated_amount':None} for charge in offer.charges],
                'before_tax':None, 'tax':None, 'conditional_total':None, 'currency':offer.currency,
                'supplier_currency':offer.currency,
                'buyer_assumptions':offer.buyer_assumptions.model_dump() if offer.buyer_assumptions else None,
                'unknowns':list(dict.fromkeys([*offer.unresolved, reason])), 'flags':[], 'questions':[reason],
                'benchmarks':[], 'benchmark_status':'No verified comparable benchmark available',
                'commercial_action':'HOLD',
                'buyer_authority':'APPROVE recommends buyer approval; no award, purchase or supplier message is executed.'}
