/**
 * nav.js — persistent top nav: sport switcher (fetched from the real
 * GET /games endpoint, reflecting the backend's GameProfile registry) and
 * the right-side dropdown menu (Sessions / Progress).
 */
const NavComponent = (() => {
  async function renderSports() {
    const root = document.getElementById("nav-sports");
    let games = [];
    try {
      games = await Api.listGames();
    } catch (err) {
      // Backend unreachable.
    }

    const activeChips = games
      .map((g) => `<span class="sport-chip is-active" title="Active game">${g.name}</span>`)
      .join("");
    // Plain text, not fake-clickable-looking disabled chips — those implied
    // interactivity that wasn't there.
    root.innerHTML = activeChips + `<span class="sports-soon">More sports soon</span>`;
  }

  function setActiveLink(routeName) {
    const menuBtn = document.getElementById("nav-menu-btn");
    let anyActive = false;
    document.querySelectorAll(".nav-dropdown__item").forEach((el) => {
      const isActive = el.dataset.route === routeName;
      el.classList.toggle("is-active", isActive);
      if (isActive) anyActive = true;
    });
    menuBtn.classList.toggle("is-active", anyActive);
  }

  function closeDropdown() {
    document.getElementById("nav-dropdown").classList.remove("is-open");
    document.getElementById("nav-menu-btn").setAttribute("aria-expanded", "false");
  }

  function initDropdown() {
    const menuBtn = document.getElementById("nav-menu-btn");
    const dropdown = document.getElementById("nav-dropdown");

    menuBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const isOpen = dropdown.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", String(isOpen));
    });

    dropdown.querySelectorAll(".nav-dropdown__item").forEach((link) => {
      link.addEventListener("click", closeDropdown);
    });

    document.addEventListener("click", (e) => {
      if (!dropdown.contains(e.target) && e.target !== menuBtn) {
        closeDropdown();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeDropdown();
    });
  }

  function init() {
    renderSports();
    initDropdown();
  }

  return { init, setActiveLink, closeDropdown };
})();
