/* ==========================================================================
   data.js — JSON Loader, Derived View Models & Safe Helpers
   Uses relative paths (./data/*.json) for GitHub Pages subdirectories.
   ========================================================================== */

(function () {
  "use strict";

  const DATA_FILES = {
    profile: "./data/profile.json",
    experience: "./data/experience.json",
    projects: "./data/projects.json",
    education: "./data/education.json",
    achievements: "./data/achievements.json",
    competitions: "./data/competitions.json",
    skills: "./data/skills.json",
    conversations: "./data/conversations.json"
  };

  const ALLOWED_THEMES = new Set([
    "coral",
    "cobalt",
    "mint",
    "tangerine",
    "lilac",
    "sunshine"
  ]);

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function safeUrl(url) {
    if (!url || typeof url !== "string") return "";
    const trimmed = url.trim();
    if (
      trimmed.startsWith("https://") ||
      trimmed.startsWith("http://") ||
      trimmed.startsWith("mailto:") ||
      trimmed.startsWith("./") ||
      trimmed.startsWith("../") ||
      trimmed.startsWith("#")
    ) {
      return trimmed;
    }
    return "";
  }

  function themeName(value, fallback = "coral") {
    return ALLOWED_THEMES.has(value) ? value : fallback;
  }

  function readStorage(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function writeStorage(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (_err) {
      // Ignore storage errors (private mode, quota, etc.)
    }
  }

  async function fetchJson(path) {
    const response = await fetch(path, { cache: "no-cache" });
    if (!response.ok) {
      throw new Error("HTTP " + response.status + " while loading " + path);
    }
    return response.json();
  }

  function buildPostsFeed(data) {
    const posts = [];
    const projects = Array.isArray(data.projects.items) ? data.projects.items : [];
    const competitions = Array.isArray(data.competitions.items) ? data.competitions.items : [];
    const experience = Array.isArray(data.experience.items) ? data.experience.items : [];

    // 1. Lead with current role (GradRight Inc.)
    const gradRight = experience.find((e) => e.id === "exp-00") || experience[0];
    if (gradRight) {
      posts.push({
        id: "post-" + gradRight.id,
        kind: "experience",
        badge: "Current Role",
        title: gradRight.role + " @ " + gradRight.organization,
        shortTitle: gradRight.organization,
        year: (gradRight.startDate || "") + (gradRight.endDate ? " – " + gradRight.endDate : ""),
        status: gradRight.location || gradRight.type || "",
        image: safeUrl(gradRight.image) || "./assets/images/gradright-01.svg",
        theme: themeName(gradRight.accentColor, "cobalt"),
        carousel: true,
        caption: gradRight.summary || "",
        problem: gradRight.problem || "",
        solution: gradRight.solution || "",
        role: "",
        whatIDid: [],
        result: Array.isArray(gradRight.highlights) ? gradRight.highlights : [],
        planned: [],
        impact: Array.isArray(gradRight.highlights) ? gradRight.highlights : [],
        tags: Array.isArray(gradRight.skills) ? gradRight.skills : [],
        proofLinks: gradRight.link ? [{ label: "GradRight on LinkedIn", url: gradRight.link }] : [],
        links: { demo: gradRight.link || "https://www.linkedin.com/company/gradright/" },
        href: "#panel-experience",
        caseStudy: "",
        conversationId: gradRight.conversationId || "conv-exp-00"
      });
    }

    // 2. All projects in PM & analytics value order (8)
    projects.forEach((p, idx) => {
      const slug = p.slug || "";
      const caseStudy = slug ? "./projects/" + slug + "/" : "";
      posts.push({
        id: p.id || "proj-" + (idx + 1),
        kind: "project",
        badge: p.category || "Project",
        title: p.title || "Project",
        shortTitle: p.shortTitle || p.title || "Project",
        year: p.year || "",
        status: p.status || "",
        image: safeUrl(p.coverImage) || "./assets/images/project-01.svg",
        theme: themeName(p.accentTheme, "cobalt"),
        carousel: p.postType === "carousel",
        caption: p.caption || p.summary || "",
        problem: p.problem || "",
        solution: p.solution || "",
        role: p.role || "",
        whatIDid: Array.isArray(p.whatIDid) ? p.whatIDid : [],
        result: Array.isArray(p.result) ? p.result : [],
        planned: Array.isArray(p.planned) ? p.planned : [],
        impact: Array.isArray(p.impact) ? p.impact : [],
        tags: Array.isArray(p.skills) ? p.skills : (Array.isArray(p.techStack) ? p.techStack : (p.tags || [])),
        proofLinks: Array.isArray(p.proofLinks) ? p.proofLinks : [],
        links: p.links || {},
        href: caseStudy || "#panel-projects",
        caseStudy,
        conversationId: p.conversationId || "conv-intro"
      });
    });

    // 3. Plantables R&D Intern
    const plantables = experience.find((e) => e.id === "exp-01");
    if (plantables) {
      posts.push({
        id: "post-" + plantables.id,
        kind: "experience",
        badge: "R&D Intern",
        title: plantables.role + " @ " + plantables.organization,
        shortTitle: plantables.organization,
        year: (plantables.startDate || "") + " – " + (plantables.endDate || ""),
        status: plantables.type || "",
        image: safeUrl(plantables.image) || "./assets/images/experience-01.svg",
        theme: themeName(plantables.accentColor, "mint"),
        carousel: true,
        caption: plantables.summary || "",
        problem: "",
        solution: plantables.location || "",
        role: "",
        whatIDid: [],
        result: Array.isArray(plantables.highlights) ? plantables.highlights : [],
        planned: [],
        impact: Array.isArray(plantables.highlights) ? plantables.highlights : [],
        tags: Array.isArray(plantables.skills) ? plantables.skills : [],
        proofLinks: plantables.link ? [{ label: "Plantables on LinkedIn", url: plantables.link }] : [],
        links: { demo: plantables.link || "https://www.linkedin.com/company/plantables/" },
        href: "#panel-experience",
        caseStudy: "",
        conversationId: plantables.conversationId || "conv-exp-01"
      });
    }

    // 4. Anveshna real award photo + IIT Delhi Winner (totals 12 symmetrical posts)
    const anveshna = competitions.find((c) => c.id === "comp-04");
    if (anveshna) {
      posts.push({
        id: "post-" + anveshna.id,
        kind: "competition",
        badge: "3rd Prize",
        title: anveshna.name + " — " + anveshna.placement,
        shortTitle: "Anveshna '25",
        year: anveshna.date || "",
        status: anveshna.placement || "",
        image: safeUrl(anveshna.image) || "./assets/images/anveshna-2025.jpg",
        theme: themeName(anveshna.accentColor, "tangerine"),
        carousel: false,
        caption: anveshna.summary || "",
        problem: "",
        solution: anveshna.organizer || "",
        role: "",
        whatIDid: [],
        result: Array.isArray(anveshna.deliverables) ? anveshna.deliverables : [],
        planned: [],
        impact: Array.isArray(anveshna.deliverables) ? anveshna.deliverables : [],
        tags: [anveshna.placement, "Compost 360", "Mentoring"].filter(Boolean),
        proofLinks: [],
        links: {},
        href: "#panel-info",
        caseStudy: "",
        conversationId: anveshna.conversationId || "conv-comp-01"
      });
    }

    const iitd = competitions.find((c) => c.id === "comp-01");
    if (iitd) {
      posts.push({
        id: "post-" + iitd.id,
        kind: "competition",
        badge: "Winner",
        title: iitd.name + " — " + iitd.organizer,
        shortTitle: "IIT Delhi #1",
        year: iitd.date || "",
        status: iitd.placement || "",
        image: safeUrl(iitd.image) || "./assets/images/competition-01.svg",
        theme: themeName(iitd.accentColor, "cobalt"),
        carousel: false,
        caption: iitd.summary || "",
        problem: "",
        solution: iitd.organizer || "",
        role: "",
        whatIDid: [],
        result: Array.isArray(iitd.deliverables) ? iitd.deliverables : [],
        planned: [],
        impact: Array.isArray(iitd.deliverables) ? iitd.deliverables : [],
        tags: [iitd.placement, iitd.category, iitd.date].filter(Boolean),
        proofLinks: [],
        links: {},
        href: "#panel-info",
        caseStudy: "",
        conversationId: iitd.conversationId || "conv-comp-01"
      });
    }

    return posts;
  }

  function buildStoryDecks(data) {
    const profile = data.profile;
    const decks = [];

    // 1. About deck
    const introSlides = Array.isArray(profile.storySlides) && profile.storySlides.length
      ? profile.storySlides.map((slide, idx) => ({
          eyebrow: slide.eyebrow || "ABOUT",
          title: slide.title || profile.displayName,
          body: slide.body || "",
          image: safeUrl(slide.image) || safeUrl(profile.avatar),
          theme: themeName(slide.theme, idx % 2 === 0 ? "coral" : "cobalt"),
          badge: slide.badge || "@" + (profile.username || "you"),
          tags: Array.isArray(slide.tags) ? slide.tags : [],
          date: slide.date || "NOW",
          conversationId: slide.conversationId || "conv-intro"
        }))
      : [
          {
            eyebrow: "ABOUT",
            title: profile.displayName || "",
            body: (profile.bio || []).join(" "),
            image: safeUrl(profile.avatar) || "./assets/images/profile-photo.jpg",
            theme: "coral",
            badge: profile.username ? "@" + profile.username : "",
            tags: ["Profile"],
            date: "2026",
            conversationId: "conv-intro"
          }
        ];

    decks.push({
      id: "about",
      label: "About",
      cover: safeUrl(profile.avatar) || "./assets/images/profile-photo.jpg",
      theme: "coral",
      slides: introSlides
    });

    // 2. Projects deck
    const projects = Array.isArray(data.projects.items) ? data.projects.items : [];
    if (projects.length) {
      decks.push({
        id: "projects",
        label: "Projects",
        cover: safeUrl(projects[0].coverImage) || "./assets/images/project-01.svg",
        theme: "cobalt",
        slides: projects.map((p) => ({
          eyebrow: p.category || "PROJECT",
          title: p.title || p.shortTitle,
          body: p.caption || p.summary || "",
          image: safeUrl(p.coverImage) || "./assets/images/project-01.svg",
          theme: themeName(p.accentTheme, "cobalt"),
          badge: p.status || p.year || "PROJECT",
          tags: (Array.isArray(p.techStack) ? p.techStack : []).slice(0, 4),
          date: p.year || "",
          conversationId: p.conversationId || "conv-intro"
        }))
      });
    }

    // 3. Experience deck
    const experience = Array.isArray(data.experience.items) ? data.experience.items : [];
    if (experience.length) {
      decks.push({
        id: "experience",
        label: "Work",
        cover: safeUrl(experience[0].image) || "./assets/images/experience-01.svg",
        theme: "mint",
        slides: experience.map((e) => ({
          eyebrow: e.type || "EXPERIENCE",
          title: e.role,
          body: (e.organization ? e.organization + " — " : "") + (e.summary || ""),
          image: safeUrl(e.image) || "./assets/images/experience-01.svg",
          theme: themeName(e.accentColor, "mint"),
          badge: e.current ? "CURRENT" : (e.endDate || "PAST"),
          tags: (Array.isArray(e.skills) ? e.skills : []).slice(0, 4),
          date: (e.startDate || "") + " – " + (e.endDate || ""),
          conversationId: e.conversationId || "conv-exp-01"
        }))
      });
    }

    // 4. Education deck
    const education = Array.isArray(data.education.items) ? data.education.items : [];
    if (education.length) {
      decks.push({
        id: "education",
        label: "Education",
        cover: safeUrl(education[0].image) || "./assets/images/education-01.svg",
        theme: "lilac",
        slides: education.map((ed) => ({
          eyebrow: "EDUCATION",
          title: ed.degree,
          body: ed.institution + (ed.field ? " · " + ed.field : "") + (ed.highlights && ed.highlights[0] ? ". " + ed.highlights[0] : ""),
          image: safeUrl(ed.image) || "./assets/images/education-01.svg",
          theme: themeName(ed.accentColor, "lilac"),
          badge: ed.grade || "LEARNING",
          tags: (Array.isArray(ed.coursework) ? ed.coursework : []).slice(0, 4),
          date: (ed.startDate || "") + " – " + (ed.endDate || ""),
          conversationId: ed.conversationId || "conv-intro"
        }))
      });
    }

    // 5. Achievements deck
    const achievements = Array.isArray(data.achievements.items) ? data.achievements.items : [];
    if (achievements.length) {
      decks.push({
        id: "awards",
        label: "Awards",
        cover: safeUrl(achievements[0].image) || "./assets/images/achievement-01.svg",
        theme: "sunshine",
        slides: achievements.map((a) => ({
          eyebrow: a.category || "AWARD",
          title: a.title,
          body: (a.issuer ? a.issuer + " — " : "") + (a.summary || ""),
          image: safeUrl(a.image) || "./assets/images/achievement-01.svg",
          theme: themeName(a.accentColor, "sunshine"),
          badge: a.metric || "MILESTONE",
          tags: [a.category, a.date].filter(Boolean),
          date: a.date || "",
          conversationId: a.conversationId || "conv-ach-01"
        }))
      });
    }

    // 6. Competitions deck
    const competitions = Array.isArray(data.competitions.items) ? data.competitions.items : [];
    if (competitions.length) {
      decks.push({
        id: "competitions",
        label: "Compete",
        cover: safeUrl(competitions[0].image) || "./assets/images/competition-01.svg",
        theme: "tangerine",
        slides: competitions.map((c) => ({
          eyebrow: c.category || "COMPETITION",
          title: c.name,
          body: (c.organizer ? c.organizer + " — " : "") + (c.summary || ""),
          image: safeUrl(c.image) || "./assets/images/competition-01.svg",
          theme: themeName(c.accentColor, "tangerine"),
          badge: c.placement || "ENTRY",
          tags: (Array.isArray(c.deliverables) ? c.deliverables : []).slice(0, 4),
          date: c.date || "",
          conversationId: c.conversationId || "conv-comp-01"
        }))
      });
    }

    // 7. Skills deck
    const categories = Array.isArray(data.skills.categories) ? data.skills.categories : [];
    if (categories.length) {
      decks.push({
        id: "skills",
        label: "Skills",
        cover: "./assets/images/skills-01.svg",
        theme: "coral",
        slides: categories.map((cat) => ({
          eyebrow: "TOOLKIT",
          title: cat.name,
          body: "Key capabilities highlighted in this area.",
          image: "./assets/images/skills-01.svg",
          theme: themeName(cat.accentColor, "cobalt"),
          badge: (cat.items ? cat.items.length : 0) + " SKILLS",
          tags: (cat.items || []).map((i) => i.name).slice(0, 5),
          date: "STACK",
          conversationId: "conv-intro"
        }))
      });
    }

    return decks;
  }

  function computeStats(data, posts) {
    const overrides = data.profile.statsOverrides || {};
    const projectCount = Array.isArray(data.projects.items) ? data.projects.items.length : 0;
    const skillCount = (Array.isArray(data.skills.categories) ? data.skills.categories : [])
      .reduce((sum, cat) => sum + (Array.isArray(cat.items) ? cat.items.length : 0), 0);
    const awardCount = (Array.isArray(data.achievements.items) ? data.achievements.items.length : 0) +
      (Array.isArray(data.competitions.items) ? data.competitions.items.length : 0);

    return [
      { value: overrides.posts ?? posts.length, label: "posts" },
      { value: overrides.projects ?? projectCount, label: "projects" },
      { value: overrides.skills ?? skillCount, label: "skills" },
      { value: overrides.awards ?? awardCount, label: "honors" }
    ];
  }

  async function loadAll() {
    const keys = Object.keys(DATA_FILES);
    const results = await Promise.all(keys.map((k) => fetchJson(DATA_FILES[k])));
    const data = {};
    keys.forEach((key, index) => {
      data[key] = results[index];
    });

    const posts = buildPostsFeed(data);
    const decks = buildStoryDecks(data);
    const stats = computeStats(data, posts);
    const threads = Array.isArray(data.conversations.threads) ? data.conversations.threads : [];
    const threadsById = new Map();
    threads.forEach((t) => threadsById.set(t.id, t));

    return {
      ...data,
      posts,
      decks,
      stats,
      threads,
      threadsById,
      dataFiles: DATA_FILES
    };
  }

  window.PortfolioData = {
    loadAll,
    escapeHtml,
    safeUrl,
    themeName,
    readStorage,
    writeStorage
  };
})();
