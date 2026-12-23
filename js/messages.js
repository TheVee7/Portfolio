/* ==========================================================================
   messages.js — Pre-written answers DMs (2-3 tappable questions per topic).
   No fake visitor messages.
   ========================================================================== */

(function () {
  "use strict";

  const state = {
    threads: [],
    threadsById: new Map(),
    activeId: null,
    isOpen: false,
    onCloseHash: null
  };

  let els = {};

  function cacheElements() {
    els = {
      overlay: document.getElementById("dm-overlay"),
      shell: document.getElementById("dm-shell"),
      threadList: document.getElementById("dm-thread-list"),
      threadTitle: document.getElementById("dm-thread-title"),
      messages: document.getElementById("dm-messages"),
      prompts: document.getElementById("dm-prompts"),
      backBtn: document.getElementById("dm-back-btn"),
      closeInboxBtn: document.getElementById("dm-close-inbox-btn"),
      closeThreadBtn: document.getElementById("dm-close-thread-btn")
    };
  }

  function appendBubble(text, cls, links) {
    const div = document.createElement("div");
    div.className = "dm-bubble " + cls;
    const p = document.createElement("span");
    p.textContent = text;
    div.appendChild(p);
    if (Array.isArray(links) && links.length) {
      const esc = window.PortfolioData.escapeHtml;
      const wrap = document.createElement("div");
      wrap.className = "dm-links";
      wrap.innerHTML = links
        .map((l) => {
          const url = window.PortfolioData.safeUrl(l.url);
          return url ? '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(l.label) + "</a>" : "";
        })
        .filter(Boolean)
        .join(" · ");
      div.appendChild(wrap);
    }
    els.messages.appendChild(div);
    els.messages.scrollTop = els.messages.scrollHeight;
  }

  function renderInbox() {
    const esc = window.PortfolioData.escapeHtml;
    els.threadList.innerHTML = "";
    state.threads.forEach((t) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "dm-thread-item" + (t.id === state.activeId ? " is-active" : "");
      btn.innerHTML = "<strong>" + esc(t.title) + "</strong><span>" + esc(t.subtitle || "") + "</span>";
      btn.addEventListener("click", () => selectThread(t.id));
      els.threadList.appendChild(btn);
    });
  }

  function selectThread(threadId) {
    const thread = state.threadsById.get(threadId) || state.threads[0];
    if (!thread) return;
    state.activeId = thread.id;

    els.shell.classList.remove("view-inbox");
    els.shell.classList.add("view-thread");
    els.threadTitle.textContent = thread.title;
    renderInbox();

    els.messages.innerHTML = "";
    const note = document.createElement("p");
    note.className = "dm-empty-note";
    note.textContent = "Pre-written answers. Choose a question below.";
    els.messages.appendChild(note);

    els.prompts.innerHTML = "";
    (thread.qa || []).forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "dm-prompt-btn";
      btn.textContent = item.q;
      btn.addEventListener("click", () => {
        if (note.parentElement) note.remove();
        appendBubble(item.q, "is-question");
        appendBubble(item.a, "is-owner", item.links);
      });
      els.prompts.appendChild(btn);
    });
  }

  function showInbox() {
    els.shell.classList.remove("view-thread");
    els.shell.classList.add("view-inbox");
    renderInbox();
  }

  function openInbox() {
    if (!state.threads.length) return;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState) history.pushState({ modal: "dm" }, "", "#dm");
    if (window.innerWidth <= 768) showInbox();
    else selectThread(state.activeId || state.threads[0].id);
  }

  function openThread(threadId) {
    if (!state.threads.length) return;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState) history.pushState({ modal: "dm", id: threadId }, "", "#dm/" + encodeURIComponent(threadId));
    selectThread(threadId);
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    state.isOpen = false;
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");
    if (!fromPopState && typeof state.onCloseHash === "function") state.onCloseHash();
  }

  function init(options) {
    cacheElements();
    state.threads = Array.isArray(options.threads) ? options.threads : [];
    state.threadsById = options.threadsById || new Map();
    state.onCloseHash = options.onCloseHash || null;

    els.closeInboxBtn.addEventListener("click", () => close());
    els.closeThreadBtn.addEventListener("click", () => close());
    els.backBtn.addEventListener("click", () => {
      if (window.innerWidth <= 768) showInbox();
      else close();
    });
    els.overlay.addEventListener("click", (e) => {
      if (e.target === els.overlay) close();
    });
    document.addEventListener("keydown", (e) => {
      if (state.isOpen && e.key === "Escape") close();
    });
  }

  window.PortfolioMessages = { init, openInbox, openThread, close, isOpen: () => state.isOpen };
})();
