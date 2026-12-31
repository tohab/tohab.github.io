// Search (the ninja-keys component). Nothing is loaded until it is needed: pointing at
// or focusing the search button fetches the component and the index
// (assets/js/search-data.json), and the button or Ctrl/Cmd+K opens it.
(function () {
  const search = document.querySelector("ninja-keys");
  if (!search) return;
  const button = document.getElementById("search-toggle");
  const { component, styles, index } = search.dataset;

  const EXTERNAL_ICON =
    ' <svg width="1.2rem" height="1.2rem" top=".5rem" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><path d="M17 13.5v6H5v-12h6m3-3h6v6m0-6-9 9" class="icon_svg-stroke" stroke="#999" stroke-width="1.5" fill="none" fill-rule="evenodd" stroke-linecap="round" stroke-linejoin="round"></path></svg>';

  const toAction = (entry, i) => ({
    id: `search-${i}`,
    title: entry.icon ? entry.title + EXTERNAL_ICON : entry.title,
    description: entry.description ?? "",
    section: entry.section,
    handler: () => {
      if (entry.theme) setThemeSetting(entry.theme);
      else if (entry.external) window.open(entry.url, "_blank");
      else if (entry.url) window.location.href = entry.url;
    },
  });

  const fetchIndex = async () => {
    const response = await fetch(index);
    if (!response.ok) throw new Error(`Search index: ${response.status}`);
    return response.json();
  };

  // Runs a task once. If it fails, the next call tries again.
  const once = (task) => {
    let result = null;
    return () =>
      (result ??= task().catch((error) => {
        result = null;
        throw error;
      }));
  };

  // Browsers can remember that a module failed to load, so a retry needs a new address.
  const module = (url) => {
    let tries = 0;
    return once(() => import(tries++ ? `${url}&retry=${tries}` : url));
  };

  let ready = false;
  const parts = [once(fetchIndex), module(component), module(styles)];

  const load = once(async () => {
    const [entries] = await Promise.all(parts.map((part) => part()));
    search.data = entries.map(toAction);
    setSearchTheme(determineComputedTheme());
    search.hidden = false;
    await search.updateComplete;
    ready = true;
  });

  const warm = () => load().catch(() => {});

  const open = async () => {
    // Close the phone menu first, so search doesn't open on top of it.
    const menu = document.querySelector('.navbar-toggler[aria-expanded="true"]');
    if (menu) menu.click();
    try {
      await load();
      if (!search.visible) search.open();
    } catch (error) {
      console.error("Search could not load.", error);
    }
  };

  if (button) {
    button.addEventListener("pointerenter", warm);
    button.addEventListener("focus", warm);
    button.addEventListener("click", (event) => {
      event.preventDefault();
      open();
    });

    // Show the shortcut on a Mac.
    const label = button.querySelector(".nav-link");
    if (label && navigator.platform.toUpperCase().includes("MAC")) label.prepend("\u2318 k ");
  }

  // Once it is ready, the component handles Ctrl/Cmd+K itself. Until then, answer it here,
  // ahead of the component's own listener.
  window.addEventListener(
    "keydown",
    (event) => {
      if (ready || !(event.ctrlKey || event.metaKey) || event.shiftKey || event.altKey) return;
      if (event.key.toLowerCase() !== "k" || event.target.closest?.("input, textarea, select, [contenteditable]")) return;
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) open();
    },
    true
  );
})();
