/**
 * format.js — small shared text/date helpers used across views.
 */
const Format = (() => {
  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str == null ? "" : str;
    return div.innerHTML;
  }

  function time(iso) {
    return new Date(iso).toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" });
  }

  /** "Today", "Yesterday", "3 days ago", else a short date — reads faster on a phone than a full date on every row. */
  function relativeDate(iso) {
    const date = new Date(iso);
    const now = new Date();
    const startOfDay = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate());
    const diffDays = Math.round((startOfDay(now) - startOfDay(date)) / 86400000);

    if (diffDays === 0) return `Today, ${time(iso)}`;
    if (diffDays === 1) return `Yesterday, ${time(iso)}`;
    if (diffDays > 1 && diffDays < 7) return `${diffDays} days ago`;
    return date.toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
  }

  return { escapeHtml, time, relativeDate };
})();
