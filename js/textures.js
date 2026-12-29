// Every surface in the building is painted here, on canvases, so nothing has to be downloaded.
import * as THREE from 'three';

export function rng(seed) { return () => ((seed = Math.imul(seed ^ seed >>> 15, 1 | seed) + 0x6D2B79F5 | 0, seed ^ seed >>> 14) >>> 0) / 4294967296; }

export function canvas(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h); return c;
}
export function tex(c, { repeat, srgb = true, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
function speckle(g, w, h, n, r, dark, light) {
  for (let i = 0; i < n; i++) {
    g.fillStyle = r() < .5 ? dark : light;
    const s = 1 + r() * 2; g.fillRect(r() * w, r() * h, s, s);
  }
}
function grain(g, x, y, w, h, base, r, vertical) {
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  g.fillStyle = `hsl(${base[0] + r() * 5 - 2} ${base[1] + r() * 8 - 4}% ${base[2] + r() * 9 - 4.5}%)`; g.fillRect(x, y, w, h);
  const n = vertical ? w : h;
  for (let i = 0; i < n; i += 1.3) {
    g.strokeStyle = `hsla(${base[0] - 4} 45% ${r() < .6 ? 14 : 62}% / ${.04 + r() * .13})`; g.lineWidth = .5 + r() * 1.3;
    g.beginPath(); const k = r() * 4 - 2, f = r() * 3;
    if (vertical) { g.moveTo(x + i, y); g.bezierCurveTo(x + i + k, y + h * .3, x + i - k, y + h * .7, x + i + f, y + h); }
    else { g.moveTo(x, y + i); g.bezierCurveTo(x + w * .3, y + i + k, x + w * .7, y + i - k, x + w, y + i + f); }
    g.stroke();
  }
  g.restore();
}
const woods = {};
export function woodTex(kind = 'oak') {
  const tone = { oak: [29, 42, 40], walnut: [22, 36, 20], pine: [34, 48, 56], school: [24, 55, 30] }[kind];
  return woods[kind] ||= tex(canvas(512, 512, (g, w, h) => grain(g, 0, 0, w, h, tone, rng(11), false)), { repeat: [1, 1] });
}
export function clapboardTex(color = '#e9e6dc') {
  const r = rng(5);
  return tex(canvas(256, 256, (g, w, h) => {
    g.fillStyle = color; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) {
      g.fillStyle = `rgba(0,0,0,${.02 + r() * .05})`; g.fillRect(0, y, w, 16);
      const q = g.createLinearGradient(0, y + 11, 0, y + 16); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(20,16,12,.5)');
      g.fillStyle = q; g.fillRect(0, y + 11, w, 5);
    }
  }), { repeat: [1, 1] });
}
export function shingleTex(color = '#4a4440') {
  const r = rng(9);
  return tex(canvas(256, 256, (g, w, h) => {
    g.fillStyle = color; g.fillRect(0, 0, w, h);
    for (let y = 0, k = 0; y < h; y += 16, k++) for (let x = (k % 2) * -9; x < w; x += 18) {
      g.fillStyle = `rgba(${r() < .5 ? '0,0,0' : '255,240,220'},${r() * .16})`; g.fillRect(x, y, 17, 15);
      g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(x, y + 14, 18, 2); g.fillRect(x, y, 1, 16);
    }
  }), { repeat: [2, 2] });
}
export function quiltTex() {
  const r = rng(21), cloth = ['#7c2f2b', '#2f4d6b', '#c9a45c', '#e6dcc6', '#54694d', '#8d5a6a', '#b9c3c4'];
  return tex(canvas(768, 1024, (g, w, h) => {
    const s = 128;
    for (let y = 0; y < h; y += s) for (let x = 0; x < w; x += s) {
      const a = cloth[r() * 7 | 0], b = cloth[r() * 7 | 0], m = s / 2;
      g.fillStyle = '#eee5d2'; g.fillRect(x, y, s, s);
      for (const [cx, cy, c, d] of [[0, 0, a, 1], [m, 0, b, 0], [0, m, b, 0], [m, m, a, 1]]) {
        g.fillStyle = c; g.beginPath(); g.moveTo(x + cx, y + cy);
        if (d) { g.lineTo(x + cx + m, y + cy); g.lineTo(x + cx, y + cy + m); } else { g.lineTo(x + cx + m, y + cy); g.lineTo(x + cx + m, y + cy + m); }
        g.fill();
      }
      g.strokeStyle = 'rgba(40,25,15,.35)'; g.lineWidth = 2; g.strokeRect(x, y, s, s);
      g.setLineDash([5, 4]); g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = 1; g.strokeRect(x + 8, y + 8, s - 16, s - 16); g.setLineDash([]);
    }
    speckle(g, w, h, 30000, r, 'rgba(0,0,0,.07)', 'rgba(255,255,255,.07)');
  }));
}
export function boardBase(g, w, h, seed = 4) {
  const r = rng(seed); g.fillStyle = '#1d2624'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) {
    g.strokeStyle = `rgba(225,232,226,${r() * .03})`; g.lineWidth = 20 + r() * 60; g.lineCap = 'round';
    g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.quadraticCurveTo(x + r() * 300, y - 80 + r() * 160, x + 250 + r() * 300, y); g.stroke();
  }
  speckle(g, w, h, 5000, r, 'rgba(0,0,0,.12)', 'rgba(255,255,255,.035)');
}
// Soft round falloff, used for contact shadows and lamp glow
export function glowTex() {
  return tex(canvas(256, 256, (g) => {
    const q = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.35, 'rgba(255,255,255,.45)'); q.addColorStop(.7, 'rgba(255,255,255,.1)'); q.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = q; g.fillRect(0, 0, 256, 256);
  }));
}
export function wrap(g, text, x, y, max, lh) {
  let line = '';
  for (const word of text.split(' ')) {
    if (g.measureText(line + word).width > max && line) { g.fillText(line.trim(), x, y); y += lh; line = ''; }
    line += word + ' ';
  }
  g.fillText(line.trim(), x, y); return y + lh;
}

// What lies outside the windows, painted soft, as the eye sees it when it is looking at the room
const views = {};
export function viewTex(kind, aspect) {
  return views[kind] ||= tex(canvas(300, Math.round(300 / aspect), (g, w, h) => {
    g.scale(w / 1536, w / 1536); h *= 1536 / w; w = 1536; // drawn small, so that it is out of focus when enlarged
    const r = rng(77), sky = { night: ['#0a1226', '#1d2c4a', '#3a4560'], hills: ['#8fb4d6', '#c6dbe8', '#f0ead8'], pines: ['#7fb0de', '#bcd9ee', '#eef3ee'], base: ['#a9bccb', '#d2dbdf', '#ece7da'] }[kind], q = g.createLinearGradient(0, 0, 0, h); sky.forEach((c, i) => q.addColorStop(i * .36, c)); g.fillStyle = q; g.fillRect(0, 0, w, h);
    const ridge = (y, amp, col, f) => { g.fillStyle = col; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 6) g.lineTo(x, y + Math.sin(x * f) * amp + Math.sin(x * f * 2.7 + 2) * amp * .45 + Math.sin(x * f * 9) * amp * .09); g.lineTo(w, h); g.fill(); };
    const pine = (x, y, s, c) => { g.fillStyle = '#4a3a2c'; g.fillRect(x - s * .018, y - s, s * .036, s); for (let i = 0; i < 150; i++) { const k = r(), a = r() * 7; g.fillStyle = c; g.globalAlpha = .5; if (r() < .3) { g.fillStyle = kind === 'night' ? '#1a2740' : '#9db56a'; g.globalAlpha = .22; } g.beginPath(); g.ellipse(x + Math.cos(a) * s * .2 * (1.1 - k), y - s * (.52 + k * .52) + Math.sin(a) * s * .04, s * (.03 + r() * .045), s * (.018 + r() * .022), a, 0, 7); g.fill(); } g.globalAlpha = 1; };
    if (kind === 'night') { g.fillStyle = '#dfe6f2'; for (let i = 0; i < 110; i++) { g.globalAlpha = r() * .8; g.fillRect(r() * w, r() * h * .5, 2.4, 2.4); } g.globalAlpha = 1; g.shadowColor = '#cfd9ee'; g.shadowBlur = 90; g.fillStyle = '#f1efe2'; g.beginPath(); g.arc(w * .56, h * .3, 26, 0, 7); g.fill(); g.shadowBlur = 0; ridge(h * .66, 12, '#101a2c', .006); for (let i = 0; i < 16; i++) pine(r() * w, h * .8, h * (.2 + r() * .24), '#0a1220'); ridge(h * .78, 6, '#0b121d', .01); }
    if (kind === 'hills') { ridge(h * .42, 34, '#9db6c9', .0045); ridge(h * .5, 30, '#7f9fb0', .006); ridge(h * .58, 26, '#5f8483', .0075); ridge(h * .68, 18, '#4b6c4c', .01); for (let i = 0; i < 60; i++) { g.fillStyle = ['#3f5f38', '#557843', '#38552f'][i % 3]; g.beginPath(); g.ellipse(r() * w, h * (.76 + r() * .1), 46 + r() * 50, 34 + r() * 30, 0, 0, 7); g.fill(); } ridge(h * .88, 6, '#6f8a4a', .01); }
    if (kind === 'pines' || kind === 'base') { ridge(h * .6, 8, kind === 'base' ? '#7c8c78' : '#5f7d52', .008); for (let i = 0; i < 40; i++) { g.fillStyle = kind === 'base' ? '#66775d' : '#4d6d3f'; g.beginPath(); g.ellipse(r() * w, h * .62, 60, 30, 0, 0, 7); g.fill(); } if (kind === 'base') { for (let i = 0; i < 7; i++) { const x = w * (i / 6.4) - 60; g.fillStyle = '#d8d3c2'; g.fillRect(x, h * .56, 190, 46); g.fillStyle = '#6f6a60'; g.beginPath(); g.moveTo(x - 10, h * .56); g.lineTo(x + 95, h * .505); g.lineTo(x + 200, h * .56); g.fill(); g.fillStyle = '#4b545a'; for (let k = 0; k < 5; k++) g.fillRect(x + 14 + k * 36, h * .56 + 12, 16, 18); } ridge(h * .655, 3, '#9a9470', .01); } else ridge(h * .67, 5, '#86a45c', .006); for (let i = 0; i < (kind === 'base' ? 5 : 15); i++) pine(w * ((i + r() * .7) / 15), h * (.72 + r() * .08), h * (.42 + r() * .3), ['#3d5a34', '#48683b', '#335030'][i % 3]); }
  }));
}
export function rugTex() {
  return tex(canvas(768, 1280, (g, w, h) => {
    const r = rng(5), red = '#6d1f22', navy = '#1e2a44', cream = '#cdb68c', gold = '#a8803f'; g.fillStyle = navy; g.fillRect(0, 0, w, h); g.fillStyle = red; g.fillRect(96, 96, w - 192, h - 192);
    const star = (x, y, s, a, b) => { g.save(); g.translate(x, y); for (let i = 0; i < 8; i++) { g.rotate(Math.PI / 4); g.fillStyle = i % 2 ? a : b; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(s * .3, -s * .55, 0, -s); g.quadraticCurveTo(-s * .3, -s * .55, 0, 0); g.fill(); } g.fillStyle = a; g.beginPath(); g.arc(0, 0, s * .16, 0, 7); g.fill(); g.restore(); };
    for (const [m, c, t] of [[10, gold, 4], [84, cream, 5], [98, gold, 3]]) { g.strokeStyle = c; g.lineWidth = t; g.strokeRect(m, m, w - 2 * m, h - 2 * m); } for (let x = 48; x < w; x += 56) for (const y of [48, h - 48]) star(x, y, 25, cream, gold); for (let y = 104; y < h - 60; y += 56) for (const x of [48, w - 48]) star(x, y, 25, cream, gold);
    for (let y = 160; y < h - 120; y += 80) for (let x = 160 + (y / 80 % 2) * 37; x < w - 120; x += 74) star(x, y, 18, navy, cream); g.fillStyle = navy; g.beginPath(); g.ellipse(w / 2, h / 2, 190, 300, 0, 0, 7); g.fill(); g.strokeStyle = cream; g.lineWidth = 5; g.stroke(); star(w / 2, h / 2, 190, red, gold); star(w / 2, h / 2, 100, cream, navy); for (const s of [-1, 1]) star(w / 2, h / 2 + s * 225, 52, gold, cream);
    speckle(g, w, h, 90000, r, 'rgba(0,0,0,.13)', 'rgba(255,255,255,.06)');
  }));
}
