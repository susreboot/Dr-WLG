// The visit: walking, the tour, labels and controls. The rooms come from world.js, their air from atmosphere.js.
import * as THREE from 'three';
import { openWorld, WALL } from './world.js';
import { atmosphere, drift } from './atmosphere.js';
import { post, loadLook } from './post.js';
import * as sound from './sound.js';
import { rooms as plan, sources } from './content.js';
import { photos } from './photos.js';
import cues from './cues.js';

const $ = id => document.getElementById(id), el = (t, props = {}, ...kids) => { const n = Object.assign(document.createElement(t), props); n.append(...kids); return n; };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, touch = matchMedia('(pointer: coarse)').matches, small = Math.min(innerWidth, innerHeight) < 560 || touch;
const V = (...a) => new THREE.Vector3(...a), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, smooth = t => (t = clamp(t, 0, 1)) * t * (3 - 2 * t), lerp = THREE.MathUtils.lerp;
const turn = (a, b, t) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * t; };
const EYE = 1.62, body = document.body.classList;

/* ---------- the exhibition as plain text: always there, 3D or not ---------- */
function credit(k) { const p = photos[k]; return el('p', { className: 'credit' }, `${p.what || (p.kind === 'now' ? 'Present-day photograph' : 'Historic photograph')}: ${p.caption} ${p.by}. ${p.license}. `, el('a', { href: p.url, textContent: 'Source', target: '_blank', rel: 'noopener' })); }
{
  const cat = $('catalogue-body');
  for (const r of plan) {
    const s = el('section', {}, el('h3', { textContent: `${r.year} · ${r.title}` }), ...(r.wall.text ? [el('p', { textContent: r.wall.text })] : []), ...(cues[r.id]?.lines || []).map(l => el('p', { textContent: l[1] })));
    for (const e of r.exhibits) if (!e.then || photos[e.then]) {
      s.append(el('h4', { textContent: e.title }), ...e.text.map(t => el('p', { textContent: t })));
      const row = el('div', { className: 'pics' }); for (const k of [e.then, e.now]) if (k && photos[k]) row.append(el('figure', {}, el('img', { src: photos[k].file, alt: photos[k].alt, loading: 'lazy' }), credit(k))); if (row.children.length) s.append(row);
    }
    cat.append(s);
  }
  const tunes = el('section'); cat.append(tunes);
  fetch('assets/audio/music/credits.json').then(r => r.ok ? r.json() : []).then(list => { if (list.length) tunes.append(el('h3', { textContent: 'Music' }), ...list.map(m => el('p', { className: 'credit' }, `${plan.find(r => r.id === m.room)?.short || m.room}: ${[m.title, m.performer, m.year].filter(Boolean).join(', ')}. ${m.rights ? m.rights.replace(/\.$/, '') + '. ' : ''}`, /^https?:/.test(m.source) ? el('a', { href: m.source, textContent: 'Source', target: '_blank', rel: 'noopener' }) : m.source || ''))); }).catch(() => { });
  cat.append(el('section', {}, el('h3', { textContent: 'Sources' }), el('ul', {}, ...sources.map(s => el('li', {}, el('a', { href: s.url, textContent: s.title, target: '_blank', rel: 'noopener' }), ` ${s.used}`)))));
  $('read').onclick = $('read2').onclick = () => $('catalogue').showModal(); $('catalogue-close').onclick = () => $('catalogue').close();
}

const voice = $('voice'); let muted = false;
$('sound').onclick = () => { muted = !muted; voice.muted = muted; sound.mute(muted); $('sound').textContent = muted ? 'Sound off' : 'Sound on'; $('sound').setAttribute('aria-pressed', String(!muted)); };
for (const k of ['play', 'pause', 'ended']) voice.addEventListener(k, () => sound.duck(!voice.paused && !voice.ended));

/* ---------- picture quality: dpr is a ceiling, px the most pixels to draw ---------- */
const LEVELS = [{ dpr: .8, px: .8e6, msaa: 0 }, { dpr: 1, px: 1.3e6, msaa: 4 }, { dpr: 1.5, px: 1.9e6, msaa: 4, air: true }, { dpr: 1.5, px: 2.6e6, msaa: 4, air: true, mirror: .4 }, { dpr: 2, px: 4.2e6, msaa: 4, air: true, mirror: .5 }];

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: false, powerPreference: 'high-performance' }); }
catch { body.add('flat'); $('start').disabled = true; $('start').textContent = '3D is not available here'; $('state').textContent = 'This browser could not start 3D graphics. The whole exhibition is available as text and pictures.'; }
if (renderer) start().catch(e => { console.error(e); $('state').textContent = 'The galleries could not be built. The whole exhibition is available as text and pictures.'; });

async function start() {
  renderer.toneMapping = THREE.NoToneMapping; renderer.info.autoReset = false;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(56, 1, .04, 90), film = post(renderer, await loadLook()); scene.background = new THREE.Color(0x050403); scene.matrixWorldAutoUpdate = true;
  document.fonts.load('400 20px "Playwrite US Trad"', 'Aa').catch(() => { });
  const world = await openWorld(renderer, scene, { rooms: plan, photos, small }), rooms = world.rooms; if (!rooms.length) throw Error('no rooms');

  /* ----- size and quality ----- */
  const asked = +new URLSearchParams(location.search).get('quality'); let level = asked ? clamp(asked - 1, 0, 4) : touch ? 1 : small ? 2 : 4, locked = !!asked;
  function fit() {
    const w = innerWidth, h = innerHeight, q = LEVELS[level], d = Math.min(devicePixelRatio, q.dpr, Math.sqrt(q.px / (w * h))); renderer.setPixelRatio(d); renderer.setSize(w, h, false);
    const W = renderer.domElement.width, H = renderer.domElement.height; world.setup(film.resize(W, H, q), camera); if (q.mirror) world.mirrorSize(Math.round(W * q.mirror), Math.round(H * q.mirror)); camera.aspect = w / h; camera.fov = w / h < .8 ? 70 : w / h < 1.2 ? 64 : 58; camera.updateProjectionMatrix();
  }
  addEventListener('resize', fit); fit();
  const pace = { n: 0, slow: 0, sum: 0, before: 0 }; // slow for a while: draw less. If that does not help, the drawing was not the problem.
  function watch(ms) {
    if (locked || ms > 250 || document.hidden || body.contains('lobby')) return; pace.n++; pace.sum += ms; if (ms > 23) pace.slow++; if (pace.n < 110) return; const mean = pace.sum / pace.n;
    if (pace.before && mean > pace.before * .92) { level++; locked = true; fit(); } else if (pace.slow > 70 && level > 0) { pace.before = mean; level--; fit(); } else pace.before = 0; pace.n = pace.slow = pace.sum = 0;
  }

  /* ----- visitor ----- */
  const me = { pos: V(0, EYE, 0), yaw: 0, pitch: 0 }, keys = {}; let flight = null, jump = null, drag = null, openEx = null, touring = false, roomIx = 0, held = false, shift = 0, shiftGoal = 0, lastShot = null, stride = 0, walking = 0, push = 0;
  const roomAt = z => { const i = rooms.findIndex(r => z > r.z1 - WALL / 2); return i < 0 ? rooms.length - 1 : i; };
  const panelW = () => innerWidth >= 860 ? Math.min(420, innerWidth * .4) : 0;
  const aim = (p, t) => { const d = t.clone().sub(p); return { pos: p, yaw: Math.atan2(-d.x, -d.z), pitch: Math.atan2(d.y, Math.hypot(d.x, d.z)) }; };
  const poseRoom = i => { const r = rooms[i], s = r.stand || {}; return { pos: V(s.p?.[0] ?? 0, EYE, r.zc + (s.p?.[1] ?? r.len / 2 - 1)), yaw: s.yaw ?? 0, pitch: s.pitch ?? -.03 }; };
  Object.assign(me, poseRoom(0));
  // Straight in front of a picture, as near as it takes to fill the free part of the screen; other things from where the room's builder stood
  function poseExhibit(e, close) {
    const [w, h] = e.size.map(x => x + .16), pw = close ? panelW() : 0, low = close && innerWidth < 860 ? .5 : 1, over = close ? low === 1 ? [66, $('foot').offsetHeight || 150] : [60, panel.offsetHeight] : null, room = over ? 1 - (over[0] + over[1]) / innerHeight : low, vf = Math.tan(camera.fov * Math.PI / 360), hf = vf * camera.aspect * (pw ? 1 - pw / innerWidth : 1);
    if (e.view && !((e.then || e.board) && close)) {
      const p = e.view.from.clone(), t = e.view.to.clone(), back = p.clone().sub(t), wide = e.room.anchors[e.id].hit?.[0] || w, want = clamp(wide * .62 / hf, 0, back.length() * 1.5); // tall screens need more distance
      if (want > back.length()) { const far = t.clone().addScaledVector(back.normalize(), want); if (world.free(far.x, far.z, .2)) p.set(far.x, Math.min(far.y, 2), far.z); } if (low < 1) t.y -= p.distanceTo(t) * vf * .42; return aim(p, t);
    }
    let d = clamp(Math.max(h / 2 / (vf * room) * (over ? 1.02 : 1.16), w / 2 / hf * (low < 1 ? 1.02 : 1.12)), .8, 4.5), p; const at = () => { const q = e.p.clone().addScaledVector(e.n, d); q.y = clamp(e.p.y, 1.25, close ? 2.15 : 1.75); return q; }; // an opened picture is looked at level, so that its sides stay upright
    const high = close && e.then && e.p.y - h / 2 > 1.15, r = e.room, clear = p => high ? Math.abs(p.x) < r.half - .2 && p.z < r.z0 - .2 && p.z > r.z1 + .2 : world.free(p.x, p.z, .1); // a picture that hangs above the furniture is looked at across it
    for (p = at(); d > .9 && !clear(p); p = at()) d -= .1; const t = e.p.clone(); if (over) { const up = d * vf * (over[1] - over[0]) / innerHeight; t.y -= up; p.y -= up; } return aim(p, t);
  }
  function fly(to, slow = 1) {
    const from = { pos: me.pos.clone(), yaw: me.yaw, pitch: me.pitch }, a = roomAt(from.pos.z), b = roomAt(to.pos.z), pts = [[from.pos.x, from.pos.z]], s = Math.sign(b - a), go = (x, z) => { pts.push(...world.path(...pts.at(-1), x, z), [x, z]); };
    for (let i = a; i !== b; i += s) if (!rooms[i + s].ready) return cut(b, to);
    if (Math.abs(b - a) > 1) return cut(b, to); // no marching through room after room
    if (s) { const z = s > 0 ? rooms[a].z1 : rooms[a].z0; go(0, z + s * .7); go(0, z - s * (.7 + WALL)); } go(to.pos.x, to.pos.z);
    const list = pts.map(([x, z]) => V(x, 0, z)).filter((p, i, l) => !i || p.distanceTo(l[i - 1]) > .02), curve = list.length > 2 ? new THREE.CatmullRomCurve3(list, false, 'centripetal') : new THREE.LineCurve3(list[0], list[1] || list[0].clone().setY(1e-4)), len = curve.getLength();
    flight = { from, to, curve, t: 0, dur: calm ? .01 : clamp(1.1 + len * .42, 1.5, 9) * slow, far: s !== 0, len }; stride = 0; push = 0;
  }
  // Too far to walk, or the room is still on its way: close the eyes for a moment
  function cut(i, to = poseRoom(i)) { flight = null; jump = { i, to, t: 0, waited: 0 }; $('stuck').hidden = true; world.load(rooms[i]); }
  // Nobody is left in the dark: after 20 seconds the load is tried once more, then the visitor is told and may choose
  function patience(r, real) {
    jump.waited += real; if (!jump.again && (jump.waited > 20 || r.failed)) { jump.again = true; jump.waited = 0; world.retry(r); return; }
    if (jump.again && $('stuck').hidden && (r.failed || jump.waited > 20 && world.stalled(r) || jump.waited > 45)) { touringPause(); hush(); $('state2').hidden = true; $('stuck').hidden = false; $('retry').focus({ preventScroll: true }); }
  }
  $('retry').onclick = () => { const i = jump?.i ?? roomIx; $('stuck').hidden = true; if (!jump) return; if (rooms[i].built && !rooms[i].ready) { location.hash = rooms[i].id; location.reload(); } else { jump.waited = 0; world.retry(rooms[i]); } };
  $('stay').onclick = () => { $('stuck').hidden = $('state2').hidden = true; jump = null; arrive(roomAt(me.pos.z)); };
  function advance(dt, real) {
    walking += (0 - walking) * Math.min(1, dt * 5);
    if (jump) {
      rooms[jump.i].wanted = true; // on the way there: it must not doze off
      jump.t += dt; film.fade.value = Math.min(1, film.fade.value + dt / (calm ? .05 : .45)); if (film.fade.value < 1) return; const r = rooms[jump.i]; if (!r.ready || r.asleep) { r.wanted = true; $('state2').hidden = jump.t < 1.2 || !$('stuck').hidden; patience(r, real); return; }
      $('state2').hidden = $('stuck').hidden = true; me.pos.copy(jump.to.pos); me.yaw = jump.to.yaw; me.pitch = jump.to.pitch; jump = null; film.reset(); return;
    }
    film.fade.value = Math.max(0, film.fade.value - dt / .8);
    if (flight) {
      const f = flight; f.t = Math.min(1, f.t + dt / f.dur); const k = f.far ? smooth(f.t) * .5 + ease(f.t) * .5 : ease(f.t), p = f.curve.getPointAt(k); me.pos.set(p.x, lerp(f.from.pos.y, f.to.pos.y, smooth(f.t)), p.z);
      if (f.far) { const d = f.curve.getPointAt(Math.min(1, k + .7 / f.len)).sub(p); if (d.lengthSq() < .02) d.copy(f.curve.getTangentAt(.999)); const y = Math.atan2(-d.x, -d.z), i = smooth(f.t / .3), o = smooth((f.t - .55) / .45); me.yaw = turn(turn(f.from.yaw, y, i), f.to.yaw, o); me.pitch = lerp(f.from.pitch * (1 - i), f.to.pitch, o); }
      else { me.yaw = turn(f.from.yaw, f.to.yaw, k); me.pitch = lerp(f.from.pitch, f.to.pitch, k); }
      const gone = k * f.len; if (f.len > 1.2) { walking = Math.min(1, walking + dt * 8); if (gone - stride > .72) { stride = gone; sound.step(); } } if (f.t >= 1) flight = null; return;
    }
    const go = (keys.w || keys.arrowup ? 1 : 0) - (keys.s || keys.arrowdown ? 1 : 0), side = (keys.d ? 1 : 0) - (keys.a ? 1 : 0), spin = (keys.arrowleft ? 1 : 0) - (keys.arrowright ? 1 : 0); me.yaw += spin * dt * 1.5;
    if (go || side) { const v = 1.9 * dt / Math.hypot(go, side), sx = -Math.sin(me.yaw) * go + Math.cos(me.yaw) * side, sz = -Math.cos(me.yaw) * go - Math.sin(me.yaw) * side; walk(me.pos.x + sx * v, me.pos.z + sz * v); me.pos.y += (EYE - me.pos.y) * Math.min(1, dt * 5); walking = Math.min(1, walking + dt * 10); stride += v; if (stride > .72) { stride = 0; sound.step(); } }
    else if (touring && !calm && lastShot && push < .22) { const v = dt * .016; push += v; me.pos.x -= Math.sin(me.yaw) * v; me.pos.z -= Math.cos(me.yaw) * v; } // the tour never stands quite still
  }
  function walk(x, z) { if (!world.free(me.pos.x, me.pos.z)) { const c = V(0, 0, rooms[roomAt(me.pos.z)].zc); if (Math.hypot(x - c.x, z - c.z) < Math.hypot(me.pos.x - c.x, me.pos.z - c.z) || world.free(x, z)) { me.pos.x = x; me.pos.z = z; } return; } for (const [a, b] of [[x, z], [me.pos.x, z], [x, me.pos.z]]) if (world.free(a, b)) { me.pos.x = a; me.pos.z = b; return; } }

  /* ----- room title: stays until the visitor's view moves; the header brings it back ----- */
  let shown = null; const card = $('title'), about = $('about');
  function title(i) { const r = rooms[i]; $('t-year').textContent = r.year; $('t-name').textContent = r.title; $('t-text').textContent = r.wall.text || ''; card.classList.add('on'); shown = { t: 0, still: 0 }; aside(false);
    $('a-year').textContent = r.year; $('a-name').textContent = r.title; $('a-text').textContent = r.wall.text || ''; }
  const hush = () => { shown = null; card.classList.remove('on'); };
  function aside(on) { about.hidden = !on; $('where').setAttribute('aria-expanded', String(on)); }
  // Someone who walks in is still moving: give them time to read, and note where they come to rest. From there on, any real movement clears the view.
  function reading(real) {
    if (!shown || jump) return; const s = shown, a = s.at; s.t += real;
    if (!a) { const p = me.pos, q = s.last; s.still = !flight && q && Math.hypot(p.x - q.x, p.z - q.z) < .004 && Math.abs(me.yaw - q.yaw) + Math.abs(me.pitch - q.pitch) < .002 ? s.still + real : 0; s.last = { x: p.x, z: p.z, yaw: me.yaw, pitch: me.pitch }; if (s.still > .25) s.at = s.last; else if (s.t > 14) hush(); return; }
    if (Math.hypot(me.pos.x - a.x, me.pos.z - a.z) > .22 || Math.abs(me.yaw - a.yaw) > .06 || Math.abs(me.pitch - a.pitch) > .06) hush();
  }
  $('where').onclick = () => aside(about.hidden);
  addEventListener('pointerdown', ev => { if (!about.hidden && !ev.target.closest('#about,#where')) aside(false); }, { capture: true });
  function arrive(i) { roomIx = i; sound.bed(rooms[i].ambience); sound.music(rooms[i].id, rooms[i + 1]?.id); title(i); marks(); }

  /* ----- labels ----- */
  const panel = $('panel'), dial = $('dial');
  function open(e, { quiet } = {}) {
    if (e.room !== rooms[roomIx]) { roomIx = rooms.indexOf(e.room); sound.bed(e.room.ambience); } openEx = e; held = quiet !== true; hush(); aside(false); $('p-title').textContent = e.title; $('p-date').textContent = e.date || ''; $('p-text').replaceChildren(...e.text.map(t => el('p', { textContent: t }))); $('p-credit').replaceChildren(...[e.then, e.now].filter(k => k && photos[k]).map(credit));
    $('morph').hidden = !e.mix; if (e.mix) { e.touch = 0; e.clock = 0; e.mix.value = 0; dial.value = 0; const y = k => photos[k].date; $('m-then').textContent = y(e.then); $('m-now').textContent = y(e.now); }
    const parts = e.room.exhibits.filter(q => q.part === (e.part || e.id)), at = parts.indexOf(e), step = (text, q) => el('button', { className: 'solid', textContent: text, onclick: () => open(q) });
    $('p-act').replaceChildren(...(parts.length ? e.part ? [step(at < parts.length - 1 ? 'Next placard' : 'Back to the first', parts[(at + 1) % parts.length])] : [step('Read the first placard', parts[0])] : []), ...(e.action ? [el('button', { className: 'solid', textContent: e.action[0], onclick: () => e.action[1](e, sound) })] : [])); $('write').hidden = !e.board; if (e.board) $('name').value = e.typed || ''; panel.hidden = false; panel.scrollTop = 0; body.add('open'); shiftGoal = panelW() / 2; if (!quiet) { touringPause(); panel.focus({ preventScroll: true }); } fly(poseExhibit(e, true)); marks();
  }
  function close(back = true) { if (!openEx) return; openEx = null; panel.hidden = true; body.remove('open'); shiftGoal = 0; if (back) fly(poseRoom(roomIx)); marks(); }
  new ResizeObserver(() => document.documentElement.style.setProperty('--more', (innerWidth < 860 ? 0 : Math.max(0, $('chips').offsetHeight - 48)) + 'px')).observe($('chips')); // room for a second row of buttons
  $('p-close').onclick = () => { close(); };
  dial.oninput = () => { if (openEx?.mix) { openEx.mix.value = +dial.value; openEx.touch = 1; } };

  /* ----- rooms, tour ----- */
  const nav = $('rooms'), tabs = rooms.map((r, i) => { const b = el('button', { onclick: () => goRoom(i) }, el('i'), el('b', { textContent: r.year }), el('span', { textContent: r.short })); b.firstChild.style.background = r.swatch; nav.append(b); return b; });
  function marks() {
    tabs.forEach((b, i) => { b.setAttribute('aria-current', i === roomIx ? 'true' : 'false'); if (i === roomIx && nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: b.offsetLeft - nav.clientWidth / 2 + b.offsetWidth / 2, behavior: calm ? 'auto' : 'smooth' }); });
    $('chips').replaceChildren(...rooms[roomIx].exhibits.filter(e => !e.part).map(e => { const b = el('button', { textContent: e.short || e.title, onclick: () => open(e) }); b.setAttribute('aria-pressed', String(openEx === e || openEx?.part === e.id)); return b; })); $('prev').disabled = roomIx === 0; $('next').disabled = roomIx === rooms.length - 1; $('w-name').textContent = rooms[roomIx].title; document.title = rooms[roomIx].page || rooms[roomIx].title;
  }
  function goRoom(i, slow) { i = clamp(i, 0, rooms.length - 1); const was = touring; close(false); held = false; lastShot = null; voice.pause(); sound.duck(false); arrive(i); fly(poseRoom(i), slow); loaded = -1; caption(''); if (was) narrateSoon(i); }
  $('prev').onclick = () => goRoom(roomIx - 1); $('next').onclick = () => goRoom(roomIx + 1);
  let loaded = -1, line = -1, wait = 0; const caption = t => { $('caption').textContent = t; $('caption').hidden = !t; };
  function narrate(i) { if (loaded !== i) { voice.src = `assets/audio/${rooms[i].id}.mp3`; loaded = i; line = -1; } voice.play().catch(() => { touring = false; playing(); }); }
  // In the tour the music covers the walk; the narrator begins over its tail. Without music there is nothing to wait for.
  let due = -1, dueT = 0;
  function narrateSoon(i) { due = i; dueT = 0; }
  function prompt(real) { if (due < 0) return; dueT += real; if (!touring) due = -1; else if (jump) return; else if (dueT > .3 && !sound.tuned() || dueT > 5.5 && (!flight || flight.t > .75) || dueT > 14) { const i = due; due = -1; narrate(i); } }
  function playing() { $('play').textContent = touring ? 'Pause tour' : 'Play tour'; $('play').setAttribute('aria-pressed', String(touring)); }
  function touringPause() { if (touring) { touring = false; voice.pause(); playing(); } }
  $('play').onclick = () => { sound.wake(); touring = !touring; if (touring) { held = false; if (openEx) close(false); due = -1; narrate(roomIx); if (voice.currentTime < .2) fly(poseRoom(roomIx)); else line = -1; } else voice.pause(); playing(); };
  voice.ontimeupdate = () => { const c = cues[rooms[loaded]?.id]; if (!c || !touring) return; let k = -1; c.lines.forEach((l, i) => { if (voice.currentTime + .15 >= l[0]) k = i; }); if (k >= 0 && k !== line) { line = k; caption(c.lines[k][1]); if (!held) shot(rooms[loaded], k); } };
  voice.onended = () => { if (!touring) return; caption(''); if (loaded < rooms.length - 1) wait = 1.2; else { touring = false; playing(); const e = rooms.at(-1).exhibits.find(e => e.board); if (e) open(e); } };
  function shot(r, k) { const id = r.shots?.[k]; if (id === undefined) return; if (id === null) { if (lastShot) fly(poseRoom(roomIx), 1.5); lastShot = null; return; } const [name, side] = id.split(':'), e = r.exhibits.find(e => e.id === name); /* 'voorhees:now' keeps a then/now pair on the side the narrator speaks of */ if (e) { if (e.mix) { e.hold = side ? +(side === 'now') : null; if (lastShot !== e) { e.mix.value = e.hold ?? 0; e.clock = 0; } } if (lastShot === e) return; lastShot = e; fly(poseExhibit(e), 1.6); } }

  /* ----- controls step back when nobody touches them ----- */
  let still = 0, asleepTap = false;
  function stir() { still = 0; body.remove('idle'); }
  for (const k of ['pointermove', 'keydown', 'focusin', 'wheel']) addEventListener(k, stir, { passive: true, capture: true });
  addEventListener('pointerdown', ev => { asleepTap = body.contains('idle') && ev.pointerType !== 'mouse' && ev.clientY > innerHeight - $('foot').offsetHeight; stir(); }, { capture: true }); // the first tap where hidden buttons are only brings them back
  function rest(dt) { still += dt; const f = document.activeElement, busy = body.contains('lobby') || body.contains('open') || !about.hidden || $('catalogue').open || f?.closest?.('header,footer') && f.matches(':focus-visible'); body.toggle('idle', !busy && still > 4.5); }

  /* ----- pointer ----- */
  const ray = new THREE.Raycaster(), pt = new THREE.Vector2(), view = $('view'); let hover = null, chalk = null;
  const cast = ev => { const b = view.getBoundingClientRect(); pt.set((ev.clientX - b.left) / b.width * 2 - 1, 1 - (ev.clientY - b.top) / b.height * 2); ray.setFromCamera(pt, camera); return ray; };
  const found = ev => cast(ev).intersectObjects(world.pick.filter(o => { const r = o.userData.exhibit.room; return r.ready && r.group.visible && Math.abs(rooms.indexOf(r) - roomAt(me.pos.z)) < 1; })).reduce((a, h) => !a || h.object.userData.exhibit.part && !a.object.userData.exhibit.part ? h : a, null); // a placard before the table it stands on
  const hitBoard = ev => openEx?.board ? cast(ev).intersectObject(openEx.object.userData.face)[0]?.uv : null;
  view.onpointerdown = ev => { view.setPointerCapture(ev.pointerId); const uv = hitBoard(ev); if (uv) { chalk = uv; return; } drag = { x: ev.clientX, y: ev.clientY, sx: ev.clientX, sy: ev.clientY, moved: false }; };
  view.onpointermove = ev => {
    if (chalk) { const uv = hitBoard(ev); if (uv) { openEx.object.userData.stroke(chalk, uv); chalk = uv; } return; }
    if (drag) { const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y; if (Math.hypot(ev.clientX - drag.sx, ev.clientY - drag.sy) > 7) drag.moved = true; if (drag.moved) { flight = null; held = true; me.yaw += dx * .0032; me.pitch = clamp(me.pitch + dy * .0032, -1.1, 1.1); } drag.x = ev.clientX; drag.y = ev.clientY; return; }
    if (ev.pointerType === 'mouse') { const h = found(ev)?.object.userData.exhibit; hover = h && !body.contains('lobby') ? h : null; view.style.cursor = hitBoard(ev) ? 'crosshair' : hover ? 'pointer' : 'grab'; const tip = $('tip'); tip.hidden = !hover || hover === openEx; if (hover) { tip.textContent = hover.title; tip.style.transform = `translate(${clamp(ev.clientX + 16, 8, innerWidth - 250)}px,${ev.clientY + 18}px)`; } }
  };
  view.onpointerup = view.onpointercancel = ev => {
    if (chalk) { chalk = null; return; } const d = drag; drag = null; if (!d || d.moved || asleepTap || jump || ev.type === 'pointercancel' || body.contains('lobby')) return;
    const h = found(ev); if (h) { const e = h.object.userData.exhibit; if (e === openEx) return void e.action?.[1](e, sound); return open(e); }
    const o = ray.ray, t = -o.origin.y / o.direction.y; if (t > 0 && t < 14) { const p = o.at(t, V()); if (world.free(p.x, p.z)) { if (openEx) close(false); held = true; fly({ pos: V(p.x, EYE, p.z), yaw: me.yaw, pitch: 0 }); } }
  };
  view.onpointerleave = () => { $('tip').hidden = true; };
  view.addEventListener('wheel', ev => { ev.preventDefault(); if (body.contains('lobby') || flight || jump) return; held = true; if (openEx) close(false); const v = -clamp(ev.deltaY, -90, 90) * .008; walk(me.pos.x - Math.sin(me.yaw) * v, me.pos.z - Math.cos(me.yaw) * v); }, { passive: false });
  addEventListener('keydown', ev => { if (/INPUT|TEXTAREA/.test(ev.target.tagName) || $('catalogue').open || ev.metaKey || ev.ctrlKey || body.contains('lobby')) return; const k = ev.key.toLowerCase(); if (k === 'escape') { if (!about.hidden) { aside(false); return $('where').focus(); } return close(); } if (/^(w|a|s|d|arrow\w+)$/.test(k)) { if (openEx) close(false); flight = null; held = true; keys[k] = 1; ev.preventDefault(); } });
  addEventListener('keyup', ev => { delete keys[ev.key.toLowerCase()]; }); addEventListener('blur', () => { for (const k in keys) delete keys[k]; });
  $('write').onsubmit = ev => { ev.preventDefault(); const t = $('name').value.trim(); if (t && openEx) { openEx.typed = t; openEx.object.userData.write(t); } }; $('erase').onclick = () => { if (openEx) { $('name').value = openEx.typed = ''; openEx.object.userData.erase(); } };

  /* ----- entry ----- */
  const enter = tour => { sound.wake(); body.remove('lobby'); $('lobby').hidden = true; for (const n of document.querySelectorAll('[inert]')) n.inert = false; touring = tour; playing(); arrive(0); fly(poseRoom(0), 1.4); if (tour) { voice.src = `assets/audio/${rooms[0].id}.mp3`; voice.play().catch(() => { }); voice.pause(); narrateSoon(0); } }; // phones let the narrator speak later only if he was started by this very tap
  $('start').onclick = () => enter(true); $('alone').onclick = () => enter(false);

  /* ----- frame loop ----- */
  const timer = new THREE.Timer(), air = atmosphere(rooms, { small, calm }); let sway = 0, exposure = 0, dark = 0;
  function frame() {
    timer.update(); const raw = timer.getDelta(), dt = Math.min(.08, raw), real = Math.min(1, raw), t = timer.getElapsed(); watch(raw * 1000); advance(dt, real); rest(real); for (const r of rooms) if (r.ready && !r.furnished) air.furnish(r);
    if (wait > 0 && (wait -= real) <= 0 && touring) goRoom(roomIx + 1, 1.15); prompt(real);
    reading(real);
    if (jump && film.fade.value >= 1 && !rooms[jump.i].ready) { if (dark++) return; } else dark = 0; // nothing to see: all strength goes into fetching the room
    const here = roomAt(me.pos.z), r = rooms[here]; if (!flight && !jump && !openEx && !body.contains('lobby') && here !== roomIx && !touring) arrive(here);
    for (const e of world.pictures) { e.clock = (e.clock ?? 5 * (e.p.x > 0)) + dt; const c = e.clock % 20, auto = smooth((c - 5) / 3.2) - smooth((c - 15.5) / 3.2); if (openEx === e) { if (!e.touch) { e.mix.value = auto; dial.value = auto; } } else if (e.hold != null && lastShot === e) e.mix.value += clamp(e.hold - e.mix.value, -dt / 2.5, dt / 2.5); else e.mix.value = calm ? 0 : auto; }
    shift += (shiftGoal - shift) * Math.min(1, dt * 5); if (Math.abs(shift) > .5) camera.setViewOffset(innerWidth, innerHeight, shift, 0, innerWidth, innerHeight); else if (camera.view?.enabled) camera.clearViewOffset();
    // A visitor breathes and shifts weight; walking adds the slightest rise and fall
    camera.position.copy(me.pos); let yaw = me.yaw, pitch = me.pitch; if (!calm) { sway += dt; const step = Math.sin(sway * Math.PI * 2 * 1.75) * walking; camera.position.y += Math.sin(sway * 1.45) * .0022 + step * .0055; camera.position.x += drift(sway * .23, 3) * .004; yaw += drift(sway * .19, 11) * .0024 + (body.contains('lobby') ? Math.sin(t * .11) * .045 : 0); pitch += drift(sway * .27, 23) * .0016; }
    camera.rotation.set(pitch, yaw, 0, 'YXZ'); camera.updateMatrixWorld();
    exposure = exposure ? exposure + (r.exposure - exposure) * (1 - Math.exp(-dt * 1.3)) : r.exposure; renderer.info.reset(); world.update(t, dt, calm, here, sound.beat(r.ambience), openEx || (touring ? lastShot : null)); world.cull(camera, here); air.update(t, dt, here, camera, renderer.domElement.height);
    const q = LEVELS[level]; world.reflect(camera, r, !!q.mirror); film.render(scene, camera, { exposure, dt, time: t, air: q.air && !small ? air.air : null, calm });
  }
  /* ----- open the doors as soon as the first two rooms are there; the rest follow while the visitor looks round ----- */
  const wanted = Math.max(0, rooms.findIndex(r => '#' + r.id === location.hash)), first = [rooms[0], ...world.start(wanted)].filter((r, i, l) => l.indexOf(r) === i).slice(0, 2), bar = $('bar');
  const tick = setInterval(() => { const f = world.progress; bar.style.width = f * 100 + '%'; $('state').textContent = f < .97 ? `Lighting the rooms: ${Math.round(f * 100)}%` : 'Opening the doors'; }, 120);
  Object.assign(me, poseRoom(0)); await Promise.all(first.map(world.load)); clearInterval(tick); if (!rooms[0].ready) throw Error('first room did not load');
  timer.update(); frame(); $('state').textContent = ''; $('load').hidden = true; $('start').disabled = $('alone').disabled = false; body.add('ready'); renderer.setAnimationLoop(frame); world.rest(() => roomIx, () => jump && !rooms[jump.i].ready && !rooms[jump.i].failed);
  if (wanted > 0) { enter(false); goRoom(wanted); }
  window.museum = { // handy for testing
    rooms, me, goRoom, open, close, fly, renderer, camera, film: film.film, frame, world, ready: id => world.load(rooms.find(r => r.id === id)), quality(n) { level = n; locked = true; fit(); },
    settle() { shift = shiftGoal; if (jump && rooms[jump.i].ready && !rooms[jump.i].asleep) film.fade.value = 1; if (flight) flight.t = 1; frame(); film.fade.value = 0; if (flight) flight.t = 1; frame(); exposure = 0; film.reset(); air.settle(roomAt(me.pos.z)); frame(); frame(); },
  };
}
