const API_BASE = '/api';
const form = document.getElementById('listingForm');
const toast = document.getElementById('toast');
const formAlert = document.getElementById('formAlert');
const loginPanel = document.getElementById('loginPanel');
const loginForm = document.getElementById('loginForm');
const loginError = document.getElementById('loginError');
const appContent = document.getElementById('appContent');
const headerUser = document.getElementById('headerUser');
let csrfToken = '';

const { toEn, toFa, todayJalali, rules } = Validators;
const today = todayJalali();
const todayStr = toFa(`${today[0]}/${String(today[1]).padStart(2, '0')}/${String(today[2]).padStart(2, '0')}`);
document.getElementById('date').value = todayStr;

async function refreshCsrfToken() {
  const response = await fetch(`${API_BASE}/csrf-token`, {
    credentials: 'same-origin',
    headers: { Accept: 'application/json' }
  });
  const result = await response.json();
  if (!response.ok || !result.csrf_token) {
    throw new Error('دریافت توکن امنیتی ناموفق بود. صفحه را دوباره بارگذاری کن.');
  }
  csrfToken = result.csrf_token;
}

async function apiRequest(path, options = {}) {
  const method = (options.method || 'GET').toUpperCase();
  const headers = { Accept: 'application/json', ...(options.headers || {}) };
  if (options.body && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    if (!csrfToken) await refreshCsrfToken();
    headers['X-CSRFToken'] = csrfToken;
  }
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    method,
    headers,
    credentials: 'same-origin'
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(payload?.error?.message || 'درخواست انجام نشد.');
    error.status = response.status;
    error.fields = payload?.error?.fields || {};
    error.code = payload?.error?.code;
    throw error;
  }
  return payload;
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 2800);
}

function showLoggedIn(user) {
  if (user.role !== 'STUDENT') {
    loginError.textContent = 'این بخش مخصوص حساب دانشجویی است.';
    return;
  }
  loginPanel.hidden = true;
  appContent.hidden = false;
  headerUser.hidden = false;
  document.getElementById('userName').textContent = user.name;
  loginError.textContent = '';
}

function showLoggedOut() {
  appContent.hidden = true;
  headerUser.hidden = true;
  loginPanel.hidden = false;
}

async function restoreSession() {
  try {
    await refreshCsrfToken();
    const result = await apiRequest('/auth/me');
    showLoggedIn(result.user);
  } catch (error) {
    showLoggedOut();
    if (error.status && error.status !== 401) {
      loginError.textContent = 'ارتباط با سرور برقرار نشد. دوباره تلاش کن.';
    }
  }
}

loginForm.addEventListener('submit', async event => {
  event.preventDefault();
  loginError.textContent = '';
  const button = document.getElementById('loginBtn');
  button.disabled = true;
  try {
    await refreshCsrfToken();
    const result = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        university_email: loginForm.elements.university_email.value.trim(),
        password: loginForm.elements.password.value
      })
    });
    if (result.user.role !== 'STUDENT') {
      await apiRequest('/auth/logout', { method: 'POST' }).catch(() => {});
      throw new Error('این صفحه برای حساب دانشجویی است؛ با حساب دانشجو وارد شو.');
    }
    loginForm.reset();
    showLoggedIn(result.user);
  } catch (error) {
    loginError.textContent = error.message || 'ورود انجام نشد. اطلاعات را بررسی کن.';
  } finally {
    button.disabled = false;
  }
});

document.getElementById('logout').addEventListener('click', async event => {
  event.preventDefault();
  try {
    await apiRequest('/auth/logout', { method: 'POST' });
    showLoggedOut();
    showToast('با موفقیت خارج شدی.');
  } catch (error) {
    showToast(error.message || 'خروج انجام نشد.');
  }
});

function validateField(name) {
  const el = form.elements[name];
  const msg = rules[name](el.value, today);
  el.classList.toggle('invalid', !!msg);
  form.querySelector(`[data-for="${name}"]`).textContent = msg;
  return !msg;
}

Object.keys(rules).forEach(name => {
  form.elements[name].addEventListener('blur', () => validateField(name));
  form.elements[name].addEventListener('input', () => {
    if (form.elements[name].classList.contains('invalid')) validateField(name);
    if (!form.querySelector('.invalid')) formAlert.classList.remove('show');
  });
});

const successModal = document.getElementById('successModal');
const successOk = document.getElementById('successOk');

function openSuccess() {
  successModal.classList.add('show');
  successOk.focus();
}
function closeSuccess() {
  successModal.classList.remove('show');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
successOk.addEventListener('click', closeSuccess);
successModal.addEventListener('click', event => {
  if (event.target === successModal) closeSuccess();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') closeSuccess();
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  const results = Object.keys(rules).map(validateField);
  if (results.includes(false)) {
    formAlert.classList.add('show');
    formAlert.scrollIntoView({ behavior: 'smooth', block: 'center' });
    form.querySelector('.invalid')?.focus({ preventScroll: true });
    return;
  }

  formAlert.classList.remove('show');
  const data = {
    type: form.elements.type.value.toUpperCase(),
    title: form.elements.title.value.trim(),
    description: form.elements.desc.value.trim(),
    category: form.elements.category.value,
    location: form.elements.place.value.trim(),
    item_date: toEn(form.elements.date.value.trim())
  };

  const button = document.getElementById('submitBtn');
  button.disabled = true;
  try {
    await apiRequest('/listings', {
      method: 'POST',
      body: JSON.stringify(data)
    });
    openSuccess();
    form.reset();
    document.getElementById('date').value = todayStr;
  } catch (error) {
    if (error.status === 401) {
      showLoggedOut();
      loginError.textContent = 'نشستت منقضی شده؛ دوباره وارد شو.';
      return;
    }
    const fieldMap = {
      title: 'title',
      description: 'desc',
      category: 'category',
      location: 'place',
      item_date: 'date',
      type: 'type'
    };
    Object.entries(error.fields || {}).forEach(([field, message]) => {
      const inputName = fieldMap[field];
      if (!inputName) return;
      const input = form.elements[inputName];
      input.classList.add('invalid');
      const errorNode = form.querySelector(`[data-for="${inputName}"]`);
      if (errorNode) errorNode.textContent = message;
    });
    showToast(error.message || 'ثبت آگهی انجام نشد. دوباره امتحان کن.');
  } finally {
    button.disabled = false;
  }
});

document.getElementById('cancelBtn').addEventListener('click', () => {
  if (confirm('آگهی ذخیره نمی‌شه. مطمئنی؟')) history.back();
});

restoreSession();
