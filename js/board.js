// Blackboards: visitors type their name, or write with a finger. Only the chalk is drawn; the board itself is part of the room.
import * as THREE from 'three';

export function board(w, h, small) {
  const px = small ? 180 : 300, c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext('2d'), W = c.width, H = c.height, font = s => `${s}px "Playwrite US Trad", cursive`; let anim = null, dirty = true;
  const [top, base, tall] = w / h > 2 ? [.24, .62, .32] : [.19, .68, .3], rule = base + .06; // where the lines sit; a wide slate keeps them high, clear of what stands in front of it
  const dust = document.createElement('canvas'); dust.width = W; dust.height = H; // what a felt eraser leaves behind
  { const d = dust.getContext('2d'); d.filter = 'blur(22px)'; for (let i = 0; i < 26; i++) { d.strokeStyle = `rgba(236,234,224,${.02 + Math.random() * .035})`; d.lineWidth = H * (.06 + Math.random() * .1); d.beginPath(); const x = Math.random() * W, y = Math.random() * H, a = (Math.random() - .5) * .9; d.moveTo(x, y); d.quadraticCurveTo(x + W * .12, y + H * a * .5, x + W * .26, y + H * a * .3); d.stroke(); } }
  // Chalk skips over the pores of the board
  const chalky = (q, x, y, ww, hh) => { q.globalCompositeOperation = 'destination-out'; for (let i = 0; i < ww * hh / 26; i++) { q.fillStyle = `rgba(0,0,0,${Math.random() * .75})`; q.fillRect(x + Math.random() * ww, y + Math.random() * hh, 2, 2); } q.globalCompositeOperation = 'source-over'; };
  const layer = draw => { const t = document.createElement('canvas'); t.width = W; t.height = H; draw(t.getContext('2d')); return t; };
  const head = layer(q => { q.fillStyle = 'rgba(243,240,230,.85)'; q.font = font(H * (w / h > 2 ? .1 : .085)); q.fillText('My name is', W * .05, H * top); q.strokeStyle = 'rgba(243,240,230,.4)'; q.lineWidth = 4; q.beginPath(); q.moveTo(W * .05, H * rule); q.lineTo(W * .95, H * (rule - .005)); q.stroke(); chalky(q, 0, 0, W, H); });
  const u = {
    canvas: c, texture: null,
    erase() { anim = null; g.clearRect(0, 0, W, H); g.drawImage(dust, 0, 0); g.drawImage(head, 0, 0); dirty = true; },
    stroke(a, b) { const x = a.x * W, y = (1 - a.y) * H, x2 = b.x * W, y2 = (1 - b.y) * H, r = px / 27, n = Math.ceil(Math.hypot(x2 - x, y2 - y) / 2) + 1; for (let i = 0; i < n; i++) for (let k = 0; k < 7; k++) { g.fillStyle = `rgba(246,243,234,${.25 + Math.random() * .5})`; g.fillRect(x + (x2 - x) * i / n + (Math.random() - .5) * r, y + (y2 - y) * i / n + (Math.random() - .5) * r, 2.4, 2.4); } dirty = true; },
    write(name) { u.erase(); let s = H * tall; g.font = font(s); s *= Math.min(1, W * .86 / g.measureText(name).width); g.font = font(s); const w = g.measureText(name).width + s * .6, t = layer(q => { q.font = font(s); q.fillStyle = 'rgba(246,243,234,.95)'; q.fillText(name, W * .07, H * base); chalky(q, 0, 0, W, H); }); anim = { t, done: Math.floor(W * .05), end: Math.min(W, W * .07 + w) }; },
    update(t, dt, calm) { if (anim) { const x = Math.min(anim.end, calm ? anim.end : anim.done + dt * W * .3), n = Math.ceil(x - anim.done); if (n > 0) { g.drawImage(anim.t, anim.done, 0, n, H, anim.done, 0, n, H); anim.done += n; dirty = true; } if (anim.done >= anim.end) anim = null; } if (dirty) { u.texture.needsUpdate = true; dirty = false; } },
  };
  u.erase(); u.texture = new THREE.CanvasTexture(c); u.texture.colorSpace = THREE.SRGBColorSpace; u.texture.anisotropy = 8; return u;
}
