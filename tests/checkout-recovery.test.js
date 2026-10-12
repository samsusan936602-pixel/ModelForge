const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');

function harness(status, payFailure = false) {
  const nodes = new Map();
  const node = id => {
    if (!nodes.has(id)) nodes.set(id, { value: '', checked: true, style: {}, dataset: {}, classList: { toggle() {} }, append() {}, querySelectorAll: () => [], querySelector: () => ({ onclick: null }), showModal() { this.open = true; }, close() { this.open = false; } });
    return nodes.get(id);
  };
  const order = { reference: 'MF012345678901234567', token: 'test-token', status, subtotal: 4900, shipping: 799, tax: 0, total: 5699 };
  let stored = JSON.stringify({ reference: order.reference, token: order.token });
  const calls = [];
  const ctx = {
    document: { getElementById: node, querySelector: () => node('button'), querySelectorAll: () => [], createElement: () => node(Symbol()), body: { append() {} } },
    Cart: { get: () => [{ productId: 'PT-001', name: 'Nipper', quantity: 1 }], subtotal: () => 49, shipping: () => 7.99, total: () => 56.99, clear() {}, getShippingMethod: () => 'standard' },
    sessionStorage: { getItem: () => stored, setItem: (_, value) => { stored = value; }, removeItem: () => { stored = null; } },
    location: {}, AbortSignal, setTimeout, clearTimeout,
    window: { Accept: { dispatchData: (_, cb) => cb({ messages: { resultCode: 'Ok' }, opaqueData: { dataDescriptor: 'COMMON.ACCEPT.INAPP.PAYMENT', dataValue: 'fake-test-nonce' } }) } },
    fetch: async (url, options) => {
      calls.push({ url, options });
      if (url.endsWith('/config')) return { ok: true, json: async () => ({ enabled: true }) };
      if (url.endsWith('/pay')) {
        if (payFailure) throw new Error('Connection lost');
        order.status = 'declined'; return { ok: true, json: async () => order };
      }
      if (url.endsWith('/orders')) throw new Error('Must resume existing order');
      return { ok: true, json: async () => order };
    }
  };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync('assets/js/checkout.js', 'utf8') + '\nglobalThis.checkout = Checkout;', ctx);
  return { ctx, node, order, calls, stored: () => stored };
}
const tick = () => new Promise(r => setImmediate(r));
test('reload of unsubmitted payment resumes same order and allows retry after decline', async () => {
  const h = harness('created'); h.ctx.checkout.init(); await tick();
  assert.equal(h.node('button').disabled, false);
  assert.equal(h.node('button').textContent, 'Continue payment');
  await h.ctx.checkout.placeOrder();
  const pay = h.calls.find(c => c.url.endsWith('/pay'));
  assert.equal(JSON.parse(pay.options.body).reference, h.order.reference);
  assert.equal(h.calls.some(c => c.url.endsWith('/orders')), false);
  assert.equal(h.stored(), null);
  assert.equal(h.node('button').disabled, false);
});
test('expired unsubmitted order can restart checkout', async () => {
  const h = harness('expired'); h.ctx.checkout.init(); await tick();
  assert.equal(h.stored(), null); assert.equal(h.node('button').disabled, false);
  assert.match(h.node('payment-dialog-message').textContent, /expired/);
});
test('status changed since reload does not submit a new payment', async () => {
  const h = harness('created'); h.ctx.checkout.init(); await tick();
  h.order.status = 'voided';
  await h.ctx.checkout.placeOrder();
  assert.equal(h.calls.some(c => c.url.endsWith('/pay')), false);
  assert.equal(h.node('button').disabled, true);
});
