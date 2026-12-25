// The fixture is served at /_qa/ on a loopback server only. It uses our own pages.
const result = document.querySelector('#result');
const list = document.querySelector('ol');
let frame, win, doc, total = 0, failed = 0;
const unexpected = [];
const $ = query => doc.querySelector(query);
const all = query => [...doc.querySelectorAll(query)];
const check = (condition, message) => { if (!condition) throw new Error(message); };
const visible = el => !!(el && el.getClientRects().length && win.getComputedStyle(el).visibility !== 'hidden');
const tick = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));

async function run(name, action) {
  total++;
  const item = document.createElement('li');
  list.appendChild(item);
  item.textContent = name;
  result.textContent = 'Running check ' + total;
  try {
    await action();
    item.textContent = 'PASS · ' + name;
    item.dataset.state = 'pass';
  } catch (error) {
    failed++;
    item.dataset.state = 'fail';
    item.textContent = 'FAIL · ' + name + ' — ' + error.message;
  }
}

async function visit(path, width=1366, scripting=true) {
  frame?.remove();
  frame = document.createElement('iframe');
  frame.width = width;
  frame.height = 880;
  frame.title = 'Test page';
  if (!scripting) frame.sandbox = 'allow-same-origin';
  const loaded = new Promise((resolve,reject) => {
    const timer = setTimeout(() => reject(new Error('Load timed out at ' + path)), 10000);
    frame.onload = () => { clearTimeout(timer); resolve(); };
  });
  frame.src = path;
  document.body.appendChild(frame);
  await loaded;
  win = frame.contentWindow;
  doc = frame.contentDocument;
  check(doc && $('main'), 'Could not open ' + path);
  win.addEventListener('error', e => unexpected.push(e.message));
  win.addEventListener('unhandledrejection', e => unexpected.push(String(e.reason)));
  await doc.fonts.ready;
  const css = doc.createElement('style');
  css.textContent = '*,*:before,*:after{transition:none!important;animation:none!important;scroll-behavior:auto!important}';
  doc.head.appendChild(css);
  await tick();
}

async function loadedScene() {
  const end = performance.now()+6000;
  while (!$('.stellar.ready') && performance.now() < end) await tick();
  check(visible($('.stellar.ready canvas')), 'Interactive logo did not render');
  const canvas = $('canvas');
  check(canvas.width > 1 && canvas.tabIndex===0, 'Logo surface or keyboard support missing');
  check(win.getComputedStyle(canvas).touchAction.includes('pan-y'), 'Logo traps scrolling');
  canvas.focus({preventScroll:true});
  canvas.dispatchEvent(new win.KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
}

const sizes = [[320,640],[390,844],[768,1024],[860,800],[861,650],[1440,900],[1920,800]];
for (const path of ['/','/about/','/services/','/solutions/','/contact/','/terms/','/privacy-policy/','/404.html']) {
  await run('Responsive layout, images and fonts · ' + path + ' · 7 widths', async () => {
    await visit(path);
    check(all('h1').length === 1 && visible($('h1')), 'Primary heading missing');
    for (const font of ['Display','Body','Space']) {
      const faces = await doc.fonts.load('700 16px ' + font);
      check(faces.length > 0 && faces.every(f => f.status === 'loaded'), 'Font failed ' + font);
    }
    await Promise.all(Array.from(doc.images, i => { i.loading='eager'; return i.decode(); }));
    for (const [width, height] of sizes) {
      frame.width=width;
      frame.height=height;
      await tick();
      const w = doc.documentElement.clientWidth;
      check(doc.documentElement.scrollWidth <= w+1, 'Horizontal overflow at ' + width);
      check(visible($('#menu')) === (width<=860), 'Menu visibility at ' + width);
      check(visible($('.mast nav')) === (width>860), 'Desktop nav at ' + width);
      if (path==='/') {
        const clock = $('.clock').getBoundingClientRect();
        check(clock.y >= $('.mast').getBoundingClientRect().bottom-1, 'Clock hits header at ' + width);
        check(clock.x>=0 && clock.right<=w && clock.width>0, 'Clock outside screen at ' + width);
      }
    }
  });
}

await run('India clock and crew', async () => {
  await visit('/');
  const local = () => new Date(Date.now()+19800000).toISOString().slice(11,16)+' IST';
  check([local(),new Date(Date.now()+19800000-1000).toISOString().slice(11,16)+' IST'].includes($('.clock').title), 'Time label');
  check(all('.clock i').length === 3 && all('.clock i').every(i => i.style.transform.includes('rotate')), 'Hands');
  check($('.crew.loaded'), 'Crew not loaded');
});
await run('Theme remembered on navigation', async () => {
  await visit('/');
  const theme = doc.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  $('.theme').click();
  check(doc.documentElement.dataset.theme===theme, 'Theme toggle');
  await visit('/services/');
  check((doc.documentElement.dataset.theme || 'light')===theme, 'Stored preference');
  $('.theme').click();
});
await run('Mobile menu, dismissal and resizing', async () => {
  await visit('/about/',390);
  $('#menu').click();
  check($('#directory').open && $('#menu').getAttribute('aria-expanded')==='true','Menu open');
  check($('#directory nav a[href="/services/"]'), 'Services menu link');
  $('.close').click();
  await tick();
  check(!$('#directory').open && $('#menu').getAttribute('aria-expanded')==='false','Menu close');
  $('#menu').click();
  frame.width=1150;
  await tick();
  check(!$('#directory').open && !visible($('#menu')), 'Resize to desktop');
});
await run('3D logo, keyboard and leadership', async () => {
  await visit('/about/');
  await loadedScene();
  $('#leadership summary').click();
  check(visible($('#leadership ul')), 'Leadership disclosure');
});
await run('Five FAQ disclosures', async () => {
  await visit('/');
  check(all('#questions summary').length===5, 'FAQ count');
  for (const summary of all('#questions summary')) {
    summary.click();
    check(visible(summary.parentNode.querySelector('p')), 'Answer not displayed');
  }
});
await run('Smart Brief fields and keyboard selection', async () => {
  await visit('/solutions/');
  const buttons = all('.pick button');
  for (const [i,button] of buttons.entries()) {
    button.click();
    check(visible($('#fragment-'+i)) && all('.fragment').filter(visible).length===1, 'Tab ' + i);
    check(all('#fragment-'+i+' dd').length===3,'Example fields');
  }
  buttons[2].dispatchEvent(new win.KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  check(visible($('#fragment-0')), 'Keyboard wrap');
  buttons[0].dispatchEvent(new win.KeyboardEvent('keydown',{key:'End',bubbles:true}));
  check(visible($('#fragment-2')), 'Keyboard end');
});
for (const key of ['itsm','csm','spm','irm']) {
  await run(key.toUpperCase()+' service selection, details and enquiry', async () => {
    await visit('/');
    $('[data-key="'+key+'"]').click();
    check(visible($('#case-'+key)), 'Incorrect scenario');
    await visit($('#case-'+key+' a').getAttribute('href'));
    check(visible($('#case-'+key+' .scope')) && all('.case').filter(visible).length===1,'Module details');
    await visit($('#case-'+key+' a').getAttribute('href'));
    check($('#topic').value===key,'Topic lost');
  });
}
await run('Draft persistence, clipboard success and denial', async () => {
  await visit('/contact/?topic=unrecognised');
  const topic=$('#topic'), message=$('#message'), copy=$('#copy');
  check(topic.value==='project', 'Unknown topic');
  const select = v => { topic.value=v; topic.dispatchEvent(new win.Event('change')); };
  const edit = t => { message.value=t; message.dispatchEvent(new win.Event('input')); };
  select('smart-brief');
  check(message.value.includes('Smart Brief'), 'Wrong draft');
  edit('   ');
  check(copy.disabled, 'Empty copy enabled');
  edit('Show sample');
  select('spm');
  select('smart-brief');
  check(message.value==='Show sample','Draft lost');
  const mock = {writeText: async text => {mock.last=text;}};
  Object.defineProperty(win.navigator,'clipboard',{value:mock,configurable:true});
  copy.click();
  await tick();
  check(mock.last==='Show sample' && $('#status').textContent.includes('Copied.'),'Clipboard success');
  mock.writeText=async () => {throw Error('Denied');};
  doc.execCommand=()=>false;
  copy.click();
  await tick();
  check($('#status').textContent.includes('Text selected') && message.selectionEnd===message.value.length, 'Manual copy');
});
await run('Script-free mobile fallback', async () => {
  await visit('/',360,false);
  check(all('.mast nav a').filter(visible).length===5 && !visible($('#menu')), 'Navigation');
  check(!visible($('.clock')) && !visible($('.theme')), 'Inactive controls visible');
  check(all('.case').filter(visible).length===4 && all('.fragment').filter(visible).length===3, 'Hidden examples');
});
await run('Portable build with local assets and embedded 3D renderer', async () => {
  await visit('/_offline/index.html');
  check(visible($('.clock')) && $('.is-ready'),'Offline scripts');
  await visit('/_offline/about/index.html');
  await loadedScene();
});
await run('No uncaught runtime errors', () => check(!unexpected.length, unexpected.join(' / ')));
frame?.remove();
result.textContent = (total-failed)+' of '+total+' checks passed · '+failed+' failed';
result.dataset.result = failed ? 'fail' : 'pass';
