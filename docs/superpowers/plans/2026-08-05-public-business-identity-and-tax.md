# Public Business Identity And Tax Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace public Colorado/ModelForge LLC identity details with PEREVA MERCANTILE LLC's approved Idaho information and remove the static fixed-tax calculation.

**Architecture:** Keep ModelForge as the storefront brand. The shared footer remains the short legal disclosure; About and Contact hold the complete public business record; policies hold the legal entity, support, domain, and jurisdiction language. Cart remains the source of summary totals, but tax becomes a zero-value placeholder until a payment processor supplies address-based tax.

**Tech Stack:** HTML5, CSS3, Vanilla JavaScript, Node.js built-in test runner.

---

### Task 1: Define the regression contract

**Files:**
- Create: `tests/public-business-identity.test.js`
- Test: `tests/public-business-identity.test.js`

- [ ] **Step 1: Write the failing test**

```js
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
  assert.match(checkoutHTML, /Taxes calculated at order confirmation/);
  assert.match(cartHTML, /Taxes calculated at order confirmation/);
  assert.doesNotMatch(`${cartJS}\n${checkoutHTML}\n${cartHTML}`, /CO 2\.9%|Colorado state tax|value="CO"/i);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `node --test tests/public-business-identity.test.js`

Expected: FAIL because the current site still contains the retired company, support email, domain, Colorado location, and fixed 2.9% tax logic.

### Task 2: Replace the public entity and contact record

**Files:**
- Modify: `assets/js/app.js`
- Modify: `about.html`
- Modify: `contact.html`
- Modify: `robots.txt`
- Modify: `sitemap.xml`
- Modify: `HANDOVER.md`
- Modify: `AGENTS.md`
- Test: `tests/public-business-identity.test.js`

- [ ] **Step 1: Update the shared footer**

Replace the current footer copyright paragraph with:

```js
'      <p>&copy; 2026 ModelForge. Operated by PEREVA MERCANTILE LLC · Pocatello, Idaho, USA. All rights reserved.</p>',
```

- [ ] **Step 2: Update visible About and Contact disclosures**

Use the existing page card/layout styles to show exactly these public fields: `PEREVA MERCANTILE LLC`, `343 N 4th Ave Suite 332, Pocatello, ID 83201, USA`, `Bannock County, Idaho`, `support@perevamercantile.com`, and `perevamercantile.com`. Keep ModelForge as the brand heading and do not add personal or tax-identifier data.

- [ ] **Step 3: Update public-domain metadata and maintenance references**

Replace `modelforge.com` with `perevamercantile.com` in `robots.txt`, `sitemap.xml`, `HANDOVER.md`, and `AGENTS.md`. Replace the company/location/tax summary in the project-maintenance documents with PEREVA MERCANTILE LLC, Pocatello, Idaho, and address-based tax calculation by the future payment processor.

- [ ] **Step 4: Run identity test to verify this portion passes**

Run: `node --test tests/public-business-identity.test.js`

Expected: The identity assertion can no longer find retired entity, domain, address, or email references in the in-scope files; the tax assertion may still fail until Task 4.

### Task 3: Reconcile policy language and jurisdiction

**Files:**
- Modify: `policies/accessibility.html`
- Modify: `policies/cookie-policy.html`
- Modify: `policies/do-not-sell.html`
- Modify: `policies/faq.html`
- Modify: `policies/privacy.html`
- Modify: `policies/refund-policy.html`
- Modify: `policies/returns.html`
- Modify: `policies/shipping.html`
- Modify: `policies/terms.html`
- Modify: `policies/warranty.html`
- Test: `tests/public-business-identity.test.js`

- [ ] **Step 1: Apply entity, address, support, and domain replacements**

Replace each policy's `ModelForge LLC` legal entity with `PEREVA MERCANTILE LLC`, replace `support@modelforge.com` with `support@perevamercantile.com`, replace `modelforge.com` with `perevamercantile.com`, and replace the Denver/Colorado contact address with `343 N 4th Ave Suite 332, Pocatello, ID 83201, USA`.

- [ ] **Step 2: Replace Colorado-only legal wording**

In `policies/terms.html`, replace the governing-law and venue paragraphs with language stating that the Terms are governed by Idaho law and disputes are resolved in state or federal courts located in Bannock County, Idaho. In `policies/privacy.html` and `policies/do-not-sell.html`, remove Colorado Privacy Act-specific claims while retaining CCPA and broadly applicable U.S. privacy-law language.

- [ ] **Step 3: Preserve customer-facing policies**

Do not change the seven-day return window, prohibited-product policy, free-shipping threshold, or ModelForge product-brand references.

- [ ] **Step 4: Run identity test to verify policy cleanup passes**

Run: `node --test tests/public-business-identity.test.js`

Expected: PASS for public entity identity after every policy is updated; the tax test may still fail until Task 4.

### Task 4: Remove the static tax calculation and Colorado checkout defaults

**Files:**
- Modify: `assets/js/cart.js`
- Modify: `cart.html`
- Modify: `checkout.html`
- Test: `tests/public-business-identity.test.js`

- [ ] **Step 1: Make the failing tax test pass**

Replace the tax function with the exact temporary implementation:

```js
function tax() {
  return 0;
}
```

Leave `total()` as `subtotal() + shipping() + tax()` so the future processor can replace this one source cleanly.

- [ ] **Step 2: Use neutral tax labels and remove the state default**

Replace both `Tax (CO 2.9%)` labels with `Taxes calculated at order confirmation`. Change the checkout state input from `value="CO"` to an empty field with an `aria-label="State or province"` and a neutral `placeholder="State / Province"`.

- [ ] **Step 3: Run the focused test to verify it passes**

Run: `node --test tests/public-business-identity.test.js`

Expected: PASS with a zero tax function, no fixed-tax labels, and no Colorado state default.

### Task 5: Complete regression and syntax verification

**Files:**
- Modify: `tests/public-business-identity.test.js`
- Test: `tests/*.test.js`

- [ ] **Step 1: Run the full static test suite**

Run: `node --test --test-reporter=spec tests/*.test.js`

Expected: All public business identity, tax, and existing payment-mark tests pass.

- [ ] **Step 2: Run JavaScript syntax checks**

Run: `node --check assets/js/app.js; node --check assets/js/cart.js; node --check assets/js/checkout.js`

Expected: Each command exits with code 0 and reports no syntax errors.

- [ ] **Step 3: Scan for prohibited legacy public details**

Run: `rg -n -i --glob '*.html' --glob '*.js' --glob '*.xml' --glob '*.txt' 'ModelForge LLC|support@modelforge\.com|Denver, Colorado|Colorado|CO 2\.9%|modelforge\.com' .`

Expected: No production-site matches. Historical design/plan documents may retain prior references as implementation history and are excluded from the public-site scan.
