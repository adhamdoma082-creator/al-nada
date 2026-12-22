'use strict';
/* كل نص مكتوب كزوج: [عربي, English] */
const PHONE = '966535961383';

/* ===== بيانات المشاريع: عدّل هنا ===== */
const PROJECTS = [
  { id: 'nada', type: 'villa', name: ['نُزل الندى', 'Al-Nada Inn'], where: ['حي الندى، الرياض', 'Al Nada, Riyadh'],
    text: ['فيلا بثلاثة أدوار بواجهة من الحجر الطبيعي ومصعد خاص، منفّذة وجاهزة.', 'A three-storey villa with a natural-stone façade and a private elevator. Built and ready.'],
    facts: [['348', ['م² مساحة الأرض', 'm² land area']], ['10', ['غرف نوم', 'bedrooms']]], more: true },
  { id: 'view', type: 'flat', name: ['تنيم ڤيو', 'Taneem View'], where: ['الرياض', 'Riyadh'],
    text: ['شقق سكنية للبيع. ادخل شقة 08 من الواجهة وتجوّل في غرفها بزاوية 360 درجة.', 'Apartments for sale. Enter apartment 08 from the façade and look around its rooms in 360°.'], facts: [], tour: 'view/' },
  { id: 'residence', type: 'flat', name: ['تنيم ريزدنس', 'Taneem Residence'], where: ['حي العارض، الرياض', 'Al Arid, Riyadh'],
    text: ['مشروع سكني بتصميم مختلف عن التقليدي ومواقف إضافية، قرب طريق ريحانة وينفذ إلى طريقي أبي بكر الصديق والملك عبدالعزيز.', 'A residential project with an unconventional design and extra parking, near Rehana Road with direct access to Abu Bakr Al-Siddiq and King Abdulaziz roads.'],
    facts: [['920', ['م² مساحة الأرض', 'm² land area']], ['18', ['وحدة سكنية', 'units']]] },
  { id: 'lavera', type: 'villa', name: ['تنيم لافيرا', 'Taneem Lavera'], where: ['الرياض', 'Riyadh'],
    text: ['فيلا سكنية للبيع. تواصل معنا لمعرفة المساحات والتفاصيل.', 'A villa for sale. Contact us for sizes and details.'], facts: [] },
  { id: 'narjis', type: 'flat', name: ['تنيم النرجس', 'Taneem Al Narjis'], where: ['حي النرجس، الرياض', 'Al Narjis, Riyadh'],
    text: ['مشروع سكني بطابع نيو كلاسيك في الكيلو الخامس، نافذ على طريق عثمان بن عفان.', 'A neo-classical residential project at the fifth kilometre, with direct access to Othman bin Affan Road.'],
    facts: [['750', ['م² مساحة الأرض', 'm² land area']], ['11', ['وحدة سكنية', 'units']]], units: 11 }
];

/* ===== مخططات نُزل الندى: r = [يسار، أعلى، عرض، ارتفاع] بوحدات صورة المخطط ===== */
const MASTER = ['جناح رئيسي', 'Master suite'], BED = ['غرفة نوم', 'Bedroom'], LIVING = ['الصالة', 'Living hall'],
  KITCHEN = ['المطبخ', 'Kitchen'], STORE = ['مستودع', 'Storage'], LAUNDRY = ['غسيل', 'Laundry'], LIFT = ['المصعد', 'Elevator'];
const FLOORS = [
  { name: ['الأرضي', 'Ground'], w: 700, sum: ['حوالي 250 م²، 3 غرف نوم و4 دورات مياه', 'About 250 m², 3 bedrooms and 4 bathrooms'], rooms: [
    [MASTER, '5.20 × 4.00', [92, 145, 238, 178]], [['غرفة ملابس', 'Dressing room'], '2.50 × 1.60', [212, 325, 115, 78]],
    [['غرفة نوم بحمام خاص', 'En-suite bedroom'], '4.60 × 4.00', [408, 145, 204, 178]], [BED, '3.80 × 3.80', [408, 335, 176, 165]],
    [LIVING, '6.20 × 6.80', [340, 520, 278, 278]], [['مجلس رجال', "Men's majlis"], '4.40 × 4.00', [302, 866, 202, 192]],
    [KITCHEN, '5.40 × 3.80', [90, 508, 245, 142]], [STORE, '2.00 × 3.50', [90, 662, 78, 155]],
    [LIFT, '1.50 × 1.80', [182, 782, 60, 82]], [['حديقة خلفية', 'Back garden'], '11.60 × 2.00', [90, 52, 536, 86]],
    [['مواقف السيارات', 'Parking'], ['3 سيارات', '3 cars'], [85, 1090, 425, 250]] ] },
  { name: ['الأول', 'First'], w: 600, sum: ['حوالي 200 م²، 4 غرف نوم و5 دورات مياه', 'About 200 m², 4 bedrooms and 5 bathrooms'], rooms: [
    [MASTER, '4.40 × 3.80', [268, 80, 228, 192]], [BED, '3.00 × 3.70', [102, 158, 163, 188]],
    [BED, '3.00 × 3.50', [102, 358, 157, 178]], [BED, '3.00 × 3.70', [337, 493, 164, 185]],
    [LIVING, '4.40 × 5.70', [272, 780, 234, 250]], [['مجلس', 'Majlis'], '4.40 × 4.00', [245, 1062, 265, 218]],
    [KITCHEN, '3.00 × 3.50', [102, 640, 163, 172]], [["غرفة خادمة", "Maid's room"], '3.00 × 1.60', [102, 548, 156, 80]],
    [STORE, '3.00 × 1.50', [337, 690, 165, 70]], [LAUNDRY, '1.30 × 1.80', [190, 825, 70, 86]],
    [LIFT, '1.50 × 1.80', [102, 825, 78, 96]], [['شرفة أمامية', 'Front balcony'], '4.90 × 1.00', [245, 1290, 268, 54]] ] },
  { name: ['الملحق والسطح', 'Annex and roof'], w: 609, sum: ['حوالي 165 م²، 3 غرف نوم و3 دورات مياه', 'About 165 m², 3 bedrooms and 3 bathrooms'], rooms: [
    [MASTER, '4.40 × 4.70', [272, 65, 250, 255]], [BED, '3.00 × 4.50', [85, 200, 175, 248]],
    [BED, '3.00 × 4.50', [342, 462, 180, 243]], [LIVING, '4.90 × 6.70', [235, 805, 284, 336]],
    [KITCHEN, '3.00 × 3.50', [82, 655, 180, 185]], [LAUNDRY, '2.00 × 1.60', [140, 562, 120, 88]],
    [STORE, '2.00 × 1.50', [342, 715, 120, 78]], [LIFT, '1.50 × 1.80', [82, 855, 85, 100]],
    [['سطح خاص', 'Roof terrace'], '7.60 × 4.00', [78, 1168, 454, 204]] ] }
];

const PARTNERS = { REGA: ['الهيئة العامة للعقار', 'REGA'], Ministry_of_Tourism: ['وزارة السياحة', 'Ministry of Tourism'], wafi: ['وافي', 'Wafi'], rer: ['السجل العقاري', 'RER'], ejar: ['إيجار', 'Ejar'],
  Sukuk_Capital: ['صكوك', 'Sukuk Capital'], CAM_Invest: ['CAM Invest', 'CAM Invest'], QMM: ['قمم', 'QMM'], tawuniya: ['التعاونية', 'Tawuniya'], sabic: ['سابك', 'SABIC'],
  rajhi: ['حديد الراجحي', 'Rajhi Steel'], Alfanar: ['الفنار', 'Alfanar'], GROHE: ['GROHE', 'GROHE'], JOTUN: ['JOTUN', 'JOTUN'], jazeera: ['دهانات الجزيرة', 'Jazeera Paints'] };

/* ===== النماذج ===== */
const F = {
  name: { l: ['الاسم', 'Name'], ac: 'name' },
  phone: { l: ['رقم الجوال', 'Mobile number'], type: 'tel', ac: 'tel' },
  email: { l: ['البريد الإلكتروني', 'Email'], type: 'email', ac: 'email' },
  project: { l: ['المشروع', 'Project'], opts: () => PROJECTS.map(p => p.name) },
  unit: { l: ['رقم الوحدة (اختياري)', 'Unit number (optional)'], optional: true, opts: () => Array.from({ length: 11 }, (_, i) => [`${i + 1}`, `${i + 1}`]) },
  pay: { l: ['وسيلة الدفع', 'Payment method'], opts: () => [['كاش', 'Cash'], ['بنك مدعوم', 'Subsidised bank loan'], ['بنك غير مدعوم', 'Non-subsidised bank loan']] },
  fal: { l: ['رقم رخصة فال', 'FAL licence number'] },
  goal: { l: ['المطلوب', 'I want to'], opts: () => [['إعادة بيع', 'Resell'], ['تأجير', 'Rent out']] },
  note: { l: ['وصف المشكلة', 'Describe the problem'], area: true }
};
const KINDS = [
  { id: 'interest', name: ['تسجيل اهتمام', 'Register interest'], f: ['name', 'phone', 'project', 'unit', 'pay'] },
  { id: 'fix', name: ['طلب صيانة', 'Maintenance'], f: ['name', 'phone', 'email', 'project', 'note'] },
  { id: 'resale', name: ['إعادة بيع أو تأجير', 'Resale or rental'], f: ['name', 'phone', 'email', 'project', 'goal'] },
  { id: 'broker', name: ['وسيط عقاري', 'Broker'], f: ['name', 'phone', 'email', 'fal'] }
];

/* ===== أدوات ===== */
const $ = s => document.querySelector(s);
const S = { en: false, type: 'all', proj: 0, angle: 1, unit: null, time: 'dusk', floor: 0, room: null, cad: false, kind: 0, vals: {} };
const t = p => typeof p === 'string' ? p : p[S.en ? 1 : 0];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const seg = (el, items, cur) => {
  const had = el.contains(document.activeElement);
  el.innerHTML = items.map(([v, n]) => `<button type="button" data-v="${v}" aria-pressed="${v === cur}">${t(n)}</button>`).join('');
  if (had) el.querySelector('[aria-pressed=true]')?.focus({ preventScroll: true });
};
const onPick = (sel, fn) => $(sel).addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (b) fn(b.dataset.v); });

/* ===== المشاريع ===== */
function projects() {
  const p = PROJECTS[S.proj];
  seg($('#filter'), [['all', ['الكل', 'All']], ['villa', ['فلل', 'Villas']], ['flat', ['شقق', 'Apartments']]], S.type);
  $('#thumbs').innerHTML = PROJECTS.map((q, i) => `<button type="button" data-v="${i}" aria-pressed="${i === S.proj}" ${S.type !== 'all' && q.type !== S.type ? 'hidden' : ''}><img src="img/${q.id}-t.webp" alt="" width="360" height="240">${t(q.name)}</button>`).join('');
  $('#views').innerHTML = [0, 1, 2].map(a => `<img src="img/${p.id}-${a}.webp" alt="" draggable="false">`).join('');
  $('#stage').setAttribute('aria-label', t([`${p.name[0]}، استخدم السهمين لتغيير الزاوية`, `${p.name[1]}, use the arrow keys to change the angle`]));
  angle(); info();
}
function angle() {
  $('#views').querySelectorAll('img').forEach((m, i) => { m.classList.toggle('on', i === S.angle); m.alt = i === S.angle ? t(PROJECTS[S.proj].name) : ''; });
  seg($('#angles'), [['0', ['يسار', 'Left']], ['1', ['أمام', 'Front']], ['2', ['يمين', 'Right']]], `${S.angle}`);
}
function info() {
  const p = PROJECTS[S.proj], had = document.activeElement?.dataset?.unit;
  $('#info').innerHTML = `<div><h3>${t(p.name)}</h3><p class="where">${t(p.where)}</p></div><p>${t(p.text)}</p>` +
    (p.facts.length ? `<dl>${p.facts.map(([n, l]) => `<div><dt>${t(l)}</dt><dd>${n}</dd></div>`).join('')}</dl>` : '') +
    (p.units ? `<div><p>${t(['اختر الوحدة التي تهمك', 'Pick the unit you are interested in'])}</p><div class="units">${Array.from({ length: p.units }, (_, i) => `<button type="button" data-unit="${i + 1}" aria-label="${t(['وحدة', 'Unit'])} ${i + 1}" aria-pressed="${S.unit === i + 1}">${i + 1}</button>`).join('')}</div></div>` : '') +
    `<div class="acts"><button type="button" class="btn" data-pick="${p.id}">${S.unit && p.units ? t([`سجّل اهتمامك بالوحدة ${S.unit}`, `Register interest in unit ${S.unit}`]) : t(['سجّل اهتمامك', 'Register interest'])}</button>` +
    (p.tour ? `<a class="btn line" href="${p.tour}index.html">${t(['ادخل الشقة', 'Step inside'])}</a>` : '') + (p.more ? `<a class="btn line" href="#nada">${t(['شاهد المخططات', 'See the floor plans'])}</a>` : '') + '</div>';
  if (had) $(`[data-unit="${had}"]`)?.focus({ preventScroll: true });
}
const turn = d => { const a = Math.min(2, Math.max(0, S.angle + d)); if (a !== S.angle) { S.angle = a; angle(); } };
onPick('#filter', v => { S.type = v; if (v !== 'all' && PROJECTS[S.proj].type !== v) { S.proj = PROJECTS.findIndex(p => p.type === v); S.angle = 1; } projects(); });
onPick('#thumbs', v => { S.proj = +v; S.angle = 1; projects(); $(`#thumbs [data-v="${v}"]`).focus({ preventScroll: true }); });
onPick('#angles', v => { S.angle = +v; angle(); });
$('#info').addEventListener('click', e => { const u = e.target.dataset.unit; if (u) { S.unit = S.unit === +u ? null : +u; info(); } });
{
  const st = $('#stage'); let x = null;
  st.addEventListener('pointerdown', e => { if (!e.target.closest('button')) { x = e.clientX; st.setPointerCapture(e.pointerId); } });
  st.addEventListener('pointermove', e => { if (x === null) return; const d = e.clientX - x, step = Math.min(110, st.clientWidth / 5); if (Math.abs(d) > step) { turn(d > 0 ? -1 : 1); x = e.clientX; } });
  for (const n of ['pointerup', 'pointercancel']) st.addEventListener(n, () => { x = null; });
  st.addEventListener('keydown', e => { if (e.target === st && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); turn(e.key === 'ArrowLeft' ? -1 : 1); } });
}

/* ===== نُزل الندى ===== */
function time() {
  document.querySelectorAll('#sky>img').forEach(m => m.classList.toggle('on', m.dataset.t === S.time));
  seg($('#times'), [['day', ['نهار', 'Day']], ['dusk', ['غروب', 'Dusk']], ['night', ['ليل', 'Night']]], S.time);
}
function plan() {
  const f = FLOORS[S.floor];
  seg($('#floors'), FLOORS.map((x, i) => [`${i}`, x.name]), `${S.floor}`);
  seg($('#mode'), [['3d', ['مجسم', '3D plan']], ['cad', ['المخطط الهندسي', 'Drawing']]], S.cad ? 'cad' : '3d');
  $('#plan').classList.toggle('cad', S.cad);
  const im = $('#planimg'), src = `img/${S.cad ? 'cad' : 'plan'}${S.floor}.webp`;
  if (im.getAttribute('src') !== src) im.src = src;
  im.alt = `${t(['مخطط الدور', 'Floor plan'])}: ${t(f.name)}`;
  $('#sum').textContent = t(f.sum);
  $('#spots').innerHTML = f.rooms.map(([n, , r], i) => `<button type="button" tabindex="-1" data-v="${i}" class="${i === S.room ? 'on' : ''}" title="${t(n)}" aria-label="${t(n)}" style="left:${r[0] / f.w * 100}%;top:${r[1] / 14}%;width:${r[2] / f.w * 100}%;height:${r[3] / 14}%"></button>`).join('');
  $('#list').innerHTML = f.rooms.map(([n, d], i) => `<li><button type="button" data-v="${i}" aria-pressed="${i === S.room}"><span>${t(n)}</span><bdi>${t(d)}</bdi></button></li>`).join('');
}
const room = v => { S.room = S.room === +v ? null : +v; if (S.room !== null) S.cad = false; plan(); };
onPick('#times', v => { S.time = v; time(); });
onPick('#floors', v => { S.floor = +v; S.room = null; plan(); });
onPick('#mode', v => { S.cad = v === 'cad'; if (S.cad) S.room = null; plan(); });
onPick('#spots', room);
onPick('#list', v => { room(v); $(`#list [data-v="${v}"]`).focus({ preventScroll: true });  if (S.room !== null && innerWidth <= 900) $('#plan').scrollIntoView({ block: 'center' }); });

/* ===== التواصل ===== */
const keep = () => $('#fields').querySelectorAll('[name]').forEach(i => { S.vals[i.name] = i.value; });
function form() {
  const k = KINDS[S.kind];
  seg($('#kinds'), KINDS.map((x, i) => [`${i}`, x.name]), `${S.kind}`);
  const narjis = `${PROJECTS.findIndex(p => p.units)}`;
  $('#fields').innerHTML = k.f.filter(n => n !== 'unit' || S.vals.project === narjis).map(n => {
    const f = F[n], a = `id="f-${n}" name="${n}" aria-describedby="e-${n}"`;
    const c = f.opts ? `<select ${a}><option value="">${t(['اختر', 'Choose'])}</option>${f.opts().map((o, i) => `<option value="${i}">${t(o)}</option>`).join('')}</select>`
      : f.area ? `<textarea ${a}></textarea>` : `<input ${a} type="${f.type || 'text'}" autocomplete="${f.ac || 'off'}" ${/tel|email/.test(f.type) ? 'dir="ltr"' : ''}>`;
    return `<label class="${f.area ? 'wide' : ''}" for="f-${n}">${t(f.l)}${c}<span class="err" id="e-${n}"></span></label>`;
  }).join('');
  $('#fields').querySelectorAll('[name]').forEach(i => { i.value = S.vals[i.name] || ''; });
}
const digits = s => s.replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[\s()-]/g, '');
function problem(n, v) {
  const f = F[n];
  if (!v) return f.optional ? '' : t(['هذا الحقل مطلوب', 'This field is required']);
  if (n === 'phone' && !/^(\+?966|00966|0)?5\d{8}$/.test(digits(v))) return t(['اكتب رقم جوال سعودي، مثل 05xxxxxxxx', 'Enter a Saudi mobile number, such as 05xxxxxxxx']);
  if (n === 'email' && !/^\S+@\S+\.\S+$/.test(v)) return t(['اكتب بريدًا صحيحًا، مثل name@example.com', 'Enter a valid email, such as name@example.com']);
  return '';
}
onPick('#kinds', v => { keep(); S.kind = +v; $('#msg').textContent = ''; form(); });
$('#fields').addEventListener('change', e => { if (e.target.name === 'project') { keep(); form(); $('#f-project').focus({ preventScroll: true }); } });
$('#form').addEventListener('submit', e => {
  e.preventDefault(); keep();
  let bad = null; const lines = [`${t(['طلب جديد من الموقع', 'New website request'])}: ${t(KINDS[S.kind].name)}`];
  $('#fields').querySelectorAll('[name]').forEach(i => {
    const v = i.value.trim(), p = problem(i.name, v);
    $(`#e-${i.name}`).textContent = p; i.setAttribute('aria-invalid', !!p);
    if (p && !bad) bad = i;
    if (v) lines.push(`${t(F[i.name].l).replace(/ \(.*/, '')}: ${F[i.name].opts ? t(F[i.name].opts()[+v]) : v}`);
  });
  if (bad) { bad.focus(); return; }
  const url = `https://wa.me/${PHONE}?text=${encodeURIComponent(lines.join('\n'))}`;
  const m = $('#msg'), a = document.createElement('a');
  a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = t(['افتح واتساب', 'Open WhatsApp']);
  m.replaceChildren(t(['طلبك جاهز. اضغط إرسال داخل واتساب ليصل إلينا. لم يُفتح؟ ', 'Your request is ready. Press send in WhatsApp so it reaches us. Did it not open? ']), a);
  window.open(url, '_blank', 'noopener');
});
document.addEventListener('click', e => {
  const id = e.target.closest('[data-pick]')?.dataset.pick; if (!id) return;
  keep(); S.kind = 0;
  const i = PROJECTS.findIndex(p => p.id === id); S.vals.project = `${i}`;
  S.vals.unit = PROJECTS[i].units && S.unit ? `${S.unit - 1}` : '';
  form(); $('#contact').scrollIntoView(); $('#f-name').focus({ preventScroll: true });
});

/* ===== من المخطط إلى المبنى ===== */
{
  const w = $('#wipe'), set = v => { w.value = v; $('#cmp').style.setProperty('--p', `${v}%`); };
  let live = !calm;
  const stop = () => { live = false; };
  w.addEventListener('input', () => { stop(); set(w.value); });
  w.addEventListener('pointerdown', stop);
  set(calm ? 50 : 6);
  if (live) {
    let t0 = null;
    const go = n => { if (!live) return; t0 ??= n; const k = Math.min(1, Math.max(0, (n - t0 - 500) / 2200)); set(6 + 48 * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(go); };
    requestAnimationFrame(go);
  }
}

/* ===== اللغة والقائمة ===== */
function language(en) {
  keep(); S.en = en;
  document.documentElement.lang = en ? 'en' : 'ar'; document.documentElement.dir = en ? 'ltr' : 'rtl';
  document.title = t(['تنيم للتطوير والاستثمار العقاري', 'Taneem Real Estate Development']);
  document.querySelectorAll('[data-en]').forEach(n => { n.dataset.ar ??= n.textContent; n.textContent = en ? n.dataset.en : n.dataset.ar; });
  for (const [k, attr] of [['enLabel', 'aria-label'], ['enAlt', 'alt']]) document.querySelectorAll(k === 'enLabel' ? '[data-en-label]' : '[data-en-alt]').forEach(n => { n.dataset['ar' + k] ??= n.getAttribute(attr); n.setAttribute(attr, en ? n.dataset[k] : n.dataset['ar' + k]); });
  $('#lang').textContent = en ? 'العربية' : 'English'; $('#lang').lang = en ? 'ar' : 'en';
  $('#logos').innerHTML = Object.entries(PARTNERS).map(([k, n]) => `<img src="img/p-${k}.webp" alt="${t(n)}" loading="lazy">`).join('');
  $('#msg').textContent = '';
  projects(); time(); plan(); form();
}
$('#lang').addEventListener('click', () => { language(!S.en); try { localStorage.setItem('taneem-lang', S.en ? 'en' : 'ar'); } catch { /* التخزين معطل */ } });
const menu = o => { $('#nav').classList.toggle('open', o); $('#menu').setAttribute('aria-expanded', o); };
$('#menu').addEventListener('click', () => menu(!$('#nav').classList.contains('open')));
$('#nav').addEventListener('click', () => menu(false));
let saved = null; try { saved = localStorage.getItem('taneem-lang'); } catch { /* التخزين معطل */ }
language(saved === 'en');
