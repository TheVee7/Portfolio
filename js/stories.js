// Enhance the inline story only when the browser can display a modal.
(() => {
  const parent = document.querySelector('#story');
  const trigger = parent.querySelector('summary');
  const dialog = document.querySelector('dialog.story');
  if (!dialog.showModal) return;

  const deck = parent.querySelector('.deck');
  const slides = [...deck.querySelectorAll('.slide')];
  const bars = deck.querySelectorAll('.progress i');
  const pause = deck.querySelector('#pause');
  const sound = deck.querySelector('#sound');
  const prev = deck.querySelector('.left');
  const next = deck.querySelector('.right');
  const finish = deck.querySelector('.finish');
  const skip = deck.querySelector('.toolbar a');
  const hint = deck.querySelector('.hint');
  const counter = deck.querySelector('.counter');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const computer = document.querySelector('.computer');
  const durations = slides.map(slide => Number(slide.dataset.seconds) * 1000);
  let opener = trigger;
  let index = 0, paused = true, elapsed = 0, start, frame, touch, hintTimer;
  let audio, suppressClickUntil = 0;

  function read(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, value); } catch { /* Optional preferences. */ }
  }

  // One short, low-volume click. No audio is requested during automatic playback.
  const Audio = window.AudioContext || window.webkitAudioContext;
  let muted = read('story-muted') === 'yes';
  function labelSound() {
    sound.hidden = !Audio;
    sound.textContent = muted ? 'Sound off' : 'Sound on';
    sound.setAttribute('aria-pressed', String(!muted));
  }
  function clickSound(forward) {
    if (muted || !Audio) return;
    try {
      audio ??= new Audio();
      if (audio.state === 'suspended') audio.resume().catch(() => {});
      const oscillator = audio.createOscillator();
      const volume = audio.createGain();
      const t = audio.currentTime;
      oscillator.frequency.setValueAtTime(forward ? 690 : 480, t);
      oscillator.frequency.exponentialRampToValueAtTime(forward ? 470 : 300, t + .06);
      volume.gain.setValueAtTime(0, t);
      volume.gain.linearRampToValueAtTime(.045, t + .004);
      volume.gain.exponentialRampToValueAtTime(.0001, t + .075);
      oscillator.connect(volume).connect(audio.destination);
      oscillator.start(t);
      oscillator.stop(t + .08);
    } catch {
      sound.hidden = true;
    }
  }
  sound.onclick = () => {
    muted = !muted;
    save('story-muted', muted ? 'yes' : 'no');
    labelSound();
    if (!muted) clickSound(true);
  };

  function tick() {
    const progress = Math.min(1, (elapsed + performance.now() - start) / durations[index]);
    if (!motion.matches) bars[index].style.setProperty('--progress', progress);
    if (progress < 1) frame = requestAnimationFrame(tick);
    else show(index + 1);
  }
  function playback(stop) {
    cancelAnimationFrame(frame);
    if (!paused && stop) elapsed += performance.now() - start;
    paused = stop;
    pause.textContent = stop ? 'Play' : 'Pause';
    if (!paused && !pause.hidden) {
      start = performance.now();
      frame = requestAnimationFrame(tick);
    }
  }
  function hideHint() {
    clearTimeout(hintTimer);
    hint.hidden = true;
  }
  function show(n, manual = false) {
    if (n < 0 || n >= slides.length) return;
    const forward = n > index;
    const focused = document.activeElement;
    cancelAnimationFrame(frame);
    hideHint();
    index = n;
    const last = n === slides.length - 1;
    slides.forEach((slide, i) => {
      slide.hidden = i !== n;
      bars[i].style.setProperty('--progress', i < n || (i === n && (last || motion.matches)) ? 1 : 0);
    });
    prev.disabled = !n;
    next.disabled = last;
    finish.hidden = !last;
    skip.hidden = last;
    pause.hidden = last;
    counter.textContent = (n + 1) + ' / ' + slides.length;
    dialog.scrollTop = 0;
    elapsed = 0;
    playback(paused);
    if (last && [next, pause, skip].includes(focused)) finish.querySelector('.primary').focus({preventScroll:true});
    if ((!n && focused === prev) || (!last && finish.contains(focused))) next.focus({preventScroll:true});
    if (manual) clickSound(forward);
  }

  function step(delta) {
    show(index + delta, true);
  }
  pause.onclick = () => playback(!paused);
  prev.onclick = next.onclick = event => {
    if (performance.now() >= suppressClickUntil) step(event.currentTarget === next ? 1 : -1);
  };
  dialog.addEventListener('click', e => {
    if (e.target.closest('button, a') || performance.now() < suppressClickUntil) return;
    step(e.clientX < dialog.clientWidth / 2 ? -1 : 1);
  });
  deck.addEventListener('touchstart', e => {
    touch = e.touches.length === 1 && e.target.closest('.frames') ? e.touches[0] : null;
  }, {passive:true});
  deck.addEventListener('touchend', e => {
    if (!touch) return;
    const dx = e.changedTouches[0].clientX - touch.clientX;
    const dy = e.changedTouches[0].clientY - touch.clientY;
    if (Math.abs(dx) > Math.max(45, Math.abs(dy) * 1.4)) {
      suppressClickUntil = performance.now() + 350;
      step(dx < 0 ? 1 : -1);
    }
    touch = null;
  });
  dialog.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'ArrowRight') step(1);
    else if (e.key === ' ' && !pause.hidden && !e.repeat) playback(!paused);
    else return;
    e.preventDefault();
  });
  document.addEventListener('visibilitychange', () => {
    if (dialog.open && document.hidden) playback(true);
  });
  motion.addEventListener('change', () => { if (dialog.open && motion.matches) playback(true); });

  function open() {
    if (dialog.open) return;
    paused = motion.matches;
    suppressClickUntil = 0;
    dialog.append(deck);
    dialog.showModal();
    labelSound();
    show(0);
    if (!read('story-hint-seen')) {
      if (matchMedia('(pointer: fine)').matches) hint.textContent = 'Click left to go back · Click right to continue';
      hint.hidden = false;
      hintTimer = setTimeout(hideHint, 4500);
      save('story-hint-seen', 'yes');
    }
  }
  function dismiss() {
    if (!dialog.open) return;
    cancelAnimationFrame(frame);
    hideHint();
    touch = null;
    dialog.close();
    parent.append(deck);
    opener.focus({preventScroll:true});
  }
  function exit() {
    dismiss();
    if (history.state?.viewer === 'story') history.back();
    else history.replaceState(null, '', location.pathname + location.search);
  }
  function launch(event) {
    opener = event.currentTarget;
    event.preventDefault();
    history.pushState({viewer:'story'}, '', '#story');
    open();
  }
  trigger.onclick = computer.onclick = launch;
  computer.setAttribute('role', 'button');
  computer.setAttribute('aria-haspopup', 'dialog');
  computer.addEventListener('keydown', event => {
    if (event.key !== ' ' || event.repeat) return;
    event.preventDefault();
    computer.click();
  });
  dialog.querySelector('.close').onclick = exit;
  dialog.addEventListener('cancel', event => { event.preventDefault(); exit(); });
  function route() {
    if (location.hash === '#story') open();
    else dismiss();
  }
  window.addEventListener('popstate', route);
  window.addEventListener('DOMContentLoaded', route);
})();
