/* ==========================================================================
   stories.js — Stories with image or solid colour, animated progress bars,
   pause/resume on hold or toggle button, prefers-reduced-motion support,
   tap left/right, close, and "Reply to know more" opening the matching DM.
   ========================================================================== */

(function () {
  "use strict";

  const SLIDE_MS = 6000;
  const HOLD_THRESHOLD_MS = 220;

  const state = {
    decks: [],
    deckIndex: 0,
    slideIndex: 0,
    isOpen: false,
    isPaused: false,
    holdStartedAt: 0,
    holdTriggered: false,
    startedAt: 0,
    remainingMs: SLIDE_MS,
    timerId: null,
    onSeenDeck: null,
    onOpenDm: null,
    onCloseHash: null,
    onOpen: null,
    onClose: null,
    reduceMotionQuery: null
  };

  let els = {};

  function prefersReducedMotion() {
    return Boolean(state.reduceMotionQuery && state.reduceMotionQuery.matches);
  }

  function cacheElements() {
    els = {
      overlay: document.getElementById("story-viewer"),
      stage: document.getElementById("story-stage"),
      progress: document.getElementById("story-progress"),
      deckTitle: document.getElementById("story-deck-title"),
      deckIcon: document.getElementById("story-deck-icon"),
      pauseBtn: document.getElementById("story-pause-btn"),
      mediaWrap: document.getElementById("story-media-wrap"),
      image: document.getElementById("story-image"),
      accentLine: document.getElementById("story-accent-line"),
      caption: document.getElementById("story-caption"),
      replyBtn: document.getElementById("story-reply-btn"),
      closeBtn: document.getElementById("story-close-btn"),
      tapPrev: document.getElementById("story-tap-prev"),
      tapNext: document.getElementById("story-tap-next"),
      bodyArea: document.getElementById("story-body-area")
    };
  }

  function clearTimer() {
    if (state.timerId !== null) {
      window.clearTimeout(state.timerId);
      state.timerId = null;
    }
  }

  function updatePauseUi() {
    if (els.stage) els.stage.classList.toggle("is-paused", state.isPaused);
    if (els.pauseBtn) {
      els.pauseBtn.setAttribute("aria-pressed", String(state.isPaused));
      els.pauseBtn.setAttribute("aria-label", state.isPaused ? "Resume story" : "Pause story");
      els.pauseBtn.innerHTML = state.isPaused
        ? '<svg viewBox="0 0 24 24" aria-hidden="true"><polygon points="8,6 19,12 8,18" fill="currentColor"/></svg>'
        : '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="5" width="3.5" height="14" rx="1" fill="currentColor"/><rect x="13.5" y="5" width="3.5" height="14" rx="1" fill="currentColor"/></svg>';
    }
  }

  function scheduleAdvance(ms) {
    clearTimer();
    if (prefersReducedMotion() || state.isPaused) return;
    state.remainingMs = Math.max(0, ms);
    state.startedAt = Date.now();
    state.timerId = window.setTimeout(next, state.remainingMs);
  }

  function pause() {
    if (!state.isOpen || state.isPaused) return;
    state.isPaused = true;
    if (!prefersReducedMotion() && state.startedAt > 0) {
      state.remainingMs = Math.max(0, state.remainingMs - (Date.now() - state.startedAt));
    }
    clearTimer();
    updatePauseUi();
  }

  function resume() {
    if (!state.isOpen || !state.isPaused) return;
    state.isPaused = false;
    updatePauseUi();
    scheduleAdvance(state.remainingMs);
  }

  function togglePause() {
    if (state.isPaused) resume();
    else pause();
  }

  function renderSlide() {
    const deck = state.decks[state.deckIndex];
    if (!deck || !deck.slides || !deck.slides[state.slideIndex]) {
      close();
      return;
    }
    const slide = deck.slides[state.slideIndex];
    if (typeof state.onSeenDeck === "function") state.onSeenDeck(deck.id);

    state.isPaused = false;
    state.remainingMs = SLIDE_MS;
    state.startedAt = 0;
    updatePauseUi();

    els.stage.style.background = slide.color || deck.color || "#1F4FD8";
    els.stage.style.setProperty("--story-ms", SLIDE_MS + "ms");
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
    const reduced = prefersReducedMotion();
    deck.slides.forEach((_, idx) => {
      const seg = document.createElement("div");
      seg.className = "story-progress-seg";
      const fill = document.createElement("span");
      fill.className = "story-progress-fill";
      if (idx < state.slideIndex || (idx === state.slideIndex && reduced)) {
        fill.style.transform = "scaleX(1)";
      } else if (idx === state.slideIndex) {
        fill.classList.add("is-animating");
      } else {
        fill.style.transform = "scaleX(0)";
      }
      seg.appendChild(fill);
      els.progress.appendChild(seg);
    });

    scheduleAdvance(SLIDE_MS);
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
    if (typeof state.onOpen === "function") state.onOpen(els.overlay);
  }

  function close(fromPopState = false) {
    if (!state.isOpen) return;
    state.isOpen = false;
    state.isPaused = false;
    clearTimer();
    updatePauseUi();
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");
    if (typeof state.onClose === "function") state.onClose();
    if (!fromPopState && typeof state.onCloseHash === "function") state.onCloseHash();
  }

  function bindHoldToPause(target) {
    if (!target) return;
    let holdTimer = null;
    const onDown = () => {
      state.holdStartedAt = Date.now();
      state.holdTriggered = false;
      window.clearTimeout(holdTimer);
      holdTimer = window.setTimeout(() => {
        if (state.holdStartedAt > 0) {
          state.holdTriggered = true;
          pause();
        }
      }, HOLD_THRESHOLD_MS);
    };
    const onUp = () => {
      state.holdStartedAt = 0;
      window.clearTimeout(holdTimer);
      holdTimer = null;
      if (state.holdTriggered) {
        resume();
        window.setTimeout(() => {
          state.holdTriggered = false;
        }, 60);
      }
    };
    target.addEventListener("pointerdown", onDown);
    target.addEventListener("pointerup", onUp);
    target.addEventListener("pointercancel", onUp);
    target.addEventListener("pointerleave", onUp);
  }

  function init(options) {
    cacheElements();
    state.decks = Array.isArray(options.decks) ? options.decks : [];
    state.onSeenDeck = options.onSeenDeck || null;
    state.onOpenDm = options.onOpenDm || null;
    state.onCloseHash = options.onCloseHash || null;
    state.onOpen = options.onOpen || null;
    state.onClose = options.onClose || null;
    if (window.matchMedia) {
      state.reduceMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    }

    els.closeBtn.addEventListener("click", () => close());
    if (els.pauseBtn) {
      els.pauseBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        togglePause();
      });
    }

    bindHoldToPause(els.tapPrev);
    bindHoldToPause(els.tapNext);
    bindHoldToPause(els.bodyArea);

    els.tapNext.addEventListener("click", () => {
      if (state.holdTriggered) {
        state.holdTriggered = false;
        return;
      }
      next();
    });
    els.tapPrev.addEventListener("click", () => {
      if (state.holdTriggered) {
        state.holdTriggered = false;
        return;
      }
      prev();
    });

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
      else if (e.key === " " && e.target === document.body) {
        e.preventDefault();
        togglePause();
      }
    });
  }

  window.PortfolioStories = { init, open, close, isOpen: () => state.isOpen };
})();
