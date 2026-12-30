// Everything heard except the narrator: the air of each room, the music on the way in, footsteps, the bell.
let AC, master, muted = false, wanted = null, quiet = false;
const beds = new Map(), playing = new Map(), LOUD = .3, DUCK = .11, CROSS = 1.5;

export function wake() {
  if (AC) return void AC.resume();
  try {
    AC = new (window.AudioContext || window.webkitAudioContext)(); master = AC.createGain(); master.gain.value = muted ? 0 : 1; master.connect(AC.destination);
    if (wanted) bed(wanted);
  } catch { AC = null; }
}
export function mute(on) { muted = on; if (master) master.gain.setTargetAtTime(on ? 0 : 1, AC.currentTime, .05); }

// The loops are exactly 32 seconds; the mp3 coder may add a little silence in front, which is skipped
const LOOP = 32, SKIP = 2257 / 32000;
const fetchBed = name => fetch(`assets/audio/ambience/${name}.mp3`).then(r => r.ok ? r.arrayBuffer() : null).then(a => a && AC.decodeAudioData(a)).catch(() => null);

export async function bed(name) {
  wanted = name; if (!AC) return;
  for (const [k, p] of playing) if (k !== name) { p.gain.gain.setTargetAtTime(0, AC.currentTime, CROSS / 3); p.src.stop(AC.currentTime + CROSS * 2); playing.delete(k); }
  if (!name || playing.has(name)) return;
  if (!beds.has(name)) { beds.set(name, fetchBed(name)); if (beds.size > 4) beds.delete(beds.keys().next().value); } // decoded sound is large: keep a few
  const b = await beds.get(name); if (!b || wanted !== name || playing.has(name)) return;
  const src = AC.createBufferSource(), gain = AC.createGain(); src.buffer = b; src.loop = true; gain.gain.value = 0; src.connect(gain).connect(master); const from = b.duration > LOOP + .01 ? SKIP : 0; src.loopStart = from; src.loopEnd = from + Math.min(LOOP, b.duration); src.start(0, from);
  gain.gain.setTargetAtTime(quiet ? DUCK : LOUD, AC.currentTime, CROSS / 3); playing.set(name, { src, gain, t0: AC.currentTime });
}
/** Seconds into the loop of this room, so that a clock can swing with its ticking. */
export const beat = name => { const p = playing.get(name); return p && AC.state === 'running' ? AC.currentTime - p.t0 : null; };
export function duck(on) { if (on === quiet) return; quiet = on; if (on) bow(); for (const p of playing.values()) p.gain.gain.setTargetAtTime(on ? DUCK : LOUD, AC.currentTime, on ? .25 : .9); }

function tone(freq, vol, len, to) {
  const t = AC.currentTime, o = AC.createOscillator(), g = AC.createGain(); o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + len * .7);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(g).connect(master); o.start(t); o.stop(t + len);
}
/* ----- music for walking into a room: once, gently, and never twice within a minute ----- */
const TUNE = .06, AGAIN = 60, tunes = new Map(), last = new Map(); let tune = null; // TUNE: loudness (rms) every recording is brought to, whatever its age
function fetchTune(id) {
  if (!tunes.has(id)) { tunes.set(id, fetch(`assets/audio/music/${id}.mp3`).then(r => r.ok ? r.arrayBuffer() : null).then(a => a && AC.decodeAudioData(a)).catch(() => null)); if (tunes.size > 4) tunes.delete(tunes.keys().next().value); }
  return tunes.get(id);
}
function loudness(b) { const d = b.getChannelData(0); let s = 0, n = 0; for (let i = 0; i < d.length; i += 7) { s += d[i] * d[i]; n++; } return Math.sqrt(s / n) || 1; }
/** Plays the music of a room; `next` is fetched ahead, so that it can start with the first step. */
export async function music(id, next) {
  if (!AC || performance.now() / 1000 - (last.get(id) ?? -1e9) < AGAIN) return;
  const me = { id, t0: performance.now() / 1000 }; fade(tune, .5); tune = me; const b = await fetchTune(id); if (next) fetchTune(next);
  if (tune !== me) return; if (!b || performance.now() / 1000 - me.t0 > 4) { tune = null; return; } // no such file, or too late to be of use
  const t = AC.currentTime, src = AC.createBufferSource(), gain = me.gain = AC.createGain(), end = t + b.duration; me.src = src; me.level = Math.min(1.5, TUNE / loudness(b)); last.set(id, performance.now() / 1000);
  const tail = AC.createGain(); tail.gain.setValueAtTime(1, Math.max(t, end - .8)); tail.gain.linearRampToValueAtTime(0, end); // old recordings are cut out of longer ones
  src.buffer = b; gain.gain.value = 0; gain.gain.setTargetAtTime(me.level, t, .06); src.connect(gain).connect(tail).connect(master); src.onended = () => { if (tune === me) tune = null; }; src.start(); if (quiet) bow();
}
/** Is there music, or music on its way? */
export const tuned = () => !!tune;
function fade(m, k) { if (m?.src) { m.gain.gain.setTargetAtTime(0, AC.currentTime, k); m.src.stop(AC.currentTime + k * 6); } }
function bow() { const m = tune; if (!m?.src) return; const t = AC.currentTime; m.gain.gain.setTargetAtTime(m.level * .3, t, .35); m.gain.gain.setTargetAtTime(0, t + 3.5, 1.1); m.src.stop(t + 10); } // under the narrator's first words, then gone

export function ring() { wake(); bow(); if (AC) [[1, .3, 3.2], [2.02, .2, 2.2], [2.76, .16, 1.6], [4.1, .09, .9], [5.43, .06, .6]].forEach(([k, v, len]) => tone(940 * k, v * .35, len)); }
export function step() { if (AC && !muted) tone(105 + Math.random() * 30, .045, .1, 48); }
