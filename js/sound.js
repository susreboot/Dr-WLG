// Everything heard except the narrator: the air of each room, footsteps, the bell.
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
export function duck(on) { if (on === quiet) return; quiet = on; for (const p of playing.values()) p.gain.gain.setTargetAtTime(on ? DUCK : LOUD, AC.currentTime, on ? .25 : .9); }

function tone(freq, vol, len, to) {
  const t = AC.currentTime, o = AC.createOscillator(), g = AC.createGain(); o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + len * .7);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(g).connect(master); o.start(t); o.stop(t + len);
}
export function ring() { wake(); if (AC) [[1, .3, 3.2], [2.02, .2, 2.2], [2.76, .16, 1.6], [4.1, .09, .9], [5.43, .06, .6]].forEach(([k, v, len]) => tone(940 * k, v * .35, len)); }
export function step() { if (AC && !muted) tone(105 + Math.random() * 30, .045, .1, 48); }
