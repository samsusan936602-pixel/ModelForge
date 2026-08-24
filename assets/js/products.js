/**
 * ModelForge Products System
 * Data management, filtering, rendering
 */

const Products = (function() {
  const CATEGORIES = [
    { id: 'precision-tools', name: 'Precision Tools', subcategories: ['Cutters', 'Tweezers', 'Sanding', 'Knives'] },
    { id: 'painting', name: 'Painting', subcategories: ['Brushes', 'Paint Organization', 'Airbrush Accessories'] },
    { id: 'workspace', name: 'Workspace', subcategories: ['Mats', 'Organizers', 'Lighting'] },
    { id: 'storage', name: 'Storage', subcategories: ['Tool Storage', 'Parts Storage', 'Paint Storage'] },
    { id: 'display', name: 'Display', subcategories: ['Display Cases', 'Diorama Bases', 'LED Display'] },
    { id: 'bundles', name: 'Bundles', subcategories: ['Starter Kits', 'Pro Kits'] }
  ];

  function all() {
    return typeof PRODUCTS !== 'undefined' ? PRODUCTS : [];
  }

  function findById(id) {
    return all().find(p => p.id === id);
  }

  function findByCategory(category) {
    return all().filter(p => p.category === category);
  }

  function findBySubcategory(category, sub) {
    return all().filter(p => p.category === category && p.subcategory === sub);
  }

  function featured(limit = 8) {
    return all().filter(p => p.featured).slice(0, limit);
  }

  function bestsellers(limit = 5) {
    return all().filter(p => p.bestseller).slice(0, limit);
  }

  function search(query) {
    const q = query.toLowerCase();
    return all().filter(p =>
      p.name.toLowerCase().includes(q) ||
      p.description.toLowerCase().includes(q) ||
      p.category.toLowerCase().includes(q)
    );
  }

  function filter(opts = {}) {
    let result = all();
    if (opts.category) result = result.filter(p => p.category === opts.category);
    if (opts.subcategory) result = result.filter(p => p.subcategory === opts.subcategory);
    if (opts.minPrice != null) result = result.filter(p => p.price >= opts.minPrice);
    if (opts.maxPrice != null) result = result.filter(p => p.price <= opts.maxPrice);
    if (opts.inStock) result = result.filter(p => p.stock);
    if (opts.sort === 'price-asc') result = result.slice().sort((a, b) => a.price - b.price);
    if (opts.sort === 'price-desc') result = result.slice().sort((a, b) => b.price - a.price);
    if (opts.sort === 'rating') result = result.slice().sort((a, b) => (b.rating || 0) - (a.rating || 0));
    if (opts.sort === 'newest') result = result.slice().sort((a, b) => (b.isNew ? 1 : 0) - (a.isNew ? 1 : 0));
    return result;
  }

  function renderCard(product) {
    const badge = product.compareAt ? `<span class="product-card-badge badge-sale">Sale</span>`
      : product.isNew ? `<span class="product-card-badge badge-new">New</span>`
      : !product.stock ? `<span class="product-card-badge badge-out">Sold Out</span>` : '';
    const oldPrice = product.compareAt ? `<span class="price-original">$${product.compareAt.toFixed(2)}</span>` : '';
    const stars = '★'.repeat(Math.floor(product.rating || 5)) + '☆'.repeat(5 - Math.floor(product.rating || 5));
    return `
      <div class="product-card" data-reveal>
        <a href="product.html?id=${product.id}" class="product-card-image">
          ${badge}
          <img src="${product.images[0]}" alt="${product.name}" loading="lazy">
        </a>
        <div class="product-card-actions">
          <button class="btn btn-sm quick-add-btn" onclick="Cart.add('${product.id}');">Add to Cart</button>
        </div>
        <div class="product-card-info">
          <div class="product-card-category">${(product.subcategory || product.category || '').replace(/-/g, ' ')}</div>
          <a href="product.html?id=${product.id}"><h4 class="product-card-title">${product.name}</h4></a>
          <div class="product-card-rating">
            <span class="stars">${stars}</span>
            <span class="count">(${product.reviews || 0})</span>
          </div>
          <div class="product-card-price">
            <span class="price-current">$${product.price.toFixed(2)}</span>
            ${oldPrice}
          </div>
        </div>
      </div>`;
  }

  function renderGrid(containerId, products) {
    const container = document.getElementById(containerId);
    if (!container) return;
    // Show skeleton first
    const count = Math.min(products.length || 6, 12);
    if (count === 0) {
      container.innerHTML = '<p style="text-align:center;color:var(--text-muted);padding:40px">No products found.</p>';
      return;
    }
    container.innerHTML = Array(count).fill(0).map(() =>
      '<div class="skeleton-card"><div class="skeleton-img"></div><div style="padding:16px"><div class="skeleton-line medium"></div><div class="skeleton-line short"></div><div class="skeleton-line medium"></div></div></div>'
    ).join('');
    // Render actual products after brief delay
    setTimeout(() => {
      container.innerHTML = products.map(renderCard).join('');
      if (typeof Anim !== 'undefined') Anim.initScrollReveal();
    }, 150);
  }

  function renderProductDetail(product) {
    const container = document.getElementById('product-detail');
    if (!container || !product) return;
    const oldPrice = product.compareAt ? `<span class="price-original">$${product.compareAt.toFixed(2)}</span>` : '';
    const stars = '★'.repeat(Math.floor(product.rating || 5)) + '☆'.repeat(5 - Math.floor(product.rating || 5));
    const variants = product.variants ? product.variants.map((v, i) =>
      `<div class="variant-option ${i === 0 ? 'active' : ''}" data-variant='${JSON.stringify(v)}'>${v.name}</div>`
    ).join('') : '';

    container.innerHTML = `
      <div class="product-gallery">
        <div class="product-main-image">
          <img src="${product.images[0]}" alt="${product.name}" id="main-product-image">
        </div>
        ${product.images.length > 1 ? `
        <div class="product-thumbnails">
          ${product.images.map((img, i) => `
            <div class="product-thumb ${i === 0 ? 'active' : ''}" onclick="Products.changeMainImage(this, '${img}')">
              <img src="${img}" alt="${product.name} ${i + 1}">
            </div>
          `).join('')}
        </div>` : ''}
      </div>
      <div class="product-info">
        <div class="product-card-category">${(product.subcategory || product.category || '').replace(/-/g, ' ')}</div>
        <h1>${product.name}</h1>
        <div class="rating-row">
          <span class="stars">${stars}</span>
          <span style="font-size:var(--fs-sm);color:var(--text-muted)">${product.rating || 5.0}</span>
          <a href="#" class="review-link">${product.reviews || 0} reviews</a>
        </div>
        <div class="product-price-row">
          <span class="price-current">$${product.price.toFixed(2)}</span>
          ${oldPrice}
        </div>
        <p class="product-short-desc">${product.description}</p>
        ${variants ? `
        <div class="variant-selector">
          <h4>Select Option</h4>
          <div class="variant-options" id="variant-options">${variants}</div>
        </div>` : ''}
        <div style="margin-bottom:var(--space-md)">
          <h4 style="font-size:var(--fs-sm);margin-bottom:var(--space-sm)">Quantity</h4>
          <div class="qty-selector">
            <button class="qty-btn" onclick="Products.changeQty(-1)">−</button>
            <input class="qty-input" type="text" value="1" id="product-qty" readonly>
            <button class="qty-btn" onclick="Products.changeQty(1)">+</button>
          </div>
        </div>
        <div class="product-actions-row">
          <button class="btn btn-primary btn-lg" style="flex:1" onclick="Products.addToCart('${product.id}')">Add to Cart</button>
          <button class="btn btn-outline btn-lg" onclick="Products.buyNow('${product.id}')">Buy Now</button>
        </div>
        <div class="product-meta">
          <div class="product-meta-item">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 13l4 4L19 7"/></svg>
            <span>In Stock — Ships within 24 hours</span>
          </div>
          <div class="product-meta-item">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="3" width="15" height="13"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>
            <span>Free shipping on orders over $75</span>
          </div>
          <div class="product-meta-item">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 12a9 9 0 1018 0 9 9 0 00-18 0z"/><path d="M12 8v4l3 3"/></svg>
            <span>7-day return policy</span>
          </div>
          <div class="product-meta-item">
            <span style="font-size:var(--fs-xs);color:var(--text-muted)">SKU: ${product.sku}</span>
          </div>
        </div>
      </div>`;

    // Tabs
    const tabsContainer = document.getElementById('product-tabs');
    if (tabsContainer) {
      tabsContainer.innerHTML = `
        <div class="tab-headers">
          <div class="tab-header active" data-tab="desc">Description</div>
          <div class="tab-header" data-tab="specs">Specifications</div>
          <div class="tab-header" data-tab="reviews">Reviews</div>
          <div class="tab-header" data-tab="shipping">Shipping</div>
        </div>
        <div class="tab-content active" data-content="desc">
          <p>${product.description}</p>
          ${product.features ? `<h4>Key Features</h4><ul>${product.features.map(f => `<li>${f}</li>`).join('')}</ul>` : ''}
        </div>
        <div class="tab-content" data-content="specs">
          <table class="spec-table">
            <tr><th>SKU</th><td>${product.sku}</td></tr>
            <tr><th>Category</th><td>${product.category.replace(/-/g, ' ')}</td></tr>
            <tr><th>Subcategory</th><td>${(product.subcategory || '').replace(/-/g, ' ')}</td></tr>
            ${product.specs ? Object.entries(product.specs).map(([k, v]) => `<tr><th>${k}</th><td>${v}</td></tr>`).join('') : ''}
          </table>
        </div>
        <div class="tab-content" data-content="reviews">
          <p>Customer reviews coming soon.</p>
        </div>
        <div class="tab-content" data-content="shipping">
          <p>Free standard shipping on orders over $75. Orders ship within 24 hours via USPS Priority or FedEx Ground. Delivery in 3-5 business days.</p>
          <p>7-day return policy. Items must be unused and in original packaging.</p>
        </div>
      `;
      tabsContainer.querySelectorAll('.tab-header').forEach(header => {
        header.setAttribute('tabindex', '0');
        header.setAttribute('role', 'tab');
        header.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); header.click(); } });
        header.addEventListener('click', () => {
          tabsContainer.querySelectorAll('.tab-header').forEach(h => h.classList.remove('active'));
          tabsContainer.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
          header.classList.add('active');
          tabsContainer.querySelector(`[data-content="${header.dataset.tab}"]`).classList.add('active');
        });
      });
    }

    // Variant selection
    document.querySelectorAll('.variant-option').forEach(opt => {
      opt.addEventListener('click', () => {
        document.querySelectorAll('.variant-option').forEach(o => o.classList.remove('active'));
        opt.classList.add('active');
      });
    });
  }

  function changeMainImage(thumb, src) {
    document.getElementById('main-product-image').src = src;
    document.querySelectorAll('.product-thumb').forEach(t => t.classList.remove('active'));
    thumb.classList.add('active');
  }

  let currentQty = 1;
  function changeQty(delta) {
    currentQty = Math.max(1, currentQty + delta);
    const input = document.getElementById('product-qty');
    if (input) input.value = currentQty;
  }

  function getSelectedVariant() {
    const active = document.querySelector('.variant-option.active');
    if (active) {
      try { return JSON.parse(active.dataset.variant); } catch { return null; }
    }
    return null;
  }

  function addToCart(productId) {
    const qty = currentQty || 1;
    const variant = getSelectedVariant();
    Cart.add(productId, qty, variant);
  }

  function buyNow(productId) {
    addToCart(productId);
    window.location.href = 'checkout.html';
  }

  return {
    all, findById, findByCategory, findBySubcategory,
    featured, bestsellers, search, filter,
    renderCard, renderGrid, renderProductDetail,
    changeMainImage, changeQty, addToCart, buyNow,
    CATEGORIES
  };
})();
