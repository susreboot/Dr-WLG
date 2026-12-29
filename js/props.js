// The objects on show, built from simple solids at real-world size (1 unit = 1 metre).
import * as THREE from 'three';
import { RoundedBoxGeometry } from './../vendor/three/RoundedBoxGeometry.js';
import { woodTex, clapboardTex, shingleTex, quiltTex, rugTex, glowTex, boardBase, canvas, tex, rng } from './textures.js';

const M = {}, std = (o) => new THREE.MeshStandardMaterial(o);
export const mats = () => Object.keys(M).length ? M : Object.assign(M, {
  oak: std({ map: woodTex('oak'), roughness: .5 }), walnut: std({ map: woodTex('walnut'), roughness: .38 }),
  pine: std({ map: woodTex('pine'), roughness: .7 }), school: std({ map: woodTex('school'), roughness: .34 }),
  iron: std({ color: 0x1b1c1e, roughness: .55, metalness: .7 }), brass: std({ color: 0xc79a4a, roughness: .24, metalness: 1 }),
  steel: std({ color: 0xc3c8cc, roughness: .32, metalness: 1 }), enamel: std({ color: 0xf2f0e8, roughness: .22 }),
  paper: std({ color: 0xf0e8d6, roughness: .95 }), white: std({ color: 0xf2f0eb, roughness: .6 }), black: std({ color: 0x17181a, roughness: .5 }),
  linen: std({ color: 0xe4dccb, roughness: 1 }), leaf: std({ color: 0x4d6e3c, roughness: .85, side: THREE.DoubleSide }), soil: std({ color: 0x3a2a1e, roughness: 1 }),
  terracotta: std({ color: 0xa9583a, roughness: .85 }), leather: std({ color: 0x6a3d22, roughness: .5 }), grass: std({ color: 0x3d4a2c, roughness: 1 }),
  glass: new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .1, roughness: .02, envMapIntensity: 2.2, depthWrite: false }),
  lit: new THREE.MeshBasicMaterial({ color: 0xffc36b }), flame: new THREE.MeshBasicMaterial({ color: 0xffe0a0 }),
});
// Swap the hand-painted timber for the textures the rooms are built from
export function useTimber(oak, walnut) { const m = mats(); m.oak.map = oak; m.walnut.map = walnut; m.school.map = oak; m.school.color.set(0xcf9460); m.pine.map = oak; m.pine.color.set(0xffe2b4); }
const G = () => new THREE.Group();
export function mesh(geo, mat, x = 0, y = 0, z = 0, parent, rx = 0, ry = 0, rz = 0) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = m.receiveShadow = !mat.transparent; parent?.add(m); return m;
}
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), rbox = (w, h, d, r = .01) => new RoundedBoxGeometry(w, h, d, 3, r);
const cyl = (a, b, h, s = 24) => new THREE.CylinderGeometry(a, b, h, s);
const lathe = (pts, s = 48) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), s);

let glow;
export function halo(color, size, opacity = .5) {
  glow ||= glowTex();
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
  s.scale.setScalar(size); return s;
}
export function contact(w, d, opacity = .6) {
  glow ||= glowTex();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: glow, color: 0, transparent: true, opacity, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = .006; m.renderOrder = 2; return m;
}
export function plinth(w, h, d, mat = mats().white) {
  const g = G(); mesh(rbox(w, h - .08, d, .012), mat, 0, h / 2 + .04, 0, g); mesh(box(w - .06, .08, d - .06), mats().black, 0, .04, 0, g);
  g.add(contact(w * 1.7, d * 1.9, .75)); return g;
}
export function vitrine(w, h, d) {
  const g = G(), m = mats(); mesh(box(w, h, d), m.glass, 0, h / 2, 0, g).renderOrder = 3;
  for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) mesh(box(.008, h, .008), m.steel, x * w / 2, h / 2, z * d / 2, g);
  for (const y of [0, h]) for (const s of [1, -1]) { mesh(box(w, .012, .012), m.steel, 0, y, s * d / 2, g); mesh(box(.012, .012, d), m.steel, s * w / 2, y, 0, g); }
  return g;
}

export function bell() {
  const g = G(), m = mats();
  mesh(lathe([[.001, .2], [.03, .2], [.045, .192], [.058, .17], [.066, .13], [.076, .075], [.095, .03], [.118, .004], [.12, 0], [.112, 0], [.09, .03], [.068, .08], [.05, .17], [.001, .185]]), m.brass, 0, 0, 0, g);
  mesh(new THREE.TorusGeometry(.0945, .0028, 8, 48), m.brass, 0, .034, 0, g, Math.PI / 2);
  mesh(lathe([[.001, 0], [.02, 0], [.022, .012], [.013, .025], [.012, .04], [.02, .075], [.022, .11], [.016, .15], [.02, .165], [.018, .182], [.001, .188]], 28), m.walnut, 0, .2, 0, g);
  const cl = mesh(new THREE.SphereGeometry(.018, 16, 12), m.iron, 0, .02, 0, g); g.userData.clapper = cl;
  g.scale.setScalar(1.9); return g;
}
export function oilLamp(lit = true) {
  const g = G(), m = mats();
  mesh(lathe([[.001, 0], [.07, 0], [.072, .008], [.05, .022], [.02, .035], [.018, .06], [.04, .075], [.062, .1], [.066, .125], [.05, .15], [.026, .16], [.001, .16]]), new THREE.MeshPhysicalMaterial({ color: 0x9fc0b4, roughness: .06, transparent: true, opacity: .55, envMapIntensity: 1.8 }), 0, 0, 0, g);
  mesh(cyl(.027, .03, .028), m.brass, 0, .172, 0, g); mesh(new THREE.TorusGeometry(.033, .004, 8, 32), m.brass, 0, .188, 0, g, Math.PI / 2);
  mesh(cyl(.004, .004, .03, 8), m.brass, .035, .172, 0, g, 0, 0, Math.PI / 2);
  mesh(lathe([[.028, .188], [.044, .22], [.047, .245], [.034, .29], [.026, .34], [.027, .4]]), m.glass, 0, 0, 0, g).material.side = THREE.DoubleSide;
  if (lit) {
    const f = mesh(new THREE.SphereGeometry(.0095, 12, 12), m.flame, 0, .228, 0, g); f.scale.y = 2.6; f.castShadow = false;
    const h = halo(0xffa347, .95, .55); h.position.y = .235; g.add(h); g.userData.flame = [f, h];
  }
  return g;
}
export function book(w, h, d, color) {
  const g = G(), c = std({ color, roughness: .72 });
  mesh(box(w, .003, d), c, 0, .0015, 0, g); mesh(box(w, .003, d), c, 0, h - .0015, 0, g); mesh(box(.004, h, d), c, -w / 2, h / 2, 0, g);
  mesh(box(w - .012, h - .006, d - .012), mats().paper, .002, h / 2, 0, g); return g;
}
export function bookStack(n, seed = 1) {
  const r = rng(seed * 99), g = G(), cs = [0x5b2320, 0x27384a, 0x41512f, 0x7a5a2a, 0x3a2630, 0x8a6b4d]; let y = 0;
  for (let i = 0; i < n; i++) { const h = .022 + r() * .024, b = book(.2 - r() * .04, h, .15 - r() * .02, cs[r() * 6 | 0]); b.position.y = y; b.rotation.y = (r() - .5) * .5; g.add(b); y += h; }
  g.userData.top = y; return g;
}
export function openBook(text) {
  const g = G(), page = tex(canvas(512, 340, (c, w, h) => {
    c.fillStyle = '#efe6d0'; c.fillRect(0, 0, w, h); const q = c.createLinearGradient(w / 2 - 40, 0, w / 2 + 40, 0); q.addColorStop(0, 'rgba(60,40,20,0)'); q.addColorStop(.5, 'rgba(60,40,20,.45)'); q.addColorStop(1, 'rgba(60,40,20,0)'); c.fillStyle = q; c.fillRect(0, 0, w, h);
    c.fillStyle = '#2a2320'; c.textAlign = 'center';
    text.forEach((t, i) => { c.font = t.length > 3 ? '600 21px Besley, serif' : '600 84px Besley, serif'; c.fillText(t, i % 2 ? w * .74 : w * .26, t.length > 3 ? h * .82 : h * .55); });
    c.fillStyle = 'rgba(42,35,32,.55)'; for (let k = 0; k < 2; k++) for (let i = 0; i < 3; i++) c.fillRect(w * (k ? .56 : .08), 30 + i * 13, w * .36 * (i == 2 ? .6 : 1), 3);
  }));
  const geo = new THREE.PlaneGeometry(.34, .225, 24, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / .17; p.setZ(i, .022 * Math.sqrt(Math.abs(x)) * (1.25 - Math.abs(x) * .75)); }
  geo.computeVertexNormals(); mesh(geo, std({ map: page, roughness: .9, side: THREE.DoubleSide }), 0, .008, 0, g, -Math.PI / 2); mesh(box(.35, .006, .235), std({ color: 0x5b2320, roughness: .7 }), 0, .003, 0, g); return g;
}
// Cast-iron and wood school desk of the pattern common around 1900
export function schoolDesk() {
  const g = G(), m = mats(), s = new THREE.Shape();
  s.moveTo(-.2, 0); s.bezierCurveTo(-.08, .05, -.1, .2, -.05, .33); s.bezierCurveTo(-.02, .45, -.14, .55, -.19, .64); s.lineTo(.2, .7); s.lineTo(.2, .66); s.bezierCurveTo(.06, .62, .03, .45, .03, .33); s.bezierCurveTo(.04, .2, .1, .06, .22, 0); s.lineTo(.17, 0); s.bezierCurveTo(.08, .05, .02, .1, -.01, .17); s.bezierCurveTo(-.04, .1, -.09, .03, -.15, 0);
  const side = new THREE.ExtrudeGeometry(s, { depth: .018, bevelSize: .004, bevelThickness: .004, bevelSegments: 2, curveSegments: 14 });
  for (const x of [-.25, .25]) mesh(side, m.iron, x - .009, 0, 0, g, 0, -Math.PI / 2 * -1);
  mesh(rbox(.6, .024, .42, .008), m.school, 0, .69, -.01, g, .1); mesh(box(.56, .012, .34), m.school, 0, .58, 0, g); mesh(box(.56, .11, .012), m.school, 0, .635, -.18, g);
  mesh(cyl(.022, .022, .006), m.black, .22, .727, -.17, g, .1); mesh(rbox(.56, .02, .3, .008), m.school, 0, .42, .42, g); mesh(rbox(.56, .3, .018, .008), m.school, 0, .66, .6, g, .16);
  for (const x of [-.24, .24]) { mesh(box(.02, .42, .03), m.iron, x, .21, .42, g); mesh(box(.02, .5, .03), m.iron, x, .58, .575, g, .16); mesh(box(.03, .02, .34), m.iron, x, .01, .42, g); }
  return g;
}
export function slate() {
  const g = G(), t = tex(canvas(384, 288, (c, w, h) => { boardBase(c, w, h); c.fillStyle = 'rgba(240,240,232,.9)'; c.font = '74px "Playwrite US Trad", cursive'; c.textAlign = 'center'; c.fillText('Aa Bb Cc', w / 2, 170); }));
  mesh(rbox(.3, .014, .23, .006), mats().pine, 0, .007, 0, g); mesh(new THREE.PlaneGeometry(.265, .195), std({ map: t, roughness: .75 }), 0, .0145, 0, g, -Math.PI / 2); return g;
}
export function blackboard(w, h, draw, res = 420) {
  const g = G(), c = canvas(w * res, h * res, (x, a, b) => { boardBase(x, a, b); draw?.(x, a, b); }), t = tex(c), m = mats();
  const face = mesh(new THREE.PlaneGeometry(w, h), std({ map: t, roughness: .82 }), 0, 0, .02, g); face.castShadow = false;
  for (const s of [1, -1]) { mesh(box(w + .16, .08, .05), m.oak, 0, s * (h / 2 + .04), .01, g); mesh(box(.08, h, .05), m.oak, s * (w / 2 + .04), 0, .01, g); }
  mesh(box(w, .02, .09), m.oak, 0, -h / 2 - .07, .06, g); for (const x of [-.3, -.18, .25]) mesh(cyl(.006, .006, .07, 10), m.white, x, -h / 2 - .053, .07, g, 0, x, Math.PI / 2);
  Object.assign(g.userData, { canvas: c, texture: t, face }); return g;
}
function gableRoof(w, h, d, over, mat, parent, y) {
  const run = w / 2 + over, len = Math.hypot(run, h * run / (w / 2)), a = Math.atan2(h, w / 2);
  for (const s of [1, -1]) mesh(box(len, .02, d + over * 2), mat, s * run / 2, y + h - Math.sin(a) * len / 2 + .008, 0, parent, 0, 0, -s * a);
  const t = new THREE.Shape(); t.moveTo(-w / 2, 0); t.lineTo(w / 2, 0); t.lineTo(0, h); return t;
}
export function building({ w = .5, h = .3, d = .8, roof = .24, windows = 4, porch = true, cupola = true, color = '#e9e6dc', lit = true }) {
  const g = G(), m = mats(), wall = std({ map: clapboardTex(color), roughness: .85 }), roofM = std({ map: shingleTex(), roughness: .95 }), glass = lit ? m.lit : std({ color: 0x35404a, roughness: .1, metalness: .3 });
  mesh(box(w, h, d), wall, 0, h / 2 + .03, 0, g); mesh(box(w + .02, .03, d + .02), std({ color: 0x7d5141, roughness: 1 }), 0, .015, 0, g);
  const t = gableRoof(w, roof, d, .045, roofM, g, h + .03), gable = new THREE.ShapeGeometry(t);
  mesh(gable, wall, 0, h + .03, d / 2 - .001, g); mesh(gable, wall, 0, h + .03, -d / 2 + .001, g, 0, Math.PI);
  const win = (x, z, ry) => { const k = G(); k.position.set(x, h * .56 + .03, z); k.rotation.y = ry; mesh(box(.085, .14, .006), m.white, 0, 0, 0, k); mesh(new THREE.PlaneGeometry(.068, .12), glass, 0, 0, .004, k); mesh(box(.004, .12, .004), m.white, 0, 0, .005, k); mesh(box(.068, .004, .004), m.white, 0, 0, .005, k); g.add(k); };
  for (let i = 0; i < windows; i++) { const z = -d / 2 + d * (i + .5) / windows; win(w / 2 + .002, z, Math.PI / 2); win(-w / 2 - .002, z, -Math.PI / 2); }
  win(-w * .3, d / 2 + .002, 0); win(w * .3, d / 2 + .002, 0); mesh(box(.09, .19, .008), std({ color: 0x4e3524, roughness: .7 }), 0, .125, d / 2 + .003, g);
  if (porch) { mesh(box(w * .5, .03, .14), m.pine, 0, .015, d / 2 + .08, g); mesh(box(w * .56, .012, .17), roofM, 0, h * .9, d / 2 + .08, g, .18); for (const s of [1, -1]) mesh(cyl(.007, .007, h * .82, 10), m.white, s * w * .23, h * .43, d / 2 + .14, g); }
  if (cupola) { mesh(box(.1, .12, .1), wall, 0, h + roof + .07, d * .3, g); mesh(new THREE.ConeGeometry(.09, .1, 4), roofM, 0, h + roof + .18, d * .3, g, 0, Math.PI / 4); mesh(cyl(.02, .03, .035, 16), m.brass, 0, h + roof + .06, d * .3 + .052, g); }
  return g;
}
export function tree(s = 1, seed = 1) {
  const g = G(), r = rng(seed * 31), m = mats(); mesh(cyl(.008, .014, .22, 8), m.soil, 0, .11, 0, g);
  const leaf = std({ color: new THREE.Color().setHSL(.24 + r() * .05, .28, .17 + r() * .07), roughness: 1, flatShading: true });
  for (let i = 0; i < 9; i++) { const a = r() * 7, q = r() * .06; mesh(new THREE.IcosahedronGeometry(.035 + r() * .035, 1), leaf, Math.cos(a) * q, .2 + r() * .15, Math.sin(a) * q, g); }
  g.scale.setScalar(s); return g;
}
export function schoolhouseAtNight() {
  const g = G(), m = mats(); mesh(cyl(.76, .78, .035, 64), m.grass, 0, .017, 0, g);
  const p = mesh(box(.12, .004, .5), std({ color: 0x8a7255, roughness: 1 }), 0, .037, .55, g); p.castShadow = false;
  const b = building({}); b.position.y = .035; b.position.z = -.12; g.add(b);
  [[-.5, -.3, 1.7, 2], [.52, .1, 1.35, 3], [-.45, .35, 1, 4], [.42, -.5, 1.8, 5]].forEach(([x, z, s, k]) => { const t = tree(s, k); t.position.set(x, .03, z); g.add(t); });
  for (const s of [1, -1]) { const h = halo(0xffa040, .9, .35); h.position.set(s * .32, .2, -.1); g.add(h); }
  const h = halo(0xffa040, .7, .35); h.position.set(0, .2, .42); g.add(h); return g;
}
export function cot() {
  const g = G(), m = mats(), R = .012, L = 1.9, W = .84;
  for (const [z, h] of [[-L / 2, 1.02], [L / 2, .74]]) {
    for (const x of [-W / 2, W / 2]) { mesh(cyl(R, R, h, 14), m.iron, x, h / 2, z, g); mesh(new THREE.SphereGeometry(.02, 14, 10), m.brass, x, h + .012, z, g); }
    mesh(cyl(R, R, W, 14), m.iron, 0, h - .06, z, g, 0, 0, Math.PI / 2); mesh(cyl(R * .7, R * .7, W, 12), m.iron, 0, .42, z, g, 0, 0, Math.PI / 2);
    for (let i = 1; i < 7; i++) mesh(cyl(.005, .005, h - .48, 8), m.iron, -W / 2 + W * i / 7, (h - .06 + .42) / 2, z, g);
  }
  for (const s of [1, -1]) mesh(box(.02, .03, L), m.iron, s * W / 2, .36, 0, g);
  mesh(rbox(W - .02, .16, L - .04, .05), m.linen, 0, .45, 0, g);
  const q = new THREE.BoxGeometry(W + .1, .03, L * .72, 24, 2, 40), p = q.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), e = Math.max(0, Math.abs(x) - W / 2 + .06); p.setY(i, p.getY(i) - e * 2.6 + Math.sin(x * 14 + z * 5) * .004 + Math.sin(z * 17) * .004); }
  q.computeVertexNormals(); mesh(q, std({ map: quiltTex(), roughness: 1 }), 0, .548, .24, g); mesh(rbox(.62, .12, .36, .055), m.white, 0, .575, -.7, g, -.12); return g;
}
export function suitcase() {
  const g = G(), m = mats(); mesh(rbox(.62, .4, .2, .03), m.leather, 0, .2, 0, g);
  for (const x of [-.18, .18]) { mesh(box(.035, .41, .208), std({ color: 0x3d2213, roughness: .5 }), x, .2, 0, g); mesh(box(.045, .03, .01), m.brass, x, .3, .106, g); }
  mesh(new THREE.TorusGeometry(.055, .009, 10, 24, Math.PI), m.leather, 0, .4, 0, g); for (const x of [-.29, .29]) for (const y of [.03, .37]) mesh(new THREE.SphereGeometry(.03, 12, 10), m.brass, x, y, .085, g).scale.z = .5; return g;
}
export function readingTable() {
  const g = G(), m = mats(); mesh(rbox(2.5, .05, .95, .012), m.walnut, 0, .76, 0, g); mesh(box(2.3, .09, .78), m.walnut, 0, .69, 0, g);
  for (const x of [-1.1, 1.1]) for (const z of [-.36, .36]) mesh(lathe([[.001, 0], [.03, 0], [.026, .08], [.04, .13], [.03, .2], [.026, .5], [.042, .58], [.042, .66], [.001, .66]], 24), m.walnut, x, 0, z, g);
  const shade = new THREE.MeshPhysicalMaterial({ color: 0x1d5b3c, roughness: .12, emissive: 0x174a30, emissiveIntensity: .7, side: THREE.DoubleSide });
  for (const x of [-.62, .62]) {
    mesh(lathe([[.001, 0], [.09, 0], [.092, .012], [.03, .03], [.012, .05], [.01, .3], [.001, .3]], 32), m.brass, x, .785, 0, g);
    mesh(new THREE.CylinderGeometry(.075, .075, .3, 32, 1, true, 0, Math.PI), shade, x, 1.09, 0, g, 0, 0, Math.PI / 2); const h = halo(0xffd9a0, .9, .32); h.position.set(x, 1.05, 0); g.add(h);
  }
  const o = openBook(['A', 'B', 'a page', 'to begin']); o.position.set(-.62, .785, .28); g.add(o); const p = openBook(['I', 'can', 'read', 'this']); p.position.set(.55, .785, .27); p.rotation.y = -.15; g.add(p);
  [[0, .05, 4, 2], [1.02, -.2, 5, 3], [-1.03, -.18, 3, 5]].forEach(([x, z, n, s]) => { const b = bookStack(n, s); b.position.set(x, .785, z); g.add(b); }); return g;
}
export function chair(modern) {
  const g = G(), m = mats(), seat = modern ? std({ color: 0x23456b, roughness: .45 }) : m.walnut, leg = modern ? m.steel : m.walnut;
  mesh(rbox(.42, .025, .42, .01), seat, 0, .45, 0, g); mesh(rbox(.42, .24, .02, .01), seat, 0, .78, .2, g, .1);
  for (const x of [-.18, .18]) { mesh(cyl(.012, .015, .45, 10), leg, x, .225, -.18, g); mesh(cyl(.012, .015, .9, 10), leg, x, .45, .19, g); } return g;
}
function wing(span, root, tip, thick, sweep, mat, parent, x, y, z, dihedral = 0) {
  const g = new THREE.BoxGeometry(1, 1, 1, 12, 3, 10), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) + .5, c = root + (tip - root) * u, v = p.getZ(i) + .5, prof = Math.pow(Math.sin(Math.PI * Math.pow(Math.min(1, Math.max(0, v)), .6)), .7) + .03; p.setXYZ(i, u * span, p.getY(i) * thick * c * prof + u * dihedral, (v - .35) * c + u * sweep); }
  g.computeVertexNormals(); for (const s of [1, -1]) { const k = g.clone(); if (s < 0) { k.scale(-1, 1, 1); const ix = k.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 2]] = [ix[i + 2], ix[i]]; k.computeVertexNormals(); } mesh(k, mat, s * x, y, z, parent); }
}
// B-25 Mitchell: 20.6 m span, 16.1 m long, shown here at about one-seventh size
export function bomber() {
  const g = G(), m = mats(), od = std({ color: 0x565a3c, roughness: .62, metalness: .15 }), grey = std({ color: 0x8c9291, roughness: .6, metalness: .2 });
  const glass = new THREE.MeshPhysicalMaterial({ color: 0x9fb4bd, roughness: .05, metalness: .2, transparent: true, opacity: .55 });
  const body = mesh(lathe([[.001, -8], [.35, -7.75], [.62, -7.1], [.8, -6], [.95, -4], [.98, -1], [.95, 1.5], [.8, 4], [.55, 6.4], [.4, 7.6], [.3, 8], [.001, 8.05]], 32), od, 0, 0, 0, g, Math.PI / 2); body.scale.set(.82, 1, 1.12);
  mesh(new THREE.SphereGeometry(.68, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), glass, 0, .02, -6.95, g, -Math.PI / 2).scale.set(.95, 1.55, 1.05);
  const can = mesh(new THREE.SphereGeometry(.7, 24, 16), glass, 0, .85, -4.6, g); can.scale.set(.85, .8, 1.7); mesh(new THREE.SphereGeometry(.5, 20, 14), glass, 0, .95, 1.6, g);
  for (const z of [-7.1, -7.7]) mesh(new THREE.TorusGeometry(z < -7.5 ? .42 : .64, .025, 6, 24), od, 0, .02, z, g);
  wing(9.4, 3.3, 1.35, .15, .55, od, g, .7, .05, -1.6, .1);
  for (const s of [1, -1]) {
    mesh(lathe([[.001, -2.1], [.42, -2.08], [.62, -1.95], [.7, -1.4], [.7, 0], [.52, 2], [.2, 3.3], [.001, 3.4]], 28), od, s * 2.75, -.15, -2, g, Math.PI / 2);
    mesh(new THREE.CircleGeometry(.44, 28), m.black, s * 2.75, -.15, -4.11, g, 0, Math.PI);
    const pr = G(); pr.position.set(s * 2.75, -.15, -4.25); mesh(new THREE.SphereGeometry(.17, 16, 12), m.steel, 0, 0, 0, pr);
    for (let i = 0; i < 3; i++) { const b = G(); b.rotation.z = i * Math.PI * 2 / 3; const bl = mesh(rbox(.24, 1.75, .05, .02), m.black, 0, .95, 0, b, 0, .45); bl.castShadow = false; mesh(box(.2, .16, .055), std({ color: 0xd2a52c }), 0, 1.76, 0, b, 0, .45); pr.add(b); }
    g.add(pr); (g.userData.props ||= []).push(pr);
    const fin = mesh(new THREE.SphereGeometry(1, 24, 18), od, s * 3.15, .75, 7.15, g); fin.scale.set(.06, 1.25, .85);
    const star = G(); star.position.set(s * .83, .05, 3.6); star.rotation.y = s * Math.PI / 2; mesh(new THREE.CircleGeometry(.55, 32), std({ color: 0x23365e }), 0, 0, .0, star); mesh(new THREE.ShapeGeometry(starShape(.52)), m.white, 0, 0, .02, star); star.scale.x = .95; g.add(star);
    const ws = mesh(new THREE.ShapeGeometry(starShape(.75)), m.white, s * 7.4, -.17, -1.2, g, Math.PI / 2); ws.castShadow = false;
  }
  wing(3.2, 1.9, 1.6, .1, 0, od, g, 0, .75, 6.9); g.scale.setScalar(.15); g.userData.props.forEach(p => p.children.forEach(c => c.castShadow = false)); return g;
}
function starShape(r) { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, k = i % 2 ? r * .382 : r; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * k, Math.sin(a) * k); } return s; }
export function campusModel() {
  const g = G(), m = mats(); mesh(box(1.9, .03, 1.1), m.grass, 0, .015, 0, g); mesh(box(1.9, .004, .12), std({ color: 0x77736a, roughness: 1 }), 0, .032, .02, g).castShadow = false;
  for (let i = 0; i < 5; i++) for (const s of [1, -1]) { const b = building({ w: .17, h: .11, d: .36, roof: .07, windows: 0, porch: false, cupola: false, color: '#d9d8cf', lit: false }); b.scale.setScalar(1); b.position.set(-.74 + i * .37, .03, s * .3); for (let k = 0; k < 6; k++) for (const e of [1, -1]) { const on = (i * 2 + (s > 0)) % 3 !== 1; const w = mesh(new THREE.PlaneGeometry(.026, .04), on ? m.lit : m.black, e * .0865, .09, -.15 + k * .06, b, 0, e * Math.PI / 2); w.castShadow = false; } b.children.filter(c => c.type === 'Group' || c.geometry?.parameters?.width === .09).forEach(c => b.remove(c)); g.add(b); }
  [[-.55, .02], [.2, .02], [.92, .4], [-.92, -.4]].forEach(([x, z], i) => { const t = tree(.7, i + 8); t.position.set(x, .03, z + .06); g.add(t); }); return g;
}
// One hundred pencils, one for each year of her life. Marked years stand taller.
export function pencils(marked) {
  const g = G(), n = 100, m = mats(), pitch = .037, W = pitch * n; mesh(rbox(W + .14, .07, .16, .01), m.walnut, 0, .035, 0, g);
  const d = new THREE.Object3D(), parts = [[cyl(.0075, .0075, .15, 6), .075, std({ color: 0xffffff, roughness: .4 })], [new THREE.ConeGeometry(.0075, .022, 6), .161, std({ color: 0xe2c08d, roughness: .8 })], [new THREE.ConeGeometry(.0026, .008, 6), .1685, m.black], [cyl(.0079, .0079, .014, 10), -.0, m.brass]];
  for (const [geo, y, mat] of parts) {
    const k = new THREE.InstancedMesh(geo, mat, n); k.castShadow = true;
    for (let i = 0; i < n; i++) { const up = marked.includes(i + 1) ? .055 : (Math.sin(i * 12.9) * .003); d.position.set(-W / 2 + pitch * (i + .5), .07 + y + up, 0); d.rotation.y = i; d.updateMatrix(); k.setMatrixAt(i, d.matrix); if (geo === parts[0][0]) k.setColorAt(i, new THREE.Color(marked.includes(i + 1) ? 0xb3261e : 0xd99a1c)); }
    g.add(k);
  }
  g.userData.x = age => -W / 2 + pitch * (Math.max(0, age - 1) + .5); return g;
}
export function modernDesk(seed) {
  const g = G(), m = mats(); mesh(rbox(1.1, .03, .58, .01), m.pine, 0, .73, 0, g); for (const x of [-.48, .48]) for (const z of [-.24, .24]) mesh(cyl(.014, .014, .72, 10), m.steel, x, .36, z, g);
  const l = G(); l.position.set(seed % 2 ? .1 : -.12, .746, 0); mesh(rbox(.33, .012, .23, .005), m.steel, 0, .006, 0, l); mesh(box(.29, .001, .1), m.black, 0, .0125, -.02, l);
  const s = tex(canvas(256, 170, (c, w, h) => { c.fillStyle = '#f6f8f9'; c.fillRect(0, 0, w, h); c.fillStyle = '#23456b'; c.fillRect(0, 0, w, 24); c.fillStyle = '#c4ccd2'; for (let i = 0; i < 6; i++) c.fillRect(18, 46 + i * 18, [200, 180, 210, 120, 190, 90][i], 6); c.fillStyle = '#d2a52c'; c.fillRect(180, 124, 56, 26); }));
  const sc = G(); sc.position.set(0, .012, -.115); sc.rotation.x = -.3; mesh(rbox(.33, .22, .008, .004), m.steel, 0, .11, 0, sc); mesh(new THREE.PlaneGeometry(.31, .2), new THREE.MeshBasicMaterial({ map: s }), 0, .11, .005, sc); l.add(sc); g.add(l);
  const b = bookStack(2, seed + 3); b.position.set(seed % 2 ? -.36 : .36, .746, .05); g.add(b); const c = chair(true); c.position.set(0, 0, .52); g.add(c); g.add(contact(1.7, 1.7, .4)); return g;
}
export function plant(s = 1, seed = 2) {
  const g = G(), m = mats(), r = rng(seed * 17); mesh(lathe([[.001, 0], [.13, 0], [.18, .3], [.195, .3], [.195, .35], [.17, .35], [.165, .31], [.001, .31]], 32), m.terracotta, 0, 0, 0, g); mesh(new THREE.CircleGeometry(.165, 24), m.soil, 0, .315, 0, g, -Math.PI / 2);
  const leaf = new THREE.PlaneGeometry(.11, .62, 4, 10), p = leaf.attributes.position; for (let i = 0; i < p.count; i++) { const v = Math.max(0, p.getY(i) / .62 + .5); p.setXYZ(i, p.getX(i) * Math.sin(Math.PI * Math.pow(v, .7) * .97 + .03), v * .62 * (1 - v * .18), v * v * .24 + Math.abs(p.getX(i)) * .4); } leaf.computeVertexNormals();
  for (let i = 0; i < 26; i++) { const l = mesh(leaf, m.leaf, 0, .3 + r() * .22, 0, g); l.rotation.set(.1 + r() * .75, i * 2.4, 0, 'YXZ'); l.scale.setScalar(.7 + r() * .7); }
  g.scale.setScalar(s); g.add(contact(.8, .8, .5)); return g;
}
export function bench() { const g = G(), m = mats(); mesh(rbox(1.7, .07, .42, .015), m.oak, 0, .43, 0, g); for (const x of [-.65, .65]) mesh(rbox(.06, .4, .36, .008), m.black, x, .2, 0, g); g.add(contact(2.3, .95, .6)); return g; }

/* ---------- furniture and fittings of each period ---------- */
export function globe(drop) { // opal glass schoolhouse pendant
  const g = G(), m = mats(); mesh(cyl(.008, .008, drop - .2, 8), m.brass, 0, (drop - .2) / 2 + .2, 0, g); mesh(cyl(.06, .075, .07), m.brass, 0, .19, 0, g); mesh(cyl(.05, .05, .02), m.brass, 0, drop - .01, 0, g);
  mesh(lathe([[.001, -.17], [.09, -.16], [.17, -.09], [.19, 0], [.165, .08], [.09, .15], [.07, .17]]), new THREE.MeshBasicMaterial({ color: 0xffedcb }), 0, 0, 0, g); const h = halo(0xffd79a, 1.5, .35); g.add(h); g.traverse(o => o.castShadow = false); return g;
}
export function dome(drop) { // enamelled steel barracks shade
  const g = G(), m = mats(); mesh(cyl(.006, .006, drop - .12, 8), m.black, 0, (drop - .12) / 2 + .12, 0, g); const s = mesh(lathe([[.03, .16], [.06, .15], [.075, .1], [.2, .03], [.23, -.03], [.225, -.035], [.19, .02], [.06, .085], [.02, .1]]), std({ color: 0x2e4a3c, roughness: .3, side: THREE.DoubleSide }), 0, 0, 0, g); s.castShadow = false;
  mesh(new THREE.CircleGeometry(.185, 28), new THREE.MeshBasicMaterial({ color: 0xfff0d0 }), 0, .015, 0, g, Math.PI / 2); mesh(new THREE.SphereGeometry(.045, 14, 10), m.flame, 0, 0, 0, g); g.add(halo(0xffe3b0, 1.1, .3)); g.traverse(o => o.castShadow = false); return g;
}
export function rug(w = 2.5, d = 4.2) { const g = G(), k = mesh(new THREE.BoxGeometry(w, .012, d), [0, 1, 2, 3, 4, 5].map(i => i === 2 ? std({ map: rugTex(), roughness: 1 }) : std({ color: 0x3a1a1a, roughness: 1 })), 0, .007, 0, g); k.castShadow = false; for (const s of [-1, 1]) { const n = 70, f = new THREE.InstancedMesh(new THREE.BoxGeometry(.008, .006, .07), mats().linen, n), o = new THREE.Object3D(); for (let i = 0; i < n; i++) { o.position.set(-w / 2 + w * (i + .5) / n, .005, s * (d / 2 + .03)); o.rotation.y = Math.sin(i * 7.7) * .3; o.updateMatrix(); f.setMatrixAt(i, o.matrix); } g.add(f); } return g; }
function fire(parent, y, z, s = 1) {
  const r = rng(3), f = []; for (const [x, a] of [[-.12, .25], [.1, -.2], [0, .05]]) mesh(cyl(.035 * s, .04 * s, .5 * s, 10), std({ color: 0x2a1a10, roughness: 1, emissive: 0xc43a08, emissiveIntensity: .55 }), x * s, y + .05 * s + Math.abs(x) * .3, z, parent, 0, a, Math.PI / 2);
  const t = tex(canvas(128, 256, (c) => { const q = c.createRadialGradient(64, 200, 4, 64, 170, 100); q.addColorStop(0, 'rgba(255,244,196,1)'); q.addColorStop(.3, 'rgba(255,170,50,.9)'); q.addColorStop(.7, 'rgba(230,70,12,.35)'); q.addColorStop(1, 'rgba(180,30,0,0)'); c.fillStyle = q; c.beginPath(); c.moveTo(64, 4); c.bezierCurveTo(74, 90, 122, 130, 108, 210); c.bezierCurveTo(96, 254, 32, 254, 20, 210); c.bezierCurveTo(6, 140, 56, 100, 64, 4); c.fill(); }));
  for (let i = 0; i < 6; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: .8 })); m.position.set((r() - .5) * .34 * s, y + .22 * s, z + .02 * i); m.userData.p = r() * 9; m.center.set(.5, .2); parent.add(m); f.push(m); } const h = halo(0xff7a22, 2 * s, .5); h.position.set(0, y + .25, z + .15); parent.add(h);
  parent.userData.update = (time, dt, k, calm) => f.forEach((m, i) => { const w = calm ? 1 : .8 + .3 * Math.sin(time * (7 + i) + m.userData.p) + .12 * Math.sin(time * 17 + i); m.scale.set(.2 * s, .42 * s * w, 1); });
}
const tiles = {}; // furniture-scale copies of a wall texture
export function masonry(kind, rx, ry) { const k = kind + rx + ry; if (tiles[k]) return tiles[k]; const load = u => { const t = new THREE.TextureLoader().load(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t; }, map = load(`assets/materials/${kind}.jpg`); map.colorSpace = THREE.SRGBColorSpace; return tiles[k] = std({ map, bumpMap: load(`assets/materials/${kind}.jpg`), bumpScale: 1.6, roughness: .92 }); }
export function parlourFireplace() {
  const g = G(), m = mats(), b = masonry('brick', 1.2, .9), W = 1.9; mesh(box(W, 1.3, .12), m.walnut, 0, .65, .06, g); mesh(box(1.02, .92, .02), b, 0, .46, .125, g); mesh(box(.78, .72, .01), m.black, 0, .36, .137, g);
  for (const s of [-1, 1]) { mesh(rbox(.2, 1.16, .16, .01), m.walnut, s * .78, .58, .13, g); mesh(cyl(.055, .065, .82, 24), m.walnut, s * .78, .6, .24, g); for (const y of [.14, 1.06]) mesh(rbox(.24, .1, .24, .01), m.walnut, s * .78, y, .17, g); }
  mesh(rbox(W + .2, .06, .4, .012), m.walnut, 0, 1.33, .2, g); mesh(rbox(W + .06, .06, .3, .01), m.walnut, 0, 1.27, .15, g); mesh(rbox(1.3, .16, .03, .01), m.walnut, 0, 1.1, .14, g); mesh(rbox(W, .05, .55, .01), std({ color: 0x4a4744, roughness: .35 }), 0, .025, .38, g); const f = G(); g.add(f); fire(f, .1, .2, .8); g.userData.update = f.userData.update;
  for (const s of [-1, 1]) { const c = G(); c.position.set(s * .72, 1.36, .2); mesh(lathe([[.001, 0], [.05, 0], [.052, .01], [.014, .03], [.012, .14], [.026, .16], [.001, .16]], 24), m.brass, 0, 0, 0, c); mesh(cyl(.011, .012, .16, 12), m.enamel, 0, .24, 0, c); g.add(c); }
  const ck = G(); ck.position.set(.3, 1.36, .2); mesh(rbox(.24, .2, .11, .03), m.walnut, 0, .1, 0, ck); mesh(new THREE.CylinderGeometry(.075, .075, .012, 32), m.enamel, 0, .11, .056, ck, Math.PI / 2); mesh(box(.005, .05, .002), m.black, 0, .13, .064, ck); mesh(box(.035, .005, .002), m.black, .015, .11, .064, ck); g.add(ck); return g;
}
export function stoneChimney() {
  const g = G(), s = masonry('fieldstone', 1.3, 2.4), h = masonry('fieldstone', .5, .7), m = mats(); mesh(box(.55, 1.3, .7), h, -.75, .65, .35, g); mesh(box(.55, 1.3, .7), h, .75, .65, .35, g); mesh(box(2.05, 3.7, .6), s, 0, 3.15, .3, g); mesh(box(.95, 1.3, .06), m.black, 0, .65, .06, g); mesh(rbox(2.3, .13, .42, .02), masonry('roughboards', .4, 2), 0, 1.42, .68, g); mesh(rbox(2.4, .08, 1.2, .02), std({ color: 0x625c53, roughness: .95 }), 0, .04, .6, g);
  const f = G(); g.add(f); fire(f, .12, .36, 1.1); g.userData.update = f.userData.update; const l = oilLamp(false); l.position.set(-.7, 1.485, .7); g.add(l); const b = bookStack(3, 7); b.position.set(.62, 1.485, .7); g.add(b); const k = G(); mesh(lathe([[.001, 0], [.09, 0], [.12, .05], [.115, .14], [.06, .19], [.03, .2], [.001, .2]], 28), m.iron, 0, 0, 0, k); mesh(new THREE.TorusGeometry(.09, .006, 8, 24, Math.PI), m.iron, 0, .17, 0, k); k.position.set(.5, .09, .85); g.add(k); return g;
}
export function stove() {
  const g = G(), m = mats(), c = std({ color: 0x26272a, roughness: .5, metalness: .65 }); for (let i = 0; i < 3; i++) mesh(cyl(.02, .03, .2, 10), c, Math.cos(i * 2.1) * .2, .1, Math.sin(i * 2.1) * .2, g, 0, 0, Math.cos(i * 2.1) * .2);
  mesh(lathe([[.001, .18], [.27, .18], [.29, .22], [.22, .27], [.25, .4], [.33, .6], [.33, .7], [.26, .9], [.23, 1], [.29, 1.03], [.29, 1.07], [.001, 1.09]], 40), c, 0, 0, 0, g); for (const y of [.4, .65, .9]) mesh(new THREE.TorusGeometry(y === .65 ? .337 : .258, .01, 8, 48), m.steel, 0, y, 0, g, Math.PI / 2);
  mesh(rbox(.2, .16, .04, .01), c, 0, .45, .29, g); for (let i = 0; i < 4; i++) mesh(box(.02, .09, .01), new THREE.MeshBasicMaterial({ color: 0xff7a22 }), -.06 + i * .04, .45, .312, g); mesh(cyl(.075, .075, 3.95, 20), c, 0, 3.05, 0, g); const h = halo(0xff7a22, .8, .4); h.position.set(0, .45, .4); g.add(h); mesh(cyl(.5, .5, .02, 40), m.iron, 0, .01, 0, g); const w = G(); for (let i = 0; i < 7; i++) mesh(cyl(.035, .04, .42, 9), masonry('roughboards', .3, 1), .62 + (i % 3) * .08 - (i > 4) * -.04, .05 + Math.floor(i / 3) * .075, 0, w, Math.PI / 2, 0, 0); g.add(w); g.add(contact(1.6, 1.6, .6)); return g;
}
export function clock() {
  const g = G(), m = mats(); mesh(rbox(.46, .42, .28, .01), m.walnut, 0, .21, 0, g); mesh(rbox(.34, 1.05, .22, .01), m.walnut, 0, .94, 0, g); mesh(rbox(.48, .5, .28, .012), m.walnut, 0, 1.71, 0, g); for (const [y, w] of [[.43, .5], [1.45, .5], [1.98, .54]]) mesh(rbox(w, .045, .32, .01), m.walnut, 0, y, 0, g); const s = new THREE.Shape(); s.moveTo(-.25, 0); s.quadraticCurveTo(-.2, .13, -.05, .13); s.lineTo(-.02, .08); s.lineTo(.02, .08); s.lineTo(.05, .13); s.quadraticCurveTo(.2, .13, .25, 0); mesh(new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: false }), m.walnut, 0, 2, .06, g);
  mesh(new THREE.PlaneGeometry(.2, .82), std({ color: 0x0d0a08, roughness: .1 }), 0, .94, .112, g); const f = tex(canvas(256, 256, c => { c.fillStyle = '#efe6cd'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#231c14'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '600 25px Besley, serif'; 'XII I II III IV V VI VII VIII IX X XI'.split(' ').forEach((n, i) => { const a = i * Math.PI / 6 - Math.PI / 2; c.fillText(n, 128 + Math.cos(a) * 96, 128 + Math.sin(a) * 96); }); c.lineWidth = 6; c.strokeStyle = '#231c14'; c.beginPath(); c.moveTo(128, 128); c.lineTo(170, 90); c.moveTo(128, 128); c.lineTo(128, 48); c.stroke(); })); mesh(new THREE.CircleGeometry(.17, 40), std({ map: f, roughness: .5 }), 0, 1.71, .143, g); mesh(new THREE.TorusGeometry(.172, .01, 10, 48), m.brass, 0, 1.71, .143, g);
  const p = G(); p.position.set(0, 1.3, .12); mesh(box(.012, .6, .004), m.brass, 0, -.3, 0, p); mesh(cyl(.055, .055, .012, 32), m.brass, 0, -.62, 0, p, Math.PI / 2); g.add(p); g.userData.update = (t, dt, k, calm) => { p.rotation.z = calm ? 0 : Math.sin(t * Math.PI) * .07; }; return g;
}
export function bookcase(w = 2.2, h = 2.3, seed = 4) {
  const g = G(), m = mats(), r = rng(seed * 13), D = .3; mesh(box(w, h, .02), m.walnut, 0, h / 2, .01, g); for (const s of [-1, 1]) mesh(rbox(.05, h, D, .006), m.walnut, s * w / 2, h / 2, D / 2, g); const n = Math.round(h / .38); for (let i = 0; i <= n; i++) mesh(rbox(w, .035, D, .006), m.walnut, 0, .05 + (h - .07) * i / n, D / 2, g); mesh(rbox(w + .12, .06, D + .06, .01), m.walnut, 0, h, D / 2, g);
  const cols = [0x5b2320, 0x27384a, 0x41512f, 0x7a5a2a, 0x3a2630, 0x8a6b4d, 0x1f2f2c, 0x6b2f1e, 0xa08a5c].map(c => new THREE.Color(c)), M = new THREE.InstancedMesh(box(1, 1, 1), std({ color: 0xffffff, roughness: .75 }), 420), B = new THREE.InstancedMesh(box(1, 1, 1), m.brass, 420), o = new THREE.Object3D(); let k = 0; const room = (h - .07) / n - .035;
  for (let i = 0; i < n; i++) { let x = -w / 2 + .04; const y0 = .068 + (h - .07) * i / n; while (x < w / 2 - .07 && k < 420) { const t = .018 + r() * .032, bh = room * (.66 + r() * .26), d = .16 + r() * .05; if (r() < .05) { x += .06 + r() * .12; continue; } o.position.set(x + t / 2, y0 + bh / 2, D - .035 - d / 2); o.rotation.z = r() < .06 ? -.12 : 0; o.scale.set(t, bh, d); o.updateMatrix(); M.setMatrixAt(k, o.matrix); M.setColorAt(k, cols[r() * 9 | 0].clone().multiplyScalar(.7 + r() * .6)); o.position.y = y0 + bh * .8; o.scale.set(t * .8, .005, d + .002); o.updateMatrix(); B.setMatrixAt(k, o.matrix); k++; x += t + .001; } } M.count = B.count = k; M.castShadow = M.receiveShadow = true; g.add(M, B); return g;
}
export function lockers(n = 5) { const g = G(), c = std({ color: 0x6f7c6c, roughness: .42, metalness: .35 }), m = mats(); for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * .39; mesh(rbox(.38, 1.85, .46, .01), c, x, 1, .23, g); mesh(rbox(.34, 1.76, .012, .004), c, x, 1, .466, g); for (let k = 0; k < 4; k++) for (const y of [1.66, .4]) mesh(box(.2, .008, .004), m.black, x, y - k * .035, .474, g); mesh(box(.018, .12, .02), m.steel, x + .13, 1.05, .48, g); } mesh(box(n * .39, .08, .42), m.black, 0, .04, .23, g); return g; }
export function armchair(color = 0x5c1a1e) {
  const g = G(), m = mats(), v = std({ color, roughness: .82 }), w = m.walnut; mesh(rbox(.72, .2, .66, .07), v, 0, .42, .02, g); mesh(rbox(.74, .66, .17, .08), v, 0, .78, -.3, g, -.16); for (const s of [-1, 1]) { mesh(rbox(.14, .34, .64, .06), v, s * .39, .5, 0, g); mesh(cyl(.07, .07, .62, 24), v, s * .4, .68, .02, g, Math.PI / 2); mesh(new THREE.SphereGeometry(.036, 16, 12), w, s * .4, .68, .335, g).scale.z = .4; for (const z of [-.28, .28]) mesh(lathe([[.001, 0], [.015, 0], [.02, .06], [.034, .2], [.036, .24], [.001, .24]], 16), w, s * .33, 0, z, g); }
  for (let r = 0; r < 2; r++) for (let c = 0; c < 4 - r; c++) mesh(new THREE.SphereGeometry(.012, 10, 8), w, (c - (3 - r) / 2) * .17, .9 - r * .14, -.215 - r * .02, g); mesh(rbox(.78, .06, .66, .02), w, 0, .29, 0, g); g.add(contact(1.4, 1.4, .7)); return g;
}
export function sideTable() { const g = G(), m = mats(); mesh(cyl(.27, .27, .03, 40), m.walnut, 0, .62, 0, g); mesh(lathe([[.03, 0], [.05, .1], [.025, .2], [.04, .4], [.03, .6]], 24), m.walnut, 0, .02, 0, g); mesh(cyl(.17, .2, .03, 32), m.walnut, 0, .02, 0, g); const l = oilLamp(true); l.position.set(-.05, .635, -.05); g.add(l); const b = bookStack(2, 6); b.position.set(.1, .635, .1); b.scale.setScalar(.8); g.add(b); return g; }
// The campus as it stands, laid out after the school's own 2019 campus map (positions approximate)
export const CAMPUS = [['Gymnasium', -1.22, -.62, .3, .3, .16], ['Educational building G1', -.55, -.58, .78, .14, .1], ['Educational building G2', -.17, -.46, .15, .5, .1], ['Administration', -.8, -.36, .27, .17, .11], ['Auditorium', -.21, -.22, .26, .17, .15], ['Vocational building J', .36, -.44, .22, .28, .1], ['Vocational education', .37, -.88, .38, .09, .09], ['Shop and offices', .98, -.44, .18, .22, .09], ['Warehouse', .62, -.02, .13, .17, .1], ['Cafeteria', .08, .1, .36, .13, .1], ['Girls’ dorms', -.82, .3, .42, .4, .09, 1], ['Boys’ dorm E', .08, .42, .42, .22, .09, 1], ['Boys’ dorms C and D', .68, .3, .46, .38, .09, 1]];
export function campus() {
  const g = G(), m = mats(), roof = std({ color: 0x2f7a62, roughness: .42, metalness: .35 }), wall = masonry('block', .6, .25), lawn = std({ color: 0x64813f, roughness: 1 }), road = std({ color: 0x5b5a57, roughness: .95 }), lot = std({ color: 0x77756f, roughness: .95 }); mesh(box(3, .04, 2.1), lawn, 0, .02, 0, g);
  const strip = (x, z, w, d, q = road) => { mesh(box(w, .006, d), q, x, .043, z, g).castShadow = false; }; strip(-1.12, .25, .07, 1.55); strip(0, .82, 2.3, .07); strip(1.17, .2, .07, 1.3); strip(.12, -1, 2.1, .06); strip(1.17, -.72, .07, .5); strip(-.72, -.08, .44, .32, lot); strip(.3, -.07, .4, .28, lot); strip(.85, -.42, .1, .4, lot);
  const hip = (x, z, w, d, h) => { const k = G(); k.position.set(x, .04, z); mesh(box(w, h, d), wall, 0, h / 2, 0, k); const s = Math.min(w, d) / 2 + .02, r = new THREE.BufferGeometry(), a = w / 2 + .025, b = d / 2 + .025, t = s * .55, y = h; const rx = Math.max(.001, a - s), rz = Math.max(.001, b - s), P = [[-a, y, -b], [a, y, -b], [a, y, b], [-a, y, b], [-rx, y + t, -rz], [rx, y + t, -rz], [rx, y + t, rz], [-rx, y + t, rz]], F = [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [4, 7, 6, 5]], v = []; for (const [q, u, e, f] of F) v.push(...P[q], ...P[u], ...P[e], ...P[q], ...P[e], ...P[f]); r.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); r.computeVertexNormals(); mesh(r, roof, 0, 0, 0, k); for (let i = 0, n = Math.floor(w / .05); i < n; i++) for (const e of [1, -1]) { const q = mesh(new THREE.PlaneGeometry(.018, .035), m.black, -w / 2 + (i + .5) * w / n, h * .52, e * (d / 2 + .001), k, 0, e < 0 ? Math.PI : 0); q.castShadow = false; } g.add(k); };
  for (const [, x, z, w, d, h, wings] of CAMPUS) if (wings) { hip(x - w * .2, z - d * .28, w * .6, .1, h); hip(x + w * .08, z, .1, d, h); hip(x - w * .14, z + d * .3, w * .56, .1, h); } else hip(x, z, w, d, h);
  const r = rng(12), T = []; while (T.length < 70) { const x = (r() - .5) * 2.85, z = (r() - .5) * 1.95; if (CAMPUS.every(([, a, b, w, d]) => Math.abs(x - a) > w / 2 + .07 || Math.abs(z - b) > d / 2 + .07) && Math.abs(x + 1.12) > .08 && Math.abs(z - .82) > .08 && Math.abs(x - 1.17) > .08 && Math.abs(z + 1) > .07 && !(x > -.98 && x < -.46 && Math.abs(z + .08) < .2)) T.push([x, z, .7 + r() * .7]); }
  const tk = new THREE.InstancedMesh(cyl(.004, .006, .16, 6), m.soil, 70), tp = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.045, 1), std({ color: 0x3f5c33, roughness: 1, flatShading: true }), 140), o = new THREE.Object3D(); T.forEach(([x, z, s], i) => { o.rotation.set(0, i, 0); o.scale.setScalar(s); o.position.set(x, .04 + .08 * s, z); o.updateMatrix(); tk.setMatrixAt(i, o.matrix); o.scale.set(s, s * .75, s); o.position.y = .04 + .16 * s; o.updateMatrix(); tp.setMatrixAt(i * 2, o.matrix); o.scale.multiplyScalar(.65); o.position.y += .035 * s; o.updateMatrix(); tp.setMatrixAt(i * 2 + 1, o.matrix); }); tk.castShadow = tp.castShadow = true; g.add(tk, tp); return g;
}
