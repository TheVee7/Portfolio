/* ==========================================================================
   app.js — Clean Instagram Portfolio Controller
   - Single-request data loading via data/portfolio.json
   - 9-post pinned grid + multi-image carousel in post modal
   - Multi-word keyboard-navigable search indexing all sections & agentDetails
   - Focus trapping and focus restoration across modals, stories, DMs, search
   - Back button closes post / story / DM via pushState + popstate
   ========================================================================== */

(function () {
  "use strict";

  const SEEN_KEY = "portfolio_seen_stories_v2";
  const FOCUSABLE_SEL =
    'a[href]:not([hidden]), button:not([disabled]):not([hidden]), input:not([disabled]):not([hidden]), select:not([disabled]):not([hidden]), textarea:not([disabled]):not([hidden]), summary, [tabindex]:not([tabindex="-1"]):not([hidden])';

  const state = {
    data: null,
    activeTab: "posts",
    activePostIndex: -1,
    activeMediaIndex: 0,
    seenDecks: new Set(),
    toastTimer: null,
    trapContainer: null,
    returnFocusEl: null
  };

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    window.clearTimeout(state.toastTimer);
    state.toastTimer = window.setTimeout(() => {
      el.hidden = true;
    }, 2200);
  }

  function restoreTabHash() {
    if (history.replaceState) {
      history.replaceState(null, "", "#tab/" + state.activeTab);
    }
  }

  function setActiveNav(key) {
    document.querySelectorAll(".snav-btn, .mnav-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.nav === key);
    });
  }

  /* ---------------------- Focus Trap & Restore ---------------------- */
  function getFocusable(container) {
    if (!container) return [];
    return Array.from(container.querySelectorAll(FOCUSABLE_SEL)).filter(
      (el) => el.offsetParent !== null && !el.closest("[hidden]")
    );
  }

  function activateFocusTrap(container, focusFirst = true) {
    if (!container) return;
    if (!state.trapContainer) {
      state.returnFocusEl = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    }
    state.trapContainer = container;
    if (focusFirst) {
      window.setTimeout(() => {
        if (state.trapContainer !== container) return;
        const focusables = getFocusable(container);
        if (focusables.length) focusables[0].focus({ preventScroll: true });
      }, 30);
    }
  }

  function releaseFocusTrap() {
    const prev = state.returnFocusEl;
    state.trapContainer = null;
    state.returnFocusEl = null;
    if (prev && document.contains(prev) && typeof prev.focus === "function") {
      window.setTimeout(() => prev.focus({ preventScroll: true }), 10);
    }
  }

  function handleTrapKeydown(event) {
    if (event.key !== "Tab" || !state.trapContainer || state.trapContainer.hidden) return;
    const focusables = getFocusable(state.trapContainer);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    } else if (!state.trapContainer.contains(document.activeElement)) {
      event.preventDefault();
      first.focus();
    }
  }

  function switchTab(tabName, updateHash = true) {
    const valid = ["posts", "experience", "about"];
    const target = valid.includes(tabName) ? tabName : "posts";
    state.activeTab = target;

    document.querySelectorAll(".tab-btn").forEach((btn) => {
      const active = btn.dataset.tab === target;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });

    document.querySelectorAll(".tab-panel").forEach((panel) => {
      const active = panel.id === "panel-" + target;
      panel.classList.toggle("is-active", active);
    });

    setActiveNav(target === "about" ? "profile" : "home");
    if (updateHash && history.replaceState) {
      history.replaceState(null, "", "#tab/" + target);
    }
  }

  function toggleSearchDrawer(forceOpen) {
    const drawer = document.getElementById("search-drawer");
    const btn = document.getElementById("sidebar-search-btn");
    const input = document.getElementById("ig-search-input");
    if (!drawer) return;
    const willOpen = typeof forceOpen === "boolean" ? forceOpen : drawer.hidden;
    if (willOpen === !drawer.hidden) return;
    drawer.hidden = !willOpen;
    document.body.classList.toggle("search-open", willOpen);
    if (btn) btn.setAttribute("aria-expanded", String(willOpen));
    if (willOpen) {
      activateFocusTrap(drawer, false);
      if (input) window.setTimeout(() => input.focus({ preventScroll: true }), 40);
    } else if (state.trapContainer === drawer) {
      releaseFocusTrap();
    }
  }

  /* ---------------------- Post View Modal & Carousel ---------------------- */
  function getPostMediaList(post) {
    if (Array.isArray(post.media) && post.media.length) return post.media;
    if (post.modalImage) return [{ src: post.modalImage, alt: post.title, caption: "" }];
    return [];
  }

  function renderPostMedia(post) {
    const mediaList = getPostMediaList(post);
    const imgEl = document.getElementById("post-modal-img");
    const solidEl = document.getElementById("post-modal-solid");
    const prevBtn = document.getElementById("post-media-prev");
    const nextBtn = document.getElementById("post-media-next");
    const dotsEl = document.getElementById("post-media-dots");
    const capEl = document.getElementById("post-media-caption");

    if (!mediaList.length) {
      imgEl.hidden = true;
      prevBtn.hidden = true;
      nextBtn.hidden = true;
      dotsEl.hidden = true;
      capEl.hidden = true;
      solidEl.hidden = false;
      solidEl.style.background = post.color || "#1F4FD8";
      document.getElementById("post-modal-solid-title").textContent = post.title;
      document.getElementById("post-modal-solid-problem").textContent = post.problemLine;
      return;
    }

    if (state.activeMediaIndex < 0) state.activeMediaIndex = mediaList.length - 1;
    if (state.activeMediaIndex >= mediaList.length) state.activeMediaIndex = 0;
    const active = mediaList[state.activeMediaIndex];

    solidEl.hidden = true;
    imgEl.hidden = false;
    imgEl.src = active.src;
    imgEl.alt = active.alt || post.title;

    if (active.caption && mediaList.length > 1) {
      capEl.textContent = active.caption;
      capEl.hidden = false;
    } else {
      capEl.hidden = true;
    }

    const multi = mediaList.length > 1;
    prevBtn.hidden = !multi;
    nextBtn.hidden = !multi;
    dotsEl.hidden = !multi;
    dotsEl.innerHTML = "";
    if (multi) {
      mediaList.forEach((_, idx) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "media-dot" + (idx === state.activeMediaIndex ? " is-active" : "");
        dot.setAttribute("role", "tab");
        dot.setAttribute("aria-selected", String(idx === state.activeMediaIndex));
        dot.setAttribute("aria-label", "Photo " + (idx + 1) + " of " + mediaList.length);
        dot.addEventListener("click", (e) => {
          e.stopPropagation();
          state.activeMediaIndex = idx;
          renderPostMedia(post);
        });
        dotsEl.appendChild(dot);
      });
    }
  }

  function renderPostModal() {
    const post = state.data.posts[state.activePostIndex];
    if (!post) return;
    const esc = window.PortfolioData.escapeHtml;

    state.activeMediaIndex = 0;
    renderPostMedia(post);

    document.getElementById("post-modal-subtitle").textContent = post.subtitle || "";
    document.getElementById("post-modal-title").textContent = post.title;

    const parts = [];
    if (post.summary) parts.push("<p>" + esc(post.summary) + "</p>");
    if (post.problem) parts.push("<p><strong>Problem</strong><br>" + esc(post.problem) + "</p>");
    if (Array.isArray(post.whatIDid) && post.whatIDid.length) {
      parts.push("<p><strong>What I did</strong></p>");
      if (post.whatIDid.length === 1) {
        parts.push("<p>" + esc(post.whatIDid[0]) + "</p>");
      } else {
        parts.push('<ul class="cap-list">' + post.whatIDid.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>");
      }
    }
    if (Array.isArray(post.result) && post.result.length) {
      parts.push("<p><strong>Result</strong></p>");
      if (post.result.length === 1) {
        parts.push("<p>" + esc(post.result[0]) + "</p>");
      } else {
        parts.push('<ul class="cap-list">' + post.result.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>");
      }
    }
    if (Array.isArray(post.planned) && post.planned.length) {
      parts.push("<p><strong>Planned (not built)</strong><br>" + esc(post.planned.join(" ")) + "</p>");
    }
    if (post.storyNote) {
      parts.push("<p>" + esc(post.storyNote) + "</p>");
    }

    const links = [];
    (Array.isArray(post.links) ? post.links : []).forEach((pl) => {
      const url = window.PortfolioData.safeUrl(pl.url);
      if (url) {
        links.push('<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(pl.label) + "</a>");
      }
    });
    if (links.length) {
      parts.push("<p><strong>Links</strong><br>" + links.join(" · ") + "</p>");
    }

    document.getElementById("post-modal-caption").innerHTML = parts.join("");

    const csLink = document.getElementById("post-case-study-link");
    if (post.caseStudy) {
      csLink.href = post.caseStudy;
      csLink.hidden = false;
    } else {
      csLink.hidden = true;
    }

    document.getElementById("post-message-btn").dataset.conv = post.conversationId || "conv-about";
  }

  function openPostModal(index, pushHistory = true) {
    if (index < 0 || index >= state.data.posts.length) return;
    const modal = document.getElementById("post-modal");
    const wasHidden = modal.hidden;
    state.activePostIndex = index;
    const post = state.data.posts[index];

    modal.hidden = false;
    document.body.classList.add("modal-open");
    renderPostModal();
    if (wasHidden) activateFocusTrap(modal, true);

    if (pushHistory && history.pushState) {
      history.pushState({ modal: "post", id: post.id }, "", "#post/" + encodeURIComponent(post.id));
    }
  }

  function closePostModal(fromPopState = false) {
    const modal = document.getElementById("post-modal");
    if (modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    if (state.trapContainer === modal) releaseFocusTrap();
    if (!fromPopState) restoreTabHash();
  }

  function navigatePost(step) {
    const total = state.data.posts.length;
    state.activePostIndex = (state.activePostIndex + step + total) % total;
    const post = state.data.posts[state.activePostIndex];
    renderPostModal();
    if (history.replaceState) {
      history.replaceState({ modal: "post", id: post.id }, "", "#post/" + encodeURIComponent(post.id));
    }
  }

  /* ---------------------- Bind DOM Interactions ---------------------- */
  function bindPostsGrid() {
    document.querySelectorAll("#posts-grid .post-tile").forEach((tile) => {
      tile.addEventListener("click", (event) => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        const postId = tile.dataset.postId;
        const idx = state.data.posts.findIndex((p) => p.id === postId);
        if (idx >= 0) openPostModal(idx, true);
      });
    });
  }

  function bindHighlights() {
    document.querySelectorAll("#highlights-track .highlight-btn").forEach((btn) => {
      const deckId = btn.dataset.deckId;
      if (state.seenDecks.has(deckId)) btn.classList.add("is-seen");
      btn.addEventListener("click", (event) => {
        event.preventDefault();
        window.PortfolioStories.open(deckId);
      });
    });

    const avatarBtn = document.getElementById("avatar-story-btn");
    if (avatarBtn) {
      avatarBtn.addEventListener("click", () => window.PortfolioStories.open("about"));
    }
  }

  function buildSearchIndex() {
    const index = [];
    const postById = new Map();
    state.data.posts.forEach((p, idx) => {
      postById.set(p.id, idx);
      index.push({
        title: p.title,
        sub: p.problemLine || p.subtitle,
        keys: [p.title, p.problemLine, p.subtitle, p.summary, p.problem]
          .concat(p.whatIDid || [], p.result || [], p.planned || [])
          .join(" ")
          .toLowerCase(),
        run: () => openPostModal(idx, true)
      });
    });

    (state.data.projects.items || []).forEach((p) => {
      if (postById.has(p.slug)) {
        // Attach agentDetails & skills to existing post search entry so nothing is missed
        const existing = index[postById.get(p.slug)];
        existing.keys += " " + (p.agentDetails || []).concat(p.skills || [], [p.status || "", p.role || ""]).join(" ").toLowerCase();
        return;
      }
      index.push({
        title: p.shortTitle || p.title,
        sub: "Case study · " + (p.category || p.status || "Project"),
        keys: [p.title, p.shortTitle, p.summary, p.problem, p.role, p.category, p.status]
          .concat(p.whatIDid || [], p.result || [], p.agentDetails || [], p.skills || [])
          .join(" ")
          .toLowerCase(),
        run: () => {
          window.location.href = "./projects/" + encodeURIComponent(p.slug) + "/";
        }
      });
    });

    (state.data.experience.items || []).forEach((e) => {
      index.push({
        title: e.displayTitle || (e.role + " — " + e.organization),
        sub: "Experience",
        keys: [e.displayTitle || "", e.role, e.organization, e.location || "", e.type || "", e.headline || "", e.summary, e.problem || ""]
          .concat(e.highlights || [], e.agentDetails || [], e.skills || [])
          .join(" ")
          .toLowerCase(),
        run: () => switchTab("experience")
      });
    });

    const seenSkills = new Set();
    (state.data.skills.groups || []).forEach((g) => {
      (g.items || []).forEach((sk) => {
        const key = sk.toLowerCase();
        if (seenSkills.has(key)) return;
        seenSkills.add(key);
        index.push({
          title: sk,
          sub: "Skill · " + g.name,
          keys: (sk + " " + g.name).toLowerCase(),
          run: () => switchTab("about")
        });
      });
    });
    (state.data.skills.categories || []).forEach((c) => {
      (c.items || []).forEach((obj) => {
        const sk = obj && obj.name ? obj.name : "";
        const key = sk.toLowerCase();
        if (!sk || seenSkills.has(key)) return;
        seenSkills.add(key);
        index.push({
          title: sk,
          sub: "Skill · " + c.name,
          keys: (sk + " " + c.name).toLowerCase(),
          run: () => switchTab("about")
        });
      });
    });

    (state.data.education.items || []).forEach((ed) => {
      index.push({
        title: ed.degree,
        sub: "Education · " + ed.institution,
        keys: [ed.degree, ed.institution, ed.grade || "", ed.startDate || "", ed.endDate || ""].join(" ").toLowerCase(),
        run: () => switchTab("about")
      });
    });

    (state.data.achievements.items || []).forEach((a) => {
      if (String(a.category || "").toLowerCase() === "volunteering") return;
      index.push({
        title: a.title,
        sub: "Award · " + a.issuer,
        keys: [a.title, a.issuer, a.date, a.summary || "", a.detail || ""].join(" ").toLowerCase(),
        run: () => switchTab("about")
      });
    });

    (state.data.competitions.items || []).forEach((c) => {
      index.push({
        title: c.name,
        sub: c.placement + " · " + c.organizer,
        keys: [c.name, c.placement, c.organizer, c.summary || "", c.date || ""].join(" ").toLowerCase(),
        run: () => switchTab("about")
      });
    });

    (state.data.profile.quickFacts || []).forEach((qf) => {
      index.push({
        title: qf.label,
        sub: qf.value,
        keys: (qf.label + " " + qf.value).toLowerCase(),
        run: () => switchTab("about")
      });
    });

    return index;
  }

  function bindSearch() {
    const input = document.getElementById("ig-search-input");
    const clearBtn = document.getElementById("ig-search-clear");
    const resultsEl = document.getElementById("ig-search-results");
    const closeBtn = document.getElementById("search-drawer-close");
    if (!input || !resultsEl) return;

    const esc = window.PortfolioData.escapeHtml;
    const defaultHint = '<p class="search-hint">Try: GradRight SQL, Compost360 KNN, Chess Lens, A/B testing.</p>';
    const index = buildSearchIndex();
    let currentMatches = [];
    let activeIdx = -1;

    function updateActiveOption(nextIdx) {
      const options = resultsEl.querySelectorAll(".search-result-item");
      if (!options.length) {
        activeIdx = -1;
        input.removeAttribute("aria-activedescendant");
        return;
      }
      activeIdx = (nextIdx + options.length) % options.length;
      options.forEach((opt, i) => {
        const selected = i === activeIdx;
        opt.classList.toggle("is-selected", selected);
        opt.setAttribute("aria-selected", String(selected));
        if (selected) {
          input.setAttribute("aria-activedescendant", opt.id);
          opt.scrollIntoView({ block: "nearest" });
        }
      });
    }

    function resetSearch() {
      input.value = "";
      if (clearBtn) clearBtn.hidden = true;
      currentMatches = [];
      activeIdx = -1;
      input.removeAttribute("aria-activedescendant");
      resultsEl.innerHTML = defaultHint;
    }

    function executeMatch(m) {
      toggleSearchDrawer(false);
      resetSearch();
      m.run();
    }

    function renderResults() {
      const raw = input.value.trim();
      if (clearBtn) clearBtn.hidden = !raw;
      if (!raw) {
        currentMatches = [];
        activeIdx = -1;
        input.removeAttribute("aria-activedescendant");
        resultsEl.innerHTML = defaultHint;
        return;
      }
      const tokens = raw.toLowerCase().split(/\s+/).filter(Boolean);
      currentMatches = index
        .filter((item) => tokens.every((tok) => item.keys.includes(tok)))
        .slice(0, 12);
      activeIdx = -1;
      input.removeAttribute("aria-activedescendant");
      resultsEl.innerHTML = "";
      if (!currentMatches.length) {
        resultsEl.innerHTML = '<p class="search-empty">No results for "' + esc(raw) + '".</p>';
        return;
      }
      currentMatches.forEach((m, i) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.id = "search-opt-" + i;
        btn.className = "search-result-item";
        btn.setAttribute("role", "option");
        btn.setAttribute("aria-selected", "false");
        btn.innerHTML = "<strong>" + esc(m.title) + "</strong><span>" + esc(m.sub) + "</span>";
        btn.addEventListener("click", () => executeMatch(m));
        resultsEl.appendChild(btn);
      });
    }

    if (closeBtn) closeBtn.addEventListener("click", () => toggleSearchDrawer(false));
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        resetSearch();
        input.focus();
      });
    }
    input.addEventListener("input", renderResults);
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown" && currentMatches.length) {
        e.preventDefault();
        updateActiveOption(activeIdx + 1);
      } else if (e.key === "ArrowUp" && currentMatches.length) {
        e.preventDefault();
        updateActiveOption(activeIdx <= 0 ? currentMatches.length - 1 : activeIdx - 1);
      } else if (e.key === "Enter" && currentMatches.length) {
        e.preventDefault();
        executeMatch(currentMatches[activeIdx >= 0 ? activeIdx : 0]);
      }
    });
  }

  function handleNav(action) {
    if (action !== "search") toggleSearchDrawer(false);
    if (action === "home") {
      switchTab("posts");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else if (action === "search") {
      toggleSearchDrawer();
    } else if (action === "messages") {
      window.PortfolioMessages.openInbox();
    } else if (action === "profile") {
      switchTab("about");
      document.querySelector(".tabs-section").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function handleHashRoute(fromPopState = false) {
    const raw = (window.location.hash || "").replace(/^#/, "");
    const parts = raw.split("/");
    const kind = parts[0];
    const id = decodeURIComponent(parts.slice(1).join("/") || "");

    if (kind === "post" && id) {
      const idx = state.data.posts.findIndex((p) => p.id === id);
      if (idx >= 0) openPostModal(idx, false);
      return;
    }
    if (kind === "story" && id) {
      window.PortfolioStories.open(id);
      return;
    }
    if (kind === "dm") {
      if (id) window.PortfolioMessages.openThread(id);
      else window.PortfolioMessages.openInbox();
      return;
    }

    closePostModal(fromPopState);
    window.PortfolioStories.close(fromPopState);
    window.PortfolioMessages.close(fromPopState);

    if (kind === "tab" && id) {
      switchTab(id, false);
    }
  }

  async function bootstrap() {
    state.seenDecks = new Set(window.PortfolioData.readStorage(SEEN_KEY, []));
    try {
      const data = await window.PortfolioData.loadAll();
      state.data = data;

      window.PortfolioMessages.init({
        threads: data.threads,
        threadsById: data.threadsById,
        onCloseHash: restoreTabHash,
        onOpen: (el) => activateFocusTrap(el, true),
        onClose: releaseFocusTrap
      });

      window.PortfolioStories.init({
        decks: data.decks,
        onSeenDeck: (deckId) => {
          state.seenDecks.add(deckId);
          window.PortfolioData.writeStorage(SEEN_KEY, Array.from(state.seenDecks));
          const btn = document.querySelector('.highlight-btn[data-deck-id="' + deckId + '"]');
          if (btn) btn.classList.add("is-seen");
        },
        onOpenDm: (dmId) => {
          window.PortfolioMessages.openThread(dmId);
        },
        onCloseHash: restoreTabHash,
        onOpen: (el) => activateFocusTrap(el, true),
        onClose: releaseFocusTrap
      });

      document.querySelectorAll(".tab-btn").forEach((btn) => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
      });

      document.querySelectorAll("[data-nav]").forEach((btn) => {
        btn.addEventListener("click", (e) => {
          if (btn.tagName === "A") e.preventDefault();
          handleNav(btn.dataset.nav);
        });
      });

      ["btn-open-dm", "btn-open-dm-mobile"].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.addEventListener("click", () => window.PortfolioMessages.openInbox());
      });

      document.getElementById("post-close-btn").addEventListener("click", () => closePostModal());
      document.getElementById("post-prev-btn").addEventListener("click", () => navigatePost(-1));
      document.getElementById("post-next-btn").addEventListener("click", () => navigatePost(1));
      document.getElementById("post-media-prev").addEventListener("click", (e) => {
        e.stopPropagation();
        const post = state.data.posts[state.activePostIndex];
        if (!post) return;
        state.activeMediaIndex -= 1;
        renderPostMedia(post);
      });
      document.getElementById("post-media-next").addEventListener("click", (e) => {
        e.stopPropagation();
        const post = state.data.posts[state.activePostIndex];
        if (!post) return;
        state.activeMediaIndex += 1;
        renderPostMedia(post);
      });
      document.getElementById("post-modal").addEventListener("click", (e) => {
        if (e.target === e.currentTarget) closePostModal();
      });

      document.getElementById("post-copy-link-btn").addEventListener("click", () => {
        const url = window.location.href;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(
            () => showToast("Post link copied"),
            () => showToast("Link ready in address bar")
          );
        } else {
          showToast("Link ready in address bar");
        }
      });

      document.getElementById("post-message-btn").addEventListener("click", (e) => {
        const convId = e.currentTarget.dataset.conv || "conv-about";
        closePostModal(true);
        window.PortfolioMessages.openThread(convId);
      });

      document.addEventListener("keydown", (e) => {
        handleTrapKeydown(e);
        const postModal = document.getElementById("post-modal");
        if (!postModal.hidden) {
          if (e.key === "Escape") closePostModal();
          else if (e.key === "ArrowLeft") navigatePost(-1);
          else if (e.key === "ArrowRight") navigatePost(1);
        } else if (e.key === "Escape" && document.body.classList.contains("search-open")) {
          toggleSearchDrawer(false);
        }
      });

      window.addEventListener("popstate", () => handleHashRoute(true));

      bindPostsGrid();
      bindHighlights();
      bindSearch();
      handleHashRoute(false);
    } catch (error) {
      const banner = document.getElementById("error-banner");
      if (banner) {
        banner.hidden = false;
        banner.textContent = "Interactive modals need HTTP preview; all portfolio text is still readable below.";
      }
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
