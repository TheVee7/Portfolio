/* Story Deck & Know More Panel — vanilla JS, zero dependencies.
   All slide and panel text lives in index.html and works without JS. */
(function () {
  "use strict";

  var body = document.body;
  var deck = document.getElementById("story-deck");
  if (!deck) return;

  var slides = Array.prototype.slice.call(deck.querySelectorAll(".slide-entry"));
  var total = slides.length;
  if (!total) return;

  var progressButtons = Array.prototype.slice.call(deck.querySelectorAll(".progress-seg"));
  var counterEl = document.getElementById("deck-counter");
  var mobileHintEl = document.getElementById("deck-mobile-hint");
  var prevBtn = document.getElementById("deck-prev-btn");
  var nextBtn = document.getElementById("deck-next-btn");
  var mobilePrevBtn = document.getElementById("deck-mobile-prev");
  var mobileNextBtn = document.getElementById("deck-mobile-next");
  var tapPrev = document.getElementById("deck-tap-prev");
  var tapNext = document.getElementById("deck-tap-next");
  var backdrop = document.getElementById("panel-backdrop");
  var liveRegion = document.getElementById("deck-live");
  var startBtn = document.getElementById("btn-start-story");

  var state = {
    view: "home", // "home" | "deck"
    index: 0,     // 0-based slide index
    panelOpen: false,
    lastTrigger: null
  };

  function pad2(n) {
    return n < 10 ? "0" + n : String(n);
  }

  function parseHash() {
    var h = (window.location.hash || "").replace(/^#/, "");
    var match = /^story\/(\d+)(\/more)?$/.exec(h);
    if (match) {
      var n = parseInt(match[1], 10);
      if (n >= 1 && n <= total) {
        return { view: "deck", index: n - 1, panelOpen: Boolean(match[2]) };
      }
    }
    return { view: "home", index: 0, panelOpen: false };
  }

  function setHash(targetHash, replace) {
    if (window.location.hash === targetHash || (targetHash === "" && !window.location.hash)) return;
    var url = window.location.pathname + window.location.search + targetHash;
    if (replace && window.history && window.history.replaceState) {
      window.history.replaceState(null, "", url);
    } else if (window.history && window.history.pushState) {
      window.history.pushState(null, "", url);
    } else {
      window.location.hash = targetHash;
    }
  }

  function announce(msg) {
    if (!liveRegion) return;
    liveRegion.textContent = "";
    window.setTimeout(function () {
      liveRegion.textContent = msg;
    }, 10);
  }

  function render(prevIndex, shouldFocus) {
    var isDeck = state.view === "deck";
    body.classList.toggle("is-home-view", !isDeck);
    body.classList.toggle("is-deck-view", isDeck);

    var homeScreen = document.getElementById("home");
    if (homeScreen) {
      homeScreen.setAttribute("aria-hidden", isDeck ? "true" : "false");
    }
    deck.setAttribute("aria-hidden", isDeck ? "false" : "true");

    var activeSlide = slides[state.index];
    var accent = activeSlide ? activeSlide.getAttribute("data-accent") || "neutral" : "neutral";
    deck.setAttribute("data-accent", accent);

    slides.forEach(function (slide, idx) {
      var active = isDeck && idx === state.index;
      slide.classList.toggle("is-active", active);
      slide.classList.toggle("is-before", idx < state.index);
      slide.classList.toggle("is-after", idx > state.index);
      slide.classList.toggle("is-panel-open", active && state.panelOpen);
      slide.setAttribute("aria-hidden", active ? "false" : "true");

      var panel = slide.querySelector(".know-panel");
      if (panel) {
        panel.setAttribute("aria-hidden", active && state.panelOpen ? "false" : "true");
      }
      var openBtn = slide.querySelector(".js-open-panel");
      if (openBtn) {
        openBtn.setAttribute("aria-expanded", active && state.panelOpen ? "true" : "false");
      }
    });

    if (backdrop) {
      backdrop.classList.toggle("is-open", isDeck && state.panelOpen);
      backdrop.setAttribute("aria-hidden", isDeck && state.panelOpen ? "false" : "true");
    }

    progressButtons.forEach(function (btn, idx) {
      btn.classList.toggle("is-active", idx === state.index);
      btn.classList.toggle("is-done", idx < state.index);
      btn.setAttribute("aria-current", idx === state.index ? "step" : "false");
    });

    var label = pad2(state.index + 1) + " / " + pad2(total);
    if (counterEl) counterEl.textContent = label;
    if (mobileHintEl) mobileHintEl.textContent = label;

    var atStart = state.index === 0;
    var atEnd = state.index === total - 1;
    if (prevBtn) prevBtn.disabled = atStart;
    if (nextBtn) nextBtn.disabled = atEnd;
    if (mobilePrevBtn) mobilePrevBtn.disabled = atStart;
    if (mobileNextBtn) mobileNextBtn.disabled = atEnd;
    if (tapPrev) tapPrev.disabled = atStart;
    if (tapNext) tapNext.disabled = atEnd;

    if (isDeck && activeSlide) {
      var titleEl = activeSlide.querySelector(".slide-title");
      var chapterEl = activeSlide.querySelector(".slide-chapter");
      var titleText = (chapterEl ? chapterEl.textContent + ": " : "") + (titleEl ? titleEl.textContent : "");
      if (state.panelOpen) {
        announce("Opened details for " + titleText);
        if (shouldFocus) {
          var closePanelBtn = activeSlide.querySelector(".panel-close");
          if (closePanelBtn) closePanelBtn.focus();
        }
      } else {
        if (prevIndex !== state.index || shouldFocus) {
          announce("Slide " + (state.index + 1) + " of " + total + ". " + titleText);
        }
        if (shouldFocus && state.lastTrigger) {
          state.lastTrigger.focus();
          state.lastTrigger = null;
        }
      }
    } else if (!isDeck && shouldFocus && startBtn) {
      startBtn.focus();
    }
  }

  function applyRoute(next, options) {
    options = options || {};
    var prevIndex = state.index;
    var wasDeck = state.view === "deck";
    var wasPanel = state.panelOpen;
    state.view = next.view;
    state.index = next.index;
    state.panelOpen = next.view === "deck" && next.panelOpen;

    var targetHash = next.view === "deck"
      ? "#story/" + (state.index + 1) + (state.panelOpen ? "/more" : "")
      : "";

    if (options.updateHash !== false) {
      setHash(targetHash, Boolean(options.replace));
    }

    var shouldFocus = Boolean(options.focus) || (wasPanel && !state.panelOpen) || (!wasPanel && state.panelOpen) || (wasDeck && ! (state.view === "deck"));
    render(prevIndex, shouldFocus);
  }

  function goHome() {
    state.lastTrigger = null;
    applyRoute({ view: "home", index: 0, panelOpen: false }, { focus: true });
  }

  function goSlide(idx) {
    var clamped = Math.max(0, Math.min(total - 1, idx));
    if (state.view === "deck" && state.index === clamped && !state.panelOpen) return;
    applyRoute({ view: "deck", index: clamped, panelOpen: false });
  }

  function openPanel(triggerEl) {
    if (triggerEl) state.lastTrigger = triggerEl;
    applyRoute({ view: "deck", index: state.index, panelOpen: true }, { focus: true });
  }

  function closePanel() {
    if (!state.panelOpen) return;
    applyRoute({ view: "deck", index: state.index, panelOpen: false }, { focus: true });
  }

  // Click bindings
  if (startBtn) {
    startBtn.addEventListener("click", function (e) {
      e.preventDefault();
      goSlide(0);
    });
  }

  var closeDeckBtn = document.getElementById("deck-close-btn");
  if (closeDeckBtn) {
    closeDeckBtn.addEventListener("click", function (e) {
      e.preventDefault();
      goHome();
    });
  }

  [prevBtn, mobilePrevBtn, tapPrev].forEach(function (el) {
    if (!el) return;
    el.addEventListener("click", function () {
      if (!state.panelOpen) goSlide(state.index - 1);
    });
  });

  [nextBtn, mobileNextBtn, tapNext].forEach(function (el) {
    if (!el) return;
    el.addEventListener("click", function () {
      if (!state.panelOpen) goSlide(state.index + 1);
    });
  });

  progressButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var idx = parseInt(btn.getAttribute("data-go"), 10);
      if (!isNaN(idx)) goSlide(idx);
    });
  });

  deck.querySelectorAll(".js-open-panel").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      var sIdx = parseInt(btn.getAttribute("data-slide-idx"), 10);
      if (!isNaN(sIdx)) state.index = sIdx;
      openPanel(btn);
    });
  });

  deck.querySelectorAll(".panel-close").forEach(function (btn) {
    btn.addEventListener("click", function () {
      closePanel();
    });
  });

  if (backdrop) {
    backdrop.addEventListener("click", function () {
      closePanel();
    });
  }

  // Keyboard navigation
  document.addEventListener("keydown", function (e) {
    if (state.view !== "deck") return;

    if (e.key === "Escape") {
      e.preventDefault();
      if (state.panelOpen) {
        closePanel();
      } else {
        goHome();
      }
      return;
    }

    if (state.panelOpen) return;

    var tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;

    if (e.key === "ArrowRight") {
      e.preventDefault();
      goSlide(state.index + 1);
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      goSlide(state.index - 1);
    }
  });

  // Swipe support on the slide stage (ignored when panel is open)
  var stage = document.getElementById("deck-stage");
  if (stage) {
    var touchStartX = 0;
    var touchStartY = 0;
    var tracking = false;

    stage.addEventListener("touchstart", function (e) {
      if (state.view !== "deck" || state.panelOpen) return;
      if (e.touches.length !== 1) return;
      touchStartX = e.touches[0].clientX;
      touchStartY = e.touches[0].clientY;
      tracking = true;
    }, { passive: true });

    stage.addEventListener("touchend", function (e) {
      if (!tracking || state.view !== "deck" || state.panelOpen) return;
      tracking = false;
      var t = e.changedTouches[0];
      var dx = t.clientX - touchStartX;
      var dy = t.clientY - touchStartY;
      if (Math.abs(dx) >= 48 && Math.abs(dx) > Math.abs(dy) * 1.4) {
        if (dx < 0) goSlide(state.index + 1);
        else goSlide(state.index - 1);
      }
    }, { passive: true });
  }

  // History navigation
  window.addEventListener("hashchange", function () {
    applyRoute(parseHash(), { updateHash: false });
  });

  // ========================================================================
  // Interactive Visual 1: Timeline bar (Who I am)
  // ========================================================================
  function initTimeline() {
    var root = document.querySelector("[data-widget='timeline']");
    if (!root) return;
    var readout = root.querySelector(".js-tl-readout");
    var dataScript = root.querySelector(".js-tl-data");
    if (!readout || !dataScript) return;

    var items;
    try {
      items = JSON.parse(dataScript.textContent);
    } catch (err) {
      return;
    }

    var triggers = Array.prototype.slice.call(root.querySelectorAll("[data-tl-id]"));

    function select(id) {
      var info = items[id];
      if (!info) return;
      triggers.forEach(function (el) {
        var active = el.getAttribute("data-tl-id") === id;
        el.setAttribute("aria-pressed", active ? "true" : "false");
        el.classList.toggle("is-selected", active);
        var rect = el.querySelector(".tl-seg-bar");
        if (rect) {
          var isDashed = el.getAttribute("data-tl-kind") === "paused";
          if (active) {
            rect.setAttribute("fill", isDashed ? "#8A5A00" : "#14161A");
            rect.setAttribute("stroke", isDashed ? "#8A5A00" : "#14161A");
          } else {
            rect.setAttribute("fill", isDashed ? "#FFFFFF" : "#5C6370");
            rect.setAttribute("stroke", isDashed ? "#8A5A00" : "#FAFAF8");
          }
        }
      });
      readout.innerHTML = "";
      var p1 = document.createElement("p");
      var strong = document.createElement("strong");
      strong.textContent = info.line1;
      p1.appendChild(strong);
      var p2 = document.createElement("p");
      p2.textContent = info.line2;
      readout.appendChild(p1);
      readout.appendChild(p2);
    }

    triggers.forEach(function (el) {
      var id = el.getAttribute("data-tl-id");
      el.addEventListener("click", function () { select(id); });
      el.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          select(id);
        }
      });
    });

    // Default active segment
    select("gradright");
  }

  // ========================================================================
  // Interactive Visual 2: Stepper (GradRight, and reused for CuriousPi)
  // ========================================================================
  function initSteppers() {
    document.querySelectorAll("[data-widget='stepper']").forEach(function (root) {
      var dataScript = root.querySelector(".js-stepper-data");
      var panelEl = root.querySelector(".js-step-panel");
      if (!dataScript || !panelEl) return;

      var steps;
      try {
        steps = JSON.parse(dataScript.textContent);
      } catch (err) {
        return;
      }

      var btns = Array.prototype.slice.call(root.querySelectorAll(".step-btn"));
      var nodes = Array.prototype.slice.call(root.querySelectorAll("[data-step-node]"));
      var lines = Array.prototype.slice.call(root.querySelectorAll("[data-step-line]"));
      var accent = root.getAttribute("data-accent-hex") || "#1F4FD8";

      function select(idx) {
        var step = steps[idx];
        if (!step) return;
        btns.forEach(function (b, i) {
          b.setAttribute("aria-selected", i === idx ? "true" : "false");
          b.setAttribute("tabindex", i === idx ? "0" : "-1");
        });
        nodes.forEach(function (n, i) {
          var circle = n.querySelector("circle, rect");
          var text = n.querySelector(".svg-step-num");
          if (circle) {
            if (i <= idx) {
              circle.setAttribute("fill", i === idx ? accent : "#FFFFFF");
              circle.setAttribute("stroke", accent);
              circle.setAttribute("stroke-width", "2");
            } else {
              circle.setAttribute("fill", "#FFFFFF");
              circle.setAttribute("stroke", "#E3E4E8");
              circle.setAttribute("stroke-width", "1.5");
            }
          }
          if (text) {
            text.setAttribute("fill", i === idx ? "#FFFFFF" : (i < idx ? accent : "#5C6370"));
          }
        });
        lines.forEach(function (l, i) {
          l.setAttribute("stroke", i < idx ? accent : "#E3E4E8");
        });

        panelEl.innerHTML = "";
        var p = document.createElement("p");
        var strong = document.createElement("strong");
        strong.textContent = step.label + ": ";
        p.appendChild(strong);
        p.appendChild(document.createTextNode(step.text));
        panelEl.appendChild(p);
      }

      btns.forEach(function (b, idx) {
        b.addEventListener("click", function () { select(idx); });
        b.addEventListener("keydown", function (e) {
          if (e.key === "ArrowRight") {
            e.preventDefault();
            var next = (idx + 1) % btns.length;
            select(next);
            btns[next].focus();
          } else if (e.key === "ArrowLeft") {
            e.preventDefault();
            var prev = (idx - 1 + btns.length) % btns.length;
            select(prev);
            btns[prev].focus();
          }
        });
      });

      select(0);
    });
  }

  // ========================================================================
  // Interactive Visual 3: Chess Lens key switch
  // ========================================================================
  function initChessSwitch() {
    var root = document.querySelector("[data-widget='chess-switch']");
    if (!root) return;

    var btns = Array.prototype.slice.call(root.querySelectorAll("[data-mode]"));
    var box = root.querySelector(".js-chess-node");
    var titleTxt = root.querySelector(".js-chess-node-title");
    var subTxt = root.querySelector(".js-chess-node-sub");
    var detailEl = root.querySelector(".js-chess-detail");
    var dataScript = root.querySelector(".js-chess-data");
    if (!detailEl || !dataScript) return;

    var modes;
    try {
      modes = JSON.parse(dataScript.textContent);
    } catch (err) {
      return;
    }

    function select(mode) {
      var info = modes[mode];
      if (!info) return;
      btns.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-mode") === mode ? "true" : "false");
      });
      if (box && titleTxt && subTxt) {
        if (mode === "key") {
          box.setAttribute("fill", "#00796B");
          box.setAttribute("stroke", "#00796B");
          titleTxt.setAttribute("fill", "#FFFFFF");
          subTxt.setAttribute("fill", "#FFFFFF");
        } else {
          box.setAttribute("fill", "#FFFFFF");
          box.setAttribute("stroke", "#00796B");
          titleTxt.setAttribute("fill", "#14161A");
          subTxt.setAttribute("fill", "#5C6370");
        }
        titleTxt.textContent = info.nodeTitle;
        subTxt.textContent = info.nodeSub;
      }

      detailEl.innerHTML = "";
      info.rows.forEach(function (row) {
        var div = document.createElement("div");
        div.className = "mode-detail-row";
        var s = document.createElement("strong");
        s.textContent = row.label + ": ";
        var sp = document.createElement("span");
        sp.textContent = row.text;
        div.appendChild(s);
        div.appendChild(sp);
        detailEl.appendChild(div);
      });
    }

    btns.forEach(function (b, idx) {
      b.addEventListener("click", function () {
        select(b.getAttribute("data-mode"));
      });
      b.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          var next = (idx + 1) % btns.length;
          select(btns[next].getAttribute("data-mode"));
          btns[next].focus();
        }
      });
    });

    select("nokey");
  }

  // ========================================================================
  // Interactive Visual 4: Plantables count vs effort switch
  // ========================================================================
  function initPlantablesSwitch() {
    var root = document.querySelector("[data-widget='plantables-switch']");
    if (!root) return;

    var btns = Array.prototype.slice.call(root.querySelectorAll("[data-pl-mode]"));
    var viewCount = root.querySelector(".js-pl-count");
    var viewEffort = root.querySelector(".js-pl-effort");
    var readout = root.querySelector(".js-pl-readout");
    var dataScript = root.querySelector(".js-pl-data");
    if (!readout || !dataScript) return;

    var modes;
    try {
      modes = JSON.parse(dataScript.textContent);
    } catch (err) {
      return;
    }

    function select(mode) {
      var info = modes[mode];
      if (!info) return;
      btns.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-pl-mode") === mode ? "true" : "false");
      });
      if (viewCount) viewCount.setAttribute("style", mode === "count" ? "" : "display:none");
      if (viewEffort) viewEffort.setAttribute("style", mode === "effort" ? "" : "display:none");
      readout.innerHTML = "";
      var p = document.createElement("p");
      var s = document.createElement("strong");
      s.textContent = info.label + ": ";
      p.appendChild(s);
      p.appendChild(document.createTextNode(info.text));
      readout.appendChild(p);
    }

    btns.forEach(function (b, idx) {
      b.addEventListener("click", function () {
        select(b.getAttribute("data-pl-mode"));
      });
      b.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          var next = (idx + 1) % btns.length;
          select(btns[next].getAttribute("data-pl-mode"));
          btns[next].focus();
        }
      });
    });

    select("count");
  }

  // ========================================================================
  // Interactive Visual 5: Compost360 curve + flat line switch
  // ========================================================================
  function initCompostChart() {
    var root = document.querySelector("[data-widget='compost-chart']");
    if (!root) return;

    var modeBtns = Array.prototype.slice.call(root.querySelectorAll("[data-cp-mode]"));
    var stageBtns = Array.prototype.slice.call(root.querySelectorAll("[data-cp-stage]"));
    var activeGroup = root.querySelector(".js-cp-active-curve");
    var flatGroup = root.querySelector(".js-cp-flat-line");
    var readout = root.querySelector(".js-cp-readout");
    var dataScript = root.querySelector(".js-cp-data");
    if (!readout || !dataScript) return;

    var cfg;
    try {
      cfg = JSON.parse(dataScript.textContent);
    } catch (err) {
      return;
    }

    var currentMode = "active";
    var currentStage = "thermophilic";

    function update() {
      modeBtns.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-cp-mode") === currentMode ? "true" : "false");
      });
      if (activeGroup) activeGroup.setAttribute("style", currentMode === "active" ? "" : "display:none");
      if (flatGroup) flatGroup.setAttribute("style", currentMode === "flat" ? "" : "display:none");

      stageBtns.forEach(function (el) {
        var st = el.getAttribute("data-cp-stage");
        var selected = currentMode === "active" && st === currentStage;
        el.setAttribute("aria-pressed", selected ? "true" : "false");
        var dot = el.querySelector(".js-cp-dot");
        if (dot) {
          dot.setAttribute("fill", selected ? "#C2412D" : "#FFFFFF");
          dot.setAttribute("r", selected ? "6" : "4.5");
        }
      });

      readout.innerHTML = "";
      var p = document.createElement("p");
      var s = document.createElement("strong");
      if (currentMode === "flat") {
        s.textContent = "No composting: ";
        p.appendChild(s);
        p.appendChild(document.createTextNode(cfg.flat));
      } else {
        var stObj = cfg.stages[currentStage];
        if (!stObj) return;
        s.textContent = stObj.label + ": ";
        p.appendChild(s);
        p.appendChild(document.createTextNode(stObj.text));
      }
      readout.appendChild(p);
    }

    modeBtns.forEach(function (b, idx) {
      b.addEventListener("click", function () {
        currentMode = b.getAttribute("data-cp-mode");
        update();
      });
      b.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          var next = (idx + 1) % modeBtns.length;
          currentMode = modeBtns[next].getAttribute("data-cp-mode");
          update();
          modeBtns[next].focus();
        }
      });
    });

    stageBtns.forEach(function (el) {
      var st = el.getAttribute("data-cp-stage");
      el.addEventListener("click", function () {
        currentMode = "active";
        currentStage = st;
        update();
      });
      el.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          currentMode = "active";
          currentStage = st;
          update();
        }
      });
    });

    update();
  }

  // Hide static duplicate text-equiv lists only once interactive widgets are initialized
  function collapseTextEquivs() {
    document.querySelectorAll(".js-sr-equiv").forEach(function (el) {
      el.classList.add("sr-only");
    });
  }

  initTimeline();
  initSteppers();
  initChessSwitch();
  initPlantablesSwitch();
  initCompostChart();
  collapseTextEquivs();

  // Apply initial hash route without pushing extra history entry
  applyRoute(parseHash(), { updateHash: false });
})();
