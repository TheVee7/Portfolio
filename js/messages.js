/* ==========================================================================
   messages.js — Pre-written answers DMs (2-3 tappable questions per topic).
   No fake visitor messages. Only typing dots loop.
   Respects prefers-reduced-motion: shows everything instantly.
   ========================================================================== */

(function () {
  "use strict";

  const OWNER_AVATAR = "./assets/images/profile-photo.jpg";
  const GREETING_TEXT = "Hi, I'm Varun. Tap a question below.";
  const TYPING_MS = 600;

  const ICONS = {
    user: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5.5 19.5c0-3.4 2.9-5.5 6.5-5.5s6.5 2.1 6.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    compass: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="15.5,8.5 13.5,13.5 8.5,15.5 10.5,10.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    bulb: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 17.5h6M10 20.5h4M12 3.5a6 6 0 0 0-3.8 10.6c.6.5 1.1 1.3 1.2 2.1v.3h5.2v-.3c.1-.8.6-1.6 1.2-2.1A6 6 0 0 0 12 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    pi: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 7.5h15M9.2 7.5v9.8c0 1.3-.5 2.2-1.4 2.2M15.2 7.5v8.6c0 1.8.6 2.8 2 2.8.8 0 1.4-.3 1.9-.8" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    chart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 19.5h15M7.5 16v-4.5M12 16V7.5M16.5 16v-6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    leaf: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 19c0-7.5 5-13 13-13 0 8-5.5 13-13 13Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M6 19l6.5-6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    building: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="4" width="14" height="16" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 8.5h2M13 8.5h2M9 12.5h2M13 12.5h2M10.5 20v-4h3v4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    users: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8.5" r="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3.5 19c0-3 2.5-4.8 5.5-4.8s5.5 1.8 5.5 4.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="16.5" cy="9.5" r="2.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16.5 14.3c2.1 0 3.8 1.2 4 3.7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    medal: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9.5" r="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 14l-1.5 6.5L12 18l4.5 2.5L15 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
  };

  // Real photos where available, else exact tile colour + 2px line icon
  const THREAD_MEDIA = {
    "conv-about": { photo: "./assets/images/profile-photo.jpg", alt: "Varun Dev Sharma", color: "#1F4FD8", icon: "user" },
    "conv-gradright": { photo: "./assets/images/gradright-mug.jpg", alt: "GradRight mug", color: "#1F4FD8", icon: "compass" },
    "conv-compost360": { photo: "./assets/images/projects/compost360/compost360-device.jpg", alt: "Compost360 device", color: "#00796B", icon: "leaf" },
    "conv-curiouspi": { photo: "", color: "#6A3FC4", icon: "pi" },
    "conv-chess-lens": { photo: "./assets/images/projects/chess-lens/chess-lens-icon.jpg", alt: "Chess Lens icon", color: "#1F4FD8", icon: "compass" },
    "conv-analytics": { photo: "", color: "#1F4FD8", icon: "chart" },
    "conv-plantables": { photo: "./assets/images/plantables-avatar.jpg", alt: "Plantables logo", color: "#00796B", icon: "leaf" },
    "conv-nagar-nigam": { photo: "./assets/images/nagar-nigam-seal.jpg", alt: "Agra Nagar Nigam seal", color: "#C2412D", icon: "building" },
    "conv-helping-app": { photo: "./assets/images/projects/the-helping-app/the-helping-app-logo.jpg", alt: "The Helping App logo", color: "#1F4FD8", icon: "users" },
    "conv-second-chance": { photo: "./assets/images/projects/second-chance/second-chance-poster.jpg", alt: "Second Chance poster", color: "#00796B", icon: "leaf" },
    "conv-awards": { photo: "./assets/images/directors-medal-2026.jpg", alt: "Director's Medal", color: "#C2412D", icon: "medal", imgClass: "is-medal" }
  };

  const EXTERNAL_ICON = '<svg class="dm-link-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const NEXT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  const state = {
    threads: [],
    threadsById: new Map(),
    activeId: null,
    isOpen: false,
    onCloseHash: null,
    sessionByThread: new Map(), // threadId -> { messages: [], asked: Set<number> }
    typingTimer: null,
    isTyping: false,
    runToken: 0,
    reduceMotionQuery: null
  };

  let els = {};

  function prefersReducedMotion() {
    return Boolean(state.reduceMotionQuery && state.reduceMotionQuery.matches);
  }

  function cacheElements() {
    els = {
      overlay: document.getElementById("dm-overlay"),
      shell: document.getElementById("dm-shell"),
      threadList: document.getElementById("dm-thread-list"),
      threadHeader: document.querySelector(".dm-thread-header"),
      threadTitle: document.getElementById("dm-thread-title"),
      messages: document.getElementById("dm-messages"),
      prompts: document.getElementById("dm-prompts"),
      backBtn: document.getElementById("dm-back-btn"),
      closeInboxBtn: document.getElementById("dm-close-inbox-btn"),
      closeThreadBtn: document.getElementById("dm-close-thread-btn")
    };
  }

  function clearTyping() {
    if (state.typingTimer !== null) {
      window.clearTimeout(state.typingTimer);
      state.typingTimer = null;
    }
    state.isTyping = false;
    state.runToken += 1;
    const existing = els.messages && els.messages.querySelector(".dm-typing-row");
    if (existing) existing.remove();
  }

  function getMedia(threadId) {
    return THREAD_MEDIA[threadId] || { photo: "", color: "#1F4FD8", icon: "user" };
  }

  function renderAvatarHtml(threadId, sizeClass) {
    const esc = window.PortfolioData.escapeHtml;
    const m = getMedia(threadId);
    const cls = "dm-avatar " + sizeClass + (m.photo ? " is-photo" : " is-solid");
    if (m.photo) {
      const imgCls = m.imgClass ? ' class="' + esc(m.imgClass) + '"' : "";
      return '<span class="' + cls + '"><img src="' + esc(m.photo) + '" alt="' + esc(m.alt || "") + '"' + imgCls + '></span>';
    }
    return '<span class="' + cls + '" style="background:' + esc(m.color) + ';">' + (ICONS[m.icon] || ICONS.user) + "</span>";
  }

  function getFirstPreview(thread) {
    const first = Array.isArray(thread.qa) && thread.qa.length ? thread.qa[0].a : "";
    return first || thread.subtitle || "";
  }

  function formatLinkHost(url) {
    if (!url) return "";
    if (url.startsWith("mailto:")) return url.slice(7);
    try {
      const parsed = new URL(url, window.location.href);
      return parsed.hostname.replace(/^www\./, "");
    } catch (_err) {
      return "";
    }
  }

  function splitAnswer(text) {
    const clean = String(text || "").trim();
    if (!clean) return [];
    if (clean.length <= 130) return [clean];

    // Prefer sentence boundary closest to midpoint (ignore decimals & acronyms like D.E.I.)
    const sentenceBreaks = [];
    const re = /[.!?]\s+(?=[A-Z0-9])/g;
    let m;
    while ((m = re.exec(clean)) !== null) {
      const idx = m.index + 1;
      const before = clean.slice(Math.max(0, m.index - 2), m.index + 1);
      if (/^[A-Z]\.[A-Z]$/.test(before) || /\b[A-Z]\.$/.test(before)) continue;
      sentenceBreaks.push(idx);
    }

    if (sentenceBreaks.length) {
      const mid = clean.length / 2;
      let best = sentenceBreaks[0];
      let bestDist = Math.abs(best - mid);
      sentenceBreaks.forEach((pos) => {
        const d = Math.abs(pos - mid);
        if (d < bestDist) {
          best = pos;
          bestDist = d;
        }
      });
      const a = clean.slice(0, best).replace(/;\s*$/, "").trim();
      const b = clean.slice(best).trim();
      if (a && b) return [a, b];
    }

    // Fallback for single long semicolon-separated sentence (e.g. Awards list)
    if (clean.length > 160 && clean.includes("; ")) {
      const mid = clean.length / 2;
      const semis = [];
      let pos = clean.indexOf("; ");
      while (pos !== -1) {
        semis.push(pos + 1);
        pos = clean.indexOf("; ", pos + 2);
      }
      let best = semis[0];
      let bestDist = Math.abs(best - mid);
      semis.forEach((idx) => {
        const d = Math.abs(idx - mid);
        if (d < bestDist) {
          best = idx;
          bestDist = d;
        }
      });
      const a = clean.slice(0, best).replace(/;\s*$/, "").trim();
      const b = clean.slice(best).trim();
      if (a && b) return [a, b];
    }

    return [clean];
  }

  function getOrCreateSession(thread) {
    if (!state.sessionByThread.has(thread.id)) {
      state.sessionByThread.set(thread.id, {
        messages: [{ role: "owner", text: GREETING_TEXT, showAvatar: true }],
        asked: new Set()
      });
    }
    return state.sessionByThread.get(thread.id);
  }

  function getNextThread(currentId) {
    const idx = state.threads.findIndex((t) => t.id === currentId);
    if (idx === -1 || state.threads.length <= 1) return null;
    return state.threads[(idx + 1) % state.threads.length];
  }

  function updateThreadHeaderAvatar(threadId) {
    if (!els.threadHeader) return;
    let slot = els.threadHeader.querySelector(".dm-header-avatar");
    if (!slot) {
      slot = document.createElement("div");
      slot.className = "dm-header-avatar";
      const meta = els.threadHeader.querySelector(".dm-thread-meta");
      els.threadHeader.insertBefore(slot, meta);
    }
    slot.innerHTML = renderAvatarHtml(threadId, "is-header");
  }

  function scrollMessagesToBottom(smooth) {
    if (!els.messages) return;
    const go = () => {
      if (smooth && !prefersReducedMotion()) {
        els.messages.scrollTo({ top: els.messages.scrollHeight, behavior: "smooth" });
      } else {
        els.messages.scrollTop = els.messages.scrollHeight;
      }
    };
    window.requestAnimationFrame(go);
  }

  function buildMessageEl(msg, animate) {
    const esc = window.PortfolioData.escapeHtml;

    if (msg.role === "question") {
      const wrap = document.createElement("div");
      wrap.className = "dm-row is-question" + (animate ? " is-anim" : "");
      const bubble = document.createElement("div");
      bubble.className = "dm-bubble is-question";
      bubble.textContent = msg.text;
      wrap.appendChild(bubble);
      return wrap;
    }

    const group = document.createElement("div");
    group.className = "dm-owner-block" + (animate ? " is-anim" : "");

    const row = document.createElement("div");
    row.className = "dm-row is-owner" + (msg.compactTop ? " is-grouped" : "");

    if (msg.showAvatar) {
      const av = document.createElement("span");
      av.className = "dm-msg-avatar";
      av.innerHTML = '<img src="' + esc(OWNER_AVATAR) + '" alt="Varun Dev Sharma">';
      row.appendChild(av);
    } else {
      const spacer = document.createElement("span");
      spacer.className = "dm-msg-avatar-spacer";
      spacer.setAttribute("aria-hidden", "true");
      row.appendChild(spacer);
    }

    const bubble = document.createElement("div");
    bubble.className = "dm-bubble is-owner";
    bubble.textContent = msg.text;
    row.appendChild(bubble);
    group.appendChild(row);

    if (Array.isArray(msg.links) && msg.links.length) {
      const cards = document.createElement("div");
      cards.className = "dm-link-cards";
      msg.links.forEach((l) => {
        const url = window.PortfolioData.safeUrl(l.url);
        if (!url) return;
        const a = document.createElement("a");
        a.className = "dm-link-card";
        a.href = url;
        if (!url.startsWith("mailto:")) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        }
        const host = formatLinkHost(url);
        a.innerHTML =
          '<span class="dm-link-card-text"><strong>' +
          esc(l.label) +
          "</strong>" +
          (host ? "<span>" + esc(host) + "</span>" : "") +
          "</span>" +
          EXTERNAL_ICON;
        cards.appendChild(a);
      });
      if (cards.children.length) group.appendChild(cards);
    }

    return group;
  }

  function appendTypingIndicator() {
    const esc = window.PortfolioData.escapeHtml;
    const row = document.createElement("div");
    row.className = "dm-row is-owner dm-typing-row is-anim";
    row.setAttribute("aria-label", "Varun is typing");
    row.innerHTML =
      '<span class="dm-msg-avatar"><img src="' + esc(OWNER_AVATAR) + '" alt=""></span>' +
      '<div class="dm-bubble is-owner dm-typing-bubble"><span></span><span></span><span></span></div>';
    els.messages.appendChild(row);
    scrollMessagesToBottom(true);
    return row;
  }

  function renderMessages(session) {
    els.messages.innerHTML = "";
    session.messages.forEach((msg) => {
      els.messages.appendChild(buildMessageEl(msg, false));
    });
    scrollMessagesToBottom(false);
  }

  function renderPrompts(thread, session) {
    els.prompts.innerHTML = "";
    const qaList = Array.isArray(thread.qa) ? thread.qa : [];
    const remaining = qaList
      .map((item, idx) => ({ item, idx }))
      .filter(({ idx }) => !session.asked.has(idx));

    if (remaining.length) {
      remaining.forEach(({ item, idx }) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "dm-prompt-btn";
        btn.textContent = item.q;
        btn.disabled = state.isTyping;
        btn.addEventListener("click", () => handleAskQuestion(thread, session, item, idx, btn));
        els.prompts.appendChild(btn);
      });
      return;
    }

    if (state.isTyping) return;

    const next = getNextThread(thread.id);
    if (next) {
      const nextBtn = document.createElement("button");
      nextBtn.type = "button";
      nextBtn.className = "dm-next-btn";
      nextBtn.innerHTML = "<span>Next: " + window.PortfolioData.escapeHtml(next.title) + "</span>" + NEXT_ICON;
      nextBtn.addEventListener("click", () => {
        selectThread(next.id, { pushHash: true });
      });
      els.prompts.appendChild(nextBtn);
    }
  }

  function setPromptsDisabled(disabled) {
    els.prompts.querySelectorAll(".dm-prompt-btn").forEach((btn) => {
      btn.disabled = disabled;
    });
  }

  function handleAskQuestion(thread, session, item, idx, btnEl) {
    if (state.isTyping || session.asked.has(idx)) return;
    session.asked.add(idx);

    const qMsg = { role: "question", text: item.q };
    session.messages.push(qMsg);
    els.messages.appendChild(buildMessageEl(qMsg, true));

    // Remove the asked chip immediately
    if (btnEl && btnEl.parentElement) btnEl.remove();
    scrollMessagesToBottom(true);

    const chunks = splitAnswer(item.a);
    const answerMsgs = chunks.map((text, i) => ({
      role: "owner",
      text,
      compactTop: i > 0,
      showAvatar: i === chunks.length - 1,
      links: i === chunks.length - 1 ? item.links : undefined
    }));

    const finishAnswer = () => {
      state.isTyping = false;
      state.typingTimer = null;
      const typingRow = els.messages.querySelector(".dm-typing-row");
      if (typingRow) typingRow.remove();

      answerMsgs.forEach((msg) => {
        session.messages.push(msg);
        els.messages.appendChild(buildMessageEl(msg, true));
      });
      scrollMessagesToBottom(true);
      setPromptsDisabled(false);
      renderPrompts(thread, session);
    };

    if (prefersReducedMotion()) {
      finishAnswer();
      return;
    }

    state.isTyping = true;
    setPromptsDisabled(true);
    const token = state.runToken;
    appendTypingIndicator();
    state.typingTimer = window.setTimeout(() => {
      if (!state.isOpen || state.activeId !== thread.id || state.runToken !== token) return;
      finishAnswer();
    }, TYPING_MS);
  }

  function renderInbox(animateRows) {
    const esc = window.PortfolioData.escapeHtml;
    els.threadList.innerHTML = "";
    els.threadList.classList.toggle("is-entering", Boolean(animateRows));

    state.threads.forEach((t, i) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "dm-thread-item" + (t.id === state.activeId ? " is-active" : "");
      btn.style.setProperty("--i", String(i));
      const preview = getFirstPreview(t);
      btn.innerHTML =
        renderAvatarHtml(t.id, "is-row") +
        '<span class="dm-row-text">' +
        "<strong>" + esc(t.title) + "</strong>" +
        '<span class="dm-row-preview">' + esc(preview) + "</span>" +
        "</span>";
      btn.addEventListener("click", () => selectThread(t.id, { pushHash: true }));
      els.threadList.appendChild(btn);
    });
  }

  function selectThread(threadId, opts = {}) {
    clearTyping();
    const thread = state.threadsById.get(threadId) || state.threads[0];
    if (!thread) return;
    state.activeId = thread.id;

    els.shell.classList.remove("view-inbox");
    els.shell.classList.add("view-thread");
    els.threadTitle.textContent = thread.title;
    updateThreadHeaderAvatar(thread.id);

    // Update active highlight without replaying stagger animation
    els.threadList.classList.remove("is-entering");
    els.threadList.querySelectorAll(".dm-thread-item").forEach((el, i) => {
      const t = state.threads[i];
      el.classList.toggle("is-active", Boolean(t && t.id === thread.id));
    });

    const session = getOrCreateSession(thread);
    renderMessages(session);
    renderPrompts(thread, session);

    if (opts.pushHash && history.replaceState) {
      history.replaceState({ modal: "dm", id: thread.id }, "", "#dm/" + encodeURIComponent(thread.id));
    }
  }

  function showInbox(animateRows = false) {
    clearTyping();
    els.shell.classList.remove("view-thread");
    els.shell.classList.add("view-inbox");
    if (!els.threadList.children.length || animateRows) {
      renderInbox(animateRows);
    }
  }

  function triggerPanelEnter() {
    els.overlay.classList.remove("is-entering");
    els.shell.classList.remove("is-entering");
    void els.shell.offsetWidth;
    els.overlay.classList.add("is-entering");
    els.shell.classList.add("is-entering");
  }

  function openInbox() {
    if (!state.threads.length) return;
    const wasOpen = state.isOpen;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState && !wasOpen) {
      history.pushState({ modal: "dm" }, "", "#dm");
    }
    renderInbox(!wasOpen);
    if (!wasOpen) triggerPanelEnter();

    if (window.innerWidth <= 768) showInbox(!wasOpen);
    else selectThread(state.activeId || state.threads[0].id);
  }

  function openThread(threadId) {
    if (!state.threads.length) return;
    const wasOpen = state.isOpen;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState && !wasOpen) {
      history.pushState({ modal: "dm", id: threadId }, "", "#dm/" + encodeURIComponent(threadId));
    }
    renderInbox(!wasOpen);
    if (!wasOpen) triggerPanelEnter();
    selectThread(threadId);
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    clearTyping();
    state.isOpen = false;
    els.overlay.hidden = true;
    els.overlay.classList.remove("is-entering");
    els.shell.classList.remove("is-entering");
    document.body.classList.remove("modal-open");
    if (!fromPopState && typeof state.onCloseHash === "function") state.onCloseHash();
  }

  function init(options) {
    cacheElements();
    state.threads = Array.isArray(options.threads) ? options.threads : [];
    state.threadsById = options.threadsById || new Map();
    state.onCloseHash = options.onCloseHash || null;
    if (window.matchMedia) {
      state.reduceMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    }

    els.closeInboxBtn.addEventListener("click", () => close());
    els.closeThreadBtn.addEventListener("click", () => close());
    els.backBtn.addEventListener("click", () => {
      if (window.innerWidth <= 768) showInbox(false);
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
