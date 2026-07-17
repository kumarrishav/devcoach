/**
 * app.js — tiny hash-based router wiring views into #view-root.
 * Routes: #/home, #/sessions, #/session/:id, #/progress
 */
(function () {
  const root = document.getElementById("view-root");

  function parseRoute() {
    const hash = window.location.hash || "#/home";
    const parts = hash.replace(/^#\//, "").split("/").filter(Boolean);

    if (parts[0] === "session" && parts[1]) {
      return { name: "session-detail", id: parts[1] };
    }
    if (parts[0] === "sessions") {
      return { name: "sessions" };
    }
    if (parts[0] === "progress") {
      return { name: "progress" };
    }
    return { name: "home" };
  }

  function renderRoute() {
    const route = parseRoute();
    window.scrollTo(0, 0);
    NavComponent.closeDropdown();

    // Only the round/home page needs bottom padding reserved for the pinned composer.
    root.className = route.name === "home" ? "page page--chat" : "page";

    switch (route.name) {
      case "sessions":
        NavComponent.setActiveLink("sessions");
        SessionsView.render(root);
        break;
      case "session-detail":
        NavComponent.setActiveLink(null);
        SessionReportView.render(root, route.id);
        break;
      case "progress":
        NavComponent.setActiveLink("progress");
        ProgressView.render(root);
        break;
      default:
        NavComponent.setActiveLink(null);
        HomeView.render(root);
        break;
    }
  }

  function init() {
    NavComponent.init();
    renderRoute();
    window.addEventListener("hashchange", renderRoute);
  }

  document.addEventListener("DOMContentLoaded", init);
})();
