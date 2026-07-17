/**
 * statusChip.js — small pill for session/analysis lifecycle status.
 */
const StatusChip = (() => {
  const LABEL = {
    active: "Round in progress",
    stopping: "Stopping",
    analyzing: "Analyzing",
    pending: "Analyzing",
    complete: "Complete",
    failed: "Failed",
  };

  function render(status) {
    const label = LABEL[status] || status;
    return `
      <span class="status-chip status-chip--${status === "pending" ? "analyzing" : status}">
        <span class="status-chip__dot"></span>${label}
      </span>
    `;
  }

  return { render };
})();
