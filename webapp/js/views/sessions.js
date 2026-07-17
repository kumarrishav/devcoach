/**
 * sessions.js — past rounds as individual cards, most recent first. Fetches
 * real session + analysis data from the backend (no local cache/mock).
 */
const SessionsView = (() => {
  function cardHtml(session, analysis) {
    const summary =
      analysis && analysis.status === "complete" && analysis.diagnosis
        ? analysis.diagnosis.summary
        : null;

    return `
      <div class="session-card" data-session-id="${session.id}">
        <div class="session-card__row" data-open-session>
          <div class="session-card__main">
            <div class="session-card__title">${Format.escapeHtml(session.course_name || "Golf Round")}</div>
            <div class="session-card__date">${Format.relativeDate(session.started_at)}</div>
            ${summary ? `<div class="session-card__summary">${Format.escapeHtml(summary)}</div>` : ""}
          </div>
          <div class="session-card__side">
            ${StatusChip.render(session.status)}
          </div>
        </div>
        <button type="button" class="icon-btn session-card__delete" data-delete-session aria-label="Delete round">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6" /><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" /><path d="M10 11v6" /><path d="M14 11v6" /><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2" /></svg>
        </button>
        <div class="session-card__confirm" data-confirm-dock style="display:none;"></div>
      </div>
    `;
  }

  function confirmHtml() {
    return `
      <span>Delete this round? This can't be undone.</span>
      <button type="button" class="btn btn--danger" data-confirm-yes>Delete</button>
      <button type="button" class="btn btn--ghost" data-confirm-no>Cancel</button>
    `;
  }

  async function render(root) {
    root.innerHTML = `<h1 class="section-title">Sessions</h1><div class="card"><div class="empty-state">Loading…</div></div>`;

    const sessions = await Api.listSessions("golf");
    if (!sessions.length) {
      root.innerHTML = `
        <h1 class="section-title">Sessions</h1>
        <div class="card">
          <div class="empty-state">No rounds yet. <a href="#/home" style="color: var(--accent); font-weight:700;">Start a round</a> to get going.</div>
        </div>
      `;
      return;
    }

    const analyses = await Promise.all(
      sessions.map((s) => Api.getAnalysis(s.id).catch(() => null))
    );

    root.innerHTML = `
      <h1 class="section-title">Sessions</h1>
      <div class="session-card-list">${sessions.map((s, i) => cardHtml(s, analyses[i])).join("")}</div>
    `;

    bindCards(root);
  }

  function bindCards(root) {
    root.querySelectorAll(".session-card[data-session-id]").forEach((card) => {
      const sessionId = card.dataset.sessionId;

      card.querySelector("[data-open-session]").addEventListener("click", () => {
        window.location.hash = `#/session/${sessionId}`;
      });

      const deleteBtn = card.querySelector("[data-delete-session]");
      const confirmDock = card.querySelector("[data-confirm-dock]");

      deleteBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        deleteBtn.style.display = "none";
        confirmDock.style.display = "flex";
        confirmDock.innerHTML = confirmHtml();

        confirmDock.querySelector("[data-confirm-no]").addEventListener("click", (ev) => {
          ev.stopPropagation();
          confirmDock.style.display = "none";
          deleteBtn.style.display = "";
        });

        confirmDock.querySelector("[data-confirm-yes]").addEventListener("click", async (ev) => {
          ev.stopPropagation();
          await Api.deleteSession(sessionId);
          card.remove();
        });
      });
    });
  }

  return { render };
})();
