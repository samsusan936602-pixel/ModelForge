/**
 * ModelForge App — Main Entry
 * Shared components, toast, init
 */

// ===== Toast System =====
const Toast = (function() {
  function ensureContainer() {
    let container = document.querySelector('.toast-container');
    if (!container) {
      container = document.createElement('div');
      container.className = 'toast-container';
      container.setAttribute('role', 'status');
      container.setAttribute('aria-live', 'polite');
      container.setAttribute('aria-atomic', 'true');
      document.body.appendChild(container);
    }
    return container;
  }
  function show(message, type) {
    type = type || 'info';
    const container = ensureContainer();
    const toast = document.createElement('div');
    toast.className = 'toast ' + type;
    const icon = type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ';
    toast.innerHTML = '<span style="font-size:18px">' + icon + '</span><span>' + message + '</span>';
    container.appendChild(toast);
    setTimeout(function() {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(100%)';
      setTimeout(function() { toast.remove(); }, 300);
    }, 3000);
  }
  return { show: show };
})();

// ===== Shared Header/Footer =====
const Layout = (function() {
  // Detect if we're in a subdirectory (e.g., policies/)
  function getBasePath() {
    var p = window.location.pathname;
    var dir = p.substring(0, p.lastIndexOf('/'));
    if (dir.endsWith('/policies') || dir.endsWith('/policies/')) return '../';
    return '';
  }

  function getHeader() {
    var b = getBasePath();
    return [
      '<header class="site-header">',
      '  <div class="header-inner">',
      '    <a href="' + b + 'index.html" class="logo">',
      '      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>',
      '      MODEL<span>FORGE</span>',
      '    </a>',
      '    <nav class="nav">',
      '      <ul class="nav-list">',
      '        <li class="nav-item"><a href="' + b + 'index.html" class="nav-link">Home</a></li>',
      '        <li class="nav-item">',
      '          <a href="' + b + 'shop.html" class="nav-link">Shop</a>',
      '          <div class="dropdown">',
      '            <div class="dropdown-title">Categories</div>',
      '            <a href="' + b + 'shop.html?category=precision-tools">Precision Tools</a>',
      '            <a href="' + b + 'shop.html?category=painting">Painting</a>',
      '            <a href="' + b + 'shop.html?category=workspace">Workspace</a>',
      '            <a href="' + b + 'shop.html?category=storage">Storage</a>',
      '            <a href="' + b + 'shop.html?category=display">Display</a>',
      '          </div>',
      '        </li>',
      '        <li class="nav-item"><a href="' + b + 'bundles.html" class="nav-link">Bundles</a></li>',
      '        <li class="nav-item"><a href="' + b + 'learn.html" class="nav-link">Learn</a></li>',
      '        <li class="nav-item"><a href="' + b + 'about.html" class="nav-link">About</a></li>',
      '      </ul>',
      '    </nav>',
      '    <div class="header-search">',
      '      <span class="header-search-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg></span>',
      '      <input type="text" id="header-search-input" placeholder="Search tools, brushes, mats..." autocomplete="off" aria-label="Search products">',
      '      <div class="search-dropdown" id="search-dropdown" role="listbox"></div>',
      '    </div>',
      '    <div class="header-actions">',
      '      <a href="' + b + 'login.html" class="icon-btn" title="Account" aria-label="Account">',
      '        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
      '      </a>',
      '      <a href="' + b + 'cart.html" class="icon-btn" title="Cart" aria-label="Shopping cart">',
      '        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"/></svg>',
      '        <span class="cart-badge" style="display:none">0</span>',
      '      </a>',
      '      <button class="menu-toggle" aria-label="Toggle menu" aria-expanded="false"><span></span><span></span><span></span></button>',
      '    </div>',
      '  </div>',
      '</header>',
      '<div class="mobile-nav" role="dialog" aria-label="Navigation menu">',
      '  <div class="mobile-nav-list">',
      '    <div style="margin-bottom:var(--space-md)"><input type="text" id="mobile-search-input" placeholder="Search products..." aria-label="Search products" style="width:100%;padding:12px 16px;background:var(--bg-input);border:1px solid var(--border);border-radius:var(--radius-sm);color:var(--text-primary);font-size:var(--fs-base)"><div id="mobile-search-results" style="margin-top:8px"></div></div>',
      '    <a href="' + b + 'index.html">Home</a>',
      '    <a href="' + b + 'shop.html">Shop</a>',
      '    <a href="' + b + 'shop.html?category=precision-tools" class="sub-links">Precision Tools</a>',
      '    <a href="' + b + 'shop.html?category=painting" class="sub-links">Painting</a>',
      '    <a href="' + b + 'shop.html?category=workspace" class="sub-links">Workspace</a>',
      '    <a href="' + b + 'shop.html?category=storage" class="sub-links">Storage</a>',
      '    <a href="' + b + 'shop.html?category=display" class="sub-links">Display</a>',
      '    <a href="' + b + 'bundles.html">Bundles</a>',
      '    <a href="' + b + 'learn.html">Learn</a>',
      '    <a href="' + b + 'about.html">About</a>',
      '    <a href="' + b + 'login.html" class="nav-login-link">Account / Login</a>',
      '    <a href="#" class="nav-logout-link" style="display:none" onclick="Auth.logout();return false;">Logout</a>',
      '  </div>',
      '</div>'
    ].join('\n');
  }

  function getFooter() {
    var b = getBasePath();
    return [
      '<footer class="site-footer">',
      '  <div class="container">',
      '    <div class="footer-grid">',
      '      <div class="footer-brand">',
      '        <a href="' + b + 'index.html" class="logo">',
      '          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:28px;height:28px" aria-hidden="true"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>',
      '          MODEL<span style="color:var(--accent)">FORGE</span>',
      '        </a>',
      '        <p>Precision tools and accessories for model builders. Gunpla, scale models, miniatures, and dioramas.</p>',
      '        <div class="social-links">',
      '          <a href="#" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.37A4 4 0 1112.63 8 4 4 0 0116 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg></a>',
      '          <a href="#" aria-label="YouTube"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M22.54 6.42a2.78 2.78 0 00-1.94-2C18.88 4 12 4 12 4s-6.88 0-8.6.46a2.78 2.78 0 00-1.94 2A29 29 0 0011 17a29 29 0 002.54.42A29 29 0 0023 12a2.78 2.78 0 00-.46-1.58z"/><polygon points="9.75 15.02 15.5 11.75 9.75 8.48 9.75 15.02"/></svg></a>',
      '          <a href="#" aria-label="Twitter"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M23 3a10.9 10.9 0 01-3.14 1.53 4.48 4.48 0 00-7.86 3v1A10.66 10.66 0 013 4s-4 9 5 13a11.64 11.64 0 01-7 2c9 5 20 0 20-11.5a4.5 4.5 0 00-.08-.83A7.72 7.72 0 0023 3z"/></svg></a>',
      '          <a href="#" aria-label="Discord"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.317 4.37a19.79 19.79 0 00-4.885-1.515.074.074 0 00-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 00-5.487 0 12.64 12.64 0 00-.617-1.25.077.077 0 00-.079-.037A19.736 19.736 0 003.677 4.37a.07.07 0 00-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 00.031.057 19.9 19.9 0 005.993 3.03.078.078 0 00.084-.028c.462-.63.874-1.295 1.226-1.994a.076.076 0 00-.041-.106 13.107 13.107 0 01-1.872-.892.077.077 0 01-.008-.128 10.2 10.2 0 00.372-.292.074.074 0 01.077-.01c3.928 1.793 8.18 1.793 12.062 0a.074.074 0 01.078.01c.12.098.246.198.373.292a.077.077 0 01-.006.127 12.299 12.299 0 01-1.873.892.077.077 0 00-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 00.084.028 19.839 19.839 0 006.002-3.03.077.077 0 00.032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 00-.031-.03zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418z"/></svg></a>',
      '        </div>',
      '      </div>',
      '      <div class="footer-col"><h4>Shop</h4><ul>',
      '        <li><a href="' + b + 'shop.html?category=precision-tools">Precision Tools</a></li>',
      '        <li><a href="' + b + 'shop.html?category=painting">Painting</a></li>',
      '        <li><a href="' + b + 'shop.html?category=workspace">Workspace</a></li>',
      '        <li><a href="' + b + 'shop.html?category=storage">Storage</a></li>',
      '        <li><a href="' + b + 'shop.html?category=display">Display</a></li>',
      '        <li><a href="' + b + 'bundles.html">Bundles</a></li>',
      '      </ul></div>',
      '      <div class="footer-col"><h4>Learn</h4><ul>',
      '        <li><a href="' + b + 'learn.html">Beginner Guide</a></li>',
      '        <li><a href="' + b + 'learn.html">Tutorials</a></li>',
      '        <li><a href="' + b + 'about.html">About Us</a></li>',
      '        <li><a href="' + b + 'contact.html">Contact</a></li>',
      '      </ul></div>',
      '      <div class="footer-col"><h4>Policies</h4><ul>',
      '        <li><a href="' + b + 'policies/shipping.html">Shipping Policy</a></li>',
      '        <li><a href="' + b + 'policies/returns.html">Return Policy</a></li>',
      '        <li><a href="' + b + 'policies/refund-policy.html">Refund Policy</a></li>',
      '        <li><a href="' + b + 'policies/warranty.html">Warranty</a></li>',
      '        <li><a href="' + b + 'policies/privacy.html">Privacy Policy</a></li>',
      '        <li><a href="' + b + 'policies/cookie-policy.html">Cookie Policy</a></li>',
      '        <li><a href="' + b + 'policies/terms.html">Terms of Service</a></li>',
      '      </ul></div>',
      '      <div class="footer-col"><h4>Support</h4><ul>',
      '        <li><a href="' + b + 'policies/faq.html">FAQ</a></li>',
      '        <li><a href="' + b + 'contact.html">Help Center</a></li>',
      '        <li><a href="' + b + 'policies/shipping.html">Shipping Info</a></li>',
      '        <li><a href="' + b + 'policies/returns.html">Returns</a></li>',
      '        <li><a href="' + b + 'policies/product-safety.html">Product Safety</a></li>',
      '        <li><a href="' + b + 'policies/accessibility.html">Accessibility</a></li>',
      '        <li><a href="' + b + 'policies/do-not-sell.html">Do Not Sell My Info</a></li>',
      '      </ul></div>',
      '    </div>',
      '    <div class="footer-bottom">',
      '      <p>&copy; 2026 ModelForge. Operated by PEREVA MERCANTILE LLC · Pocatello, Idaho, USA. All rights reserved.</p>',
      '      <div class="payment-icons">',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/visa.svg" alt="Visa" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/master.svg" alt="Mastercard" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/american_express.svg" alt="American Express" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/paypal.svg" alt="PayPal" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/apple_pay.svg" alt="Apple Pay" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/google_pay.svg" alt="Google Pay" loading="lazy" width="38" height="24"></span>',
      '        <span class="payment-icon-frame"><img class="payment-icon" src="' + b + 'assets/images/payment-icons/shopify_pay.svg" alt="Shop Pay" loading="lazy" width="38" height="24"></span>',
      '      </div>',
      '    </div>',
      '  </div>',
      '</footer>'
    ].join('\n');
  }

  function inject() {
    var headerSlot = document.getElementById('header-slot');
    var footerSlot = document.getElementById('footer-slot');
    if (headerSlot) headerSlot.innerHTML = getHeader();
    if (footerSlot) footerSlot.innerHTML = getFooter();
    // Mark active nav
    var path = window.location.pathname.split('/').pop() || 'index.html';
    document.querySelectorAll('.nav-link').forEach(function(link) {
      var href = link.getAttribute('href');
      if (href && href.indexOf(path) !== -1 && path !== '') link.classList.add('active');
    });
    // Update cart badge
    if (typeof Cart !== 'undefined') Cart.updateBadge();
    // Update auth UI
    if (typeof Auth !== 'undefined') Auth.updateUI();
    // Init search
    initSearch();
    initMobileSearch();
    // Init mobile menu keyboard support
    initMobileMenuKeyboard();
  }

  // ===== Search =====
  function initSearch() {
    var input = document.getElementById('header-search-input');
    var dropdown = document.getElementById('search-dropdown');
    if (!input || !dropdown) return;
    var b = (typeof Layout !== 'undefined') ? '' : '';
    var debounceTimer;
    input.addEventListener('input', function() {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(function() {
        var query = input.value.trim().toLowerCase();
        if (query.length < 2) { dropdown.classList.remove('active'); return; }
        var results = (typeof Products !== 'undefined') ? Products.search(query).slice(0, 8) : [];
        if (results.length === 0) {
          dropdown.innerHTML = '<div class="search-no-results">No products found for "' + query + '"</div>';
        } else {
          dropdown.innerHTML = results.map(function(p) {
            var b = getBasePath();
            return '<a href="' + b + 'product.html?id=' + p.id + '" class="search-result-item">' +
              '<img src="' + (b ? b + p.images[0] : p.images[0]) + '" alt="' + p.name + '">' +
              '<div class="info"><h5>' + p.name + '</h5>' +
              '<span class="cat">' + p.category.replace(/-/g, ' ') + '</span>' +
              '<span class="price">$' + p.price.toFixed(2) + '</span></div></a>';
          }).join('');
        }
        dropdown.classList.add('active');
      }, 200);
    });
    document.addEventListener('click', function(e) {
      if (!input.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.classList.remove('active');
      }
    });
    input.addEventListener('focus', function() {
      if (input.value.trim().length >= 2) dropdown.classList.add('active');
    });
  }

  // Mobile search
  function initMobileSearch() {
    var input = document.getElementById('mobile-search-input');
    var results = document.getElementById('mobile-search-results');
    if (!input || !results) return;
    var timer;
    input.addEventListener('input', function() {
      clearTimeout(timer);
      timer = setTimeout(function() {
        var q = input.value.trim().toLowerCase();
        if (q.length < 2) { results.innerHTML = ''; return; }
        var found = (typeof Products !== 'undefined') ? Products.search(q).slice(0, 5) : [];
        if (found.length === 0) {
          results.innerHTML = '<p style="padding:8px;color:var(--text-muted);font-size:14px">No results</p>';
        } else {
          var b = getBasePath();
          results.innerHTML = found.map(function(p) {
            return '<a href="' + b + 'product.html?id=' + p.id + '" style="display:flex;gap:8px;padding:8px;border-bottom:1px solid var(--border);color:var(--text-secondary)">' +
              '<img src="' + (b ? b + p.images[0] : p.images[0]) + '" style="width:40px;height:40px;border-radius:4px;object-fit:cover">' +
              '<div><div style="font-size:14px;color:var(--text-primary)">' + p.name.substring(0, 40) + '</div>' +
              '<div style="font-size:12px;color:var(--accent)">$' + p.price.toFixed(2) + '</div></div></a>';
          }).join('');
        }
      }, 250);
    });
  }

  // Mobile menu keyboard support
  function initMobileMenuKeyboard() {
    var toggle = document.querySelector('.menu-toggle');
    var mobileNav = document.querySelector('.mobile-nav');
    if (!toggle || !mobileNav) return;
    toggle.setAttribute('tabindex', '0');
    toggle.setAttribute('role', 'button');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggle.click();
      }
    });
    // Update aria-expanded when toggled
    var observer = new MutationObserver(function() {
      toggle.setAttribute('aria-expanded', toggle.classList.contains('active') ? 'true' : 'false');
    });
    observer.observe(toggle, { attributes: true, attributeFilter: ['class'] });
    // Close on Escape
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && mobileNav.classList.contains('active')) {
        toggle.classList.remove('active');
        mobileNav.classList.remove('active');
        document.body.style.overflow = '';
      }
    });
  }

  return { inject: inject, getHeader: getHeader, getFooter: getFooter, getBasePath: getBasePath };
})();

// ===== Init on DOM Ready =====
document.addEventListener('DOMContentLoaded', function() {
  Layout.inject();
  if (typeof Anim !== 'undefined') Anim.init();
});
