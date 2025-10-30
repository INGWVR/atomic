/**
 * Admin JavaScript для Атомной Лавки
 * Управление играми, разработчиками, жанрами и платформами
 */

// Конфигурация API
// Используем относительные пути для Flask приложения
const API_BASE_URL = "/api/v1";
const PROMPTS_API_URL = "/api/v1";
const RECOMMENDER_API_URL = "/api/v1";

// Глобальные данные
let allGenres = [];
let allPlatforms = [];
let selectedGenreIds = [];
let selectedPlatformIds = [];
let selectedGenres = []; // Полные объекты выбранных жанров
let selectedPlatforms = []; // Полные объекты выбранных платформ

// Функции авторизации
function verifyAdminToken(token) {
  if (!token || !token.startsWith("admin_")) {
    return false;
  }

  try {
    const parts = token.split("_");
    const timestamp = parseInt(parts[1]);
    const currentTime = Date.now();

    // Токен действителен в течение 24 часов
    return currentTime - timestamp < 86400000;
  } catch (error) {
    return false;
  }
}

function checkAdminAuth() {
  const token = localStorage.getItem("admin_token");
  const username = localStorage.getItem("admin_username");

  if (!token || !verifyAdminToken(token)) {
    // Токен недействителен, перенаправляем на страницу входа
    localStorage.removeItem("admin_token");
    localStorage.removeItem("admin_username");
    window.location.href = "login.html";
    return false;
  }

  return true;
}

function logout() {
  localStorage.removeItem("admin_token");
  localStorage.removeItem("admin_username");
  window.location.href = "login.html";
}

// DOM элементы
const productForm = document.getElementById("product-form");
const productsTable = document.getElementById("products-table");
const loadingDiv = document.getElementById("loading");
const errorMessage = document.getElementById("error-message");
const successMessage = document.getElementById("success-message");

// При загрузке страницы
document.addEventListener("DOMContentLoaded", async function () {
  // Проверяем авторизацию
  if (!checkAdminAuth()) {
    return;
  }

  // Ждем загрузки header (он загружается асинхронно через header.js)
  // Используем MutationObserver для отслеживания появления header
  const headerPlaceholder = document.getElementById("header-placeholder");
  if (headerPlaceholder) {
    const observer = new MutationObserver(function (mutations) {
      const logoutBtn = document.getElementById("logout-btn");
      if (logoutBtn) {
        setupLogoutHandler();
        customizeAdminHeader(); // Настраиваем header для админки
        observer.disconnect();
      }
    });
    observer.observe(headerPlaceholder, { childList: true, subtree: true });
  }

  // Инициализируем админ-панель
  await initializeData();
  setupEventListeners();
  setupMultiSelect();
  setupAIHandlers(); // Добавляем инициализацию AI функций
});

/**
 * Инициализация данных
 */
async function initializeData() {
  try {
    // Загружаем жанры и платформы
    await Promise.all([loadGenres(), loadPlatforms()]);

    // Загружаем игры
    await fetchAndRenderProducts();
  } catch (error) {
    console.error("Ошибка инициализации:", error);
    showError("Ошибка при загрузке данных: " + error.message);
  }
}

/**
 * Загрузка жанров
 */
async function loadGenres() {
  try {
    const response = await fetch(`${API_BASE_URL}/genres`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    allGenres = await response.json();
    console.log("[Admin] Загружено жанров:", allGenres.length);
  } catch (error) {
    console.error("❌ Ошибка загрузки жанров:", error);
    // Создаем пустой массив, чтобы не блокировать работу
    allGenres = [];
  }
}

/**
 * Загрузка платформ
 */
async function loadPlatforms() {
  try {
    const response = await fetch(`${API_BASE_URL}/platforms`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    allPlatforms = await response.json();
    console.log("[Admin] Загружено платформ:", allPlatforms.length);
  } catch (error) {
    console.error("❌ Ошибка загрузки платформ:", error);
    // Создаем пустой массив, чтобы не блокировать работу
    allPlatforms = [];
  }
}

/**
 * Загрузка и отрисовка списка игр
 */
async function fetchAndRenderProducts() {
  try {
    showLoading(true);
    hideMessages();

    const response = await fetch(`${API_BASE_URL}/games?page_size=100`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("[Admin] Загружено игр:", data.games.length);
    renderProductsTable(data.games);
  } catch (error) {
    console.error("❌ Ошибка при загрузке игр:", error);
    showError("Ошибка при загрузке игр: " + error.message);
  } finally {
    showLoading(false);
  }
}

/**
 * Отрисовка таблицы игр
 */
function renderProductsTable(products) {
  const tbody = productsTable.querySelector("tbody");
  tbody.innerHTML = "";

  if (products.length === 0) {
    tbody.innerHTML =
      '<tr><td colspan="7" style="text-align: center; color: #666;">Игры не найдены</td></tr>';
    productsTable.classList.remove("hidden");
    return;
  }

  products.forEach((product) => {
    const row = createProductRow(product);
    tbody.appendChild(row);
  });

  productsTable.classList.remove("hidden");
}

/**
 * Создание строки таблицы для игры
 */
function createProductRow(product) {
  const row = document.createElement("tr");

  const genres = product.genres.map((g) => g.name).join(", ") || "—";
  const platforms = product.platforms.map((p) => p.name).join(", ") || "—";

  row.innerHTML = `
    <td>${product.id.substring(0, 8)}...</td>
    <td>${product.title}</td>
    <td>${product.developer ? product.developer.name : "Неизвестный"}</td>
    <td>${genres}</td>
    <td>${platforms}</td>
    <td>${product.formatted_price || product.price + " ₽"}</td>
    <td class="actions">
      <button class="btn btn-edit" data-action="edit" data-id="${product.id}">
        Редактировать
      </button>
      <button class="btn btn-danger" data-action="delete" data-id="${
        product.id
      }">
        Удалить
      </button>
      <button class="btn btn-ai-generate" data-action="generate-description" data-id="${
        product.id
      }" data-title="${
    product.title
  }" title="Сгенерировать описание с помощью AI">
        🤖 AI Описание
      </button>
    </td>
  `;

  return row;
}

/**
 * Настройка обработчиков событий
 */
function setupEventListeners() {
  // Обработчик submit на форму
  productForm.addEventListener("submit", handleFormSubmit);

  // Через делегирование событий вешаем обработчик на таблицу
  productsTable.addEventListener("click", handleTableClick);
}

/**
 * Обработчик отправки формы
 */
async function handleFormSubmit(event) {
  event.preventDefault();

  try {
    const formData = new FormData(productForm);
    const developerName = formData.get("developer_name");
    const editingId = productForm.getAttribute("data-editing-id");

    // Находим или создаем разработчика
    let developerId;

    // Пытаемся найти разработчика среди существующих игр
    const searchResponse = await fetch(`${API_BASE_URL}/games?page_size=100`);
    if (searchResponse.ok) {
      const searchData = await searchResponse.json();
      const existingGame = searchData.games.find(
        (game) =>
          game.developer &&
          game.developer.name.toLowerCase() === developerName.toLowerCase()
      );

      if (existingGame) {
        developerId = existingGame.developer.id;
      } else {
        // Создаем нового разработчика
        const devResponse = await fetch(`${API_BASE_URL}/developers`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: developerName,
            description: null,
          }),
        });

        if (devResponse.ok) {
          const devData = await devResponse.json();
          developerId = devData.id;
        } else {
          const errorData = await devResponse.json();
          showError(
            `Не удалось создать разработчика: ${
              errorData.detail || errorData.message
            }`
          );
          return;
        }
      }
    }

    const priceValue = formData.get("price").replace(",", ".");

    const productData = {
      title: formData.get("title"),
      developer_id: developerId,
      description: formData.get("description"),
      cover_image_url: formData.get("cover_image_url"),
      price: parseFloat(priceValue),
      release_year: formData.get("release_year")
        ? parseInt(formData.get("release_year"))
        : null,
      steam_app_id: formData.get("steam_app_id") || null,
      genre_ids: selectedGenreIds,
      platform_ids: selectedPlatformIds,
      is_featured: false,
    };

    console.log("[Admin] Данные для отправки:", {
      title: productData.title,
      genre_ids: productData.genre_ids,
      platform_ids: productData.platform_ids,
      selectedGenreIds_global: selectedGenreIds,
      selectedPlatformIds_global: selectedPlatformIds,
    });

    // Валидация
    if (
      !productData.title ||
      !productData.developer_id ||
      !productData.price ||
      isNaN(productData.price)
    ) {
      showError("Пожалуйста, заполните все обязательные поля");
      return;
    }

    let response;

    if (editingId) {
      // Редактирование - отправляем PUT запрос
      response = await fetch(`${API_BASE_URL}/games/${editingId}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(productData),
      });
    } else {
      // Создание - отправляем POST запрос
      response = await fetch(`${API_BASE_URL}/games`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(productData),
      });
    }

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(
        errorData.message ||
          errorData.detail ||
          `HTTP error! status: ${response.status}`
      );
    }

    showSuccess(editingId ? "Игра успешно обновлена" : "Игра успешно создана");
    resetForm();

    // Обновляем список игр
    await fetchAndRenderProducts();
  } catch (error) {
    console.error("❌ Ошибка при сохранении игры:", error);
    showError("Ошибка при сохранении игры: " + error.message);
  }
}

/**
 * Обработчик кликов по таблице
 */
async function handleTableClick(event) {
  const button = event.target.closest("button");
  if (!button) return;

  const action = button.dataset.action;
  const productId = button.dataset.id;

  if (action === "edit") {
    await handleEditProduct(productId);
  } else if (action === "delete") {
    await handleDeleteProduct(productId);
  } else if (action === "generate-description") {
    await handleGenerateDescription(productId, button);
  }
}

/**
 * Редактирование игры
 */
async function handleEditProduct(productId) {
  try {
    showLoading(true);
    hideMessages();

    // Проверяем, загружены ли жанры и платформы
    if (allGenres.length === 0 || allPlatforms.length === 0) {
      console.warn(
        "[Admin] Жанры/платформы не загружены, пытаемся загрузить..."
      );
      await Promise.all([loadGenres(), loadPlatforms()]);

      // Даем небольшую задержку для обработки
      await new Promise((resolve) => setTimeout(resolve, 100));

      console.log("[Admin] После повторной загрузки:", {
        genresCount: allGenres.length,
        platformsCount: allPlatforms.length,
      });
    }

    const response = await fetch(`${API_BASE_URL}/games/${productId}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const product = await response.json();

    console.log("[Admin] Загружена игра для редактирования:", {
      title: product.title,
      genres: product.genres,
      platforms: product.platforms,
      allGenresCount: allGenres.length,
      allPlatformsCount: allPlatforms.length,
    });

    // Заполняем форму
    document.getElementById("title").value = product.title;
    document.getElementById("developer_name").value = product.developer
      ? product.developer.name
      : "";
    document.getElementById("description").value = product.description || "";
    document.getElementById("cover_image_url").value =
      product.cover_image_url || "";
    document.getElementById("price").value = product.price;
    document.getElementById("release_year").value = product.release_year || "";
    document.getElementById("steam_app_id").value = product.steam_app_id || "";

    // Устанавливаем выбранные жанры и платформы
    selectedGenreIds = product.genres.map((g) => g.id);
    selectedPlatformIds = product.platforms.map((p) => p.id);

    // Сохраняем полные объекты для отображения
    selectedGenres = product.genres.map((g) => ({ id: g.id, name: g.name }));
    selectedPlatforms = product.platforms.map((p) => ({
      id: p.id,
      name: p.name,
    }));

    console.log("[Admin] Установлены выбранные данные:", {
      selectedGenreIds,
      selectedPlatformIds,
      selectedGenres,
      selectedPlatforms,
    });

    // Обновляем визуальное отображение
    updateMultiSelectDisplay("genres");
    updateMultiSelectDisplay("platforms");

    // Обновляем скрытые поля
    document.getElementById("genre_ids").value =
      JSON.stringify(selectedGenreIds);
    document.getElementById("platform_ids").value =
      JSON.stringify(selectedPlatformIds);

    // Устанавливаем data-editing-id
    productForm.setAttribute("data-editing-id", productId);

    // Изменяем текст кнопки
    const submitBtn = productForm.querySelector('button[type="submit"]');
    submitBtn.textContent = "Обновить";

    showSuccess(
      'Форма заполнена данными игры. Внесите изменения и нажмите "Обновить"'
    );

    // Прокручиваем к форме
    productForm.scrollIntoView({ behavior: "smooth" });
  } catch (error) {
    console.error("❌ Ошибка при загрузке игры для редактирования:", error);
    showError("Ошибка при загрузке игры: " + error.message);
  } finally {
    showLoading(false);
  }
}

/**
 * Удаление игры
 */
async function handleDeleteProduct(productId) {
  if (!confirm("Вы уверены, что хотите удалить эту игру?")) {
    return;
  }

  try {
    showLoading(true);
    hideMessages();

    const response = await fetch(`${API_BASE_URL}/games/${productId}`, {
      method: "DELETE",
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    showSuccess("Игра успешно удалена");
    await fetchAndRenderProducts();
  } catch (error) {
    console.error("❌ Ошибка при удалении игры:", error);
    showError("Ошибка при удалении игры: " + error.message);
  } finally {
    showLoading(false);
  }
}

/**
 * Сброс формы
 */
function resetForm() {
  productForm.reset();
  productForm.removeAttribute("data-editing-id");
  selectedGenreIds = [];
  selectedPlatformIds = [];
  selectedGenres = [];
  selectedPlatforms = [];
  updateMultiSelectDisplay("genres");
  updateMultiSelectDisplay("platforms");

  // Возвращаем исходный текст кнопки
  const submitBtn = productForm.querySelector('button[type="submit"]');
  submitBtn.textContent = "Сохранить";
}

/**
 * Показать/скрыть индикатор загрузки
 */
function showLoading(show) {
  if (show) {
    loadingDiv.classList.remove("hidden");
    productsTable.classList.add("hidden");
  } else {
    loadingDiv.classList.add("hidden");
  }
}

/**
 * Показать сообщение об ошибке
 */
function showError(message) {
  errorMessage.textContent = message;
  errorMessage.classList.remove("hidden");
  successMessage.classList.add("hidden");

  // Автоматически скрыть через 5 секунд
  setTimeout(() => {
    errorMessage.classList.add("hidden");
  }, 5000);
}

/**
 * Показать сообщение об успехе
 */
function showSuccess(message) {
  successMessage.textContent = message;
  successMessage.classList.remove("hidden");
  errorMessage.classList.add("hidden");

  // Автоматически скрыть через 3 секунды
  setTimeout(() => {
    successMessage.classList.add("hidden");
  }, 3000);
}

/**
 * Скрыть все сообщения
 */
function hideMessages() {
  errorMessage.classList.add("hidden");
  successMessage.classList.add("hidden");
}

/**
 * Настройка обработчика кнопки выхода
 */
function setupLogoutHandler() {
  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    // Показываем кнопку выхода для админа
    logoutBtn.style.display = "block";

    // Скрываем кнопки "Войти" и "Регистрация"
    const authButtons = document.getElementById("auth-buttons");
    if (authButtons) {
      authButtons.style.display = "none";
    }

    logoutBtn.addEventListener("click", function (e) {
      e.preventDefault();

      if (confirm("Вы уверены, что хотите выйти из админ-панели?")) {
        logout();
      }
    });

    console.log("[Admin] Logout handler initialized");
  }
}

/**
 * Настройка header для админ-панели
 * Заменяет ссылку "Админ-панель" на "Вернуться на сайт"
 */
function customizeAdminHeader() {
  // Находим ссылку "Админ-панель"
  const adminLink = document.querySelector('.nav-link[data-page="admin"]');

  if (adminLink) {
    // Заменяем текст и ссылку
    adminLink.textContent = "← Вернуться на сайт";
    adminLink.href = "../index.html";
    adminLink.removeAttribute("data-page");

    // Добавляем класс для выделения
    adminLink.classList.add("admin-back-link");

    console.log(
      "[Admin] Header customized: Admin link replaced with back link"
    );
  }

  // Скрываем кнопку поиска в админке (опционально)
  const searchBtn = document.getElementById("header-search-btn");
  if (searchBtn) {
    searchBtn.style.display = "none";
  }
}

// ==================== МУЛЬТИВЫБОР ====================

/**
 * Настройка мультивыбора для жанров и платформ
 */
function setupMultiSelect() {
  // Жанры
  const genresLabel = document.getElementById("genres-label");
  const genresDropdown = document.getElementById("genres-dropdown");

  genresLabel.addEventListener("click", () => {
    genresDropdown.classList.toggle("show");
    genresLabel.classList.toggle("focus");
    populateDropdown("genres");
  });

  // Платформы
  const platformsLabel = document.getElementById("platforms-label");
  const platformsDropdown = document.getElementById("platforms-dropdown");

  platformsLabel.addEventListener("click", () => {
    platformsDropdown.classList.toggle("show");
    platformsLabel.classList.toggle("focus");
    populateDropdown("platforms");
  });

  // Закрыть выпадающие списки при клике вне их
  document.addEventListener("click", (e) => {
    if (!e.target.closest("#genres-multi-select")) {
      genresDropdown.classList.remove("show");
      genresLabel.classList.remove("focus");
    }
    if (!e.target.closest("#platforms-multi-select")) {
      platformsDropdown.classList.remove("show");
      platformsLabel.classList.remove("focus");
    }
  });
}

/**
 * Заполнение выпадающего списка
 */
function populateDropdown(type) {
  const dropdown = document.getElementById(`${type}-dropdown`);
  const items = type === "genres" ? allGenres : allPlatforms;
  const selectedIds =
    type === "genres" ? selectedGenreIds : selectedPlatformIds;

  console.log(`[Admin] 📋 populateDropdown(${type}):`, {
    itemsCount: items.length,
    selectedIdsCount: selectedIds.length,
    items: items.map((i) => ({ id: i.id, name: i.name, slug: i.slug })),
  });

  dropdown.innerHTML = "";

  if (items.length === 0) {
    dropdown.innerHTML = `<div style="padding: 10px; color: var(--atomic-light-gray);">Нет данных</div>`;
    return;
  }

  items.forEach((item) => {
    const option = document.createElement("div");
    option.className = "multi-select-option";
    option.textContent = item.name;

    if (selectedIds.includes(item.id)) {
      option.classList.add("selected");
    }

    option.addEventListener("click", (e) => {
      e.stopPropagation();
      console.log(
        `[Admin] 🖱️ Клик по ${type}: item.id="${item.id}", item.name="${item.name}"`
      );
      toggleSelection(type, item.id);
      option.classList.toggle("selected");
    });

    dropdown.appendChild(option);
  });
}

/**
 * Переключение выбора элемента
 */
function toggleSelection(type, itemId) {
  console.log(
    `[Admin] 🔄 toggleSelection ВЫЗВАНА: type=${type}, itemId=${itemId}`
  );
  console.log(`[Admin] ДО изменения:`, {
    selectedGenreIds: [...selectedGenreIds],
    selectedPlatformIds: [...selectedPlatformIds],
  });

  const index = (
    type === "genres" ? selectedGenreIds : selectedPlatformIds
  ).indexOf(itemId);

  console.log(`[Admin] Индекс элемента в массиве: ${index}`);

  if (index > -1) {
    // Удаляем из массива ID
    console.log(`[Admin] ❌ УДАЛЯЕМ элемент с индексом ${index}`);

    if (type === "genres") {
      console.log(`[Admin] selectedGenreIds ДО splice:`, [...selectedGenreIds]);
      selectedGenreIds.splice(index, 1);
      console.log(`[Admin] selectedGenreIds ПОСЛЕ splice:`, [
        ...selectedGenreIds,
      ]);

      // Удаляем из массива объектов
      const itemIndex = selectedGenres.findIndex((item) => item.id === itemId);
      if (itemIndex > -1) {
        selectedGenres.splice(itemIndex, 1);
      }
    } else {
      console.log(`[Admin] selectedPlatformIds ДО splice:`, [
        ...selectedPlatformIds,
      ]);
      selectedPlatformIds.splice(index, 1);
      console.log(`[Admin] selectedPlatformIds ПОСЛЕ splice:`, [
        ...selectedPlatformIds,
      ]);

      // Удаляем из массива объектов
      const itemIndex = selectedPlatforms.findIndex(
        (item) => item.id === itemId
      );
      if (itemIndex > -1) {
        selectedPlatforms.splice(itemIndex, 1);
      }
    }
  } else {
    // Добавляем в массив ID
    console.log(`[Admin] ✅ ДОБАВЛЯЕМ элемент`);
    const allItems = type === "genres" ? allGenres : allPlatforms;
    console.log(
      `[Admin] 🔍 Ищем элемент с itemId="${itemId}" (тип: ${typeof itemId})`
    );
    console.log(
      `[Admin] 📋 Доступные элементы:`,
      allItems.map((i) => ({ id: i.id, name: i.name, slug: i.slug }))
    );

    const item = allItems.find((i) => i.id === itemId);
    console.log(`[Admin] 🎯 Найденный элемент:`, item);

    if (item) {
      if (type === "genres") {
        selectedGenreIds.push(itemId);
        selectedGenres.push({ id: item.id, name: item.name });
      } else {
        selectedPlatformIds.push(itemId);
        selectedPlatforms.push({ id: item.id, name: item.name });
      }
    } else {
      console.error(
        `[Admin] ❌ ЭЛЕМЕНТ НЕ НАЙДЕН! itemId="${itemId}" не существует в ${type}`
      );
    }
  }

  console.log(`[Admin] ПОСЛЕ изменения:`, {
    selectedGenreIds: [...selectedGenreIds],
    selectedPlatformIds: [...selectedPlatformIds],
    selectedGenres: [...selectedGenres],
    selectedPlatforms: [...selectedPlatforms],
  });

  updateMultiSelectDisplay(type);
}

/**
 * Обновление отображения выбранных элементов
 */
function updateMultiSelectDisplay(type) {
  const label = document.getElementById(`${type}-label`);

  // Используем сохраненные объекты вместо поиска в allGenres/allPlatforms
  const selectedItems = type === "genres" ? selectedGenres : selectedPlatforms;
  const selectedIds =
    type === "genres" ? selectedGenreIds : selectedPlatformIds;

  // Fallback на allGenres/allPlatforms если selectedGenres/selectedPlatforms пусты
  const items = type === "genres" ? allGenres : allPlatforms;

  console.log(`[Admin] updateMultiSelectDisplay(${type}):`, {
    selectedItemsCount: selectedItems.length,
    selectedIdsCount: selectedIds.length,
    fallbackItemsCount: items.length,
    selectedItems: selectedItems,
  });

  label.innerHTML = "";

  if (selectedIds.length === 0) {
    label.innerHTML = `<span style="color: var(--atomic-light-gray)">Выберите ${
      type === "genres" ? "жанры" : "платформы"
    }...</span>`;
    return;
  }

  // Если есть сохраненные объекты, используем их
  if (selectedItems.length > 0) {
    console.log(`[Admin] ✅ Используем сохраненные объекты ${type}`);

    selectedItems.forEach((item) => {
      const tag = document.createElement("span");
      tag.className = "selected-tag";
      tag.innerHTML = `
        ${item.name}
        <span class="remove" data-type="${type}" data-id="${item.id}">×</span>
      `;

      tag.querySelector(".remove").addEventListener("click", (e) => {
        e.stopPropagation();
        toggleSelection(type, item.id);
      });

      label.appendChild(tag);
    });

    console.log(`[Admin] ✅ Отображено тегов ${type}: ${selectedItems.length}`);
  } else if (items.length > 0) {
    // Fallback: ищем в allGenres/allPlatforms
    console.log(`[Admin] ⚠️ Используем fallback поиск в ${type}`);

    let foundCount = 0;
    selectedIds.forEach((id) => {
      const item = items.find((i) => i.id === id);
      if (item) {
        foundCount++;
        const tag = document.createElement("span");
        tag.className = "selected-tag";
        tag.innerHTML = `
          ${item.name}
          <span class="remove" data-type="${type}" data-id="${id}">×</span>
        `;

        tag.querySelector(".remove").addEventListener("click", (e) => {
          e.stopPropagation();
          toggleSelection(type, id);
        });

        label.appendChild(tag);
      } else {
        console.warn(`⚠️ Не найден ${type.slice(0, -1)} с ID:`, id);
      }
    });

    console.log(
      `[Admin] Отображено тегов ${type}: ${foundCount} из ${selectedIds.length}`
    );
  } else {
    // Данные не загружены
    console.warn(`⚠️ ${type} не загружены, но есть selectedIds:`, selectedIds);
    label.innerHTML = `<span style="color: var(--atomic-red)">⚠️ Данные не загружены</span>`;
  }

  // Обновляем скрытое поле
  document.getElementById(
    `${type === "genres" ? "genre" : "platform"}_ids`
  ).value = JSON.stringify(selectedIds);
}

// ==================== AI ФУНКЦИИ ====================

/**
 * Настройка всех AI обработчиков
 */
async function setupAIHandlers() {
  // Загружаем промпты
  await fetchAndRenderPrompts();

  // Настраиваем AI рекомендации
  setupAIRecommendationsHandler();
}

// ==================== PROMPTS MANAGER ====================

/**
 * Загрузка и отрисовка промптов из Prompts Manager Service
 */
async function fetchAndRenderPrompts() {
  const promptsContainer = document.getElementById("prompts-list");
  const promptsLoading = document.getElementById("prompts-loading");

  if (!promptsContainer) return;

  try {
    // Показываем индикатор загрузки
    if (promptsLoading) {
      promptsLoading.classList.remove("hidden");
    }

    // Запрос к Prompts Manager Service
    const response = await fetch(`${PROMPTS_API_URL}/prompts`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    const prompts = data.prompts || [];

    // Отрисовываем карточки промптов
    promptsContainer.innerHTML = "";

    if (prompts.length === 0) {
      promptsContainer.innerHTML =
        '<p style="color: #666;">Промпты не найдены</p>';
      return;
    }

    prompts.forEach((prompt) => {
      const card = createPromptCard(prompt);
      promptsContainer.appendChild(card);
    });
  } catch (error) {
    console.error("❌ Ошибка при загрузке промптов:", error);
    promptsContainer.innerHTML = `
      <p style="color: #dc3545;">
        ⚠️ Ошибка при загрузке промптов: ${error.message}
        <br>Убедитесь, что Prompts Manager Service запущен на порту 8006
      </p>
    `;
  } finally {
    if (promptsLoading) {
      promptsLoading.classList.add("hidden");
    }
  }
}

/**
 * Создание карточки промпта
 */
function createPromptCard(prompt) {
  const card = document.createElement("div");
  card.className = "prompt-card";

  const updatedDate = new Date(prompt.updated_at).toLocaleString("ru-RU");

  card.innerHTML = `
    <div class="prompt-card-header">
      <div class="prompt-card-title">${prompt.name}</div>
      <div class="prompt-card-id">ID: ${prompt.id}</div>
    </div>
    <textarea 
      class="prompt-textarea" 
      data-prompt-id="${prompt.id}"
      data-original-value="${escapeHtml(prompt.template)}"
    >${prompt.template}</textarea>
    <div class="prompt-footer">
      <div class="prompt-meta">
        Обновлен: ${updatedDate}
        <span class="prompt-status-${prompt.id}"></span>
      </div>
      <button 
        class="btn-save-prompt" 
        data-prompt-id="${prompt.id}"
        onclick="handleSavePrompt('${prompt.id}')"
      >
        Сохранить
      </button>
    </div>
  `;

  return card;
}

/**
 * Обработчик сохранения промпта
 */
async function handleSavePrompt(promptId) {
  const textarea = document.querySelector(
    `textarea[data-prompt-id="${promptId}"]`
  );
  const button = document.querySelector(`button[data-prompt-id="${promptId}"]`);
  const statusSpan = document.querySelector(`.prompt-status-${promptId}`);

  if (!textarea || !button) return;

  const newTemplate = textarea.value.trim();
  const originalValue = textarea.dataset.originalValue;

  // Проверка на изменения
  if (newTemplate === originalValue) {
    if (statusSpan) {
      statusSpan.className = "prompt-status";
      statusSpan.textContent = "Нет изменений";
      setTimeout(() => {
        statusSpan.textContent = "";
      }, 2000);
    }
    return;
  }

  if (!newTemplate) {
    alert("Промпт не может быть пустым!");
    return;
  }

  try {
    // Блокируем кнопку
    button.disabled = true;
    button.textContent = "Сохранение...";

    // Отправляем PUT запрос
    const response = await fetch(`${PROMPTS_API_URL}/prompts/${promptId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        template: newTemplate,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(
        errorData.detail || `HTTP error! status: ${response.status}`
      );
    }

    const updatedPrompt = await response.json();

    // Обновляем original value
    textarea.dataset.originalValue = newTemplate;

    // Показываем статус успеха
    if (statusSpan) {
      statusSpan.className = "prompt-status success";
      statusSpan.textContent = "✅ Сохранено";
      setTimeout(() => {
        statusSpan.textContent = "";
        statusSpan.className = "";
      }, 3000);
    }

    // Обновляем дату
    const metaDiv = button
      .closest(".prompt-footer")
      .querySelector(".prompt-meta");
    if (metaDiv) {
      const updatedDate = new Date(updatedPrompt.updated_at).toLocaleString(
        "ru-RU"
      );
      metaDiv.innerHTML = `Обновлен: ${updatedDate} <span class="prompt-status-${promptId}"></span>`;
    }

    showSuccess(`Промпт "${promptId}" успешно обновлен!`);
  } catch (error) {
    console.error("❌ Ошибка при сохранении промпта:", error);

    // Показываем статус ошибки
    if (statusSpan) {
      statusSpan.className = "prompt-status error";
      statusSpan.textContent = "❌ Ошибка";
      setTimeout(() => {
        statusSpan.textContent = "";
        statusSpan.className = "";
      }, 3000);
    }

    showError(`Ошибка при сохранении промпта: ${error.message}`);
  } finally {
    // Разблокируем кнопку
    button.disabled = false;
    button.textContent = "Сохранить";
  }
}

/**
 * Экранирование HTML для безопасного вывода
 */
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// ==================== AI РЕКОМЕНДАЦИИ ====================

// DOM элементы для AI
const aiPromptTextarea = document.getElementById("ai-prompt");
const generateBtn = document.getElementById("generate-btn");
const aiLoadingDiv = document.getElementById("ai-loading");
const aiResultDiv = document.getElementById("ai-result");
const aiContentDiv = document.querySelector(".ai-content");

/**
 * Настройка обработчика кнопки генерации AI-рекомендаций
 */
function setupAIRecommendationsHandler() {
  if (generateBtn) {
    generateBtn.addEventListener("click", async function () {
      const prompt = aiPromptTextarea.value.trim();

      if (!prompt) {
        showError("Введите запрос для генерации рекомендаций");
        return;
      }

      try {
        // Показываем индикатор загрузки
        showAILoading();
        hideAIResult();

        // Отправляем запрос к AI-сервису
        const response = await fetch(
          `${RECOMMENDER_API_URL}/recommendations/generate`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              prompt: prompt,
            }),
          }
        );

        if (!response.ok) {
          // Улучшенная обработка ошибок для администратора
          let errorMessage = `Ошибка API (статус ${response.status})`;

          try {
            const errorData = await response.json();
            errorMessage += `\n\n📋 Детали:\n${
              errorData.detail || "Нет дополнительной информации"
            }`;

            // Если это ошибка 502 - проблема с внешним AI-сервисом
            if (response.status === 502) {
              errorMessage +=
                "\n\n💡 Возможные причины:\n• Неверный API-ключ OpenRouter\n• Проблемы с подключением к OpenRouter\n• Сервис OpenRouter недоступен";
            }

            // Если это ошибка 500 - проблема обработки
            if (
              response.status === 500 &&
              errorData.detail &&
              errorData.detail.includes("промпт")
            ) {
              errorMessage +=
                "\n\n💡 Попробуйте:\n• Изменить системный промпт в разделе 'AI Центр управления'\n• Упростить запрос";
            }
          } catch (parseError) {
            errorMessage += `\n\nНе удалось получить детали ошибки (${parseError.message})`;
          }

          throw new Error(errorMessage);
        }

        const data = await response.json();

        // Отображаем результат
        displayAIResult(data, prompt);
        showSuccess("AI-рекомендации успешно сгенерированы!");
      } catch (error) {
        console.error("❌ Ошибка при генерации рекомендаций:", error);

        // Для администратора показываем детальную ошибку
        const detailedError = error.message.includes("Ошибка API")
          ? error.message
          : `Ошибка при генерации рекомендаций:\n\n${error.message}\n\n💡 Проверьте:\n• Запущен ли Recommender Service (порт 8004)\n• Есть ли подключение к интернету\n• Установлен ли OPENROUTER_API_KEY`;

        showError(detailedError);
        hideAIResult();
      } finally {
        hideAILoading();
      }
    });
  }
}

/**
 * Показать индикатор загрузки AI
 */
function showAILoading() {
  if (aiLoadingDiv) {
    aiLoadingDiv.classList.remove("hidden");
  }
  if (generateBtn) {
    generateBtn.disabled = true;
    generateBtn.textContent = "Генерация...";
  }
}

/**
 * Скрыть индикатор загрузки AI
 */
function hideAILoading() {
  if (aiLoadingDiv) {
    aiLoadingDiv.classList.add("hidden");
  }
  if (generateBtn) {
    generateBtn.disabled = false;
    generateBtn.textContent = "🎮 Получить рекомендации";
  }
}

/**
 * Показать результат AI
 */
function showAIResult() {
  if (aiResultDiv) {
    aiResultDiv.classList.remove("hidden");
  }
}

/**
 * Скрыть результат AI
 */
function hideAIResult() {
  if (aiResultDiv) {
    aiResultDiv.classList.add("hidden");
  }
}

/**
 * Отобразить результат AI-анализа
 */
function displayAIResult(data, originalPrompt) {
  if (!aiContentDiv) return;

  let html = `
    <div class="ai-summary">
      <div class="ai-meta">
        <strong>📝 Запрос:</strong> "${originalPrompt}"
      </div>
      <div class="ai-meta">
        <strong>🎮 Каталог:</strong> ${data.catalog_size || "N/A"} игр
      </div>
      <div class="ai-meta">
        <strong>⏰ Время:</strong> ${new Date(data.timestamp).toLocaleString(
          "ru-RU"
        )}
      </div>
    </div>
  `;

  // Парсим и отображаем рекомендации
  try {
    const recommendations = JSON.parse(data.recommendations);

    if (recommendations && Array.isArray(recommendations)) {
      html += `
        <div class="ai-recommendations">
          <h4>🎯 Рекомендации:</h4>
          <div class="recommendations-grid">
      `;

      recommendations.forEach((rec, index) => {
        html += `
          <div class="recommendation-card">
            <div class="rec-header">
              <span class="rec-number">${index + 1}</span>
              <span class="rec-confidence">${Math.round(
                (rec.confidence_score || 0) * 100
              )}%</span>
            </div>
            <div class="rec-title">${rec.title || "Неизвестное название"}</div>
            <div class="rec-author">${
              rec.developer || rec.author || "Неизвестный разработчик"
            }</div>
            <div class="rec-reasoning">${
              rec.reasoning || "Обоснование отсутствует"
            }</div>
            ${
              rec.emotional_tone
                ? `<div class="rec-tone">🎭 ${rec.emotional_tone}</div>`
                : ""
            }
            ${rec.genre ? `<div class="rec-time">🎮 ${rec.genre}</div>` : ""}
          </div>
        `;
      });

      html += `
          </div>
        </div>
      `;
    } else {
      html += `
        <div class="ai-raw-response">
          <h4>🤖 Ответ AI:</h4>
          <pre class="ai-response-text">${data.recommendations}</pre>
        </div>
      `;
    }
  } catch (parseError) {
    // Если не удалось распарсить как JSON, показываем как есть
    html += `
      <div class="ai-raw-response">
        <h4>🤖 Ответ AI:</h4>
        <pre class="ai-response-text">${data.recommendations}</pre>
      </div>
    `;
  }

  aiContentDiv.innerHTML = html;
  showAIResult();
}

// ==================== ГЕНЕРАЦИЯ ОПИСАНИЙ ====================

/**
 * Обработчик генерации описания игры с помощью AI
 */
async function handleGenerateDescription(productId, button) {
  if (!productId) return;

  // Сохраняем originalText ДО всего
  const originalText = button.textContent;

  try {
    // Диагностика: проверяем доступность modal.js
    console.log("🔍 Проверка modalModule:", {
      moduleExists: !!window.modalModule,
      showAIDescriptionModal: !!(
        window.modalModule && window.modalModule.showAIDescriptionModal
      ),
      showInfoModal: !!(window.modalModule && window.modalModule.showInfoModal),
    });

    // Блокируем кнопку и показываем статус
    button.disabled = true;
    button.textContent = "Генерация...";

    // Отправляем запрос к Recommender Service
    const response = await fetch(
      `${RECOMMENDER_API_URL}/recommendations/generate-description/${productId}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    if (!response.ok) {
      // Улучшенная обработка ошибок для администратора
      let errorMessage = `Ошибка генерации описания (статус ${response.status})`;

      try {
        const errorData = await response.json();
        errorMessage += `\n\n📋 Детали:\n${
          errorData.detail || "Нет дополнительной информации"
        }`;

        // Если это ошибка 502 - проблема с внешним AI-сервисом
        if (response.status === 502) {
          errorMessage +=
            "\n\n💡 Возможные причины:\n• Неверный API-ключ OpenRouter\n• Проблемы с подключением к OpenRouter\n• Сервис OpenRouter недоступен\n\n🔧 Что делать:\n• Проверьте переменную окружения OPENROUTER_API_KEY\n• Перезапустите Recommender Service с правильным ключом\n• Убедитесь, что есть подключение к интернету";
        }

        // Если это ошибка 500 - проблема обработки
        if (response.status === 500) {
          if (errorData.detail && errorData.detail.includes("промпт")) {
            errorMessage +=
              "\n\n💡 Решение:\n• Откройте 'AI Центр управления'\n• Отредактируйте промпт 'description_prompt'\n• Упростите или измените инструкции для AI";
          } else {
            errorMessage +=
              "\n\n💡 Попробуйте:\n• Обновить данные игры (добавить разработчика, жанры)\n• Проверить логи Recommender Service\n• Попробовать другую игру";
          }
        }

        // Если это ошибка 404 - игра не найдена
        if (response.status === 404) {
          errorMessage +=
            "\n\n💡 Игра не найдена в каталоге. Обновите страницу и попробуйте снова.";
        }

        // Если это ошибка 503 - сервис недоступен
        if (response.status === 503) {
          errorMessage +=
            "\n\n💡 Что делать:\n• Убедитесь, что Catalog Service запущен (порт 8000)\n• Убедитесь, что Recommender Service запущен (порт 8004)\n• Проверьте логи сервисов";
        }
      } catch (parseError) {
        errorMessage += `\n\nНе удалось получить детали ошибки (${parseError.message})`;
      }

      throw new Error(errorMessage);
    }

    const result = await response.json();

    // Диагностика: показываем полученный результат
    console.log("✅ Получен результат от API:", {
      hasDescription: !!result.generated_description,
      descriptionLength: result.generated_description?.length || 0,
      hasKeyFeatures: !!(result.key_features && result.key_features.length > 0),
      keyFeaturesCount: result.key_features?.length || 0,
      aiGenerated: result.ai_generated,
    });

    // Показываем сгенерированное описание в модальном окне
    try {
      if (window.modalModule && window.modalModule.showAIDescriptionModal) {
        console.log("📢 Вызываем showAIDescriptionModal...");
        await window.modalModule.showAIDescriptionModal({
          title: "✅ AI Описание сгенерировано!",
          gameTitle: button.dataset.title,
          description: result.generated_description,
          keyFeatures: result.key_features || [],
          aiGenerated: result.ai_generated !== false,
        });
        console.log("✅ Модальное окно показано успешно");
      } else {
        console.warn("⚠️ modalModule недоступен, используем alert");
        // Fallback на alert, если модальное окно недоступно
        alert(
          `✅ Описание успешно сгенерировано!\n\n${result.generated_description}\n\n💾 Описание автоматически сохранено в базе данных.`
        );
      }
    } catch (modalError) {
      console.error("❌ Ошибка при показе модального окна:", modalError);
      // Fallback на alert при ошибке модального окна
      alert(
        `✅ Описание успешно сгенерировано!\n\n${result.generated_description}\n\n💾 Описание автоматически сохранено в базе данных.`
      );
    }

    // Обновляем список игр, чтобы отобразить новое описание
    await fetchAndRenderProducts();

    showSuccess(
      `Описание для "${button.dataset.title}" успешно сгенерировано!`
    );
  } catch (error) {
    console.error("❌ Ошибка при генерации описания:", error);

    // Для администратора показываем детальную ошибку
    const detailedError = error.message.includes("статус")
      ? error.message
      : `Ошибка при генерации описания:\n\n${error.message}\n\n💡 Проверьте:\n• Запущен ли Recommender Service (порт 8004)\n• Запущен ли Catalog Service (порт 8000)\n• Есть ли подключение к интернету\n• Установлен ли правильный OPENROUTER_API_KEY`;

    // Показываем ошибку в модальном окне
    try {
      if (window.modalModule && window.modalModule.showInfoModal) {
        await window.modalModule.showInfoModal({
          title: "❌ Ошибка генерации описания",
          message: detailedError.replace(/\n/g, "<br>"),
          icon: "❌",
          buttonText: "Понятно",
        });
      } else {
        console.warn("⚠️ modalModule недоступен, используем alert для ошибки");
        // Fallback на alert
        alert(`❌ ${detailedError}`);
      }
    } catch (modalError) {
      console.error("❌ Ошибка при показе модального окна ошибки:", modalError);
      // Fallback на alert при ошибке модального окна
      alert(`❌ ${detailedError}`);
    }

    showError(
      `Не удалось сгенерировать описание для "${button.dataset.title}"`
    );
  } finally {
    // Разблокируем кнопку
    button.disabled = false;
    button.textContent = originalText;
  }
}
