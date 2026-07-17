/**
 * toolBadges.js — small pills proving which real tools the agent used
 * (retrieval, autonomous web search) for a given analysis.
 */
const ToolBadges = (() => {
  function render(analysis) {
    const badges = [
      { used: analysis.retrieval_used, label: "Knowledge retrieval" },
      { used: analysis.web_search_used, label: "Autonomous web search" },
    ];
    return `
      <div class="tool-badges">
        ${badges
          .map(
            (b) => `
          <span class="tool-badge ${b.used ? "tool-badge--used" : ""}">
            <span class="tool-badge__dot"></span>${b.label}${b.used ? "" : " — not needed"}
          </span>
        `
          )
          .join("")}
      </div>
    `;
  }
  return { render };
})();
