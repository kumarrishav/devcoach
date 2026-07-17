/**
 * state.js — minimal client-side state: which session (if any) is the
 * player's currently-active round, per game. Everything else (session
 * history, analysis, events) is fetched live from the backend, not cached
 * locally — the backend is the source of truth.
 */
const AppState = (() => {
  const ACTIVE_KEY_PREFIX = "devcoach_active_session_";

  function getActiveSessionId(gameId) {
    return localStorage.getItem(ACTIVE_KEY_PREFIX + gameId);
  }

  function setActiveSessionId(gameId, sessionId) {
    if (sessionId) {
      localStorage.setItem(ACTIVE_KEY_PREFIX + gameId, sessionId);
    } else {
      localStorage.removeItem(ACTIVE_KEY_PREFIX + gameId);
    }
  }

  function clearActiveSession(gameId) {
    localStorage.removeItem(ACTIVE_KEY_PREFIX + gameId);
  }

  return { getActiveSessionId, setActiveSessionId, clearActiveSession };
})();
