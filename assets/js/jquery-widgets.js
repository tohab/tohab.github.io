// Widgets that need jQuery and Bootstrap. Loaded only on the pages that use them:
// see _includes/scripts/jquery.liquid.
const tooltips = "tooltips" in document.currentScript.dataset;

$(document).ready(function () {
  // The abstract, award and bibtex buttons of a bibliography entry: one open at a time.
  const panels = ["abstract", "award", "bibtex"];
  panels.forEach((panel) => {
    $(`a.${panel}`).click(function () {
      const entry = $(this).parent().parent();
      panels.filter((other) => other !== panel).forEach((other) => entry.find(`.${other}.hidden.open`).removeClass("open"));
      entry.find(`.${panel}.hidden`).toggleClass("open");
    });
  });

  // Sidebar table of contents
  if ($("#toc-sidebar").length) {
    // remove related publications years from the TOC
    $(".publications h2").attr("data-toc-skip", "");
    Toc.init($("#toc-sidebar"));
    $("body").scrollspy({ target: "#toc-sidebar" });
  }

  // Jupyter notebooks
  const cssLink = document.createElement("link");
  cssLink.href = "../css/jupyter.css";
  cssLink.rel = "stylesheet";
  cssLink.type = "text/css";
  const dark = determineComputedTheme() === "dark";
  $(".jupyter-notebook-iframe-container iframe").each(function () {
    $(this).contents().find("head").append(cssLink);
    if (dark) {
      $(this).on("load", function () {
        $(this).contents().find("body").attr({
          "data-jp-theme-light": "false",
          "data-jp-theme-name": "JupyterLab Dark",
        });
      });
    }
  });

  $('[data-toggle="popover"]').popover({ trigger: "hover" });
  if (tooltips) $('[data-toggle="tooltip"]').tooltip();
});
