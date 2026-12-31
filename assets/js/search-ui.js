// Search styles that can't be set from the page's stylesheet, because they are
// inside the ninja-keys component. The rest is in _sass/_search.scss.
customElements.whenDefined("ninja-keys").then(() => {
  const search = document.querySelector("ninja-keys");
  if (!search || !search.shadowRoot || !("adoptedStyleSheets" in Document.prototype)) return;

  const sheet = new CSSStyleSheet();
  sheet.replaceSync(`
    .modal {
      opacity: 0;
      transition: opacity 0.2s ease, display 0.2s allow-discrete;
    }
    .modal.visible { opacity: 1; }
    .modal-content {
      background: var(--h-paper);
      border: 1px solid var(--h-line);
      border-radius: 0;
      transform: translateY(-12px);
      transition: transform 0.3s var(--h-ease);
    }
    .modal.visible .modal-content { transform: none; }
    @starting-style {
      .modal.visible { opacity: 0; }
      .modal.visible .modal-content { transform: translateY(-12px); }
    }
    .modal-body { background: none; }
    .bump { animation: none; }
    .group-header {
      height: auto;
      margin: 0;
      padding: 1.1rem 1.4rem 0.4rem;
      font-size: var(--t-small);
      font-style: italic;
      line-height: 1.3;
      color: var(--h-red);
    }
    .actions-list:empty::before {
      content: "Nothing found.";
      display: block;
      padding: 1.4rem 1.4rem 0.8rem;
    }
    @media (prefers-reduced-motion: reduce) {
      .modal, .modal-content { transition: none; }
    }
  `);
  search.shadowRoot.adoptedStyleSheets = [...search.shadowRoot.adoptedStyleSheets, sheet];
});
