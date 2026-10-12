const test = require('node:test');
const assert = require('node:assert/strict');
const { createHmac } = require('node:crypto');
const { mkdtempSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { quote, validateAddress, verifySignature, PaymentService } = require('../server/payments.cjs');
const { createServer } = require('../server/http.cjs');

const address = { firstName: 'Test', lastName: 'Buyer', address: '100 Main St', city: 'Pocatello', state: 'ID', zip: '83201', country: 'US' };
const input = { items: [{ productId: 'PT-001', quantity: 1 }], email: 'buyer@example.com', shippingMethod: 'standard', shipTo: address, billTo: address };
test('prices come from catalog; shipping threshold and tax use integer cents', () => {
  const q = quote({ items: [{ productId: 'PT-001', quantity: 1, price: 0.01 }], shippingMethod: 'standard' });
  assert.ok(q.subtotal > 1); assert.equal(q.tax, 0);
  assert.equal(q.total, q.subtotal + q.shipping);
  assert.equal(quote({ items: [{ productId: 'PT-001', quantity: 10 }], shippingMethod: 'standard' }).shipping, 0);
  assert.equal(quote({ ...input, shippingMethod: 'express' }).shipping, 1499);
});
test('unknown SKU, tampered variant and invalid quantities cannot be charged', () => {
  for (const item of [{ productId: 'missing', quantity: 1 }, { productId: 'PT-001', quantity: -1 }, { productId: 'PT-001', quantity: 1.5 }, { productId: 'PT-001', quantity: 1, variant: { name: 'fake', price: 1 } }]) {
    assert.throws(() => quote({ ...input, items: [item] }));
  }
});
test('address errors identify address fields rather than cart', () => {
  assert.throws(() => validateAddress({ ...address, state: 'Idaho' }, true), /two-letter/);
  assert.throws(() => validateAddress({ ...address, zip: '123' }, true), /ZIP/);
  assert.throws(() => validateAddress({ ...address, country: 'CA' }, true), /United States/);
  assert.equal(validateAddress({ ...address, country: 'CA', state: 'ON', zip: 'M5V 2T6' }, false).country, 'CA');
});
test('webhook verifies exact raw bytes and literal signature key, accepts digest case', () => {
  const key = 'ab'.repeat(64), body = Buffer.from('{"a":1}');
  const digest = createHmac('sha512', key).update(body).digest('hex');
  const wrongEncoding = createHmac('sha512', Buffer.from(key, 'hex')).update(body).digest('hex');
  assert.equal(verifySignature(body, 'sha512=' + wrongEncoding, key), false);
  assert.equal(verifySignature(body, 'sha512=' + digest, key), true);
  assert.equal(verifySignature(body, 'sha512=' + digest.toUpperCase(), key), true);
  assert.equal(verifySignature(Buffer.from('{"a": 1}'), 'sha512=' + digest, key), false);
  assert.equal(verifySignature(body, '', key), false);
});
function fixture(t, gateway) {
  const directory = mkdtempSync(join(tmpdir(), 'mf-payments-'));
  const service = new PaymentService({ directory, gateway });
  t.after(() => { service.close(); rmSync(directory, { recursive: true }); });
  return service;
}
const opaqueData = { dataDescriptor: 'COMMON.ACCEPT.INAPP.PAYMENT', dataValue: 'test-nonce' };
test('definitive schema rejection is retryable but ambiguous errors remain locked', async t => {
  for (const [code, expected] of [['E00003', 'error'], ['E00007', 'error'], ['E00001', 'pendingVerification']]) {
    let calls = 0;
    const s = fixture(t, async () => { calls++; return { messages: { resultCode: 'Error', message: [{ code }] } }; });
    const o = s.create(input);
    assert.equal((await s.pay(o.reference, o.token, opaqueData)).status, expected);
    await s.pay(o.reference, o.token, opaqueData);
    assert.equal(calls, 1);
  }
});
test('resuming a created order keeps the same reference and does not create a second order', async t => {
  let calls = 0;
  const s = fixture(t, async () => { calls++; return { transactionResponse: { responseCode: '2' } }; });
  const o = s.create(input);
  assert.equal(s.view(s.get(o.reference, o.token)).status, 'created');
  assert.equal((await s.pay(o.reference, o.token, opaqueData)).status, 'declined');
  assert.equal(s.db.prepare('SELECT COUNT(*) AS n FROM orders').get().n, 1);
  assert.equal(calls, 1);
});
test('concurrent and repeated pay requests cause exactly one charge', async t => {
  let calls = 0, release;
  const service = fixture(t, async (operation, request) => {
    if (operation === 'createTransactionRequest') { calls++; await new Promise(r => { release = r; }); return { transactionResponse: { responseCode: '1', transId: '123' } }; }
    return { transaction: { transId: '123', order: { invoiceNumber: reference }, authAmount: total / 100, transactionStatus: 'capturedPendingSettlement', responseCode: 1 } };
  });
  const { reference, token, total } = service.create(input);
  const first = service.pay(reference, token, opaqueData);
  assert.equal((await service.pay(reference, token, opaqueData)).status, 'processing');
  release();
  assert.equal((await first).status, 'capturedPendingSettlement');
  await service.pay(reference, token, opaqueData);
  assert.equal(calls, 1);
});
test('gateway timeout remains unresolved and cannot trigger a second charge', async t => {
  let calls = 0;
  const s = fixture(t, async () => { calls++; throw new Error('timeout'); });
  const o = s.create(input);
  assert.equal((await s.pay(o.reference, o.token, opaqueData)).status, 'pendingVerification');
  await s.pay(o.reference, o.token, opaqueData); assert.equal(calls, 1);
});
test('expired sessions and wrong order tokens are rejected before a charge', async t => {
  const s = fixture(t, async () => { throw new Error('must not call'); });
  const o = s.create(input);
  assert.throws(() => s.get(o.reference, 'wrong'), /not found/);
  s.db.prepare('UPDATE orders SET expires = 0 WHERE reference = ?').run(o.reference);
  assert.equal(s.view(s.get(o.reference, o.token)).status, 'expired');
  await assert.rejects(() => s.pay(o.reference, o.token, opaqueData), /expired/);
});
test('approved response cannot confirm an order with mismatched transaction amount', async t => {
  const s = fixture(t, async operation => operation === 'createTransactionRequest'
    ? { transactionResponse: { responseCode: '1', transId: '345' } }
    : { transaction: { transId: '345', order: { invoiceNumber: o.reference }, authAmount: '0.01', transactionStatus: 'capturedPendingSettlement' } });
  const o = s.create(input);
  assert.equal((await s.pay(o.reference, o.token, opaqueData)).status, 'pendingVerification');
});

test('HTTP endpoints require origin, protect orders, and validate raw webhook signatures', async t => {
  const service = fixture(t, async () => ({}));
  const key = 'ab'.repeat(64);
  const server = createServer({ service, env: { SITE_URL: 'https://example.com', PAYMENTS_ENABLED: 'true', AUTHORIZENET_WEBHOOK_SIGNATURE_KEY: key } });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  t.after(() => new Promise(r => server.close(r)));
  const base = 'http://127.0.0.1:' + server.address().port;
  assert.equal((await fetch(base + '/api/health')).status, 200);
  assert.equal((await fetch(base + '/api/stripe/webhook', { method: 'POST' })).status, 404);
  assert.equal((await fetch(base + '/api/payments/orders', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(input) })).status, 403);
  const headers = { 'Content-Type': 'application/json', Origin: 'https://example.com' };
  const created = await fetch(base + '/api/payments/orders', { method: 'POST', headers, body: JSON.stringify(input) });
  assert.equal(created.status, 201); const o = await created.json();
  assert.equal((await fetch(base + '/api/payments/orders/' + o.reference)).status, 404);
  assert.equal((await fetch(base + '/api/payments/orders/' + o.reference, { headers: { Authorization: 'Bearer ' + o.token } })).status, 200);
  const body = JSON.stringify({ notificationId: 'test-notification', eventType: 'net.authorize.payment.authcapture.created', payload: { id: '123' } });
  assert.equal((await fetch(base + '/api/payments/webhook', { method: 'POST', headers, body })).status, 401);
  headers['X-ANET-Signature'] = 'sha512=' + createHmac('sha512', key).update(body).digest('hex');
  for (let i = 0; i < 2; i++) assert.equal((await fetch(base + '/api/payments/webhook', { method: 'POST', headers, body })).status, 200);
  assert.equal(service.db.prepare('SELECT COUNT(*) AS n FROM events').get().n, 1);
  assert.equal(service.lookup(o.reference).status, 'created');
  assert.equal((await fetch(base + '/api/payments/pay', { method: 'POST', headers, body: JSON.stringify({ reference: o.reference, cardNumber: 'DO-NOT-ACCEPT' }) })).status, 400);
});

test('signed webhook updates an unresolved payment only after transaction details match', async t => {
  let o;
  const service = fixture(t, async op => {
    if (op === 'createTransactionRequest') throw new Error('Connection lost after submission');
    return { transaction: { transId: '789', order: { invoiceNumber: o.reference }, authAmount: o.total / 100, transactionStatus: 'capturedPendingSettlement', responseCode: 1 } };
  });
  o = service.create(input);
  await service.pay(o.reference, o.token, opaqueData);
  service.enqueue(Buffer.from(JSON.stringify({ notificationId: 'event-2', eventType: 'net.authorize.payment.authcapture.created', payload: { id: '789' } })));
  await service.work();
  assert.equal(service.lookup(o.reference).status, 'capturedPendingSettlement');
  assert.equal(service.lookup(o.reference).transactionId, '789');
});
