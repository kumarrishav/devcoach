/**
 * progress.js — real cross-session trend. No fabricated numeric benchmarks
 * (the backend doesn't produce quantified swing metrics) — instead this
 * surfaces the thing the architecture actually proves: whether each round's
 * diagnosis shows the previous round's plan was followed, i.e. whether the
 * Plan → Act → Observe → Correct loop is genuinely closing across sessions.
 */
const ProgressView = (() => {
  function pipClass(followed) {
    if (followed === true) return "progress-row__pip--improved";
    if (followed === false) return "progress-row__pip--regressed";
    return "progress-row__pip--unknown";
  }

  function statusLabel(followed) {
    if (followed === true) return "Plan followed";
    if (followed === false) return "Plan not followed";
    return "First round";
  }

  async function render(root) {
    root.innerHTML = `<h1 class="section-title">Progress</h1><div class="card"><div class="empty-state">Loading…</div></div>`;

    const sessions = await Api.listSessions("golf");
    const complete = [];
    const analysesById = {};

    await Promise.all(
      sessions.map(async (s) => {
        const a = await Api.getAnalysis(s.id).catch(() => null);
        if (a && a.status === "complete") {
          analysesById[s.id] = a;
          complete.push(s);
        }
      })
    );

    if (!complete.length) {
      root.innerHTML = `
        <h1 class="section-title">Progress</h1>
        <div class="empty-state card card--pad">
          No completed rounds yet. <a href="#/home" style="color: var(--accent); font-weight:700;">Start a round</a> to begin tracking progress.
        </div>
      `;
      return;
    }

    // Oldest first, so the loop-closing narrative reads chronologically.
    complete.sort((a, b) => new Date(a.started_at) - new Date(b.started_at));

    const totalRounds = complete.length;
    const totalDrills = complete.reduce((sum, s) => sum + ((analysesById[s.id].drills || []).length), 0);
    const followedCount = complete.filter(
      (s) => analysesById[s.id].diagnosis && analysesById[s.id].diagnosis.prior_plan_followed === true
    ).length;

    const statRowHtml = `
      <div class="stat-row">
        <div class="stat-row__item">
          <div class="stat-row__value">${totalRounds}</div>
          <div class="stat-row__label">Rounds</div>
        </div>
        <div class="stat-row__item">
          <div class="stat-row__value">${totalDrills}</div>
          <div class="stat-row__label">Drills</div>
        </div>
        <div class="stat-row__item">
          <div class="stat-row__value">${followedCount}</div>
          <div class="stat-row__label">Plans Followed</div>
        </div>
      </div>
    `;

    // Newest first for the timeline — most recent round is what you check first.
    const timelineHtml = [...complete]
      .reverse()
      .map((s) => {
        const a = analysesById[s.id];
        const followed = a.diagnosis ? a.diagnosis.prior_plan_followed : null;
        const summary = (a.diagnosis && a.diagnosis.summary) || "No summary recorded.";
        return `
          <div class="progress-row" data-session-id="${s.id}">
            <div class="progress-row__pip ${pipClass(followed)}"></div>
            <div class="progress-row__body">
              <div class="progress-row__date">${Format.relativeDate(s.started_at)} · ${statusLabel(followed)}</div>
              <div class="progress-row__summary">${Format.escapeHtml(summary)}</div>
            </div>
          </div>
        `;
      })
      .join("");

    root.innerHTML = `
      <h1 class="section-title">Progress</h1>
      ${statRowHtml}
      <h2 class="section-title">Round-by-Round Loop</h2>
      <div class="progress-timeline">${timelineHtml}</div>
      <div class="empty-state" style="padding-top: 0;">
        <a href="#/sessions" style="color: var(--accent); font-weight:700;">View full session history →</a>
      </div>
    `;

    root.querySelectorAll(".progress-row[data-session-id]").forEach((row) => {
      row.addEventListener("click", () => {
        window.location.hash = `#/session/${row.dataset.sessionId}`;
      });
    });
  }

  return { render };
})();
