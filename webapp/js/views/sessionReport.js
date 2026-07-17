/**
 * sessionReport.js — the coach report for one round: diagnosis, good/bad
 * moments, drills, tool-use proof, lesson links, and two collapsed
 * secondary sections (raw notes, agent reasoning) so the primary content
 * doesn't get buried in scroll on a phone. All data comes straight from
 * the backend's AnalysisResponse.
 */
const SessionReportView = (() => {
  function momentsHtml(analysis) {
    const good = analysis.good_moments || [];
    const bad = analysis.bad_moments || [];

    function list(items, kind) {
      if (!items.length) return `<div class="empty-state">None recorded.</div>`;
      return `
        <ul class="moment-list">
          ${items
            .map(
              (text) => `
            <li class="moment-item moment-item--${kind}">
              <span class="moment-item__icon">${kind === "good" ? "✓" : "!"}</span>
              <span>${Format.escapeHtml(text)}</span>
            </li>
          `
            )
            .join("")}
        </ul>
      `;
    }

    return `
      <div class="moment-grid">
        <div class="card card--pad">
          <div class="mini-trend__label">Good Moments</div>
          ${list(good, "good")}
        </div>
        <div class="card card--pad">
          <div class="mini-trend__label">Areas To Work On</div>
          ${list(bad, "bad")}
        </div>
      </div>
    `;
  }

  function drillsHtml(analysis) {
    const drills = analysis.drills || [];
    if (!drills.length) return `<div class="empty-state">No drills recorded for this session.</div>`;
    return drills
      .map(
        (d) => `
      <div class="card drill-card">
        <div class="drill-card__title">${Format.escapeHtml(d.title)}</div>
        <div class="drill-card__desc">${Format.escapeHtml(d.description)}</div>
      </div>
    `
      )
      .join("");
  }

  function focusAreasHtml(analysis) {
    const areas = analysis.focus_areas || [];
    if (!areas.length) return "";
    return `<div style="margin-bottom: var(--space-4);">${areas.map((a) => `<span class="focus-tag">${Format.escapeHtml(a)}</span>`).join("")}</div>`;
  }

  function youtubeSearchUrl(query) {
    return `https://www.youtube.com/results?search_query=${encodeURIComponent(`golf ${query} lesson`)}`;
  }

  function lessonLinksHtml(analysis) {
    const areas = analysis.focus_areas || [];
    if (!areas.length) return `<div class="empty-state">No focus areas recorded to find lessons for.</div>`;
    return `
      <div class="card card--pad">
        ${areas
          .map(
            (a) => `
          <a href="${youtubeSearchUrl(a)}" target="_blank" rel="noopener" class="lesson-link">
            ▶ Find lessons for "${Format.escapeHtml(a)}" on YouTube
          </a>
        `
          )
          .join("")}
      </div>
    `;
  }

  function notesHtml(events) {
    if (!events.length) return `<div class="empty-state">No notes captured this round.</div>`;
    return `
      <div class="card card--pad">
        ${events
          .map(
            (e) => `
          <div class="note-row">
            <span class="note-row__time">${Format.time(e.created_at)}</span>
            <span>${Format.escapeHtml(e.text)}</span>
          </div>
        `
          )
          .join("")}
      </div>
    `;
  }

  function collapsibleSection(id, label, innerHtml) {
    return `
      <button class="reasoning-toggle" data-toggle="${id}">
        <span>${label}</span>
        <span class="reasoning-toggle__chevron">▾</span>
      </button>
      <div class="reasoning-panel" data-panel="${id}">
        <div class="reasoning-panel__inner">${innerHtml}</div>
      </div>
    `;
  }

  async function render(root, sessionId) {
    root.innerHTML = `<div class="empty-state card card--pad">Loading…</div>`;

    let session, analysis, events;
    try {
      [session, analysis, events] = await Promise.all([
        Api.getSession(sessionId),
        Api.getAnalysis(sessionId),
        Api.listEvents(sessionId),
      ]);
    } catch (err) {
      root.innerHTML = `
        <div class="empty-state card card--pad">
          Session not found. <a href="#/home" style="color: var(--accent); font-weight:700;">Go back home</a>
        </div>
      `;
      return;
    }

    const date = new Date(session.started_at).toLocaleDateString(undefined, {
      weekday: "long",
      month: "short",
      day: "numeric",
      year: "numeric",
    });

    if (analysis.status !== "complete") {
      root.innerHTML = `
        <div class="report-header">
          <div>
            <div class="report-header__date">${date}${session.course_name ? ` · ${Format.escapeHtml(session.course_name)}` : ""}</div>
            <h1 class="report-header__title">Coaching Report</h1>
            ${StatusChip.render(analysis.status)}
          </div>
        </div>
        ${notesHtml(events)}
      `;
      return;
    }

    root.innerHTML = `
      <div class="report-header">
        <div>
          <div class="report-header__date">${date}${session.course_name ? ` · ${Format.escapeHtml(session.course_name)}` : ""}</div>
          <h1 class="report-header__title">Coaching Report</h1>
          ${StatusChip.render(analysis.status)}
        </div>
      </div>

      ${ToolBadges.render(analysis)}

      <div class="card card--pad" style="margin-bottom: var(--space-5);">
        <p style="margin:0; font-size:14px; line-height:1.6;">${Format.escapeHtml((analysis.diagnosis && analysis.diagnosis.summary) || "No diagnosis recorded.")}</p>
      </div>

      ${momentsHtml(analysis)}

      <h2 class="section-title">Next Focus Areas</h2>
      ${focusAreasHtml(analysis)}

      <h2 class="section-title">Drills</h2>
      <div style="margin-bottom: var(--space-5);">${drillsHtml(analysis)}</div>

      <h2 class="section-title">Recommended Lessons</h2>
      <div style="margin-bottom: var(--space-5);">${lessonLinksHtml(analysis)}</div>

      ${collapsibleSection("notes", `Notes captured this round (${events.length})`, notesHtml(events))}
      ${collapsibleSection("reasoning", "How the agent got here (plan → act → observe → correct)", AgentTrace.renderTimeline(analysis))}
    `;

    root.querySelectorAll("[data-toggle]").forEach((toggle) => {
      const panel = root.querySelector(`[data-panel="${toggle.dataset.toggle}"]`);
      toggle.addEventListener("click", () => {
        const isOpen = panel.classList.toggle("is-open");
        toggle.classList.toggle("is-open", isOpen);
      });
    });
  }

  return { render };
})();
