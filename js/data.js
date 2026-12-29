/* ==========================================================================
   data.js — Single-request loader backed by data/portfolio.json.
   No duplicated posts or story decks; single source of truth is data/*.json
   compiled by scripts/build.py.
   ========================================================================== */

(function () {
  "use strict";

  const BUNDLE_URL = "./data/portfolio.json";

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

  async function loadAll() {
    const response = await fetch(BUNDLE_URL, { cache: "no-cache" });
    if (!response.ok) {
      throw new Error("HTTP " + response.status + " while loading " + BUNDLE_URL);
    }
    const bundle = await response.json();

    const posts = Array.isArray(bundle.posts) ? bundle.posts : [];
    const decks = Array.isArray(bundle.stories) ? bundle.stories : [];
    const threads = Array.isArray(bundle.conversations) ? bundle.conversations : [];
    const threadsById = new Map();
    threads.forEach((t) => threadsById.set(t.id, t));

    return {
      profile: bundle.profile || {},
      keyMetrics: Array.isArray(bundle.keyMetrics) ? bundle.keyMetrics : [],
      experience: { items: Array.isArray(bundle.experience) ? bundle.experience : [] },
      projects: { items: Array.isArray(bundle.projects) ? bundle.projects : [] },
      education: { items: Array.isArray(bundle.education) ? bundle.education : [] },
      achievements: { items: Array.isArray(bundle.achievements) ? bundle.achievements : [] },
      competitions: { items: Array.isArray(bundle.competitions) ? bundle.competitions : [] },
      skills: bundle.skills || { groups: [], categories: [] },
      conversations: { threads },
      posts,
      decks,
      threads,
      threadsById
    };
  }

  window.PortfolioData = { loadAll, escapeHtml, safeUrl, readStorage, writeStorage };
})();
