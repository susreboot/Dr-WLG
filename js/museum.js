// Builds the galleries from content.js. Every room is made of the materials of its own time.
// Light on walls, floors and ceilings is computed once per vertex, with its main direction, so the
// relief in each material (brick joints, board gaps, log bark) still catches the light per pixel.
import * as THREE from 'three';
import { mergeGeometries } from './../vendor/three/BufferGeometryUtils.js';
import { Reflector } from './../vendor/three/Reflector.js';
import * as P from './props.js';
import { canvas, tex, wrap, glowTex, viewTex } from './textures.js';

export const HALF = 6.5, TALL = 5, DOOR = 1.75, DOORH = 3.6;
const V = (...a) => new THREE.Vector3(...a), C = c => new THREE.Color(c);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// metres covered by one repeat of each texture, relief strength, shine
const SURF = { oakfloor: [1.35, 1, 1], pinefloor: [1.5, 1.2, .45], walnut: [.9, .8, .8], oak: [.9, .8, .6], beadboard: [1.2, 1.2, .5], siding: [1.6, 1.2, .5], logs: [1.45, 1.3, .25], roughboards: [1.3, 1.2, .2], brick: [1.15, 1.1, .2], block: [1.22, 1, .6], plaster: [2.2, 1, .2], concrete: [2.6, .9, .6], terrazzo: [1.8, .6, 1], marble: [2.4, .6, 1.2], vinyl: [1.22, .8, .9], acoustic: [1.22, 1, .1], fieldstone: [1.7, 1.3, .2], damask: [1.1, .8, .5] };

function bake(geo, room, color) {
  const p = geo.attributes.position, n = geo.attributes.normal, out = new Float32Array(p.count * 3), dirs = new Float32Array(p.count * 3), base = C(color), a = V(), b = V(), d = V(), sum = V();
  for (let i = 0; i < p.count; i++) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(n, i);
    const near = t => .5 + .5 * smooth(0, 1.2, t); let ao = 1;
    if (Math.abs(b.x) < .5) ao *= near(HALF - Math.abs(a.x));
    if (Math.abs(b.y) < .5) ao *= near(a.y) * near(TALL - a.y);
    if (Math.abs(b.z) < .5) ao *= near(Math.min(Math.abs(a.z - room.z0), Math.abs(a.z - room.z1)));
    const am = room.ambient * ao * (.86 + .14 * b.y), ac = room.air; let r = am * ac.r, g = am * ac.g, l = am * ac.b, tot = 0; sum.set(0, 0, 0);
    for (const L of room.lights) {
      let k; if (L.sun) {
        const lam = -L.dir.dot(b); if (lam <= .02) continue; const t = (a.x - L.x) / L.dir.x, y = a.y - L.dir.y * t, z = a.z - L.dir.z * t; k = 0;
        for (const w of L.panes) k += smooth(w.a - .05, w.a + .07, z) * smooth(w.b + .05, w.b - .07, z) * smooth(w.y0 - .05, w.y0 + .07, y) * smooth(w.y1 + .05, w.y1 - .07, y); k *= L.power * lam; d.copy(L.dir);
      } else {
        d.copy(a).sub(L.p); const dist = d.length(); d.divideScalar(dist); const lam = -d.dot(b); if (lam <= 0) continue;
        k = L.power * lam * smooth(L.outer, L.inner, d.dot(L.dir)) / (1 + dist * dist * .09);
      }
      if (k <= 0) continue; r += k * L.color.r; g += k * L.color.g; l += k * L.color.b; tot += k; sum.addScaledVector(d, -k);
    }
    out.set([r * base.r, g * base.g, l * base.b], i * 3); if (tot > 0) { sum.normalize().multiplyScalar(tot / (tot + am)); dirs.set([sum.x, sum.y, sum.z], i * 3); }
  }
  geo.setAttribute('color', new THREE.BufferAttribute(out, 3)); geo.setAttribute('aL', new THREE.BufferAttribute(dirs, 3)); return geo;
}
function spot(from, to, power, wide = .62, color = '#ffe2b8') {
  return { p: from, dir: to.clone().sub(from).normalize(), power, inner: Math.cos(wide * .35), outer: Math.cos(wide), color: C(color) };
}
function surface(map, nmap, [, relief, shine], mirror) {
  const m = new THREE.MeshBasicMaterial({ map, vertexColors: true, side: THREE.DoubleSide });
  m.customProgramCacheKey = () => 'surface' + !!mirror;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { nmap: { value: nmap }, relief: { value: relief }, shine: { value: shine } }); if (mirror) { s.uniforms.refl = { value: mirror.getRenderTarget().texture }; s.uniforms.rm = mirror.material.uniforms.textureMatrix; }
    s.vertexShader = `attribute vec3 aL; varying vec3 vL,wp,wn; ${mirror ? 'uniform mat4 rm; varying vec4 ru;' : ''}\n` + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\nvL=aL; wn=normal; wp=(modelMatrix*vec4(transformed,1.)).xyz; ${mirror ? 'ru=rm*vec4(wp,1.);' : ''}`);
    s.fragmentShader = `uniform sampler2D nmap; uniform float relief,shine; varying vec3 vL,wp,wn; ${mirror ? 'uniform sampler2D refl; varying vec4 ru;' : ''}\n` + s.fragmentShader.replace('#include <opaque_fragment>', `
      vec3 N0=normalize(wn), t3=texture2D(nmap,vMapUv).xyz, ax=abs(N0), vd=normalize(cameraPosition-wp);
      vec3 U=ax.x>.5?vec3(0.,0.,1.):vec3(1.,0.,0.), W=ax.y>.5?vec3(0.,0.,1.):vec3(0.,1.,0.);
      vec2 sl=(t3.xy*2.-1.)*relief; vec3 N=normalize(N0+U*sl.x+W*sl.y); float f=length(vL); vec3 L=vL/max(f,.0001);
      float lam=mix(1.-.22*length(sl), max(dot(N,L),0.)/max(dot(N0,L),.22), f); outgoingLight*=clamp(lam,.12,2.1);
      float ro=clamp(t3.z,.08,1.), pw=mix(260.,5.,sqrt(ro)); outgoingLight+=vColor.rgb*pow(max(dot(N,normalize(L+vd)),0.),pw)*(pw+8.)*.0022*f*shine;
      ${mirror ? `float fr=(.035+.6*pow(1.-max(dot(vd,N0),0.),3.4))*shine*(1.08-ro); vec2 q=ru.xy/ru.w+N.xz*.02; vec3 rc=vec3(0.); for(int i=0;i<9;i++){float k=float(i)-4.; rc+=min(texture2D(refl,q+vec2(sin(k*2.4)*.006,k*.006)*(.25+ro)).rgb,vec3(1.8));} outgoingLight+=rc/9.*fr;` : ''}
      #include <opaque_fragment>`);
  };
  return m;
}
// Dissolve between a historic and a present-day photograph, spreading from the centre in soft grains
function pictureMaterial(thenTex, nowTex, frameAspect, bright) {
  const img = t => t.image.width / t.image.height;
  return new THREE.ShaderMaterial({
    toneMapped: false,
    uniforms: { a: { value: thenTex }, b: { value: nowTex || thenTex }, mixv: { value: 0 }, ra: { value: img(thenTex) / frameAspect }, rb: { value: img(nowTex || thenTex) / frameAspect }, bright: { value: bright } },
    vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D a,b;uniform float mixv,ra,rb,bright;varying vec2 u;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      vec2 cover(float r){vec2 c=u-.5; if(r>1.)c.x/=r; else c.y*=r; return c+.5;}
      void main(){float g=n(u*5.)*.5+n(u*17.)*.3+n(u*60.)*.2; float e=distance(u,vec2(.5))*.55+g*.5;
        float m=smoothstep(e-.09,e+.09,mixv*1.15-.09);
        vec3 col=mix(texture2D(a,cover(ra)).rgb,texture2D(b,cover(rb)).rgb,m); float edge=m*(1.-m)*4.*step(.001,mixv)*step(mixv,.999);
        col+=vec3(1.,.72,.38)*edge*.35; col*=bright*mix(.8,1.06,smoothstep(0.,1.,u.y)); gl_FragColor=vec4(col,1.); #include <colorspace_fragment>
      }`.replace('; #include', ';\n#include'),
  });
}
function frame(w, h, style) {
  const g = new THREE.Group(), m = P.mats(), mat = { walnut: m.walnut, oak: m.oak, black: m.black, steel: m.steel, brass: new THREE.MeshStandardMaterial({ color: 0x9a7436, roughness: .38, metalness: .9 }) }[style], t = style === 'brass' ? .085 : .045, pad = Math.min(.16, h * .1);
  const W = w + pad * 2, H = h + pad * 2;
  P.mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ color: 0xf4f1e9, roughness: 1 }), 0, 0, .012, g).castShadow = false;
  for (const s of [1, -1]) { P.mesh(new THREE.BoxGeometry(W + t * 2, t, .055), mat, 0, s * (H / 2 + t / 2), .02, g); P.mesh(new THREE.BoxGeometry(t, H, .055), mat, s * (W / 2 + t / 2), 0, .02, g); }
  for (const s of [1, -1]) { P.mesh(new THREE.BoxGeometry(w + .02, .008, .006), m.linen, 0, s * (h / 2 + .004), .014, g); P.mesh(new THREE.BoxGeometry(.008, h, .006), m.linen, s * (w / 2 + .004), 0, .014, g); }
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.42, H * 1.5), new THREE.MeshBasicMaterial({ map: glowTex(), color: 0, transparent: true, opacity: .55, depthWrite: false })); sh.position.set(0, -H * .06, .004); g.add(sh);
  g.userData.size = [W + t * 2, H + t * 2]; return g;
}
// Browsers space letters badly at fractions of a pixel, so text set in metres is drawn at 1000 times the size and scaled back
function metres(g) {
  const K = 1000, C = CanvasRenderingContext2D.prototype, font = Object.getOwnPropertyDescriptor(C, 'font');
  Object.defineProperty(g, 'font', { set(v) { font.set.call(g, v.replace(/([\d.]+)px/, (_, n) => n * K + 'px')); }, get() { return font.get.call(g); } });
  g.fillText = (t, x, y) => { g.save(); g.scale(1 / K, 1 / K); C.fillText.call(g, t, x * K, y * K); g.restore(); };
  g.measureText = t => ({ width: C.measureText.call(g, t).width / K }); return g;
}
export function lettering(w, h, draw, px = 200) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex(canvas(w * px, h * px, g => { g.scale(px, px); draw(metres(g)); })), transparent: true, toneMapped: false, depthWrite: false })); m.renderOrder = 1; return m;
}

export async function build(scene, renderer, { rooms, photos }, progress, { small }) {
  const loader = new THREE.TextureLoader(), used = [...new Set(rooms.flatMap(r => r.exhibits.flatMap(e => [e.then, e.now])).filter(k => k && photos[k]))], names = Object.keys(SURF);
  let done = 0; const T = {}, S = {}, total = used.length + names.length * 2, get = (url, set) => loader.loadAsync(url).then(set, () => console.warn('missing', url)).then(() => progress(++done / total));
  const tiled = (t, srgb) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = small ? 4 : 12; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  await Promise.all([...used.map(k => get(photos[k].file, t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; T[k] = t; })), ...names.flatMap(k => [get(`assets/materials/${k}.jpg`, t => { (S[k] ||= [])[0] = tiled(t, true); }), get(`assets/materials/${k}_n.jpg`, t => { (S[k] ||= [])[1] = tiled(t); })])]);
  P.useTimber(S.oak[0], S.walnut[0], S.oak[1], S.walnut[1]);
  const t0 = performance.now(); const pick = [], pictures = [], updates = [], parts = {}, floors = {}; let z = 7;
  for (const r of rooms) { r.z0 = z; r.z1 = z - r.len; r.zc = (r.z0 + r.z1) / 2; z = r.z1; r.group = new THREE.Group(); scene.add(r.group); r.air = C(r.airColor || '#fff6ea'); }

  const place = (r, e) => { // walls: L, R, B (back), F (front); O = on the floor
    const [side, u, y] = e.at, off = r.studs ? .085 : r.wain ? .055 : .01; // clear of the chair rail
    if (side === 'L') return { p: V(-HALF + off, y, r.zc + u), ry: Math.PI / 2 };
    if (side === 'R') return { p: V(HALF - off, y, r.zc + u), ry: -Math.PI / 2 };
    if (side === 'B') return { p: V(u, y, r.z1 + .15 + off), ry: 0 };
    if (side === 'F') return { p: V(u, y, r.z0 - .15 - off), ry: Math.PI };
    return { p: V(u, 0, r.zc + y), ry: e.turn || 0 };
  };
  for (const r of rooms) {
    for (const e of r.exhibits) if (e.then && !T[e.then] && r.spare?.[e.id]) (r.things ||= []).push(r.spare[e.id]);
    r.exhibits = r.exhibits.filter(e => !e.then || T[e.then]); r.lights = [];
    for (const e of r.exhibits) {
      Object.assign(e, place(r, e), { room: r }); const n = V(Math.sin(e.ry), 0, Math.cos(e.ry));
      if (e.at[0] === 'O') { if (!e.over) r.lights.push(spot(V(e.p.x * .8, TALL - .3, e.p.z + .8), e.p.clone().setY(.6), 1.5 * r.spot, .66, r.warm)); }
      else { const f = e.p.clone().addScaledVector(n, 2.1).setY(TALL - .3); r.lights.push(spot(f, e.p.clone().setY(e.p.y - .1), 2.3 * r.spot, .32 + Math.min(.6, (e.w || 1.6) * .17), r.warm)); e.lamp = f; }
    }
    if (r.wall.text) { const p = V(-4.15, 2.4, r.z1 + .15); r.lights.push(spot(p.clone().add(V(0, 2.3, 2.2)), p, 1.8 * r.spot, .8, r.warm)); }
    for (const [x, zz, drop, power, color] of r.pendants?.at.map(([x, zz]) => [x, zz, r.pendants.drop, r.pendants.power, r.pendants.color]) || []) { const p = V(x, TALL - drop, r.zc + zz); r.lights.push(spot(p, p.clone().setY(0), power, r.pendants.kind === 'dome' ? 1.15 : 1.5, color)); if (r.pendants.kind === 'globe') r.lights.push(spot(p, p.clone().setY(TALL), power * .5, 1.5, color)); }
    for (const f of r.glow || []) r.lights.push(spot(V(f[0], f[1], r.zc + f[2]), V(f[3], f[4], r.zc + f[5]), f[6], 1.35, '#ffa257'));
    for (const w of r.windows || []) { const s = w.side === 'L' ? -1 : 1; r.lights.push(spot(V(s * (HALF + .9), w.y1 + .5, r.zc + w.u), V(-s * 1.5, 0, r.zc + w.u), w.power, 1.25, w.color)); if (w.sun) r.lights.push({ sun: true, x: s * HALF, dir: V(-s * .82, -.78, w.slant ?? -.35).normalize(), power: w.sun, color: C(w.sunColor || '#fff0cf'), panes: panes(r, w).map(([a, b, y0, y1]) => ({ a, b, y0, y1 })) }); }
    if (r.troffers) for (const [x, zz] of r.troffers) r.lights.push(spot(V(x, TALL - .02, r.zc + zz), V(x, 0, r.zc + zz), r.trofferPower, 1.45, '#fbfcff'));
    if (r.sky) for (let k = -1; k <= 1; k++) r.lights.push(spot(V(0, TALL + 1, r.zc + k * r.len * .3), V(0, 0, r.zc + k * r.len * .3), r.sky * 2.1, 1.25, '#eaf3ff'));
  }
  function panes(r, w) { const n = w.cols || 1, W = w.w / n; return Array.from({ length: n }, (_, i) => [r.zc + w.u - w.w / 2 + W * i + .05, r.zc + w.u - w.w / 2 + W * (i + 1) - .05, w.y0 + .06, w.y1 - .06]); }

  const add = (r, mat, color, geo, x, y, zz, rx = 0, ry = 0, bucket = parts) => {
    geo.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, 0)).setPosition(x, y, zz)); const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv, k = SURF[mat][0];
    for (let i = 0; i < p.count; i++) { const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i)); uv.setXY(i, (nx > .5 ? p.getZ(i) : p.getX(i)) / k, (ny > .5 ? p.getZ(i) : p.getY(i)) / k); }
    (bucket[mat] ||= []).push(bake(geo, r, color));
  };
  const plane = (w, h, q = 5) => new THREE.PlaneGeometry(w, h, Math.max(1, Math.ceil(w * q)), Math.max(1, Math.ceil(h * q))), bx = (w, h, d) => new THREE.BoxGeometry(w, h, d, Math.ceil(w * 2), Math.ceil(h * 2), Math.ceil(d * 2));
  const WALL = r => ({ L: [u => [-HALF, r.zc + u], Math.PI / 2, 1, 0], R: [u => [HALF, r.zc + u], -Math.PI / 2, -1, 0], B: [u => [u, r.z1 + .15], 0, 0, 1], F: [u => [u, r.z0 - .15], Math.PI, 0, -1] });

  rooms.forEach((r, i) => {
    const L = r.len, last = i === rooms.length - 1, W = WALL(r), g = r.group, m = P.mats(), wl = r.wall, wn = r.wain, trim = r.trim, tm = r.trimMat || 'plaster';
    const sheet = (w, u0, u1, y0, y1, mat, col) => { if (u1 - u0 < .01 || y1 - y0 < .01) return; const [x, zz] = W[w][0]((u0 + u1) / 2); add(r, mat, col, plane(u1 - u0, y1 - y0, r.fine && w === 'R' ? 8 : 5), x, (y0 + y1) / 2, zz, 0, W[w][1]); };
    const face = (w, u0, u1, y0, y1) => { const h = wn?.h || 0; if (h && y0 < h) sheet(w, u0, u1, y0, Math.min(h, y1), wn.mat, wn.color); if (y1 > h) sheet(w, u0, u1, Math.max(h, y0), y1, wl.mat, wl.color); };
    const box = (w, u, y, d, bw, bh, bd, mat = tm, col = trim) => { const [x, zz] = W[w][0](u), nx = W[w][2], nz = W[w][3]; add(r, mat, col, nx ? bx(bd, bh, bw) : bx(bw, bh, bd), x + nx * (d + bd / 2), y, zz + nz * (d + bd / 2)); };
    for (const w of 'LRBF') {
      const ends = w === 'B' && last || w === 'F' && !i, long = w === 'L' || w === 'R', U = long ? L / 2 : HALF;
      const holes = long ? (r.windows || []).filter(k => k.side === w).map(k => ({ a: k.u - k.w / 2, b: k.u + k.w / 2, y0: k.y0, y1: k.y1, k })).sort((a, b) => a.a - b.a) : ends ? [] : [{ a: -DOOR, b: DOOR, y0: 0, y1: DOORH }];
      let u = -U; for (const h of holes) { face(w, u, h.a, 0, TALL); face(w, h.a, h.b, 0, h.y0); face(w, h.a, h.b, h.y1, TALL); u = h.b; } face(w, u, U, 0, TALL);
      const runs = y => { const o = []; let s = -U; for (const h of holes) if (y > h.y0 && y < h.y1) { o.push([s, h.a]); s = h.b; } o.push([s, U]); return o; };
      const strip = (y, h, d, mat, col) => runs(y).forEach(([a, b]) => box(w, (a + b) / 2, y, 0, b - a, h, d, mat, col));
      if (r.base !== 0) strip((r.base || .2) / 2, r.base || .2, .03); if (wn) { strip(wn.h, .07, .05); strip(wn.h - .05, .035, .03); } if (r.crown) { strip(TALL - .07, .14, .13); strip(TALL - .19, .07, .06); } if (r.rail) strip(r.rail, .045, .035);
      if (wn?.panels) for (const [a, b] of runs(.5)) { const n = Math.round((b - a) / wn.panels), s = (b - a) / n, y0 = .32, y1 = wn.h - .16; for (let k = 0; k < n; k++) { const c = a + s * (k + .5), pw = s - .22; for (const y of [y0, y1]) box(w, c, y, 0, pw, .045, .026); for (const e of [-1, 1]) box(w, c + e * pw / 2, (y0 + y1) / 2, 0, .045, y1 - y0, .026); box(w, c, (y0 + y1) / 2, 0, pw - .17, y1 - y0 - .17, .014); } }
      if (r.studs) for (const [a, b] of runs(2)) for (let k = a + .1; k < b; k += r.studs) box(w, k, TALL / 2, 0, .06, TALL, .075, 'siding', trim);
      if (!long && !ends) { // door casing and the thickness of the wall
        for (const s of [-1, 1]) { box(w, s * (DOOR + .09), DOORH / 2, 0, .18, DOORH, .05); const q = w === 'B' ? -1 : 1; add(r, tm, trim, plane(.16, DOORH), s * DOOR, DOORH / 2, (w === 'B' ? r.z1 : r.z0) - q * .075, 0, -s * Math.PI / 2); }
        box(w, 0, DOORH + .1, 0, DOOR * 2 + .44, .2, .06); if (r.crown) box(w, 0, DOORH + .23, 0, DOOR * 2 + .56, .06, .12); add(r, tm, trim, plane(DOOR * 2, .15), 0, DOORH, (w === 'B' ? r.z1 + .075 : r.z0 - .075), Math.PI / 2);
      }
      for (const { a, b, y0, y1, k } of holes) if (k) {
        const c = (a + b) / 2, ww = b - a, hh = y1 - y0, n = k.cols || 1, q = k.rows || 2; for (const s of [-1, 1]) { box(w, s > 0 ? b + .06 : a - .06, (y0 + y1) / 2, 0, .13, hh + .24, .04); box(w, s > 0 ? b - .02 : a + .02, (y0 + y1) / 2, -.26, .04, hh, .27); } box(w, c, y1 + .07, 0, ww + .3, .14, .06); box(w, c, y0 - .04, -.26, ww + .3, .06, .38); box(w, c, y1 - .02, -.26, ww, .04, .27);
        for (let j = 0; j <= n; j++) box(w, a + ww * j / n, (y0 + y1) / 2, -.2, j % n ? .09 : .06, hh, .06); for (let j = 0; j < n; j++) for (let t = 1; t < (k.lites || 1); t++) box(w, a + ww * (j + t / k.lites) / n, (y0 + y1) / 2, -.19, .025, hh, .035); for (let j = 1; j < q; j++) box(w, c, y0 + hh * j / q, -.19, ww, j * 2 === q ? .06 : .025, .04);
        const s = w === 'L' ? -1 : 1, vw = ww + 7, vh = hh + 4, v = new THREE.Mesh(new THREE.PlaneGeometry(vw, vh), new THREE.MeshBasicMaterial({ map: viewTex(k.view, vw / vh), color: C('#ffffff').multiplyScalar(k.bright || 1) })); v.position.set(s * (HALF + 2.6), (y0 + y1) / 2 + .3, r.zc + c); v.rotation.y = -s * Math.PI / 2; g.add(v);
        const gl = new THREE.Mesh(new THREE.PlaneGeometry(ww, hh), m.glass); gl.position.set(s * (HALF + .17), (y0 + y1) / 2, r.zc + c); gl.rotation.y = -s * Math.PI / 2; g.add(gl);
      }
    }
    // Ceilings
    const c = r.ceiling, cw = r.sky ? 4.6 : 0;
    if (cw) {
      for (const s of [-1, 1]) { add(r, c.mat, c.color, plane(HALF - cw / 2, L), s * (HALF + cw / 2) / 2, TALL, r.zc, Math.PI / 2); add(r, c.mat, c.color, plane(cw, 1), 0, TALL, r.zc + s * (L / 2 - .5), Math.PI / 2); add(r, tm, trim, plane(L - 2, .3), s * cw / 2, TALL + .15, r.zc, 0, -s * Math.PI / 2); add(r, tm, trim, plane(cw, .3), 0, TALL + .15, r.zc + s * (L / 2 - 1), 0, s > 0 ? Math.PI : 0); }
      const lay = new THREE.Mesh(new THREE.PlaneGeometry(cw, L - 2), new THREE.MeshBasicMaterial({ color: C('#eef4f8').multiplyScalar(.6 + r.sky * .7) })); lay.rotation.x = Math.PI / 2; lay.position.set(0, TALL + .3, r.zc); g.add(lay);
      for (let k = 1, n = Math.round((L - 2) / 1.2); k < n; k++) add(r, tm, trim, bx(cw, .07, .05), 0, TALL + .22, r.zc - L / 2 + 1 + (L - 2) * k / n); for (let k = 1; k < 4; k++) add(r, tm, trim, bx(.05, .07, L - 2), -cw / 2 + cw * k / 4, TALL + .22, r.zc);
    } else add(r, c.mat, c.color, plane(HALF * 2, L), 0, TALL, r.zc, Math.PI / 2);
    if (c.beams) for (let k = 1, n = Math.round(L / c.beams); k < n; k++) add(r, c.beamMat, c.beamColor || '#ffffff', bx(HALF * 2, c.deep || .24, c.wide || .18), 0, TALL - (c.deep || .24) / 2, r.zc - L / 2 + L * k / n);
    if (c.cross) for (const x of [-3.2, 0, 3.2]) add(r, c.beamMat, c.beamColor || '#ffffff', bx(c.wide || .18, (c.deep || .24) * .9, L), x, TALL - (c.deep || .24) * .45, r.zc);
    for (const [x, zz] of r.troffers || []) { const t = new THREE.Mesh(new THREE.PlaneGeometry(.58, 1.18), new THREE.MeshBasicMaterial({ color: C('#fafcff').multiplyScalar(1.25) })); t.rotation.x = Math.PI / 2; t.position.set(x, TALL - .012, r.zc + zz); g.add(t); }
    // Floor: finer where sunlight falls through a window
    add(r, r.floor.mat, r.floor.color || '#ffffff', plane(HALF * 2, L, r.fine ? 11 : 4), 0, 0, r.zc, -Math.PI / 2, 0, floors);

    for (const [x, zz] of r.pendants?.at || []) { const o = P[r.pendants.kind](r.pendants.drop); o.position.set(x, TALL - r.pendants.drop, r.zc + zz); g.add(o); }
    if (r.track !== false) for (const x of [-1, 1]) P.mesh(new THREE.BoxGeometry(.035, .03, L - 1.2), m.black, x * (HALF - 2.1), TALL - .3, r.zc, g).castShadow = false;
    for (const e of r.exhibits) if (e.lamp && r.track !== false) { const k = new THREE.Group(); k.position.copy(e.lamp).setY(TALL - .4); k.lookAt(e.p.x, e.p.y, e.p.z); P.mesh(new THREE.CylinderGeometry(.045, .055, .18, 20), m.black, 0, 0, 0, k, Math.PI / 2); P.mesh(new THREE.CircleGeometry(.04, 20), new THREE.MeshBasicMaterial({ color: 0xffeccb }), 0, 0, .092, k); k.traverse(o => o.castShadow = false); g.add(k); }
    for (const [make, x, y, zz, ry = 0, sc = 1] of r.things || []) { const o = make(P); o.position.set(x, y, r.zc + zz); o.rotation.y = ry; o.scale.multiplyScalar(sc); g.add(o); if (o.userData.update) updates.push(o.userData.update); }

    if (wl.text) {
      const big = wl.big || r.year; let end = 0;
      const write = q => {
        q.fillStyle = r.ink; q.textBaseline = 'alphabetic'; q.font = '600 1px Besley, serif'; const s = Math.min(1, 4.1 / q.measureText(big).width); q.font = `600 ${s}px Besley, serif`; q.fillText(big, 0, s * .92);
        q.font = '600 .3px Besley, serif'; const y = wrap(q, r.title, .02, s * .92 + .48, 4.1, .35); q.font = '400 .16px "Public Sans", sans-serif'; end = wrap(q, wl.text, .02, y + .04, 4.05, .238);
      };
      write(metres(canvas(8, 8, () => { }).getContext('2d'))); // once unseen, to learn how tall the panel has to be
      const sign = lettering(4.3, end + .05, write, small ? 150 : 240), k = .92, bw = 4.3, bh = end * k + .3, bz = r.z1 + (r.studs ? .24 : .205), top = 3.95;
      if (r.board) { P.mesh(new THREE.BoxGeometry(bw, bh, .035), new THREE.MeshStandardMaterial({ color: r.board, roughness: .9 }), -4.2, top - bh / 2, bz, g); P.mesh(new THREE.BoxGeometry(bw + .07, bh + .07, .025), m.black, -4.2, top - bh / 2, bz - .008, g); sign.scale.setScalar(k); }
      sign.position.set(-4.2 + .02, top - .16 - (end + .05) * k / 2, bz + .022); g.add(sign);
    }
    for (const e of r.exhibits) {
      const k = new THREE.Group(); k.position.copy(e.p); k.rotation.y = e.ry; g.add(k); e.group = k;
      if (e.then) {
        const a = T[e.then], b = e.now && T[e.now], asp = a.image.width / a.image.height, h = e.h || e.w / asp, w = e.w || e.h * asp; e.w = w; e.h = h; const fr = frame(w, h, e.frame || r.frame); k.add(fr); e.size = fr.userData.size;
        const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), pictureMaterial(a, b, w / h, r.pic)); pic.position.z = .0155; k.add(pic); if (b) { e.mix = pic.material.uniforms.mixv; pictures.push(e); }
        const lab = lettering(.62, .3, c => { c.fillStyle = '#f7f5ef'; c.fillRect(0, 0, .62, .3); c.fillStyle = '#1b1b1b'; c.font = '600 .042px Besley, serif'; const y = wrap(c, e.title, .035, .07, .55, .05); c.font = '400 .031px "Public Sans", sans-serif'; c.fillStyle = '#444'; wrap(c, e.date || '', .035, y + .005, .55, .04); }, small ? 260 : 420); lab.material.depthWrite = true; lab.material.color.setScalar(Math.min(1, r.pic)); lab.position.set(e.size[0] / 2 - .31, -e.size[1] / 2 - .24, .012 + (e.off || 0)); if (!e.nolabel) k.add(lab);
        const hit = new THREE.Mesh(new THREE.PlaneGeometry(...e.size), new THREE.MeshBasicMaterial({ visible: false })); hit.position.z = .05; hit.userData.exhibit = e; k.add(hit); pick.push(hit); if (e.off) k.translateZ(e.off);
      } else if (e.make) {
        const o = e.make(P, { lettering, scene, room: r }); k.add(o); e.object = o; if (o.update) updates.push(o.update);
        const bb = new THREE.Box3().setFromObject(k), s = bb.getSize(V()), c = bb.getCenter(V()); e.focus = e.focus ? k.localToWorld(V(...e.focus)) : c; const hs = e.hit || [Math.min(s.x, 4), Math.min(s.y, 3), Math.min(s.z, 4)];
        const hit = new THREE.Mesh(new THREE.BoxGeometry(...hs), new THREE.MeshBasicMaterial({ visible: false })); hit.position.copy(e.hit ? e.focus : c); hit.userData.exhibit = e; g.add(hit); pick.push(hit);
      }
    }
    for (const [x, zz, ry] of r.benches || []) { const b = P.bench(); b.position.set(x, 0, r.zc + zz); b.rotation.y = ry; g.add(b); }
  });
  console.info('built rooms in', Math.round(performance.now() - t0), 'ms', Object.entries(parts).map(([k, v]) => k + ':' + v.length + '/' + v.reduce((a, g) => a + g.attributes.position.count, 0)).join(' '));
  const mirror = small ? null : new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: 1024, textureHeight: 576, clipBias: .002, multisample: 0 }), ground = new THREE.Group(); scene.add(ground);
  if (mirror) { mirror.rotation.x = -Math.PI / 2; mirror.updateMatrixWorld(true); }
  for (const [bucket, home, mir] of [[parts, scene, null], [floors, ground, mirror]]) for (const k in bucket) { const o = new THREE.Mesh(mergeGeometries(bucket[k]), surface(...S[k], SURF[k], mir)); home.add(o); }
  return {
    pick, pictures, updates, end: z, reflect(camera) { if (!mirror) return; ground.visible = false; mirror.onBeforeRender(renderer, scene, camera); ground.visible = true; },
    cull(i) { rooms.forEach((r, k) => { r.group.visible = k >= i - 1 && k <= i + 3; }); }
  };
}
