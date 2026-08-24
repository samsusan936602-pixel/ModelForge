# Payment Marks Optimization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace approximate payment artwork with local maintained SVG marks and apply the approved ModelForge industrial-plate treatment to the footer and checkout.

**Architecture:** Keep payment assets in one local `assets/images/payment-icons/` directory and reference them with normal `<img>` elements from the shared footer renderer and checkout HTML. CSS owns the industrial plate, optical sizing, active state, and responsive `4 + 3` wrap; JavaScript payment behavior remains unchanged.

**Tech Stack:** HTML5, CSS3, Vanilla JavaScript, Node.js built-in test runner, Playwright CLI.

---

## File Structure

- Create `assets/images/payment-icons/*.svg`: seven maintained payment-brand assets.
- Create `assets/images/payment-icons/LICENSE`: upstream MIT license notice.
- Create `assets/images/payment-icons/SOURCE.md`: provenance and upstream mapping.
- Create `tests/payment-marks.test.js`: static regression coverage for assets and markup.
- Modify `assets/js/app.js`: shared footer payment-mark markup.
- Modify `assets/css/components.css`: footer industrial plates and mobile wrap.
- Modify `checkout.html`: maintained checkout payment marks.
- Modify `assets/css/pages.css`: checkout mark grouping and selected state.

### Task 1: Add Payment-Mark Regression Tests

**Files:**
- Create: `tests/payment-marks.test.js`

- [ ] **Step 1: Write the failing tests**

```js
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
    assert.match(appJS, new RegExp(`assets/images/payment-icons/${icon.replace('.', '\\.')}`));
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
```

- [ ] **Step 2: Run tests and verify RED**

Run:

```powershell
node --test tests/payment-marks.test.js
```

Expected: FAIL because `assets/images/payment-icons/` and the new markup classes do not exist.

### Task 2: Add Maintained Local SVG Assets

**Files:**
- Create: `assets/images/payment-icons/visa.svg`
- Create: `assets/images/payment-icons/master.svg`
- Create: `assets/images/payment-icons/american_express.svg`
- Create: `assets/images/payment-icons/paypal.svg`
- Create: `assets/images/payment-icons/apple_pay.svg`
- Create: `assets/images/payment-icons/google_pay.svg`
- Create: `assets/images/payment-icons/shopify_pay.svg`
- Create: `assets/images/payment-icons/LICENSE`
- Create: `assets/images/payment-icons/SOURCE.md`

- [ ] **Step 1: Copy the approved upstream SVG assets**

```powershell
$source = 'output\playwright\payment-audit-2026-07-23\payment-icons-source\app\assets\images\payment_icons'
$target = 'assets\images\payment-icons'
New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item "$source\visa.svg" "$target\visa.svg"
Copy-Item "$source\master.svg" "$target\master.svg"
Copy-Item "$source\american_express.svg" "$target\american_express.svg"
Copy-Item "$source\paypal.svg" "$target\paypal.svg"
Copy-Item "$source\apple_pay.svg" "$target\apple_pay.svg"
Copy-Item "$source\google_pay.svg" "$target\google_pay.svg"
Copy-Item "$source\shopify_pay.svg" "$target\shopify_pay.svg"
Copy-Item 'output\playwright\payment-audit-2026-07-23\payment-icons-source\MIT-LICENSE' "$target\LICENSE"
```

- [ ] **Step 2: Record source provenance**

Create `assets/images/payment-icons/SOURCE.md` with:

```markdown
# Payment icon sources

The SVG files in this directory come from
[`activemerchant/payment_icons`](https://github.com/activemerchant/payment_icons),
a payment-icon library extracted from Shopify.

Upstream paths: `app/assets/images/payment_icons/<name>.svg`.
Retrieved: 2026-07-23.
License: MIT; see `LICENSE`.
```

- [ ] **Step 3: Run the asset test**

Run:

```powershell
node --test tests/payment-marks.test.js
```

Expected: the asset-presence test passes; markup and CSS tests still fail.

### Task 3: Replace Footer Inline Drawings

**Files:**
- Modify: `assets/js/app.js`
- Modify: `assets/css/components.css`

- [ ] **Step 1: Replace the seven inline SVG strings**

Use this structure for each mark in `getFooter()`:

```js
'        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/visa.svg" alt="Visa" loading="lazy" width="38" height="24"></span>',
```

Repeat with the exact file and accessible name mappings:

```text
visa.svg → Visa
master.svg → Mastercard
american_express.svg → American Express
paypal.svg → PayPal
apple_pay.svg → Apple Pay
google_pay.svg → Google Pay
shopify_pay.svg → Shop Pay
```

- [ ] **Step 2: Implement industrial-plate styles**

Replace the current payment icon rules with:

```css
.payment-icons {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
  flex-wrap: nowrap;
}
.payment-icon-frame {
  width: 52px;
  height: 36px;
  flex: 0 0 52px;
  display: grid;
  place-items: center;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: linear-gradient(180deg, var(--bg-elevated), var(--bg-card));
}
.payment-icon {
  display: block;
  width: 42px;
  height: 26px;
  object-fit: contain;
}
```

Add at `max-width: 768px`:

```css
.payment-icons { width: 100%; justify-content: center; }
```

Add at `max-width: 480px`:

```css
.payment-icons {
  max-width: 226px;
  margin-inline: auto;
  flex-wrap: wrap;
}
```

- [ ] **Step 3: Run tests**

Run:

```powershell
node --test tests/payment-marks.test.js
```

Expected: footer markup and CSS tests pass; checkout test still fails.

### Task 4: Update Checkout Payment Marks

**Files:**
- Modify: `checkout.html`
- Modify: `assets/css/pages.css`

- [ ] **Step 1: Replace approximate checkout SVGs**

Use this markup inside the existing three `.payment-method` cards:

```html
<span class="payment-method-marks payment-method-marks--cards" aria-hidden="true">
  <img src="assets/images/payment-icons/visa.svg" alt="">
  <img src="assets/images/payment-icons/master.svg" alt="">
  <img src="assets/images/payment-icons/american_express.svg" alt="">
</span>
<span class="payment-method-label">Credit Card</span>
```

```html
<img class="payment-method-mark" src="assets/images/payment-icons/paypal.svg" alt="" aria-hidden="true">
<span class="payment-method-label">PayPal</span>
```

```html
<img class="payment-method-mark" src="assets/images/payment-icons/apple_pay.svg" alt="" aria-hidden="true">
<span class="payment-method-label">Apple Pay</span>
```

- [ ] **Step 2: Add optical sizing and selected indicator**

Use:

```css
.payment-method {
  position: relative;
  min-height: 96px;
  justify-content: center;
}
.payment-method.active::after {
  content: '';
  position: absolute;
  top: 10px;
  right: 10px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--accent);
}
.payment-method-mark {
  display: block;
  width: auto;
  height: 28px;
  object-fit: contain;
}
.payment-method-marks {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  min-height: 32px;
}
.payment-method-marks--cards img {
  display: block;
  width: 34px;
  height: auto;
}
```

- [ ] **Step 3: Run payment-mark tests**

Run:

```powershell
node --test tests/payment-marks.test.js
```

Expected: 4 tests pass.

### Task 5: Run Full Regression and Browser Verification

**Files:**
- Verify: `tests/*.test.js`
- Capture: `output/playwright/payment-audit-2026-07-23/`

- [ ] **Step 1: Run all Node tests**

Run:

```powershell
node --test tests/*.test.js
```

Expected: all tests pass with zero failures.

- [ ] **Step 2: Verify desktop and mobile footer**

Use Playwright session `payment-audit` at:

```text
http://127.0.0.1:4173/index.html
```

Capture 1440 × 1100 and 390 × 844 screenshots after scrolling to the footer. Verify all seven SVG requests return 200, the desktop row is unbroken, and mobile wraps as centered `4 + 3`.

- [ ] **Step 3: Verify checkout payment state**

Seed a realistic cart, complete checkout information and shipping, and capture Payment at 1440 × 1000 and 390 × 844. Verify Credit Card shows all three card brands, PayPal and Apple Pay remain recognizable, method selection works, and the accessibility snapshot still exposes three named radios.

- [ ] **Step 4: Check console and network**

Run:

```powershell
npx --yes --package @playwright/cli playwright-cli --session payment-audit console error
npx --yes --package @playwright/cli playwright-cli --session payment-audit network
```

Expected: no payment-asset 404 responses and no new JavaScript errors.

- [ ] **Step 5: Review the scoped diff**

Run:

```powershell
git diff -- assets/js/app.js assets/css/components.css checkout.html assets/css/pages.css tests/payment-marks.test.js assets/images/payment-icons docs/plans/2026-07-23-payment-marks-design.md docs/superpowers/plans/2026-07-23-payment-marks.md
```

Expected: only the approved payment-mark implementation, tests, assets, and documentation appear.
