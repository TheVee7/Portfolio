/* ==========================================================================
   data.js — JSON Loader, 9-Post Grid, 4 Real-Photo Highlights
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
    const posts = [];
    const experience = Array.isArray(data.experience.items) ? data.experience.items : [];
    const projects = Array.isArray(data.projects.items) ? data.projects.items : [];

    // Pinned 1: GradRight
    const gradRight = experience.find((e) => e.id === "exp-00");
    if (gradRight) {
      posts.push({
        id: "gradright",
        kind: "role",
        pinned: true,
        title: "GradRight — Graddie",
        shortTitle: gradRight.shortTitle || "GradRight",
        problemShort: gradRight.problemShort || "Students feel influenced picking a college",
        subtitle: (gradRight.role || "Product Intern") + " · " + (gradRight.startDate || "") + " – " + (gradRight.endDate || ""),
        summary: "Building Graddie, an AI decision layer that gives qualitative and factual college data and matches colleges to each student's personality.",
        problem: gradRight.problem || "",
        role: (gradRight.role || "Product Intern") + " at " + (gradRight.organization || "GradRight Inc.") + " (" + (gradRight.location || "") + ").",
        whatIDid: gradRight.solution ? [gradRight.solution] : [],
        result: [],
        planned: [],
        coverImage: "",
        coverKind: "accent",
        modalImage: "",
        proofLinks: gradRight.link ? [{ label: "GradRight on LinkedIn", url: gradRight.link }] : [],
        href: "#post/gradright",
        caseStudy: "",
        conversationId: gradRight.conversationId || "conv-exp-00"
      });
    }

    // Grid 2–9: projects in exact order from data/projects.json
    projects.forEach((p) => {
      const slug = p.slug || p.id;
      const cover = isRaster(p.coverImage) ? safeUrl(p.coverImage) : "";
      const media = (Array.isArray(p.media) ? p.media : []).filter((m) => isRaster(m.src));
      const modalImg = media.length ? safeUrl(media[0].src) : cover;
      const caseStudy = slug ? "./projects/" + slug + "/" : "";

      posts.push({
        id: slug,
        kind: "project",
        pinned: Boolean(p.pinned),
        title: p.title || p.shortTitle || "",
        shortTitle: p.shortTitle || p.title || "",
        problemShort: p.problemShort || "",
        subtitle: [p.category, p.year].filter(Boolean).join(" · "),
        summary: p.summary || "",
        problem: p.problem || "",
        role: p.role || "",
        whatIDid: Array.isArray(p.whatIDid) ? p.whatIDid : [],
        result: Array.isArray(p.result) ? p.result : [],
        planned: Array.isArray(p.planned) ? p.planned : [],
        coverImage: cover,
        coverKind: cover ? "photo" : "solid",
        modalImage: modalImg,
        proofLinks: Array.isArray(p.proofLinks) ? p.proofLinks : [],
        href: caseStudy || "#post/" + slug,
        caseStudy,
        conversationId: p.conversationId || "conv-intro"
      });
    });

    return posts.slice(0, 9);
  }

  function buildStoryDecks(data) {
    // Only 4 highlights, every slide uses a real photo + one short line
    return [
      {
        id: "about",
        label: "About",
        cover: "./assets/images/profile-photo.jpg",
        slides: [
          {
            image: "./assets/images/profile-photo.jpg",
            caption: "Varun Dev Sharma — Product Intern at GradRight, working on Graddie."
          }
        ]
      },
      {
        id: "work",
        label: "Work",
        cover: "./assets/images/projects/compost360/compost360-device.jpg",
        slides: [
          {
            image: "./assets/images/projects/compost360/compost360-device.jpg",
            caption: "Compost360 prototype — tracks organic waste composting on-site."
          },
          {
            image: "./assets/images/projects/chess-lens/chess-lens-icon.jpg",
            caption: "Chess Lens — free, unlimited chess analysis using Stockfish and Gemini."
          },
          {
            image: "./assets/images/projects/second-chance/second-chance-poster.jpg",
            caption: "Second Chance — first-year B.Voc waste awareness and QR bottle drive."
          }
        ]
      },
      {
        id: "education",
        label: "Education",
        cover: "./assets/images/directors-medal-2026.jpg",
        slides: [
          {
            image: "./assets/images/directors-medal-2026.jpg",
            caption: "D.E.I. 44th Convocation (04 Apr 2026) — Director's Medal for B.Voc; now MBA '27."
          }
        ]
      },
      {
        id: "awards",
        label: "Awards",
        cover: "./assets/images/anveshna-2025.jpg",
        slides: [
          {
            image: "./assets/images/anveshna-2025.jpg",
            caption: "Anveshna Regional Event — 3rd Prize (₹10,000) for Compost 360."
          },
          {
            image: "./assets/images/projects/compost360/anveshna-2025-interview.jpg",
            caption: "Press interview at Anveshna 2025 with regional news channels."
          },
          {
            image: "./assets/images/directors-medal-2026.jpg",
            caption: "Director's Medal — highest grade points in Bachelor's at D.E.I."
          }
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
    const decks = buildStoryDecks(data);
    const threads = Array.isArray(data.conversations.threads) ? data.conversations.threads : [];
    const threadsById = new Map();
    threads.forEach((t) => threadsById.set(t.id, t));

    return {
      ...data,
      posts,
      decks,
      threads,
      threadsById
    };
  }

  window.PortfolioData = {
    loadAll,
    escapeHtml,
    safeUrl,
    readStorage,
    writeStorage
  };
})();
