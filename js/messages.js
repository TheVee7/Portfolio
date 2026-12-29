/* ==========================================================================
   messages.js — Full pre-written story cards sent on thread open.
   No questions to tap first. Component order:
     headline bubble, role/date/status card, number cards,
     one bubble per section with a bold label, real image if any,
     link cards, "Next" button.
   Shows typing dots once, then reveals components 150ms apart.
   Tap anywhere on the thread body to show all immediately.
   Starts scrolled to the top. Zero animation with prefers-reduced-motion.
   ========================================================================== */

(function () {
  "use strict";

  const OWNER_AVATAR = "./assets/images/profile-photo.jpg";
  const TYPING_MS = 480;
  const STAGGER_MS = 150;

  const ICONS = {
    user: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5.5 19.5c0-3.4 2.9-5.5 6.5-5.5s6.5 2.1 6.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    compass: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="15.5,8.5 13.5,13.5 8.5,15.5 10.5,10.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    pi: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 7.5h15M9.2 7.5v9.8c0 1.3-.5 2.2-1.4 2.2M15.2 7.5v8.6c0 1.8.6 2.8 2 2.8.8 0 1.4-.3 1.9-.8" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    chart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 19.5h15M7.5 16v-4.5M12 16V7.5M16.5 16v-6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    leaf: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 19c0-7.5 5-13 13-13 0 8-5.5 13-13 13Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M6 19l6.5-6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    building: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="4" width="14" height="16" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 8.5h2M13 8.5h2M9 12.5h2M13 12.5h2M10.5 20v-4h3v4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    users: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8.5" r="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3.5 19c0-3 2.5-4.8 5.5-4.8s5.5 1.8 5.5 4.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="16.5" cy="9.5" r="2.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16.5 14.3c2.1 0 3.8 1.2 4 3.7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    medal: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9.5" r="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 14l-1.5 6.5L12 18l4.5 2.5L15 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
  };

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
    onOpen: null,
    onClose: null,
    timers: [],
    pendingEls: [],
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
      backBtn: document.getElementById("dm-back-btn"),
      closeInboxBtn: document.getElementById("dm-close-inbox-btn"),
      closeThreadBtn: document.getElementById("dm-close-thread-btn")
    };
  }

  function clearPending() {
    state.timers.forEach((id) => window.clearTimeout(id));
    state.timers = [];
    state.runToken += 1;
    state.pendingEls = [];
    const typing = els.messages && els.messages.querySelector(".dm-typing-row");
    if (typing) typing.remove();
    const hint = els.messages && els.messages.querySelector(".dm-skip-hint");
    if (hint) hint.remove();
  }

  function revealAllPending() {
    if (!state.pendingEls.length && !(els.messages && els.messages.querySelector(".dm-typing-row"))) return;
    const queue = state.pendingEls.slice();
    clearPending();
    queue.forEach((node) => {
      node.classList.remove("is-anim");
      els.messages.appendChild(node);
    });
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

  function buildOwnerRow(innerEl, showAvatar, grouped) {
    const esc = window.PortfolioData.escapeHtml;
    const row = document.createElement("div");
    row.className = "dm-row is-owner dm-card-item" + (grouped ? " is-grouped" : "");
    if (showAvatar) {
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
    row.appendChild(innerEl);
    return row;
  }

  function buildThreadComponents(thread) {
    const esc = window.PortfolioData.escapeHtml;
    const components = [];
    const sections = Array.isArray(thread.sections) ? thread.sections : [];

    // 1. Headline bubble
    if (thread.headline) {
      const bubble = document.createElement("div");
      bubble.className = "dm-bubble is-owner dm-headline-bubble";
      bubble.textContent = thread.headline;
      components.push(buildOwnerRow(bubble, true, false));
    }

    // 2. Role / date / status card (supports single-line summary or Role/Dates/Status grid)
    if (thread.meta && thread.meta.summary) {
      const card = document.createElement("div");
      card.className = "dm-meta-card dm-meta-summary dm-card-item";
      card.textContent = thread.meta.summary;
      components.push(card);
    } else if (thread.meta && (thread.meta.role || thread.meta.dates || thread.meta.status)) {
      const card = document.createElement("div");
      card.className = "dm-meta-card dm-card-item";
      const items = [
        ["Role", thread.meta.role],
        ["Dates", thread.meta.dates],
        ["Status", thread.meta.status]
      ].filter((pair) => pair[1]);
      card.innerHTML = items
        .map(([k, v]) => '<div class="dm-meta-cell"><span class="dm-meta-key">' + esc(k) + '</span><strong>' + esc(v) + "</strong></div>")
        .join("");
      components.push(card);
    }

    // 3. Number cards
    if (Array.isArray(thread.numbers) && thread.numbers.length) {
      const row = document.createElement("div");
      row.className = "dm-numbers-row dm-card-item";
      row.innerHTML = thread.numbers
        .map(
          (n) =>
            '<div class="dm-number-card"><span class="dm-number-val">' +
            esc(n.value) +
            '</span><span class="dm-number-lbl">' +
            esc(n.label) +
            "</span></div>"
        )
        .join("");
      components.push(row);
    }

    // 4. One bubble per section with a bold label (or bold label + small cards list)
    sections.forEach((sec, idx) => {
      if (Array.isArray(sec.cards) && sec.cards.length) {
        const lbl = document.createElement("div");
        lbl.className = "dm-calls-label dm-card-item";
        lbl.textContent = sec.label;
        components.push(lbl);

        sec.cards.forEach((cardText) => {
          const card = document.createElement("div");
          card.className = "dm-mini-card dm-card-item";
          card.textContent = cardText;
          components.push(card);
        });
        return;
      }

      const bubble = document.createElement("div");
      bubble.className = "dm-bubble is-owner dm-section-bubble";
      const lbl = document.createElement("strong");
      lbl.className = "dm-section-label";
      lbl.textContent = sec.label;
      bubble.appendChild(lbl);
      const body = document.createElement("span");
      body.textContent = sec.text;
      bubble.appendChild(body);
      const nextIsCards = sections[idx + 1] && Array.isArray(sections[idx + 1].cards);
      const prevIsCards = idx > 0 && Array.isArray(sections[idx - 1].cards);
      const isLast = idx === sections.length - 1 || nextIsCards;
      components.push(buildOwnerRow(bubble, isLast, idx > 0 && !prevIsCards));
    });

    // 5. Real image if any
    if (thread.image && thread.image.src) {
      const imgUrl = window.PortfolioData.safeUrl(thread.image.src);
      if (imgUrl) {
        const fig = document.createElement("figure");
        fig.className = "dm-image-card dm-card-item";
        fig.innerHTML = '<img src="' + esc(imgUrl) + '" alt="' + esc(thread.image.alt || thread.title) + '">';
        components.push(fig);
      }
    }

    // 5b. Optional intro bubble before link cards
    if (thread.preLinksText) {
      const preBubble = document.createElement("div");
      preBubble.className = "dm-bubble is-owner dm-prelinks-bubble";
      preBubble.textContent = thread.preLinksText;
      components.push(buildOwnerRow(preBubble, true, false));
    }

    // 6. Link cards
    if (Array.isArray(thread.links) && thread.links.length) {
      const cards = document.createElement("div");
      cards.className = "dm-link-cards dm-card-item";
      thread.links.forEach((l) => {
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
      if (cards.children.length) components.push(cards);
    }

    // 7. "Next" button
    const next = getNextThread(thread.id);
    if (next) {
      const wrap = document.createElement("div");
      wrap.className = "dm-next-wrap dm-card-item";
      const nextBtn = document.createElement("button");
      nextBtn.type = "button";
      nextBtn.className = "dm-next-btn";
      nextBtn.innerHTML = "<span>Next: " + esc(next.title) + "</span>" + NEXT_ICON;
      nextBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        selectThread(next.id, { pushHash: true });
      });
      wrap.appendChild(nextBtn);
      components.push(wrap);
    }

    return components;
  }

  function createTypingIndicator() {
    const esc = window.PortfolioData.escapeHtml;
    const row = document.createElement("div");
    row.className = "dm-row is-owner dm-typing-row";
    row.setAttribute("aria-label", "Loading story");
    row.innerHTML =
      '<span class="dm-msg-avatar"><img src="' + esc(OWNER_AVATAR) + '" alt=""></span>' +
      '<div class="dm-bubble is-owner dm-typing-bubble"><span></span><span></span><span></span></div>';
    return row;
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
      const preview = t.headline || t.subtitle || "";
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
    clearPending();
    const thread = state.threadsById.get(threadId) || state.threads[0];
    if (!thread) return;
    state.activeId = thread.id;

    els.shell.classList.remove("view-inbox");
    els.shell.classList.add("view-thread");
    els.threadTitle.textContent = thread.title;
    updateThreadHeaderAvatar(thread.id);

    // Update active row highlight without replaying stagger animation
    els.threadList.classList.remove("is-entering");
    els.threadList.querySelectorAll(".dm-thread-item").forEach((el, i) => {
      const t = state.threads[i];
      el.classList.toggle("is-active", Boolean(t && t.id === thread.id));
    });

    els.messages.innerHTML = "";
    els.messages.scrollTop = 0;

    const components = buildThreadComponents(thread);

    if (prefersReducedMotion()) {
      components.forEach((el) => els.messages.appendChild(el));
      els.messages.scrollTop = 0;
      return;
    }

    const token = state.runToken;
    state.pendingEls = components.slice();
    const typing = createTypingIndicator();
    els.messages.appendChild(typing);
    const skipHint = document.createElement("p");
    skipHint.className = "dm-skip-hint";
    skipHint.textContent = "Tap anywhere to show all";
    els.messages.appendChild(skipHint);

    const startTimer = window.setTimeout(() => {
      if (!state.isOpen || state.activeId !== thread.id || state.runToken !== token) return;
      if (typing.parentElement) typing.remove();

      components.forEach((node, idx) => {
        const t = window.setTimeout(() => {
          if (!state.isOpen || state.activeId !== thread.id || state.runToken !== token) return;
          node.classList.add("is-anim");
          if (skipHint.parentElement) els.messages.insertBefore(node, skipHint);
          else els.messages.appendChild(node);
          const pos = state.pendingEls.indexOf(node);
          if (pos !== -1) state.pendingEls.splice(pos, 1);
          if (!state.pendingEls.length && skipHint.parentElement) skipHint.remove();
        }, idx * STAGGER_MS);
        state.timers.push(t);
      });
    }, TYPING_MS);

    state.timers.push(startTimer);

    if (opts.pushHash && history.replaceState) {
      history.replaceState({ modal: "dm", id: thread.id }, "", "#dm/" + encodeURIComponent(thread.id));
    }
  }

  function showInbox(animateRows = false) {
    clearPending();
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
    if (!wasOpen && typeof state.onOpen === "function") state.onOpen(els.overlay);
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
    if (!wasOpen && typeof state.onOpen === "function") state.onOpen(els.overlay);
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    clearPending();
    state.isOpen = false;
    els.overlay.hidden = true;
    els.overlay.classList.remove("is-entering");
    els.shell.classList.remove("is-entering");
    document.body.classList.remove("modal-open");
    if (typeof state.onClose === "function") state.onClose();
    if (!fromPopState && typeof state.onCloseHash === "function") state.onCloseHash();
  }

  function init(options) {
    cacheElements();
    state.threads = Array.isArray(options.threads) ? options.threads : [];
    state.threadsById = options.threadsById || new Map();
    state.onCloseHash = options.onCloseHash || null;
    state.onOpen = options.onOpen || null;
    state.onClose = options.onClose || null;
    if (window.matchMedia) {
      state.reduceMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    }

    // Tap anywhere inside the message area (except links/buttons) reveals all remaining components immediately
    els.messages.addEventListener("click", (e) => {
      if (e.target.closest("a, button")) return;
      revealAllPending();
    });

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
