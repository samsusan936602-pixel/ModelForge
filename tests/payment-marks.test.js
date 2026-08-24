const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const ROOT = path.resolve(__dirname, '..');
const ICON_DIR = path.join(ROOT, 'assets', 'images', 'payment-icons');
const ICONS = [
  'visa.svg',
  'master.svg',
  'american_express.svg',
  'paypal.svg',
  'apple_pay.svg',
  'google_pay.svg',
  'shopify_pay.svg'
];

function read(relativePath) {
  return fs.readFileSync(path.join(ROOT, relativePath), 'utf8');
}

test('all approved local payment SVG assets are present', () => {
  for (const icon of ICONS) {
    const markup = fs.readFileSync(path.join(ICON_DIR, icon), 'utf8');
    assert.match(markup, /<svg\b/i, `${icon} must be an SVG`);
    assert.doesNotMatch(markup, /<script\b/i, `${icon} must not contain scripts`);
  }
});

test('shared footer uses local payment assets instead of inline payment drawings', () => {
  const appJS = read('assets/js/app.js');

  for (const icon of ICONS) {
    assert.match(
      appJS,
      new RegExp(`assets/images/payment-icons/${icon.replace('.', '\\.')}`)
    );
  }
  assert.doesNotMatch(appJS, /<svg class="payment-icon"/);
  assert.match(appJS, /class="payment-icon-frame"/);
});

test('checkout credit card method shows Visa, Mastercard, and American Express', () => {
  const html = read('checkout.html');

  assert.match(html, /payment-method-marks--cards/);
  assert.match(html, /payment-icons\/visa\.svg/);
  assert.match(html, /payment-icons\/master\.svg/);
  assert.match(html, /payment-icons\/american_express\.svg/);
  assert.match(html, /payment-icons\/paypal\.svg/);
  assert.match(html, /payment-icons\/apple_pay\.svg/);
});

test('footer styles define industrial plates and a four-item mobile wrap', () => {
  const css = read('assets/css/components.css');

  assert.match(css, /\.payment-icon-frame\s*\{/);
  assert.match(css, /max-width:\s*226px/);
  assert.match(css, /\.payment-icons\s*\{[\s\S]*flex-wrap:\s*nowrap/);
});
