'use strict';
const http = require('node:http');
const { PaymentService, PublicError, gatewayClient, verifySignature } = require('./payments.cjs');
const { appendFileSync } = require('node:fs');
const { dirname } = require('node:path');

function createServer({ service, env }) {
  const attempts = new Map();
  const server = http.createServer(async (req, res) => {
    const send = (status, data) => { res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' }); res.end(JSON.stringify(data)); };
    try {
      const path = new URL(req.url, 'http://localhost').pathname;
      if (req.method === 'GET' && path === '/api/health') return send(200, { ok: true });
      if (req.method === 'GET' && path === '/api/payments/config') return send(200, {
        apiLoginID: env.AUTHORIZENET_API_LOGIN_ID, clientKey: env.AUTHORIZENET_PUBLIC_CLIENT_KEY, enabled: env.PAYMENTS_ENABLED === 'true'
      });
      if (req.method === 'GET' && /^\/api\/payments\/orders\/MF[a-f0-9]{18}$/.test(path)) {
        const order = service.get(path.split('/').pop(), (req.headers.authorization || '').replace(/^Bearer /, ''));
        return send(200, service.view(order));
      }
      const paths = ['/api/payments/orders', '/api/payments/pay', '/api/payments/webhook'];
      if (req.method !== 'POST' || !paths.includes(path)) return send(404, { message: 'Not found.' });
      const webhook = path.endsWith('/webhook');
      if (!webhook) {
        if (req.headers.origin !== env.SITE_URL) return send(403, { message: 'Please reload checkout.' });
        const ip = req.headers['x-real-ip'] || req.socket.remoteAddress;
        const now = Date.now();
        for (const [key, value] of attempts) if (now - value.start > 600000) attempts.delete(key);
        const rate = attempts.get(ip) || { start: now, count: 0 };
        rate.count++; attempts.set(ip, rate);
        if (rate.count > 30) return send(429, { message: 'Too many attempts. Please wait before trying again.' });
      }
      if (!(req.headers['content-type'] || '').startsWith('application/json')) return send(415, { message: 'JSON required.' });
      const chunks = []; let size = 0;
      for await (const chunk of req) { size += chunk.length; if (size > 32768) throw new PublicError('Request too large.', 413); chunks.push(chunk); }
      const raw = Buffer.concat(chunks);
      if (webhook) {
        if (!verifySignature(raw, req.headers['x-anet-signature'], env.AUTHORIZENET_WEBHOOK_SIGNATURE_KEY)) return send(401, { message: 'Invalid signature.' });
        service.enqueue(raw); // Durable queue commits before acknowledging delivery.
        return send(200, { received: true });
      }
      if (env.PAYMENTS_ENABLED !== 'true') return send(503, { message: 'Online payment is temporarily unavailable. Please contact support.' });
      const body = JSON.parse(raw.toString('utf8'));
      const allowed = path.endsWith('/orders') ? ['items', 'email', 'shipTo', 'billTo', 'shippingMethod'] : ['reference', 'opaqueData'];
      if (!body || typeof body !== 'object' || Object.keys(body).some(k => !allowed.includes(k))) throw new PublicError('Invalid checkout request.');
      if (path.endsWith('/orders')) return send(201, service.create(body));
      return send(200, await service.pay(body.reference, (req.headers.authorization || '').replace(/^Bearer /, ''), body.opaqueData));
    } catch (error) {
      if (error instanceof PublicError) return send(error.status, { message: error.message });
      if (error instanceof SyntaxError) return send(400, { message: 'Invalid request.' });
      // Do not serialize exception, request, gateway body, or credentials.
      send(503, { message: 'We could not verify this request. Please check your order status before trying another payment.' });
    }
  });
  server.requestTimeout = 40000; server.headersTimeout = 10000;
  return server;
}
async function notify(service, env) {
  if (!env.BREVO_API_KEY || !env.ORDER_NOTIFICATION_EMAIL) return;
  for (const row of service.db.prepare('SELECT * FROM notifications WHERE sent=0 LIMIT 10').all()) {
    const e = JSON.parse(row.data);
    try {
      const r = await fetch('https://api.brevo.com/v3/smtp/email', { method: 'POST', signal: AbortSignal.timeout(10000), headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({
        sender: { name: 'ModelForge Orders', email: 'support@perevamercantile.com' }, to: [{ email: env.ORDER_NOTIFICATION_EMAIL }],
        subject: 'Order ' + e.reference + ': ' + e.status,
        textContent: 'Order: ' + e.reference + '\nStatus: ' + e.status + '\nAmount: USD ' + e.amount.toFixed(2) + '\nTransaction: ' + (e.transactionId || 'Awaiting verification'),
        headers: { idempotencyKey: row.id }
      }) });
      if (r.ok) service.db.prepare('UPDATE notifications SET sent=1 WHERE id=?').run(row.id);
    } catch { /* notification delivery never changes payment state */ }
  }
}
if (require.main === module) {
  const env = process.env;
  for (const name of ['SITE_URL', 'PAYMENT_EVENT_LOG_PATH', 'AUTHORIZENET_API_LOGIN_ID', 'AUTHORIZENET_TRANSACTION_KEY', 'AUTHORIZENET_PUBLIC_CLIENT_KEY', 'AUTHORIZENET_WEBHOOK_SIGNATURE_KEY']) if (!env[name]) throw new Error('Missing configuration: ' + name);
  const service = new PaymentService({ directory: dirname(env.PAYMENT_EVENT_LOG_PATH), gateway: gatewayClient(env) });
  const server = createServer({ service, env });
  let busy = false;
  const worker = async () => {
    if (busy) return; busy = true;
    try {
      await service.work(); await notify(service, env);
      // Export the minimal audit trail; SQLite remains the durable source of truth.
      service.db.exec('CREATE TABLE IF NOT EXISTS exported (id INTEGER PRIMARY KEY)');
      for (const row of service.db.prepare('SELECT * FROM audit WHERE id NOT IN (SELECT id FROM exported) ORDER BY id').all()) {
        appendFileSync(env.PAYMENT_EVENT_LOG_PATH, row.data + '\n', { mode: 0o600 });
        service.db.prepare('INSERT INTO exported VALUES (?)').run(row.id);
      }
    } catch { console.error('Payment background task requires attention.'); } finally { busy = false; }
  };
  setInterval(worker, 30000).unref();
  server.listen(Number(env.PORT || 3107), '127.0.0.1');
}
module.exports = { createServer };
