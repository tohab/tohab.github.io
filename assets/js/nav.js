// Navbar: the "etc." dropdown and closing the phone menu. Styles: _sass/_nav.scss.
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

  // Phone menu: close it with Escape or a tap on the page.
  const button = nav.querySelector(".navbar-toggler");
  const sheet = document.getElementById("navbarNav");
  const close = () => sheet.classList.contains("show") && button.click();
  document.addEventListener("pointerdown", (e) => !nav.contains(e.target) && close());
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || !sheet.classList.contains("show")) return;
    close();
    button.focus();
  });
})();
