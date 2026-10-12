/** Raw card fields are only passed to the gateway SDK, never our API. */
const Checkout = (() => {
  let busy = false, activeOrder = null, config = null, polling = false;
  const storageKey = 'modelforge_payment_order';
  const $ = id => document.getElementById(id);
  const money = cents => '$' + (cents / 100).toFixed(2);
  const messages = {
    created: 'Your payment has not been submitted. Re-enter your payment details to continue this order.',
    expired: 'Payment session expired without submission. Please review your details and restart checkout.',
    processing: 'Your payment is being processed. Please do not submit another payment.',
    pendingVerification: 'Your payment status is being verified. Please do not submit another payment.',
    authorizedPendingCapture: 'Payment authorized. Your order is awaiting payment capture.',
    capturedPendingSettlement: 'Payment approved. Your order is confirmed and payment settlement is pending.',
    settledSuccessfully: 'Payment completed. Your order is confirmed.',
    declined: 'Your bank did not approve the payment. Try another card or contact your bank.',
    error: 'We could not process the payment. Check your card details and try again.',
    held: 'Your payment is being reviewed. Please do not submit another payment.',
    voided: 'This payment has been voided. Please contact support if you need assistance.',
    fraudDeclined: 'This payment was not approved. Please contact support.',
    refundPendingSettlement: 'A refund is being processed. Please contact support for details.',
    refundSettledSuccessfully: 'A refund has been processed. Your bank determines when it appears in your account.'
  };
  function feedback(message, popup = false) {
    $('payment-feedback').textContent = message;
    if (!popup) return;
    let dialog = $('payment-dialog');
    if (!dialog) {
      dialog = document.createElement('dialog'); dialog.id = 'payment-dialog';
      dialog.style.cssText = 'margin:auto;padding:28px;max-width:440px;background:#1a1a1a;color:#f5f5f5;border:1px solid #555;border-radius:8px';
      dialog.innerHTML = '<h3>Payment status</h3><p id="payment-dialog-message" style="margin:16px 0"></p><button type="button" class="btn btn-primary">Close</button>';
      dialog.querySelector('button').onclick = () => dialog.close(); document.body.append(dialog);
    }
    $('payment-dialog-message').textContent = message;
    if (!dialog.open) dialog.showModal();
  }
  async function request(path, body, token) {
    const response = await fetch('/api/payments/' + path, { method: body ? 'POST' : 'GET', cache: 'no-store',
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) },
      body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(35000) });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Payment service is unavailable. Please try again later.');
    return data;
  }
  function goToStep(step) {
    document.querySelectorAll('.checkout-panel').forEach(p => { p.style.display = Number(p.dataset.panel) === step ? 'block' : 'none'; });
    document.querySelectorAll('.checkout-step').forEach(p => p.classList.toggle('active', Number(p.dataset.step) === step));
  }
  function address(prefix) {
    const suffix = { firstName: 'first-name', lastName: 'last-name', address: 'address', city: 'city', state: 'state', zip: 'zip', country: 'country' };
    return Object.fromEntries(Object.entries(suffix).map(([k, s]) => [k, $(prefix + s).value.trim()]));
  }
  function payload() {
    const shipTo = address('checkout-');
    return { items: Cart.get().map(i => ({ productId: i.productId, quantity: i.quantity, variant: i.variant ? { name: i.variant.name } : null })),
      shippingMethod: Cart.getShippingMethod(), email: $('checkout-email').value.trim(), shipTo,
      billTo: $('billing-same').checked ? shipTo : address('billing-') };
  }
  function summary(q) {
    const totals = q || { subtotal: Math.round(Cart.subtotal() * 100), shipping: Math.round(Cart.shipping() * 100), tax: 0, total: Math.round(Cart.total() * 100) };
    for (const field of ['subtotal', 'shipping', 'tax', 'total']) $('summary-' + field).textContent = money(totals[field]);
    const standardCost = document.getElementById('ship-standard-cost');
    const expressCost = document.getElementById('ship-express-cost');
    standardCost.textContent = Cart.subtotal() >= 75 ? 'FREE' : '$7.99'; expressCost.textContent = '$14.99';
  }
  function reflect(o, popup = false) {
    if (activeOrder) activeOrder.status = o.status;
    summary(o); feedback(messages[o.status] || 'Please enter your payment details.', popup);
    if (['capturedPendingSettlement', 'settledSuccessfully'].includes(o.status)) {
      Cart.clear();
      $('checkout-success').style.display = 'block'; $('checkout-content').style.display = 'none';
      $('success-order-id').textContent = o.reference; $('success-total').textContent = money(o.total);
      $('success-payment-status').textContent = o.status === 'settledSuccessfully' ? 'Payment settled' : 'Confirmed — settlement pending';
      $('success-delivery').textContent = o.shipping === 1499 ? '1-2 business days (Express)' : '3-5 business days (Standard)';
      $('checkout-success').querySelectorAll('a').forEach(a => { a.onclick = () => sessionStorage.removeItem(storageKey); });
    }
    const mayRetry = ['declined', 'error', 'expired'].includes(o.status);
    const button = document.querySelector('[onclick="Checkout.placeOrder()"]');
    button.disabled = !(mayRetry || o.status === 'created');
    button.textContent = o.status === 'created' ? 'Continue payment' : mayRetry ? 'Try payment again' : 'Payment submitted';
    if (mayRetry) { activeOrder = null; sessionStorage.removeItem(storageKey); }
    if (o.status === 'expired') { goToStep(1); feedback(messages.expired, true); }
  }
  async function poll() {
    if (polling || !activeOrder) return; polling = true;
    try {
      for (let i = 0; i < 60 && activeOrder; i++) {
        const o = await request('orders/' + activeOrder.reference, null, activeOrder.token); reflect(o);
        if (!['processing', 'pendingVerification', 'held', 'authorizedPendingCapture'].includes(o.status)) break;
        await new Promise(r => setTimeout(r, 5000));
      }
    } catch { feedback('Status is temporarily unavailable. Please reload this page to check your order before making another payment.'); }
    finally { polling = false; }
  }
  function tokenize() {
    return new Promise((resolve, reject) => {
      if (!window.Accept) return reject(new Error('Secure payment could not load. Please reload the page.'));
      const expiration = $('card-expiry').value.split('/');
      const timeout = setTimeout(() => reject(new Error('Secure payment timed out. Please try again.')), 20000);
      window.Accept.dispatchData({ authData: { apiLoginID: config.apiLoginID, clientKey: config.clientKey }, cardData: {
        cardNumber: $('card-number').value.replace(/\s/g, ''), month: expiration[0], year: expiration[1]?.length === 2 ? '20' + expiration[1] : expiration[1],
        cardCode: $('card-cvv').value, fullName: $('card-name').value
      } }, result => {
        clearTimeout(timeout);
        if (result.messages?.resultCode !== 'Ok') return reject(new Error('Please check your card number, expiration date and security code.'));
        for (const id of ['card-number', 'card-expiry', 'card-cvv', 'card-name']) $(id).value = '';
        resolve(result.opaqueData);
      });
    });
  }
  async function placeOrder() {
    if (busy) return;
    if (activeOrder && activeOrder.status !== 'created') { await poll(); return; }
    busy = true;
    const btn = document.querySelector('[onclick="Checkout.placeOrder()"]'); btn.disabled = true;
    let submitted = false;
    try {
      config = config || await request('config');
      if (!config.enabled) throw new Error('Online payment is temporarily unavailable. Please contact support.');
      const restoring = !!activeOrder;
      const order = restoring
        ? { ...await request('orders/' + activeOrder.reference, null, activeOrder.token), token: activeOrder.token }
        : await request('orders', payload());
      summary(order);
      if (restoring && order.status !== 'created') { reflect(order, true); void poll(); return; }
      if (!restoring && order.total !== Math.round(Cart.total() * 100)) throw new Error('Your cart total has changed. Please review your cart and return to checkout.');
      const opaqueData = await tokenize();
      activeOrder = { reference: order.reference, token: order.token, status: 'processing' }; sessionStorage.setItem(storageKey, JSON.stringify(activeOrder));
      submitted = true; feedback(messages.processing);
      const result = await request('pay', { reference: order.reference, opaqueData }, order.token); reflect(result, true);
      if (activeOrder) void poll();
    } catch (e) {
      feedback(submitted ? messages.pendingVerification : e.message, true);
      if (submitted) void poll(); else btn.disabled = false;
    } finally { busy = false; }
  }
  function init() {
    for (const [suffix, label] of [['first-name', 'First name'], ['last-name', 'Last name'], ['address', 'Address'], ['city', 'City'], ['state', 'State / province'], ['zip', 'ZIP / postal code'], ['country', 'Country (two-letter code)']]) {
      const wrapper = document.createElement('div'); wrapper.className = 'form-group';
      const labelEl = document.createElement('label'); labelEl.htmlFor = 'billing-' + suffix; labelEl.textContent = label;
      const input = document.createElement('input'); input.className = 'form-input'; input.id = labelEl.htmlFor;
      if (suffix === 'country') input.value = 'US'; wrapper.append(labelEl, input); $('billing-fields').append(wrapper);
    }
    $('billing-same').onchange = () => { $('billing-fields').hidden = $('billing-same').checked; };
    for (const i of Cart.get()) {
      const row = document.createElement('p'); row.textContent = i.name + ' × ' + i.quantity; $('order-summary-items').append(row);
    }
    summary();
    document.querySelectorAll('[data-next-step]').forEach(b => b.onclick = () => goToStep(Number(b.dataset.nextStep)));
    document.querySelectorAll('[data-prev-step]').forEach(b => b.onclick = () => goToStep(Number(b.dataset.prevStep)));
    for (const method of ['standard', 'express']) $('ship-' + method).onchange = () => { Cart.setShippingMethod(method); summary(); };
    try { activeOrder = JSON.parse(sessionStorage.getItem(storageKey)); } catch { activeOrder = null; }
    if (activeOrder) { goToStep(3); document.querySelector('[onclick="Checkout.placeOrder()"]').disabled = true; void poll(); }
    else if (!Cart.get().length) location.href = 'cart.html';
  }
  return { init, placeOrder };
})();
