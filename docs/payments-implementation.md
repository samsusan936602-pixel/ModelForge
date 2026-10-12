# Payment integration status

The merchant confirmed USD, zero tax, standard shipping $7.99 (free at $75),
and express shipping $14.99. The final supplied brief selects a custom card
form; Accept.js sends card data directly to the gateway and our API receives
only opaqueData. This is the custom-form SAQ A-EP integration, not Accept Hosted.
The gateway is necessarily identifiable in browser networking/source.

## Implementation

- Node 24+ service (built-in SQLite), one service process, listening on loopback 3107.
- Database and minimal event log outside release directory, under /var/lib/modelforge.
- Integer-cent catalog pricing; no client amounts accepted; SKU and variant validation.
- Unique invoice/reference, 15-minute checkout expiry, hashed bearer order tokens.
- Persist processing state before charge request. No automatic charge retries after timeout.
- Raw-body HMAC-SHA512 verification using the literal Signature Key string.
  Actual gateway ping matched string encoding, not binary hex decoding.
- Durable webhook deduplication queue; transaction details verify invoice and amount.
- API response approval alone is pendingVerification until details confirm capture.
- Optional Brevo merchant notifications retry independently from payment processing.
- Old mock createOrder and query-string success bypass removed.
- This task does not implement account registration, contact, or newsletter backends.

## Verification performed locally

### Recovery/CSP correction, 2026-09-14

- Gateway E00003/E00007 without a transaction response are classified as definitive
  pre-transaction failures. Unrecognized errors and timeouts remain pendingVerification.
- A browser restored in created state resumes the same reference/token. It rechecks
  the server before attempting payment and never creates a second order for recovery.
- Expired, unsubmitted sessions return to checkout; in-flight payments stay locked.
- Production checkout now sends CSP, including SDK self-check connections to
  js.authorize.net and tokenization connections to api2.authorize.net.
- Deployed frontend cache version payments-2. Public CSP and health verified;
  browser reports no console errors after reload. Local regression suite: 27 passed.
- No live card data or charge was submitted in this correction.

Run `node --test tests/*.test.js` and `node --check server/http.cjs`.
Tests exercise price tampering, invalid quantities/options, US address errors,
signature body/case variations, order authorization, webhook deduplication,
charge concurrency, expiry, lost responses and amount mismatch.
No real or test card data is submitted to the production gateway by these tests.

## Deployment record — 2026-09-14

- Deployed via authenticated Alibaba Workbench to 47.85.63.46.
- Backup: /root/modelforge-backups/payment-predeploy-20260914-193347.
- Release: /opt/modelforge/releases/payment-20260914.
- Dedicated Node v24.21.0; original server Node 20 retained.
- modelforge-payments systemd service, loopback port 3107.
- Existing keys used by explicit merchant instruction, payment flag enabled.
- Gateway webhook 5613f606-9c4f-4bb0-aa1e-3874dca445b7 active, all six events.
- Gateway-originated ping returned 200 after signature encoding correction.
- Public health 200, checkout 200, order creation 201, unsigned webhook 401,
  old Stripe endpoint 404. Test order MFf44d35451fa45d1750 remains uncharged.
- Browser shop/cart/checkout navigation works, no reported console errors.
- No card token, authorization, capture, settlement or bank deposit was tested.
- Merchant Interface-only CNP and required-field settings remain unverified.

## Catalog update — 2026-10-09

- Updated PT-005, PT-033, PT-049, PT-058 and PT-059 from USD 55 to USD 75.
- Updated PT-053, PT-061 and PT-080 from USD 65 to USD 79.
- Removed PT-059's obsolete USD 70 compare-at price; other products unchanged.
- Updated both public and payment-service catalogs through Workbench; restarted
  modelforge-payments to load the new prices. Existing order totals were not edited.
- Saved-cart prices now refresh from the current catalog. HTML asset references
  use prices-20261009 to avoid cached catalog/cart code.
- Backup: /root/modelforge-backups/prices-20261009-p5mgwxbb (manifest.json maps originals).
- Verified eight server-side quotes, eight public catalog prices, updated page
  asset references, live cart refresh code and healthy API. Local suite: 29 passed.
- Final browser screenshot attempt timed out; no new visual proof was captured.

## Deployment procedure

1. Inspect live virtual host, server Node version and existing services; do not
   modify other websites on the shared instance.
2. Back up the current site and its nginx configuration to a dated root-only
   backup directory. Keep the database outside both old and new release roots.
3. Require Node >=24. Create modelforge service user and /var/lib/modelforge
   mode 0700. Install server/ and the matching assets/js/data.js under a versioned
   /opt/modelforge release, then link /opt/modelforge/current.
4. Securely populate /etc/modelforge/payments.env (root-readable 0600) from the
   example. Do not copy credentials into repository, web root or shell history.
5. Rotate the signature key in Merchant Interface as requested; obtain the new
   key securely and update the environment. API credentials alone cannot complete
   account-owner verification for this rotation.
6. Install service unit, keep PAYMENTS_ENABLED=false, validate health and signed
   webhook using a controlled synthetic event. Test gateway-originated webhook
   ping too: a local HMAC roundtrip alone does not prove signature compatibility.
7. Register only this site's webhook with the six event types in the brief.
   Inspect processing/required form fields and CNP permissions in Merchant Interface.
8. Include deploy/nginx/payments-locations.conf inside only this domain's TLS
   block, run nginx -t, reload, then deploy matching frontend.
9. Verify browser SDK loads and page behaves without submitting a card; run
   real end-to-end authorization only with a separately authorized merchant test.
10. Enable payments after all live prerequisites pass. Confirm HTTPS, health,
    signature rejection, order privacy and absent Stripe routes. Restore any
    temporary SSH allowlists created during deployment (none created so far).

## Pending concerns

- Public SSH remains unavailable; Workbench was used for deployment.
- Local browser checks passed at 1280x900 and 390x844: forged query-string success
  blocked, express shipping $14.99, billing toggle, disabled-service dialog and no
  runtime errors/overflow. The SDK was stubbed; production tokenization is untested.
- New order with no transaction ID after a network timeout relies on gateway
  webhook reconciliation. If no webhook arrives, merchant review is required;
  customers are instructed not to submit another payment.
- Inventory is the existing catalog's availability flag, not quantitative stock.
- Partial refund event currently reports refund-processing state, not a cumulative
  refunded-dollar balance. Order total remains the original order amount.
- Authorized, captured-pending-settlement, settled and bank deposit are distinct.
  No bank deposit or paid transaction has been verified.
