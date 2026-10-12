/**
 * ModelForge Cart System
 * localStorage-based cart with API readiness
 */

const Cart = (function() {
  const CART_KEY = 'modelforge_cart';

  function get() {
    try {
      const items = JSON.parse(localStorage.getItem(CART_KEY)) || [];
      if (!Array.isArray(items)) return [];
      // A saved cart is not a price quote: refresh prices when the catalog changes.
      return items.map(item => {
        const product = Products.findById(item.productId);
        if (!product) return item;
        const variant = item.variant && product.variants
          ? product.variants.find(option => option.name === item.variant.name)
          : null;
        if (item.variant && !variant) return item; // Let checkout report an invalid option.
        return { ...item, price: variant ? variant.price : product.price, variant: variant || null };
      });
    } catch { return []; }
  }

  function save(items) {
    localStorage.setItem(CART_KEY, JSON.stringify(items));
    updateBadge();
  }

  function add(productId, quantity = 1, variant = null) {
    const items = get();
    const existing = items.find(i => i.productId === productId && JSON.stringify(i.variant) === JSON.stringify(variant));
    if (existing) {
      existing.quantity += quantity;
    } else {
      const product = Products.findById(productId);
      if (!product) return;
      items.push({
        itemId: Date.now() + Math.random(),
        productId,
        quantity,
        variant,
        name: product.name,
        price: variant ? variant.price : product.price,
        image: product.images ? product.images[0] : '',
        sku: product.sku
      });
    }
    save(items);
    Toast.show('Added to cart', 'success');
  }

  function remove(itemId) {
    const items = get().filter(i => i.itemId !== itemId);
    save(items);
  }

  function updateQty(itemId, quantity) {
    const items = get();
    const item = items.find(i => i.itemId === itemId);
    if (item) {
      item.quantity = Math.max(1, quantity);
      save(items);
    }
  }

  function clear() {
    save([]);
  }

  function count() {
    return get().reduce((sum, i) => sum + i.quantity, 0);
  }

  function subtotal() {
    return get().reduce((sum, i) => sum + (i.price * i.quantity), 0);
  }

  let shippingMethod = 'standard'; // 'standard' or 'express'

  function setShippingMethod(method) {
    shippingMethod = method;
  }

  function getShippingMethod() {
    return shippingMethod;
  }

  function shipping() {
    const sub = subtotal();
    if (sub === 0) return 0;
    if (shippingMethod === 'express') return 14.99;
    if (sub >= 75) return 0; // Free standard shipping over $75
    return 7.99;
  }

  function tax() {
    return 0;
  }

  function total() {
    return subtotal() + shipping() + tax();
  }

  function updateBadge() {
    const badges = document.querySelectorAll('.cart-badge');
    const c = count();
    badges.forEach(b => {
      b.textContent = c;
      b.style.display = c > 0 ? 'flex' : 'none';
    });
  }

  function renderCartPage() {
    const container = document.getElementById('cart-items');
    if (!container) return;
    const items = get();

    if (items.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"/></svg>
          <h2>Your cart is empty</h2>
          <p>Looks like you haven't added any tools yet.</p>
          <a href="shop.html" class="btn btn-primary">Browse Tools</a>
        </div>`;
      const summary = document.getElementById('cart-summary');
      if (summary) summary.style.display = 'none';
      return;
    }

    container.innerHTML = items.map(item => `
      <div class="cart-item" data-id="${item.itemId}">
        <div class="cart-item-image">
          ${item.image ? `<img src="${item.image}" alt="${item.name}">` : ''}
        </div>
        <div class="cart-item-info">
          <h4>${item.name}</h4>
          ${item.variant ? `<span class="variant-tag">${item.variant.name}</span>` : ''}
          <div class="price">$${item.price.toFixed(2)}</div>
          <div class="qty-selector" style="margin-top:8px">
            <button class="qty-btn" onclick="Cart.changeQty('${item.itemId}', -1)">−</button>
            <input class="qty-input" type="text" value="${item.quantity}" readonly>
            <button class="qty-btn" onclick="Cart.changeQty('${item.itemId}', 1)">+</button>
          </div>
        </div>
        <div class="cart-item-actions">
          <span class="price">$${(item.price * item.quantity).toFixed(2)}</span>
          <button class="cart-item-remove" onclick="Cart.removeItem('${item.itemId}')">Remove</button>
        </div>
      </div>
    `).join('');

    // Update summary
    const summaryEl = document.getElementById('cart-summary');
    if (summaryEl) {
      summaryEl.style.display = 'block';
      document.getElementById('cart-subtotal').textContent = '$' + subtotal().toFixed(2);
      document.getElementById('cart-shipping').textContent = shipping() === 0 ? 'FREE' : '$' + shipping().toFixed(2);
      document.getElementById('cart-tax').textContent = '$' + tax().toFixed(2);
      document.getElementById('cart-total').textContent = '$' + total().toFixed(2);
    }
  }

  function changeQty(itemId, delta) {
    const items = get();
    const item = items.find(i => i.itemId == itemId);
    if (item) {
      item.quantity = Math.max(1, item.quantity + delta);
      save(items);
      renderCartPage();
    }
  }

  function removeItem(itemId) {
    remove(itemId);
    renderCartPage();
  }

  return { get, add, remove, updateQty, clear, count, subtotal, shipping, tax, total, updateBadge, renderCartPage, changeQty, removeItem, setShippingMethod, getShippingMethod };
})();
