// Token arithmetic stays exact; unknown components are never invented.
export const tokenFields = new Set([
  'input_units', 'output_units', 'reasoning_units', 'cached_input_units',
  'provider_total_units', 'reported_units', 'failed_units',
]);
export function tokenCount(value) {
  if (value == null) return null;
  if (typeof value === 'bigint' && value >= 0n) return value;
  if (typeof value === 'string' && /^(0|[1-9]\d*)$/.test(value)) return BigInt(value);
  // Safe pre-contract fixtures/cached responses remain readable; rounded numbers do not.
  if (typeof value === 'number' && Number.isSafeInteger(value) && value >= 0) return BigInt(value);
  throw new RangeError('Token count is not an exact nonnegative integer');
}
export function validateTokenCounts(value) {
  if (!value || typeof value !== 'object') return;
  for (const [key, item] of Object.entries(value)) {
    if (tokenFields.has(key)) tokenCount(item);
    else validateTokenCounts(item);
  }
}
export function tokenSubtotal(...values) {
  const known = values.map(tokenCount).filter(value => value !== null);
  return known.length ? known.reduce((total, value) => total + value, 0n) : null;
}
export function tokenDigits(value) {
  return tokenCount(value)?.toString() ?? null;
}
export function formatTokens(value, compact = false) {
  const count = tokenCount(value);
  if (count === null) return 'Not reported';
  return new Intl.NumberFormat('en-GB', {
    notation: compact && count >= 10000n ? 'compact' : 'standard',
    maximumFractionDigits: compact ? 2 : 0,
  }).format(count);
}
