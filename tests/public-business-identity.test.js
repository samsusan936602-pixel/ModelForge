const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const ROOT = path.resolve(__dirname, '..');
const read = relativePath => fs.readFileSync(path.join(ROOT, relativePath), 'utf8');
const PUBLIC_FILES = [
  'about.html', 'contact.html', 'checkout.html', 'cart.html', 'assets/js/app.js',
  'assets/js/cart.js', 'robots.txt', 'sitemap.xml',
  ...fs.readdirSync(path.join(ROOT, 'policies')).filter(name => name.endsWith('.html')).map(name => `policies/${name}`)
];

test('public business identity uses the approved Idaho operator details', () => {
  const combined = PUBLIC_FILES.map(read).join('\n');

  assert.match(combined, /PEREVA MERCANTILE LLC/);
  assert.match(combined, /support@perevamercantile\.com/);
  assert.match(combined, /perevamercantile\.com/);
  assert.match(combined, /Pocatello, ID 83201/);
  assert.doesNotMatch(combined, /ModelForge LLC|support@modelforge\.com|Denver, Colorado|modelforge\.com/i);
});

test('checkout no longer applies a fixed Colorado tax rate', () => {
  const cartJS = read('assets/js/cart.js');
  const checkoutHTML = read('checkout.html');
  const cartHTML = read('cart.html');

  assert.match(cartJS, /function tax\(\)\s*\{\s*return 0;\s*\}/);
  assert.match(checkoutHTML, /<span>Tax<\/span><span id="summary-tax">\$0\.00/);
  assert.match(cartHTML, /Taxes calculated at order confirmation/);
  assert.doesNotMatch(`${cartJS}\n${checkoutHTML}\n${cartHTML}`, /CO 2\.9%|Colorado state tax|value="CO"/i);
});
