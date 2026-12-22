/* ==========================================================================
   stories.js — Instagram-Grade Story Viewer
   Features: 3D cube deck flips, peeking neighbor decks, directional slide
   transitions, press-and-hold pause + chrome fade, swipe, keyboard & hearts.
   ========================================================================== */

(function () {
  "use strict";

  const SLIDE_DURATION_MS = 6000;
  const CUBE_HALF_MS = 240;
  const HOLD_THRESHOLD_MS = 180;
  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const state = {
    decks: [],
    deckIndex: 0,
    slideIndex: 0,
    paused: false,
    holding: false,
    isOpen: false,
    isFlipping: false,
    elapsed: 0,
    lastFrame: 0,
    rafId: null,
    holdTimer: null,
    didHold: false,
    touchStartX: 0,
    touchStartY: 0,
    likedSlides: new Set(),
    onSeenDeck: null,
    onOpenDm: null,
    onCloseHash: null,
    lastTrigger: null
  };

  let els = {};

  function cacheElements() {
    els = {
      overlay: document.getElementById("story-viewer"),
      stage: document.getElementById("story-stage"),
      progress: document.getElementById("story-progress"),
      deckAvatar: document.getElementById("story-deck-avatar"),
      deckTitle: document.getElementById("story-deck-title"),
      slideMeta: document.getElementById("story-slide-meta"),
      pauseBtn: document.getElementById("story-pause-btn"),
      iconPause: document.querySelector("#story-pause-btn .icon-pause"),
      iconPlay: document.querySelector("#story-pause-btn .icon-play"),
      closeBtn: document.getElementById("story-close-btn"),
      outerCloseBtn: document.getElementById("story-outer-close-btn"),
      prevBtn: document.getElementById("story-prev-btn"),
      nextBtn: document.getElementById("story-next-btn"),
      peekPrev: document.getElementById("story-peek-prev"),
      peekPrevBg: document.getElementById("peek-prev-bg"),
      peekPrevAvatar: document.getElementById("peek-prev-avatar"),
      peekPrevLabel: document.getElementById("peek-prev-label"),
      peekNext: document.getElementById("story-peek-next"),
      peekNextBg: document.getElementById("peek-next-bg"),
      peekNextAvatar: document.getElementById("peek-next-avatar"),
      peekNextLabel: document.getElementById("peek-next-label"),
      tapPrev: document.getElementById("story-tap-prev"),
      tapNext: document.getElementById("story-tap-next"),
      content: document.getElementById("story-content"),
      eyebrow: document.getElementById("story-eyebrow"),
      date: document.getElementById("story-date"),
      image: document.getElementById("story-image"),
      badge: document.getElementById("story-badge"),
      title: document.getElementById("story-title"),
      body: document.getElementById("story-body"),
      tags: document.getElementById("story-tags"),
      moreBtn: document.getElementById("story-more-btn"),
      heartBtn: document.getElementById("story-heart-btn"),
      heartBurst: document.getElementById("story-heart-burst")
    };
  }

  function currentDeck() {
    return state.decks[state.deckIndex] || null;
  }

  function currentSlide() {
    const deck = currentDeck();
    return deck && deck.slides ? deck.slides[state.slideIndex] || null : null;
  }

  function stopLoop() {
    if (state.rafId !== null) {
      cancelAnimationFrame(state.rafId);
      state.rafId = null;
    }
  }

  function updateProgressBars(activeRatio) {
    const fills = els.progress.querySelectorAll(".story-progress-fill");
    fills.forEach((fill, idx) => {
      if (idx < state.slideIndex) {
        fill.style.transform = "scaleX(1)";
      } else if (idx === state.slideIndex) {
        fill.style.transform = "scaleX(" + Math.min(1, Math.max(0, activeRatio)) + ")";
      } else {
        fill.style.transform = "scaleX(0)";
      }
    });
  }

  function tick(timestamp) {
    if (!state.isOpen || state.paused || state.holding || state.isFlipping || reducedMotion) {
      state.lastFrame = timestamp;
      return;
    }
    if (!state.lastFrame) state.lastFrame = timestamp;
    const delta = timestamp - state.lastFrame;
    state.lastFrame = timestamp;
    state.elapsed += delta;

    const ratio = state.elapsed / SLIDE_DURATION_MS;
    updateProgressBars(ratio);

    if (ratio >= 1) {
      next();
      return;
    }
    state.rafId = requestAnimationFrame(tick);
  }

  function startTimer() {
    stopLoop();
    state.lastFrame = 0;
    if (!reducedMotion && !state.paused && !state.holding && !state.isFlipping && state.isOpen) {
      state.rafId = requestAnimationFrame(tick);
    } else if (reducedMotion) {
      updateProgressBars(1);
    }
  }

  function renderProgressSegments(count) {
    els.progress.innerHTML = "";
    for (let i = 0; i < count; i += 1) {
      const seg = document.createElement("div");
      seg.className = "story-progress-seg";
      const fill = document.createElement("span");
      fill.className = "story-progress-fill";
      seg.appendChild(fill);
      els.progress.appendChild(seg);
    }
  }

  function updatePeekCards() {
    const prevDeck = state.decks[state.deckIndex - 1] || null;
    const nextDeck = state.decks[state.deckIndex + 1] || null;

    if (prevDeck && els.peekPrev) {
      els.peekPrev.hidden = false;
      els.peekPrevBg.src = prevDeck.slides[0]?.image || prevDeck.cover;
      els.peekPrevAvatar.src = prevDeck.cover;
      els.peekPrevLabel.textContent = prevDeck.label;
    } else if (els.peekPrev) {
      els.peekPrev.hidden = true;
    }

    if (nextDeck && els.peekNext) {
      els.peekNext.hidden = false;
      els.peekNextBg.src = nextDeck.slides[0]?.image || nextDeck.cover;
      els.peekNextAvatar.src = nextDeck.cover;
      els.peekNextLabel.textContent = nextDeck.label;
    } else if (els.peekNext) {
      els.peekNext.hidden = true;
    }

    if (els.prevBtn) els.prevBtn.disabled = state.deckIndex === 0 && state.slideIndex === 0;
  }

  function renderSlide(direction = "none") {
    const deck = currentDeck();
    const slide = currentSlide();
    if (!deck || !slide) {
      close();
      return;
    }

    if (typeof state.onSeenDeck === "function") {
      state.onSeenDeck(deck.id);
    }

    const theme = window.PortfolioData.themeName(slide.theme || deck.theme, "coral");
    els.stage.className = "story-stage theme-" + theme + (state.holding ? " is-holding" : "");

    renderProgressSegments(deck.slides.length);
    els.deckAvatar.src = deck.cover;
    els.deckAvatar.alt = deck.label + " cover";
    els.deckTitle.textContent = deck.label;
    els.slideMeta.textContent = (state.slideIndex + 1) + " / " + deck.slides.length;

    els.content.classList.remove("slide-from-right", "slide-from-left");
    if (!reducedMotion && (direction === "next" || direction === "prev")) {
      void els.content.offsetWidth;
      els.content.classList.add(direction === "next" ? "slide-from-right" : "slide-from-left");
    }

    els.eyebrow.textContent = slide.eyebrow || deck.label.toUpperCase();
    els.date.textContent = slide.date || "";
    els.date.hidden = !slide.date;

    const imgSrc = slide.image || deck.cover;
    const mediaFrame = els.image.parentElement;
    const syncFrameAspect = () => {
      if (!mediaFrame) return;
      const isWide = els.image.naturalWidth > 0 && els.image.naturalHeight > 0 &&
        (els.image.naturalWidth / els.image.naturalHeight) > 1.25;
      mediaFrame.classList.toggle("is-photo", isWide);
    };
    els.image.onload = syncFrameAspect;
    els.image.src = imgSrc;
    els.image.alt = slide.title || deck.label;
    if (els.image.complete) syncFrameAspect();

    els.badge.textContent = slide.badge || deck.label;
    els.badge.hidden = !slide.badge;
    els.title.textContent = slide.title || "";
    els.body.textContent = slide.body || "";

    els.tags.innerHTML = "";
    (Array.isArray(slide.tags) ? slide.tags : []).forEach((tag) => {
      const pill = document.createElement("span");
      pill.className = "story-tag";
      pill.textContent = tag;
      els.tags.appendChild(pill);
    });

    if (slide.conversationId) {
      els.moreBtn.hidden = false;
      els.moreBtn.dataset.conversationId = slide.conversationId;
    } else {
      els.moreBtn.hidden = true;
      delete els.moreBtn.dataset.conversationId;
    }

    if (els.heartBtn) {
      const key = deck.id + ":" + state.slideIndex;
      const liked = state.likedSlides.has(key);
      els.heartBtn.classList.toggle("is-liked", liked);
      els.heartBtn.setAttribute("aria-pressed", String(liked));
    }

    updatePeekCards();
    state.elapsed = 0;
    updateProgressBars(reducedMotion ? 1 : 0);
    startTimer();
  }

  function cubeSwitchDeck(targetDeckIndex, targetSlideIndex, direction) {
    if (state.isFlipping || targetDeckIndex < 0 || targetDeckIndex >= state.decks.length) return;
    stopLoop();

    if (reducedMotion) {
      state.deckIndex = targetDeckIndex;
      state.slideIndex = targetSlideIndex;
      if (history.replaceState) {
        history.replaceState(null, "", "#story/" + encodeURIComponent(currentDeck().id));
      }
      renderSlide("none");
      return;
    }

    state.isFlipping = true;
    const outClass = direction === "next" ? "cube-out-next" : "cube-out-prev";
    const inClass = direction === "next" ? "cube-in-next" : "cube-in-prev";

    els.stage.classList.remove("cube-out-next", "cube-in-next", "cube-out-prev", "cube-in-prev");
    void els.stage.offsetWidth;
    els.stage.classList.add(outClass);

    window.setTimeout(() => {
      state.deckIndex = targetDeckIndex;
      state.slideIndex = targetSlideIndex;
      if (history.replaceState) {
        history.replaceState(null, "", "#story/" + encodeURIComponent(currentDeck().id));
      }
      renderSlide("none");
      els.stage.classList.remove(outClass);
      void els.stage.offsetWidth;
      els.stage.classList.add(inClass);

      window.setTimeout(() => {
        els.stage.classList.remove(inClass);
        state.isFlipping = false;
        startTimer();
      }, 330);
    }, CUBE_HALF_MS);
  }

  function setPaused(nextPaused) {
    state.paused = Boolean(nextPaused);
    els.pauseBtn.setAttribute("aria-pressed", String(state.paused));
    els.pauseBtn.setAttribute("aria-label", state.paused ? "Resume story" : "Pause story");
    els.iconPause.hidden = state.paused;
    els.iconPlay.hidden = !state.paused;
    if (state.paused) stopLoop();
    else startTimer();
  }

  function spawnHeartBurst() {
    if (!els.heartBurst || reducedMotion) return;
    const drifts = [-18, -6, 8, 18];
    drifts.forEach((drift, idx) => {
      window.setTimeout(() => {
        const el = document.createElement("span");
        el.className = "burst-heart";
        el.style.setProperty("--drift", drift + "px");
        el.innerHTML = '<svg viewBox="0 0 24 24"><path d="M12 20.4l-1.3-1.2C5.2 14.3 2 11.4 2 7.8 2 4.9 4.2 2.8 7 2.8c1.6 0 3.2.8 4.1 2l.9 1.2.9-1.2c.9-1.2 2.5-2 4.1-2 2.8 0 5 2.1 5 5 0 3.6-3.2 6.5-8.7 11.4L12 20.4Z" fill="currentColor"/></svg>';
        els.heartBurst.appendChild(el);
        window.setTimeout(() => el.remove(), 950);
      }, idx * 75);
    });
  }

  function open(deckId, slideIndex = 0, triggerEl = null) {
    if (!state.decks.length) return;
    const foundIndex = state.decks.findIndex((d) => d.id === deckId);
    state.deckIndex = foundIndex >= 0 ? foundIndex : 0;
    const deck = currentDeck();
    state.slideIndex = Math.max(0, Math.min(slideIndex, deck.slides.length - 1));
    state.isOpen = true;
    state.isFlipping = false;
    state.holding = false;
    state.lastTrigger = triggerEl || document.activeElement;

    els.overlay.hidden = false;
    document.body.classList.add("modal-open");
    setPaused(false);
    renderSlide("none");

    if (history.replaceState) {
      history.replaceState(null, "", "#story/" + encodeURIComponent(deck.id));
    }
    els.closeBtn.focus({ preventScroll: true });
  }

  function close(skipHashReset = false) {
    if (!state.isOpen) return;
    state.isOpen = false;
    state.holding = false;
    state.isFlipping = false;
    window.clearTimeout(state.holdTimer);
    stopLoop();
    els.overlay.hidden = true;
    document.body.classList.remove("modal-open");

    if (!skipHashReset && typeof state.onCloseHash === "function") {
      state.onCloseHash();
    }
    if (state.lastTrigger && typeof state.lastTrigger.focus === "function") {
      state.lastTrigger.focus({ preventScroll: true });
    }
  }

  function next() {
    if (state.isFlipping) return;
    const deck = currentDeck();
    if (!deck) return;
    if (state.slideIndex < deck.slides.length - 1) {
      state.slideIndex += 1;
      renderSlide("next");
      return;
    }
    if (state.deckIndex < state.decks.length - 1) {
      cubeSwitchDeck(state.deckIndex + 1, 0, "next");
      return;
    }
    close();
  }

  function prev() {
    if (state.isFlipping) return;
    if (state.slideIndex > 0) {
      state.slideIndex -= 1;
      renderSlide("prev");
      return;
    }
    if (state.deckIndex > 0) {
      const targetIdx = state.deckIndex - 1;
      cubeSwitchDeck(targetIdx, state.decks[targetIdx].slides.length - 1, "prev");
      return;
    }
    state.elapsed = 0;
    updateProgressBars(0);
    startTimer();
  }

  function bindHoldToPause(el) {
    const startHold = () => {
      state.didHold = false;
      window.clearTimeout(state.holdTimer);
      state.holdTimer = window.setTimeout(() => {
        state.holding = true;
        state.didHold = true;
        els.stage.classList.add("is-holding");
        stopLoop();
      }, HOLD_THRESHOLD_MS);
    };
    const endHold = () => {
      window.clearTimeout(state.holdTimer);
      if (state.holding) {
        state.holding = false;
        els.stage.classList.remove("is-holding");
        startTimer();
      }
    };
    el.addEventListener("pointerdown", startHold);
    el.addEventListener("pointerup", endHold);
    el.addEventListener("pointercancel", endHold);
    el.addEventListener("pointerleave", endHold);
  }

  function bindEvents() {
    els.closeBtn.addEventListener("click", () => close());
    if (els.outerCloseBtn) els.outerCloseBtn.addEventListener("click", () => close());

    els.prevBtn.addEventListener("click", prev);
    els.nextBtn.addEventListener("click", next);

    if (els.peekPrev) {
      els.peekPrev.addEventListener("click", () => {
        if (state.deckIndex > 0) cubeSwitchDeck(state.deckIndex - 1, 0, "prev");
      });
    }
    if (els.peekNext) {
      els.peekNext.addEventListener("click", () => {
        if (state.deckIndex < state.decks.length - 1) cubeSwitchDeck(state.deckIndex + 1, 0, "next");
      });
    }

    bindHoldToPause(els.tapPrev);
    bindHoldToPause(els.tapNext);

    els.tapPrev.addEventListener("click", () => {
      if (state.didHold) { state.didHold = false; return; }
      prev();
    });
    els.tapNext.addEventListener("click", () => {
      if (state.didHold) { state.didHold = false; return; }
      next();
    });

    els.pauseBtn.addEventListener("click", () => setPaused(!state.paused));

    if (els.heartBtn) {
      els.heartBtn.addEventListener("click", () => {
        const deck = currentDeck();
        if (!deck) return;
        const key = deck.id + ":" + state.slideIndex;
        const liked = state.likedSlides.has(key);
        if (liked) state.likedSlides.delete(key);
        else {
          state.likedSlides.add(key);
          spawnHeartBurst();
        }
        els.heartBtn.classList.toggle("is-liked", !liked);
        els.heartBtn.setAttribute("aria-pressed", String(!liked));
      });
    }

    els.moreBtn.addEventListener("click", () => {
      const convId = els.moreBtn.dataset.conversationId || "conv-intro";
      close(true);
      if (typeof state.onOpenDm === "function") {
        state.onOpenDm(convId, "story");
      }
    });

    els.overlay.addEventListener("click", (event) => {
      if (event.target === els.overlay) close();
    });

    // Touch swipe: horizontal = 3D cube deck flip, down = dismiss
    els.stage.addEventListener("touchstart", (e) => {
      if (!e.touches.length) return;
      state.touchStartX = e.touches[0].clientX;
      state.touchStartY = e.touches[0].clientY;
    }, { passive: true });

    els.stage.addEventListener("touchend", (e) => {
      if (!e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - state.touchStartX;
      const dy = e.changedTouches[0].clientY - state.touchStartY;
      if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy)) {
        if (dx < 0) {
          if (state.deckIndex < state.decks.length - 1) cubeSwitchDeck(state.deckIndex + 1, 0, "next");
          else close();
        } else if (state.deckIndex > 0) {
          cubeSwitchDeck(state.deckIndex - 1, 0, "prev");
        }
      } else if (dy > 95 && Math.abs(dy) > Math.abs(dx)) {
        close();
      }
    }, { passive: true });

    document.addEventListener("visibilitychange", () => {
      if (!state.isOpen) return;
      if (document.hidden) stopLoop();
      else startTimer();
    });

    document.addEventListener("keydown", (event) => {
      if (!state.isOpen) return;
      if (event.key === "Escape") {
        event.preventDefault();
        close();
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        next();
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        prev();
      } else if (event.key === " ") {
        event.preventDefault();
        setPaused(!state.paused);
      }
    });
  }

  function init(options) {
    cacheElements();
    state.decks = Array.isArray(options.decks) ? options.decks : [];
    state.onSeenDeck = options.onSeenDeck || null;
    state.onOpenDm = options.onOpenDm || null;
    state.onCloseHash = options.onCloseHash || null;
    bindEvents();
  }

  window.PortfolioStories = {
    init,
    open,
    close,
    isOpen: () => state.isOpen
  };
})();
