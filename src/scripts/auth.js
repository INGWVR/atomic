/**
 * Auth JavaScript для Атомной Лавки
 * Работа с аутентификацией пользователей
 */

// Используем относительные пути для Flask приложения
const AUTH_API_URL = "/api/v1/auth";

/**
 * Проверка авторизации при загрузке страницы
 */
document.addEventListener("DOMContentLoaded", () => {
  checkAuth();
  setupLogoutButton();
});

/**
 * Проверка наличия токена и отображение UI
 */
async function checkAuth() {
  const token = localStorage.getItem("token");

  if (!token) {
    showAuthButtons();
    return;
  }

  try {
    const response = await fetch(`${AUTH_API_URL}/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      throw new Error("Token expired or invalid");
    }

    const user = await response.json();
    showUserInfo(user);
  } catch (error) {
    console.error("❌ Ошибка проверки авторизации:", error);
    localStorage.removeItem("token");
    showAuthButtons();
  }
}

/**
 * Отображение кнопок входа/регистрации
 */
function showAuthButtons() {
  const authButtons = document.getElementById("auth-buttons");
  const userInfo = document.getElementById("user-info");
  const logoutBtn = document.getElementById("logout-btn");

  if (authButtons) authButtons.style.display = "flex";
  if (userInfo) userInfo.style.display = "none";
  if (logoutBtn) logoutBtn.style.display = "none";
}

/**
 * Отображение информации о пользователе
 */
function showUserInfo(user) {
  const authButtons = document.getElementById("auth-buttons");
  const userInfo = document.getElementById("user-info");
  const logoutBtn = document.getElementById("logout-btn");
  const userName = document.getElementById("user-name");

  if (authButtons) authButtons.style.display = "none";
  if (userInfo) userInfo.style.display = "flex";
  if (logoutBtn) logoutBtn.style.display = "block";
  if (userName) userName.textContent = user.email;
}

/**
 * Настройка кнопки выхода
 */
function setupLogoutButton() {
  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", logout);
  }
}

/**
 * Выход из системы
 */
function logout() {
  if (confirm("Вы действительно хотите выйти?")) {
    localStorage.removeItem("token");
    showAuthButtons();

    // Перенаправляем на главную
    window.location.href = "index.html";
  }
}

/**
 * Получение токена из localStorage
 */
function getToken() {
  return localStorage.getItem("token");
}

/**
 * Проверка, авторизован ли пользователь
 */
function isAuthenticated() {
  return !!getToken();
}
