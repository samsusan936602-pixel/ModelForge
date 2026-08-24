/**
 * ModelForge API Layer
 * Backend interface wrapper.
 * For a live backend, set MODELFORGE_API_CONFIG before this script loads:
 * { mode: 'live', baseURL: 'https://api.example.com' }
 */

const API = (function() {
  const defaultConfig = {
    mode: 'mock',
    baseURL: '/api/v1'
  };
  const runtimeConfig = (typeof globalThis !== 'undefined' && globalThis.MODELFORGE_API_CONFIG) || {};
  const config = { ...defaultConfig, ...runtimeConfig };
  const baseURL = config.baseURL;
  const mockMode = config.mode === 'mock';
  const tokenKey = 'modelforge_token';

  function getToken() {
    return localStorage.getItem(tokenKey);
  }

  function setToken(token) {
    if (token) localStorage.setItem(tokenKey, token);
    else localStorage.removeItem(tokenKey);
  }

  async function request(path, options = {}) {
    const url = `${baseURL}${path}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    };
    const token = getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;

    try {
      const response = await fetch(url, { ...options, headers });
      if (!response.ok) {
        const error = await response.json().catch(() => ({ message: 'Request failed' }));
        throw new Error(error.message || `HTTP ${response.status}`);
      }
      return await response.json();
    } catch (err) {
      if (!mockMode) throw err;
      console.warn(`[API Mock] ${options.method || 'GET'} ${path} — using mock fallback`);
      return null;
    }
  }

  return {
    // ===== Auth =====
    async login(email, password) {
      // POST /auth/login → { token, user }
      const res = await request('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
      });
      if (res) { setToken(res.token); return res; }
      // Mock
      const user = { id: 'mock-1', email, name: email.split('@')[0] };
      setToken('mock-token');
      return { token: 'mock-token', user };
    },

    async register(data) {
      const res = await request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(data)
      });
      if (res) { setToken(res.token); return res; }
      const user = { id: 'mock-2', email: data.email, name: data.name || data.email.split('@')[0] };
      setToken('mock-token');
      return { token: 'mock-token', user };
    },

    logout() { setToken(null); },

    async getProfile() {
      const res = await request('/auth/profile');
      return res;
    },

    isLoggedIn() { return !!getToken(); },

    // ===== Products =====
    async getProducts(params = {}) {
      const query = new URLSearchParams(params).toString();
      const res = await request(`/products${query ? '?' + query : ''}`);
      return res; // null → use local PRODUCTS
    },

    async getProduct(id) {
      const res = await request(`/products/${id}`);
      return res;
    },

    async getCategories() {
      const res = await request('/categories');
      return res;
    },

    // ===== Cart =====
    async getCart() {
      const res = await request('/cart');
      return res;
    },

    async addToCart(productId, quantity = 1, variant = null) {
      const res = await request('/cart/items', {
        method: 'POST',
        body: JSON.stringify({ productId, quantity, variant })
      });
      return res;
    },

    async updateCartItem(itemId, quantity) {
      const res = await request(`/cart/items/${itemId}`, {
        method: 'PUT',
        body: JSON.stringify({ quantity })
      });
      return res;
    },

    async removeFromCart(itemId) {
      const res = await request(`/cart/items/${itemId}`, { method: 'DELETE' });
      return res;
    },

    // ===== Orders =====
    async createOrder(orderData) {
      const res = await request('/orders', {
        method: 'POST',
        body: JSON.stringify(orderData)
      });
      if (res) return res;
      // Mock
      return { id: 'ORD-' + Date.now(), status: 'pending', ...orderData };
    },

    async getOrders() {
      const res = await request('/orders');
      return res;
    },

    // ===== Newsletter =====
    async subscribeNewsletter(email) {
      const res = await request('/newsletter/subscribe', {
        method: 'POST',
        body: JSON.stringify({ email })
      });
      if (res) return res;
      return { success: true, message: 'Subscribed successfully' };
    },

    // ===== Contact =====
    async sendContact(data) {
      const res = await request('/contact', {
        method: 'POST',
        body: JSON.stringify(data)
      });
      if (res) return res;
      return { success: true, message: 'Message sent' };
    },

    // ===== Utility =====
    getToken,
    setToken
  };
})();
