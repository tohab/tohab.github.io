// Small touches shared by every page.
(function () {
  // Tables: the theme's colors, and Bootstrap's hover rows for the ones in running text.
  const dark = determineComputedTheme() === "dark";
  document.querySelectorAll("table").forEach((table) => {
    table.classList.toggle("table-dark", dark);
    if (table.parentElement.closest('[class*="news"], [class*="card"], [class*="archive"], code')) return;
    table.dataset.toggle = "table"; // picked up by bootstrap-table where it is loaded
    table.classList.add("table-hover");
  });

  // Links to other sites open in a new tab, with safe rel attributes.
  document.querySelectorAll("a[href]").forEach((link) => {
    if (!/^\s*https?:\/\//i.test(link.getAttribute("href"))) return;
    // An address that can't be parsed has no host.
    if (!link.host || link.host === window.location.host) return;
    link.target = "_blank";
    link.relList.add("noopener", "noreferrer");
  });

  // assets/js/vanilla-back-to-top.min.js, loaded when `back_to_top` is on in _config.yml.
  if (typeof addBackToTop === "function") addBackToTop();
})();
