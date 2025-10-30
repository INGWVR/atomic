/**
 * Game Detail JavaScript для Атомной Лавки
 * Отображение детальной информации об игре, Steam отзывов и рекомендаций
 */

// Используем относительные пути для Flask приложения
const API_BASE_URL = "";
const RECOMMENDER_API_URL = "";

// Текущая игра
let currentGame = null;

/**
 * Инициализация при загрузке страницы
 */
document.addEventListener("DOMContentLoaded", async () => {
  const urlParams = new URLSearchParams(window.location.search);
  const gameId = urlParams.get("id");

  if (!gameId) {
    showError("ID игры не указан");
    return;
  }

  console.log("[Game Detail] Загрузка информации об игре:", gameId);

  await loadGameDetail(gameId);
  await loadDeveloperGames(currentGame?.developer?.id, gameId);
  await loadSimilarGames(currentGame?.genres[0]?.slug, gameId);
});

/**
 * Загрузка информации об игре
 */
async function loadGameDetail(gameId) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/games/${gameId}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const game = await response.json();
    currentGame = game;
    console.log("[Game Detail] Информация об игре загружена:", game.title);

    displayGameDetail(game);

    // Если есть Steam ID, загружаем отзывы
    if (game.steam_app_id) {
      loadSteamReviews(game.steam_app_id);
    }
  } catch (error) {
    console.error("❌ Ошибка загрузки информации об игре:", error);
    showError("Не удалось загрузить информацию об игре");
  }
}

/**
 * Отображение информации об игре
 */
function displayGameDetail(game) {
  const detailSection = document.getElementById("game-detail");

  // Обновляем заголовок страницы
  document.title = `${game.title} — Атомная Лавка`;

  const genres = game.genres.map((g) => g.name).join(", ");
  const platforms = game.platforms.map((p) => p.name).join(", ");

  detailSection.innerHTML = `
    <div class="container">
      <div class="game-detail-hero">
        <div class="game-detail-cover">
          <img src="${game.cover_image_url || "assets/images/logo.svg"}" 
               alt="${game.title}"
               class="${!game.cover_image_url ? "game-placeholder" : ""}"
               onerror="this.src='assets/images/logo.svg'">
        </div>
        
        <div class="game-detail-info">
          <h1 class="game-detail-title">${game.title}</h1>
          <p class="game-detail-developer">Разработчик: ${
            game.developer.name
          }</p>
          
          <div class="game-detail-meta">
            <div class="meta-item">
              <span class="meta-label">Жанры</span>
              <span class="meta-value">${genres}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">Платформы</span>
              <span class="meta-value">${platforms}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">Год выпуска</span>
              <span class="meta-value">${
                game.release_year || "Не указан"
              }</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">Издатель</span>
              <span class="meta-value">${game.publisher || "Не указан"}</span>
            </div>
          </div>
          
          <div class="game-detail-tags">
            ${game.genres
              .map((g) => `<span class="game-tag genre">${g.name}</span>`)
              .join("")}
            ${game.platforms
              .map((p) => `<span class="game-tag">${p.name}</span>`)
              .join("")}
          </div>
          
          ${
            game.metacritic_score
              ? `
            <div class="meta-item">
              <span class="meta-label">Оценка Metacritic</span>
              <span class="meta-value" style="color: var(--atomic-accent); font-size: 24px; font-weight: 700;">
                ${game.metacritic_score}/100
              </span>
            </div>
          `
              : ""
          }
          
          <div class="game-detail-description">
            <p>${game.description || "Описание отсутствует"}</p>
          </div>
          
          <div class="game-detail-price">${
            game.formatted_price || game.price + " ₽"
          }</div>
          
          <div class="game-detail-actions">
            <button class="buy-btn-large" onclick="addToCart('${game.id}')">
              <img src="assets/images/cart-white.svg" alt="cart" style="width: 20px; height: 20px; vertical-align: middle;" />
              Купить ключ
            </button>
            <button class="wishlist-btn" onclick="addToWishlist('${game.id}')">
              <img src="assets/images/like.svg" alt="like" style="width: 20px; height: 20px; filter: drop-shadow(0 0 4px rgba(255, 0, 0, 0.6));" />
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
}

/**
 * Загрузка отзывов Steam через AI сервис
 */
async function loadSteamReviews(steamAppId) {
  const reviewsSection = document.getElementById("steam-reviews");
  const reviewsContent = document.getElementById("steam-reviews-content");

  if (!currentGame || !currentGame.id) {
    console.warn("[Reviews] Нет информации об игре для загрузки отзывов");
    return;
  }

  try {
    // Показываем индикатор загрузки
    reviewsSection.style.display = "block";
    reviewsContent.innerHTML = `
      <div class="loading-state">
        <div class="loading-spinner"></div>
        <p>🤖 AI анализирует и генерирует популярные отзывы Steam...</p>
      </div>
    `;

    console.log("[Reviews] Запрос AI отзывов для игры:", currentGame.id);

    // Запрашиваем AI отзывы
    const response = await fetch(
      `${RECOMMENDER_API_URL}/api/v1/reviews/generate`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          game_id: currentGame.id,
        }),
      }
    );

    if (!response.ok) {
      throw new Error(`AI Service error: ${response.status}`);
    }

    const data = await response.json();
    const reviews = data.reviews || [];

    console.log(
      "[Reviews] 🤖 Получено AI отзывов:",
      reviews.length,
      "| AI Generated:",
      data.ai_generated
    );

    displaySteamReviews(reviews, data.ai_generated);
  } catch (error) {
    console.error("❌ Ошибка загрузки AI отзывов:", error);

    // Fallback: показываем стандартные демо-отзывы
    const demoReviews = [
      {
        author: "SteamUser2025",
        rating: "positive",
        review_text:
          "Отличная игра! Великолепная атмосфера, проработанный мир и интересный геймплей. Графика на высшем уровне, а саундтрек просто потрясающий. Рекомендую всем любителям качественных игр!",
        date: "15 января 2025",
        playtime_hours: 42,
        helpful_count: 156,
      },
      {
        author: "GamerPro",
        rating: "positive",
        review_text:
          "Игра превзошла все мои ожидания. Уникальный сеттинг, отличная оптимизация и захватывающий сюжет. Боевая система продумана до мелочей.",
        date: "10 января 2025",
        playtime_hours: 28,
        helpful_count: 98,
      },
      {
        author: "HardcoreGamer",
        rating: "positive",
        review_text:
          "Лучшая игра года! Визуальная составляющая потрясает, а игровой процесс затягивает на долгие часы. Разработчики постарались на славу.",
        date: "5 января 2025",
        playtime_hours: 67,
        helpful_count: 203,
      },
    ];

    console.log("[Reviews] Используем fallback демо-отзывы");
    displaySteamReviews(demoReviews, false);
  }
}

/**
 * Отображение отзывов Steam
 */
function displaySteamReviews(reviews, aiGenerated = false) {
  const reviewsSection = document.getElementById("steam-reviews");
  const reviewsContent = document.getElementById("steam-reviews-content");

  if (reviews.length === 0) {
    reviewsSection.style.display = "none";
    return;
  }

  reviewsSection.style.display = "block";

  // Добавляем AI Badge в заголовок если отзывы AI-генерированные
  const sectionTitle = reviewsSection.querySelector(".section-title");
  if (sectionTitle && aiGenerated) {
    const aiBadge = `<span class="ai-reviews-badge" title="Отзывы сгенерированы AI на основе анализа игры">🤖 AI</span>`;
    if (!sectionTitle.querySelector(".ai-reviews-badge")) {
      sectionTitle.innerHTML += ` ${aiBadge}`;
    }
  }

  reviewsContent.innerHTML = reviews
    .map(
      (review) => `
    <div class="review-card ${aiGenerated ? "ai-generated" : ""}">
      <div class="review-header">
        <span class="review-author">
          <img src="assets/images/gamer.svg" alt="user" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(255, 0, 0, 0.6));" />
          ${review.author}
        </span>
        <div class="review-rating">
          <span class="review-rating-badge ${review.rating}">
            ${
              review.rating === "positive"
                ? '<img src="assets/images/like2.svg" alt="like" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(0, 255, 0, 0.6));" /> Рекомендую'
                : '<img src="assets/images/dislike.svg" alt="dislike" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(255, 0, 0, 0.6));" /> Не рекомендую'
            }
          </span>
        </div>
      </div>
      <p class="review-text">${review.review_text}</p>
      <div class="review-meta">
        <span>
          <img src="assets/images/time.svg" alt="time" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(255, 0, 0, 0.6));" />
          ${review.playtime_hours} часов в игре
        </span>
        <span class="review-helpful">
          <img src="assets/images/success.svg" alt="success" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(0, 255, 0, 0.6));" />
          ${review.helpful_count} человек посчитали этот отзыв полезным
        </span>
        <span>
          <img src="assets/images/calendar.svg" alt="calendar" style="width: 16px; height: 16px; vertical-align: middle; filter: drop-shadow(0 0 4px rgba(255, 0, 0, 0.6));" />
          ${review.date}
        </span>
      </div>
    </div>
  `
    )
    .join("");
}

/**
 * Загрузка других игр разработчика
 */
async function loadDeveloperGames(developerId, currentGameId) {
  if (!developerId) return;

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/games?developer_id=${developerId}&page_size=6`
    );

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    const games = data.games.filter((g) => g.id !== currentGameId);

    console.log("[Game Detail] Загружено игр разработчика:", games.length);

    displayRelatedGames(games, "developer-games");
  } catch (error) {
    console.error("❌ Ошибка загрузки игр разработчика:", error);
  }
}

/**
 * Загрузка игр похожего жанра
 */
async function loadSimilarGames(genreSlug, currentGameId) {
  if (!genreSlug) return;

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/games?genre_slug=${genreSlug}&page_size=6`
    );

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    const games = data.games.filter((g) => g.id !== currentGameId);

    console.log("[Game Detail] Загружено игр схожего жанра:", games.length);

    displayRelatedGames(games, "genre-games");
  } catch (error) {
    console.error("❌ Ошибка загрузки похожих игр:", error);
  }
}

/**
 * Отображение связанных игр
 */
function displayRelatedGames(games, containerId) {
  const container = document.getElementById(containerId);

  if (games.length === 0) {
    container.innerHTML =
      '<div class="empty-state"><p>Игры не найдены</p></div>';
    return;
  }

  container.innerHTML = games.map((game) => createSmallGameCard(game)).join("");
}

/**
 * Создание компактной карточки игры
 */
function createSmallGameCard(game) {
  const genre = game.genres[0]?.name || "Game";
  const platform = game.platforms[0]?.name || "PC";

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
          <span class="game-genre">${genre}</span>
          <span class="game-platform">${platform}</span>
        </div>
        <h3 class="game-title">${game.title}</h3>
        <p class="game-developer">${game.developer.name}</p>
        <div class="game-price">${
          game.formatted_price || game.price + " ₽"
        }</div>
      </div>
    </div>
  `;
}

/**
 * Открытие страницы с деталями игры
 */
function openGameDetail(gameId) {
  window.location.href = `game-detail.html?id=${gameId}`;
}

/**
 * Добавление игры в корзину
 */
function addToCart(gameId) {
  if (!currentGame) {
    showNotification("Информация об игре еще не загружена", "error");
    return;
  }

  let cart = JSON.parse(localStorage.getItem("cart") || "[]");

  // Проверяем, есть ли уже эта игра в корзине
  if (cart.find((item) => item.id === gameId)) {
    showNotification("Эта игра уже в корзине!", "info");
    return;
  }

  // Формируем объект игры для корзины с полной информацией
  const cartGame = {
    id: currentGame.id,
    title: currentGame.title,
    developer: currentGame.developer.name,
    price: currentGame.price,
    coverImage: currentGame.cover_image_url || "assets/images/logo.svg",
    platforms: currentGame.platforms.map((p) => ({ name: p.name })),
  };

  cart.push(cartGame);
  localStorage.setItem("cart", JSON.stringify(cart));

  // Обновляем счетчик корзины
  const cartCountElement = document.getElementById("cart-count");
  if (cartCountElement) {
    cartCountElement.textContent = cart.length;
  }

  showNotification("Игра добавлена в корзину!", "success");
}

/**
 * Добавление игры в избранное
 */
function addToWishlist(gameId) {
  let wishlist = JSON.parse(localStorage.getItem("wishlist") || "[]");

  if (wishlist.includes(gameId)) {
    showNotification("Эта игра уже в избранном!", "info");
    return;
  }

  wishlist.push(gameId);
  localStorage.setItem("wishlist", JSON.stringify(wishlist));

  showNotification("Игра добавлена в избранное!", "success");
}

/**
 * Отображение ошибки
 */
function showError(message) {
  const detailSection = document.getElementById("game-detail");
  detailSection.innerHTML = `
    <div class="container">
      <div class="empty-state">
        <h2 style="color: var(--atomic-red); margin-bottom: 20px;">⚠️ Ошибка</h2>
        <p>${message}</p>
        <button class="buy-btn" onclick="window.location.href='index.html'" style="margin-top: 30px;">
          ← Вернуться в каталог
        </button>
      </div>
    </div>
  `;
}

// Обновляем счетчик корзины при загрузке
(() => {
  const cart = JSON.parse(localStorage.getItem("cart") || "[]");
  const cartCountElement = document.getElementById("cart-count");
  if (cartCountElement) {
    cartCountElement.textContent = cart.length;
  }
})();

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
const styleSheet = document.createElement("style");
styleSheet.textContent = `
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
document.head.appendChild(styleSheet);
