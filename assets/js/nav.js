// Navbar: the "etc." dropdown and the phone menu. Styles: _sass/_nav.scss.
//
// "etc." is a plain link to /etc/. With a mouse its menu opens on hover, and with
// the keyboard on focus. On a touch screen wide enough to have a dropdown, the
// first tap opens the menu and the second follows the link.
(function () {
  const nav = document.getElementById("navbar");
  if (!nav) return;
  const wide = window.matchMedia("(min-width: 768px)");

  nav.querySelectorAll(".nav-item.dropdown").forEach((item) => {
    const toggle = item.querySelector(".dropdown-toggle");
    const menu = item.querySelector(".dropdown-menu");
    let closing;
    let touch = false;

    const isOpen = () => menu.classList.contains("show");
    const set = (open) => {
      clearTimeout(closing);
      item.classList.toggle("show", open);
      menu.classList.toggle("show", open);
      toggle.setAttribute("aria-expanded", String(open));
    };

    item.addEventListener("pointerenter", (e) => e.pointerType === "mouse" && set(true));
    item.addEventListener("pointerleave", (e) => {
      // A moment's grace, so a wobbly path to the menu doesn't close it.
      if (e.pointerType === "mouse") closing = setTimeout(() => set(false), 180);
    });
    item.addEventListener("focusin", (e) => e.target.matches(":focus-visible") && set(true));
    item.addEventListener("focusout", (e) => !item.contains(e.relatedTarget) && set(false));

    toggle.addEventListener("pointerdown", (e) => (touch = e.pointerType !== "mouse"));
    toggle.addEventListener("click", (e) => {
      if (touch && wide.matches && !isOpen()) {
        e.preventDefault();
        set(true);
      }
      touch = false;
    });

    document.addEventListener("pointerdown", (e) => !item.contains(e.target) && isOpen() && set(false));
    document.addEventListener("keydown", (e) => e.key === "Escape" && isOpen() && set(false));
  });

  // Phone menu: slides open and shut, using Bootstrap's classes (.collapse, .collapsing,
  // .show). Escape or a tap on the page closes it.
  const button = nav.querySelector(".navbar-toggler");
  const sheet = document.getElementById("navbarNav");
  if (!button || !sheet) return;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  let open = false;
  let settling;

  // At rest: either fully open or fully closed.
  const settle = () => {
    clearTimeout(settling);
    sheet.classList.remove("collapsing");
    sheet.classList.add("collapse");
    sheet.classList.toggle("show", open);
    sheet.style.height = "";
  };

  const setMenu = (next, animate = true) => {
    if (next === open) return;
    // Starts from the current height, so a second tap mid-slide turns it around.
    const from = sheet.getBoundingClientRect().height;
    open = next;
    button.classList.toggle("collapsed", !open);
    button.setAttribute("aria-expanded", String(open));
    if (!animate || still.matches) return settle();

    clearTimeout(settling);
    sheet.style.height = `${from}px`;
    sheet.classList.remove("collapse", "show");
    sheet.classList.add("collapsing");
    void sheet.offsetHeight; // apply the starting height before changing it
    sheet.style.height = open ? `${sheet.scrollHeight}px` : "0px";
    settling = setTimeout(settle, 500); // in case transitionend never comes
  };

  sheet.addEventListener("transitionend", (e) => e.target === sheet && e.propertyName === "height" && settle());
  button.addEventListener("click", () => setMenu(!open));
  document.addEventListener("pointerdown", (e) => !nav.contains(e.target) && setMenu(false));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || !open) return;
    setMenu(false);
    button.focus();
  });
  wide.addEventListener("change", () => setMenu(false, false));
})();
