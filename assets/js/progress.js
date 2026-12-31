// The reading progress line under the navbar. Its position is set in _sass/_nav.scss.
(function () {
  const bar = document.getElementById("progress");
  if (!bar) return;
  const page = document.documentElement;

  const scroll = () => (bar.value = window.scrollY);
  const measure = () => {
    // <progress> needs a positive max. A page that doesn't scroll stays at 0.
    bar.max = Math.max(page.scrollHeight - window.innerHeight, 1);
    scroll();
  };

  document.addEventListener("scroll", scroll, { passive: true });
  window.addEventListener("resize", measure);
  // The page grows as images load and as sections or footnotes open.
  new ResizeObserver(measure).observe(document.body);
  measure();
})();
