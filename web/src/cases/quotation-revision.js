const amounts = new Intl.NumberFormat('en-AE', {maximumFractionDigits: 20});
const bases = {before_tax: 'before tax', including_tax: 'including tax', unknown: 'tax basis unstated'};

function quotedTotal(quote) {
  const amount = quote.commercial?.quoted_grand_total ?? quote.quoted_grand_total;
  if (amount == null) return null;
  const currency = quote.currency === 'UNKNOWN' ? null : quote.currency;
  const basis = quote.commercial?.quoted_total_basis ?? quote.quoted_total_basis ?? 'unknown';
  return {amount: amounts.format(amount), currency, basis};
}

export function quotedTotalChange(latest, prior) {
  if (!prior) return null;
  const before = quotedTotal(prior);
  const after = quotedTotal(latest);
  if (!before && !after) return null;
  if (before && after && before.amount === after.amount && before.currency === after.currency &&
      before.basis === after.basis) return null;
  const showBasis = Boolean(before && after && before.basis !== after.basis);
  const format = total => {
    if (!total) return 'Unstated';
    const value = total.currency ? `${total.currency} ${total.amount}` : `${total.amount} (currency unstated)`;
    return showBasis ? `${value} (${bases[total.basis] || bases.unknown})` : value;
  };
  return `${format(before)} → ${format(after)}`;
}
