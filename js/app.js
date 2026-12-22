/* ==========================================================================
   app.js — Main Application Controller
   Renders profile, highlights, tabs, Instagram posts grid & post modal.
   ========================================================================== */

(function () {
  "use strict";

  const SEEN_KEY = "portfolio_seen_stories_v1";
  const LIKES_KEY = "portfolio_likes_v1";
  const SAVED_KEY = "portfolio_saved_v1";
  const FOLLOW_KEY = "portfolio_follow_v1";

  const SOCIAL_ICONS = {
    github: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.4-1.1-1.1-1.4-1.1-1.4-.9-.6.1-.6.1-.6 1 .1 1.6 1 1.6 1 .9 1.6 2.4 1.1 3 .8.1-.6.4-1.1.7-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.7 1a9.4 9.4 0 0 1 5 0c1.9-1.3 2.7-1 2.7-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2Z"/></svg>',
    linkedin: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.9 8.5a2 2 0 1 1 0-4 2 2 0 0 1 0 4ZM5.2 10h3.4v9.5H5.2V10Zm5.5 0h3.2v1.3h.1c.5-.9 1.6-1.6 3.2-1.6 3.4 0 4 2.1 4 4.9v4.9h-3.4v-4.4c0-1 0-2.4-1.5-2.4s-1.8 1.1-1.8 2.3v4.5h-3.4V10Z"/></svg>',
    x: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M18.3 3H21l-5.9 6.7L22 21h-5.4l-4.2-6-5.3 6H4.4l6.3-7.2L4 3h5.5l3.8 5.4L18.3 3Zm-1 16.3h1.5L8.8 4.6H7.2l10.1 14.7Z"/></svg>',
    email: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M4 7l8 6 8-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    default: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.5 1.5M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.5-1.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
  };

  const state = {
    data: null,
    activeTab: "posts",
    projectFilter: "All",
    activePostIndex: -1,
    activePostList: [],
    seenDecks: new Set(),
    likedPosts: new Set(),
    savedPosts: new Set(),
    following: false,
    toastTimer: null,
    lastPostTrigger: null
  };

  function showToast(message) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = message;
    el.hidden = false;
    window.clearTimeout(state.toastTimer);
    state.toastTimer = window.setTimeout(() => {
      el.hidden = true;
    }, 2400);
  }

  function restoreTabHash() {
    if (history.replaceState) {
      history.replaceState(null, "", "#tab/" + state.activeTab);
    }
  }

  function updateUnreadBadges(count) {
    ["nav-unread-badge", "mobile-unread-badge", "mtop-unread-badge"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      if (count > 0) {
        el.textContent = String(count);
        el.hidden = false;
      } else {
        el.hidden = true;
      }
    });
  }

  function syncFollowButton() {
    const labelText = state.following ? "Following" : "Follow";
    ["btn-follow", "btn-follow-mobile"].forEach((id) => {
      const btn = document.getElementById(id);
      if (!btn) return;
      btn.classList.toggle("is-following", state.following);
      btn.setAttribute("aria-pressed", String(state.following));
      const label = btn.querySelector("#btn-follow-label");
      if (label) label.textContent = labelText;
      else btn.textContent = labelText;
    });
  }

  function renderProfile(data) {
    const { profile, stats } = data;
    const esc = window.PortfolioData.escapeHtml;

    const handle = profile.username || "varundevsharma";
    document.title = (profile.displayName || handle) + " (@" + handle + ") • Portfolio";
    document.getElementById("topbar-handle").textContent = handle;
    document.getElementById("profile-username").textContent = handle;
    document.getElementById("profile-display-name").textContent = profile.displayName || "";
    document.getElementById("profile-headline").textContent = profile.headline || "";
    document.getElementById("profile-status").textContent = profile.availabilityStatus || "Portfolio";

    const avatarUrl = window.PortfolioData.safeUrl(profile.avatar) || "./assets/images/profile-photo.jpg";
    ["profile-avatar", "nav-mini-avatar", "mobile-nav-avatar"].forEach((id) => {
      const img = document.getElementById(id);
      if (img) img.src = avatarUrl;
    });
    document.getElementById("profile-avatar").alt = profile.displayName || handle;

    if (profile.email) {
      const mailHref = "mailto:" + profile.email;
      ["btn-email-direct", "btn-email-mobile", "opt-email"].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.href = mailHref;
      });
    }
    if (profile.website && window.PortfolioData.safeUrl(profile.website.url)) {
      const liEl = document.getElementById("opt-linkedin");
      if (liEl) liEl.href = window.PortfolioData.safeUrl(profile.website.url);
    }
    if (profile.github && window.PortfolioData.safeUrl(profile.github.url)) {
      const ghEl = document.getElementById("opt-github");
      if (ghEl) ghEl.href = window.PortfolioData.safeUrl(profile.github.url);
    }

    const pronounsEl = document.getElementById("profile-pronouns");
    if (profile.pronouns) {
      pronounsEl.textContent = profile.pronouns;
      pronounsEl.hidden = false;
    } else {
      pronounsEl.hidden = true;
    }

    const bioEl = document.getElementById("profile-bio");
    bioEl.innerHTML = (Array.isArray(profile.bio) ? profile.bio : [])
      .map((line) => "<p>" + esc(line) + "</p>")
      .join("");

    const metaItems = [];
    if (profile.website && window.PortfolioData.safeUrl(profile.website.url)) {
      metaItems.push(
        '<a class="meta-item" href="' + esc(window.PortfolioData.safeUrl(profile.website.url)) + '" target="_blank" rel="noopener noreferrer">' +
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.5 1.5M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.5-1.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>' +
          esc(profile.website.label || profile.website.url) +
        "</a>"
      );
    }
    if (profile.github && window.PortfolioData.safeUrl(profile.github.url)) {
      metaItems.push(
        '<a class="meta-item" href="' + esc(window.PortfolioData.safeUrl(profile.github.url)) + '" target="_blank" rel="noopener noreferrer">' +
          esc(profile.github.label || profile.github.url) +
        "</a>"
      );
    }
    if (profile.location) {
      metaItems.push(
        '<span class="meta-item">' +
          esc("· " + profile.location) +
        "</span>"
      );
    }
    document.getElementById("profile-meta").innerHTML = metaItems.join("");

    const statsEl = document.getElementById("profile-stats");
    statsEl.innerHTML = stats
      .map((s) =>
        '<li class="stat-pill"><strong>' + esc(s.value) + '</strong><span>' + esc(s.label) + "</span></li>"
      )
      .join("");

    const socialEl = document.getElementById("social-links");
    if (socialEl) {
      socialEl.innerHTML = "";
    }

    document.getElementById("footer-copy").textContent =
      "© " + (profile.lastUpdated || "2026").slice(0, 4) + " " + (profile.displayName || handle);
  }

  function renderHighlights(decks) {
    const track = document.getElementById("highlights-track");
    track.innerHTML = "";
    const esc = window.PortfolioData.escapeHtml;

    decks.forEach((deck) => {
      const li = document.createElement("div");
      li.className = "highlight-item";
      li.setAttribute("role", "listitem");

      const seenClass = state.seenDecks.has(deck.id) ? " is-seen" : "";
      const theme = window.PortfolioData.themeName(deck.theme, "coral");

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "highlight-btn accent-" + theme + seenClass;
      btn.dataset.deckId = deck.id;
      btn.setAttribute("aria-label", "Open " + deck.label + " story highlight (" + deck.slides.length + " slides)");
      btn.innerHTML =
        '<span class="highlight-ring">' +
          '<span class="highlight-cover">' +
            '<img src="' + esc(deck.cover) + '" alt="' + esc(deck.label) + '">' +
          '</span>' +
          '<span class="highlight-count">' + esc(deck.slides.length) + '</span>' +
        '</span>' +
        '<span class="highlight-label">' + esc(deck.label) + '</span>';

      btn.addEventListener("click", () => {
        window.PortfolioStories.open(deck.id, 0, btn);
      });

      li.appendChild(btn);
      track.appendChild(li);
    });
  }

  function createPostTile(post, index, list) {
    const esc = window.PortfolioData.escapeHtml;
    const link = document.createElement("a");
    link.href = window.PortfolioData.safeUrl(post.href) || "#panel-posts";
    link.className = "post-tile accent-" + window.PortfolioData.themeName(post.theme, "cobalt");
    link.setAttribute("aria-label", "Open post: " + post.title);

    const carouselIcon = post.carousel
      ? '<span class="tile-carousel-icon" aria-hidden="true">' +
          '<svg viewBox="0 0 24 24"><rect x="7" y="4" width="13" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M4 9v9a2 2 0 0 0 2 2h9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>' +
        '</span>'
      : "";

    link.innerHTML =
      '<img src="' + esc(post.image) + '" alt="' + esc(post.title) + '" loading="lazy">' +
      '<span class="tile-badge-top">' + esc(post.badge) + '</span>' +
      carouselIcon +
      '<span class="tile-mobile-label">' + esc(post.shortTitle || post.title) + '</span>' +
      '<span class="tile-overlay">' +
        '<span class="tile-overlay-title">' + esc(post.shortTitle || post.title) + '</span>' +
        '<span class="tile-overlay-meta">' +
          '<span>' + esc(post.year || post.status || "") + '</span>' +
          '<span>Open →</span>' +
        '</span>' +
      '</span>';

    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) {
        return;
      }
      event.preventDefault();
      openPostModal(list, index, link);
    });
    return link;
  }

  function renderPostsGrid(posts) {
    const grid = document.getElementById("posts-grid");
    grid.innerHTML = "";
    posts.forEach((post, idx) => {
      grid.appendChild(createPostTile(post, idx, posts));
    });
  }

  function renderProjectsTab(data) {
    const projectPosts = data.posts.filter((p) => p.kind === "project");
    const categories = ["All", ...new Set(projectPosts.map((p) => p.badge).filter(Boolean))];
    const filterBar = document.getElementById("project-filters");
    const grid = document.getElementById("projects-grid");

    filterBar.innerHTML = "";
    categories.forEach((cat) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "filter-pill" + (state.projectFilter === cat ? " is-active" : "");
      btn.textContent = cat;
      btn.addEventListener("click", () => {
        state.projectFilter = cat;
        renderProjectsTab(data);
      });
      filterBar.appendChild(btn);
    });

    const filtered = state.projectFilter === "All"
      ? projectPosts
      : projectPosts.filter((p) => p.badge === state.projectFilter);

    grid.innerHTML = "";
    filtered.forEach((post, idx) => {
      grid.appendChild(createPostTile(post, idx, filtered));
    });
  }

  function renderExperienceTab(data) {
    const container = document.getElementById("experience-list");
    const items = Array.isArray(data.experience.items) ? data.experience.items : [];
    const esc = window.PortfolioData.escapeHtml;
    container.innerHTML = "";

    items.forEach((item) => {
      const card = document.createElement("article");
      card.className = "exp-card accent-" + window.PortfolioData.themeName(item.accentColor, "cobalt");

      const highlightsHtml = (Array.isArray(item.highlights) ? item.highlights : [])
        .map((h) => "<li>" + esc(h) + "</li>")
        .join("");

      const chipsHtml = (Array.isArray(item.skills) ? item.skills : [])
        .map((s) => '<span class="chip">' + esc(s) + "</span>")
        .join("");

      card.innerHTML =
        '<div class="exp-thumb"><img src="' + esc(window.PortfolioData.safeUrl(item.image) || "./assets/images/experience-01.svg") + '" alt=""></div>' +
        '<div>' +
          '<div class="exp-top">' +
            '<div>' +
              '<h3 class="exp-role">' + esc(item.role) + '</h3>' +
              '<div class="exp-org">' + esc(item.organization) + '</div>' +
            '</div>' +
            '<span class="exp-date-pill">' + esc((item.startDate || "") + " – " + (item.endDate || "")) + '</span>' +
          '</div>' +
          '<div class="exp-meta-line">' + esc([item.type, item.location].filter(Boolean).join(" · ")) + '</div>' +
          '<p class="exp-summary">' + esc(item.summary || "") + '</p>' +
          (highlightsHtml ? '<ul class="exp-highlights">' + highlightsHtml + '</ul>' : "") +
          '<div class="exp-bottom">' +
            '<div class="chip-row">' + chipsHtml + '</div>' +
            '<button type="button" class="btn btn-sun dm-jump-btn" data-conv="' + esc(item.conversationId || "conv-exp-01") + '">More details</button>' +
          '</div>' +
        '</div>';

      card.querySelector(".dm-jump-btn").addEventListener("click", (e) => {
        window.PortfolioMessages.openThread(e.currentTarget.dataset.conv, "post", e.currentTarget);
      });
      container.appendChild(card);
    });
  }

  function renderSkillsTab(data) {
    const container = document.getElementById("skills-layout");
    const skills = data.skills || {};
    const esc = window.PortfolioData.escapeHtml;

    const catsHtml = (Array.isArray(skills.categories) ? skills.categories : [])
      .map((cat) => {
        const theme = window.PortfolioData.themeName(cat.accentColor, "cobalt");
        const rows = (Array.isArray(cat.items) ? cat.items : [])
          .map((item) =>
            '<div class="skill-row">' +
              '<span class="skill-name">' + esc(item.name) + '</span>' +
              '<span class="skill-level">' + esc(item.level || item.focus || "Skill") + '</span>' +
            '</div>'
          )
          .join("");
        return (
          '<article class="skill-card accent-' + theme + '">' +
            '<div class="skill-card-head">' + esc(cat.name) + '</div>' +
            '<div class="skill-items">' + rows + '</div>' +
          '</article>'
        );
      })
      .join("");

    const extraCards = [];
    if (Array.isArray(skills.tools) && skills.tools.length) {
      extraCards.push(
        '<div class="mini-bento-card"><h3>Tools &amp; Platforms</h3><div class="chip-row">' +
          skills.tools.map((t) => '<span class="chip">' + esc(t) + "</span>").join("") +
        "</div></div>"
      );
    }
    if (Array.isArray(skills.languages) && skills.languages.length) {
      extraCards.push(
        '<div class="mini-bento-card"><h3>Languages</h3><div class="chip-row">' +
          skills.languages.map((l) => '<span class="chip">' + esc(l.name + " · " + l.proficiency) + "</span>").join("") +
        "</div></div>"
      );
    }
    if (Array.isArray(skills.currentlyExploring) && skills.currentlyExploring.length) {
      extraCards.push(
        '<div class="mini-bento-card"><h3>Currently Exploring</h3><div class="chip-row">' +
          skills.currentlyExploring.map((e) => '<span class="chip">' + esc(e) + "</span>").join("") +
        "</div></div>"
      );
    }

    container.innerHTML =
      '<div class="skills-grid">' + catsHtml + '</div>' +
      (extraCards.length ? '<div class="skills-extras">' + extraCards.join("") + '</div>' : "");
  }

  function renderInfoTab(data) {
    const container = document.getElementById("info-layout");
    const esc = window.PortfolioData.escapeHtml;

    const eduCards = (Array.isArray(data.education.items) ? data.education.items : [])
      .map((ed) =>
        '<article class="info-item-card accent-' + window.PortfolioData.themeName(ed.accentColor, "lilac") + '">' +
          '<h3>' + esc(ed.degree) + '</h3>' +
          '<div class="info-item-sub">' + esc(ed.institution) + '</div>' +
          '<p>' + esc([ed.field, ed.location, (ed.startDate || "") + " – " + (ed.endDate || "")].filter(Boolean).join(" · ")) + '</p>' +
          '<div class="chip-row">' + (ed.coursework || []).map((c) => '<span class="chip">' + esc(c) + '</span>').join("") + '</div>' +
          '<div class="info-item-footer">' +
            '<span class="chip">' + esc(ed.grade || "Completed") + '</span>' +
          '</div>' +
        '</article>'
      ).join("");

    const achCards = (Array.isArray(data.achievements.items) ? data.achievements.items : [])
      .map((a) => {
        const imgUrl = window.PortfolioData.safeUrl(a.image);
        const isPhoto = imgUrl && /\.(jpe?g|png|webp)$/i.test(imgUrl);
        return (
          '<article class="info-item-card accent-' + window.PortfolioData.themeName(a.accentColor, "sunshine") + '">' +
            (isPhoto ? '<div class="info-item-photo is-contain"><img src="' + esc(imgUrl) + '" alt="' + esc(a.title) + '" loading="lazy"></div>' : "") +
            '<h3>' + esc(a.title) + '</h3>' +
            '<div class="info-item-sub">' + esc([a.issuer, a.date].filter(Boolean).join(" · ")) + '</div>' +
            '<p>' + esc(a.summary || "") + '</p>' +
            '<div class="info-item-footer">' +
              '<span class="chip">' + esc(a.metric || a.category || "Award") + '</span>' +
              '<button type="button" class="filter-pill dm-info-btn" data-conv="' + esc(a.conversationId || "conv-ach-01") + '">More details</button>' +
            '</div>' +
          '</article>'
        );
      }).join("");

    const compCards = (Array.isArray(data.competitions.items) ? data.competitions.items : [])
      .map((c) => {
        const imgUrl = window.PortfolioData.safeUrl(c.image);
        const isPhoto = imgUrl && /\.(jpe?g|png|webp)$/i.test(imgUrl);
        return (
          '<article class="info-item-card accent-' + window.PortfolioData.themeName(c.accentColor, "coral") + '">' +
            (isPhoto ? '<div class="info-item-photo"><img src="' + esc(imgUrl) + '" alt="' + esc(c.name) + '" loading="lazy"></div>' : "") +
            '<h3>' + esc(c.name) + '</h3>' +
            '<div class="info-item-sub">' + esc([c.organizer, c.date].filter(Boolean).join(" · ")) + '</div>' +
            '<p>' + esc(c.summary || "") + '</p>' +
            '<div class="chip-row">' + (c.deliverables || []).map((d) => '<span class="chip">' + esc(d) + '</span>').join("") + '</div>' +
            '<div class="info-item-footer">' +
              '<span class="chip">' + esc(c.placement || c.category || "Entry") + '</span>' +
              '<button type="button" class="filter-pill dm-info-btn" data-conv="' + esc(c.conversationId || "conv-comp-01") + '">More details</button>' +
            '</div>' +
          '</article>'
        );
      }).join("");

    const quickFacts = (Array.isArray(data.profile.quickFacts) ? data.profile.quickFacts : [])
      .map((f) => '<div class="skill-row"><span class="skill-name">' + esc(f.label) + '</span><span class="skill-level">' + esc(f.value) + '</span></div>')
      .join("");

    const agentFiles = [
      { label: "projects/", desc: "Dedicated case-study pages", href: "./projects/" },
      { label: "llms.txt", desc: "Concise AI overview", href: "./llms.txt" },
      { label: "llms-full.txt", desc: "Full plain-text context", href: "./llms-full.txt" },
      { label: "robots.txt", desc: "Crawler directives", href: "./robots.txt" },
      { label: "sitemap.xml", desc: "Static sitemap", href: "./sitemap.xml" },
      { label: "data/profile.json", desc: "Identity & bio", href: "./data/profile.json" },
      { label: "data/projects.json", desc: "Project case studies", href: "./data/projects.json" },
      { label: "data/experience.json", desc: "Roles & highlights", href: "./data/experience.json" },
      { label: "data/education.json", desc: "Degrees & courses", href: "./data/education.json" },
      { label: "data/achievements.json", desc: "Awards & volunteering", href: "./data/achievements.json" },
      { label: "data/competitions.json", desc: "Competitions & honors", href: "./data/competitions.json" },
      { label: "data/skills.json", desc: "Capabilities & tools", href: "./data/skills.json" },
      { label: "data/conversations.json", desc: "DM thread scripts", href: "./data/conversations.json" }
    ];

    const dataLinksHtml = agentFiles
      .map((f) =>
        '<a class="data-link-card" href="' + esc(f.href) + '" target="_blank" rel="noopener noreferrer">' +
          '<strong>' + esc(f.label) + '</strong><span>' + esc(f.desc) + '</span></a>'
      ).join("");

    container.innerHTML =
      '<section class="info-section-card">' +
        '<div class="info-section-head"><h2><span class="head-swatch accent-mint"></span>Quick Facts</h2></div>' +
        '<div class="skills-grid">' + quickFacts + '</div>' +
      '</section>' +
      '<section class="info-section-card">' +
        '<div class="info-section-head"><h2><span class="head-swatch accent-lilac"></span>Education</h2></div>' +
        '<div class="info-cards-grid">' + eduCards + '</div>' +
      '</section>' +
      '<section class="info-section-card">' +
        '<div class="info-section-head"><h2><span class="head-swatch accent-sunshine"></span>Achievements</h2></div>' +
        '<div class="info-cards-grid">' + achCards + '</div>' +
      '</section>' +
      '<section class="info-section-card">' +
        '<div class="info-section-head"><h2><span class="head-swatch accent-coral"></span>Competitions</h2></div>' +
        '<div class="info-cards-grid">' + compCards + '</div>' +
      '</section>' +
      '<section class="info-section-card" id="agent-data-section">' +
        '<div class="info-section-head"><h2><span class="head-swatch accent-cobalt"></span>Agent-Friendly Data</h2></div>' +
        '<p style="margin:0 0 14px;color:var(--ink-muted);font-size:0.9rem;">Structured JSON and discovery files powering both this portfolio interface and AI agents.</p>' +
        '<div class="data-links-grid">' + dataLinksHtml + '</div>' +
      '</section>';

    container.querySelectorAll(".dm-info-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        window.PortfolioMessages.openThread(btn.dataset.conv, "post", btn);
      });
    });
  }

  /* ---------------------- Post Modal ---------------------- */
  function syncPostReactionButtons(postId) {
    const likeBtn = document.getElementById("post-like-btn");
    const saveBtn = document.getElementById("post-save-btn");
    const liked = state.likedPosts.has(postId);
    const saved = state.savedPosts.has(postId);

    likeBtn.classList.toggle("is-liked", liked);
    likeBtn.setAttribute("aria-pressed", String(liked));
    saveBtn.classList.toggle("is-saved", saved);
    saveBtn.setAttribute("aria-pressed", String(saved));
  }

  function renderPostModalContent() {
    const post = state.activePostList[state.activePostIndex];
    if (!post) return;
    const esc = window.PortfolioData.escapeHtml;
    const profile = state.data.profile;

    document.getElementById("post-modal-img").src = post.image;
    document.getElementById("post-modal-img").alt = post.title;
    document.getElementById("post-modal-badge").textContent = (post.badge || "Post").toUpperCase();
    document.getElementById("post-modal-avatar").src = window.PortfolioData.safeUrl(profile.avatar) || "./assets/images/profile-photo.jpg";
    document.getElementById("post-modal-handle").textContent = profile.username || "varundevsharma";
    document.getElementById("post-modal-subtitle").textContent = [post.badge, post.year, post.status].filter(Boolean).join(" · ");
    document.getElementById("post-modal-title").textContent = post.title;
    document.getElementById("post-modal-caption").textContent = post.caption;
    document.getElementById("post-modal-counter").textContent = (state.activePostIndex + 1) + " / " + state.activePostList.length;

    const blocks = [];
    if (post.problem) {
      blocks.push('<div class="detail-block"><h3>Problem</h3><p>' + esc(post.problem) + "</p></div>");
    }
    if (post.role) {
      blocks.push('<div class="detail-block"><h3>My role</h3><p>' + esc(post.role) + "</p></div>");
    }
    if (post.solution && !Array.isArray(post.whatIDid) || (post.solution && !post.whatIDid.length)) {
      blocks.push('<div class="detail-block"><h3>Details</h3><p>' + esc(post.solution) + "</p></div>");
    }
    if (Array.isArray(post.whatIDid) && post.whatIDid.length) {
      blocks.push(
        '<div class="detail-block"><h3>What I did</h3><ul>' +
          post.whatIDid.map((i) => "<li>" + esc(i) + "</li>").join("") +
        "</ul></div>"
      );
    }
    if (Array.isArray(post.impact) && post.impact.length) {
      blocks.push(
        '<div class="detail-block"><h3>Highlights</h3><ul>' +
          post.impact.map((i) => "<li>" + esc(i) + "</li>").join("") +
        "</ul></div>"
      );
    }
    if (Array.isArray(post.planned) && post.planned.length) {
      blocks.push(
        '<div class="detail-block"><h3>Planned (not yet built)</h3><ul>' +
          post.planned.map((i) => "<li>" + esc(i) + "</li>").join("") +
        "</ul></div>"
      );
    }
    if (Array.isArray(post.tags) && post.tags.length) {
      blocks.push(
        '<div class="chip-row" style="margin-top:10px;">' +
          post.tags.map((t) => '<span class="chip">' + esc(t) + "</span>").join("") +
        "</div>"
      );
    }

    const linkItems = [];
    if (Array.isArray(post.proofLinks) && post.proofLinks.length) {
      post.proofLinks.forEach((pl) => {
        const href = window.PortfolioData.safeUrl(pl.url);
        if (href) {
          linkItems.push('<a class="post-ext-link" href="' + esc(href) + '" target="_blank" rel="noopener noreferrer">' + esc(pl.label) + ' ↗</a>');
        }
      });
    } else {
      if (post.links && window.PortfolioData.safeUrl(post.links.demo)) {
        linkItems.push('<a class="post-ext-link" href="' + esc(window.PortfolioData.safeUrl(post.links.demo)) + '" target="_blank" rel="noopener noreferrer">Demo ↗</a>');
      }
      if (post.links && window.PortfolioData.safeUrl(post.links.repo)) {
        linkItems.push('<a class="post-ext-link" href="' + esc(window.PortfolioData.safeUrl(post.links.repo)) + '" target="_blank" rel="noopener noreferrer">Code ↗</a>');
      }
    }
    if (linkItems.length) {
      blocks.push('<div class="post-ext-links">' + linkItems.join("") + "</div>");
    }

    document.getElementById("post-modal-details").innerHTML = blocks.join("");
    document.getElementById("post-more-details-btn").dataset.conv = post.conversationId || "conv-intro";

    const caseStudyLink = document.getElementById("post-case-study-link");
    if (caseStudyLink) {
      const csHref = window.PortfolioData.safeUrl(post.caseStudy);
      if (csHref) {
        caseStudyLink.href = csHref;
        caseStudyLink.hidden = false;
      } else {
        caseStudyLink.hidden = true;
      }
    }
    syncPostReactionButtons(post.id);

    if (history.replaceState) {
      history.replaceState(null, "", "#post/" + encodeURIComponent(post.id));
    }
  }

  function openPostModal(list, index, triggerEl = null) {
    state.activePostList = list;
    state.activePostIndex = index;
    state.lastPostTrigger = triggerEl || document.activeElement;

    document.getElementById("post-modal").hidden = false;
    document.body.classList.add("modal-open");
    renderPostModalContent();
    document.getElementById("post-close-btn").focus({ preventScroll: true });
  }

  function closePostModal(skipHashReset = false) {
    const modal = document.getElementById("post-modal");
    if (modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    if (!skipHashReset) restoreTabHash();
    if (state.lastPostTrigger && typeof state.lastPostTrigger.focus === "function") {
      state.lastPostTrigger.focus({ preventScroll: true });
    }
  }

  function navigatePostModal(step) {
    if (!state.activePostList.length) return;
    state.activePostIndex = (state.activePostIndex + step + state.activePostList.length) % state.activePostList.length;
    renderPostModalContent();
  }

  /* ---------------------- Navigation & Tabs ---------------------- */
  function setActiveNav(key) {
    document.querySelectorAll(".snav-btn, .mnav-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.nav === key);
    });
  }

  function switchTab(tabName, updateHash = true) {
    const valid = ["posts", "projects", "experience", "skills", "info"];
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
      panel.hidden = !active;
    });

    if (target === "info") setActiveNav("info");
    else if (target === "projects") setActiveNav("projects");
    else setActiveNav("profile");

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
      window.setTimeout(() => input.focus({ preventScroll: true }), 60);
    }
  }

  function handleNavAction(action, triggerEl) {
    if (action !== "search") toggleSearchDrawer(false);
    if (action === "profile") {
      switchTab("posts");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else if (action === "search") {
      toggleSearchDrawer();
    } else if (action === "projects") {
      switchTab("projects");
      document.querySelector(".tabs-section").scrollIntoView({ behavior: "smooth", block: "start" });
    } else if (action === "stories") {
      const firstDeck = state.data.decks[0];
      if (firstDeck) window.PortfolioStories.open(firstDeck.id, 0, triggerEl);
    } else if (action === "messages") {
      window.PortfolioMessages.openInbox(triggerEl);
    } else if (action === "info") {
      switchTab("info");
      document.querySelector(".tabs-section").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function handleInitialHash(data) {
    const raw = (window.location.hash || "").replace(/^#/, "");
    if (!raw) return;

    const parts = raw.split("/");
    const kind = parts[0];
    const id = decodeURIComponent(parts.slice(1).join("/") || "");

    if (kind === "tab" && id) {
      switchTab(id, false);
    } else if (kind === "story" && id) {
      window.PortfolioStories.open(id, 0);
    } else if (kind === "dm") {
      if (id) window.PortfolioMessages.openThread(id, "direct");
      else window.PortfolioMessages.openInbox();
    } else if (kind === "post" && id) {
      const idx = data.posts.findIndex((p) => p.id === id);
      if (idx >= 0) openPostModal(data.posts, idx);
    }
  }

  function bindSearch(data) {
    const input = document.getElementById("ig-search-input");
    const resultsEl = document.getElementById("ig-search-results");
    const closeBtn = document.getElementById("search-drawer-close");
    if (!input || !resultsEl) return;
    const esc = window.PortfolioData.escapeHtml;
    const defaultHint = '<div class="search-quick-hint">Try searching: <strong>GradRight</strong>, <strong>Chess</strong>, <strong>Python</strong>, <strong>Anveshna</strong>, or <strong>IIT Delhi</strong>.</div>';

    const index = [];
    data.posts.forEach((post, i) => {
      index.push({
        title: post.shortTitle || post.title,
        subtitle: post.badge + (post.year ? " · " + post.year : ""),
        image: post.image,
        keywords: [post.title, post.shortTitle, post.badge, post.caption, ...(post.tags || [])].join(" ").toLowerCase(),
        action: () => openPostModal(data.posts, i)
      });
    });
    (data.skills.categories || []).forEach((cat) => {
      (cat.items || []).forEach((sk) => {
        index.push({
          title: sk.name,
          subtitle: "Skill · " + cat.name,
          image: "./assets/images/skills-01.svg",
          keywords: (sk.name + " " + cat.name + " skill").toLowerCase(),
          action: () => {
            switchTab("skills");
            document.querySelector(".tabs-section").scrollIntoView({ behavior: "smooth" });
          }
        });
      });
    });
    (data.competitions.items || []).forEach((c) => {
      index.push({
        title: c.name,
        subtitle: c.placement + " · " + c.organizer,
        image: window.PortfolioData.safeUrl(c.image) || "./assets/images/competition-01.svg",
        keywords: [c.name, c.organizer, c.placement, c.date, "competition", "award"].join(" ").toLowerCase(),
        action: () => window.PortfolioMessages.openThread(c.conversationId || "conv-comp-01", "post")
      });
    });
    (data.education.items || []).forEach((ed) => {
      index.push({
        title: ed.degree,
        subtitle: ed.institution,
        image: window.PortfolioData.safeUrl(ed.image) || "./assets/images/education-01.svg",
        keywords: [ed.degree, ed.institution, ed.grade, "education", "mba", "bvoc", "dei"].join(" ").toLowerCase(),
        action: () => {
          switchTab("info");
          document.querySelector(".tabs-section").scrollIntoView({ behavior: "smooth" });
        }
      });
    });

    if (closeBtn) closeBtn.addEventListener("click", () => toggleSearchDrawer(false));

    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      if (!q) {
        resultsEl.innerHTML = defaultHint;
        return;
      }
      const matches = index.filter((item) => item.keywords.includes(q)).slice(0, 10);
      resultsEl.innerHTML = "";
      if (!matches.length) {
        resultsEl.innerHTML = '<div class="search-empty">No results for "' + esc(input.value.trim()) + '"</div>';
      } else {
        matches.forEach((m) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "search-result-item";
          btn.innerHTML =
            '<img class="search-result-thumb" src="' + esc(m.image) + '" alt="">' +
            '<span class="search-result-copy"><strong>' + esc(m.title) + '</strong><span>' + esc(m.subtitle) + '</span></span>';
          btn.addEventListener("click", () => {
            toggleSearchDrawer(false);
            input.value = "";
            resultsEl.innerHTML = defaultHint;
            m.action();
          });
          resultsEl.appendChild(btn);
        });
      }
    });

    document.addEventListener("click", (e) => {
      if (!document.body.classList.contains("search-open")) return;
      if (!e.target.closest("#search-drawer") && !e.target.closest("#sidebar-search-btn") && !e.target.closest("#mobile-search-btn")) {
        toggleSearchDrawer(false);
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && document.body.classList.contains("search-open")) {
        toggleSearchDrawer(false);
      }
    });
  }

  function bindOptionsSheet(data) {
    const modal = document.getElementById("options-modal");
    if (!modal) return;
    const open = () => {
      modal.hidden = false;
      document.body.classList.add("modal-open");
    };
    const close = () => {
      modal.hidden = true;
      document.body.classList.remove("modal-open");
    };
    ["btn-open-options", "mobile-menu-btn", "sidebar-more-btn"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", open);
    });
    document.getElementById("opt-cancel").addEventListener("click", close);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) close();
    });
    document.getElementById("opt-stories").addEventListener("click", () => {
      close();
      if (data.decks[0]) window.PortfolioStories.open(data.decks[0].id, 0);
    });
    document.getElementById("opt-copy-link").addEventListener("click", () => {
      close();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(window.location.href).then(
          () => showToast("Profile link copied"),
          () => showToast("Link ready in address bar")
        );
      } else {
        showToast("Link ready in address bar");
      }
    });
    document.getElementById("opt-json").addEventListener("click", () => {
      close();
      switchTab("info");
      window.setTimeout(() => {
        const target = document.getElementById("agent-data-section");
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 60);
    });
    document.addEventListener("keydown", (e) => {
      if (!modal.hidden && e.key === "Escape") {
        e.preventDefault();
        close();
      }
    });
  }

  function bindUiEvents(data) {
    // Tabs
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    // Top & mobile nav
    document.querySelectorAll(".snav-btn[data-nav], .mnav-btn[data-nav], .mtop-btn[data-nav]").forEach((btn) => {
      btn.addEventListener("click", () => handleNavAction(btn.dataset.nav, btn));
    });

    ["brand-link", "mobile-brand-link"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("click", (e) => {
          e.preventDefault();
          toggleSearchDrawer(false);
          switchTab("posts");
          window.scrollTo({ top: 0, behavior: "smooth" });
        });
      }
    });

    // Profile CTA buttons
    document.getElementById("avatar-story-btn").addEventListener("click", (e) => {
      if (data.decks[0]) window.PortfolioStories.open(data.decks[0].id, 0, e.currentTarget);
    });
    const noteBtn = document.getElementById("profile-note-btn");
    if (noteBtn) {
      noteBtn.addEventListener("click", (e) => {
        window.PortfolioMessages.openThread("conv-intro", "post", e.currentTarget);
      });
    }
    const handleFollow = () => {
      state.following = !state.following;
      window.PortfolioData.writeStorage(FOLLOW_KEY, state.following);
      syncFollowButton();
      const handle = data.profile.username || "varundevsharma";
      showToast(state.following ? "Following " + handle : "Unfollowed " + handle);
    };
    ["btn-follow", "btn-follow-mobile"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", handleFollow);
    });
    ["btn-open-dm", "btn-open-dm-mobile"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", (e) => window.PortfolioMessages.openInbox(e.currentTarget));
    });
    const playIntro = document.getElementById("btn-play-intro");
    if (playIntro) {
      playIntro.addEventListener("click", (e) => {
        if (data.decks[0]) window.PortfolioStories.open(data.decks[0].id, 0, e.currentTarget);
      });
    }
    const jumpData = document.getElementById("jump-data-btn");
    if (jumpData) {
      jumpData.addEventListener("click", () => {
        switchTab("info");
        window.setTimeout(() => {
          const target = document.getElementById("agent-data-section");
          if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 60);
      });
    }

    bindSearch(data);
    bindOptionsSheet(data);

    // Highlights scroll arrows
    const track = document.getElementById("highlights-track");
    document.getElementById("highlights-prev").addEventListener("click", () => {
      track.scrollBy({ left: -280, behavior: "smooth" });
    });
    document.getElementById("highlights-next").addEventListener("click", () => {
      track.scrollBy({ left: 280, behavior: "smooth" });
    });

    // Post modal controls
    document.getElementById("post-close-btn").addEventListener("click", () => closePostModal());
    document.getElementById("post-prev-btn").addEventListener("click", () => navigatePostModal(-1));
    document.getElementById("post-next-btn").addEventListener("click", () => navigatePostModal(1));
    document.getElementById("post-modal").addEventListener("click", (e) => {
      if (e.target === e.currentTarget) closePostModal();
    });

    const commentDmBtn = document.getElementById("post-comment-dm-btn");
    if (commentDmBtn) {
      commentDmBtn.addEventListener("click", () => {
        const convId = document.getElementById("post-more-details-btn").dataset.conv || "conv-intro";
        closePostModal(true);
        window.PortfolioMessages.openThread(convId, "post");
      });
    }

    document.getElementById("post-more-details-btn").addEventListener("click", (e) => {
      const convId = e.currentTarget.dataset.conv || "conv-intro";
      closePostModal(true);
      window.PortfolioMessages.openThread(convId, "post", e.currentTarget);
    });

    // Double-click / double-tap heart burst on post image
    const modalMedia = document.getElementById("post-modal-media");
    const mediaBurst = document.getElementById("media-heart-burst");
    if (modalMedia && mediaBurst) {
      modalMedia.addEventListener("dblclick", () => {
        const post = state.activePostList[state.activePostIndex];
        if (!post) return;
        state.likedPosts.add(post.id);
        window.PortfolioData.writeStorage(LIKES_KEY, Array.from(state.likedPosts));
        syncPostReactionButtons(post.id);
        mediaBurst.classList.remove("is-bursting");
        void mediaBurst.offsetWidth;
        mediaBurst.classList.add("is-bursting");
      });
    }

    document.getElementById("post-like-btn").addEventListener("click", () => {
      const post = state.activePostList[state.activePostIndex];
      if (!post) return;
      if (state.likedPosts.has(post.id)) {
        state.likedPosts.delete(post.id);
      } else {
        state.likedPosts.add(post.id);
        showToast("Liked " + (post.shortTitle || "post"));
      }
      window.PortfolioData.writeStorage(LIKES_KEY, Array.from(state.likedPosts));
      syncPostReactionButtons(post.id);
    });

    document.getElementById("post-save-btn").addEventListener("click", () => {
      const post = state.activePostList[state.activePostIndex];
      if (!post) return;
      if (state.savedPosts.has(post.id)) {
        state.savedPosts.delete(post.id);
        showToast("Removed from saved");
      } else {
        state.savedPosts.add(post.id);
        showToast("Saved locally");
      }
      window.PortfolioData.writeStorage(SAVED_KEY, Array.from(state.savedPosts));
      syncPostReactionButtons(post.id);
    });

    document.getElementById("post-share-btn").addEventListener("click", () => {
      const shareUrl = window.location.href;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(shareUrl).then(
          () => showToast("Post link copied"),
          () => showToast("Link ready in address bar")
        );
      } else {
        showToast("Link ready in address bar");
      }
    });

    document.addEventListener("keydown", (event) => {
      const postModal = document.getElementById("post-modal");
      if (postModal.hidden) return;
      if (event.key === "Escape") {
        event.preventDefault();
        closePostModal();
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        navigatePostModal(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        navigatePostModal(1);
      }
    });
  }

  async function bootstrap() {
    state.seenDecks = new Set(window.PortfolioData.readStorage(SEEN_KEY, []));
    state.likedPosts = new Set(window.PortfolioData.readStorage(LIKES_KEY, []));
    state.savedPosts = new Set(window.PortfolioData.readStorage(SAVED_KEY, []));
    state.following = Boolean(window.PortfolioData.readStorage(FOLLOW_KEY, false));

    try {
      const data = await window.PortfolioData.loadAll();
      state.data = data;

      renderProfile(data);
      syncFollowButton();
      renderHighlights(data.decks);
      renderPostsGrid(data.posts);
      renderProjectsTab(data);
      renderExperienceTab(data);
      renderSkillsTab(data);
      renderInfoTab(data);
      switchTab(state.activeTab, false);

      window.PortfolioMessages.init({
        threads: data.threads,
        threadsById: data.threadsById,
        profile: data.profile,
        onUnreadChange: updateUnreadBadges,
        onCloseHash: restoreTabHash,
        onToast: showToast
      });

      window.PortfolioStories.init({
        decks: data.decks,
        onSeenDeck: (deckId) => {
          if (!state.seenDecks.has(deckId)) {
            state.seenDecks.add(deckId);
            window.PortfolioData.writeStorage(SEEN_KEY, Array.from(state.seenDecks));
          }
          const btn = document.querySelector('.highlight-btn[data-deck-id="' + deckId + '"]');
          if (btn) btn.classList.add("is-seen");
        },
        onOpenDm: (convId, origin) => {
          window.PortfolioMessages.openThread(convId, origin);
        },
        onCloseHash: restoreTabHash
      });

      bindUiEvents(data);
      handleInitialHash(data);
    } catch (error) {
      const banner = document.getElementById("error-banner");
      banner.hidden = false;
      const isFileProto = window.location.protocol === "file:";
      banner.innerHTML = isFileProto
        ? "Could not fetch local <code>./data/*.json</code> because browsers block <code>fetch()</code> over <code>file://</code>. Preview with a local static server (e.g., <code>python -m http.server 8000</code>) or deploy straight to GitHub Pages."
        : "Could not load portfolio data: " + window.PortfolioData.escapeHtml(error.message);
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
