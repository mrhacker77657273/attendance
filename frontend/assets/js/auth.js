// Handles both login.html and register forms embedded in login.html

function guardAuthPage() {
  if (Api.isLoggedIn()) window.location.href = "dashboard.html";
}

function guardProtectedPage() {
  if (!Api.isLoggedIn()) window.location.href = "login.html";
}

async function handleLogin(event) {
  event.preventDefault();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const errorEl = document.getElementById("error-msg");
  const btn = document.getElementById("submit-btn");

  errorEl.textContent = "";
  btn.disabled = true;
  btn.textContent = "Signing in...";

  try {
    const { access_token } = await Api.login(email, password);
    Api.setToken(access_token);
    window.location.href = "dashboard.html";
  } catch (err) {
    errorEl.textContent = err.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Sign in";
  }
}

async function handleRegister(event) {
  event.preventDefault();
  const name = document.getElementById("reg-name").value.trim();
  const email = document.getElementById("reg-email").value.trim();
  const password = document.getElementById("reg-password").value;
  const errorEl = document.getElementById("reg-error-msg");
  const btn = document.getElementById("reg-submit-btn");

  errorEl.textContent = "";
  btn.disabled = true;
  btn.textContent = "Creating account...";

  try {
    const { access_token } = await Api.register(name, email, password);
    Api.setToken(access_token);
    window.location.href = "dashboard.html";
  } catch (err) {
    errorEl.textContent = err.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Create account";
  }
}

function logout() {
  Api.clearToken();
  window.location.href = "login.html";
}
