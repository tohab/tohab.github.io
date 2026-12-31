// Click to zoom the images in a post. The medium-zoom library is fetched only when
// the page has an image to zoom. Its address comes from _includes/scripts/misc.liquid.
(function () {
  const { library, integrity } = document.currentScript.dataset;

  document.querySelectorAll(".post article img, .post .post-content img, .post figure img").forEach((img) => {
    // Authors opt out with data-no-zoom on the image or any ancestor.
    if (!img.closest("[data-no-zoom]")) img.setAttribute("data-zoomable", "");
  });
  if (!document.querySelector("[data-zoomable]")) return;

  const script = document.createElement("script");
  script.src = library;
  script.integrity = integrity;
  script.crossOrigin = "anonymous";
  script.onload = () => {
    // Global, because theme.js updates the overlay color when the theme changes.
    window.medium_zoom = mediumZoom("[data-zoomable]", {
      background: getComputedStyle(document.documentElement).getPropertyValue("--global-bg-color") + "ee", // + 'ee' for transparency.
      margin: 24,
    });
  };
  document.head.append(script);
})();
