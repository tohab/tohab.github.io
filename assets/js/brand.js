// Brand page: clicking a swatch copies its color code.
(function () {
  const root = document.querySelector("[data-brand]");
  if (!root) return;
  const status = root.querySelector("[data-copied]");

  root.querySelectorAll("[data-copy]").forEach((button) => {
    const code = button.querySelector("[data-code]");
    const hex = button.dataset.copy;
    let timer;

    button.addEventListener("click", async () => {
      let message = "Copied";
      try {
        await navigator.clipboard.writeText(hex);
      } catch {
        message = "Could not copy";
      }
      code.textContent = message;
      status.textContent = `${message}: ${hex}`;
      clearTimeout(timer);
      timer = setTimeout(() => {
        code.textContent = hex;
        status.textContent = "";
      }, 1400);
    });
  });
})();
