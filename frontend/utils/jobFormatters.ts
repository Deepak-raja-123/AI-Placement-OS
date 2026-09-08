const indianCurrency = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
});

export function formatJobSalary(min?: number, max?: number, currency = 'INR'): string {
  const hasMin = typeof min === 'number' && min > 0;
  const hasMax = typeof max === 'number' && max > 0;

  if (currency !== 'INR') return `Salary disclosed in ${currency}`;

  if (hasMin && hasMax) {
    return `${indianCurrency.format(min)} - ${indianCurrency.format(max)}`;
  }
  if (hasMin) return `${indianCurrency.format(min)}+`;
  if (hasMax) return `Up to ${indianCurrency.format(max)}`;
  return 'Salary not disclosed';
}

export function formatJobLabel(value?: string): string {
  if (!value) return '';
  return value
    .replace(/[_-]+/g, ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase())
    .replace(/\bFull Time\b/i, 'Full-time')
    .replace(/\bPart Time\b/i, 'Part-time');
}