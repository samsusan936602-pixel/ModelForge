/**
 * ModelForge Auth System
 * Mock auth with localStorage, ready for backend JWT
 */

const Auth = (function() {
  const USER_KEY = 'modelforge_user';

  function getCurrentUser() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY));
    } catch(e) { return null; }
  }

  function isLoggedIn() {
    return !!API.getToken() && !!getCurrentUser();
  }

  async function login(email, password) {
    if (!email || !password) throw new Error('Email and password required');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new Error('Invalid email format');
    var res = await API.login(email, password);
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    return res.user;
  }

  async function register(data) {
    var name = data.name, email = data.email, password = data.password, confirm = data.confirm;
    if (!name || !email || !password) throw new Error('All fields required');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new Error('Invalid email format');
    if (password.length < 8) throw new Error('Password must be at least 8 characters');
    if (password !== confirm) throw new Error('Passwords do not match');
    var res = await API.register({ name: name, email: email, password: password });
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    return res.user;
  }

  function logout() {
    API.logout();
    localStorage.removeItem(USER_KEY);
    var b = (typeof Layout !== 'undefined' && Layout.getBasePath) ? Layout.getBasePath() : '';
    window.location.href = b + 'index.html';
  }

  function updateUI() {
    var user = getCurrentUser();
    var loginLinks = document.querySelectorAll('a[href$="login.html"], .nav-login-link');
    var logoutLinks = document.querySelectorAll('.nav-logout-link');

    if (user) {
      loginLinks.forEach(function(el) {
        if (el.classList.contains('icon-btn')) {
          el.setAttribute('href', '#');
          el.setAttribute('title', user.name + ' — Click to logout');
          el.setAttribute('aria-label', user.name + ' — Click to logout');
          el.onclick = function(e) { e.preventDefault(); Auth.logout(); return false; };
        } else {
          el.textContent = 'Logout (' + user.name + ')';
          el.setAttribute('href', '#');
          el.onclick = function(e) { e.preventDefault(); Auth.logout(); return false; };
        }
      });
      logoutLinks.forEach(function(el) { el.style.display = 'block'; });
    } else {
      loginLinks.forEach(function(el) {
        var b = (typeof Layout !== 'undefined' && Layout.getBasePath) ? Layout.getBasePath() : '';
        if (el.classList.contains('icon-btn')) {
          el.setAttribute('href', b + 'login.html');
          el.setAttribute('title', 'Account');
          el.setAttribute('aria-label', 'Account');
          el.onclick = null;
        } else {
          el.textContent = 'Account / Login';
          el.setAttribute('href', b + 'login.html');
          el.onclick = null;
        }
      });
      logoutLinks.forEach(function(el) { el.style.display = 'none'; });
    }
  }

  function requireAuth() {
    if (!isLoggedIn()) {
      var b = (typeof Layout !== 'undefined' && Layout.getBasePath) ? Layout.getBasePath() : '';
      window.location.href = b + 'login.html?redirect=' + encodeURIComponent(window.location.pathname);
      return false;
    }
    return true;
  }

  return { getCurrentUser: getCurrentUser, isLoggedIn: isLoggedIn, login: login, register: register, logout: logout, updateUI: updateUI, requireAuth: requireAuth };
})();
