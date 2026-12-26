/* ==========================================================================
   data.js — Single-source loader matching Phase A/B/C spec exactly.
   Solid colours: #1F4FD8, #00796B, #6A3FC4, #C2412D.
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

  function isRaster(src) {
    return Boolean(src && /\.(jpe?g|png|webp)$/i.test(src));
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
      // Ignore storage errors
    }
  }

  async function fetchJson(path) {
    const response = await fetch(path, { cache: "no-cache" });
    if (!response.ok) throw new Error("HTTP " + response.status + " while loading " + path);
    return response.json();
  }

  function buildPostsFeed(data) {
    const profile = data.profile;
    const expById = new Map((data.experience.items || []).map((e) => [e.id, e]));
    const projBySlug = new Map((data.projects.items || []).map((p) => [p.slug, p]));

    const gr = expById.get("exp-00");
    const pl = expById.get("exp-01");
    const nn = expById.get("exp-02");
    const c360 = projBySlug.get("compost360");
    const cp = projBySlug.get("curiouspi");
    const cl = projBySlug.get("chess-lens");
    const ha = projBySlug.get("the-helping-app");
    const sc = projBySlug.get("second-chance");

    function fromProj(p, title, problemLine, pinned, color, storyNote) {
      const cover = isRaster(p.coverImage) ? safeUrl(p.coverImage) : "";
      const media = (p.media || []).filter((m) => isRaster(m.src));
      const modalImage = media.length ? safeUrl(media[0].src) : cover;
      return {
        id: p.slug,
        pinned,
        title,
        problemLine,
        subtitle: [p.category, p.year].filter(Boolean).join(" · "),
        summary: p.headline || p.summary || "",
        problem: p.problem || "",
        whatIDid: Array.isArray(p.whatIDid) ? p.whatIDid : [],
        result: Array.isArray(p.result) ? p.result : [],
        planned: Array.isArray(p.planned) ? p.planned : [],
        storyNote: storyNote || "",
        coverImage: cover,
        modalImage,
        color: p.color || color,
        links: Array.isArray(p.proofLinks) ? p.proofLinks : [],
        caseStudy: "./projects/" + p.slug + "/",
        conversationId: p.conversationId || "conv-about"
      };
    }

    return [
      {
        id: "who-i-am",
        pinned: true,
        title: "Who I am",
        problemLine: "From campus waste to college decisions",
        subtitle: "About · Varun Dev Sharma",
        summary: profile.brandLine || "I turn messy problems into products.",
        problem: "",
        whatIDid: [
          "Campus waste (Second Chance) -> city waste (Agra Nagar Nigam) -> sustainability startup (Plantables) -> MBA and products (CuriousPi, Compost360, Chess Lens) -> helping students choose colleges (GradRight)."
        ],
        result: ["IIT Delhi TRYST '26 winner · Director's Medal, B.Voc."],
        planned: [],
        storyNote: "",
        coverImage: "./assets/images/profile-photo.jpg",
        modalImage: "./assets/images/profile-photo.jpg",
        color: "#1F4FD8",
        links: [{ label: "LinkedIn", url: profile.website.url }],
        caseStudy: "",
        conversationId: "conv-about"
      },
      {
        id: "gradright",
        pinned: true,
        title: "GradRight",
        problemLine: gr.problemShort || "From 25 interviews to a product",
        subtitle: gr.displayTitle || (gr.role + " · " + gr.startDate + " – " + gr.endDate),
        summary: gr.headline || gr.summary,
        problem: "",
        whatIDid: Array.isArray(gr.highlights) ? gr.highlights : [],
        result: [],
        planned: [],
        storyNote: "",
        coverImage: isRaster(gr.coverImage) ? safeUrl(gr.coverImage) : "",
        modalImage: isRaster(gr.coverImage) ? safeUrl(gr.coverImage) : "",
        color: "#1F4FD8",
        links: gr.link ? [{ label: "GradRight on LinkedIn", url: gr.link }] : [],
        caseStudy: "",
        conversationId: "conv-gradright"
      },
      fromProj(c360, "Compost360", c360.problemShort || "Catching fake composting", true, "#00796B", ""),
      fromProj(cp, "CuriousPi", "Keeping children curious", false, "#6A3FC4", ""),
      fromProj(cl, "Chess Lens", cl.problemShort || "Why did I lose?", false, "#1F4FD8", ""),
      {
        id: "plantables",
        pinned: false,
        title: "Plantables",
        problemLine: pl.problemShort || "Spotting problems, fixing them",
        subtitle: pl.displayTitle || (pl.role + " · " + pl.startDate + " – " + pl.endDate),
        summary: pl.headline || pl.summary,
        problem: "",
        whatIDid: Array.isArray(pl.highlights) ? pl.highlights : [],
        result: [],
        planned: [],
        storyNote: "",
        coverImage: isRaster(pl.coverImage) ? safeUrl(pl.coverImage) : "",
        modalImage: isRaster(pl.coverImage) ? safeUrl(pl.coverImage) : "",
        color: "#00796B",
        links: pl.link ? [{ label: "Plantables on LinkedIn", url: pl.link }] : [],
        caseStudy: "",
        conversationId: "conv-plantables"
      },
      {
        id: "nagar-nigam",
        pinned: false,
        title: "Nagar Nigam",
        problemLine: "Who is really treating their waste?",
        subtitle: nn.role + " · " + nn.startDate + " – " + nn.endDate,
        summary: nn.summary,
        problem: nn.problem || "",
        whatIDid: nn.highlights || [],
        result: [],
        planned: [],
        storyNote: "Here I tracked bulk waste generators. Compost360 tackles the same gap.",
        coverImage: isRaster(nn.coverImage) ? safeUrl(nn.coverImage) : "",
        modalImage: isRaster(nn.coverImage) ? safeUrl(nn.coverImage) : "",
        color: "#C2412D",
        links: [],
        caseStudy: "",
        conversationId: "conv-nagar-nigam"
      },
      fromProj(ha, "The Helping App", "Where students find help", false, "#1F4FD8", ""),
      fromProj(sc, "Where it started", "Littering on campus", false, "#00796B", "My first campaign: Second Chance.")
    ];
  }

  function buildStoryDecks() {
    // Section 4 verbatim story copy
    return [
      {
        id: "about",
        label: "About",
        color: "#1F4FD8",
        slides: [
          { image: "./assets/images/profile-photo.jpg", color: "#1F4FD8", text: "I'm Varun. I turn messy problems into products.", dm: "conv-about" },
          { image: "", color: "#00796B", text: "I start with the people: research first, then what to build.", dm: "conv-about" },
          { image: "", color: "#6A3FC4", text: "My toolkit: user research, data, AI, and hardware when needed.", dm: "conv-about" },
          { image: "./assets/images/directors-medal-2026.jpg", color: "#C2412D", text: "MBA at DEI '27. Before that, B.Voc in waste management and sustainability, with the Director's Medal.", dm: "conv-about" }
        ]
      },
      {
        id: "work",
        label: "Work",
        color: "#00796B",
        slides: [
          { image: "./assets/images/nagar-nigam-logo.jpg", color: "#C2412D", text: "Jun-Aug 2024 · Samvedna, with Agra Nagar Nigam. Tracked bulk waste generator compliance in the field.", dm: "conv-nagar-nigam" },
          { image: "./assets/images/plantables-logo.jpg", color: "#00796B", text: "Aug 2024 - Aug 2025 · Plantables. A year in an early startup: spotting problems and fixing them. 10+ initiatives and 8,188 kg CO2e quantified for a large event.", dm: "conv-plantables" },
          { image: "./assets/images/gradright-mug.jpg", color: "#1F4FD8", text: "Jun 2026 - present · GradRight. Worked directly with the founders to turn 25 user interviews into a new product.", dm: "conv-gradright" }
        ]
      },
      {
        id: "projects",
        label: "Projects",
        color: "#6A3FC4",
        slides: [
          { image: "./assets/images/projects/curiouspi/curiouspi-website.jpg", color: "#6A3FC4", text: "CuriousPi (Sep 2025 - paused): Tested a curiosity program, then changed how to sell it. 75+ parents, 3 students, peaked at 20+ tutors.", dm: "conv-curiouspi" },
          { image: "./assets/images/projects/compost360/compost360-device.jpg", color: "#00796B", text: "Compost360: A field problem from Nagar Nigam, built into a working prototype. Tracks temperature and moisture with ML. 3rd Prize, Anveshna regional. Still a prototype.", dm: "conv-compost360" },
          { image: "./assets/images/projects/chess-lens/chess-lens-icon.jpg", color: "#1F4FD8", text: "Chess Lens: I lost 10 games in a row, so I built an app that explains why. 6-7 testers helped add rule-based explanations. v1 live.", dm: "conv-chess-lens" },
          { image: "", color: "#1F4FD8", text: "E-commerce analysis (practice): only 53.28% of 585K orders completed.", dm: "conv-analytics" },
          { image: "./assets/images/projects/the-helping-app/the-helping-app-logo.jpg", color: "#1F4FD8", text: "The Helping App: students needed help. 150+ supported, 20+ providers.", dm: "conv-helping-app" },
          { image: "./assets/images/projects/second-chance/second-chance-poster.jpg", color: "#00796B", text: "Second Chance: campus littering. Bottle deposits for café coupons, 3 cafés, 500+ reach.", dm: "conv-second-chance" }
        ]
      },
      {
        id: "awards",
        label: "Awards",
        color: "#C2412D",
        slides: [
          { image: "./assets/images/iit-delhi-2026.jpg", color: "#1F4FD8", text: "Winner, SimXStrat case competition, IIT Delhi (Mar 2026)", dm: "conv-awards" },
          { image: "./assets/images/directors-medal-2026.jpg", color: "#C2412D", text: "Director's Medal for highest grade points in my B.Voc", dm: "conv-awards" },
          { image: "./assets/images/anveshna-2025.jpg", color: "#00796B", text: "3rd Prize, Anveshna regional, for Compost360 (Jan 2025)", dm: "conv-awards" },
          { image: "", color: "#6A3FC4", text: "2nd, poster presentation on entrepreneurship (Nov 2025)", dm: "conv-awards" },
          { image: "", color: "#C2412D", text: "2nd, intra-faculty English debate (Mar 2025)", dm: "conv-awards" }
        ]
      }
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
    const decks = buildStoryDecks();
    const threads = Array.isArray(data.conversations.threads) ? data.conversations.threads : [];
    const threadsById = new Map();
    threads.forEach((t) => threadsById.set(t.id, t));

    return { ...data, posts, decks, threads, threadsById };
  }

  window.PortfolioData = { loadAll, escapeHtml, safeUrl, readStorage, writeStorage };
})();
