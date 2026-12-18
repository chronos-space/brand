/*
 * Chronos fill-in pages: click any outlined text to change it, then print.
 * What you type is kept in this browser (localStorage) until you press
 * Reset; nothing leaves your computer.
 *
 * In the HTML:
 *   data-field="name"          editable text, saved; every element with the
 *                              same name shows the same text
 *   data-field + data-multiline  paragraphs allowed (Enter makes a new line)
 *   data-store="name"          a container whose contents are saved whole
 *                              (a table body whose rows can be added)
 *   data-today                 a date field that starts as today's date
 *   data-running="top-left"    mirrors its text into the running header of
 *                              pages 2+ (also top-right)
 *   data-action="print|reset"  toolbar buttons
 *
 * A URL like business-card.html?name=Rami%20Kronbi fills fields from the
 * address (the build script uses this for the samples); ?blank=1 hides what
 * a page marks as its contents (letter.html: the blank letterhead).
 */
(function () {
  "use strict";

  const doc = document.body.dataset.doc || location.pathname.split("/").pop();
  const key = (name) => `chronos-doc:${doc}:${name}`;
  const params = new URLSearchParams(location.search);
  const store = {
    get(name) {
      try {
        return localStorage.getItem(key(name));
      } catch {
        return null;
      }
    },
    set(name, value) {
      try {
        localStorage.setItem(key(name), value);
      } catch {
        /* private windows may refuse; editing still works */
      }
    },
    clear() {
      try {
        Object.keys(localStorage)
          .filter((k) => k.startsWith(`chronos-doc:${doc}:`))
          .forEach((k) => localStorage.removeItem(k));
      } catch {
        /* nothing saved */
      }
    },
  };

  // ?blank=1: the page without its contents (the blank letterhead).
  if (params.has("blank")) document.body.classList.add("blank");

  const today = () =>
    new Date().toLocaleDateString("en-GB", {
      day: "numeric",
      month: "long",
      year: "numeric",
    });

  const fields = (name) =>
    document.querySelectorAll(`[data-field="${CSS.escape(name)}"]`);

  // Plain text only: pasting from Word or a web page keeps its words, not its
  // fonts and colours.
  function plainPaste(event) {
    event.preventDefault();
    const text = (event.clipboardData || window.clipboardData).getData("text/plain");
    document.execCommand("insertText", false, text);
  }

  // Editable fields.
  const seen = new Set();
  document.querySelectorAll("[data-field]").forEach((el) => {
    const name = el.dataset.field;
    el.contentEditable = "true";
    el.spellcheck = true;
    if (!el.hasAttribute("data-multiline")) {
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          el.blur();
        }
      });
    }
    el.addEventListener("paste", plainPaste);
    el.addEventListener("input", () => {
      const value = el.hasAttribute("data-multiline") ? el.innerHTML : el.textContent;
      store.set(name, value);
      fields(name).forEach((other) => {
        if (other !== el) other[el.hasAttribute("data-multiline") ? "innerHTML" : "textContent"] = value;
      });
      document.dispatchEvent(new CustomEvent("chronos:change", { detail: { name } }));
    });

    if (seen.has(name)) return;
    seen.add(name);
    const fromUrl = params.get(name);
    const saved = store.get(name);
    let value = fromUrl ?? saved;
    if (value === null && el.hasAttribute("data-today")) value = today();
    if (value !== null) {
      fields(name).forEach((f) => {
        if (f.hasAttribute("data-multiline")) f.innerHTML = value;
        else f.textContent = value;
      });
    }
  });

  // Containers saved whole (rows that can be added and removed).
  document.querySelectorAll("[data-store]").forEach((el) => {
    const saved = store.get(el.dataset.store);
    if (saved !== null && !params.size) el.innerHTML = saved;
    const save = () => store.set(el.dataset.store, el.innerHTML);
    el.addEventListener("input", save);
    el.addEventListener("chronos:rows", save);
    el.addEventListener("paste", plainPaste);
  });

  // The running header of pages 2+, from the fields marked for it.
  const running = document.createElement("style");
  document.head.append(running);
  function updateRunning() {
    const quote = (s) => `"${s.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/\s+/g, " ").trim()}"`;
    const rules = [...document.querySelectorAll("[data-running]")]
      .map((el) => `@${el.dataset.running} { content: ${quote(el.textContent)}; }`)
      .join(" ");
    // Page 1 has the letterhead: keep its running header empty (Chrome lets
    // the later rule win, so it is restated here).
    running.textContent = rules
      ? `@page doc { ${rules} } @page doc:first { @top-left { content: none; } @top-right { content: none; } }`
      : "";
  }
  updateRunning();
  document.addEventListener("chronos:change", updateRunning);

  // Toolbar.
  document.querySelectorAll('[data-action="print"]').forEach((b) =>
    b.addEventListener("click", () => window.print()),
  );
  document.querySelectorAll('[data-action="reset"]').forEach((b) =>
    b.addEventListener("click", () => {
      if (confirm("Clear everything you typed on this page and start again?")) {
        store.clear();
        location.href = location.pathname;
      }
    }),
  );

  // Let page scripts know the fields are ready.
  document.dispatchEvent(new CustomEvent("chronos:ready"));
})();
