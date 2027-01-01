// The page and links work without JS. Enhance disclosures with native dialogs.
(() => {
  const $ = selector => document.querySelector(selector);
  const menu = $('#menu');
  const nav = $('#nav');
  const toggle = open => {
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('expanded', open);
  };
  menu.onclick = () => toggle(!nav.classList.contains('expanded'));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !document.querySelector("dialog[open]") && nav.classList.contains('expanded')) {
      toggle(false);
      menu.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('header,dialog') || event.target.closest('header a')) toggle(false);
  });
  document.addEventListener('focusin', event => {
    if (!event.target.closest('header,dialog')) toggle(false);
  });

  const profile = $('#profile');
  function revealProfile() {
    if (!profile || location.hash !== '#profile') return;
    profile.open = true;
    profile.querySelector('summary').focus({preventScroll:true});
    profile.scrollIntoView();
  }

  if (profile) profile.addEventListener('toggle', () => {
    if (profile.open) profile.scrollIntoView();
    else if (location.hash === '#profile') history.replaceState(null, '', location.pathname);
  });

  window.addEventListener('popstate', revealProfile);
  document.addEventListener('DOMContentLoaded', revealProfile);

  const terminal = $('.computer .terminal');
  if (terminal) {
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    const messages = [terminal.textContent, 'Know the\nuser.', 'Find the\nreal\nproblem.', 'Ship what\nmatters.'];
    let timer, message, length;
    function type() {
      const text = messages[message];
      terminal.textContent = text.slice(0, length);
      if (length === text.length) {
        message = (message + 1) % messages.length;
        length = 0;
        timer = setTimeout(type, 2800);
      } else {
        timer = setTimeout(type, length++ === 0 ? 450 : 125);
      }
    }
    function resetTerminal() {
      clearTimeout(timer);
      if (motion.matches || document.hidden) {
        terminal.textContent = messages[0];
        return;
      }
      message = length = 0;
      type();
    }
    motion.addEventListener('change', resetTerminal);
    document.addEventListener('visibilitychange', resetTerminal);
    resetTerminal();
  }

  const filters = document.querySelectorAll('[data-show]');
  if (filters.length) {
    function filter(value) {
      const entries = document.querySelectorAll('[data-kind]');
      let count = 0;
      for (const row of entries) {
        row.hidden = value !== 'all' && value !== row.dataset.kind;
        if (!row.hidden) count++;
      }
      filters.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.show === value)));
      $('.filters [role=status]').textContent = count + ' entries';
    }
    const selected = new URLSearchParams(location.search).get('show');
    if (['projects', 'internships'].includes(selected)) filter(selected);
    filters.forEach(b => b.onclick = () => {
      filter(b.dataset.show);
      history.replaceState(null, '', b.dataset.show === 'all' ? location.pathname : '?show=' + b.dataset.show);
    });
  }
  document.documentElement.classList.add('js');
})();
