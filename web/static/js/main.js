/* ==========================================================================
   KopiLens — hero theme engine, motion & page interactions
   Depends on: GSAP 3, ScrollTrigger, Lenis (all vendored in /js/vendor)
   To swap in real photography, edit only the `hero`, `card` and `sprites`
   paths in THEMES below.
   ========================================================================== */
(() => {
  "use strict";

  const html = document.documentElement;
  html.classList.add("js");

  if (!window.gsap) { html.classList.remove("js"); return; } // graceful no-GSAP fallback

  gsap.registerPlugin(ScrollTrigger);

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const canHover = matchMedia("(hover: hover) and (pointer: fine)").matches;
  const isMobile = () => innerWidth <= 980;

  /* ------------------------------------------------------------------------
     1 · THEME DATA — one object per roast category
     ------------------------------------------------------------------------ */
  const THEMES = {
    green: {
      index: 1, name: "Green", bgClass: "bg-green", meta: "#0d2217",
      eyebrow: "Unroasted",
      big: "Green Beans",
      lines: ["Raw Green Coffee", "& Natural Origin"],
      desc: "Unroasted seeds with a cool olive-sage skin and a grassy, matte surface. The colour reference every roast is measured against.",
      traits: [["Tone", "Olive – sage"], ["Brightness", "Medium"], ["Surface", "Matte, dry"]],
      ring: "Green · Unroasted · Raw · Natural · ",
      alt: "Heap of raw green coffee beans",
      hero: "/static/assets/beans/green-hero.png",
      sprites: ["/static/assets/beans/green-bean-1.png", "/static/assets/beans/green-bean-2.png"],
      vars: { "--ink": "rgb(239,233,214)", "--ink-dim": "rgba(239,233,214,0.72)", "--accent": "rgb(183,204,157)", "--on-accent": "rgb(16,38,26)", "--big": "rgba(183,204,157,0.10)", "--glow": "rgba(125,170,105,0.38)", "--line": "rgba(239,233,214,0.18)" },
      hist: { center: 0.64, sigma: 0.085 },
    },
    light: {
      index: 2, name: "Light", bgClass: "bg-light", meta: "#5f3b1a",
      eyebrow: "Light Roast",
      big: "Light Roast",
      lines: ["Light Roast", "& Honey Gold"],
      desc: "Warm honey and light caramel tones. A bright, dry surface with no visible oil — the first colour change after the green stage.",
      traits: [["Tone", "Honey – amber"], ["Brightness", "High"], ["Surface", "Dry, no oil"]],
      ring: "Light · Honey · Caramel · Bright · ",
      alt: "Heap of light roasted coffee beans",
      hero: "/static/assets/beans/light-hero.png",
      sprites: ["/static/assets/beans/light-bean-1.png", "/static/assets/beans/light-bean-2.png"],
      vars: { "--ink": "rgb(251,241,222)", "--ink-dim": "rgba(251,241,222,0.8)", "--accent": "rgb(246,208,140)", "--on-accent": "rgb(58,34,15)", "--big": "rgba(255,226,170,0.13)", "--glow": "rgba(250,196,110,0.42)", "--line": "rgba(251,241,222,0.24)" },
      hist: { center: 0.30, sigma: 0.07 },
    },
    medium: {
      index: 3, name: "Medium", bgClass: "bg-medium", meta: "#351b0e",
      eyebrow: "Medium Roast",
      big: "Medium Roast",
      lines: ["Medium Roast", "& Caramel Mocha"],
      desc: "Rich caramel browns deepening towards mocha and warm chocolate. A balanced colour with the first faint sheen on the surface.",
      traits: [["Tone", "Caramel – mocha"], ["Brightness", "Medium – low"], ["Surface", "Faint sheen"]],
      ring: "Medium · Caramel · Mocha · Balanced · ",
      alt: "Heap of medium roasted coffee beans",
      hero: "/static/assets/beans/medium-hero.png",
      sprites: ["/static/assets/beans/medium-bean-1.png", "/static/assets/beans/medium-bean-2.png"],
      vars: { "--ink": "rgb(246,230,211)", "--ink-dim": "rgba(246,230,211,0.74)", "--accent": "rgb(232,174,115)", "--on-accent": "rgb(42,20,10)", "--big": "rgba(240,190,140,0.10)", "--glow": "rgba(222,150,90,0.4)", "--line": "rgba(246,230,211,0.2)" },
      hist: { center: 0.19, sigma: 0.06 },
    },
    dark: {
      index: 4, name: "Dark", bgClass: "bg-dark", meta: "#0b0605",
      eyebrow: "Dark Roast",
      big: "Dark Roast",
      lines: ["Dark Roast", "& Espresso Black"],
      desc: "Deep espresso to near-black, finished with a golden, oily gloss. The lowest brightness of the four and the boldest colour signature.",
      traits: [["Tone", "Espresso – black"], ["Brightness", "Very low"], ["Surface", "Oily gloss"]],
      ring: "Dark · Espresso · Cocoa · Bold · ",
      alt: "Heap of dark roasted coffee beans",
      hero: "/static/assets/beans/dark-hero.png",
      sprites: ["/static/assets/beans/dark-bean-1.png", "/static/assets/beans/dark-bean-2.png"],
      vars: { "--ink": "rgb(241,228,207)", "--ink-dim": "rgba(241,228,207,0.72)", "--accent": "rgb(215,170,79)", "--on-accent": "rgb(26,15,11)", "--big": "rgba(215,170,79,0.075)", "--glow": "rgba(200,150,60,0.30)", "--line": "rgba(241,228,207,0.18)" },
      hist: { center: 0.10, sigma: 0.05 },
    },
  };
  const ORDER = ["green", "light", "medium", "dark"];

  /* ------------------------------------------------------------------------
     2 · ELEMENTS & STATE
     ------------------------------------------------------------------------ */
  const el = {
    hero: $("#hero"), bgBase: $("#bgBase"), bgWipe: $("#bgWipe"),
    bigType: $("#bigType"), ringText: $("#ringText"), ring: $("#ring svg"),
    stage: $("#stage"), beanWrap: $("#beanWrap"), beanImg: $("#beanImg"), glow: $("#beanGlow"),
    headline: $("#headline"), desc: $("#descText"), traits: $("#traits"),
    eyebrow: $(".eyebrow"), eyebrowIdx: $("#eyebrowIdx"), eyebrowLabel: $("#eyebrowLabel"),
    cta: $("#cta"), tiles: $$(".tile"), progress: $("#progressBar"), counter: $("#counterNow"),
    floatBack: $("#floatBack"), floatFront: $("#floatFront"),
    nav: $("#nav"), burger: $("#burger"), meta: $('meta[name="theme-color"]'),
  };

  let current = "green";
  let busy = false;
  let queued = null;
  let floaters = []; // { wrap, img, depth, op }

  // preload every theme image so swaps are instant
  ORDER.forEach((k) => { [THEMES[k].hero, ...THEMES[k].sprites].forEach((src) => { const i = new Image(); i.src = src; }); });

  /* ------------------------------------------------------------------------
     3 · BUILD DYNAMIC DOM (headline lines, traits, floating beans)
     ------------------------------------------------------------------------ */
  function renderCopy(t) {
    // update nodes in place so running/queued tweens keep pointing at live elements
    const lineIns = $$(".line-in", el.headline);
    t.lines.forEach((l, i) => { lineIns[i].innerHTML = i === 1 ? `<em>${l}</em>` : l; });
    el.desc.textContent = t.desc;
    $$("li", el.traits).forEach((li, i) => { li.innerHTML = `<small>${t.traits[i][0]}</small><b>${t.traits[i][1]}</b>`; });
    el.eyebrowIdx.textContent = String(t.index).padStart(2, "0");
    el.eyebrowLabel.textContent = t.eyebrow;
    el.bigType.textContent = t.big;
    el.ringText.textContent = t.ring.repeat(2);
    el.beanImg.alt = t.alt;
    el.counter.textContent = String(t.index).padStart(2, "0");
  }

  // [x%, y%, size px, depth (parallax), blur px, opacity]
  const FLOAT_BACK = [
    [8, 17, 46, 0.5, 0, 0.55], [23, 74, 62, 0.7, 1, 0.65], [39, 11, 34, 0.4, 2, 0.45], [63, 9, 42, 0.5, 1, 0.55],
    [75, 80, 54, 0.7, 1, 0.65], [91, 24, 58, 0.6, 0, 0.6], [55, 90, 36, 0.4, 2, 0.4], [14, 46, 30, 0.35, 2, 0.4],
  ];
  const FLOAT_FRONT = [[2, 90, 120, 1.4, 5, 0.9], [97, 88, 132, 1.5, 6, 0.85], [96, 6, 92, 1.1, 4, 0.75], [3, 6, 86, 1.0, 4, 0.7]];

  function buildFloaters(t) {
    floaters = [];
    el.floatBack.innerHTML = el.floatFront.innerHTML = "";
    const small = isMobile();
    const make = (host, cfg, i) => {
      const [x, y, size, depth, blur, op] = cfg;
      const wrap = document.createElement("div");
      wrap.className = "fbean";
      const s = small ? size * 0.62 : size;
      wrap.style.cssText = `left:${x}%;top:${y}%;width:${s}px;margin:${-s / 2}px 0 0 ${-s / 2}px;`;
      const img = document.createElement("img");
      img.src = t.sprites[i % 2];
      img.alt = "";
      img.style.cssText = `width:100%;height:auto;filter:blur(${blur}px);opacity:${op};`;
      wrap.appendChild(img);
      host.appendChild(wrap);
      const f = { wrap, img, depth, op, blur };
      floaters.push(f);
      gsap.set(img, { rotation: gsap.utils.random(0, 360) });
      if (!reduceMotion) {
        // slow drift + continuous rotation, each bean out of phase
        gsap.to(img, { x: gsap.utils.random(-26, 26), y: gsap.utils.random(-34, 34), duration: gsap.utils.random(5, 9), ease: "sine.inOut", yoyo: true, repeat: -1 });
        gsap.to(img, { rotation: `+=${gsap.utils.random(0, 1) > 0.5 ? 360 : -360}`, duration: gsap.utils.random(40, 80), ease: "none", repeat: -1 });
      }
    };
    (small ? FLOAT_BACK.slice(0, 5) : FLOAT_BACK).forEach((c, i) => make(el.floatBack, c, i));
    (small ? FLOAT_FRONT.slice(0, 2) : FLOAT_FRONT).forEach((c, i) => make(el.floatFront, c, i));
  }

  /* ------------------------------------------------------------------------
     4 · THEME TRANSITION — the cinematic part
     ------------------------------------------------------------------------ */
  function setActiveUI(key) {
    const t = THEMES[key];
    el.tiles.forEach((b) => {
      const on = b.dataset.roast === key;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-selected", on);
    });
    gsap.to(el.progress, { scaleX: t.index, duration: 1.2, ease: "power3.inOut" }); // width is 25% → ×index
  }

  function wipeOrigin(originEl) {
    const hr = el.hero.getBoundingClientRect();
    const r = (originEl || el.stage).getBoundingClientRect();
    return { x: r.left + r.width / 2 - hr.left, y: r.top + r.height / 2 - hr.top, w: hr.width, h: hr.height };
  }

  function selectRoast(next, originEl) {
    if (next === current && !busy) return;
    if (busy) { queued = { next, originEl }; return; }
    if (next === current) return;

    busy = true;
    const from = THEMES[current];
    const t = THEMES[next];
    const dir = t.index > from.index ? 1 : -1;
    const o = wipeOrigin(originEl);
    const radius = Math.hypot(Math.max(o.x, o.w - o.x), Math.max(o.y, o.h - o.y)) + 40;

    setActiveUI(next);
    renderHist(next, true);

    // next background rides in on a circular wipe from the clicked tile
    el.bgWipe.className = `bg bg-wipe ${t.bgClass}`;
    gsap.set(el.bgWipe, { clipPath: `circle(0px at ${o.x}px ${o.y}px)` });

    const lines = () => $$(".line-in", el.headline);
    const traitItems = () => $$("li", el.traits);

    const tl = gsap.timeline({
      onComplete() {
        current = next;
        el.bgBase.className = `bg bg-base ${t.bgClass}`;
        gsap.set(el.bgWipe, { clipPath: "circle(0px at 50% 50%)" });
        document.body.dataset.theme = next;
        if (el.meta) el.meta.content = t.meta;
        busy = false;
        if (queued) { const q = queued; queued = null; if (q.next !== current) selectRoast(q.next, q.originEl); }
      },
    });

    /* — OUT — */
    tl.to(lines(), { yPercent: -115, duration: 0.6, stagger: 0.07, ease: "power3.in" }, 0)
      .to(el.desc, { yPercent: 110, autoAlpha: 0, duration: 0.5, ease: "power3.in" }, 0.05)
      .to(traitItems(), { autoAlpha: 0, y: 10, duration: 0.35, stagger: 0.04, ease: "power2.in" }, 0.05)
      .to(el.eyebrow, { autoAlpha: 0, x: -14, duration: 0.4, ease: "power2.in" }, 0)
      .to(el.beanImg, { scale: 0.86, rotation: -9 * dir, autoAlpha: 0, filter: "blur(12px) drop-shadow(0 30px 36px rgba(0,0,0,0.42))", duration: 0.75, ease: "power2.in" }, 0)
      .to(el.bigType, { xPercent: -9 * dir, autoAlpha: 0, duration: 0.8, ease: "power2.in" }, 0)
      .to(el.ringText, { autoAlpha: 0, duration: 0.5 }, 0)
      .to(floaters.map((f) => f.img), { scale: 0.3, autoAlpha: 0, duration: 0.6, stagger: { each: 0.03, from: "random" }, ease: "power2.in" }, 0);

    /* — BACKGROUND + COLOUR TOKENS — */
    tl.to(el.bgWipe, { clipPath: `circle(${radius}px at ${o.x}px ${o.y}px)`, duration: 1.55, ease: "power3.inOut" }, 0.12)
      .to(html, { ...t.vars, duration: 1.3, ease: "power2.inOut" }, 0.22);

    /* — SWAP CONTENT (everything is invisible here) — */
    tl.add(() => {
      renderCopy(t);
      el.beanImg.src = t.hero;
      floaters.forEach((f, i) => { f.img.src = t.sprites[i % 2]; });
      gsap.set(lines(), { yPercent: 115 });
      gsap.set(el.desc, { yPercent: 110, autoAlpha: 0 });
      gsap.set(traitItems(), { autoAlpha: 0, y: 14 });
      gsap.set(el.eyebrow, { autoAlpha: 0, x: 14 });
      gsap.set(el.bigType, { xPercent: 9 * dir, autoAlpha: 0 });
    }, 0.82);

    /* — IN — */
    tl.to(lines(), { yPercent: 0, duration: 1.05, stagger: 0.1, ease: "power4.out" }, 0.9)
      .to(el.eyebrow, { autoAlpha: 1, x: 0, duration: 0.8, ease: "power3.out" }, 0.92)
      .to(el.desc, { yPercent: 0, autoAlpha: 1, duration: 1, ease: "power3.out" }, 1.1)
      .to(traitItems(), { autoAlpha: 1, y: 0, duration: 0.8, stagger: 0.08, ease: "power3.out" }, 1.2)
      .fromTo(el.beanImg, { scale: 1.2, rotation: 10 * dir, autoAlpha: 0, filter: "blur(14px) drop-shadow(0 30px 36px rgba(0,0,0,0.42))" },
        { scale: 1, rotation: 0, autoAlpha: 1, filter: "blur(0px) drop-shadow(0 30px 36px rgba(0,0,0,0.42))", duration: 1.6, ease: "expo.out", immediateRender: false }, 0.88)
      .to(el.bigType, { xPercent: 0, autoAlpha: 1, duration: 1.4, ease: "power3.out" }, 0.92)
      .to(el.ringText, { autoAlpha: 1, duration: 1.2 }, 1.1)
      .fromTo(floaters.map((f) => f.img), { scale: 0.3, autoAlpha: 0 },
        { scale: 1, autoAlpha: (i) => floaters[i].op, duration: 1.3, stagger: { each: 0.05, from: "random" }, ease: "back.out(1.5)", immediateRender: false }, 1.0);
  }

  /* ------------------------------------------------------------------------
     5 · INTRO (first load)
     ------------------------------------------------------------------------ */
  function intro() {
    const t = THEMES[current];
    renderCopy(t);
    buildFloaters(t);
    gsap.set(el.progress, { transformOrigin: "left", scaleX: t.index });
    if (reduceMotion) return;

    const lines = $$(".line-in", el.headline);
    gsap.set(lines, { yPercent: 115 });
    gsap.set(el.desc, { yPercent: 110, autoAlpha: 0 });
    gsap.set([...$$("li", el.traits), el.eyebrow, el.cta, $(".picker-title"), $(".picker-sub")], { autoAlpha: 0, y: 18 });
    gsap.set(el.tiles, { autoAlpha: 0, y: 40 });
    gsap.set(el.beanImg, { scale: 1.25, autoAlpha: 0, rotation: 8, filter: "blur(16px) drop-shadow(0 30px 36px rgba(0,0,0,0.42))" });
    gsap.set(el.bigType, { autoAlpha: 0, scale: 1.08 });
    gsap.set(el.ringText, { autoAlpha: 0 });
    gsap.set(el.nav, { autoAlpha: 0, y: -20 });
    gsap.set(floaters.map((f) => f.img), { scale: 0.3, autoAlpha: 0 });
    gsap.set($(".hero-foot"), { autoAlpha: 0 });

    gsap.timeline({ defaults: { ease: "power3.out" }, delay: 0.15 })
      .to(el.nav, { autoAlpha: 1, y: 0, duration: 1 }, 0)
      .to(el.bigType, { autoAlpha: 1, scale: 1, duration: 2, ease: "power3.out" }, 0)
      .to(el.beanImg, { scale: 1, rotation: 0, autoAlpha: 1, filter: "blur(0px) drop-shadow(0 30px 36px rgba(0,0,0,0.42))", duration: 1.9, ease: "expo.out" }, 0.15)
      .to(el.eyebrow, { autoAlpha: 1, y: 0, duration: 0.9 }, 0.5)
      .to(lines, { yPercent: 0, duration: 1.2, stagger: 0.12, ease: "power4.out" }, 0.55)
      .to(el.desc, { yPercent: 0, autoAlpha: 1, duration: 1 }, 0.85)
      .to($$("li", el.traits), { autoAlpha: 1, y: 0, duration: 0.8, stagger: 0.08 }, 1)
      .to(el.cta, { autoAlpha: 1, y: 0, duration: 0.9 }, 1.15)
      .to([$(".picker-title"), $(".picker-sub")], { autoAlpha: 1, y: 0, duration: 0.9, stagger: 0.08 }, 0.8)
      .to(el.tiles, { autoAlpha: 1, y: 0, duration: 1, stagger: 0.09, ease: "back.out(1.3)", clearProps: "transform" }, 1)
      .to(el.ringText, { autoAlpha: 1, duration: 1.4 }, 1.1)
      .to(floaters.map((f) => f.img), { scale: 1, autoAlpha: (i) => floaters[i].op, duration: 1.4, stagger: { each: 0.06, from: "random" }, ease: "back.out(1.5)" }, 0.8)
      .to($(".hero-foot"), { autoAlpha: 1, duration: 1 }, 1.4);

    // the idle motions start after the intro so they never fight it
    gsap.delayedCall(2.2, startIdle);
  }

  /* ------------------------------------------------------------------------
     6 · IDLE MOTION + PARALLAX
     ------------------------------------------------------------------------ */
  function startIdle() {
    if (reduceMotion) return;
    gsap.to(el.beanImg, { yPercent: -2.6, duration: 4.6, ease: "sine.inOut", yoyo: true, repeat: -1 });
    gsap.to(el.ring, { rotation: 360, duration: 150, ease: "none", repeat: -1, transformOrigin: "50% 50%" });
    gsap.to(el.glow, { scale: 1.08, opacity: 0.85, duration: 5, ease: "sine.inOut", yoyo: true, repeat: -1 });
  }

  function initParallax() {
    if (reduceMotion) return;

    // mouse parallax (pointer devices only)
    if (canHover) {
      const q = {
        bean: [gsap.quickTo(el.beanWrap, "x", { duration: 1.1, ease: "power3" }), gsap.quickTo(el.beanWrap, "y", { duration: 1.1, ease: "power3" })],
        big: gsap.quickTo(el.bigType.parentElement, "x", { duration: 1.6, ease: "power3" }),
        ring: [gsap.quickTo(el.ring.parentElement, "x", { duration: 1.4, ease: "power3" }), gsap.quickTo(el.ring.parentElement, "y", { duration: 1.4, ease: "power3" })],
        floats: floaters.map((f) => [gsap.quickTo(f.wrap, "x", { duration: 1.5, ease: "power3" }), gsap.quickTo(f.wrap, "y", { duration: 1.5, ease: "power3" })]),
      };
      el.hero.addEventListener("pointermove", (e) => {
        const nx = e.clientX / innerWidth - 0.5;
        const ny = e.clientY / innerHeight - 0.5;
        q.bean[0](nx * -26); q.bean[1](ny * -18);
        q.big(nx * 34);
        q.ring[0](nx * 12); q.ring[1](ny * 10);
        floaters.forEach((f, i) => { q.floats[i][0](nx * -38 * f.depth); q.floats[i][1](ny * -30 * f.depth); });
      });
    }

    // scroll parallax — hero layers drift at different speeds
    const st = { trigger: el.hero, start: "top top", end: "bottom top", scrub: true };
    gsap.to(el.bigType, { yPercent: -18, ease: "none", scrollTrigger: st });
    gsap.to(el.beanWrap, { yPercent: -9, ease: "none", scrollTrigger: st });
    gsap.to([el.floatBack, el.floatFront], { y: (i) => (i ? -160 : -70), ease: "none", scrollTrigger: st });
    gsap.matchMedia().add("(min-width: 981px)", () => {
      gsap.to($(".hero-copy"), { opacity: 0, y: -40, ease: "none", scrollTrigger: { ...st, end: "60% top" } });
    });
  }

  /* ------------------------------------------------------------------------
     7 · HISTOGRAM INTERSECTION ILLUSTRATION (synthetic data)
     ------------------------------------------------------------------------ */
  const H = { svg: $("#histSvg"), bins: 30, w: 560, base: 250, max: 215, ready: false, state: { ref: [], smp: [], score: 0 }, rects: null };

  function histData(key) {
    const { center, sigma } = THEMES[key].hist;
    // deterministic pseudo-noise so the "sample" is stable per roast
    let seed = THEMES[key].index * 9301 + 49297;
    const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
    const g = (x, c, s) => Math.exp(-0.5 * ((x - c) / s) ** 2);
    const ref = [], smp = [];
    for (let i = 0; i < H.bins; i++) {
      const x = (i + 0.5) / H.bins;
      ref.push(g(x, center, sigma) + 0.015);
      smp.push(g(x, center + 0.025, sigma * 1.18) * (0.84 + rnd() * 0.3) + 0.015 + rnd() * 0.02);
    }
    const norm = (a) => { const s = a.reduce((p, c) => p + c, 0); return a.map((v) => v / s); };
    const r = norm(ref), s = norm(smp);
    const score = r.reduce((p, v, i) => p + Math.min(v, s[i]), 0); // Swain–Ballard intersection of normalised histograms
    const peak = Math.max(...r, ...s);
    return { r: r.map((v) => v / peak), s: s.map((v) => v / peak), score };
  }

  function buildHist() {
    if (!H.svg) return;
    const bw = H.w / H.bins;
    let out = `<defs><linearGradient id="hueg" x1="0" x2="1"><stop offset="0" stop-color="#2a140c"/><stop offset=".2" stop-color="#6b3a1d"/><stop offset=".42" stop-color="#c58b45"/><stop offset=".62" stop-color="#8fa159"/><stop offset=".85" stop-color="#4f7a48"/><stop offset="1" stop-color="#2f5a3f"/></linearGradient></defs>`;
    out += `<line x1="0" x2="${H.w}" y1="${H.base}" y2="${H.base}" stroke="rgba(239,228,210,.25)"/>`;
    for (let i = 0; i < H.bins; i++) {
      const x = i * bw + 1.5, w = bw - 3;
      out += `<rect class="hr" x="${x}" width="${w}" rx="2" fill="var(--accent)" fill-opacity=".26" stroke="var(--accent)" stroke-opacity=".7" stroke-width="1"/>`;
      out += `<rect class="hi" x="${x}" width="${w}" rx="2" fill="var(--accent)"/>`;
    }
    out += `<path id="histSample" fill="none" stroke="rgba(239,228,210,.95)" stroke-width="1.6" stroke-dasharray="5 5" stroke-linejoin="round"/>`;
    out += `<rect x="0" y="${H.base + 16}" width="${H.w}" height="8" rx="4" fill="url(#hueg)"/>`;
    out += `<text x="0" y="${H.base + 46}" fill="rgba(239,228,210,.55)" font-size="11" letter-spacing="2.4" font-family="Jost,sans-serif">HUE  →</text>`;
    out += `<text x="${H.w}" y="${H.base + 46}" text-anchor="end" fill="rgba(239,228,210,.55)" font-size="11" letter-spacing="2.4" font-family="Jost,sans-serif">FREQUENCY ↑</text>`;
    H.svg.innerHTML = out;
    H.rects = { r: $$(".hr", H.svg), i: $$(".hi", H.svg), path: $("#histSample") };
    H.state.ref = new Array(H.bins).fill(0);
    H.state.smp = new Array(H.bins).fill(0);
  }

  function paintHist() {
    const bw = H.w / H.bins;
    let d = "";
    for (let i = 0; i < H.bins; i++) {
      const rh = H.state.ref[i] * H.max, sh = H.state.smp[i] * H.max, ih = Math.min(rh, sh);
      H.rects.r[i].setAttribute("y", H.base - rh); H.rects.r[i].setAttribute("height", Math.max(rh, 0));
      H.rects.i[i].setAttribute("y", H.base - ih); H.rects.i[i].setAttribute("height", Math.max(ih, 0));
      const cx = i * bw + bw / 2, y = H.base - sh;
      d += (i ? "L" : "M") + cx.toFixed(1) + " " + y.toFixed(1);
    }
    H.rects.path.setAttribute("d", d);
  }

  function renderHist(key, animate) {
    if (!H.svg || !H.rects) return;
    const data = histData(key);
    $("#histName").textContent = THEMES[key].name;
    const scoreEl = $("#histScore");
    const target = { ref: data.r, smp: data.s, score: data.score };
    if (!animate || reduceMotion || !H.ready) {
      H.state.ref = target.ref; H.state.smp = target.smp; H.state.score = data.score; paintHist(); scoreEl.textContent = data.score.toFixed(2);
      return;
    }
    if (H.tween) H.tween.kill();
    const from = { p: 0, ref: [...H.state.ref], smp: [...H.state.smp], score: H.state.score || 0 };
    H.tween = gsap.to(from, {
      p: 1, duration: 1.4, ease: "power3.inOut",
      onUpdate() {
        H.state.ref = from.ref.map((v, i) => v + (target.ref[i] - v) * from.p);
        H.state.smp = from.smp.map((v, i) => v + (target.smp[i] - v) * from.p);
        const sc = from.score + (target.score - from.score) * from.p;
        H.state.score = sc;
        scoreEl.textContent = sc.toFixed(2);
        paintHist();
      },
    });
  }

  function initHist() {
    if (!H.svg) return;
    buildHist();
    paintHist();
    ScrollTrigger.create({
      trigger: "#hist", start: "top 78%", once: true,
      onEnter() { H.ready = true; renderHist(current, true); },
    });
  }

  /* ------------------------------------------------------------------------
     8 · PAGE: nav, smooth scroll, reveals, counters
     ------------------------------------------------------------------------ */
  let lenis = null;
  function initScroll() {
    if (!reduceMotion && window.Lenis) {
      lenis = new Lenis({ lerp: 0.09, wheelMultiplier: 0.95, smoothWheel: true });
      lenis.on("scroll", ScrollTrigger.update);
      gsap.ticker.add((time) => lenis.raf(time * 1000));
      gsap.ticker.lagSmoothing(0);
    }
    $$('a[href^="#"]').forEach((a) => {
      a.addEventListener("click", (e) => {
        const target = $(a.getAttribute("href"));
        if (!target) return;
        e.preventDefault();
        closeMenu();
        lenis ? lenis.scrollTo(target, { duration: 1.6, easing: (t) => 1 - Math.pow(1 - t, 4) }) : target.scrollIntoView({ behavior: "smooth" });
      });
    });
  }

  function closeMenu() {
    document.body.classList.remove("menu-open");
    el.nav.classList.remove("menu-open");
    el.burger.setAttribute("aria-expanded", "false");
    lenis && lenis.start();
  }

  function initNav() {
    ScrollTrigger.create({ start: 60, end: 99999, onToggle: (s) => el.nav.classList.toggle("is-scrolled", s.isActive) });
    el.burger.addEventListener("click", () => {
      const open = !el.nav.classList.contains("menu-open");
      el.nav.classList.toggle("menu-open", open);
      document.body.classList.toggle("menu-open", open);
      el.burger.setAttribute("aria-expanded", open);
      lenis && (open ? lenis.stop() : lenis.start());
    });
    $$("[data-link]").forEach((a) => a.addEventListener("click", () => { if (isMobile()) closeMenu(); }));
  }

  function initReveals() {
    ScrollTrigger.batch(".reveal", {
      start: "top 88%", once: true,
      onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, duration: 1.2, stagger: 0.12, ease: "power3.out", overwrite: true }),
    });

    // counters
    $$(".num[data-count]").forEach((n) => {
      const target = +n.dataset.count, obj = { v: 0 };
      ScrollTrigger.create({
        trigger: n, start: "top 90%", once: true,
        onEnter: () => gsap.to(obj, { v: target, duration: reduceMotion ? 0 : 2.2, ease: "power3.out", onUpdate: () => (n.textContent = Math.round(obj.v).toLocaleString("en-US")) }),
      });
    });

    // how-it-works: line draws with scroll, steps rise in sequence
    const mm = gsap.matchMedia();
    mm.add("(min-width: 641px)", () => {
      gsap.fromTo("#stepsLine", { scaleX: 0 }, { scaleX: 1, ease: "none", scrollTrigger: { trigger: "#steps", start: "top 78%", end: "bottom 62%", scrub: 0.6 } });
    });
    mm.add("(max-width: 640px)", () => {
      gsap.fromTo("#stepsLine", { scaleY: 0 }, { scaleY: 1, ease: "none", scrollTrigger: { trigger: "#steps", start: "top 75%", end: "bottom 60%", scrub: 0.6 } });
    });
    if (!reduceMotion) {
      gsap.from(".step", { opacity: 0, y: 40, duration: 1, stagger: 0.14, ease: "power3.out", scrollTrigger: { trigger: "#steps", start: "top 82%", once: true } });
      gsap.from(".rcard > img", { yPercent: 14, rotation: -16, duration: 1.4, ease: "power3.out", stagger: 0.1, scrollTrigger: { trigger: ".cards", start: "top 80%", once: true } });
    }

    // footer wordmark glides in
    if (!reduceMotion) gsap.from(".footer-word", { yPercent: 35, opacity: 0, duration: 1.6, ease: "power3.out", scrollTrigger: { trigger: ".footer-word", start: "top 100%", once: true } });
  }

  /* ------------------------------------------------------------------------
     9 · INPUT: tiles, cards, keyboard, swipe
     ------------------------------------------------------------------------ */
  function initInput() {
    el.tiles.forEach((b) => b.addEventListener("click", () => selectRoast(b.dataset.roast, b)));

    $$(".rcard").forEach((c) => {
      const go = () => {
        selectRoast(c.dataset.roast, null);
        lenis ? lenis.scrollTo(0, { duration: 1.5 }) : scrollTo({ top: 0, behavior: "smooth" });
      };
      c.addEventListener("click", go);
      c.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
    });

    const step = (d) => {
      const base = queued ? queued.next : current;
      const i = (ORDER.indexOf(base) + d + ORDER.length) % ORDER.length;
      const tile = el.tiles[i];
      selectRoast(ORDER[i], tile);
    };
    addEventListener("keydown", (e) => {
      if (scrollY > innerHeight * 0.6 || /input|textarea|select/i.test(document.activeElement.tagName)) return;
      if (e.key === "ArrowRight") step(1);
      if (e.key === "ArrowLeft") step(-1);
    });

    let sx = 0, sy = 0;
    el.hero.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    el.hero.addEventListener("touchend", (e) => {
      const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.6) step(dx < 0 ? 1 : -1);
    }, { passive: true });
  }

  /* ------------------------------------------------------------------------
     10 · BOOT
     ------------------------------------------------------------------------ */
  function boot() {
    Object.entries(THEMES[current].vars).forEach(([k, v]) => html.style.setProperty(k, v)); // one consistent colour format for GSAP
    initScroll();
    initNav();
    intro();
    initParallax();
    initHist();
    initReveals();
    initInput();

    // rebuild floaters when crossing the mobile breakpoint (rare, but keeps counts sane)
    let wasMobile = isMobile();
    let rt;
    addEventListener("resize", () => {
      clearTimeout(rt);
      rt = setTimeout(() => {
        ScrollTrigger.refresh();
        if (wasMobile !== isMobile()) { wasMobile = isMobile(); location.reload(); }
      }, 250);
    });
  }

  const ready = el.beanImg.decode ? el.beanImg.decode().catch(() => {}) : Promise.resolve();
  Promise.race([ready, new Promise((r) => setTimeout(r, 1800))]).then(() => {
    (document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 800))]) : Promise.resolve()).then(boot);
  });
})();
