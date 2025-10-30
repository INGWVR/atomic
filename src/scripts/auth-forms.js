/**
 * Auth Forms JavaScript для Атомной Лавки
 * Обработка форм входа и регистрации
 */

// AUTH_API_URL объявлена в auth.js

// DOM элементы
let loginForm;
let registerForm;
let authError;
let authSuccess;

/**
 * Инициализация при загрузке страницы
 */
document.addEventListener("DOMContentLoaded", function () {
  console.log("🔐 Инициализация форм авторизации...");

  // Получаем элементы
  loginForm = document.getElementById("login-form");
  registerForm = document.getElementById("register-form");
  authError = document.getElementById("auth-error");
  authSuccess = document.getElementById("auth-success");

  // Проверяем, авторизован ли уже пользователь
  checkIfAlreadyLoggedIn();

  // Настройка обработчиков форм
  if (loginForm) {
    loginForm.addEventListener("submit", handleLogin);
  }

  if (registerForm) {
    registerForm.addEventListener("submit", handleRegistration);
  }

  // Обновляем счетчик корзины
  updateCartCount();
});

/**
 * Проверка, авторизован ли пользователь
 */
async function checkIfAlreadyLoggedIn() {
  const token = localStorage.getItem("token");

  if (!token) {
    return;
  }

  try {
    const response = await fetch(`${AUTH_API_URL}/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (response.ok) {
      const user = await response.json();
      showAlreadyLoggedIn(user.email);
    } else {
      // Токен недействителен, удаляем его
      localStorage.removeItem("token");
    }
  } catch (error) {
    console.error("Ошибка проверки авторизации:", error);
    localStorage.removeItem("token");
  }
}

/**
 * Отображение сообщения для уже авторизованных пользователей
 */
function showAlreadyLoggedIn(email) {
  const formContainer = document.querySelector(".auth-form-container");
  if (!formContainer) return;

  formContainer.innerHTML = `
    <div class="auth-info">
      <h2>Вы уже вошли в систему</h2>
      <p>Вы вошли как: <strong style="color: var(--atomic-red)">${email}</strong></p>
      <a href="index.html" class="btn-primary">Перейти в каталог</a>
      <br><br>
      <button onclick="logout()" class="btn-primary" style="background: var(--atomic-gray)">Выйти</button>
    </div>
  `;
}

/**
 * Обработка входа
 */
async function handleLogin(event) {
  event.preventDefault();

  const formData = new FormData(event.target);
  const email = formData.get("email");
  const password = formData.get("password");

  // Валидация
  if (!email || !password) {
    showError("Пожалуйста, заполните все поля");
    return;
  }

  const submitBtn = document.getElementById("login-submit");
  const originalText = submitBtn.textContent;

  try {
    // Блокируем кнопку
    submitBtn.disabled = true;
    submitBtn.innerHTML = 'Вход...<span class="auth-loading"></span>';

    // Формируем данные для отправки (JSON)
    const response = await fetch(`${AUTH_API_URL}/token`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email,
        password: password,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Неверный email или пароль");
    }

    // Сохраняем токен
    localStorage.setItem("token", data.access_token);

    // Показываем успешное сообщение
    showSuccess("Вход выполнен успешно! Перенаправление...");

    // Скрываем форму
    loginForm.style.display = "none";

    // Перенаправляем на главную через 1.5 секунды
    setTimeout(() => {
      window.location.href = "index.html";
    }, 1500);
  } catch (error) {
    console.error("Ошибка входа:", error);
    showError(error.message || "Не удалось выполнить вход. Попробуйте снова.");

    // Разблокируем кнопку
    submitBtn.disabled = false;
    submitBtn.textContent = originalText;
  }
}

/**
 * Обработка регистрации
 */
async function handleRegistration(event) {
  event.preventDefault();

  const formData = new FormData(event.target);
  const email = formData.get("email");
  const password = formData.get("password");
  const passwordConfirm = formData.get("password-confirm");

  // Валидация
  if (!email || !password || !passwordConfirm) {
    showError("Пожалуйста, заполните все поля");
    return;
  }

  if (password.length < 6) {
    showError("Пароль должен содержать минимум 6 символов");
    return;
  }

  // Проверка максимальной длины пароля (bcrypt ограничение)
  const passwordBytes = new TextEncoder().encode(password).length;
  if (passwordBytes > 72) {
    showError(
      "Пароль слишком длинный (максимум 72 байта). Используйте более короткий пароль"
    );
    return;
  }

  if (password !== passwordConfirm) {
    showError("Пароли не совпадают");
    return;
  }

  // Проверка формата email
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    showError("Введите корректный email адрес");
    return;
  }

  const submitBtn = document.getElementById("register-submit");
  const originalText = submitBtn.textContent;

  try {
    // Блокируем кнопку
    submitBtn.disabled = true;
    submitBtn.innerHTML = 'Регистрация...<span class="auth-loading"></span>';

    const response = await fetch(`${AUTH_API_URL}/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email,
        password: password,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Не удалось зарегистрироваться. Попробуйте снова."
      );
    }

    // Показываем успешное сообщение
    showSuccess("Регистрация успешна! Перенаправление на вход...");

    // Скрываем форму
    registerForm.style.display = "none";

    // Перенаправляем на страницу входа через 2 секунды
    setTimeout(() => {
      window.location.href = "login.html";
    }, 2000);
  } catch (error) {
    console.error("Ошибка регистрации:", error);
    showError(
      error.message || "Не удалось зарегистрироваться. Попробуйте снова."
    );

    // Разблокируем кнопку
    submitBtn.disabled = false;
    submitBtn.textContent = originalText;
  }
}

/**
 * Показать сообщение об ошибке
 */
function showError(message) {
  if (!authError) return;

  authError.textContent = message;
  authError.style.display = "block";

  if (authSuccess) {
    authSuccess.style.display = "none";
  }

  // Автоматически скрыть через 5 секунд
  setTimeout(() => {
    authError.style.display = "none";
  }, 5000);
}

/**
 * Показать сообщение об успехе
 */
function showSuccess(message) {
  if (!authSuccess) return;

  authSuccess.textContent = message;
  authSuccess.style.display = "block";

  if (authError) {
    authError.style.display = "none";
  }
}

/**
 * Выход из системы
 */
function logout() {
  localStorage.removeItem("token");
  window.location.href = "login.html";
}

/**
 * Обновление счетчика корзины
 */
function updateCartCount() {
  const cart = JSON.parse(localStorage.getItem("cart") || "[]");
  const cartCountElement = document.getElementById("cart-count");
  if (cartCountElement) {
    cartCountElement.textContent = cart.length;
  }
}
