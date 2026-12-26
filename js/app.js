/* ==========================================================================
   app.js — Clean Instagram Portfolio Controller
   - 9-post pinned grid (direct links + popup view)
   - Back button closes post / story / DM via pushState + popstate
   - 4 unique nav destinations: Home, Search, Messages, Profile
   - 3 tabs: Posts, Experience, About
   - Zero fake counts, badges, stickers, or cartoon SVGs
   ========================================================================== */

(function () {
  "use strict";

  const SEEN_KEY = "portfolio_seen_stories_v2";

  const state = {
    data: null,
    activeTab: "posts",
    activePostIndex: -1,
    seenDecks: new Set(),
    toastTimer: null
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
    drawer.hidden = !willOpen;
    document.body.classList.toggle("search-open", willOpen);
    if (btn) btn.setAttribute("aria-expanded", String(willOpen));
    if (willOpen && input) {
      window.setTimeout(() => input.focus({ preventScroll: true }), 40);
    }
  }

  /* ---------------------- Post View Modal ---------------------- */
  function renderPostModal() {
    const post = state.data.posts[state.activePostIndex];
    if (!post) return;
    const esc = window.PortfolioData.escapeHtml;

    const imgEl = document.getElementById("post-modal-img");
    const solidEl = document.getElementById("post-modal-solid");
    if (post.modalImage) {
      imgEl.src = post.modalImage;
      imgEl.alt = post.title;
      imgEl.hidden = false;
      solidEl.hidden = true;
    } else {
      imgEl.hidden = true;
      solidEl.hidden = false;
      solidEl.style.background = post.color || "#1F4FD8";
      document.getElementById("post-modal-solid-title").textContent = post.title;
      document.getElementById("post-modal-solid-problem").textContent = post.problemLine;
    }

    document.getElementById("post-modal-subtitle").textContent = post.subtitle || "";
    document.getElementById("post-modal-title").textContent = post.title;

    // Caption order: one-line summary, Problem, What I did, Result, allowed story link, links.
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
    state.activePostIndex = index;
    const post = state.data.posts[index];

    document.getElementById("post-modal").hidden = false;
    document.body.classList.add("modal-open");
    renderPostModal();

    if (pushHistory && history.pushState) {
      history.pushState({ modal: "post", id: post.id }, "", "#post/" + encodeURIComponent(post.id));
    }
  }

  function closePostModal(fromPopState = false) {
    const modal = document.getElementById("post-modal");
    if (modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("modal-open");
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

  function bindSearch() {
    const input = document.getElementById("ig-search-input");
    const resultsEl = document.getElementById("ig-search-results");
    const closeBtn = document.getElementById("search-drawer-close");
    if (!input || !resultsEl) return;
    const esc = window.PortfolioData.escapeHtml;
    const defaultHint = '<p class="search-hint">Try: GradRight, CuriousPi, Compost360, Chess Lens, SQL.</p>';

    const index = [];
    state.data.posts.forEach((p, idx) => {
      index.push({
        title: p.title,
        sub: p.problemLine || p.subtitle,
        keys: [p.title, p.problemLine, p.summary, p.problem].concat(p.whatIDid || []).join(" ").toLowerCase(),
        run: () => openPostModal(idx, true)
      });
    });
    (state.data.experience.items || []).forEach((e) => {
      index.push({
        title: e.displayTitle || (e.role + " — " + e.organization),
        sub: "Experience",
        keys: [e.displayTitle || "", e.role, e.organization, e.headline || "", e.summary, e.problem || ""].concat(e.highlights || []).join(" ").toLowerCase(),
        run: () => switchTab("experience")
      });
    });
    (state.data.skills.groups || []).forEach((g) => {
      (g.items || []).forEach((sk) => {
        index.push({
          title: sk,
          sub: "Skill · " + g.name,
          keys: (sk + " " + g.name).toLowerCase(),
          run: () => switchTab("about")
        });
      });
    });
    (state.data.competitions.items || []).forEach((c) => {
      index.push({
        title: c.name,
        sub: c.placement + " · " + c.organizer,
        keys: [c.name, c.placement, c.organizer].join(" ").toLowerCase(),
        run: () => switchTab("about")
      });
    });

    if (closeBtn) closeBtn.addEventListener("click", () => toggleSearchDrawer(false));

    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      if (!q) {
        resultsEl.innerHTML = defaultHint;
        return;
      }
      const matches = index.filter((item) => item.keys.includes(q)).slice(0, 10);
      resultsEl.innerHTML = "";
      if (!matches.length) {
        resultsEl.innerHTML = '<p class="search-empty">No results for "' + esc(input.value.trim()) + '".</p>';
        return;
      }
      matches.forEach((m) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "search-result-item";
        btn.innerHTML = "<strong>" + esc(m.title) + "</strong><span>" + esc(m.sub) + "</span>";
        btn.addEventListener("click", () => {
          toggleSearchDrawer(false);
          input.value = "";
          resultsEl.innerHTML = defaultHint;
          m.run();
        });
        resultsEl.appendChild(btn);
      });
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

    // Close open overlays on Back button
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
        onCloseHash: restoreTabHash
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
        onCloseHash: restoreTabHash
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
