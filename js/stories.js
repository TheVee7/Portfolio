/* ==========================================================================
   stories.js — Minimal Story Viewer (one real image + short line)
   ========================================================================== */

(function () {
  "use strict";

  const SLIDE_MS = 5500;
  const state = {
    decks: [],
    deckIndex: 0,
    slideIndex: 0,
    isOpen: false,
    timerId: null,
    onSeenDeck: null,
    onCloseHash: null
  };

  let els = {};

  function cacheElements() {
    els = {
      overlay: document.getElementById("story-viewer"),
      progress: document.getElementById("story-progress"),
      deckAvatar: document.getElementById("story-deck-avatar"),
      deckTitle: document.getElementById("story-deck-title"),
      image: document.getElementById("story-image"),
      caption: document.getElementById("story-caption"),
      closeBtn: document.getElementById("story-close-btn"),
      tapPrev: document.getElementById("story-tap-prev"),
      tapNext: document.getElementById("story-tap-next")
    };
  }

  function clearTimer() {
    if (state.timerId !== null) {
      window.clearTimeout(state.timerId);
      state.timerId = null;
    }
  }

  function renderSlide() {
    const deck = state.decks[state.deckIndex];
    if (!deck || !deck.slides || !deck.slides[state.slideIndex]) {
      close();
      return;
    }
    const slide = deck.slides[state.slideIndex];

    if (typeof state.onSeenDeck === "function") state.onSeenDeck(deck.id);

    els.deckAvatar.src = deck.cover;
    els.deckTitle.textContent = deck.label;
    els.image.src = slide.image;
    els.image.alt = slide.caption || deck.label;
    els.caption.textContent = slide.caption || "";

    els.progress.innerHTML = "";
    deck.slides.forEach((_, idx) => {
      const seg = document.createElement("div");
      seg.className = "story-progress-seg";
      const fill = document.createElement("span");
      fill.className = "story-progress-fill";
      fill.style.transform = idx <= state.slideIndex ? "scaleX(1)" : "scaleX(0)";
      seg.appendChild(fill);
      els.progress.appendChild(seg);
    });

    clearTimer();
    state.timerId = window.setTimeout(next, SLIDE_MS);
  }

  function next() {
    const deck = state.decks[state.deckIndex];
    if (!deck) return;
    if (state.slideIndex + 1 < deck.slides.length) {
      state.slideIndex += 1;
      renderSlide();
    } else if (state.deckIndex + 1 < state.decks.length) {
      state.deckIndex += 1;
      state.slideIndex = 0;
      renderSlide();
    } else {
      close();
    }
  }

  function prev() {
    if (state.slideIndex > 0) {
      state.slideIndex -= 1;
      renderSlide();
    } else if (state.deckIndex > 0) {
      state.deckIndex -= 1;
      state.slideIndex = state.decks[state.deckIndex].slides.length - 1;
      renderSlide();
    }
  }

  function open(deckId) {
    const idx = state.decks.findIndex((d) => d.id === deckId);
    if (idx < 0) return;
    state.deckIndex = idx;
    state.slideIndex = 0;
    state.isOpen = true;
    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    if (history.pushState) {
      history.pushState({ modal: "story", id: deckId }, "", "#story/" + encodeURIComponent(deckId));
    }
    renderSlide();
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    state.isOpen = false;
    clearTimer();
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");
    if (!fromPopState && typeof state.onCloseHash === "function") {
      state.onCloseHash();
    }
  }

  function init(options) {
    cacheElements();
    state.decks = Array.isArray(options.decks) ? options.decks : [];
    state.onSeenDeck = options.onSeenDeck || null;
    state.onCloseHash = options.onCloseHash || null;

    els.closeBtn.addEventListener("click", () => close());
    els.tapNext.addEventListener("click", next);
    els.tapPrev.addEventListener("click", prev);
    els.overlay.addEventListener("click", (e) => {
      if (e.target === els.overlay) close();
    });

    document.addEventListener("keydown", (e) => {
      if (!state.isOpen) return;
      if (e.key === "Escape") close();
      else if (e.key === "ArrowRight") next();
      else if (e.key === "ArrowLeft") prev();
    });
  }

  window.PortfolioStories = {
    init,
    open,
    close,
    isOpen: () => state.isOpen
  };
})();
