// Exact Money inputs have at most 100 characters. Keep all supported fractional
// digits visible here, including differences hidden by the cent display.
const amounts = new Intl.NumberFormat('en-AE', {maximumFractionDigits: 100});
const bases = {before_tax: 'before tax', including_tax: 'including tax', unknown: 'tax basis unstated'};

function decimalIdentity(amount) {
  const text = String(amount);
  // Native Decimal serialization can emit scientific strings for tiny totals.
  const match = /^([+-]?)([0-9]+)(?:\.([0-9]+))?(?:[eE]([+-]?[0-9]+))?$/.exec(text);
  if (!match) return text; // Preserve as-stored legacy values; never infer lost digits.
  const fraction = (match[3] || '').replace(/0+$/, '');
  const coefficient = (match[2] + fraction).replace(/^0+/, '');
  if (!coefficient) return '0';
  const digits = coefficient.replace(/0+$/, '');
  const exponent = BigInt(match[4] || '0') - BigInt(fraction.length) + BigInt(coefficient.length - digits.length);
  return `${match[1] === '-' ? '-' : ''}${digits}e${exponent}`;
}

function quotedTotal(quote) {
  const amount = quote.commercial?.quoted_grand_total ?? quote.quoted_grand_total;
  if (amount == null) return null;
  const currency = quote.currency === 'UNKNOWN' ? null : quote.currency;
  const basis = quote.commercial?.quoted_total_basis ?? quote.quoted_total_basis ?? 'unknown';
  const identity = decimalIdentity(amount);
  const formatted = amounts.format(amount);
  // Intl has a finite display range. Retain exact native/legacy text if it
  // would round a value or show infinity, rather than hide a real change.
  return {identity, amount: decimalIdentity(formatted.replaceAll(',', '')) === identity ? formatted : String(amount), currency, basis};
}

export function quotedTotalChange(latest, prior) {
  if (!prior) return null;
  const before = quotedTotal(prior);
  const after = quotedTotal(latest);
  if (!before && !after) return null;
  if (before && after && before.identity === after.identity && before.currency === after.currency &&
      before.basis === after.basis) return null;
  const showBasis = Boolean(before && after && before.basis !== after.basis);
  const format = total => {
    if (!total) return 'Unstated';
    const value = total.currency ? `${total.currency} ${total.amount}` : `${total.amount} (currency unstated)`;
    return showBasis ? `${value} (${bases[total.basis] || bases.unknown})` : value;
  };
  return `${format(before)} → ${format(after)}`;
}
