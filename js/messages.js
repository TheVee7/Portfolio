/* ==========================================================================
   messages.js — Pre-written Q&A Direct Messages
   Clearly marked as pre-written. No fake visitor opening message.
   Shows tappable questions instead.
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

  function ownerSummary(thread) {
    const msgs = Array.isArray(thread.messages) ? thread.messages : [];
    const lines = [];
    msgs.forEach((m) => {
      if (m.sender === "owner") {
        if (m.type === "text" && m.text) lines.push(m.text);
        else if (m.type === "card" && m.text) lines.push(m.text);
      }
    });
    return lines;
  }

  function threadLinks(thread) {
    const links = [];
    (thread.messages || []).forEach((m) => {
      if (m.sender === "owner" && m.type === "links" && Array.isArray(m.items)) {
        m.items.forEach((l) => {
          const url = window.PortfolioData.safeUrl(l.url);
          if (url) links.push({ label: l.label || "Open link", url });
        });
      }
    });
    return links;
  }

  function appendBubble(text, kind, isHtml = false) {
    const div = document.createElement("div");
    div.className = "dm-bubble " + kind;
    if (isHtml) div.innerHTML = text;
    else div.textContent = text;
    els.messages.appendChild(div);
    els.messages.scrollTop = els.messages.scrollHeight;
  }

  function renderInbox() {
    const esc = window.PortfolioData.escapeHtml;
    els.threadList.innerHTML = "";
    state.threads.forEach((thread) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "dm-thread-item" + (thread.id === state.activeId ? " is-active" : "");
      btn.innerHTML =
        "<strong>" + esc(thread.title) + "</strong>" +
        "<span>" + esc(thread.subtitle || "") + "</span>";
      btn.addEventListener("click", () => selectThread(thread.id));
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

    // Never show a fake visitor opener — prompt user to pick a question
    els.messages.innerHTML = "";
    appendBubble("Pre-written Q&A for " + thread.title + ". Pick a question below to see the answer.", "is-owner");

    const esc = window.PortfolioData.escapeHtml;
    const answers = ownerSummary(thread);
    const links = threadLinks(thread);
    const questions = [
      {
        label: "What is " + thread.title + "?",
        reply: () => appendBubble(answers[0] || thread.subtitle || "See the project page for full details.", "is-owner")
      }
    ];
    if (answers.length > 1) {
      questions.push({
        label: "Tell me more",
        reply: () => appendBubble(answers.slice(1).join(" "), "is-owner")
      });
    }
    if (links.length) {
      questions.push({
        label: "Where are the links?",
        reply: () =>
          appendBubble(
            links
              .map((l) => '<a href="' + esc(l.url) + '" target="_blank" rel="noopener noreferrer">' + esc(l.label) + "</a>")
              .join(" · "),
            "is-owner",
            true
          )
      });
    }

    els.prompts.innerHTML = "";
    questions.forEach((q) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "dm-prompt-btn";
      btn.textContent = q.label;
      btn.addEventListener("click", () => {
        appendBubble(q.label, "is-question");
        q.reply();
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
    if (history.pushState) {
      history.pushState({ modal: "dm" }, "", "#dm");
    }
    if (window.innerWidth <= 768) showInbox();
    else selectThread(state.activeId || state.threads[0].id);
  }

  function openThread(threadId) {
    if (!state.threads.length) return;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState) {
      history.pushState({ modal: "dm", id: threadId }, "", "#dm/" + encodeURIComponent(threadId));
    }
    selectThread(threadId);
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    state.isOpen = false;
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");
    if (!fromPopState && typeof state.onCloseHash === "function") {
      state.onCloseHash();
    }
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

  window.PortfolioMessages = {
    init,
    openInbox,
    openThread,
    close,
    isOpen: () => state.isOpen
  };
})();
