'use strict';
const { DatabaseSync } = require('node:sqlite');
const { randomBytes, createHash, createHmac, timingSafeEqual } = require('node:crypto');
const { readFileSync, mkdirSync, chmodSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');
const context = vm.createContext({});
vm.runInContext(readFileSync(join(__dirname, '../assets/js/data.js'), 'utf8') + '\nglobalThis.catalog = PRODUCTS;', context);
const catalog = JSON.parse(JSON.stringify(context.catalog));
const states = new Set('AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(' '));
const hash = value => createHash('sha256').update(value).digest('hex');
class PublicError extends Error { constructor(message, status = 400) { super(message); this.status = status; } }
function text(value, name, max = 60) {
  if (typeof value !== 'string' || !value.trim() || value.length > max || /[\x00-\x1f<>]/.test(value)) throw new PublicError('Please enter a valid ' + name + '.');
  return value.trim();
}
function validateAddress(value, shipping) {
  if (!value || typeof value !== 'object') throw new PublicError('Please enter your address.');
  const result = {};
  for (const k of ['firstName', 'lastName', 'address', 'city', 'state', 'zip', 'country']) result[k] = text(value[k], k, k === 'zip' ? 20 : 60);
  result.country = result.country.toUpperCase(); result.state = result.state.toUpperCase();
  if (!/^[A-Z]{2}$/.test(result.country)) throw new PublicError('Please use a two-letter country code.');
  if (shipping && result.country !== 'US') throw new PublicError('Shipping address must be in the United States.');
  if (result.country === 'US') {
    if (!states.has(result.state)) throw new PublicError('Please use a valid two-letter US state abbreviation.');
    if (!/^\d{5}(-\d{4})?$/.test(result.zip)) throw new PublicError('Please enter a valid US ZIP code.');
  }
  return result;
}
function quote(input) {
  if (!Array.isArray(input.items) || input.items.length < 1 || input.items.length > 94) throw new PublicError('Please review your cart.');
  if (!['standard', 'express'].includes(input.shippingMethod)) throw new PublicError('Please select a shipping method.');
  const seen = new Set();
  const items = input.items.map(i => {
    const p = catalog.find(p => p.id === i.productId);
    if (!p || !p.stock || !Number.isInteger(i.quantity) || i.quantity < 1 || i.quantity > 99) throw new PublicError('Please review the items and quantities in your cart.');
    const variant = i.variant == null ? null : p.variants?.find(v => v.name === i.variant.name);
    if (i.variant != null && !variant) throw new PublicError('Please select a valid product option.');
    const identity = p.id + ':' + (variant?.name || '');
    if (seen.has(identity)) throw new PublicError('Please combine duplicate cart items.');
    seen.add(identity);
    return { productId: p.id, name: p.name, quantity: i.quantity, variant: variant?.name || null, unitPrice: Math.round((variant?.price ?? p.price) * 100) };
  });
  const subtotal = items.reduce((sum, i) => sum + i.quantity * i.unitPrice, 0);
  if (!Number.isSafeInteger(subtotal) || subtotal > 9999999) throw new PublicError('Please contact support for this order quantity.');
  const shipping = input.shippingMethod === 'express' ? 1499 : subtotal >= 7500 ? 0 : 799;
  return { items, shippingMethod: input.shippingMethod, subtotal, shipping, tax: 0, total: subtotal + shipping, currency: 'USD' };
}
function verifySignature(body, signature, key) {
  if (!/^[a-f\d]{128}$/i.test(key || '') || !/^sha512=[a-f\d]{128}$/i.test(signature || '')) return false;
  // Webhook ping verified against the literal Signature Key, not transaction-hash binary decoding.
  const digest = createHmac('sha512', key).update(body).digest();
  return timingSafeEqual(digest, Buffer.from(signature.slice(7), 'hex'));
}
function gatewayClient(env) {
  return async (operation, data) => {
    const response = await fetch('https://api.authorize.net/xml/v1/request.api', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(25000),
      body: JSON.stringify({ [operation]: { merchantAuthentication: { name: env.AUTHORIZENET_API_LOGIN_ID, transactionKey: env.AUTHORIZENET_TRANSACTION_KEY }, ...data } })
    });
    if (!response.ok) throw new Error('Payment service unavailable');
    const result = JSON.parse((await response.text()).replace(/^\uFEFF/, ''));
    // Never log gateway responses: transaction details can contain payment information.
    return result;
  };
}
class PaymentService {
  constructor({ directory, gateway }) {
    mkdirSync(directory, { recursive: true, mode: 0o700 });
    this.db = new DatabaseSync(join(directory, 'orders.sqlite'));
    chmodSync(join(directory, 'orders.sqlite'), 0o600);
    this.db.exec(`PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;
      CREATE TABLE IF NOT EXISTS orders (reference TEXT PRIMARY KEY, tokenHash TEXT NOT NULL, expires INTEGER NOT NULL, data TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, data TEXT NOT NULL, done INTEGER DEFAULT 0, attempts INTEGER DEFAULT 0);
      CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, data TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS notifications (id TEXT PRIMARY KEY, data TEXT NOT NULL, sent INTEGER DEFAULT 0);
    `);
    this.gateway = gateway;
    this.workerBusy = false;
    // A restart after request submission cannot safely retry a charge.
    for (const row of this.db.prepare('SELECT data FROM orders').all()) {
      const o = JSON.parse(row.data);
      if (o.status === 'processing') { o.status = 'pendingVerification'; this.save(o); }
    }
  }
  close() { this.db.close(); }
  create(input) {
    const q = quote(input);
    const email = text(input.email, 'email address', 254);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new PublicError('Please enter a valid email address.');
    const shipTo = validateAddress(input.shipTo, true), billTo = validateAddress(input.billTo, false);
    const reference = 'MF' + randomBytes(9).toString('hex'), token = randomBytes(32).toString('hex');
    const o = { ...q, email, shipTo, billTo, reference, status: 'created', createdAt: Date.now(), expires: Date.now() + 15 * 60000, transactionId: null, responseCode: null };
    this.db.prepare('INSERT INTO orders VALUES (?,?,?,?)').run(reference, hash(token), o.expires, JSON.stringify(o));
    return { ...this.view(o), token, expires: o.expires };
  }
  lookup(reference) { const row = this.db.prepare('SELECT data FROM orders WHERE reference=?').get(reference); return row && JSON.parse(row.data); }
  get(reference, token) {
    const row = this.db.prepare('SELECT tokenHash, expires, data FROM orders WHERE reference=?').get(reference);
    if (!row || typeof token !== 'string' || hash(token) !== row.tokenHash) throw new PublicError('Order not found.', 404);
    return { ...JSON.parse(row.data), expires: row.expires };
  }
  view(o) { return { reference: o.reference, status: o.status === 'created' && o.expires < Date.now() ? 'expired' : o.status, responseCode: o.responseCode, subtotal: o.subtotal, shipping: o.shipping, tax: o.tax, total: o.total, currency: o.currency }; }
  save(o) { this.db.prepare('UPDATE orders SET data=? WHERE reference=?').run(JSON.stringify(o), o.reference); }
  record(o, eventType) {
    const event = { receivedAt: new Date().toISOString(), eventType, transactionId: o.transactionId, reference: o.reference, responseCode: o.responseCode, amount: o.total / 100, status: o.status };
    this.db.prepare('INSERT INTO audit(data) VALUES (?)').run(JSON.stringify(event));
    if (o.status !== 'created' && o.status !== 'processing') this.db.prepare('INSERT OR IGNORE INTO notifications VALUES (?,?,0)').run(o.reference + ':' + o.status, JSON.stringify(event));
  }
  async pay(reference, token, opaqueData) {
    let o = this.get(reference, token);
    if (o.status !== 'created') return this.view(o);
    if (this.db.prepare('SELECT expires FROM orders WHERE reference=?').get(reference).expires < Date.now()) throw new PublicError('Payment session expired. Please restart checkout.', 410);
    if (!opaqueData || Object.keys(opaqueData).sort().join(',') !== 'dataDescriptor,dataValue' || opaqueData.dataDescriptor !== 'COMMON.ACCEPT.INAPP.PAYMENT' || typeof opaqueData.dataValue !== 'string' || opaqueData.dataValue.length < 8 || opaqueData.dataValue.length > 8192) throw new PublicError('Please enter your payment details again.');
    o.status = 'processing'; this.save(o); // Persist before the first asynchronous operation.
    try {
      const result = await this.gateway('createTransactionRequest', { refId: reference, transactionRequest: {
        transactionType: 'authCaptureTransaction', amount: (o.total / 100).toFixed(2), payment: { opaqueData },
        order: { invoiceNumber: reference },
        lineItems: { lineItem: o.items.map(i => ({ itemId: i.productId, name: i.name.slice(0, 31), quantity: i.quantity, unitPrice: (i.unitPrice / 100).toFixed(2) })) },
        tax: { amount: '0.00', name: 'Tax' }, shipping: { amount: (o.shipping / 100).toFixed(2), name: o.shippingMethod },
        customer: { email: o.email }, billTo: o.billTo, shipTo: o.shipTo,
        transactionSettings: { setting: [{ settingName: 'duplicateWindow', settingValue: '600' }] }
      } });
      const t = result.transactionResponse;
      o = this.lookup(reference); // A webhook may have confirmed this order while the request was in flight.
      if (!['processing', 'pendingVerification'].includes(o.status)) return this.view(o);
      o.responseCode = t?.responseCode ? String(t.responseCode) : null;
      if (t?.transId && /^[1-9]\d*$/.test(String(t.transId))) o.transactionId = String(t.transId);
      o.status = ({ '1': 'pendingVerification', '2': 'declined', '3': 'error', '4': 'held' })[o.responseCode] || 'pendingVerification';
      // These errors reject the request before transaction creation. Unknown errors stay locked.
      const rejectedBeforeTransaction = !t && result.messages?.resultCode === 'Error' &&
        result.messages.message?.some(m => ['E00003', 'E00007'].includes(m.code));
      if (rejectedBeforeTransaction) o.status = 'error';
      this.save(o); this.record(o, 'payment.response');
      if (o.transactionId) await this.reconcile(o.transactionId);
    } catch {
      o = this.lookup(reference);
      if (o.status === 'processing') { o.status = 'pendingVerification'; this.save(o); this.record(o, 'payment.unknown'); }
    }
    return this.view(this.lookup(reference));
  }
  async reconcile(transactionId) {
    const r = await this.gateway('getTransactionDetailsRequest', { transId: transactionId });
    const t = r.transaction;
    if (!t || String(t.transId) !== transactionId) throw new Error('Details unavailable');
    const isRefund = ['refundPendingSettlement', 'refundSettledSuccessfully'].includes(t.transactionStatus);
    let o;
    if (isRefund && t.refTransId) {
      const row = this.db.prepare("SELECT data FROM orders WHERE json_extract(data,'$.transactionId')=?").get(String(t.refTransId));
      o = row && JSON.parse(row.data);
    } else o = this.lookup(t.order?.invoiceNumber || '');
    if (!o) return;
    if (o.transactionId && !isRefund && o.transactionId !== transactionId) throw new Error('Reference mismatch');
    if (!isRefund && Math.round(Number(t.authAmount) * 100) !== o.total) throw new Error('Amount mismatch');
    if (!['processing', 'pendingVerification', 'held', 'authorizedPendingCapture', 'capturedPendingSettlement', 'settledSuccessfully', 'voided', 'refundPendingSettlement', 'refundSettledSuccessfully', 'declined', 'error', 'fraudDeclined'].includes(o.status)) return;
    const statusMap = { authorizedPendingCapture: 'authorizedPendingCapture', capturedPendingSettlement: 'capturedPendingSettlement', settledSuccessfully: 'settledSuccessfully', voided: 'voided', declined: 'declined', generalError: 'error', FDSPendingReview: 'held', FDSAuthorizedPendingReview: 'held', failedReview: 'fraudDeclined', refundPendingSettlement: 'refundPendingSettlement', refundSettledSuccessfully: 'refundSettledSuccessfully' };
    const status = statusMap[t.transactionStatus];
    if (!status) return;
    // Refund state must not be erased by subsequent reconciliation of the original charge.
    if (!isRefund && o.status.startsWith('refund')) return;
    if (!isRefund) o.transactionId = transactionId;
    const changed = o.status !== status;
    o.status = status; o.responseCode = String(t.responseCode || o.responseCode || '');
    this.save(o); if (changed) this.record(o, 'transaction.verified');
  }
  enqueue(body) {
    const event = JSON.parse(body.toString('utf8'));
    if (typeof event.notificationId !== 'string' || event.notificationId.length > 100 || typeof event.eventType !== 'string') throw new PublicError('Invalid notification.');
    const id = String(event.payload?.id || '');
    if (!/^\d{1,30}$/.test(id)) throw new PublicError('Invalid notification.');
    // Only IDs/type are retained; never persist the raw webhook body.
    const minimal = { receivedAt: new Date().toISOString(), eventType: event.eventType.slice(0, 100), transactionId: id };
    this.db.prepare('INSERT OR IGNORE INTO events(id,data) VALUES (?,?)').run(event.notificationId, JSON.stringify(minimal));
  }
  async work() {
    if (this.workerBusy) return;
    this.workerBusy = true;
    try {
      for (const row of this.db.prepare('SELECT * FROM events WHERE done=0 ORDER BY attempts LIMIT 10').all()) {
        try { await this.reconcile(JSON.parse(row.data).transactionId); this.db.prepare('UPDATE events SET done=1 WHERE id=?').run(row.id); }
        catch { this.db.prepare('UPDATE events SET attempts=attempts+1 WHERE id=?').run(row.id); }
      }
      // Reconcile submitted orders even when a webhook was delayed or missed.
      for (const row of this.db.prepare("SELECT data FROM orders WHERE json_extract(data,'$.transactionId') IS NOT NULL AND json_extract(data,'$.status') IN ('pendingVerification','held','authorizedPendingCapture','capturedPendingSettlement') LIMIT 20").all()) {
        try { await this.reconcile(JSON.parse(row.data).transactionId); } catch { /* retry on next scheduled pass */ }
      }
    } finally { this.workerBusy = false; }
  }
}
module.exports = { PaymentService, PublicError, quote, validateAddress, verifySignature, gatewayClient };
