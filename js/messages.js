/* ==========================================================================
   messages.js — Instagram-Inspired Static Direct Messages Interface
   Sequential message reveal with typing indicator (not an AI chatbot).
   ========================================================================== */

(function () {
  "use strict";

  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const READ_KEY = "portfolio_read_threads_v1";

  const state = {
    threads: [],
    threadsById: new Map(),
    profile: {},
    activeId: null,
    isOpen: false,
    revealTimers: [],
    origin: "inbox",
    readIds: new Set(),
    onUnreadChange: null,
    onCloseHash: null,
    onToast: null,
    lastTrigger: null
  };

  let els = {};

  function cacheElements() {
    els = {
      overlay: document.getElementById("dm-overlay"),
      shell: document.getElementById("dm-shell"),
      inboxHandle: document.getElementById("dm-inbox-handle"),
      threadList: document.getElementById("dm-thread-list"),
      closeInboxBtn: document.getElementById("dm-close-inbox-btn"),
      closeThreadBtn: document.getElementById("dm-close-thread-btn"),
      backBtn: document.getElementById("dm-back-btn"),
      backLabel: document.getElementById("dm-back-label"),
      threadAvatar: document.getElementById("dm-thread-avatar"),
      threadTitle: document.getElementById("dm-thread-title"),
      threadSubtitle: document.getElementById("dm-thread-subtitle"),
      messages: document.getElementById("dm-messages"),
      skipBtn: document.getElementById("dm-skip-btn"),
      replayBtn: document.getElementById("dm-replay-btn"),
      nextThreadBtn: document.getElementById("dm-next-thread-btn"),
      copyEmailBtn: document.getElementById("dm-copy-email-btn"),
      openInboxBtn: document.getElementById("dm-open-inbox-btn")
    };
  }

  function clearTimers() {
    state.revealTimers.forEach((id) => window.clearTimeout(id));
    state.revealTimers = [];
  }

  function getUnreadCount() {
    return state.threads.filter((t) => t.unread && !state.readIds.has(t.id)).length;
  }

  function notifyUnread() {
    if (typeof state.onUnreadChange === "function") {
      state.onUnreadChange(getUnreadCount());
    }
  }

  function markRead(threadId) {
    if (!state.readIds.has(threadId)) {
      state.readIds.add(threadId);
      window.PortfolioData.writeStorage(READ_KEY, Array.from(state.readIds));
      notifyUnread();
    }
  }

  function scrollToBottom() {
    els.messages.scrollTop = els.messages.scrollHeight;
  }

  function renderInbox() {
    const esc = window.PortfolioData.escapeHtml;
    els.inboxHandle.textContent = state.profile.username || "varundevsharma";
    els.threadList.innerHTML = "";

    state.threads.forEach((thread) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const isUnread = thread.unread && !state.readIds.has(thread.id);
      btn.className = "dm-thread-item" + (thread.id === state.activeId ? " is-active" : "") + (isUnread ? " is-unread" : "");
      btn.setAttribute("role", "listitem");

      btn.innerHTML =
        '<img class="dm-item-avatar" src="' + esc(window.PortfolioData.safeUrl(thread.avatar) || "./assets/images/profile-photo.jpg") + '" alt="">' +
        '<div class="dm-item-copy">' +
          '<div class="dm-item-top">' +
            '<strong>' + esc(thread.title) + '</strong>' +
            '<span class="dm-item-cat">' + esc(thread.category || "Chat") + '</span>' +
          '</div>' +
          '<div class="dm-item-sub">' + esc(thread.subtitle || "") + '</div>' +
        '</div>' +
        (isUnread ? '<span class="dm-item-dot" aria-label="Unread"></span>' : "");

      btn.addEventListener("click", () => {
        selectThread(thread.id, false);
      });
      els.threadList.appendChild(btn);
    });
  }

  function buildMessageNode(msg, thread) {
    const esc = window.PortfolioData.escapeHtml;
    const isOutgoing = msg.sender === "visitor";
    const row = document.createElement("div");
    row.className = "dm-msg-row " + (isOutgoing ? "is-outgoing" : "is-incoming");

    const ownerAvatar = window.PortfolioData.safeUrl(state.profile.avatar) ||
      window.PortfolioData.safeUrl(thread.avatar) ||
      "./assets/images/profile-photo.jpg";

    let innerHtml = "";

    if (msg.type === "card") {
      const imgUrl = window.PortfolioData.safeUrl(msg.image) || "./assets/images/project-01.svg";
      innerHtml =
        '<div class="dm-bubble dm-card-bubble">' +
          '<img src="' + esc(imgUrl) + '" alt="' + esc(msg.title || "") + '">' +
          '<div class="dm-card-content">' +
            (msg.kicker ? '<div class="dm-card-kicker">' + esc(msg.kicker) + '</div>' : "") +
            '<h4>' + esc(msg.title || "") + '</h4>' +
            '<p>' + esc(msg.text || "") + '</p>' +
          '</div>' +
        '</div>';
    } else if (msg.type === "metrics") {
      const items = Array.isArray(msg.items) ? msg.items : [];
      innerHtml =
        '<div class="dm-bubble">' +
          '<div class="dm-metrics-grid">' +
            items.map((m) =>
              '<div class="dm-metric-box"><strong>' + esc(m.value) + '</strong><span>' + esc(m.label) + '</span></div>'
            ).join("") +
          '</div>' +
        '</div>';
    } else if (msg.type === "chips") {
      const items = Array.isArray(msg.items) ? msg.items : [];
      innerHtml =
        '<div class="dm-bubble">' +
          (msg.label ? '<div class="dm-chips-label">' + esc(msg.label) + '</div>' : "") +
          '<div class="chip-row">' +
            items.map((c) => '<span class="chip">' + esc(c) + '</span>').join("") +
          '</div>' +
        '</div>';
    } else if (msg.type === "links") {
      const items = Array.isArray(msg.items) ? msg.items : [];
      innerHtml =
        '<div class="dm-bubble">' +
          '<div class="dm-links-row">' +
            items.map((l) => {
              const href = window.PortfolioData.safeUrl(l.url);
              if (!href) return "";
              return '<a class="dm-link-pill" href="' + esc(href) + '" target="_blank" rel="noopener noreferrer">' +
                esc(l.label || "Open link") + ' ↗</a>';
            }).join("") +
          '</div>' +
        '</div>';
    } else {
      innerHtml = '<div class="dm-bubble">' + esc(msg.text || "") + '</div>';
    }

    const contentWrap = document.createElement("div");
    contentWrap.innerHTML = innerHtml + (msg.time ? '<div class="dm-time">' + esc(msg.time) + '</div>' : "");

    if (!isOutgoing) {
      const av = document.createElement("img");
      av.className = "dm-msg-avatar";
      av.src = ownerAvatar;
      av.alt = "";
      row.appendChild(av);
    }
    row.appendChild(contentWrap);
    return row;
  }

  function buildTypingIndicator(thread) {
    const row = document.createElement("div");
    row.className = "dm-msg-row is-incoming dm-typing-row";
    row.innerHTML =
      '<img class="dm-msg-avatar" src="' +
      window.PortfolioData.escapeHtml(window.PortfolioData.safeUrl(state.profile.avatar) || window.PortfolioData.safeUrl(thread.avatar) || "./assets/images/profile-photo.jpg") +
      '" alt="">' +
      '<div class="dm-typing" aria-label="Revealing next message"><span></span><span></span><span></span></div>';
    return row;
  }

  function renderAllMessagesInstant(thread) {
    clearTimers();
    const existingTyping = els.messages.querySelector(".dm-typing-row");
    if (existingTyping) existingTyping.remove();

    els.messages.innerHTML = '<div class="dm-date-divider">' + window.PortfolioData.escapeHtml(thread.category || "Walkthrough") + " · Guided Walkthrough</div>";
    (thread.messages || []).forEach((msg) => {
      els.messages.appendChild(buildMessageNode(msg, thread));
    });
    const seen = document.createElement("div");
    seen.className = "dm-seen-label";
    seen.textContent = "Seen";
    els.messages.appendChild(seen);
    els.skipBtn.hidden = true;
    scrollToBottom();
  }

  function revealMessagesSequentially(thread) {
    clearTimers();
    const messages = Array.isArray(thread.messages) ? thread.messages : [];
    if (reducedMotion || messages.length <= 1) {
      renderAllMessagesInstant(thread);
      return;
    }

    els.messages.innerHTML = '<div class="dm-date-divider">' + window.PortfolioData.escapeHtml(thread.category || "Walkthrough") + " · Guided Walkthrough</div>";
    els.skipBtn.hidden = false;

    let elapsed = 80;
    messages.forEach((msg, index) => {
      const isOutgoing = msg.sender === "visitor";
      const typingDelay = isOutgoing ? 0 : Math.min(540, 280 + index * 30);

      if (!isOutgoing) {
        const tType = window.setTimeout(() => {
          const typing = buildTypingIndicator(thread);
          els.messages.appendChild(typing);
          scrollToBottom();
        }, elapsed);
        state.revealTimers.push(tType);
        elapsed += typingDelay;
      }

      const tShow = window.setTimeout(() => {
        const existingTyping = els.messages.querySelector(".dm-typing-row");
        if (existingTyping) existingTyping.remove();

        els.messages.appendChild(buildMessageNode(msg, thread));
        scrollToBottom();

        if (index === messages.length - 1) {
          const seen = document.createElement("div");
          seen.className = "dm-seen-label";
          seen.textContent = "Seen";
          els.messages.appendChild(seen);
          scrollToBottom();
          els.skipBtn.hidden = true;
        }
      }, elapsed);
      state.revealTimers.push(tShow);

      elapsed += isOutgoing ? 340 : 420;
    });
  }

  function updateBackButtonLabel() {
    if (window.innerWidth <= 768) {
      els.backLabel.textContent = "Inbox";
    } else if (state.origin === "story" || state.origin === "post") {
      els.backLabel.textContent = "Close";
    } else {
      els.backLabel.textContent = "Inbox";
    }
  }

  function selectThread(threadId, instant = false) {
    const thread = state.threadsById.get(threadId) || state.threads[0];
    if (!thread) return;

    state.activeId = thread.id;
    markRead(thread.id);

    els.shell.classList.remove("view-inbox");
    els.shell.classList.add("view-thread");

    els.threadAvatar.src = window.PortfolioData.safeUrl(thread.avatar) || "./assets/images/profile-photo.jpg";
    els.threadAvatar.alt = thread.title;
    els.threadTitle.textContent = thread.title;
    els.threadSubtitle.textContent = thread.subtitle || "";

    renderInbox();
    updateBackButtonLabel();

    if (history.replaceState) {
      history.replaceState(null, "", "#dm/" + encodeURIComponent(thread.id));
    }

    if (instant) {
      renderAllMessagesInstant(thread);
    } else {
      revealMessagesSequentially(thread);
    }
  }

  function showInbox() {
    clearTimers();
    els.shell.classList.remove("view-thread");
    els.shell.classList.add("view-inbox");
    renderInbox();
    if (history.replaceState) {
      history.replaceState(null, "", "#dm");
    }
  }

  function openInbox(triggerEl = null) {
    if (!state.threads.length) return;
    state.origin = "inbox";
    state.isOpen = true;
    state.lastTrigger = triggerEl || document.activeElement;

    els.overlay.hidden = false;
    document.body.classList.add("modal-open");

    if (window.innerWidth <= 768) {
      showInbox();
    } else {
      selectThread(state.activeId || state.threads[0].id, false);
    }
    els.closeThreadBtn.focus({ preventScroll: true });
  }

  function openThread(threadId, origin = "direct", triggerEl = null) {
    if (!state.threads.length) return;
    state.origin = origin;
    state.isOpen = true;
    state.lastTrigger = triggerEl || document.activeElement;

    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    selectThread(threadId, false);
    els.backBtn.focus({ preventScroll: true });
  }

  function close() {
    if (!state.isOpen) return;
    state.isOpen = false;
    clearTimers();
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");

    if (typeof state.onCloseHash === "function") {
      state.onCloseHash();
    }
    if (state.lastTrigger && typeof state.lastTrigger.focus === "function") {
      state.lastTrigger.focus({ preventScroll: true });
    }
  }

  function openNextThread() {
    if (!state.threads.length) return;
    const currentIndex = state.threads.findIndex((t) => t.id === state.activeId);
    const nextIndex = (currentIndex + 1) % state.threads.length;
    selectThread(state.threads[nextIndex].id, false);
  }

  function copyEmail() {
    const email = state.profile.email || "";
    if (!email) return;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(email).then(
        () => state.onToast && state.onToast("Copied " + email),
        () => state.onToast && state.onToast("Email: " + email)
      );
    } else if (state.onToast) {
      state.onToast("Email: " + email);
    }
  }

  function bindEvents() {
    els.closeInboxBtn.addEventListener("click", close);
    els.closeThreadBtn.addEventListener("click", close);

    els.backBtn.addEventListener("click", () => {
      if (window.innerWidth <= 768) {
        showInbox();
      } else if (state.origin === "story" || state.origin === "post") {
        close();
      } else {
        showInbox();
      }
    });

    els.skipBtn.addEventListener("click", () => {
      const thread = state.threadsById.get(state.activeId);
      if (thread) renderAllMessagesInstant(thread);
    });

    els.replayBtn.addEventListener("click", () => {
      const thread = state.threadsById.get(state.activeId);
      if (thread) revealMessagesSequentially(thread);
    });

    els.nextThreadBtn.addEventListener("click", openNextThread);
    els.copyEmailBtn.addEventListener("click", copyEmail);
    els.openInboxBtn.addEventListener("click", showInbox);

    els.overlay.addEventListener("click", (event) => {
      if (event.target === els.overlay) {
        close();
      }
    });

    document.addEventListener("keydown", (event) => {
      if (state.isOpen && event.key === "Escape") {
        event.preventDefault();
        close();
      }
    });

    window.addEventListener("resize", () => {
      if (state.isOpen) updateBackButtonLabel();
    });
  }

  function init(options) {
    cacheElements();
    state.threads = Array.isArray(options.threads) ? options.threads : [];
    state.threadsById = options.threadsById || new Map();
    state.profile = options.profile || {};
    state.onUnreadChange = options.onUnreadChange || null;
    state.onCloseHash = options.onCloseHash || null;
    state.onToast = options.onToast || null;

    const storedRead = window.PortfolioData.readStorage(READ_KEY, []);
    state.readIds = new Set(Array.isArray(storedRead) ? storedRead : []);

    bindEvents();
    notifyUnread();
  }

  window.PortfolioMessages = {
    init,
    openInbox,
    openThread,
    close,
    getUnreadCount,
    isOpen: () => state.isOpen
  };
})();
