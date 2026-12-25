import { clockReading, nextChoice, preferredTopic, composeEmail, copyDraft } from './logic.js';

const $ = selector => document.querySelector(selector);
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const mast = $('.mast');
const menu = $('#directory');
const mobile = matchMedia('(max-width: 860px)');
const toggle = $('#menu');

function updateHeader() {
  mast.classList.toggle('compact', scrollY > 24);
}
window.addEventListener('scroll', updateHeader, {passive: true});
updateHeader();
toggle.addEventListener('click', () => {
  if (!mobile.matches || menu.open || !menu.showModal) return;
  menu.showModal();
  menu.scrollTop = 0;
  toggle.setAttribute('aria-expanded', 'true');
});
menu.addEventListener('click', event => {
  if (event.target === menu || event.target.closest('a,.close')) menu.close();
});
menu.addEventListener('close', () => toggle.setAttribute('aria-expanded', 'false'));
mobile.addEventListener('change', () => { if (!mobile.matches && menu.open) menu.close(); });

if (typeof menu.showModal === 'function') mast.classList.add('enhanced');
const themeButton = $('.theme');
function showThemeName() {
  const night = document.documentElement.dataset.theme === 'dark';
  themeButton.title = night ? 'Switch to light mode' : 'Switch to dark mode';
  themeButton.setAttribute('aria-label', themeButton.title);
}
themeButton.addEventListener('click', () => {
  const mode = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = mode;
  try { localStorage.setItem('sl-office', mode); } catch {}
  showThemeName();
});
showThemeName();
themeButton.hidden = false;

// Bring the foreground into view together, even on a slow connection.
const crew = $('.crew');
if (crew) {
  const ready = () => crew.classList.add('loaded');
  const images = Array.from(crew.querySelectorAll('img'));
  Promise.allSettled(images.map(image => image.decode?.())).then(ready);
  window.addEventListener('load', ready, {once: true});
}
const clock = $('.clock');
if (clock) {
  clock.hidden = false;
  const hands = clock.querySelectorAll('i');
  let timer;
  function tick() {
    clearTimeout(timer);
    if (document.hidden) return;
    const now = Date.now();
    const {angles, label} = clockReading(now);
    hands.forEach((hand, i) => { hand.style.transform = 'rotate(' + angles[i] + 'deg)'; });
    if (clock.title !== label) {
      clock.setAttribute('aria-label', 'Time in India, ' + label);
      clock.title = label;
    }
    timer = setTimeout(tick, 1000 - now % 1000 + 5);
  }
  document.addEventListener('visibilitychange', tick);
  window.addEventListener('pageshow', tick);
  tick();
}

// Every example is readable without JS. Enhance it into a keyboard-friendly selector.
document.querySelectorAll('[data-switcher]').forEach(section => {
  const controls = section.querySelector('.pick');
  const buttons = [...controls.querySelectorAll('button')];
  const routed = section.hasAttribute('data-routed');
  const byHash = () => buttons.find(b => b.dataset.key === location.hash.slice(1));
  function activate(active, updateAddress = false) {
    for (const option of buttons) {
      const selected = option === active;
      option.setAttribute('aria-pressed', String(selected));
      const panel = document.getElementById(option.getAttribute('aria-controls'));
      if (panel.classList.contains('fragment')) panel.setAttribute('aria-hidden',String(!selected));
      else panel.hidden = !selected;
    }
    if (updateAddress && routed && active.dataset.key !== location.hash.slice(1)) {
      try {history.replaceState(null,'','#'+active.dataset.key);} catch {}
    }
  }
  buttons.forEach((button,i) => {
    button.addEventListener('click', () => activate(button,true));
    button.addEventListener('keydown', event => {
      const next = nextChoice(event.key, i, buttons.length);
      if (next == null) return;
      event.preventDefault();
      const target = buttons[next];
      target.focus();
      activate(target,true);
    });
  });
  if (routed) window.addEventListener('hashchange', () => {
    const button = byHash();
    if (button) activate(button);
  });
  activate((routed && byHash()) || buttons[0]);
  section.classList.add('is-ready');
  controls.hidden = false;
});

if ('IntersectionObserver' in window && !reduced.matches) {
  const appear = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) {
      entry.target.classList.add('arrived');
      appear.unobserve(entry.target);
    }
  },{threshold:0.22});
  document.querySelectorAll('.paperpreview').forEach(block=>appear.observe(block));
}
const topic = $('#topic');
if (topic) {
  document.querySelector("#draft").hidden = false;
  const message = $('#message'), status = $('#status'), copy = $('#copy');
  const drafts = new Map([...topic.options].map(option => [option.value, option.dataset.draft]));
  topic.value = preferredTopic(location.search, drafts, topic.value);
  const email = $('#email-draft');
  const destination = email ? 'your email app' : 'LinkedIn';
  let revision = 0;
  function updateActions() {
    revision++;
    status.textContent = '';
    copy.disabled = !message.value.trim();
    if (email) {
      email.hidden = copy.disabled;
      email.href = composeEmail(email.dataset.address, topic.selectedOptions[0].text, message.value);
    }
  }
  function changeDraft() {
    message.value = drafts.get(topic.value);
    updateActions();
  }
  topic.addEventListener('change', changeDraft);
  message.addEventListener('input', () => {
    drafts.set(topic.value, message.value);
    updateActions();
  });
  changeDraft();
  copy.addEventListener('click', async () => {
    const request = revision;
    const ok = await copyDraft(message.value, text => navigator.clipboard.writeText(text), () => {
      if (request !== revision) return false;
      message.focus();
      message.select();
      return document.execCommand('copy');
    });
    // Don't show a stale success message if a visitor has edited the draft.
    if (request !== revision) return;
    status.textContent = ok ? 'Copied. Paste into ' + destination + ' to send.'
      : 'Text selected. Use your device’s Copy command, then paste into ' + destination + '.';
  });
}

const canvas = $('.stellar canvas');
if (canvas) {
  import('./studio.js')
    .then(m => {
      m.start(canvas, () => reduced.matches);
      canvas.tabIndex = 0;
    })
    .catch(() => { canvas.hidden = true; canvas.parentElement.classList.remove('ready'); });
}
