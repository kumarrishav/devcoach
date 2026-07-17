/**
 * home.js — the active round view. One dominant mic button is the primary
 * interaction: tap to start talking, tap again to stop — the note is
 * captured automatically, no separate "review and send" step. Typing is a
 * secondary fallback behind a small toggle, not co-equal chrome. Notes are
 * shown as a plain running log, not a chat thread (there's no reply per
 * note — matches the real backend: Events are pure capture, all reasoning
 * happens once in the background job triggered by POST /sessions/{id}/stop).
 */
const HomeView = (() => {
  const GAME_ID = "golf";
  let isListening = false;
  let recognition = null;
  let notes = []; // { text, created_at }
  let sessionId = null;
  let sessionStatus = null; // active | analyzing | complete | failed
  let sessionCourseName = null;
  let textFallbackOpen = false;
  // idle | locating | loading | results | error
  let courseFinderState = "idle";
  let nearbyCourseList = [];
  let courseFinderError = null;

  const escapeHtml = Format.escapeHtml;
  const formatTime = Format.time;

  function courseFinderHtml() {
    if (courseFinderState === "locating") {
      return `<p class="mic-stage__hint">Finding courses near you…</p>`;
    }
    if (courseFinderState === "loading") {
      return `<p class="mic-stage__hint">Looking up nearby courses…</p>`;
    }
    if (courseFinderState === "error") {
      return `
        <p class="mic-stage__hint" style="color: var(--negative);">${escapeHtml(courseFinderError || "Couldn't find courses.")}</p>
        <button class="text-fallback-toggle" id="retry-course-finder">Try again</button>
      `;
    }
    if (courseFinderState === "results") {
      if (!nearbyCourseList.length) {
        return `<p class="mic-stage__hint">No courses found nearby.</p>`;
      }
      return `
        <div class="course-list" id="course-list">
          ${nearbyCourseList
            .map(
              (c, i) => `
            <button type="button" class="course-list__item" data-index="${i}">${escapeHtml(c.name)}</button>
          `
            )
            .join("")}
        </div>
      `;
    }
    return `<button type="button" class="text-fallback-toggle" id="find-courses-btn">Find courses near me</button>`;
  }

  function emptyStateHtml() {
    return `
      <div class="chat-empty">
        <div class="chat-empty__orb"></div>
        <h1 class="chat-empty__title">Ready for your round?</h1>
        <p class="chat-empty__subtitle">Start a round, then tap the mic after any shot — "sliced my drive on 7," "three-putt on 12." Your coach reviews everything once you end the round.</p>
        <button class="btn btn--primary" id="start-round-btn">Start Round</button>
        <div id="course-finder-dock" style="margin-top: var(--space-4);">${courseFinderHtml()}</div>
      </div>
    `;
  }

  function topbarHtml() {
    const hasInfoRow = sessionCourseName || notes.length > 0;
    return `
      <div class="round-topbar">
        <div class="round-topbar__controls">
          ${StatusChip.render(sessionStatus)}
          <button class="btn btn--danger" id="end-round-btn" ${sessionStatus !== "active" ? "disabled" : ""}>End Round</button>
        </div>
        ${
          hasInfoRow
            ? `
          <div class="round-topbar__info">
            <span class="round-topbar__course">${sessionCourseName ? escapeHtml(sessionCourseName) : ""}</span>
            <span class="round-topbar__count">${notes.length} note${notes.length === 1 ? "" : "s"}</span>
          </div>
        `
            : ""
        }
      </div>
    `;
  }

  function micStageHtml() {
    const disabled = sessionStatus !== "active";
    return `
      <div class="mic-stage">
        <button type="button" class="mic-button" id="mic-button" aria-label="Tap to talk" ${disabled ? "disabled" : ""}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="12" rx="3" /><path d="M5 10a7 7 0 0 0 14 0" /><line x1="12" y1="19" x2="12" y2="22" /></svg>
        </button>
        <div class="mic-stage__hint" id="mic-hint">Tap to talk</div>
        <div class="mic-stage__transcript" id="mic-transcript"></div>
        <button type="button" class="text-fallback-toggle" id="text-fallback-toggle" ${disabled ? "disabled" : ""}>Type instead</button>
        <div class="text-fallback" id="text-fallback" style="display:none;">
          <input type="text" class="text-fallback-input" id="text-fallback-input" placeholder="What happened on that shot?" autocomplete="off" />
          <button type="button" class="text-fallback-send" id="text-fallback-send" aria-label="Add note" disabled>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5" /><polyline points="5 12 12 5 19 12" /></svg>
          </button>
        </div>
      </div>
    `;
  }

  function noteLogHtml() {
    if (!notes.length) return "";
    // Newest first — the most recent shot is what you're most likely checking.
    const items = [...notes].reverse();
    return `
      <div class="note-log" id="note-log">
        ${items
          .map(
            (n) => `
          <div class="card note-log__item">
            <span class="note-log__time">${formatTime(n.created_at)}</span>
            <span class="note-log__text">${escapeHtml(n.text)}</span>
          </div>
        `
          )
          .join("")}
      </div>
    `;
  }

  function renderTopbar(root) {
    const dock = root.querySelector("#topbar-dock");
    if (!dock) return;
    dock.innerHTML = topbarHtml();
    bindTopbar(root);
  }

  function renderNoteLog(root) {
    const existing = root.querySelector("#note-log");
    const html = noteLogHtml();
    if (existing) {
      existing.outerHTML = html;
    } else {
      root.querySelector("#mic-stage-dock").insertAdjacentHTML("afterend", html);
    }
  }

  function renderEmptyState(root) {
    root.innerHTML = emptyStateHtml();
    bindEmptyState(root);
  }

  function bindEmptyState(root) {
    root.querySelector("#start-round-btn").addEventListener("click", () => startRound(root));

    const findBtn = root.querySelector("#find-courses-btn");
    if (findBtn) findBtn.addEventListener("click", () => runCourseFinder(root));

    const retryBtn = root.querySelector("#retry-course-finder");
    if (retryBtn) retryBtn.addEventListener("click", () => runCourseFinder(root));

    root.querySelectorAll(".course-list__item").forEach((btn) => {
      btn.addEventListener("click", () => {
        const course = nearbyCourseList[Number(btn.dataset.index)];
        startRound(root, course.name);
      });
    });
  }

  function renderCourseFinderDock(root) {
    const dock = root.querySelector("#course-finder-dock");
    if (!dock) return;
    dock.innerHTML = courseFinderHtml();
    bindEmptyState(root);
  }

  function runCourseFinder(root) {
    courseFinderState = "locating";
    courseFinderError = null;
    renderCourseFinderDock(root);

    if (!navigator.geolocation) {
      courseFinderState = "error";
      courseFinderError = "Location isn't available in this browser.";
      renderCourseFinderDock(root);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        courseFinderState = "loading";
        renderCourseFinderDock(root);
        try {
          nearbyCourseList = await Api.nearbyCourses(
            position.coords.latitude,
            position.coords.longitude
          );
          courseFinderState = "results";
        } catch (err) {
          courseFinderState = "error";
          courseFinderError = "Course lookup failed — you can still start without one.";
        }
        renderCourseFinderDock(root);
      },
      () => {
        courseFinderState = "error";
        courseFinderError = "Location permission denied — you can still start without a course.";
        renderCourseFinderDock(root);
      },
      { timeout: 10000 }
    );
  }

  async function render(root) {
    sessionId = AppState.getActiveSessionId(GAME_ID);

    if (!sessionId) {
      courseFinderState = "idle";
      nearbyCourseList = [];
      renderEmptyState(root);
      return;
    }

    // Resume an in-progress or just-stopped round after a page reload.
    let session;
    try {
      session = await Api.getSession(sessionId);
    } catch (err) {
      AppState.clearActiveSession(GAME_ID);
      return render(root);
    }
    sessionStatus = session.status;
    sessionCourseName = session.course_name;

    try {
      notes = await Api.listEvents(sessionId);
    } catch (err) {
      notes = [];
    }

    root.innerHTML = `
      <div id="topbar-dock">${topbarHtml()}</div>
      <div id="mic-stage-dock">${micStageHtml()}</div>
      ${noteLogHtml()}
      <div id="result-dock"></div>
    `;
    bindTopbar(root);
    bindMicStage(root);

    if (sessionStatus === "analyzing" || sessionStatus === "stopping") {
      showTraceLoaderAndPoll(root);
    } else if (sessionStatus === "complete" || sessionStatus === "failed") {
      // Round already finished (e.g. reloaded after analysis completed) —
      // fetch the result directly instead of re-polling.
      const analysis = await Api.getAnalysis(sessionId).catch(() => null);
      if (analysis) showResultCard(root, analysis);
      AppState.clearActiveSession(GAME_ID);
    }
  }

  async function startRound(root, courseName) {
    const session = await Api.createSession(GAME_ID, courseName);
    sessionId = session.id;
    sessionStatus = session.status;
    sessionCourseName = session.course_name;
    notes = [];
    AppState.setActiveSessionId(GAME_ID, sessionId);
    render(root);
  }

  function bindTopbar(root) {
    const endBtn = root.querySelector("#end-round-btn");
    if (!endBtn) return;
    endBtn.addEventListener("click", () => endRound(root));
  }

  function bindMicStage(root) {
    const micBtn = root.querySelector("#mic-button");
    const toggleBtn = root.querySelector("#text-fallback-toggle");
    if (micBtn) micBtn.addEventListener("click", () => toggleListening(root));
    if (toggleBtn) toggleBtn.addEventListener("click", () => toggleTextFallback(root));
    bindTextFallback(root);
  }

  function toggleTextFallback(root) {
    textFallbackOpen = !textFallbackOpen;
    const panel = root.querySelector("#text-fallback");
    const toggle = root.querySelector("#text-fallback-toggle");
    if (!panel) return;
    panel.style.display = textFallbackOpen ? "flex" : "none";
    toggle.textContent = textFallbackOpen ? "Hide" : "Type instead";
    if (textFallbackOpen) root.querySelector("#text-fallback-input").focus();
  }

  function bindTextFallback(root) {
    const input = root.querySelector("#text-fallback-input");
    const sendBtn = root.querySelector("#text-fallback-send");
    if (!input || !sendBtn) return;

    input.addEventListener("input", () => {
      sendBtn.disabled = input.value.trim().length === 0;
    });
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !sendBtn.disabled) {
        e.preventDefault();
        submitTypedNote(root);
      }
    });
    sendBtn.addEventListener("click", () => submitTypedNote(root));
  }

  async function submitTypedNote(root) {
    const input = root.querySelector("#text-fallback-input");
    const text = input.value.trim();
    if (!text) return;
    input.value = "";
    root.querySelector("#text-fallback-send").disabled = true;
    await captureNote(root, text);
    input.focus();
  }

  async function captureNote(root, text) {
    const event = await Api.addEvent(sessionId, text);
    notes.push(event);
    renderNoteLog(root);
    renderTopbar(root);
  }

  function setMicUi(root, listening, hintText) {
    const micBtn = root.querySelector("#mic-button");
    const hint = root.querySelector("#mic-hint");
    if (!micBtn || !hint) return;
    micBtn.classList.toggle("is-listening", listening);
    hint.classList.toggle("is-listening", listening);
    hint.textContent = hintText;
  }

  function toggleListening(root) {
    const SpeechRecognitionApi = window.SpeechRecognition || window.webkitSpeechRecognition;
    const transcriptEl = root.querySelector("#mic-transcript");

    if (isListening) {
      // Stop is user-driven; onend below handles the actual capture.
      if (recognition) recognition.stop();
      return;
    }

    if (!SpeechRecognitionApi) {
      setMicUi(root, false, "Voice isn't supported in this browser — type instead");
      return;
    }

    isListening = true;
    setMicUi(root, true, "Listening — tap to stop");
    if (transcriptEl) transcriptEl.textContent = "";

    recognition = new SpeechRecognitionApi();
    recognition.continuous = true;
    recognition.interimResults = true;

    let finalTranscript = "";
    recognition.onresult = (event) => {
      // event.results is cumulative from recognition.start() — it always
      // contains every result so far, not just new ones. Rebuild `final`
      // fresh from the full list each time and *replace* finalTranscript
      // (don't +=), otherwise already-finalized chunks get re-appended on
      // every subsequent result and the transcript balloons with repeats.
      let final = "";
      let interim = "";
      for (let i = 0; i < event.results.length; i++) {
        const chunk = event.results[i][0].transcript;
        if (event.results[i].isFinal) final += chunk;
        else interim += chunk;
      }
      finalTranscript = final;
      if (transcriptEl) transcriptEl.textContent = finalTranscript + interim;
    };

    recognition.onerror = () => {
      isListening = false;
      setMicUi(root, false, "Tap to talk");
    };

    recognition.onend = async () => {
      isListening = false;
      setMicUi(root, false, "Tap to talk");
      const text = (finalTranscript || (transcriptEl ? transcriptEl.textContent : "")).trim();
      if (transcriptEl) transcriptEl.textContent = "";
      if (text) {
        await captureNote(root, text);
      }
    };

    recognition.start();
  }

  async function endRound(root) {
    if (isListening && recognition) recognition.stop();
    sessionStatus = "analyzing";
    renderTopbar(root);
    const micStage = root.querySelector("#mic-stage-dock");
    if (micStage) micStage.innerHTML = "";
    await Api.stopSession(sessionId);
    showTraceLoaderAndPoll(root);
  }

  function showTraceLoaderAndPoll(root) {
    const resultDock = root.querySelector("#result-dock") || root;
    const steps = AgentTrace.loaderSteps();
    resultDock.innerHTML = `<div class="result-stage" id="pending-trace"><div class="card">${AgentTrace.renderLoader(steps)}</div></div>`;
    const traceContainer = resultDock.querySelector("#pending-trace .trace-loader");

    // Cosmetic step-by-step reveal while the real poll runs underneath —
    // not tied to actual backend progress (the API doesn't expose per-stage
    // status), so it settles on "Act" until the real result comes back.
    let step = 0;
    const revealInterval = setInterval(() => {
      if (step > 0) AgentTrace.animateStep(traceContainer, step - 1, true);
      if (step < steps.length - 1) AgentTrace.animateStep(traceContainer, step, false);
      step += 1;
      if (step >= steps.length) clearInterval(revealInterval);
    }, 1500);

    Api.pollAnalysis(sessionId)
      .then((analysis) => {
        clearInterval(revealInterval);
        sessionStatus = analysis.status;
        renderTopbar(root);
        showResultCard(root, analysis);
        AppState.clearActiveSession(GAME_ID);
      })
      .catch(() => {
        clearInterval(revealInterval);
        resultDock.innerHTML = `<div class="result-stage"><div class="card card--pad empty-state">Analysis is taking longer than expected — check the Sessions page shortly.</div></div>`;
        AppState.clearActiveSession(GAME_ID);
      });
  }

  function showResultCard(root, analysis) {
    const resultDock = root.querySelector("#result-dock") || root;

    if (analysis.status === "failed") {
      resultDock.innerHTML = `<div class="result-stage"><div class="card card--pad empty-state">Analysis failed: ${escapeHtml(analysis.error_message || "unknown error")}</div></div>`;
      return;
    }

    const summary = (analysis.diagnosis && analysis.diagnosis.summary) || "Round analyzed.";
    resultDock.innerHTML = `
      <div class="result-stage">
        <div class="card card--pad chat-response">
          <div class="chat-response__header">${StatusChip.render("complete")}</div>
          ${ToolBadges.render(analysis)}
          <p class="chat-response__summary">${escapeHtml(summary)}</p>
          <a href="#/session/${analysis.session_id}" class="chat-response__link">View full coaching report →</a>
        </div>
      </div>
    `;
  }

  return { render };
})();
