/**
 * Cart JavaScript для Атомной Лавки
 * Управление корзиной игр
 */

// Константы API
// Используем относительные пути для Flask приложения
const CART_API_URL = "/api/v1/cart/calculate";
const ORDERS_API_URL = "/api/v1/orders";

// ========================================
// Функции для работы с корзиной
// ========================================

/**
 * Получить корзину из localStorage
 */
function getCart() {
  const cart = localStorage.getItem("cart");
  return cart ? JSON.parse(cart) : [];
}

/**
 * Сохранить корзину в localStorage
 */
function saveCart(cart) {
  localStorage.setItem("cart", JSON.stringify(cart));
  updateCartCount();
}

/**
 * Обновить счетчик корзины в header
 */
function updateCartCount() {
  const cart = getCart();
  const cartCountElement = document.getElementById("cart-count");
  if (cartCountElement) {
    cartCountElement.textContent = cart.length;
  }
}

/**
 * Добавить игру в корзину
 */
function addToCart(game) {
  const cart = getCart();

  // Проверяем, есть ли уже эта игра в корзине
  const existingGame = cart.find((item) => item.id === game.id);

  if (existingGame) {
    showNotification("Игра уже в корзине", "info");
    return;
  }

  // Добавляем игру в корзину
  cart.push({
    id: game.id,
    title: game.title,
    developer: game.developer,
    price: game.price,
    coverImage: game.coverImage || "assets/images/logo.svg",
    platforms: game.platforms || [],
  });

  saveCart(cart);
  showNotification("Игра добавлена в корзину!", "success");
}

/**
 * Удалить игру из корзины
 */
function removeFromCart(gameId) {
  const cart = getCart();
  const updatedCart = cart.filter((item) => item.id !== gameId);
  saveCart(updatedCart);

  // Перезагружаем корзину
  loadCart();

  showNotification("Игра удалена из корзины", "info");
}

// ========================================
// Инициализация страницы корзины
// ========================================

document.addEventListener("DOMContentLoaded", function () {
  console.log("[Cart] Инициализация корзины...");

  updateCartCount();
  loadCart();
  initCartHandlers();
});

// ========================================
// Загрузка и отображение корзины
// ========================================

/**
 * Загрузка корзины через Cart API
 */
async function loadCart() {
  const cart = getCart();

  if (cart.length === 0) {
    showEmptyCart();
    return;
  }

  // Показываем индикатор загрузки
  showLoadingState();

  try {
    // Формируем запрос для Cart API
    const cartRequest = {
      items: cart.map((game) => ({
        game_id: game.id,
        quantity: 1, // По умолчанию 1 шт
      })),
    };

    // Отправляем запрос к Cart Service для валидации и расчета
    const response = await fetch(CART_API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(cartRequest),
    });

    if (!response.ok) {
      throw new Error("Ошибка валидации корзины");
    }

    const validatedCart = await response.json();

    // Проверяем, что корзина не пуста после валидации
    if (!validatedCart.items || validatedCart.items.length === 0) {
      console.warn("Все игры в корзине недоступны");
      showEmptyCart();
      // Очищаем локальную корзину от недоступных игр
      saveCart([]);
      return;
    }

    // Обновляем локальную корзину с актуальными данными
    const updatedCart = validatedCart.items.map((item) => {
      const localGame = cart.find((g) => g.id === item.game_id);
      return {
        id: item.game_id,
        title: item.title,
        price: item.price,
        developer: localGame?.developer || "Неизвестен",
        coverImage: localGame?.coverImage || "assets/images/logo.svg",
        platforms: localGame?.platforms || [],
        quantity: item.quantity,
        subtotal: item.subtotal,
      };
    });

    // Отображаем валидированную корзину
    renderCartItems(updatedCart);
    updateCartSummary(validatedCart);
    showCartContent();
  } catch (error) {
    console.error("Ошибка загрузки корзины через API:", error);
    showNotification(
      "Ошибка загрузки корзины. Показываем локальные данные.",
      "error"
    );

    // Fallback: показываем локальные данные
    renderCartItems(cart);
    updateCartSummaryLocal(cart);
    showCartContent();
  }
}

/**
 * Отображение товаров в корзине
 */
function renderCartItems(cart) {
  const cartItemsContainer = document.getElementById("cart-items");

  if (!cartItemsContainer) {
    console.error("Контейнер cart-items не найден");
    return;
  }

  // Очищаем контейнер
  cartItemsContainer.innerHTML = "";

  // Отображаем каждую игру
  cart.forEach((game) => {
    const cartItem = createCartItem(game);
    cartItemsContainer.appendChild(cartItem);
  });
}

/**
 * Создание элемента товара в корзине
 */
function createCartItem(game) {
  const cartItem = document.createElement("div");
  cartItem.className = "cart-item";

  // Формируем список платформ
  const platformsHTML =
    game.platforms && game.platforms.length > 0
      ? game.platforms
          .map(
            (platform) =>
              `<span class="platform-badge">${platform.name || platform}</span>`
          )
          .join("")
      : "";

  cartItem.innerHTML = `
    <div class="cart-item-image">
      <img src="${game.coverImage}" alt="${game.title}" 
           class="${
             !game.coverImage || game.coverImage.includes("logo.svg")
               ? "game-placeholder"
               : ""
           }"
           onerror="this.src='assets/images/logo.svg'" />
    </div>
    <div class="cart-item-info">
      <h4 class="cart-item-title">${game.title}</h4>
      <p class="cart-item-developer">Разработчик: ${
        game.developer || "Неизвестен"
      }</p>
      ${
        platformsHTML
          ? `<div class="cart-item-platforms">${platformsHTML}</div>`
          : ""
      }
      <div class="cart-item-price">${game.price} ₽</div>
    </div>
    <div class="cart-item-actions">
      <button class="remove-from-cart-btn" data-game-id="${game.id}">
        🗑️ Удалить
      </button>
    </div>
  `;

  return cartItem;
}

/**
 * Обновление итоговой информации (от Cart API)
 */
function updateCartSummary(validatedCart) {
  const totalItems = validatedCart.total_items || validatedCart.items.length;
  const totalPrice = parseFloat(validatedCart.total_price);

  // Обновляем элементы
  const totalItemsElement = document.getElementById("total-items");
  const subtotalElement = document.getElementById("subtotal");
  const totalPriceElement = document.getElementById("total-price");

  if (totalItemsElement) {
    totalItemsElement.textContent = totalItems;
  }

  if (subtotalElement) {
    subtotalElement.textContent = `${totalPrice.toFixed(2)} ₽`;
  }

  if (totalPriceElement) {
    totalPriceElement.textContent = `${totalPrice.toFixed(2)} ₽`;
  }
}

/**
 * Обновление итоговой информации (локально, fallback)
 */
function updateCartSummaryLocal(cart) {
  const totalItems = cart.length;
  const totalPrice = cart.reduce(
    (sum, game) => sum + parseFloat(game.price),
    0
  );

  // Обновляем элементы
  const totalItemsElement = document.getElementById("total-items");
  const subtotalElement = document.getElementById("subtotal");
  const totalPriceElement = document.getElementById("total-price");

  if (totalItemsElement) {
    totalItemsElement.textContent = totalItems;
  }

  if (subtotalElement) {
    subtotalElement.textContent = `${totalPrice.toFixed(2)} ₽`;
  }

  if (totalPriceElement) {
    totalPriceElement.textContent = `${totalPrice.toFixed(2)} ₽`;
  }
}

// ========================================
// Состояния отображения
// ========================================

/**
 * Показать индикатор загрузки
 */
function showLoadingState() {
  const loadingState = document.getElementById("loading-state");
  const cartContent = document.getElementById("cart-content");
  const emptyCart = document.getElementById("empty-cart");

  if (loadingState) loadingState.style.display = "flex";
  if (cartContent) cartContent.style.display = "none";
  if (emptyCart) emptyCart.style.display = "none";
}

/**
 * Показать контент корзины
 */
function showCartContent() {
  const loadingState = document.getElementById("loading-state");
  const cartContent = document.getElementById("cart-content");
  const emptyCart = document.getElementById("empty-cart");

  if (loadingState) loadingState.style.display = "none";
  if (cartContent) cartContent.style.display = "grid";
  if (emptyCart) emptyCart.style.display = "none";
}

/**
 * Показать пустую корзину
 */
function showEmptyCart() {
  const loadingState = document.getElementById("loading-state");
  const cartContent = document.getElementById("cart-content");
  const emptyCart = document.getElementById("empty-cart");

  if (loadingState) loadingState.style.display = "none";
  if (cartContent) cartContent.style.display = "none";
  if (emptyCart) emptyCart.style.display = "flex";
}

// ========================================
// Оформление заказа
// ========================================

/**
 * Оформление заказа
 */
async function checkout() {
  const cart = getCart();

  if (cart.length === 0) {
    showNotification("Корзина пуста", "error");
    return;
  }

  // Проверяем авторизацию
  const token = localStorage.getItem("token");
  if (!token) {
    showNotification(
      "Для оформления заказа необходимо войти в систему",
      "error"
    );
    setTimeout(() => {
      window.location.href = "login.html";
    }, 2000);
    return;
  }

  try {
    const checkoutBtn = document.getElementById("checkout-btn");
    const originalText = checkoutBtn.textContent;

    // Блокируем кнопку
    checkoutBtn.disabled = true;
    checkoutBtn.textContent = "⚡ Оформление...";

    // Формируем запрос для API Orders
    const orderRequest = {
      items: cart.map((game) => ({
        game_id: game.id,
        quantity: 1, // По умолчанию 1 шт
      })),
    };

    // Отправляем запрос на сервер Orders
    const response = await fetch(ORDERS_API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(orderRequest),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.message || "Ошибка создания заказа");
    }

    const orderData = await response.json();

    // Показываем успешное сообщение с данными заказа
    await showOrderSuccess(cart, orderData.order.id);

    // Очищаем корзину
    saveCart([]);

    // Показываем пустую корзину
    showEmptyCart();

    // Восстанавливаем кнопку
    checkoutBtn.disabled = false;
    checkoutBtn.textContent = originalText;
  } catch (error) {
    console.error("Ошибка оформления заказа:", error);
    showNotification(
      error.message || "Ошибка оформления заказа. Попробуйте позже.",
      "error"
    );

    // Восстанавливаем кнопку
    const checkoutBtn = document.getElementById("checkout-btn");
    checkoutBtn.disabled = false;
    checkoutBtn.textContent = "⚡ Оформить заказ";
  }
}

/**
 * Показать успешное оформление заказа
 */
async function showOrderSuccess(cart, orderId) {
  const totalPrice = cart.reduce(
    (sum, game) => sum + parseFloat(game.price),
    0
  );

  // Используем красивое модальное окно
  await window.modalModule.showOrderSuccessModal({
    orderId: orderId || "N/A",
    games: cart,
    totalPrice: totalPrice,
  });
}

// ========================================
// Обработчики событий
// ========================================

/**
 * Инициализация обработчиков
 */
function initCartHandlers() {
  // Обработчик удаления игры
  document.addEventListener("click", async function (e) {
    if (e.target.classList.contains("remove-from-cart-btn")) {
      const gameId = e.target.getAttribute("data-game-id");
      if (gameId) {
        // Показываем красивое модальное окно подтверждения
        const confirmed = await window.modalModule.showConfirmModal({
          title: "Удаление из корзины",
          message: "Вы уверены, что хотите удалить эту игру из корзины?",
          icon: "🗑️",
          confirmText: "Удалить",
          cancelText: "Отмена",
        });

        if (confirmed) {
          removeFromCart(gameId);
        }
      }
    }
  });

  // Обработчик оформления заказа
  const checkoutBtn = document.getElementById("checkout-btn");
  if (checkoutBtn) {
    checkoutBtn.addEventListener("click", function (e) {
      e.preventDefault();
      checkout();
    });
  }
}

// ========================================
// Уведомления
// ========================================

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

// Экспортируем функции для использования в других скриптах
window.cartModule = {
  addToCart,
  removeFromCart,
  getCart,
  updateCartCount,
};
