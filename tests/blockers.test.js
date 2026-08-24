const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '..');

function read(relativePath) {
  return fs.readFileSync(path.join(ROOT, relativePath), 'utf8');
}

function createStorage() {
  const values = new Map();
  return {
    getItem(key) {
      return values.has(key) ? values.get(key) : null;
    },
    setItem(key, value) {
      values.set(key, String(value));
    },
    removeItem(key) {
      values.delete(key);
    }
  };
}

function loadAuth() {
  const localStorage = createStorage();
  const context = {
    API: {
      getToken() {
        return localStorage.getItem('modelforge_token');
      },
      async login(email) {
        return { user: { id: 'test-user', email, name: 'Reviewer' } };
      },
      async register(data) {
        return { user: { id: 'test-user', email: data.email, name: data.name } };
      },
      logout() {}
    },
    console,
    localStorage,
    window: { location: { href: '', pathname: '/' } }
  };
  vm.createContext(context);
  vm.runInContext(read('assets/js/auth.js') + '\nglobalThis.__Auth = Auth;', context);
  return context.__Auth;
}

function loadAPI({ mode, fetch }) {
  const localStorage = createStorage();
  const context = {
    console,
    fetch,
    localStorage,
    MODELFORGE_API_CONFIG: {
      mode,
      baseURL: 'https://api.example.test'
    },
    URLSearchParams
  };
  vm.createContext(context);
  vm.runInContext(read('assets/js/api.js') + '\nglobalThis.__API = API;', context);
  return { API: context.__API, localStorage };
}

test('every checkout inline script parses successfully', () => {
  const html = read('checkout.html');
  const scripts = html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/gi);

  for (const [index, match] of [...scripts].entries()) {
    if (!match[1].trim()) continue;
    assert.doesNotThrow(
      () => new vm.Script(match[1], { filename: `checkout.html#inline-${index + 1}` })
    );
  }
});

test('login accepts a normal email address', async () => {
  const Auth = loadAuth();
  const user = await Auth.login('reviewer@example.com', 'Password123');
  assert.equal(user.email, 'reviewer@example.com');
});

test('registration accepts a normal email address', async () => {
  const Auth = loadAuth();
  const user = await Auth.register({
    name: 'Reviewer',
    email: 'reviewer@example.com',
    password: 'Password123',
    confirm: 'Password123'
  });
  assert.equal(user.email, 'reviewer@example.com');
});

test('live API mode propagates an HTTP authentication error', async () => {
  const { API, localStorage } = loadAPI({
    mode: 'live',
    fetch: async () => ({
      ok: false,
      status: 401,
      async json() {
        return { message: 'Invalid credentials' };
      }
    })
  });

  await assert.rejects(
    () => API.login('reviewer@example.com', 'wrong-password'),
    /Invalid credentials/
  );
  assert.equal(localStorage.getItem('modelforge_token'), null);
});

test('mock API mode still provides the local login fallback', async () => {
  const { API } = loadAPI({
    mode: 'mock',
    fetch: async () => {
      throw new Error('Backend unavailable');
    }
  });

  const result = await API.login('reviewer@example.com', 'Password123');
  assert.equal(result.token, 'mock-token');
  assert.equal(result.user.email, 'reviewer@example.com');
});

test('checkout shipping cards expose dedicated cost elements', () => {
  const html = read('checkout.html');
  const checkoutJS = read('assets/js/checkout.js');

  assert.match(html, /id="ship-standard-cost"/);
  assert.match(html, /id="ship-express-cost"/);
  assert.match(checkoutJS, /getElementById\(['"]ship-standard-cost['"]\)/);
  assert.match(checkoutJS, /getElementById\(['"]ship-express-cost['"]\)/);
});
