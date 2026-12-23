(() => {
  'use strict';
  const settings = document.getElementById('visitor-settings');
  if (!settings || settings.dataset.ready) return;
  settings.dataset.ready = 'yes';
  const key = 'anton-visitor-choice-v1';
  const lifetime = 180 * 86400000;
  const live = location.origin === 'https://www.antonnicholas.org.uk';
  const read = () => {
    try {
      const v = JSON.parse(localStorage.getItem(key));
      if (v && ['allow','decline'].includes(v.choice) && v.until > Date.now()) return v.choice;
    } catch (_) {}
    return '';
  };
  let active = false;
  let timer;
  let opened = false;
  function enable() {
    if (!live || active || read() !== 'allow') return;
    active = true;
    window.sc_project = 223118;
    window.sc_invisible = 1;
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.statcounter.com/counter/counter.js';
    document.head.appendChild(script);
    const expiry = JSON.parse(localStorage.getItem(key)).until;
    function check() {
      if (read() !== 'allow') return location.reload();
      timer = setTimeout(check, Math.min(86400000, Math.max(500, expiry - Date.now())));
    }
    check();
  }
  const box = document.createElement('section');
  box.className = 'visitor-choice';
  box.id = 'visitor-choice';
  box.setAttribute('aria-labelledby','visitor-title');
  box.innerHTML = `
    <style>
      .visitor-choice{position:fixed;z-index:10000;bottom:0;left:0;right:0;background:#f7f3ea;color:#302820;border-top:3px double #91764d;box-shadow:0 -4px 16px #31251414;padding:.75rem 1rem calc(.75rem + env(safe-area-inset-bottom));max-height:55vh;overflow:auto;font:1rem/1.35 'EB Garamond',Georgia,serif}
      .visitor-choice[hidden]{display:none}
      .visitor-choice .choice-inner{max-width:50rem;margin:auto;display:flex;align-items:center;gap:1rem}
      .visitor-choice p{margin:.15rem 0}
      .visitor-choice summary,.visitor-choice a{color:#783d30;cursor:pointer;text-decoration:underline}
      .visitor-choice .options{display:flex;gap:.5rem}
      .visitor-choice button{cursor:pointer;background:#fffaf0;border:1px solid #876747;border-radius:3px;padding:.42rem .8rem;color:#57392c;font:inherit;min-width:5rem;min-height:44px}
      .visitor-choice button:hover,.visitor-choice button:focus-visible{background:#e8dfcb}
      .visitor-choice button:focus-visible,.visitor-choice summary:focus-visible,.visitor-choice a:focus-visible{outline:3px solid #783d30;outline-offset:2px}
      @media screen{html.visitor-open{scroll-padding-bottom:var(--visitor-space)}html.visitor-open body{padding-bottom:var(--visitor-space)}}
      @media print{.visitor-choice,#visitor-settings{display:none!important}}
      @media(min-width:761px) and (max-height:600px){.visitor-choice .options{position:sticky;top:0;align-self:flex-start}}
      @media(max-width:760px){.visitor-choice .choice-inner{display:block}.visitor-choice .options{--edge:calc(.75rem + env(safe-area-inset-bottom));position:sticky;bottom:calc(-1 * var(--edge));margin:.5rem 0 calc(-1 * var(--edge));padding:.35rem 0 var(--edge);background:#f7f3ea}.visitor-choice button{flex:1}}
    </style>
    <div class="choice-inner"><div>
    <strong id="visitor-title">May we use visitor statistics?</strong>
    <p>With your permission, StatCounter uses cookies and similar browser storage to show us which pages you visit, your approximate location and whether you return.</p>
    <details><summary>Privacy and your choices</summary>
    <p>Anton and Saida use these statistics to understand readership. StatCounter receives your IP address, browser details, referring page and the pages you open. Visits can be linked across days on this browser. <a href="https://statcounter.com/about/cookies/">StatCounter’s cookie details</a>.</p>
    <p>Declining leaves the whole site available. We remember your choice on this browser for 180 days. You can change it below in the footer at any time. Withdrawal stops future StatCounter tracking. You can clear third-party cookies in your browser.</p>
    <p>Separate <a href="https://ahrefs.com/web-analytics">Ahrefs</a> statistics continue without cookies. Ahrefs counts visits and pages and estimates location without linking visitors across days.</p>
    </details><p role="status"></p></div>
    <div class="options"><button type="button" data-choice="allow">Allow</button><button type="button" data-choice="decline">Decline</button></div></div>`;
  document.body.prepend(box); // first in the page, so keyboard and screen-reader users meet it first
  // Keep the end of the page, and whatever has keyboard focus, clear of the banner.
  const root = document.documentElement;
  function space() {
    root.classList.toggle('visitor-open', !box.hidden);
    root.style.setProperty('--visitor-space', box.offsetHeight + 'px');
  }
  if ('ResizeObserver' in window) new ResizeObserver(space).observe(box);
  const status = box.querySelector('[role="status"]');
  function close() {
    box.hidden = true;
    settings.setAttribute('aria-expanded','false');
    space();
    if (opened) settings.focus({preventScroll:true});
    opened = false;
  }
  settings.hidden = false;
  settings.onclick = () => {
    opened = true;
    box.hidden = false;
    settings.setAttribute('aria-expanded','true');
    space();
    status.textContent = read() === 'allow' ? 'Currently allowed.' : 'Currently off.';
    box.querySelector('summary').focus();
  };
  box.addEventListener('keydown', event => {
    if (event.key === 'Escape' && read()) close();
  });
  function clearVisitor() {
    // StatCounter also keeps identifiers in browser storage, not only in cookies.
    const theirs = /^(statcounter[._]|sc_|(record|heatmap|detect)_223118$)/;
    for (const store of ['localStorage','sessionStorage']) {
      try {
        Object.keys(window[store]).filter(name => theirs.test(name)).forEach(name => window[store].removeItem(name));
      } catch (_) {}
    }
    for (const name of ['sc_is_visitor_unique','sc_is_visitor_unique_223118','sc_medium_source','sc_session_fallback']) {
      for (const domain of ['','; Domain=antonnicholas.org.uk','; Domain=www.antonnicholas.org.uk']) {
        document.cookie = name + '=; Max-Age=0; Path=/; SameSite=Lax' + domain;
      }
    }
  }
  box.querySelectorAll('button').forEach(button => {
    button.onclick = () => {
      const choice = button.dataset.choice;
      try {
        localStorage.setItem(key, JSON.stringify({choice, until:Date.now()+lifetime}));
      } catch (_) {
        if (choice === 'allow') {
          status.textContent = 'Your browser could not save this choice. StatCounter is off.';
          return;
        }
        try { localStorage.removeItem(key); } catch (_) {}
      }
      close();
      if (choice === 'allow') enable();
      else {
        clearVisitor();
        if (active) location.reload();
      }
    };
  });
  function sync() {
    const choice = read();
    if (active && choice !== 'allow') {
      clearTimeout(timer);
      clearVisitor();
      location.reload();
      return;
    }
    if (choice !== 'allow') clearVisitor(); // also covers consent that has expired
    if (choice) close();
    else { box.hidden = false; settings.setAttribute('aria-expanded','true'); space(); }
    if (choice === 'allow') enable();
  }
  window.addEventListener('storage', sync);
  window.addEventListener('pageshow', sync);
  sync();
})();
