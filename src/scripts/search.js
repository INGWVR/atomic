/**
 * Обработчик поиска игр
 */

const CATALOG_API_URL = "http://localhost:8000/api/v1";

document.addEventListener("DOMContentLoaded", function () {
  console.log("[Search] Инициализация");

  // Инициализируем страницу поиска, если мы на ней
  if (window.location.pathname.includes("search.html")) {
    console.log("[Search] Инициализация страницы поиска");
    initSearchFunctionality();
    loadFilters();
    loadAllGames();
  }
});

/**
 * Инициализация функционала поиска на странице поиска
 */
function initSearchFunctionality() {
  const searchInput = document.getElementById("search-input");
  const searchBtn = document.getElementById("search-btn");
  const clearFiltersBtn = document.getElementById("clear-filters");
  const catalogGrid = document.getElementById("catalog-grid");

  if (!searchInput || !searchBtn || !catalogGrid) {
    console.log("[Search] Элементы поиска не найдены");
    return;
  }

  // Обработчик клика по кнопке поиска
  searchBtn.addEventListener("click", function () {
    performSearch();
  });

  // Обработчик нажатия Enter в поле поиска
  searchInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
      e.preventDefault();
      performSearch();
    }
  });

  // Обработчик сброса фильтров
  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener("click", function () {
      clearFilters();
    });
  }

  // Обработчики изменения фильтров
  const genreFilter = document.getElementById("genre-filter");
  const developerFilter = document.getElementById("developer-filter");
  const platformFilter = document.getElementById("platform-filter");
  const sortFilter = document.getElementById("sort-filter");

  [genreFilter, developerFilter, platformFilter, sortFilter].forEach(
    (filter) => {
      if (filter) {
        filter.addEventListener("change", function () {
          performSearch();
        });
      }
    }
  );
}

/**
 * Загрузка фильтров (жанры, разработчики, платформы)
 */
async function loadFilters() {
  try {
    // Загружаем жанры
    const genresResponse = await fetch(`${CATALOG_API_URL}/genres`);
    if (genresResponse.ok) {
      const genres = await genresResponse.json();
      populateGenreFilter(genres);
    }

    // Загружаем платформы
    const platformsResponse = await fetch(`${CATALOG_API_URL}/platforms`);
    if (platformsResponse.ok) {
      const platforms = await platformsResponse.json();
      populatePlatformFilter(platforms);
    }

    // Загружаем разработчиков
    const devsResponse = await fetch(`${CATALOG_API_URL}/developers`);
    if (devsResponse.ok) {
      const developers = await devsResponse.json();
      populateDeveloperFilter(developers);
    }
  } catch (error) {
    console.error("[Search] Ошибка загрузки фильтров:", error);
  }
}

/**
 * Заполнение фильтра жанров
 */
function populateGenreFilter(genres) {
  const genreFilter = document.getElementById("genre-filter");
  if (!genreFilter || !genres || !genres.length) return;

  genres.forEach((genre) => {
    const option = document.createElement("option");
    option.value = genre.slug;
    option.textContent = genre.name;
    genreFilter.appendChild(option);
  });
}

/**
 * Заполнение фильтра платформ
 */
function populatePlatformFilter(platforms) {
  const platformFilter = document.getElementById("platform-filter");
  if (!platformFilter || !platforms || !platforms.length) return;

  platforms.forEach((platform) => {
    const option = document.createElement("option");
    option.value = platform.slug;
    option.textContent = platform.name;
    platformFilter.appendChild(option);
  });
}

/**
 * Заполнение фильтра разработчиков
 */
function populateDeveloperFilter(developers) {
  const developerFilter = document.getElementById("developer-filter");
  if (!developerFilter || !developers || !developers.length) return;

  // Сортируем разработчиков по имени
  const sortedDevelopers = developers.sort((a, b) =>
    a.name.localeCompare(b.name)
  );

  sortedDevelopers.forEach((developer) => {
    const option = document.createElement("option");
    option.value = developer.id;
    option.textContent = developer.name;
    developerFilter.appendChild(option);
  });
}

/**
 * Выполнение поиска
 */
async function performSearch() {
  const query = document.getElementById("search-input").value.trim();
  const catalogGrid = document.getElementById("catalog-grid");

  // Проверяем минимальную длину запроса
  if (query && query.length < 2) {
    showNotification(
      "Поисковый запрос должен содержать минимум 2 символа",
      "warning"
    );
    return;
  }

  try {
    // Показываем состояние загрузки
    showLoading();

    // Собираем параметры фильтров
    const params = new URLSearchParams();

    if (query) {
      params.append("q", query);
    }

    const genreFilter = document.getElementById("genre-filter").value;
    if (genreFilter) {
      params.append("genre_slug", genreFilter);
    }

    const platformFilter = document.getElementById("platform-filter").value;
    if (platformFilter) {
      params.append("platform_slug", platformFilter);
    }

    const developerFilter = document.getElementById("developer-filter").value;
    if (developerFilter) {
      params.append("developer_id", developerFilter);
    }

    // Выполняем поиск
    const endpoint = query ? "/search" : "/games";
    const url = `${CATALOG_API_URL}${endpoint}?${params.toString()}&page_size=50`;

    console.log("[Search] Запрос:", url);

    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("[Search] Результаты:", data);

    // Сохраняем результаты для использования в корзине
    window.searchResults = data.games || [];

    // Применяем сортировку
    const sortedResults = applySorting(window.searchResults);

    // Отображаем результаты
    displaySearchResults(sortedResults, query);
  } catch (error) {
    console.error("[Search] Ошибка при поиске:", error);
    showNotification("Ошибка при выполнении поиска", "error");

    // Очищаем контейнер информации о результатах
    const resultsContainer = document.getElementById(
      "search-results-container"
    );
    if (resultsContainer) {
      resultsContainer.innerHTML = "";
    }

    catalogGrid.innerHTML = `
      <div class="no-results">
        <div class="no-results-icon">❌</div>
        <h3>Ошибка загрузки</h3>
        <p>Не удалось выполнить поиск</p>
        <button class="search-action-btn" onclick="loadAllGames()">
          Попробовать снова
        </button>
      </div>
    `;
  }
}

/**
 * Применение сортировки к результатам
 */
function applySorting(games) {
  const sortFilter = document.getElementById("sort-filter").value;

  if (!sortFilter || sortFilter === "popularity") {
    return games;
  }

  const sorted = [...games];

  switch (sortFilter) {
    case "price-low":
      sorted.sort((a, b) => a.price - b.price);
      break;
    case "price-high":
      sorted.sort((a, b) => b.price - a.price);
      break;
    case "title":
      sorted.sort((a, b) => a.title.localeCompare(b.title));
      break;
    case "newest":
      sorted.sort((a, b) => b.id - a.id);
      break;
    default:
      break;
  }

  return sorted;
}

/**
 * Отображение результатов поиска
 */
function displaySearchResults(results, query) {
  const catalogGrid = document.getElementById("catalog-grid");
  const resultsContainer = document.getElementById("search-results-container");
  const mainHeading = document.querySelector("h1");

  if (!catalogGrid || !resultsContainer) {
    console.error("[Search] Контейнеры не найдены");
    return;
  }

  // Обновляем заголовок страницы
  if (mainHeading) {
    mainHeading.textContent = query
      ? `Результаты поиска: "${query}"`
      : "Поиск по играм";
  }

  if (results.length === 0) {
    // Очищаем контейнер информации о результатах
    resultsContainer.innerHTML = "";

    catalogGrid.innerHTML = `
      <div class="no-results">
        <div class="no-results-icon">🔍</div>
        <h3>По вашему запросу ничего не найдено</h3>
        <p>Попробуйте изменить поисковый запрос или использовать другие ключевые слова</p>
        <div class="search-suggestions">
          <button class="search-action-btn" onclick="clearSearch()">
            Показать все игры
          </button>
        </div>
      </div>
    `;
  } else {
    // Добавляем информацию о количестве результатов в отдельный контейнер
    resultsContainer.innerHTML = `
      <div class="search-results-info">
        <p class="search-results-count">
          Найдено: <strong>${results.length} ${getGameWord(
      results.length
    )}</strong>${query ? ` по запросу "${query}"` : ""}
        </p>
        <button class="clear-search-btn" onclick="clearSearch()">
          Сбросить поиск
        </button>
      </div>
    `;

    // Отображаем сетку игр
    const resultsGrid = results.map((game) => createGameCard(game)).join("");
    catalogGrid.innerHTML = resultsGrid;
  }

  // Плавно прокручиваем к каталогу
  const catalogSection = document.querySelector(".catalog-section");
  if (catalogSection) {
    catalogSection.scrollIntoView({ behavior: "smooth" });
  }
}

/**
 * Создание карточки игры
 */
function createGameCard(game) {
  const genres = game.genres?.map((g) => g.name).join(", ") || "Без жанра";
  const platforms =
    game.platforms?.map((p) => p.name).join(", ") || "Не указано";
  const developer = game.developer?.name || "Неизвестен";

  return `
    <div class="game-card" onclick="openGameDetail('${game.id}')">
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
        <h4 class="game-title">${game.title}</h4>
        <p class="game-developer">${developer}</p>
      </div>
      <div class="game-footer">
        <span class="game-price">${game.price} ₽</span>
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
 * Показ состояния загрузки
 */
function showLoading() {
  const catalogGrid = document.getElementById("catalog-grid");
  catalogGrid.innerHTML = `
    <div class="loading-state">
      <div class="loading-spinner"></div>
      <p>Поиск игр...</p>
    </div>
  `;
}

/**
 * Загрузка всех игр
 */
async function loadAllGames() {
  const catalogGrid = document.getElementById("catalog-grid");
  const resultsContainer = document.getElementById("search-results-container");

  // Очищаем контейнер информации о результатах
  if (resultsContainer) {
    resultsContainer.innerHTML = "";
  }

  try {
    showLoading();

    const response = await fetch(`${CATALOG_API_URL}/games?page_size=50`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    const allGames = data.games || [];

    window.searchResults = allGames;

    if (allGames.length === 0) {
      catalogGrid.innerHTML = `
        <div class="no-results">
          <div class="no-results-icon">📦</div>
          <h3>Каталог пуст</h3>
          <p>В данный момент нет доступных игр</p>
        </div>
      `;
    } else {
      const gamesGrid = allGames.map((game) => createGameCard(game)).join("");
      catalogGrid.innerHTML = gamesGrid;
    }
  } catch (error) {
    console.error("[Search] Ошибка при загрузке каталога:", error);
    catalogGrid.innerHTML = `
      <div class="no-results">
        <div class="no-results-icon">❌</div>
        <h3>Ошибка загрузки</h3>
        <p>Не удалось загрузить каталог игр</p>
        <button class="search-action-btn" onclick="loadAllGames()">
          Попробовать снова
        </button>
      </div>
    `;
  }
}

/**
 * Очистка поиска
 */
function clearSearch() {
  const searchInput = document.getElementById("search-input");
  const mainHeading = document.querySelector("h1");
  const resultsContainer = document.getElementById("search-results-container");

  // Очищаем поле поиска
  if (searchInput) {
    searchInput.value = "";
  }

  // Очищаем контейнер информации о результатах
  if (resultsContainer) {
    resultsContainer.innerHTML = "";
  }

  // Сбрасываем фильтры
  clearFilters();

  // Восстанавливаем заголовок
  if (mainHeading) {
    mainHeading.textContent = "Поиск по играм";
  }

  // Загружаем все игры
  loadAllGames();
}

/**
 * Сброс фильтров
 */
function clearFilters() {
  document.getElementById("genre-filter").value = "";
  document.getElementById("developer-filter").value = "";
  document.getElementById("platform-filter").value = "";
  document.getElementById("sort-filter").value = "popularity";
}

/**
 * Получение правильной формы слова "игра"
 */
function getGameWord(count) {
  if (count % 10 === 1 && count % 100 !== 11) {
    return "игра";
  } else if (
    [2, 3, 4].includes(count % 10) &&
    ![12, 13, 14].includes(count % 100)
  ) {
    return "игры";
  } else {
    return "игр";
  }
}

/**
 * Добавление игры в корзину
 */
async function addToCart(gameId) {
  try {
    // Получаем полную информацию об игре
    const response = await fetch(`${CATALOG_API_URL}/games/${gameId}`);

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

      // Обновляем счетчик в header, если доступен
      if (typeof window.updateHeaderCartCount === "function") {
        window.updateHeaderCartCount();
      }

      showNotification("Игра добавлена в корзину!", "success");
    }
  } catch (error) {
    console.error("[Search] Ошибка добавления в корзину:", error);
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
    const totalItems = cart.reduce(
      (sum, item) => sum + (item.quantity || 1),
      0
    );
    cartCountElement.textContent = totalItems;
  }
}

/**
 * Открытие детальной страницы игры
 */
function openGameDetail(gameId) {
  window.location.href = `game-detail.html?id=${gameId}`;
}

/**
 * Показ уведомления (использует глобальную функцию если есть)
 */
function showNotification(message, type = "info") {
  if (typeof window.showNotification === "function") {
    window.showNotification(message, type);
  } else {
    console.log(`[${type.toUpperCase()}] ${message}`);
  }
}
