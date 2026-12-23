/* ==========================================================================
   stories.js — Stories with image or solid colour, text below, progress bars,
   tap left/right, close, and "Reply to know more" opening the matching DM.
   ========================================================================== */

(function () {
  "use strict";

  const SLIDE_MS = 6000;
  const state = {
    decks: [],
    deckIndex: 0,
    slideIndex: 0,
    isOpen: false,
    timerId: null,
    onSeenDeck: null,
    onOpenDm: null,
    onCloseHash: null
  };

  let els = {};

  function cacheElements() {
    els = {
      overlay: document.getElementById("story-viewer"),
      stage: document.getElementById("story-stage"),
      progress: document.getElementById("story-progress"),
      deckTitle: document.getElementById("story-deck-title"),
      deckIcon: document.getElementById("story-deck-icon"),
      mediaWrap: document.getElementById("story-media-wrap"),
      image: document.getElementById("story-image"),
      accentLine: document.getElementById("story-accent-line"),
      caption: document.getElementById("story-caption"),
      replyBtn: document.getElementById("story-reply-btn"),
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

    els.stage.style.background = slide.color || deck.color || "#1F4FD8";
    els.deckTitle.textContent = deck.label;
    if (els.deckIcon) {
      els.deckIcon.style.background = deck.color || "#1F4FD8";
    }

    if (slide.image) {
      els.mediaWrap.hidden = false;
      els.image.src = slide.image;
      els.image.alt = slide.text || deck.label;
    } else {
      els.mediaWrap.hidden = true;
    }

    els.caption.textContent = slide.text || "";
    els.replyBtn.dataset.dm = slide.dm || "conv-about";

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
    if (!fromPopState && typeof state.onCloseHash === "function") state.onCloseHash();
  }

  function init(options) {
    cacheElements();
    state.decks = Array.isArray(options.decks) ? options.decks : [];
    state.onSeenDeck = options.onSeenDeck || null;
    state.onOpenDm = options.onOpenDm || null;
    state.onCloseHash = options.onCloseHash || null;

    els.closeBtn.addEventListener("click", () => close());
    els.tapNext.addEventListener("click", next);
    els.tapPrev.addEventListener("click", prev);
    els.replyBtn.addEventListener("click", () => {
      const dmId = els.replyBtn.dataset.dm || "conv-about";
      close(true);
      if (typeof state.onOpenDm === "function") state.onOpenDm(dmId);
    });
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

  window.PortfolioStories = { init, open, close, isOpen: () => state.isOpen };
})();
