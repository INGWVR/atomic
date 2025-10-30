/**
 * Modal Windows JavaScript для Атомной Лавки
 * Красивые диалоговые окна в стиле Atomic Heart
 */

/**
 * Показать модальное окно подтверждения
 */
function showConfirmModal(options) {
  return new Promise((resolve) => {
    const {
      title = "Подтверждение",
      message = "Вы уверены?",
      icon = "⚠️",
      confirmText = "Да",
      cancelText = "Отмена",
    } = options;

    // Создаем overlay
    const overlay = document.createElement("div");
    overlay.className = "modal-overlay modal-confirm";

    // Создаем модальное окно
    overlay.innerHTML = `
      <div class="modal">
        <button class="modal-close" onclick="this.closest('.modal-overlay').remove()">×</button>
        <div class="modal-header">
          <span class="modal-icon">${icon}</span>
          <h2 class="modal-title">${title}</h2>
        </div>
        <div class="modal-body">
          <p>${message}</p>
        </div>
        <div class="modal-buttons">
          <button class="modal-btn modal-btn-secondary" data-action="cancel">
            ${cancelText}
          </button>
          <button class="modal-btn modal-btn-danger" data-action="confirm">
            ${confirmText}
          </button>
        </div>
      </div>
    `;

    // Добавляем на страницу
    document.body.appendChild(overlay);

    // Обработчики кнопок
    const confirmBtn = overlay.querySelector('[data-action="confirm"]');
    const cancelBtn = overlay.querySelector('[data-action="cancel"]');

    const closeModal = (result) => {
      overlay.classList.add("closing");
      setTimeout(() => {
        overlay.remove();
        resolve(result);
      }, 300);
    };

    confirmBtn.addEventListener("click", () => closeModal(true));
    cancelBtn.addEventListener("click", () => closeModal(false));

    // Закрытие по клику на overlay
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) {
        closeModal(false);
      }
    });

    // Закрытие по ESC
    const handleEscape = (e) => {
      if (e.key === "Escape") {
        closeModal(false);
        document.removeEventListener("keydown", handleEscape);
      }
    };
    document.addEventListener("keydown", handleEscape);
  });
}

/**
 * Показать модальное окно с информацией об успешном заказе
 */
function showOrderSuccessModal(options) {
  return new Promise((resolve) => {
    const { orderId = "N/A", games = [], totalPrice = 0 } = options;

    // Формируем список игр
    const gamesListHTML = games
      .map(
        (game) => `
      <li>
        <strong>${game.title}</strong> — ${game.price} ₽
      </li>
    `
      )
      .join("");

    // Создаем overlay
    const overlay = document.createElement("div");
    overlay.className = "modal-overlay modal-success";

    // Создаем модальное окно
    overlay.innerHTML = `
      <div class="modal">
        <button class="modal-close" onclick="this.closest('.modal-overlay').remove()">×</button>
        <div class="modal-header">
          <span class="modal-icon">
            <img src="assets/images/success.svg" alt="success" style="width: 64px; height: 64px; filter: drop-shadow(0 0 10px rgba(0, 255, 0, 0.6));" />
          </span>
          <h2 class="modal-title">Заказ оформлен!</h2>
        </div>
        <div class="modal-body">
          <p>Ваш заказ успешно создан и обрабатывается.</p>
          
          <div class="order-details">
            <div class="order-detail-row">
              <span class="order-detail-label">ID заказа:</span>
              <span class="order-detail-value order-id">${orderId}</span>
            </div>
            
            <div style="margin: 20px 0;">
              <strong style="color: var(--atomic-white); display: block; margin-bottom: 10px;">
                Игры в заказе:
              </strong>
              <ul class="order-games-list">
                ${gamesListHTML}
              </ul>
            </div>
            
            <div class="order-total">
              Итого: ${totalPrice.toFixed(2)} ₽
            </div>
          </div>
          
          <p style="margin-top: 20px; color: var(--atomic-accent);">
            ⚡ Ключи активации отправлены на ваш email!
          </p>
        </div>
        <div class="modal-buttons">
          <button class="modal-btn modal-btn-success" data-action="ok">
            Отлично!
          </button>
        </div>
      </div>
    `;

    // Добавляем на страницу
    document.body.appendChild(overlay);

    // Обработчик кнопки
    const okBtn = overlay.querySelector('[data-action="ok"]');

    const closeModal = () => {
      overlay.classList.add("closing");
      setTimeout(() => {
        overlay.remove();
        resolve();
      }, 300);
    };

    okBtn.addEventListener("click", closeModal);

    // Закрытие по клику на overlay
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) {
        closeModal();
      }
    });

    // Закрытие по ESC
    const handleEscape = (e) => {
      if (e.key === "Escape") {
        closeModal();
        document.removeEventListener("keydown", handleEscape);
      }
    };
    document.addEventListener("keydown", handleEscape);
  });
}

/**
 * Показать простое информационное модальное окно
 */
function showInfoModal(options) {
  return new Promise((resolve) => {
    const {
      title = "Информация",
      message = "",
      icon = "ℹ️",
      buttonText = "OK",
    } = options;

    // Создаем overlay
    const overlay = document.createElement("div");
    overlay.className = "modal-overlay";

    // Создаем модальное окно
    overlay.innerHTML = `
      <div class="modal">
        <button class="modal-close" onclick="this.closest('.modal-overlay').remove()">×</button>
        <div class="modal-header">
          <span class="modal-icon">${icon}</span>
          <h2 class="modal-title">${title}</h2>
        </div>
        <div class="modal-body">
          <p>${message}</p>
        </div>
        <div class="modal-buttons">
          <button class="modal-btn modal-btn-primary" data-action="ok">
            ${buttonText}
          </button>
        </div>
      </div>
    `;

    // Добавляем на страницу
    document.body.appendChild(overlay);

    // Обработчик кнопки
    const okBtn = overlay.querySelector('[data-action="ok"]');

    const closeModal = () => {
      overlay.classList.add("closing");
      setTimeout(() => {
        overlay.remove();
        resolve();
      }, 300);
    };

    okBtn.addEventListener("click", closeModal);

    // Закрытие по клику на overlay
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) {
        closeModal();
      }
    });

    // Закрытие по ESC
    const handleEscape = (e) => {
      if (e.key === "Escape") {
        closeModal();
        document.removeEventListener("keydown", handleEscape);
      }
    };
    document.addEventListener("keydown", handleEscape);
  });
}

/**
 * Показать модальное окно с AI-сгенерированным описанием
 */
function showAIDescriptionModal(options) {
  console.log("🎨 showAIDescriptionModal вызвана с параметрами:", {
    title: options.title,
    gameTitle: options.gameTitle,
    hasDescription: !!options.description,
    descriptionLength: options.description?.length || 0,
    keyFeaturesCount: options.keyFeatures?.length || 0,
    aiGenerated: options.aiGenerated,
  });

  return new Promise((resolve) => {
    try {
      const {
        title = "AI Описание сгенерировано",
        gameTitle = "",
        description = "",
        keyFeatures = [],
        aiGenerated = true,
      } = options;

      // Формируем список ключевых особенностей
      const featuresHTML =
        keyFeatures && keyFeatures.length > 0
          ? `
      <div style="margin-top: 20px;">
        <strong style="color: var(--atomic-accent); display: block; margin-bottom: 10px;">
          ✨ Ключевые особенности:
        </strong>
        <ul class="ai-features-list">
          ${keyFeatures.map((feature) => `<li>${feature}</li>`).join("")}
        </ul>
      </div>
    `
          : "";

      // Иконка в зависимости от источника
      const headerIcon = aiGenerated
        ? "🤖"
        : '<span style="font-size: 48px;">📝</span>';
      const aiLabel = aiGenerated
        ? '<span style="color: var(--atomic-accent); font-size: 14px;">✨ Сгенерировано с помощью AI</span>'
        : '<span style="color: var(--atomic-warning); font-size: 14px;">⚠️ Использован шаблон (AI недоступен)</span>';

      // Создаем overlay
      const overlay = document.createElement("div");
      overlay.className = "modal-overlay modal-ai-description";

      // Создаем модальное окно
      overlay.innerHTML = `
      <div class="modal modal-large">
        <button class="modal-close" onclick="this.closest('.modal-overlay').remove()">×</button>
        <div class="modal-header">
          <span class="modal-icon">${headerIcon}</span>
          <div>
            <h2 class="modal-title">${title}</h2>
            ${aiLabel}
          </div>
        </div>
        <div class="modal-body">
          ${
            gameTitle
              ? `<h3 style="color: var(--atomic-accent); margin-bottom: 15px;">🎮 ${gameTitle}</h3>`
              : ""
          }
          
          <div class="ai-description-content">
            <p style="line-height: 1.8; white-space: pre-wrap;">${description}</p>
          </div>
          
          ${featuresHTML}
          
          <div style="margin-top: 20px; padding: 15px; background: rgba(0, 255, 255, 0.05); border-left: 3px solid var(--atomic-accent); border-radius: 4px;">
            <p style="margin: 0; color: var(--atomic-white); font-size: 14px;">
              💾 Описание автоматически сохранено в базе данных
            </p>
          </div>
        </div>
        <div class="modal-buttons">
          <button class="modal-btn modal-btn-success" data-action="ok">
            Отлично!
          </button>
        </div>
      </div>
    `;

      // Добавляем на страницу
      document.body.appendChild(overlay);

      // Обработчик кнопки
      const okBtn = overlay.querySelector('[data-action="ok"]');

      const closeModal = () => {
        overlay.classList.add("closing");
        setTimeout(() => {
          overlay.remove();
          resolve();
        }, 300);
      };

      okBtn.addEventListener("click", closeModal);

      // Закрытие по клику на overlay
      overlay.addEventListener("click", (e) => {
        if (e.target === overlay) {
          closeModal();
        }
      });

      // Закрытие по ESC
      const handleEscape = (e) => {
        if (e.key === "Escape") {
          closeModal();
          document.removeEventListener("keydown", handleEscape);
        }
      };
      document.addEventListener("keydown", handleEscape);

      console.log("✅ Модальное окно AI описания создано успешно");
    } catch (error) {
      console.error("❌ Ошибка при создании модального окна:", error);
      // В случае ошибки все равно резолвим промис, чтобы не зависнуть
      resolve();
      throw error; // Пробрасываем ошибку наверх
    }
  });
}

// Экспортируем для использования в других модулях
window.modalModule = {
  showConfirmModal,
  showOrderSuccessModal,
  showInfoModal,
  showAIDescriptionModal,
};
