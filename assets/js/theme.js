// Has to be in the head tag, otherwise a flicker effect will occur.

// Toggle between explicit light and dark theme settings.
const toggleThemeSetting = () => {
  const themeSetting = determineThemeSetting();
  if (themeSetting === "dark") {
    setThemeSetting("light");
  } else {
    setThemeSetting("dark");
  }
};

// Change the theme setting and apply the theme.
const setThemeSetting = (themeSetting, persist = true) => {
  if (persist) {
    localStorage.setItem("theme", themeSetting);
  }

  document.documentElement.setAttribute("data-theme-setting", themeSetting);

  applyTheme(themeSetting);
};

// Apply the computed dark or light theme to the website.
const applyTheme = (themeSetting) => {
  let theme = themeSetting;
  if (theme !== "dark" && theme !== "light") {
    theme = determineThemeSetting();
  }

  transTheme();
  setHighlight(theme);
  setGiscusTheme(theme);
  setSearchTheme(theme);

  // if mermaid is not defined, do nothing
  if (typeof mermaid !== "undefined") {
    setMermaidTheme(theme);
  }

  // if diff2html is not defined, do nothing
  if (typeof Diff2HtmlUI !== "undefined") {
    setDiff2htmlTheme(theme);
  }

  // if echarts is not defined, do nothing
  if (typeof echarts !== "undefined") {
    setEchartsTheme(theme);
  }

  // if vegaEmbed is not defined, do nothing
  if (typeof vegaEmbed !== "undefined") {
    setVegaLiteTheme(theme);
  }

  document.documentElement.setAttribute("data-theme", theme);

  // Add class to tables.
  const tables = document.getElementsByTagName("table");
  for (let i = 0; i < tables.length; i++) {
    if (theme === "dark") {
      tables[i].classList.add("table-dark");
    } else {
      tables[i].classList.remove("table-dark");
    }
  }

  // Set jupyter notebooks themes.
  const jupyterNotebooks = document.getElementsByClassName("jupyter-notebook-iframe-container");
  for (let i = 0; i < jupyterNotebooks.length; i++) {
    const bodyElement = jupyterNotebooks[i].getElementsByTagName("iframe")[0].contentWindow.document.body;
    if (theme === "dark") {
      bodyElement.setAttribute("data-jp-theme-light", "false");
      bodyElement.setAttribute("data-jp-theme-name", "JupyterLab Dark");
    } else {
      bodyElement.setAttribute("data-jp-theme-light", "true");
      bodyElement.setAttribute("data-jp-theme-name", "JupyterLab Light");
    }
  }

  // Updates the background of medium-zoom overlay.
  if (typeof medium_zoom !== "undefined") {
    medium_zoom.update({
      background: getComputedStyle(document.documentElement).getPropertyValue("--global-bg-color") + "ee", // + 'ee' for trasparency.
    });
  }
};

const setHighlight = (theme) => {
  if (theme === "dark") {
    document.getElementById("highlight_theme_light").media = "none";
    document.getElementById("highlight_theme_dark").media = "";
  } else {
    document.getElementById("highlight_theme_dark").media = "none";
    document.getElementById("highlight_theme_light").media = "";
  }
};

const setGiscusTheme = (theme) => {
  function sendMessage(message) {
    const iframe = document.querySelector("iframe.giscus-frame");
    if (!iframe) return;
    iframe.contentWindow.postMessage({ giscus: message }, "https://giscus.app");
  }

  sendMessage({
    setConfig: {
      theme: theme,
    },
  });
};

const addMermaidZoom = (records, observer) => {
  const svgs = d3.selectAll(".mermaid svg");
  svgs.each(function () {
    const svg = d3.select(this);
    svg.html("<g>" + svg.html() + "</g>");
    const inner = svg.select("g");
    const zoom = d3.zoom().on("zoom", function (event) {
      inner.attr("transform", event.transform);
    });
    svg.call(zoom);
  });
  observer.disconnect();
};

const setMermaidTheme = (theme) => {
  if (theme === "light") {
    // light theme name in mermaid is 'default'
    // https://mermaid.js.org/config/theming.html#available-themes
    theme = "default";
  }

  /* Re-render the SVG, based on https://github.com/cotes2020/jekyll-theme-chirpy/blob/master/_includes/mermaid.html */
  document.querySelectorAll(".mermaid").forEach((elem) => {
    // Get the code block content from previous element, since it is the mermaid code itself as defined in Markdown, but it is hidden
    const svgCode = elem.previousSibling.childNodes[0].innerHTML;
    elem.removeAttribute("data-processed");
    elem.innerHTML = svgCode;
  });

  mermaid.initialize({ theme: theme });
  window.mermaid.init(undefined, document.querySelectorAll(".mermaid"));

  const observable = document.querySelector(".mermaid svg");
  if (observable !== null) {
    const observer = new MutationObserver(addMermaidZoom);
    const observerOptions = { childList: true };
    observer.observe(observable, observerOptions);
  }
};

const setDiff2htmlTheme = (theme) => {
  document.querySelectorAll(".diff2html").forEach((elem) => {
    // Get the code block content from previous element, since it is the diff code itself as defined in Markdown, but it is hidden
    const textData = elem.previousSibling.childNodes[0].innerHTML;
    elem.innerHTML = "";
    const configuration = { colorScheme: theme, drawFileList: true, highlight: true, matching: "lines" };
    const diff2htmlUi = new Diff2HtmlUI(elem, textData, configuration);
    diff2htmlUi.draw();
  });
};

const setEchartsTheme = (theme) => {
  document.querySelectorAll(".echarts").forEach((elem) => {
    // Get the code block content from previous element, since it is the echarts code itself as defined in Markdown, but it is hidden
    const jsonData = elem.previousSibling.childNodes[0].innerHTML;
    echarts.dispose(elem);

    const chart = theme === "dark" ? echarts.init(elem, "dark-fresh-cut") : echarts.init(elem);

    chart.setOption(JSON.parse(jsonData));
  });
};

const setVegaLiteTheme = (theme) => {
  document.querySelectorAll(".vega-lite").forEach((elem) => {
    // Get the code block content from previous element, since it is the vega lite code itself as defined in Markdown, but it is hidden
    const jsonData = elem.previousSibling.childNodes[0].innerHTML;
    elem.innerHTML = "";
    if (theme === "dark") {
      vegaEmbed(elem, JSON.parse(jsonData), { theme: "dark" });
    } else {
      vegaEmbed(elem, JSON.parse(jsonData));
    }
  });
};

const setSearchTheme = (theme) => {
  const ninjaKeys = document.querySelector("ninja-keys");
  if (!ninjaKeys) return;

  if (theme === "dark") {
    ninjaKeys.classList.add("dark");
  } else {
    ninjaKeys.classList.remove("dark");
  }
};

const transTheme = () => {
  document.documentElement.classList.add("transition");
  window.setTimeout(() => {
    document.documentElement.classList.remove("transition");
  }, 500);
};

// Determine the expected state of the theme toggle, which can be "dark" or "light".
const determineThemeSetting = () => {
  let themeSetting = document.documentElement.getAttribute("data-theme-setting");
  if (themeSetting === "dark" || themeSetting === "light") {
    return themeSetting;
  }

  themeSetting = localStorage.getItem("theme");
  if (themeSetting === "dark" || themeSetting === "light") {
    return themeSetting;
  }

  return "light";
};

// Determine the computed theme, which can be "dark" or "light".
const determineComputedTheme = () => {
  return determineThemeSetting();
};

const initTheme = () => {
  const storedTheme = localStorage.getItem("theme");
  const hasStoredTheme = storedTheme === "dark" || storedTheme === "light";

  if (!hasStoredTheme && storedTheme !== null) {
    localStorage.removeItem("theme");
  }

  const themeSetting = hasStoredTheme ? storedTheme : determineThemeSetting();

  setThemeSetting(themeSetting, hasStoredTheme);

  // Add event listener to the theme toggle button.
  document.addEventListener("DOMContentLoaded", function () {
    const mode_toggle = document.getElementById("light-toggle");

    if (!mode_toggle) {
      return;
    }

    mode_toggle.addEventListener("click", function () {
      toggleThemeSetting();
    });
  });
};
