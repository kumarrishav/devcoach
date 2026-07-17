/**
 * api.js — thin fetch client for the real AI Game Coach backend.
 * Every function returns the same shape the backend's Pydantic response
 * models define (see app/api/schemas/*.py). No mock data here — this is
 * the real integration point.
 */
const Api = (() => {
  // Override via `?api=http://host:port` in the URL, or edit the default.
  const params = new URLSearchParams(window.location.search);
  const BASE_URL = params.get("api") || "http://127.0.0.1:8123";

  async function request(path, options = {}) {
    const response = await fetch(`${BASE_URL}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!response.ok) {
      const detail = await response.text().catch(() => "");
      throw new Error(`API ${options.method || "GET"} ${path} -> ${response.status}: ${detail}`);
    }
    if (response.status === 204) return null;
    return response.json();
  }

  function listGames() {
    return request("/games");
  }

  function createSession(gameId, courseName) {
    return request("/sessions", {
      method: "POST",
      body: JSON.stringify({ game_id: gameId, course_name: courseName || null }),
    });
  }

  function nearbyCourses(lat, lon, radiusM = 8000) {
    return request(`/courses/nearby?lat=${lat}&lon=${lon}&radius_m=${radiusM}`);
  }

  function listSessions(gameId) {
    const qs = gameId ? `?game_id=${encodeURIComponent(gameId)}` : "";
    return request(`/sessions${qs}`);
  }

  function deleteSession(sessionId) {
    return request(`/sessions/${sessionId}`, { method: "DELETE" });
  }

  function getSession(sessionId) {
    return request(`/sessions/${sessionId}`);
  }

  function addEvent(sessionId, text) {
    return request(`/sessions/${sessionId}/events`, {
      method: "POST",
      body: JSON.stringify({ text }),
    });
  }

  function listEvents(sessionId) {
    return request(`/sessions/${sessionId}/events`);
  }

  function stopSession(sessionId) {
    return request(`/sessions/${sessionId}/stop`, { method: "POST" });
  }

  function getAnalysis(sessionId) {
    return request(`/sessions/${sessionId}/analysis`);
  }

  /**
   * Polls GET /analysis until status is "complete" or "failed".
   * onTick(analysis) fires on every poll so callers can show partial state.
   */
  function pollAnalysis(sessionId, { intervalMs = 2000, timeoutMs = 90000, onTick } = {}) {
    const start = Date.now();
    return new Promise((resolve, reject) => {
      async function tick() {
        let analysis;
        try {
          analysis = await getAnalysis(sessionId);
        } catch (err) {
          reject(err);
          return;
        }
        if (onTick) onTick(analysis);
        if (analysis.status === "complete" || analysis.status === "failed") {
          resolve(analysis);
          return;
        }
        if (Date.now() - start > timeoutMs) {
          reject(new Error("analysis polling timed out"));
          return;
        }
        setTimeout(tick, intervalMs);
      }
      tick();
    });
  }

  return {
    BASE_URL,
    listGames,
    createSession,
    nearbyCourses,
    listSessions,
    deleteSession,
    getSession,
    addEvent,
    listEvents,
    stopSession,
    getAnalysis,
    pollAnalysis,
  };
})();
