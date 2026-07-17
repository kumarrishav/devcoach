/**
 * agentTrace.js — two renderings of the real Plan/Act/Observe/Correct data
 * that came back from the backend's LangGraph run:
 *   1. renderLoader + animate: a step-by-step reveal while polling analysis
 *   2. renderTimeline: a static vertical timeline for the report's
 *      expandable "Agent Reasoning" panel, built from the real AnalysisResponse
 */
const AgentTrace = (() => {
  const STAGE_ICON = { plan: "P", act: "A", observe: "O", correct: "C" };

  // Generic loader steps shown while polling — real detail per step is
  // filled in once the analysis completes (see buildTimelineSteps).
  function loaderSteps() {
    return [
      { stage: "plan", label: "Diagnosing the round", detail: "Reading your notes and prior coaching plan." },
      { stage: "act", label: "Grounding the diagnosis", detail: "Retrieving coaching knowledge, deciding if a live web search is needed." },
      { stage: "observe", label: "Comparing to your plan", detail: "Checking this round against what was prescribed last time." },
      { stage: "correct", label: "Updating your plan", detail: "Writing focus areas and drills for next time." },
    ];
  }

  function renderLoader(steps) {
    const items = steps
      .map(
        (step, i) => `
        <div class="trace-step" data-index="${i}">
          <div class="trace-step__icon">${STAGE_ICON[step.stage] || "•"}</div>
          <div>
            <div class="trace-step__stage">${step.stage}</div>
            <div class="trace-step__label">${step.label}</div>
            <div class="trace-step__detail">${step.detail}</div>
          </div>
        </div>
      `
      )
      .join("");
    return `<div class="trace-loader">${items}</div>`;
  }

  function animateStep(containerEl, index, isDone) {
    const stepEls = containerEl.querySelectorAll(".trace-step");
    if (!stepEls[index]) return;
    if (isDone) {
      stepEls[index].classList.add("is-done");
      stepEls[index].classList.remove("is-active");
    } else {
      stepEls[index].classList.add("is-active");
    }
  }

  /**
   * Builds the real timeline from an AnalysisResponse — no fabricated
   * content, every detail line is either backend output or a plain
   * description of what actually happened (e.g. "no web search needed").
   */
  function buildTimelineSteps(analysis) {
    const diagnosis = analysis.diagnosis || {};
    const toolCalls = diagnosis.tool_calls || [];

    const actDetailParts = [];
    actDetailParts.push(
      analysis.retrieval_used
        ? "Retrieved grounding knowledge from the coaching knowledge base."
        : "Skipped knowledge retrieval."
    );
    actDetailParts.push(
      analysis.web_search_used
        ? "Decided a live web search was needed and called it autonomously."
        : "Judged retrieved knowledge sufficient — no web search needed."
    );
    toolCalls.forEach((tc) => {
      actDetailParts.push(`Called tool "${tc.name}".`);
    });

    return [
      {
        stage: "plan",
        label: "Diagnosing the round",
        detail: diagnosis.summary || "No diagnosis summary recorded.",
      },
      {
        stage: "act",
        label: "Grounding the diagnosis",
        detail: actDetailParts.join(" "),
      },
      {
        stage: "observe",
        label: "Comparing to your plan",
        detail: analysis.progress_vs_prior_plan || "No prior plan existed to compare against yet.",
      },
      {
        stage: "correct",
        label: "Updating your coaching plan",
        detail:
          analysis.focus_areas && analysis.focus_areas.length
            ? `New focus areas: ${analysis.focus_areas.join(", ")}.`
            : "No new focus areas recorded.",
      },
    ];
  }

  function renderTimeline(analysis) {
    const steps = buildTimelineSteps(analysis);
    const items = steps
      .map(
        (step) => `
        <div class="reasoning-item">
          <div class="reasoning-item__stage">${step.stage}</div>
          <div class="reasoning-item__label">${step.label}</div>
          <div class="reasoning-item__detail">${step.detail}</div>
        </div>
      `
      )
      .join("");
    return `<div class="reasoning-timeline">${items}</div>`;
  }

  return { loaderSteps, renderLoader, animateStep, buildTimelineSteps, renderTimeline };
})();
