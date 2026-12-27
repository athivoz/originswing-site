(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ok = typeof gsap !== 'undefined' && typeof ScrollTrigger !== 'undefined';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const INSCRIPTION = 'https://app.dansemanager.fr/inscription/origin-swing/saison-2026-2027';
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* ---------- Lenis ---------- */
let lenis = null;
if (ok && !reduce && typeof Lenis !== 'undefined') {
  gsap.registerPlugin(ScrollTrigger);
  lenis = new Lenis({ lerp: .16, wheelMultiplier: 1.1, prevent: n => n.closest && n.closest('.cmp-wrap,.mnav,.subnav,.dd,[data-lenis-prevent]') });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
} else if (ok) gsap.registerPlugin(ScrollTrigger);

const goTo = (target) => {
  const el = typeof target === 'string' ? $(target) : target;
  if (!el) return;
  if (lenis) lenis.scrollTo(el, { offset: document.querySelector(".subnav") ? -130 : -70, duration: 1.3 });
  else el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
};
/* maquette : pages pas encore dessinées */
const toast = $('#toast'); let tt;
$$('[data-soon]').forEach(a => a.addEventListener('click', e => {
  e.preventDefault();
  toast.textContent = 'Maquette : cette page reprendra le modèle de la page West Coast Swing, à la même adresse que sur le site actuel.';
  toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => toast.classList.toggle('on', false), 3800);
}));
$$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
  const id = a.getAttribute('href');
  if (id.length < 2 || !$(id)) return;
  e.preventDefault(); closeMenu(); goTo(id);
}));

/* ---------- flipbook : les danseurs de la charte dans le O ---------- */
const ROOT = document.documentElement.dataset.root || '';
const POSES = Array.from({ length: 15 }, (_, i) => `${ROOT}img/pose${i + 1}.webp`);
POSES.forEach(src => { const i = new Image(); i.src = src; });
let pi = 0;
const flip = () => {
  pi = (pi + 1) % POSES.length;
  $$('.logo-pose,.emb-pose').forEach(im => im.setAttribute('href', POSES[pi]));
};
if (!reduce) setInterval(flip, 520);

/* étapes : 3 poses qui s'enchaînent au survol */
$$('.step-pose').forEach(box => {
  const list = box.dataset.poses.split(',');
  const img = $('img', box); let k = 0, t = null;
  const go = () => { k = (k + 1) % list.length; img.src = `${ROOT}img/pose${list[k]}.webp`; };
  box.parentElement.addEventListener('mouseenter', () => { if (!t) t = setInterval(go, 380); });
  box.parentElement.addEventListener('mouseleave', () => { clearInterval(t); t = null; });
});

/* ---------- header ---------- */
const hd = $('#hd');
let lastY = 0;
const onScroll = () => {
  const y = window.scrollY;
  const heroH = ($('.hero, .phero')?.offsetHeight || 200) - 80;
  hd.classList.toggle('solid', y > heroH || hd.classList.contains('open'));
  hd.classList.toggle('hide', y > lastY && y > heroH + 200 && !hd.classList.contains('open'));
  lastY = y;
};
addEventListener('scroll', onScroll, { passive: true }); onScroll();

/* menu mobile */
const burger = $('#burger'), mnav = $('#mnav');
function closeMenu() { if (!burger) return; burger.setAttribute('aria-expanded', 'false'); mnav.hidden = true; hd.classList.remove('open'); onScroll(); }
burger.addEventListener('click', () => {
  const open = burger.getAttribute('aria-expanded') !== 'true';
  burger.setAttribute('aria-expanded', open); mnav.hidden = !open; hd.classList.toggle('open', open); onScroll();
  if (open && ok && !reduce) gsap.from('.mnav li, .mnav-act', { y: 14, opacity: 0, stagger: .04, duration: .5, ease: 'power3.out' });
});
addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });

/* lien actif dans le menu */
const navLinks = $$('.nav a').filter(a => a.getAttribute('href').startsWith('#'));
const secs = navLinks.map(a => $(a.getAttribute('href')));
const io = new IntersectionObserver(es => es.forEach(en => {
  if (en.isIntersecting) navLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id));
}), { rootMargin: '-45% 0px -50% 0px' });
secs.forEach(s => s && io.observe(s));

/* vidéos : lecture seulement à l'écran */
const vio = new IntersectionObserver(es => es.forEach(en => {
  const v = en.target;
  if (en.isIntersecting) { if (v.preload === 'none') v.preload = 'auto'; v.play().catch(() => {}); } else v.pause();
}), { rootMargin: '120px' });
$$('video.inview').forEach(v => vio.observe(v));

/* ---------- planning ---------- */
const COURSES = [
  ['Mardi', '19h15', '20h15', 'West Coast Swing', 'Débutant', 'deb', 'Alex & Allan', 'Tonic', 'ok'],
  ['Mardi', '19h15', '20h15', 'West Coast Swing', 'Perfectionnement 1', 'coa', 'Dianéva & Teddy', 'Zen', 'full'],
  ['Mardi', '20h15', '21h15', 'West Coast Swing', 'Avancé', 'exp', 'Alex & Allan', 'Zen', 'full'],
  ['Mardi', '20h15', '21h15', 'West Coast Swing', 'Intermédiaire', 'int', 'Dianéva & Teddy', 'Tonic', 'full'],
  ['Mardi', '21h15', '22h15', 'West Coast Swing', 'Inter / Avancé', 'ava', 'Dianéva & Teddy', 'Tonic', '4'],
  ['Mardi', '21h15', '22h15', 'West Coast Swing', 'Perfectionnement 2', 'coa', 'Alex & Allan', 'Zen', 'full'],
  ['Mercredi', '19h15', '20h15', 'Lindy Hop / Boogie', 'Débutant', 'deb', 'Alexandra & Fred', 'Zen', 'ok'],
  ['Mercredi', '20h15', '21h15', 'Solo Jazz', 'Tous niveaux', 'all', 'Fred', 'Zen', 'ok'],
  ['Mercredi', '20h15', '21h15', 'West Coast Swing', 'Débutant', 'deb', 'Camille & Vincent', 'Tonic', 'ok'],
  ['Mercredi', '21h15', '22h15', 'Lindy Hop / Boogie', 'Inter / Avancé', 'ava', 'Alexandra & Fred', 'Zen', 'ok'],
  ['Mercredi', '21h15', '22h15', 'West Coast Swing', 'Intermédiaire', 'int', 'Camille & Vincent', 'Tonic', 'ok'],
];
const LVL = { deb: ['#E0EB71', '#083C15'], int: ['#DBF0DF', '#183229'], ava: ['#F6D0AC', '#5E1B2C'], exp: ['#FF8D4E', '#66341D'], coa: ['#F8F3ED', '#524A47'], all: ['#1D54A0', '#F8EFDA'] };
let fDance = 'all';
function renderPlan(animate) {
  if (!$('#planDays')) return;
  $('#planDays').innerHTML = ['Mardi', 'Mercredi'].map(d => {
    const list = COURSES.filter(c => c[0] === d && (fDance === 'all' || c[3] === fDance));
    const rows = list.map(c => {
      const [bg, ink] = LVL[c[5]];
      const st = c[8] === 'full' ? '<span class="c-st">Complet · liste d\'attente</span>' : c[8] === 'ok' ? '<span class="c-st">Places disponibles</span>' : `<span class="c-st few">Plus que ${esc(c[8])} places</span>`;
      return `<div class="course"><time>${esc(c[1])}<small>${esc(c[2])}</small></time>
        <div class="c-name"><b>${esc(c[3])}</b><span>${esc(c[6])} · salle ${esc(c[7])}</span><span class="c-lvl" style="--c:${bg};--k:${ink}">${esc(c[4])}</span></div>
        <div class="c-act">${st}<a href="${INSCRIPTION}" target="_blank" rel="noopener">${c[8] === 'full' ? 'Liste d\'attente' : 'S\'inscrire'}</a></div></div>`;
    }).join('');
    return `<div class="day"><h3>${d}<small>${list.length} cours</small></h3>${rows || '<p class="day-empty">Pas de cours de cette danse ce jour-là.</p>'}</div>`;
  }).join('');
  if (animate && ok && !reduce) gsap.from('#planDays .course', { y: 14, opacity: 0, stagger: .035, duration: .55, ease: 'power3.out' });
}
const setDance = v => { fDance = v; $$('#fDance .chip').forEach(c => c.setAttribute('aria-pressed', c.dataset.v === v)); renderPlan(true); };
$$('#fDance .chip').forEach(c => c.addEventListener('click', () => setDance(c.dataset.v)));
$$('[data-dance]').forEach(a => a.addEventListener('click', () => setDance(a.dataset.dance)));
renderPlan(false);

/* niveaux : ouverture au tap sur mobile */
$$('.lvl').forEach(l => l.addEventListener('click', () => { $$('.lvl').forEach(x => x.classList.toggle('open', x === l)); }));

/* ---------- footer ---------- */
const ft = $('[data-ft]');
if (ft) {
  const partsFmt = new Intl.DateTimeFormat('en-US', { timeZone: 'Europe/Paris', weekday: 'short', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });
  const WD = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
  const SLOTS = [[2, 19, 15, 'mardi'], [3, 19, 15, 'mercredi']];
  const pad = n => String(n).padStart(2, '0');
  const next = $('[data-next]'), cd = $('[data-cd]');
  const tick = () => {
    const p = Object.fromEntries(partsFmt.formatToParts(new Date()).map(x => [x.type, x.value]));
    const wd = WD[p.weekday], secNow = (+p.hour % 24) * 3600 + +p.minute * 60 + +p.second;
    let best = null;
    for (let d = 0; d < 8; d++) for (const [sd, h, m, name] of SLOTS) {
      const diff = d * 86400 + h * 3600 + m * 60 - secNow;
      if (sd === (wd + d) % 7 && diff > 0 && (!best || diff < best.diff)) best = { diff, name, h, m };
    }
    if (!best) return;
    const s = best.diff, j = Math.floor(s / 86400), hh = Math.floor(s % 86400 / 3600), mi = Math.floor(s % 3600 / 60);
    next.textContent = `${best.name} ${best.h}h${pad(best.m)}`;
    cd.textContent = `dans ${j ? j + ' j ' : ''}${hh} h ${pad(mi)}`;
  };
  tick(); setInterval(tick, 30000);

  const mail = $('[data-copy]'), copied = $('[data-copied]');
  mail.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(mail.dataset.copy); copied.textContent = 'copié ✓'; }
    catch { location.href = 'mailto:' + mail.dataset.copy; }
    setTimeout(() => { copied.textContent = 'copier'; }, 2000);
  });
  $('[data-top]').addEventListener('click', () => lenis ? lenis.scrollTo(0, { duration: 1.6 }) : scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));
  ft.addEventListener('pointermove', e => {
    const r = ft.getBoundingClientRect();
    ft.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    ft.style.setProperty('--my', (e.clientY - r.top) + 'px');
  });
}

/* ---------- animations ---------- */
if (!ok || reduce) { $('#intro')?.classList.add('done'); document.documentElement.classList.add('shown'); return; }

/* intro : l'emblème, ses danseurs, puis la vidéo s'ouvre */
let intro = $('#intro');
const HASH = location.hash.length > 1 && (() => { try { return $(decodeURIComponent(location.hash)); } catch (e) { return null; } })();
if (intro && HASH) {
  intro.classList.add('done', 'see'); intro = null;
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  const land = () => {
    const y = HASH.getBoundingClientRect().top + scrollY - 80;
    if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else scrollTo(0, y);
    ScrollTrigger.refresh();
  };
  land(); requestAnimationFrame(land); addEventListener('load', () => setTimeout(land, 50), { once: true });
}
if (!intro) {
  /* on attend les polices (max 0,7 s) pour éviter le saut de texte */
  const start = () => {
    if (start.done) return; start.done = 1;
    gsap.set('.hero-page .hero-txt', { opacity: 1 }); document.documentElement.classList.add('shown');
    if ($('.hero-title')) {
      gsap.from('.hero-title .ln>span', { yPercent: 110, duration: 1, ease: 'expo.out' });
      gsap.from('.hero-kicker, .hero-sub, .hero-lead, .hero-cta', { y: 18, opacity: 0, stagger: .06, duration: .8, ease: 'power3.out', delay: .12 });
    }
  };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(start); setTimeout(start, 700);
} else {
document.documentElement.style.overflow = 'hidden';
const tl = gsap.timeline({ defaults: { ease: 'expo.inOut' }, onComplete: () => { intro.classList.add('done'); document.documentElement.style.overflow = ''; } });
tl.from('.intro-emb path', { opacity: 0, x: i => (i ? 40 : -40), duration: .9, ease: 'expo.out' })
  .from('.intro-emb .emb-pose', { opacity: 0, duration: .4 }, '-=.5')
  .to({}, { duration: .9 })
  .to('.intro-emb', { scale: 7, opacity: 0, duration: 1.1 }, 'open')
  .fromTo('#heroMedia', { clipPath: 'inset(42% 46% 42% 46% round 999px)' }, { clipPath: 'inset(0% 0% 0% 0% round 0px)', duration: 1.3 }, 'open')
  .from('.hero-title .ln>span', { yPercent: 110, duration: 1.1, ease: 'expo.out' }, 'open+=.6')
  .from('.hero-sub, .hero-kicker, .hero-lead, .hero-cta, .hd', { y: 22, opacity: 0, stagger: .07, duration: .9, ease: 'expo.out' }, 'open+=.8');
/* le fond beige de l'intro disparaît dès l'ouverture */
tl.call(() => intro.classList.add('see'), null, 'open');
}

/* hero : la vidéo se resserre au scroll */
gsap.to('#heroMedia', { scale: 1.08, yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
gsap.to('.hero-txt', { yPercent: -18, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'center center', end: 'bottom top', scrub: true } });

/* compteurs */
$$('[data-count]').forEach(el => {
  const n = +el.dataset.count; const o = { v: 0 };
  gsap.to(o, { v: n, duration: 1.4, ease: 'power2.out', scrollTrigger: { trigger: el, start: 'top 88%', once: true }, onUpdate: () => { el.textContent = Math.round(o.v); } });
});

/* titres et blocs */
$$('.sec-hd').forEach(h => {
  gsap.from($$('.lab, .rv', h), { y: 36, opacity: 0, stagger: .08, duration: 1, ease: 'expo.out', scrollTrigger: { trigger: h, start: 'top 85%' } });
});
$$('.steps-list, .price-list, .where-list').forEach(g => {
  gsap.from($$('.rv-up', g), { y: 60, opacity: 0, stagger: .1, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: g, start: 'top 85%' } });
});
$$('.dance').forEach((d, i) => {
  gsap.from(d, { y: 80, opacity: 0, duration: 1.2, ease: 'expo.out', delay: (i % 2) * .08, scrollTrigger: { trigger: d, start: 'top 90%' } });
  gsap.from($$('.dance-txt > *', d), { y: 24, opacity: 0, stagger: .05, duration: .9, ease: 'expo.out', scrollTrigger: { trigger: d, start: 'top 70%' } });
});

/* frise : le logo étendu défile avec le scroll */
if ($('.fr-track')) gsap.fromTo('.fr-track', { x: () => innerWidth * .15 }, { x: () => -($('.fr-track').scrollWidth - innerWidth * .85), ease: 'none', scrollTrigger: { trigger: '.frieze', start: 'top bottom', end: 'bottom top', scrub: .6, invalidateOnRefresh: true } });

/* niveaux */
if ($('.lvl')) gsap.from('.lvl', { y: 70, opacity: 0, stagger: .07, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: '.lvl-list', start: 'top 85%' } });
if ($('.lvl')) gsap.from('.lvl-logo', { rotate: -12, scale: .7, opacity: 0, stagger: .07, duration: 1.2, ease: 'back.out(1.6)', scrollTrigger: { trigger: '.lvl-list', start: 'top 75%' } });

/* planning */
if ($('#planDays')) ScrollTrigger.create({ trigger: '#planDays', start: 'top 85%', once: true, onEnter: () => gsap.from('#planDays .course', { y: 16, opacity: 0, stagger: .035, duration: .6, ease: 'power3.out' }) });

/* équipe : les autocollants arrivent un par un */
$$('.team-grid').forEach(g => gsap.from($$('.prof', g), { y: 80, rotate: i => (i % 2 ? 6 : -6), opacity: 0, stagger: .07, duration: 1.1, ease: 'back.out(1.4)', scrollTrigger: { trigger: g, start: 'top 85%', once: true } }));
$$('.prof-img img').forEach((im, i) => gsap.to(im, { y: -8, rotate: i % 2 ? 1.5 : -1.5, duration: 2 + (i % 3) * .4, ease: 'sine.inOut', yoyo: true, repeat: -1, delay: i * .2 }));

/* vie du club : grille simple, sans détournement du scroll */
if ($('.story')) gsap.from('.story', { y: 60, opacity: 0, stagger: .06, duration: 1, ease: 'expo.out', scrollTrigger: { trigger: '.stories', start: 'top 90%' } });

/* vestiaire : parallaxe */
$$('.merch-grid img').forEach((im, i) => gsap.fromTo(im, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: im.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } }));
if ($('.merch-grid')) gsap.from('.merch-grid figure', { clipPath: 'inset(100% 0 0 0 round 24px)', stagger: .1, duration: 1.3, ease: 'expo.inOut', scrollTrigger: { trigger: '.merch-grid', start: 'top 80%' } });

/* infos */
if ($('.infos')) gsap.from('.info-list div, .faq details', { y: 20, opacity: 0, stagger: .05, duration: .8, ease: 'power3.out', scrollTrigger: { trigger: '.infos', start: 'top 75%' } });

/* appel final : l'emblème se referme sur le texte */
gsap.fromTo('.cta-emb', { scale: 1.6, rotate: -8 }, { scale: .9, rotate: 0, ease: 'none', scrollTrigger: { trigger: '.cta', start: 'top bottom', end: 'bottom bottom', scrub: true } });
gsap.from('.cta-txt > *', { y: 40, opacity: 0, stagger: .1, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: '.cta', start: 'top 60%' } });

/* footer : apparition douce */
if ($('.ft')) gsap.from('.ft-ask > *, .ft-nav > div', { y: 24, opacity: 0, duration: .9, stagger: .07, ease: 'power3.out', scrollTrigger: { trigger: '.ft', start: 'top 85%' } });

addEventListener('load', () => ScrollTrigger.refresh());
// Le module newsletter arrive après la page et change sa hauteur : les animations situées dessous se recalent.
if ($('.nl') && window.ResizeObserver) { let t; new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => ScrollTrigger.refresh(), 150); }).observe($('.nl')); }
})();

/* ---------- page Cours : sous-navigation active au scroll ---------- */
(() => {
  const nav = document.querySelector('.subnav');
  if (!nav) return;
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver(es => {
    es.forEach(e => {
      if (!e.isIntersecting) return;
      links.forEach(l => l.classList.remove('on'));
      const a = map.get(e.target.id);
      if (a) { a.classList.add('on'); nav.scrollTo({ left: a.offsetLeft - nav.clientWidth / 2 + a.offsetWidth / 2, behavior: 'smooth' }); }
    });
  }, { rootMargin: '-40% 0px -55% 0px' });
  map.forEach((_, id) => { const s = document.getElementById(id); if (s) io.observe(s); });
})();
/* masque la sous-navigation après la FAQ */
(() => {
  const nav = document.querySelector('.subnav'), last = document.getElementById('questions');
  if (!nav || !last) return;
  const upd = () => nav.classList.toggle('gone', last.getBoundingClientRect().bottom < 160);
  window.addEventListener('scroll', upd, { passive: true }); upd();
})();

/* ---------- blog : barre de lecture, sommaire actif, copier le lien ---------- */
(() => {
  const bar = document.querySelector('.read-bar span'), art = document.querySelector('.page-article .prose');
  if (bar && art) {
    const upd = () => { const r = art.getBoundingClientRect(); const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight))); bar.style.transform = `scaleX(${p})`; };
    addEventListener('scroll', upd, { passive: true }); upd();
  }
  const toc = [...document.querySelectorAll('.toc a')];
  if (toc.length) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { toc.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); } }), { rootMargin: '-20% 0px -70% 0px' });
    toc.forEach(a => { const h = document.getElementById(a.getAttribute('href').slice(1)); if (h) io.observe(h); });
    if (matchMedia('(max-width:1000px)').matches) document.querySelector('.toc')?.removeAttribute('open');
  }
  document.querySelectorAll('[data-copy-url]').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(location.href.split('#')[0]); b.textContent = 'Lien copié ✓'; setTimeout(() => b.textContent = 'Copier le lien', 2000); } catch (e) {}
  }));
})();

/* ---------- vidéos des cours : lecture à l'écran, son à la demande ---------- */
(() => {
  const figs = [...document.querySelectorAll('.adv')];
  if (!figs.length) return;
  const io = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target.querySelector('video');
    if (e.isIntersecting) { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}); }
    else v.pause();
  }), { threshold: .35 });
  figs.forEach(f => {
    io.observe(f);
    const b = f.querySelector('.adv-snd'), v = f.querySelector('video');
    b.addEventListener('click', () => {
      const on = v.muted;
      figs.forEach(o => { const ov = o.querySelector('video'); ov.muted = true; o.querySelector('.adv-snd').setAttribute('aria-pressed', 'false'); });
      v.muted = !on; b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', on ? 'Couper le son' : 'Activer le son');
      if (!v.src) v.src = v.dataset.src; v.play().catch(() => {});
    });
  });
})();

/* ---------- agenda : masque les soirées passées ---------- */
(function(){
  const list=document.querySelector('.ev-list'); if(!list) return;
  const t=new Date(); const today=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
  list.querySelectorAll('.ev[data-date]').forEach(li=>{const d=li.dataset.date; if(d<today) li.remove(); else if(d===today) li.classList.add('is-today');});
  if(!list.children.length){list.hidden=true; const e=document.querySelector('.ev-empty'); if(e) e.hidden=false;}
})();

/* ---------- agenda : prochaine soirée à la une, dates passées masquées ---------- */
(function(){
  const box=document.querySelector('.agenda'); if(!box) return;
  const t=new Date(), pad=n=>String(n).padStart(2,'0');
  const today=t.getFullYear()+'-'+pad(t.getMonth()+1)+'-'+pad(t.getDate());
  box.querySelectorAll('[data-date]').forEach(el=>{if(el.dataset.date<today) el.remove();});
  const feats=[...box.querySelectorAll('.evf')], cards=[...box.querySelectorAll('.evc')];
  if(!feats.length){box.querySelector('.evf-wrap')?.remove();box.querySelector('.evc-h')?.remove();const e=box.querySelector('.ev-empty');if(e)e.hidden=false;return;}
  const f=feats[0]; feats.forEach(x=>x.hidden=x!==f);
  cards.forEach(c=>c.hidden=c.dataset.date===f.dataset.date);
  if(!cards.some(c=>!c.hidden)) box.querySelector('.evc-h')?.remove();
  const w=f.querySelector('[data-when]'), d=new Date(f.dataset.date+'T00:00:00'), days=Math.round((d-new Date(today+'T00:00:00'))/864e5);
  if(w){ if(days===0){w.textContent="C'est ce soir !";w.classList.add('is-live');} else if(days===1) w.textContent='Demain soir'; else w.textContent='Dans '+days+' jours'; }
  f.querySelector('[data-ics]')?.addEventListener('click',()=>{
    const ds=f.dataset.date.replace(/-/g,''), h=(f.dataset.h||'21h00').replace('h','')+'00';
    const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Origin Swing//FR','BEGIN:VEVENT','UID:soiree-'+ds+'@originswing.fr','DTSTAMP:'+ds+'T000000','DTSTART;TZID=Europe/Paris:'+ds+'T'+h,'DURATION:PT4H','SUMMARY:Soirée West Coast Swing · Origin Swing','LOCATION:Origin Swing, 4 rue des Alouettes, 69800 Saint-Priest','URL:https://swinglyon.fr/soirees/origin-swing-'+f.dataset.date+'/','END:VEVENT','END:VCALENDAR'].join('\r\n');
    const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'})); a.download='soiree-origin-swing-'+f.dataset.date+'.ics'; a.click();
  });
})();

/* ---------- formulaire de contact ---------- */
(function(){
  const f=document.getElementById('cform'); if(!f) return;
  const msg=f.querySelector('.cf-msg'), btn=f.querySelector('.cf-send');
  const sync=()=>{const t=f.type.value; f.querySelectorAll('[data-for]').forEach(el=>{const on=el.dataset.for.split(' ').includes(t); el.hidden=!on; el.querySelectorAll('input,select,textarea').forEach(i=>i.disabled=!on);});};
  const q=new URLSearchParams(location.search).get('demande');
  if(q&&f.querySelector(`input[name=type][value="${q}"]`)) f.querySelector(`input[name=type][value="${q}"]`).checked=true;
  f.querySelectorAll('input[name=type]').forEach(r=>r.addEventListener('change',sync)); sync();
  f.addEventListener('submit',async e=>{
    e.preventDefault(); msg.className='cf-msg'; msg.textContent='';
    let bad=null; f.querySelectorAll('[required]').forEach(i=>{const ok=i.value.trim()&&(i.type!=='email'||/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(i.value.trim())); i.closest('.cf-f').classList.toggle('err',!ok); if(!ok&&!bad) bad=i;});
    if(bad){msg.className='cf-msg ko';msg.textContent='Merci de remplir les champs marqués d’une étoile.';bad.focus();return;}
    const data={}; new FormData(f).forEach((v,k)=>{if(v) data[k]=v;});
    btn.disabled=true; const old=btn.innerHTML; btn.textContent='Envoi…';
    try{
      const r=await fetch(f.dataset.endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
      const j=await r.json().catch(()=>({}));
      if(r.ok&&j.ok){f.reset();sync();msg.className='cf-msg ok';msg.textContent='Merci ! Votre demande est bien partie, on vous répond très vite.';}
      else throw new Error(j.error||'');
    }catch(err){msg.className='cf-msg ko';msg.textContent=(err.message||'L’envoi a échoué.')+' Vous pouvez aussi écrire à contact@originswing.fr.';}
    btn.disabled=false; btn.innerHTML=old;
  });
})();

/* ---------- newsletter : les parenthèses s'ouvrent sur la soirée ---------- */
(() => {
const s = document.querySelector('.nl'); if (!s) return;
const auj = new Date();
s.querySelectorAll('[data-jour]').forEach(l => { const [a, m, j] = l.dataset.jour.split('-'); if (new Date(a, m - 1, +j + 1) <= auj) l.hidden = true; });
const dates = s.querySelector('.nl-dates'); if (dates && !dates.querySelector('li:not([hidden])')) dates.hidden = true;
const calme = matchMedia('(prefers-reduced-motion:reduce)').matches; if (calme) return;
const sc = s.querySelector('.nl-scene'), vids = [...s.querySelectorAll('video')], grand = matchMedia('(min-width:861px)'), haute = matchMedia('(min-height:640px)');
const b = x => Math.min(1, Math.max(0, x)), doux = x => x * x * (3 - 2 * x), mix = (a, z, k) => a + (z - a) * k;
s.classList.add('nl-anime');
let q = 0;
const pose = () => {
  q = 0;
  const r = s.getBoundingClientRect(), vh = innerHeight; if (r.top > vh * 1.5 || r.bottom < -vh * .5) return;
  const w = sc.clientWidth, h = sc.clientHeight, fixe = grand.matches && haute.matches && s.classList.contains('nl-longue');
  let k = fixe ? (vh * .25 - r.top) / (r.height - vh + vh * .25) : (vh * .42 - r.top) / (vh * .42);
  if (s.contains(document.activeElement)) k = 1; // on écrit dedans : tout reste ouvert
  k = b(k);
  const p = doux(b(k / .62)), t = b((k - .4) / .45), g = grand.matches;
  const haut = g ? Math.min(h * .62, 560) : Math.min(h * .5, w * .78), rx = haut * .36, ry = haut * .47, loin = Math.hypot(w, h) * .75;
  const hp = mix(haut, g ? h * .86 : Math.min(h * .74, 560), p), lp = hp * .5;
  const ec = Math.min(mix(rx * .8, w, p * p), w / 2 - lp - (g ? 28 : mix(6, -lp * .45, p)));
  const S = (n, v) => s.style.setProperty(n, v);
  S('--rx', mix(rx, loin, p * p) + 'px'); S('--ry', mix(ry, loin, p * p) + 'px'); S('--hp', hp + 'px'); S('--ec', ec + 'px'); S('--p', p); S('--t', t);
};
const suit = () => { if (!q) q = requestAnimationFrame(pose); };
addEventListener('scroll', suit, { passive: true }); addEventListener('resize', suit); addEventListener('blur', () => setTimeout(suit)); s.addEventListener('focusin', suit); s.addEventListener('focusout', suit);
if (window.ResizeObserver) new ResizeObserver(suit).observe(sc);
new IntersectionObserver(e => vids.forEach(v => e[e.length - 1].isIntersecting && getComputedStyle(v).display !== 'none' ? v.play().catch(() => {}) : v.pause()), { rootMargin: '200px' }).observe(s);
pose();
})();
