/**
 * Header Component Loader
 * Загружает header на все страницы для единообразия
 */

(function () {
  // Функция загрузки header
  async function loadHeader() {
    const headerPlaceholder = document.getElementById("header-placeholder");

    if (!headerPlaceholder) {
      console.warn("[Header] Placeholder не найден");
      return;
    }

    try {
      // Определяем путь к компоненту в зависимости от текущей страницы
      const isAdminPage = window.location.pathname.includes("/admin/");
      const headerPath = isAdminPage
        ? "../components/header.html"
        : "components/header.html";

      const response = await fetch(headerPath);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const html = await response.text();
      headerPlaceholder.innerHTML = html;

      // После загрузки header корректируем ссылки для админ-панели
      if (isAdminPage) {
        adjustLinksForAdmin();
      }

      // Устанавливаем активную страницу
      setActivePage();

      // Обновляем счетчик корзины
      updateCartCount();

      // Инициализируем обработчик кнопки поиска
      initSearchButton();

      // Инициализируем бургер-меню
      initBurgerMenu();

      console.log("[Header] Загружен успешно");
    } catch (error) {
      console.error("[Header] Ошибка загрузки:", error);
      // Показываем базовый header в случае ошибки
      headerPlaceholder.innerHTML = `
        <header class="header">
          <div class="container">
            <div class="header-logo">
              <a href="index.html">
                <h1 class="logo-text">АТОМНАЯ ЛАВКА</h1>
              </a>
            </div>
          </div>
        </header>
      `;
    }
  }

  /**
   * Корректировка ссылок для страниц админ-панели
   */
  function adjustLinksForAdmin() {
    const header = document.querySelector("#header-placeholder header");
    if (!header) return;

    // Корректируем все относительные ссылки
    const links = header.querySelectorAll('a[href]:not([href^="http"])');
    links.forEach((link) => {
      const href = link.getAttribute("href");
      // Если ссылка уже не начинается с ../, добавляем
      if (!href.startsWith("../") && !href.startsWith("admin/")) {
        if (href.startsWith("admin/")) {
          // Убираем admin/ для страниц внутри админки
          link.setAttribute("href", href.replace("admin/", ""));
        } else {
          link.setAttribute("href", "../" + href);
        }
      }
    });

    // Корректируем путь к логотипу
    const logoImg = header.querySelector(".logo-svg");
    if (logoImg) {
      const src = logoImg.getAttribute("src");
      if (!src.startsWith("../")) {
        logoImg.setAttribute("src", "../" + src);
      }
    }
  }

  /**
   * Устанавливает активный класс для текущей страницы
   */
  function setActivePage() {
    const currentPage = window.location.pathname.split("/").pop();
    const navLinks = document.querySelectorAll(".nav-link[data-page]");

    navLinks.forEach((link) => {
      const page = link.getAttribute("data-page");
      link.classList.remove("active");

      // Проверяем соответствие страницы
      if (
        (page === "index" && currentPage === "index.html") ||
        (page === "cart" && currentPage === "cart.html") ||
        (page === "search" && currentPage === "search.html") ||
        (page === "admin" && currentPage.includes("admin"))
      ) {
        link.classList.add("active");
      }
    });

    // Если не нашли активную, ставим на index (для главной)
    if (
      !document.querySelector(".nav-link.active") &&
      (currentPage === "" || currentPage === "/")
    ) {
      const indexLink = document.querySelector('.nav-link[data-page="index"]');
      if (indexLink) {
        indexLink.classList.add("active");
      }
    }
  }

  /**
   * Обновляет счетчик корзины из localStorage
   */
  function updateCartCount() {
    try {
      const cart = JSON.parse(localStorage.getItem("cart") || "[]");
      const totalItems = cart.reduce(
        (sum, item) => sum + (item.quantity || 1),
        0
      );

      const cartCountElement = document.getElementById("cart-count");
      if (cartCountElement) {
        cartCountElement.textContent = totalItems;
      }
    } catch (error) {
      console.error("[Header] Ошибка обновления счетчика корзины:", error);
    }
  }

  /**
   * Инициализация кнопки поиска
   */
  function initSearchButton() {
    const headerSearchBtn = document.getElementById("header-search-btn");

    if (headerSearchBtn) {
      // Добавляем обработчик клика
      headerSearchBtn.addEventListener("click", function (e) {
        e.preventDefault();

        // Определяем правильный путь к странице поиска
        let searchUrl = "search.html";

        // Если мы находимся в админ-панели, добавляем ../
        if (window.location.pathname.includes("/admin/")) {
          searchUrl = "../search.html";
        }

        // Переходим на страницу поиска
        window.location.href = searchUrl;
      });

      // Добавляем обработчик для клавиатуры (Enter и Space)
      headerSearchBtn.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          headerSearchBtn.click();
        }
      });

      // Делаем кнопку доступной для клавиатуры
      headerSearchBtn.setAttribute("tabindex", "0");
      headerSearchBtn.setAttribute("role", "button");
      headerSearchBtn.setAttribute("aria-label", "Перейти к поиску игр");

      console.log("[Header] Кнопка поиска инициализирована");
    } else {
      console.warn("[Header] Кнопка поиска не найдена");
    }
  }

  /**
   * Инициализация бургер-меню для мобильных устройств
   */
  function initBurgerMenu() {
    const burgerMenu = document.getElementById("burger-menu");
    const navWrapper = document.getElementById("header-nav-wrapper");
    const mobileOverlay = document.getElementById("mobile-overlay");

    if (!burgerMenu || !navWrapper || !mobileOverlay) {
      console.warn("[Header] Элементы бургер-меню не найдены");
      return;
    }

    // Функция открытия меню
    function openMenu() {
      burgerMenu.classList.add("active");
      navWrapper.classList.add("active");
      mobileOverlay.classList.add("active");
      burgerMenu.setAttribute("aria-expanded", "true");
      burgerMenu.setAttribute("aria-label", "Закрыть меню");
      document.body.style.overflow = "hidden"; // Блокируем скролл
    }

    // Функция закрытия меню
    function closeMenu() {
      burgerMenu.classList.remove("active");
      navWrapper.classList.remove("active");
      mobileOverlay.classList.remove("active");
      burgerMenu.setAttribute("aria-expanded", "false");
      burgerMenu.setAttribute("aria-label", "Открыть меню");
      document.body.style.overflow = ""; // Разблокируем скролл
    }

    // Клик по бургеру
    burgerMenu.addEventListener("click", function () {
      if (burgerMenu.classList.contains("active")) {
        closeMenu();
      } else {
        openMenu();
      }
    });

    // Клик по overlay (затемнение)
    mobileOverlay.addEventListener("click", closeMenu);

    // Клик по ссылке в меню (закрываем меню при переходе)
    const navLinks = navWrapper.querySelectorAll(".nav-link, .header-search");
    navLinks.forEach((link) => {
      link.addEventListener("click", closeMenu);
    });

    // Закрытие по ESC
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && burgerMenu.classList.contains("active")) {
        closeMenu();
      }
    });

    // Закрытие при изменении размера окна (переход на десктоп)
    let resizeTimer;
    window.addEventListener("resize", function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function () {
        if (
          window.innerWidth > 768 &&
          burgerMenu.classList.contains("active")
        ) {
          closeMenu();
        }
      }, 250);
    });

    console.log("[Header] Бургер-меню инициализировано");
  }

  /**
   * Глобальная функция обновления счетчика корзины
   * Вызывается при добавлении товаров в корзину
   */
  window.updateHeaderCartCount = function () {
    updateCartCount();
  };

  // Загружаем header при загрузке DOM
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadHeader);
  } else {
    loadHeader();
  }
})();
