// Work page: open the case named in the URL (/work/#case-3), and the
// "Open all" switch. The cases are <details>, so they work without this.
(function () {
  const root = document.querySelector("[data-work]");
  if (!root) return;

  const cases = Array.from(root.querySelectorAll("details.work-case"));

  function openFromHash() {
    const target = cases.find((c) => `#${c.id}` === location.hash);
    if (!target) return;
    target.open = true;
    target.scrollIntoView();
  }
  openFromHash();
  window.addEventListener("hashchange", openFromHash);

  const all = root.querySelector("[data-open-all]");
  if (!all) return;
  const allOpen = () => cases.every((c) => c.open);
  const label = () => (all.textContent = allOpen() ? "Close all" : "Open all");
  all.hidden = false;
  all.addEventListener("click", () => {
    const open = !allOpen();
    cases.forEach((c) => (c.open = open));
  });
  cases.forEach((c) => c.addEventListener("toggle", label));
  label();
})();
