// Display helpers. Money is always EUR — match backend BigDecimal semantics
// by formatting only, never rounding for logic.

export function formatEur(value: number): string {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'EUR',
    maximumFractionDigits: 0,
  }).format(value);
}
