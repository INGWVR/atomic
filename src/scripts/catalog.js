/**
 * Catalog JavaScript для Атомной Лавки
 * Работа с каталогом игр, фильтрация, пагинация
 */

// Используем относительные пути для Flask приложения
const API_BASE_URL = "";
const RECOMMENDER_API_URL = "";

// Настройки кэширования AI рекомендаций
const AI_CACHE_KEY = "atomic_ai_featured_games";
const AI_CACHE_TTL = 24 * 60 * 60 * 1000; // 24 часа в миллисекундах

// Глобальное состояние
let currentPage = 1;
const pageSize = 12;
let currentFilters = {
  genre: "",
  developer: "",
  platform: "",
};

/**
 * Инициализация при загрузке страницы
 */
document.addEventListener("DOMContentLoaded", async () => {
  console.log("[Catalog] Инициализация каталога игр...");

  await loadFeaturedGames();
  await loadGames();

  setupFilters();
  setupRefreshButton();
});

/**
 * Проверка валидности кэша AI рекомендаций
 */
function isAICacheValid() {
  try {
    const cached = localStorage.getItem(AI_CACHE_KEY);
    if (!cached) return false;

    const cacheData = JSON.parse(cached);
    const now = Date.now();
    const age = now - cacheData.timestamp;

    // Проверяем, не истек ли TTL
    if (age > AI_CACHE_TTL) {
      console.log(
        "[Catalog] 📦 Кэш AI рекомендаций устарел (возраст:",
        Math.round(age / 3600000),
        "часов)"
      );
      return false;
    }

    console.log(
      "[Catalog] ✅ Кэш AI рекомендаций валиден (возраст:",
      Math.round(age / 3600000),
      "часов)"
    );
    return true;
  } catch (error) {
    console.error("[Catalog] Ошибка проверки кэша:", error);
    return false;
  }
}

/**
 * Получение AI рекомендаций из кэша
 */
function getAICachedGames() {
  try {
    const cached = localStorage.getItem(AI_CACHE_KEY);
    if (!cached) return null;

    const cacheData = JSON.parse(cached);
    console.log(
      "[Catalog] 📦 Загружено из кэша:",
      cacheData.games.length,
      "игр"
    );
    return cacheData;
  } catch (error) {
    console.error("[Catalog] Ошибка чтения кэша:", error);
    return null;
  }
}

/**
 * Сохранение AI рекомендаций в кэш
 */
function saveAICacheGames(games, aiPowered) {
  try {
    const cacheData = {
      games: games,
      aiPowered: aiPowered,
      timestamp: Date.now(),
    };
    localStorage.setItem(AI_CACHE_KEY, JSON.stringify(cacheData));
    console.log("[Catalog] 💾 AI рекомендации сохранены в кэш");
  } catch (error) {
    console.error("[Catalog] Ошибка сохранения в кэш:", error);
  }
}

/**
 * Фильтрация рекомендуемых игр на клиенте
 */
function filterFeaturedGames(games) {
  let filtered = [...games];

  // Фильтр по жанру
  if (currentFilters.genre) {
    filtered = filtered.filter(
      (game) =>
        game.genres && game.genres.some((g) => g.slug === currentFilters.genre)
    );
  }

  // Фильтр по платформе
  if (currentFilters.platform) {
    filtered = filtered.filter(
      (game) =>
        game.platforms &&
        game.platforms.some((p) => p.slug === currentFilters.platform)
    );
  }

  // Фильтр по разработчику
  if (currentFilters.developer) {
    filtered = filtered.filter(
      (game) => game.developer && game.developer.id === currentFilters.developer
    );
  }

  console.log(
    `[Catalog] 🎯 Фильтрация: ${games.length} → ${filtered.length} игр`
  );
  return filtered;
}

/**
 * Загрузка рекомендуемых игр через AI (с кэшированием)
 */
async function loadFeaturedGames(forceRefresh = false) {
  const featuredGrid = document.getElementById("featured-grid");

  // Проверяем кэш (если не принудительное обновление)
  if (!forceRefresh && isAICacheValid()) {
    const cached = getAICachedGames();
    if (cached) {
      console.log("[Catalog] 🚀 Используем кэшированные AI рекомендации");
      // Применяем фильтры к кэшированным играм
      const filteredGames = filterFeaturedGames(cached.games);
      displayFeaturedGames(filteredGames, cached.aiPowered);
      return; // Выходим, не делая запрос к API
    }
  }

  if (forceRefresh) {
    console.log("[Catalog] 🔄 Принудительное обновление AI рекомендаций");
  }

  try {
    // Показываем индикатор загрузки AI
    if (featuredGrid) {
      featuredGrid.innerHTML = `
        <div class="loading-state">
          <div class="loading-spinner"></div>
          <p>🤖 AI анализирует каталог игр...</p>
        </div>
      `;
    }

    // Пытаемся получить AI рекомендации
    const response = await fetch(
      `${RECOMMENDER_API_URL}/api/v1/recommendations/top-featured`,
      {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    if (!response.ok) {
      throw new Error(`AI Service error: ${response.status}`);
    }

    const data = await response.json();
    const games = data.games || [];

    console.log("[Catalog] 🤖 Загружено AI рекомендаций:", games.length);
    console.log("[Catalog] AI Powered:", data.ai_powered);

    // Сохраняем в кэш
    saveAICacheGames(games, data.ai_powered);

    // Применяем фильтры к загруженным играм
    const filteredGames = filterFeaturedGames(games);
    displayFeaturedGames(filteredGames, data.ai_powered);
  } catch (error) {
    console.warn("⚠️ AI сервис недоступен, используем fallback:", error);

    // Fallback: загружаем обычные featured игры
    try {
      const fallbackResponse = await fetch(
        `${API_BASE_URL}/api/v1/games/featured?limit=4`
      );

      if (fallbackResponse.ok) {
        const fallbackGames = await fallbackResponse.json();
        console.log("[Catalog] Загружено fallback игр:", fallbackGames.length);

        // Сохраняем fallback в кэш (но с меткой aiPowered: false)
        saveAICacheGames(fallbackGames, false);

        // Применяем фильтры к fallback играм
        const filteredFallback = filterFeaturedGames(fallbackGames);
        displayFeaturedGames(filteredFallback, false);
      } else {
        throw new Error("Fallback также недоступен");
      }
    } catch (fallbackError) {
      console.error("❌ Ошибка загрузки рекомендуемых игр:", fallbackError);
      if (featuredGrid) {
        featuredGrid.innerHTML = `
          <div class="empty-state">
            <p>⚠️ Не удалось загрузить рекомендуемые игры</p>
            <p>Попробуйте обновить страницу</p>
          </div>
        `;
      }
    }
  }
}

/**
 * Отображение рекомендуемых игр
 */
function displayFeaturedGames(games, aiPowered = false) {
  const featuredGrid = document.getElementById("featured-grid");

  if (!featuredGrid) {
    console.error("[Catalog] Элемент featured-grid не найден");
    return;
  }

  if (games.length === 0) {
    featuredGrid.innerHTML =
      '<div class="empty-state"><p>Нет рекомендуемых игр</p></div>';
    return;
  }

  // Добавляем бейдж "AI Рекомендация" если игры выбраны AI
  featuredGrid.innerHTML = games
    .map((game) => createGameCard(game, aiPowered))
    .join("");
}

/**
 * Загрузка списка игр с учетом фильтров и пагинации
 */
async function loadGames() {
  try {
    // Формируем URL с параметрами
    const params = new URLSearchParams({
      page: currentPage,
      page_size: pageSize,
    });

    if (currentFilters.genre) params.append("genre_slug", currentFilters.genre);
    if (currentFilters.developer)
      params.append("developer_id", currentFilters.developer);
    if (currentFilters.platform)
      params.append("platform_slug", currentFilters.platform);

    const response = await fetch(`${API_BASE_URL}/api/v1/games?${params}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log(
      "[Catalog] Загружено игр:",
      data.games.length,
      "из",
      data.total_count
    );

    displayGames(data.games);
    displayPagination(data);
  } catch (error) {
    console.error("❌ Ошибка загрузки игр:", error);
    document.getElementById("catalog-grid").innerHTML = `
      <div class="empty-state">
        <p>⚠️ Не удалось загрузить каталог игр</p>
        <p>${error.message}</p>
      </div>
    `;
  }
}

/**
 * Отображение игр в каталоге
 */
function displayGames(games) {
  const catalogGrid = document.getElementById("catalog-grid");

  if (games.length === 0) {
    catalogGrid.innerHTML =
      '<div class="empty-state"><p>Игры не найдены</p></div>';
    return;
  }

  catalogGrid.innerHTML = games.map((game) => createGameCard(game)).join("");
}

/**
 * Создание HTML карточки игры
 */
function createGameCard(game, showAIBadge = false) {
  const genres = game.genres
    .slice(0, 2)
    .map((g) => g.name)
    .join(", ");
  const platforms = game.platforms
    .slice(0, 2)
    .map((p) => p.name)
    .join(", ");

  // AI бейдж только для рекомендованных игр
  const aiBadge =
    showAIBadge && game.ai_recommended
      ? `<div class="ai-badge" title="${game.ai_reason || "Рекомендовано AI"}">
          🤖 AI Score: ${game.ai_score || 90}
        </div>`
      : "";

  return `
    <div class="game-card ${
      showAIBadge && game.ai_recommended ? "ai-recommended" : ""
    }" 
         onclick="openGameDetail('${game.id}')">
      ${aiBadge}
      <div class="game-cover">
        <img src="${game.cover_image_url || "assets/images/logo.svg"}" 
             alt="${game.title}"
             class="${!game.cover_image_url ? "game-placeholder" : ""}"
             onerror="this.src='assets/images/logo.svg'">
      </div>
      <div class="game-info">
        <div class="game-meta">
          <span class="game-genre">${genres}</span>
          <span class="game-platform">${platforms}</span>
        </div>
        <h3 class="game-title">${game.title}</h3>
        <p class="game-developer">${game.developer.name}</p>
      </div>
      <div class="game-footer">
        <span class="game-price">${
          game.formatted_price || game.price + " ₽"
        }</span>
        <button class="buy-btn" onclick="event.stopPropagation(); addToCart('${
          game.id
        }')">
          <img src="assets/images/cart-white.svg" alt="cart" style="width: 16px; height: 16px; vertical-align: middle;" />
          В корзину
        </button>
      </div>
    </div>
  `;
}

/**
 * Отображение пагинации
 */
function displayPagination(data) {
  const paginationElement = document.getElementById("pagination");

  if (data.total_count <= pageSize) {
    paginationElement.innerHTML = "";
    return;
  }

  const totalPages = Math.ceil(data.total_count / pageSize);
  let html = "";

  // Кнопка "Назад"
  html += `
    <button class="pagination-btn" 
            onclick="changePage(${currentPage - 1})" 
            ${!data.has_previous ? "disabled" : ""}>
      ← Назад
    </button>
  `;

  // Номера страниц
  for (let i = 1; i <= Math.min(totalPages, 5); i++) {
    html += `
      <button class="pagination-btn ${i === currentPage ? "active" : ""}" 
              onclick="changePage(${i})">
        ${i}
      </button>
    `;
  }

  // Кнопка "Вперед"
  html += `
    <button class="pagination-btn" 
            onclick="changePage(${currentPage + 1})" 
            ${!data.has_next ? "disabled" : ""}>
      Вперед →
    </button>
  `;

  paginationElement.innerHTML = html;
}

/**
 * Переход на другую страницу
 */
function changePage(page) {
  currentPage = page;
  window.scrollTo({ top: 0, behavior: "smooth" });
  loadGames();
}

/**
 * Настройка фильтров
 */
function setupFilters() {
  const genreFilter = document.getElementById("genre-filter");
  const developerFilter = document.getElementById("developer-filter");
  const platformFilter = document.getElementById("platform-filter");
  const clearButton = document.getElementById("clear-filters");

  genreFilter.addEventListener("change", (e) => {
    currentFilters.genre = e.target.value;
    currentPage = 1;
    loadGames();
    loadFeaturedGames(); // Обновляем рекомендуемые игры с фильтром
  });

  developerFilter.addEventListener("change", (e) => {
    currentFilters.developer = e.target.value;
    currentPage = 1;
    loadGames();
    loadFeaturedGames(); // Обновляем рекомендуемые игры с фильтром
  });

  platformFilter.addEventListener("change", (e) => {
    currentFilters.platform = e.target.value;
    currentPage = 1;
    loadGames();
    loadFeaturedGames(); // Обновляем рекомендуемые игры с фильтром
  });

  clearButton.addEventListener("click", () => {
    currentFilters = { genre: "", developer: "", platform: "" };
    genreFilter.value = "";
    developerFilter.value = "";
    platformFilter.value = "";
    currentPage = 1;
    loadGames();
    loadFeaturedGames(); // Обновляем рекомендуемые игры без фильтров
  });
}

/**
 * Настройка кнопки обновления рекомендаций
 */
function setupRefreshButton() {
  const refreshBtn = document.getElementById("refresh-featured-btn");

  if (refreshBtn) {
    refreshBtn.addEventListener("click", async () => {
      console.log("[Catalog] 🔄 Пользователь нажал кнопку обновления");

      // Очищаем кэш
      localStorage.removeItem(AI_CACHE_KEY);
      console.log("[Catalog] 🗑️ Кэш AI рекомендаций очищен");

      // Обновляем рекомендации с принудительным обновлением
      await loadFeaturedGames(true);
    });
  }
}

/**
 * Поиск игр (устаревшая функция, теперь используется search.html)
 * Оставлена для обратной совместимости
 */
async function searchGames(query) {
  // Перенаправляем на страницу поиска
  window.location.href = `search.html?q=${encodeURIComponent(query)}`;
}

// Старая реализация поиска (закомментирована)
/*
async function searchGames(query) {
  try {
    const params = new URLSearchParams({
      q: query,
      page: 1,
      page_size: pageSize,
    });

    const response = await fetch(`${API_BASE_URL}/api/v1/search?${params}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("🔍 Результаты поиска:", data.games.length);

    displayGames(data.games);
    displayPagination(data);

    // Сбрасываем фильтры при поиске
    currentFilters = { genre: "", developer: "", platform: "" };
  } catch (error) {
    console.error("❌ Ошибка поиска:", error);
    alert("Не удалось выполнить поиск. Попробуйте позже.");
  }
}
*/

/**
 * Открытие страницы с деталями игры
 */
function openGameDetail(gameId) {
  window.location.href = `game-detail.html?id=${gameId}`;
}

/**
 * Добавление игры в корзину
 */
async function addToCart(gameId) {
  try {
    // Получаем полную информацию об игре
    const response = await fetch(`${API_BASE_URL}/api/v1/games/${gameId}`);

    if (!response.ok) {
      throw new Error("Не удалось загрузить информацию об игре");
    }

    const game = await response.json();

    // Формируем объект игры для корзины
    const cartGame = {
      id: game.id,
      title: game.title,
      developer: game.developer.name,
      price: game.price,
      coverImage: game.cover_image_url || "assets/images/logo.svg",
      platforms: game.platforms.map((p) => ({ name: p.name })),
    };

    // Используем функцию из cart.js, если она доступна
    if (window.cartModule && window.cartModule.addToCart) {
      window.cartModule.addToCart(cartGame);
    } else {
      // Fallback: добавляем напрямую
      const cart = JSON.parse(localStorage.getItem("cart") || "[]");

      // Проверяем, есть ли уже эта игра
      if (cart.find((item) => item.id === gameId)) {
        showNotification("Игра уже в корзине", "info");
        return;
      }

      cart.push(cartGame);
      localStorage.setItem("cart", JSON.stringify(cart));
      updateCartCount();
      showNotification("Игра добавлена в корзину!", "success");
    }
  } catch (error) {
    console.error("Ошибка добавления в корзину:", error);
    showNotification("Ошибка добавления в корзину", "error");
  }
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

// Обновляем счетчик корзины при загрузке
updateCartCount();

/**
 * Показать уведомление
 */
function showNotification(message, type = "info") {
  // Удаляем предыдущее уведомление, если есть
  const existingNotification = document.querySelector(".notification");
  if (existingNotification) {
    existingNotification.remove();
  }

  // Создаем новое уведомление
  const notification = document.createElement("div");
  notification.className = `notification ${type}`;
  notification.textContent = message;

  document.body.appendChild(notification);

  // Автоматически удаляем через 3 секунды
  setTimeout(() => {
    notification.style.animation = "slideOutRight 0.3s ease";
    setTimeout(() => {
      notification.remove();
    }, 300);
  }, 3000);
}

// Анимация для выхода уведомления
const style = document.createElement("style");
style.textContent = `
  @keyframes slideOutRight {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(400px);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);
