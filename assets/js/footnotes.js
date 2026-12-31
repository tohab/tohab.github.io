(function () {
  function initFootnotes() {
    const footnotesRoot = document.querySelector(".footnotes");
    if (!footnotesRoot) return;

    const noteMap = new Map();
    footnotesRoot.querySelectorAll('ol > li[id^="fn"]').forEach(function (item) {
      const noteId = item.id.replace(/^fn:/, "");
      if (!noteId) return;
      const clone = item.cloneNode(true);
      clone.querySelectorAll("a.reversefootnote").forEach(function (reverseLink) {
        reverseLink.remove();
      });
      noteMap.set(noteId, clone.innerHTML.trim());
    });

    if (!noteMap.size) return;

    const references = document.querySelectorAll("a.footnote");
    if (!references.length) return;

    let openRefs = [];
    let refCounter = 0;
    const viewportMargin = 12;

    function removeOpenRef(ref) {
      openRefs = openRefs.filter(function (item) {
        return item !== ref;
      });
    }

    function closeRef(ref) {
      if (!ref || !ref.classList.contains("is-open")) return;

      openRefs.slice().forEach(function (openRef) {
        if (openRef !== ref && ref.contains(openRef)) {
          closeRef(openRef);
        }
      });

      ref.classList.remove("is-open");
      const bubble = ref.querySelector(".footnote-ref__bubble");
      if (bubble) {
        bubble.style.removeProperty("--footnote-offset");
        bubble.style.removeProperty("--footnote-tail-left");
      }
      const button = ref.querySelector(".footnote-ref__button");
      if (button) {
        button.setAttribute("aria-expanded", "false");
      }
      removeOpenRef(ref);
    }

    function closeAllRefs() {
      openRefs.slice().forEach(function (ref) {
        closeRef(ref);
      });
    }

    function positionBubble(ref) {
      if (!ref) return;
      const bubble = ref.querySelector(".footnote-ref__bubble");
      if (!bubble) return;
      bubble.style.setProperty("--footnote-offset", "0px");
      bubble.style.setProperty("--footnote-tail-left", "50%");
      const anchorRect = ref.getBoundingClientRect();
      const bubbleRect = bubble.getBoundingClientRect();
      const viewportWidth = document.documentElement.clientWidth || window.innerWidth;
      if (!viewportWidth) return;
      const anchorCenter = anchorRect.left + anchorRect.width / 2;
      const desiredLeft = anchorCenter - bubbleRect.width / 2;
      const minLeft = viewportMargin;
      const maxLeft = Math.max(minLeft, viewportWidth - viewportMargin - bubbleRect.width);
      const clampedLeft = Math.min(Math.max(desiredLeft, minLeft), maxLeft);
      const offset = clampedLeft - desiredLeft;
      bubble.style.setProperty("--footnote-offset", offset + "px");
      bubble.style.setProperty("--footnote-tail-left", anchorCenter - clampedLeft + "px");
    }

    function toggleRef(ref) {
      if (!ref) return;
      const willOpen = !ref.classList.contains("is-open");
      if (willOpen) {
        const hasAncestorOpen = openRefs.some(function (openRef) {
          return openRef.contains(ref);
        });
        if (!hasAncestorOpen) {
          closeAllRefs();
        }
        ref.classList.add("is-open");
        positionBubble(ref);
        const btn = ref.querySelector(".footnote-ref__button");
        if (btn) {
          btn.setAttribute("aria-expanded", "true");
        }
        openRefs.push(ref);
      } else {
        closeRef(ref);
      }
    }

    function enhanceReferences(root) {
      const links = root.querySelectorAll("a.footnote");
      links.forEach(function (link) {
        if (footnotesRoot.contains(link)) return;
        const sup = link.closest("sup");
        if (!sup || sup.classList.contains("footnote-ref")) return;
        const href = link.getAttribute("href") || "";
        const targetId = href.replace("#fn:", "");
        const content = noteMap.get(targetId);
        if (!targetId || !content) return;

        sup.classList.add("footnote-ref");
        sup.dataset.footnoteTarget = targetId;

        const button = document.createElement("button");
        button.type = "button";
        button.className = "footnote-ref__button";
        button.innerHTML = link.innerHTML;
        button.setAttribute("aria-expanded", "false");
        button.setAttribute("aria-label", "Toggle footnote " + (link.textContent || "").trim());

        const bubble = document.createElement("div");
        bubble.className = "footnote-ref__bubble";
        bubble.setAttribute("role", "tooltip");
        bubble.setAttribute("tabindex", "-1");
        const bubbleId = "footnote-bubble-" + targetId + "-" + refCounter++;
        bubble.id = bubbleId;
        button.setAttribute("aria-describedby", bubbleId);
        bubble.innerHTML = content;

        button.addEventListener("click", function (event) {
          event.preventDefault();
          if (!bubble.dataset.nestedEnhanced) {
            enhanceReferences(bubble);
            bubble.dataset.nestedEnhanced = "true";
          }
          toggleRef(sup);
          if (sup.classList.contains("is-open")) {
            bubble.focus();
          }
        });

        sup.innerHTML = "";
        sup.appendChild(button);
        sup.appendChild(bubble);
      });
    }

    enhanceReferences(document);

    document.addEventListener("click", function (event) {
      if (event.target.closest("sup.footnote-ref")) return;
      closeAllRefs();
    });

    document.addEventListener("keyup", function (event) {
      if (event.key === "Escape") {
        closeAllRefs();
      }
    });

    window.addEventListener("resize", function () {
      openRefs.slice().forEach(function (ref) {
        positionBubble(ref);
      });
    });

    footnotesRoot.remove();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initFootnotes);
  } else {
    initFootnotes();
  }
})();
