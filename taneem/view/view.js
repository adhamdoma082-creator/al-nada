"use strict";
/* نص ثنائي: [عربي, English] */
const PHONE = "966535961383";
const $ = s => document.querySelector(s), S = { en: false }, t = p => p[S.en ? 1 : 0];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => (x = clamp(x), x * x * (3 - 2 * x)), mix = (a, b, x) => a + (b - a) * x;
const still = matchMedia("(prefers-reduced-motion:reduce)").matches;

/* الغرف بالمتر حسب مخطط شقة 08 */
const ROOMS = {
  living: [["الصالة والسفرة", "Living and dining"], "4.99 × 5.29", ["جدار تلفزيون من الترافرتين، وأرضية خشب شيفرون، وإضاءة مخفية في السقف.", "A travertine TV wall, chevron wood floor and lighting recessed into the ceiling."]],
  kitchen: [["المطبخ", "Kitchen"], "2.00 × 2.10", ["مطبخ على شكل حرف L مفتوح على السفرة، بسطح بورسلان كريمي.", "An L-shaped kitchen open to the dining area, with a cream porcelain counter."]],
  majlis: [["المجلس", "Majlis"], "3.20 × 3.60", ["جلستان متقابلتان وشباك ركني بارتفاع الغرفة.", "Two facing sofas and a full-height corner window."]],
  bed: [["غرفة النوم", "Bedroom"], "4.39 × 2.99", ["شباك بعرض مترين، وجدار شرائح خشب، وحمام خاص.", "A two-metre-wide window, a slatted wood wall and a private bathroom."]],
  bath: [["حمام غرفة النوم", "En-suite bathroom"], "2.19 × 1.41", ["دش بزجاج شفاف، ومغسلة على خشب الجوز، ومرآة مضيئة.", "A glass shower, a basin on walnut and a lit mirror."]],
  bath2: [["حمام الضيوف", "Guest bathroom"], "1.90 × 1.40"],
  powder: [["دورة مياه المدخل", "Entrance washroom"], "1.80 × 1.10"]
};

/* ===== الفيلم: كل لقطة = [اسم، عدد الفريمات، طول التمرير] ===== */
/* بعد المجسم يمشي الزائر داخل الشقة (walk.js). بدون WebGL2 تعمل اللقطات الجاهزة */
const WALK = Walk.ok;
const SHOTS = WALK ? [["orbit", 44, 2.6], ["dive", 26, 1.3], ["walk", 0, Walk.LEN]] : [["orbit", 44, 2.6], ["dive", 26, 1.3], ["living", 46, 3], ["majlis", 14, 1.7], ["bed", 22, 2.2], ["bath", 10, 1.7]];
const INTRO = 3; let at = 0, sc = INTRO;
for (const s of SHOTS) { s.f0 = at; s.s0 = sc; at += s[1]; sc += s[2]; }
const N = at, LEN = sc, film = $("#film"), stage = $("#stage"), cv = $("#cv"), cx = cv.getContext("2d", { alpha: false });
film.style.height = (LEN + 1) * 100 + "vh";
const small = Math.min(innerWidth, innerHeight) < 620, dir = small ? "m/" : "seq/", imgs = [];
let done = 0, vw = 0, vh = 0, cur = -1, dirty = true;
/* تحميل متدرج: كل 8 فريمات، ثم 4، ثم 2، ثم الكل */
const order = []; for (const st of [8, 4, 2, 1]) for (let i = 0; i < N; i += st) if (!order.includes(i)) order.push(i);
function next() {
  const i = order.shift(); if (i === undefined) return;
  const m = new Image(); m.decoding = "async"; m.src = `${dir}${String(i).padStart(3, "0")}.webp`;
  const fin = ok => { if (ok) { imgs[i] = m; dirty = true; } done++; $("#load i").style.transform = `scaleX(${done / N})`; if (done === N) $("#load").classList.add("done"); next(); };
  m.onload = () => (m.decode ? m.decode() : Promise.resolve()).then(() => fin(true), () => fin(true)); m.onerror = () => fin(false);
}
for (let i = 0; i < 6; i++) next();
if (WALK) { Walk.change = () => { dirty = true; }; Walk.load(); }
const near = (i, a, b) => { for (let d = 0; d < N; d++) { if (i - d >= a && imgs[i - d]) return imgs[i - d]; if (i + d <= b && imgs[i + d]) return imgs[i + d]; } };

/* ===== الواجهة واختيار الدور ===== الإحداثيات بمقاس صورة الواجهة: a = مكان البطاقة بالعربي، e = بالإنجليزي */
const FW = 1448, FH = 1086, WX = 1030, WY = 640;
const FLOORS = [
  { f: 3, n: ["الدور الثالث", "Third floor"], d: ["اسأل فريقنا عن الشقق المتاحة هنا.", "Ask our team which apartments are available on this floor."], a: [190, 400], e: [1130, 300] },
  { f: 2, n: ["الدور الثاني", "Second floor"], d: ["اسأل فريقنا عن الشقق المتاحة هنا.", "Ask our team which apartments are available on this floor."], a: [190, 560], e: [1130, 480] },
  { f: 1, n: ["الدور الأول", "First floor"], d: ["شقة 08 الركنية: غرفة نوم ومجلس، حوالي 80 م².", "Corner apartment 08: one bedroom and a majlis, about 80 m²."], a: [190, 690], e: [1130, 670], tour: true }
];
let floor = 1, auto = !still, view = [0, 0, 1];
function pick(f) {
  floor = f; const F = FLOORS.find(x => x.f === f), c = $("#fcard").children, a = c[2];
  document.querySelectorAll("#hit path").forEach(e => e.classList.toggle("on", +e.dataset.f === f));
  [...$("#floors").children].forEach(e => e.setAttribute("aria-pressed", +e.dataset.f === f));
  c[0].textContent = t(F.n); c[1].textContent = t(F.d); a.textContent = t(F.tour ? ["ادخل الشقة", "Enter the apartment"] : ["اسأل عبر واتساب", "Ask on WhatsApp"]);
  if (F.tour) { a.href = "#film"; a.removeAttribute("target"); }
  else { a.href = `https://wa.me/${PHONE}?text=${encodeURIComponent(t([`السلام عليكم، أرغب في معرفة الشقق المتاحة في ${F.n[0]} في تنيم ڤيو.`, `Hello, which apartments are available on the ${F.n[1].toLowerCase()} of Taneem View?`]))}`; a.target = "_blank"; a.rel = "noopener"; }
  card();
}
function card() {
  const F = FLOORS.find(x => x.f === floor), el = $("#fcard"), g = S.en ? F.e : F.a, [x, y, s] = view;
  const px = vw < 821 ? (vw - el.offsetWidth) / 2 : clamp(x + g[0] * s, 16, vw - el.offsetWidth - 16), py = vw < 821 ? 80 : clamp(y + g[1] * s - el.offsetHeight / 2, 80, vh - el.offsetHeight - 80);
  el.style.transform = `translate(${px}px,${py}px)`;
}
/* نسخة مموّهة من الواجهة: تصغير ثم تكبير، بدون فلتر ثقيل */
{ const m = new Image(); m.onload = () => { const c = $("#soft").getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(m, 0, 0, 181, 136); }; m.src = "img/night.webp"; }
function facade(p) {
  const port = vw < vh, base = Math.max(vw / FW, vh / FH) * 1.02, z = mix(1, port ? 1.8 : 1.85, ease(p / .62)) * mix(1, 1.12, ease((p - .6) / .4)), s = base * z;
  const tx = port ? .60 : (S.en ? .74 : .36), k = ease(p * 1.8), iso = ease((p - .4) / .22);
  let x = mix(vw * tx, vw * .5, k) - mix(WX, port ? WX : 960, k) * s, y = mix(vh * .52, vh * .5, k) - WY * s;
  x = clamp(x, vw - FW * s, 0); y = clamp(y, vh - FH * s, 0); view = [x, y, s];
  const el = $("#shot"); el.style.width = FW * base + "px"; el.style.height = FH * base + "px"; el.style.transform = `translate(${x}px,${y}px) scale(${z})`;
  /* الدور الأول ينفصل عن المبنى */
  $("#soft").style.opacity = iso; $("#slab").style.opacity = ease((p - .3) / .12) * (1 - ease((p - .8) / .14)); $("#slab").style.transform = `scale(${1 + .07 * iso})`; $("#slab").style.filter = `brightness(${1 + .22 * iso})`;
  $("#lit").style.opacity = ease((p - .34) / .2);
  const hero = 1 - ease(p * 7); $("#hit").style.opacity = hero; $("#hit").style.pointerEvents = hero > .5 ? "auto" : "none"; if (p > .03 && floor !== 1) pick(1);
  show($("#fcard"), hero); if (hero > 0) card();
  const tag = $("#tag"); tag.style.transform = `translate(${Math.min(x + 1078 * s + 34, vw - tag.offsetWidth - 12)}px,${y + WY * s - 32}px)`; show(tag, ease((p - .46) * 9) * (1 - ease((p - .76) * 9)));
}
/* مستطيل رسم الفريم: المجسم يُزاح ليترك مكان للمواصفات، والغرف تملأ الشاشة */
function rect(open) {
  const port = vw < vh, r = 16 / 9; let w, h, x, y;
  const cover = Math.max(vw, vh * r);
  if (port) { const wd = vw * 1.95, wi = Math.min(cover, vh * .58 * r); w = mix(wd, wi, open); h = w / r; x = (vw - w) / 2; y = mix(vh * .40, vh * .44, open) - h / 2; }
  else { w = mix(cover * .98, cover, open); h = w / r; x = (vw - w) / 2 + mix(S.en ? .17 : -.17, 0, open) * vw; y = (vh - h) / 2; }
  return [x, y, w, h];
}
const LAB = [[0,0.624,0.674,0.518,0.594,0.564,0.361,0.312,0.486,0.401,0.277,0.49,0.319,0.394,0.596,0.636,0.413],[4,0.63,0.668,0.522,0.595,0.56,0.356,0.311,0.499,0.393,0.281,0.484,0.319,0.399,0.606,0.634,0.404],[8,0.646,0.642,0.534,0.592,0.549,0.345,0.312,0.537,0.374,0.299,0.469,0.321,0.413,0.627,0.625,0.38],[12,0.663,0.597,0.55,0.581,0.53,0.334,0.32,0.593,0.348,0.334,0.449,0.331,0.438,0.653,0.609,0.347],[16,0.674,0.536,0.566,0.561,0.505,0.327,0.342,0.659,0.323,0.389,0.425,0.351,0.473,0.673,0.583,0.314],[20,0.674,0.466,0.579,0.532,0.478,0.329,0.38,0.722,0.307,0.462,0.404,0.383,0.514,0.678,0.55,0.288],[24,0.659,0.398,0.586,0.498,0.451,0.342,0.431,0.768,0.306,0.544,0.39,0.425,0.555,0.666,0.512,0.274],[28,0.635,0.34,0.585,0.465,0.428,0.364,0.487,0.789,0.321,0.624,0.384,0.47,0.589,0.637,0.475,0.274],[32,0.607,0.298,0.58,0.435,0.412,0.391,0.537,0.788,0.347,0.689,0.386,0.513,0.612,0.602,0.444,0.286],[36,0.581,0.271,0.573,0.414,0.403,0.417,0.574,0.773,0.375,0.734,0.392,0.547,0.625,0.569,0.421,0.303],[40,0.563,0.257,0.567,0.402,0.399,0.435,0.595,0.759,0.395,0.759,0.398,0.567,0.631,0.547,0.408,0.316],[43,0.559,0.252,0.565,0.399,0.398,0.439,0.6,0.757,0.401,0.766,0.4,0.573,0.632,0.542,0.405,0.319]];
const LN = [["الصالة", "Living"], ["السفرة", "Dining"], ROOMS.kitchen[0], ROOMS.majlis[0], ROOMS.bed[0], ["حمام", "Bath"], ["حمام", "Bath"], ["دورة مياه", "WC"]];
$("#labels").innerHTML = LN.map(() => "<span></span>").join("");
const spans = [...$("#labels").children];
function show(el, o) { el.style.opacity = o; el.style.visibility = o > .02 ? "visible" : "hidden"; }
function draw(m, r, a) { if (!m) return; cx.globalAlpha = a; const e = r[3] > vh ? 0 : 0; cx.drawImage(m, r[0], r[1], r[2], r[3] + e); cx.globalAlpha = 1; }
let capKey = ""; const SLIDE = .42;
/* شرح كل غرفة: [بداية، نهاية] على مسار المشي */
const TALK = [["living", 1.5, 4], ["kitchen", 4.9, 6.2], ["majlis", 8.5, 10], ["bed", 13.5, 15], ["bath", 16.5, 99]];
const eye = { yaw: 0, pit: 0, down: null };
function walk(q, s0) {
  const v = q - s0, o = ease((v + .3) / .3) * (Walk.ready > 1); show($("#walk"), o); const bl = Walk.ready > 1 && o < 1 && v > -.3 ? `blur(${(48 * o * (1 - o)).toFixed(1)}px)` : ""; $("#walk").style.filter = cv.style.filter = bl; $("#walk").style.pointerEvents = o > .9 ? "auto" : "none";
  show($("#here"), v > .2 ? ease((v - .2) * 4) : 0); show($("#look"), ease((v - 1.6) * 5) * (1 - ease((v - 3) * 4)) * !eye.used); if (o <= 0) return;
  const c = Walk.at(v); c[4] += eye.yaw; c[5] = clamp(c[5] + eye.pit, -60, 60); if (vw < vh) c[5] -= 4;
  if (Walk.draw(c, vw, vh, Math.min(devicePixelRatio || 1, small ? 1.5 : 1.6))) dirty = true;
  const g = $("#herecone"); if (g) g.setAttribute("transform", `translate(${c[1]} ${c[2]}) rotate(${c[4]})`);
}
function render(q) {
  const pi = q / INTRO, inFilm = ease((pi - .8) / .2);
  $("#facade").style.visibility = inFilm < 1 ? "visible" : "hidden"; if (inFilm < 1) facade(clamp(pi / .98));
  show($("#hero"), 1 - ease(pi * 6)); cv.style.opacity = inFilm;
  let s = SHOTS[0]; for (const c of SHOTS) if (q >= c.s0) s = c;
  const p = clamp((q - s.s0) / s[2]), n = s[0], onWalk = n === "walk", a = onWalk ? N - 1 : s.f0, b = onWalk ? a : a + s[1] - 1;
  if (WALK) walk(q, SHOTS[2].s0);
  const open = n === "orbit" ? 0 : n === "dive" ? ease(p * 1.5) : 1, r = rect(open);
  if (inFilm > 0 && !(onWalk && Walk.ready > 1)) {
    cx.fillStyle = "#1b1410"; cx.fillRect(0, 0, vw, vh);
    const grow = mix(.55, 1, inFilm), g = inFilm < 1 ? [r[0] + r[2] * (1 - grow) / 2, r[1] + r[3] * (1 - grow) / 2, r[2] * grow, r[3] * grow] : r;
    /* الغرفة الجديدة تصعد فوق السابقة */
    const slide = ["majlis", "bed", "bath"].includes(n) ? SLIDE : 0, cut = slide ? clamp(p / slide) : 1, f = a + Math.round(clamp((p - slide) / (1 - slide)) * (b - a));
    if (cut < 1) {
      const y0 = Math.max(r[1], 0), h = Math.min(r[1] + r[3], vh) - y0, up = h * (1 - cut);
      cx.save(); cx.beginPath(); cx.rect(0, y0, vw, h); cx.clip();
      draw(near(a - 1, 0, a - 1), [r[0], r[1] - h * .22 * cut, r[2], r[3]], 1); cx.fillStyle = `rgba(20,14,11,${.65 * cut})`; cx.fillRect(0, y0, vw, h);
      cx.beginPath(); cx.rect(0, y0 + up, vw, h); cx.clip(); draw(near(f, a, b), [r[0], r[1] + up, r[2], r[3]], 1); cx.restore();
    } else draw(near(f, a, b), g, 1);
    if (vw < vh && n !== "orbit") for (const [y0, y1] of [[r[1], r[1] + 60], [r[1] + r[3], r[1] + r[3] - 90]]) { const gr = cx.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, "#1b1410"); gr.addColorStop(1, "rgba(27,20,16,0)"); cx.fillStyle = gr; cx.fillRect(0, Math.min(y0, y1), vw, Math.abs(y1 - y0) + 1); }
  }
  /* المواصفات وأسماء الغرف */
  const so = n === "orbit" ? ease((p - .04) * 8) * (inFilm === 1) : n === "dive" ? 1 - ease(p * 5) : 0; show($("#spec"), so);
  const lo = n === "orbit" ? ease((p - .1) * 8) * (1 - ease((p - .9) * 10)) : 0;
  if (n === "orbit") {
    const f = Math.round(p * 43); let i = 0; while (i < LAB.length - 2 && LAB[i + 1][0] <= f) i++;
    const u = LAB[i], v = LAB[i + 1], k = clamp((f - u[0]) / (v[0] - u[0]));
    spans.forEach((e, j) => { e.style.transform = `translate(${r[0] + r[2] * mix(u[1 + j * 2], v[1 + j * 2], k)}px,${r[1] + r[3] * mix(u[2 + j * 2], v[2 + j * 2], k)}px) translate(-50%,-50%)`; });
  }
  spans.forEach((e, j) => e.style.opacity = vw < 820 && j > 4 ? 0 : lo);
  /* شرح الغرفة */
  let key = "", o = 0;
  if (n === "living") { key = p < .72 ? "living" : "kitchen"; o = key === "living" ? ease((p - .03) * 9) * (1 - ease((p - .6) * 9)) : ease((p - .78) * 9) * (1 - ease((p - .97) * 30)); }
  else if (onWalk) { const v = q - s.s0, k = TALK.find(e => v > e[1] && v < e[2]); if (k) { key = k[0]; o = ease((v - k[1]) * 4) * (1 - ease((v - k[2] + .3) / .3)); } }
  else if (ROOMS[n]) { key = n; o = ease((p - SLIDE) * 7) * (n === "bath" ? 1 : 1 - ease((p - .95) * 20)); }
  if (key && key !== capKey) { capKey = key; const c = $("#cap").children, R = ROOMS[key]; c[0].textContent = t(R[0]); c[1].textContent = R[1] + t([" م", " m"]); c[2].textContent = t(R[2]); }
  show($("#cap"), o); $("#veil").style.opacity = Math.max(o, so * (vw < 820)) * (vw < vh && !onWalk ? 0 : 1);
  const stop = onWalk ? [4.2, 7, 11.6, 15.6, 99].findIndex(e => q - s.s0 < e) + 2 : q < INTRO * .7 ? 0 : n === "orbit" || n === "dive" && p < .6 ? 1 : n === "dive" || n === "living" && p < .72 ? 2 : { living: 3, majlis: 4, bed: 5, bath: 6 }[n];
  [...$("#steps").children].forEach((e, i) => e.setAttribute("aria-current", i === stop));
}
const by = n => SHOTS.find(s => s[0] === n);
const ST = WALK ? [2.5, 5.6, 9.4, 14.4, 17.6].map(v => by("walk").s0 + v) : [by("living").s0 + .6, by("living").s0 + 2.8, by("majlis").s0 + 1.2, by("bed").s0 + 1.6, by("bath").s0 + 1.6];
const STOPS = [[["الواجهة", "Façade"], 0], [["المخطط", "Plan"], by("orbit").s0 + .7], [["الصالة", "Living"], ST[0]], [ROOMS.kitchen[0], ST[1]], [ROOMS.majlis[0], ST[2]], [["النوم", "Bedroom"], ST[3]], [["الحمام", "Bath"], ST[4]]];
const jump = q => scrollTo({ top: film.offsetTop + q * innerHeight, behavior: still ? "auto" : "smooth" });
function size() {
  vw = stage.clientWidth; vh = stage.clientHeight; const d = Math.min(devicePixelRatio || 1, 2); cv.width = vw * d; cv.height = vh * d; cx.setTransform(d, 0, 0, d, 0, 0); cx.imageSmoothingQuality = "high"; dirty = true;
}
function loop() {
  const q = clamp((scrollY - film.offsetTop) / innerHeight, 0, LEN), v = still || cur < 0 ? q : cur + (q - cur) * .14, w = Math.abs(q - v) < .0006 ? q : v;
  /* النظر يعود تلقائيًا إلى اتجاه المشي عند متابعة التمرير */
  if (!eye.down && w !== cur && (eye.yaw || eye.pit)) { eye.yaw *= .93; eye.pit *= .93; if (Math.abs(eye.yaw) + Math.abs(eye.pit) < .05) eye.yaw = eye.pit = 0; }
  if ((w !== cur || dirty) && scrollY < film.offsetHeight) { cur = w; dirty = false; render(cur); }
  $("#top").classList.toggle("on", scrollY > film.offsetHeight - 80); if (P.vis) pano(); requestAnimationFrame(loop);
}

/* ===== جولة 360 =====  y = العمق في المخطط (بالسالب)، والزاوية 0 = اتجاه +y */
const NODES = {
  living: { n: ["الصالة", "Living"], p: [4.35, -8.15, 1.5], yaw: -118, go: [["dining", 4.35, -6.4], ["powder", 5.25, -7.93]] },
  dining: { n: ["السفرة والمطبخ", "Dining and kitchen"], p: [4.35, -6.15, 1.5], yaw: 95, go: [["living", 4.35, -7.9], ["hall", 4.1, -4.8]] },
  hall: { n: ["الممر", "Hall"], p: [4.0, -4.55, 1.5], yaw: 0, go: [["dining", 4.3, -6.0], ["majlis", 2.95, -3.9], ["bed", 4.15, -3.35]] },
  majlis: { n: ROOMS.majlis[0], p: [2.1, -3.2, 1.45], yaw: -18, go: [["hall", 2.85, -3.95]] },
  bed: { n: ROOMS.bed[0], p: [4.8, -1.65, 1.45], yaw: 78, go: [["hall", 4.15, -3.2], ["bath", 5.5, -3.2]] },
  bath: { n: ["حمام غرفة النوم", "En-suite"], p: [5.75, -3.85, 1.5], yaw: 125, go: [["bed", 5.5, -3.2]] },
  powder: { n: ROOMS.powder[0], p: [5.85, -8.02, 1.5], yaw: 25, go: [["living", 5.35, -7.93]] }
};
const P = { yaw: 0, pit: -4, fov: 78, vy: 0, id: "", vis: false, tex: {}, auto: !still, dirty: true }, box = $("#pano"), gc = $("#gl"), gl = gc.getContext("webgl", { antialias: false }), rad = Math.PI / 180;
let U = {};
if (gl) {
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); return o; }, pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}"));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, "precision highp float;varying vec2 v;uniform sampler2D s;uniform vec2 t;uniform float y,p;void main(){vec3 d=normalize(vec3(v.x*t.x,1.,v.y*t.y));float c=cos(p),n=sin(p);d=vec3(d.x,d.y*c-d.z*n,d.y*n+d.z*c);float o=atan(d.x,d.y)+y;gl_FragColor=texture2D(s,vec2(fract(.5+o/6.2831853),.5-asin(clamp(d.z,-1.,1.))/3.1415927));}"));
  gl.linkProgram(pr); gl.useProgram(pr); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "a"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "a"), 2, gl.FLOAT, false, 0, 0); for (const k of ["t", "y", "p"]) U[k] = gl.getUniformLocation(pr, k);
}
function load(id) {
  return P.tex[id] ||= new Promise((ok, no) => {
    const m = new Image(); m.onload = () => {
      let src = m; const mx = gl.getParameter(gl.MAX_TEXTURE_SIZE); if (m.width > mx) { src = document.createElement("canvas"); src.width = mx; src.height = mx / 2; src.getContext("2d").drawImage(m, 0, 0, mx, mx / 2); }
      const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, src);
      for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      ok(x);
    }; m.onerror = () => { delete P.tex[id]; no(); }; m.src = `pano/${id}.webp`;
  });
}
async function enter(id, keep) {
  if (!gl || id === P.id) return; const first = !P.id; P.id = id; const nd = NODES[id]; ui(); $("#wait").classList.add("on"); if (!first) gc.classList.add("out"); $("#hots").innerHTML = "";
  let x; try { [x] = await Promise.all([load(id), new Promise(r => setTimeout(r, first || still ? 0 : 260))]); } catch { $("#wait").textContent = t(["تعذّر فتح الغرفة. اختر غرفة أخرى أو أعد المحاولة.", "This room could not be opened. Try another room or try again."]); P.id = ""; return; }
  if (P.id !== id) return;
  P.now = x; P.yaw = nd.yaw; P.pit = -6; P.vy = 0; P.dirty = true; $("#wait").classList.remove("on"); gc.classList.remove("out"); hots(); nd.go.forEach(g => load(g[0]).catch(() => {}));
}
function hots() {
  const nd = NODES[P.id]; if (!nd) return;
  $("#hots").innerHTML = nd.go.map(g => `<button class="hot" data-id="${g[0]}"><i></i><span>${t(NODES[g[0]].n)}</span></button>`).join(""); P.dirty = true;
}
function pano() {
  if (!P.now) return;
  if (P.auto && !P.down) { P.yaw += .035; P.dirty = true; } else if (Math.abs(P.vy) > .01 && !P.down) { P.yaw += P.vy; P.vy *= .93; P.dirty = true; }
  if (!P.dirty) return; P.dirty = false;
  const w = box.clientWidth, h = box.clientHeight, d = Math.min(devicePixelRatio || 1, 2); if (gc.width !== Math.round(w * d) || gc.height !== Math.round(h * d)) { gc.width = Math.round(w * d); gc.height = Math.round(h * d); }
  const ty = Math.tan((w > h ? P.fov * .72 : P.fov * 1.2) * rad / 2), tx = ty * w / h, y = P.yaw * rad, p = P.pit * rad;
  gl.viewport(0, 0, gc.width, gc.height); gl.bindTexture(gl.TEXTURE_2D, P.now); gl.uniform2f(U.t, tx, ty); gl.uniform1f(U.y, y); gl.uniform1f(U.p, p); gl.drawArrays(gl.TRIANGLES, 0, 3);
  const nd = NODES[P.id];
  [...$("#hots").children].forEach((e, i) => {
    const g = nd.go[i], dx = g[1] - nd.p[0], dy = g[2] - nd.p[1], ds = Math.hypot(dx, dy), k = Math.max(ds, 1.25) / ds, a = Math.atan2(dx, dy) - y, L = ds * k, X = Math.sin(a) * L, F = Math.cos(a) * L, Z = .12 - nd.p[2];
    const f = F * Math.cos(p) + Z * Math.sin(p), z = -F * Math.sin(p) + Z * Math.cos(p), sx = X / f / tx, sy = z / f / ty, on = f > .1 && Math.abs(sx) < 1.05 && sy < 1;
    e.style.visibility = on ? "visible" : "hidden"; if (on) e.style.transform = `translate(${(sx + 1) / 2 * w}px,${Math.min((1 - sy) / 2 * h, h - 52)}px)`;
  });
  const c = $("#cone"); if (c) c.setAttribute("transform", `translate(${nd.p[0]} ${-nd.p[1]}) rotate(${P.yaw})`);
}
const PLAN = [["majlis", .2, .2, 3.2, 3.6], ["bed", 3.6, .2, 4.39, 2.99], ["", .2, 3.99, 1.9, 1.4], ["hall", 2.3, 3.99, 2.5, 1.5], ["hall", 3.6, 3.39, 1.2, 2.1], ["bath", 5, 3.39, 2.19, 1.41], ["dining", 5.1, 4.99, 2.09, 2.1], ["living", .2, 5.49, 4.99, 5.39], ["powder", 5.39, 7.29, 1.8, 1.1]];
function ui() {
  $("#where").textContent = t(NODES[P.id].n);
  $("#tabs").innerHTML = Object.entries(NODES).map(([k, n]) => `<button data-id="${k}" aria-pressed="${k === P.id}">${t(n.n)}</button>`).join("");
  $("#map").innerHTML = `<svg viewBox="-.1 -.1 8.4 11.3" aria-hidden="true">${PLAN.map(r => `<rect x="${r[1]}" y="${r[2]}" width="${r[3]}" height="${r[4]}" fill="${r[0] === P.id ? "#8a7354" : "#54433a"}"${r[0] ? ` data-id="${r[0]}" style="cursor:pointer"` : ""}/>`).join("")}<g id="cone"><path d="M0 0L-1.3-2.2A2.6 2.6 0 0 1 1.3-2.2Z" fill="#f7f3ec" opacity=".5"/></g>${Object.entries(NODES).map(([k, n]) => `<circle cx="${n.p[0]}" cy="${-n.p[1]}" r="${k === P.id ? .34 : .22}" fill="${k === P.id ? "#fff" : "#d6c5a6"}" pointer-events="none"/>`).join("")}</svg>`;
}
box.addEventListener("click", e => { const b = e.target.closest("[data-id]"); if (b) enter(b.dataset.id); });
$("#tabs").addEventListener("click", e => { const b = e.target.closest("[data-id]"); if (b) enter(b.dataset.id); });
box.addEventListener("pointerdown", e => { if (e.target.closest("button,#map")) return; P.down = [e.clientX, e.clientY, P.yaw, P.pit, e.clientX]; P.auto = false; P.vy = 0; box.classList.add("drag"); box.setPointerCapture(e.pointerId); });
box.addEventListener("pointermove", e => { if (!P.down) return; const k = P.fov / box.clientHeight * .9; P.yaw = P.down[2] - (e.clientX - P.down[0]) * k; if (e.pointerType === "mouse" || document.fullscreenElement) P.pit = clamp(P.down[3] + (e.clientY - P.down[1]) * k, -70, 70); P.vy = -(e.clientX - P.down[4]) * k * .6; P.down[4] = e.clientX; P.dirty = true; });
for (const n of ["pointerup", "pointercancel"]) box.addEventListener(n, () => { P.down = null; box.classList.remove("drag"); });
box.addEventListener("keydown", e => { const k = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key]; if (!k) return; e.preventDefault(); P.auto = false; P.yaw += k[0]; P.pit = clamp(P.pit + k[1], -70, 70); P.dirty = true; });
$("#full").addEventListener("click", () => { if (document.fullscreenElement) document.exitFullscreen(); else if (box.requestFullscreen) box.requestFullscreen(); else box.scrollIntoView(); });
if (!box.requestFullscreen) $("#full").hidden = true, $("#full").style.display = "none";
new ResizeObserver(() => { P.dirty = true; }).observe(box);
new IntersectionObserver(e => { P.vis = e[0].isIntersecting; if (P.vis && !P.id) enter("living"); }, { rootMargin: "300px" }).observe(box);
if (!gl) $("#tour").hidden = true;

/* السحب أثناء المشي للنظر حولك */
{ const w = $("#walk"); w.addEventListener("pointerdown", e => { eye.down = [e.clientX, e.clientY, eye.yaw, eye.pit]; eye.used = true; w.classList.add("drag"); w.setPointerCapture(e.pointerId); });
  w.addEventListener("pointermove", e => { if (!eye.down) return; const k = 62 / vh; eye.yaw = eye.down[2] - (e.clientX - eye.down[0]) * k; if (e.pointerType === "mouse") eye.pit = eye.down[3] + (e.clientY - eye.down[1]) * k; dirty = true; });
  for (const n of ["pointerup", "pointercancel"]) w.addEventListener(n, () => { eye.down = null; eye.yaw = ((eye.yaw + 180) % 360 + 360) % 360 - 180; w.classList.remove("drag"); }); }
$("#here").innerHTML = `<svg viewBox="-.1 -.1 8.4 11.3">${PLAN.map(r => `<rect x="${r[1]}" y="${r[2]}" width="${r[3]}" height="${r[4]}" fill="#6d584a"/>`).join("")}<g id="herecone"><path d="M0 0L-1.3-2.2A2.6 2.6 0 0 1 1.3-2.2Z" fill="#f7f3ec" opacity=".55"/><circle r=".34" fill="#d6c5a6"/></g></svg>`;

/* ===== الصور ===== */
const SHOW = [["living", ["الصالة", "Living room"]], ["living2", ["السفرة من الصالة", "Dining from the living room"]], ["majlis", ROOMS.majlis[0]], ["bedroom", ROOMS.bed[0]], ["kitchen", ROOMS.kitchen[0]]];
$("#grid").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const d = document.createElement("dialog"), m = new Image(); m.src = b.querySelector("img").src; m.alt = b.textContent; d.append(m); document.body.append(d); d.addEventListener("click", () => d.close()); d.addEventListener("close", () => d.remove()); d.showModal(); });

function language(en) {
  S.en = en; const h = document.documentElement; h.lang = en ? "en" : "ar"; h.dir = en ? "ltr" : "rtl"; $("#lang").textContent = en ? "العربية" : "English"; $("#lang").lang = en ? "ar" : "en";
  for (const [a, k] of [["en", "textContent"], ["enLabel", "ariaLabel"], ["enAlt", "alt"]]) document.querySelectorAll(`[data-${a.replace(/[A-Z]/g, c => "-" + c.toLowerCase())}]`).forEach(e => { e.ar ??= {}; e.ar[a] ??= e[k]; e[k] = en ? e.dataset[a] : e.ar[a]; });
  document.title = t(["تنيم ڤيو: جولة داخل الشقة", "Taneem View: inside the apartment"]);
  const u = `https://wa.me/${PHONE}?text=${encodeURIComponent(t(["السلام عليكم، شاهدت جولة شقة 08 في تنيم ڤيو وأرغب في حجز زيارة.", "Hello, I saw the tour of apartment 08 in Taneem View and would like to book a viewing."]))}`;
  document.querySelectorAll("[data-wa]").forEach(a => { a.href = u; a.target = "_blank"; a.rel = "noopener"; });
  $("#steps").innerHTML = STOPS.map(s => `<button>${t(s[0])}</button>`).join(""); spans.forEach((e, i) => e.textContent = t(LN[i]));
  $("#roomlist").innerHTML = ["living", "kitchen", "majlis", "bed", "bath", "bath2", "powder"].map(k => `<li><span>${t(ROOMS[k][0])}</span><b>${ROOMS[k][1]}${t([" م", " m"])}</b></li>`).join("");
  $("#grid").innerHTML = SHOW.map(s => `<button><img src="img/${s[0]}.webp" alt="" loading="lazy" width="1920" height="1080"><span>${t(s[1])}</span></button>`).join("");
  if (P.id) { ui(); hots(); }
  $("#floors").innerHTML = FLOORS.map(F => `<button data-f="${F.f}">${t(F.n)}</button>`).join(""); pick(floor); capKey = ""; dirty = true;
}
/* اختيار الدور: يتنقل وحده حتى أول لمسة من الزائر */
const hand = e => { const b = e.target.closest("[data-f]"); if (b) { auto = false; pick(+b.dataset.f); } };
$("#hit").addEventListener("pointerover", hand); $("#hit").addEventListener("click", hand); $("#floors").addEventListener("click", hand);
for (const n of ["pointerenter", "focusin"]) $("#fcard").addEventListener(n, () => { auto = false; });
$("#fcard a").addEventListener("click", e => { if (floor === 1) { e.preventDefault(); jump(STOPS[1][1]); } });
setInterval(() => { if (auto && scrollY < 20 && !document.hidden) pick(floor % 3 + 1); }, 2600);
$("#steps").addEventListener("click", e => { const i = [...$("#steps").children].indexOf(e.target.closest("button")); if (i >= 0) jump(STOPS[i][1]); });
document.querySelector("[data-go]").addEventListener("click", e => { e.preventDefault(); jump(STOPS[1][1]); });
$("#lang").addEventListener("click", () => { language(!S.en); try { localStorage.setItem("taneem-lang", S.en ? "en" : "ar"); } catch { /* التخزين معطل */ } });
let saved = null; try { saved = localStorage.getItem("taneem-lang"); } catch { /* التخزين معطل */ }
language(saved === "en"); size(); addEventListener("resize", size); requestAnimationFrame(loop);
