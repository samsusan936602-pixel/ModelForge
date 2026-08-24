/**
 * ModelForge Checkout System
 */

const Checkout = (function() {
  let currentStep = 1;

  function init() {
    const container = document.getElementById('checkout-page');
    if (!container) return;
    renderOrderSummary();
    initStepNavigation();
    initPaymentMethods();
    initShippingMethods();
  }

  function renderOrderSummary() {
    const container = document.getElementById('order-summary-items');
    if (!container) return;
    const items = Cart.get();
    if (items.length === 0) {
      window.location.href = 'cart.html';
      return;
    }
    container.innerHTML = items.map(function(item) {
      return '<div class="order-summary-item">' +
        '<img src="' + (item.image || '') + '" alt="' + item.name + '">' +
        '<div class="info"><h5>' + item.name + '</h5>' +
        '<span class="qty">Qty: ' + item.quantity + '</span></div>' +
        '<span class="price">$' + (item.price * item.quantity).toFixed(2) + '</span></div>';
    }).join('');
    updateSummaryTotals();
  }

  function updateSummaryTotals() {
    var subEl = document.getElementById('summary-subtotal');
    var shipEl = document.getElementById('summary-shipping');
    var taxEl = document.getElementById('summary-tax');
    var totalEl = document.getElementById('summary-total');
    if (subEl) subEl.textContent = '$' + Cart.subtotal().toFixed(2);
    var shipCost = Cart.shipping();
    if (shipEl) shipEl.textContent = shipCost === 0 ? 'FREE' : '$' + shipCost.toFixed(2);
    if (taxEl) taxEl.textContent = '$' + Cart.tax().toFixed(2);
    if (totalEl) totalEl.textContent = '$' + Cart.total().toFixed(2);
  }

  function initShippingMethods() {
    var standardRadio = document.getElementById('ship-standard');
    var expressRadio = document.getElementById('ship-express');
    if (standardRadio) {
      standardRadio.addEventListener('change', function() {
        Cart.setShippingMethod('standard');
        updateSummaryTotals();
        updateShippingDisplay();
      });
    }
    if (expressRadio) {
      expressRadio.addEventListener('change', function() {
        Cart.setShippingMethod('express');
        updateSummaryTotals();
        updateShippingDisplay();
      });
    }
    // Update the shipping cost label on the radio card
    updateShippingDisplay();
  }

  function updateShippingDisplay() {
    var standardCost = document.getElementById('ship-standard-cost');
    var expressCost = document.getElementById('ship-express-cost');
    var sub = Cart.subtotal();
    // Standard: FREE if >=$75, else $7.99
    if (standardCost) standardCost.textContent = sub >= 75 ? 'FREE' : '$7.99';
    if (expressCost) expressCost.textContent = '$14.99';
  }

  function initStepNavigation() {
    var nextBtns = document.querySelectorAll('[data-next-step]');
    var prevBtns = document.querySelectorAll('[data-prev-step]');
    nextBtns.forEach(function(btn) {
      btn.addEventListener('click', function() {
        var step = parseInt(btn.dataset.nextStep);
        if (validateStep(step - 1)) goToStep(step);
      });
    });
    prevBtns.forEach(function(btn) {
      btn.addEventListener('click', function() { goToStep(parseInt(btn.dataset.prevStep)); });
    });
  }

  function validateStep(step) {
    if (step === 1) {
      var email = document.getElementById('checkout-email');
      var firstName = document.getElementById('checkout-first-name');
      var lastName = document.getElementById('checkout-last-name');
      var address = document.getElementById('checkout-address');
      var city = document.getElementById('checkout-city');
      var zip = document.getElementById('checkout-zip');
      if (!email || !email.value || !/^([^\s@]+)@([^\s@]+)\.([^\s@]+)$/.test(email.value)) {
        Toast.show('Please enter a valid email', 'error'); return false;
      }
      if (!firstName || !firstName.value || !lastName || !lastName.value || !address || !address.value || !city || !city.value || !zip || !zip.value) {
        Toast.show('Please fill in all required fields', 'error'); return false;
      }
    }
    if (step === 3) {
      var activeMethod = document.querySelector('.payment-method.active');
      var methodLabel = activeMethod ? (activeMethod.querySelector('.payment-method-label') || {}).textContent : '';
      if (methodLabel === 'Credit Card') {
        var cardNum = document.querySelector('input[placeholder="1234 5678 9012 3456"]');
        var expiry = document.querySelector('input[placeholder="MM/YY"]');
        var cvv = document.querySelector('input[placeholder="123"]');
        var cardName = document.querySelector('input[placeholder="John Doe"]');
        if (!cardNum || !cardNum.value || cardNum.value.replace(/\s/g, '').length < 13) {
          Toast.show('Please enter a valid card number', 'error'); return false;
        }
        if (!expiry || !expiry.value || !/^\d{2}\/\d{2}$/.test(expiry.value)) {
          Toast.show('Please enter a valid expiry date (MM/YY)', 'error'); return false;
        }
        if (!cvv || !cvv.value || cvv.value.length < 3) {
          Toast.show('Please enter a valid CVV', 'error'); return false;
        }
        if (!cardName || !cardName.value || cardName.value.trim().length < 2) {
          Toast.show('Please enter the name on card', 'error'); return false;
        }
      } else if (methodLabel === 'PayPal' || methodLabel === 'Apple Pay') {
        Toast.show(methodLabel + ' checkout will be available when backend is connected. Please use Credit Card for now.', 'error');
        return false;
      }
    }
    return true;
  }

  function goToStep(step) {
    currentStep = step;
    document.querySelectorAll('.checkout-step').forEach(function(s) {
      var num = parseInt(s.dataset.step);
      s.classList.toggle('active', num === step);
      s.classList.toggle('completed', num < step);
    });
    document.querySelectorAll('.checkout-panel').forEach(function(p) {
      p.style.display = p.dataset.panel === step.toString() ? 'block' : 'none';
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function initPaymentMethods() {
    document.querySelectorAll('.payment-method').forEach(function(method) {
      method.setAttribute('tabindex', '0');
      method.setAttribute('role', 'radio');
      method.setAttribute('aria-checked', method.classList.contains('active') ? 'true' : 'false');
      method.addEventListener('click', function() { selectPaymentMethod(method); });
      method.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectPaymentMethod(method); }
      });
    });
  }

  function selectPaymentMethod(method) {
    document.querySelectorAll('.payment-method').forEach(function(m) {
      m.classList.remove('active');
      m.setAttribute('aria-checked', 'false');
    });
    method.classList.add('active');
    method.setAttribute('aria-checked', 'true');
  }

  async function placeOrder() {
    if (!validateStep(3)) return;
    var btn = document.querySelector('button[onclick="Checkout.placeOrder()"]');
    if (btn) { btn.disabled = true; btn.innerHTML = '<span class="spinner"></span> Processing...'; }
    var items = Cart.get();
    var orderData = {
      items: items.map(function(i) { return { productId: i.productId, quantity: i.quantity, variant: i.variant }; }),
      total: Cart.total(),
      subtotal: Cart.subtotal(),
      shipping: Cart.shipping(),
      shippingMethod: Cart.getShippingMethod(),
      tax: Cart.tax()
    };
    try {
      var order = await API.createOrder(orderData);
      var totalPaid = Cart.total();
      var method = Cart.getShippingMethod();
      Cart.clear();
      window.location.href = 'checkout.html?status=success&order=' + order.id + '&total=' + totalPaid.toFixed(2) + '&method=' + method;
    } catch (err) {
      Toast.show('Order failed: ' + err.message, 'error');
      if (btn) { btn.disabled = false; btn.innerHTML = 'Place Order'; }
    }
  }

  return { init: init, placeOrder: placeOrder };
})();
