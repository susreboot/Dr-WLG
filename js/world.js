// Loads the rooms that were modelled and lit in Blender (tools/rooms) and joins them into one row of rooms.
// Every room arrives as geometry, a map of the light on it, a picture of what it reflects, and room.json.
import * as THREE from 'three';
import { GLTFLoader } from './../vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from './../vendor/three/MeshoptDecoder.js';
import { HDRLoader } from './../vendor/three/HDRLoader.js';
import { Reflector } from './../vendor/three/Reflector.js';
import { bake, dissolve, mirror, roomUniforms } from './materials.js';
import { board } from './board.js';

export const DOOR = .6, DOORH = 2.3, WALL = .3;
const V = (...a) => new THREE.Vector3(...a), BASE = 'assets/rooms/', SURF = 'assets/textures/', clamp = THREE.MathUtils.clamp;
const wait = () => new Promise(r => setTimeout(r));

/** Finds out which rooms exist and where they stand. Loads nothing heavy yet. */
export async function openWorld(renderer, scene, { rooms: all, photos, small }) {
  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), hdr = new HDRLoader(), pmrem = new THREE.PMREMGenerator(renderer), aniso = Math.min(small ? 4 : 12, renderer.capabilities.getMaxAnisotropy()), cache = new Map();
  const plans = await Promise.all(all.map(r => fetch(`${BASE}${r.id}/room.json`).then(q => q.ok ? q.json() : null).catch(() => null)));
  const rooms = all.filter((r, i) => plans[i] && Object.assign(r, plans[i], { stand: plans[i].stand })), pick = [], pictures = [], movers = [];
  let z = 0; for (const r of rooms) {
    r.z0 = z; r.z1 = z - r.len; r.zc = (r.z0 + r.z1) / 2; z = r.z1 - WALL; r.top = r.tall * (r.ceiling === 'gable' ? 1.6 : 1); r.exposure ||= 1; r.flick = 1; r.reveal = 0; r.textures = [];
    r.group = new THREE.Group(); r.group.visible = false; scene.add(r.group); r.u = roomUniforms(r); r.place = p => V(p[0], p[1], p[2] + r.zc);
    const seen = (r.exhibits || []).filter(e => r.anchors?.[e.id] && (!e.then || photos[e.then])); r.exhibits = seen;
    for (const e of seen) { const a = r.anchors[e.id]; Object.assign(e, { room: r, p: r.place(a.p), n: V(...(a.n || [0, 0, 1])).normalize(), size: [a.w || 1, a.h || 1], view: a.view && { from: r.place(a.view.from), to: r.place(a.view.to) } }); }
  }

  /* ----- pictures: decoded off the main thread, shared by address ----- */
  let done = 0, total = 0, again = ''; /* a retry needs an address of its own: the browser and three.js both hang a second request onto one that is stuck */ const count = p => { total++; return p.finally(() => done++); };
  async function image(url, { max = 0, flip = false } = {}) {
    let blob; for (let n = 0; !blob; n++) try { const q = await fetch(url + (n ? '?try=r' + n : again)); if (!q.ok) throw Error('missing ' + url); blob = await q.blob(); } catch (e) { if (n > 1) throw e; await new Promise(q => setTimeout(q, 700 * (n * 3 + 1))); } // a line that drops for a moment must not cost a surface
    const o = { imageOrientation: flip ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let b = await createImageBitmap(blob, o);
    if (max && b.width > max) { b.close(); b = await createImageBitmap(blob, { ...o, resizeWidth: max, resizeQuality: 'high' }); } return b;
  }
  function texture(url, { srgb = false, repeat = false, mips = true, ...o } = {}) {
    if (!cache.has(url)) { const p = count(image(url, o)).then(b => {
      const t = new THREE.Texture(b); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = mips ? aniso : 1; t.needsUpdate = true; p.good = true; return t;
    }).catch(e => { console.warn(e.message); if (cache.get(url) === p) cache.delete(url); return null; }); cache.set(url, p); }
    return cache.get(url);
  }
  const surface = (f, srgb) => f ? texture(SURF + f, { srgb, repeat: true, max: small ? 512 : 0 }) : null;

  /* ----- one room ----- */
  async function build(r) {
    const dir = BASE + r.id + '/', names = Object.entries(r.materials || {}), attempt = r.attempt = (r.attempt || 0) + 1, sign = p => Promise.resolve(p).finally(() => { r.moved = performance.now(); }); r.moved = performance.now();
    const [model, light, flame, env, view, ...maps] = await Promise.all([ // sign: this room is getting on
      count(gltf.loadAsync(dir + 'room.glb' + again)), texture(dir + 'light.webp', { mips: false, max: small ? 2048 : 0 }), r.flame ? texture(dir + 'light_flame.webp', { mips: false, max: small ? 2048 : 0 }) : null,
      count(hdr.loadAsync(dir + 'env.hdr' + again)).catch(() => null), r.windows?.length ? texture(dir + 'view.webp', { srgb: true, mips: false, max: small ? 2048 : 0 }) : null,
      ...names.map(([, m]) => Promise.all([surface(m.d, true), surface(m.n), surface(m.r)]).then(([d, n, r]) => ({ d, n, r })))].map(sign));
    if (r.built) { while (!r.ready && !r.failed) await new Promise(q => setTimeout(q, 200)); return; } if (!light || r.flame && !flame) throw Error('no light for ' + r.id); r.built = attempt; // of two attempts the faster one builds the room
    r.textures = [light, flame, view].filter(Boolean); r.u.uLight.value = light; r.u.uFlame.value = flame || light; aim(r);
    if (env) { tame(env, r); env.mapping = THREE.EquirectangularReflectionMapping; r.env = pmrem.fromEquirectangular(env).texture; env.dispose(); }
    await wait();
    const made = new Map(), root = model.scene; root.updateMatrixWorld(true); const meshes = []; root.traverse(o => { if (o.isMesh) meshes.push(o); });
    const day = read(light), night = read(flame), grid = sampler(r, meshes, day, night); r.u.uMean.value.set(usual(day, r.lightScale), night ? usual(night, r.flameScale) : 0); await wait();
    const material = (name, kind) => {
      const key = name + kind; if (made.has(key)) return made.get(key); const i = names.findIndex(([n]) => n === name), s = names[i]?.[1] || (console.warn(r.id, 'has no material', name), {}), t = maps[i] || {}, floor = s.mirror ?? (/floor|terrazzo|marble|vinyl|tile|lino/i.test(name) && !/oak|wood|pine|plank|board|hearth|ceiling/i.test(name) ? 1 : 0); // worn boards are too rough to mirror anything
     
      const m = new THREE.MeshStandardMaterial({ map: t.d, normalMap: t.n, roughnessMap: t.r, metalnessMap: s.metal && !s.glass ? t.r : null, roughness: s.rough ?? 1, metalness: s.glass ? 0 : s.metal ?? 0, alphaTest: s.alphaTest || 0, side: s.double ? THREE.DoubleSide : THREE.FrontSide, envMap: r.env || null });
      if (s.d && !t.d) m.color.setRGB(.3, .25, .2); // its picture never came: a plain wood brown is missed less than a white hole
      if (s.color) m.color.setRGB(...s.color); if (s.emissive) m.emissive.setRGB(...s.emissive); m.normalScale.set(s.normalScale ?? 1, -(s.normalScale ?? 1)); /* v runs downwards here, green in a normal map means up */ if (s.glass) m.color.setRGB(0, 0, 0);
      bake(m, kind, r.u, {}, { flame: !!r.flame, mirrored: !small && floor > 0 && kind === 'LM', cubic: !small, glass: s.glass ? s.double ? 'round' : 'flat' : false }); m.userData.floor = floor > 0 && !s.glass; made.set(key, m); m.name = name; return m;
    };
    for (const o of meshes) {
      const g = o.geometry, at = g.attributes, named = up(o, /^(lm|vx)/)?.[1], kind = named === 'lm' || !at.color && at.uv1 ? 'LM' : 'VX'; o.userData.kind = kind;
      for (const [from, to] of [['uv1', 'bakeUv'], ['color', 'bake0'], ['color_1', 'bake1']]) if (at[from]) { g.setAttribute(to, at[from]); g.deleteAttribute(from); }
      if (kind === 'VX') for (const k of r.flame ? ['bake0', 'bake1'] : ['bake0']) if (!g.attributes[k]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(k === 'bake0' ? .7 : 0), 3));
      const name = o.material.name; if (kind === 'VX' && g.index && /_nor_gl/.test(r.materials[name]?.n)) g.computeTangents(); /* scanned furniture has its rounded edges in the normal map, which needs smooth tangents */ o.material.dispose(); o.material = material(name, kind); if (kind === 'LM' && o.material.userData.floor && !r.shiny) { const p = at.position, n = at.normal; for (let i = 0; i < p.count; i += 3) if (n.getY(i) > .9 && Math.abs(p.getY(i)) < .03) { r.shiny = true; break; } } o.renderOrder = o.material.transparent ? 2 : 0; if (o.material.transparent) r.glazed ||= !/lamp|chimney|globe|vitrine|bottle|frame/i.test(name);
    }
    root.traverse(o => { const m = /^move_([a-z]+)/i.exec(o.name); if (m) movers.push(mover(r, o, m[1].toLowerCase())); });
    root.position.z = r.zc; r.group.add(root);
    if (view) windows(r, view);
    for (const e of r.exhibits) await hang(r, e, grid);
    await warm(r); r.ready = true; r.group.visible = true;
  }
  const up = (o, re) => { for (; o; o = o.parent) { const m = re.exec(o.name || o.geometry?.name || ''); if (m) return m; } return null; };

  // The strongest windows and flames tell the materials where light comes from
  function aim(r) {
    const best = a => a.sort((x, y) => y.w - x.w).slice(0, 4), win = best((r.windows || []).map(w => V(...w.p).add(V(...w.n).multiplyScalar(-.2)).toArray().concat(w.w * w.h * (r.sun ? 3 : 1))).map(a => new THREE.Vector4(a[0], a[1], a[2] + r.zc, a[3])));
    if (!win.length) win.push(new THREE.Vector4(0, r.tall, r.zc, 1)); const fire = best((r.flames || []).map(f => new THREE.Vector4(f.p[0], f.p[1] + f.size * .5, f.p[2] + r.zc, { fire: 6, stove: 3, candle: .6 }[f.kind] || 1.5)));
    win.forEach((v, i) => r.u.uWin.value[i].copy(v)); fire.forEach((v, i) => r.u.uFire.value[i].copy(v));
  }
  // Windows are hundreds of times brighter than the walls. Blurred for rough surfaces they would lie over everything like milk.
  function tame(t, r) { const d = t.image.data, half = t.type === THREE.HalfFloatType, get = half ? THREE.DataUtils.fromHalfFloat : x => x, put = half ? THREE.DataUtils.toHalfFloat : x => x, top = 2.4 / r.exposure; for (let i = 0; i < d.length; i += 4) { const a = get(d[i]), b = get(d[i + 1]), c = get(d[i + 2]), m = Math.max(a, b, c); if (m > top) { const k = top * (1 + Math.log2(m / top) * .25) / m; d[i] = put(a * k); d[i + 1] = put(b * k); d[i + 2] = put(c * k); } } }
  // Lightmaps on the main thread, small, to look up a few values
  const read = t => { if (!t) return null; const w = Math.min(1024, t.image.width), h = Math.round(w * t.image.height / t.image.width), c = new OffscreenCanvas(w, h).getContext('2d', { willReadFrequently: true }); c.drawImage(t.image, 0, 0, w, h); return { w, h, d: c.getImageData(0, 0, w, h).data }; };
  const usual = (m, scale) => { let s = 0, n = 0; if (m) for (let i = 0; i < m.d.length; i += 52) { const v = (m.d[i + 1] / 255) ** 2; if (v > 1e-5) { s += Math.log(v); n++; } } return Math.max(.0005, n ? Math.exp(s / n) * scale : .1); }; // the light on an ordinary spot in the room

  // Pictures hang after the bake. They take their light from the wall or mount right behind them.
  function sampler(r, meshes, day, night) {
    const tris = new Map(r.exhibits.filter(e => e.then || e.board).map(e => [e, []])); if (!tris.size) return () => null;
    const zones = [...tris].map(([e, list]) => { const a = r.anchors[e.id], c = V(...a.p), w = a.w / 2, b = new THREE.Box3().setFromCenterAndSize(c, V(Math.abs(e.n.z) * w * 2 + .2, a.h, Math.abs(e.n.x) * w * 2 + .2)); return { b, list }; }), p = [V(), V(), V()], box = new THREE.Box3();
    for (const o of meshes) {
      const at = o.geometry.attributes, ix = o.geometry.index, n = ix ? ix.count : at.position.count, pos = new Float32Array(at.position.count * 3), v = V(); for (let i = 0; i < at.position.count; i++) v.fromBufferAttribute(at.position, i).applyMatrix4(o.matrixWorld).toArray(pos, i * 3);
      box.setFromArray(pos); const near = zones.filter(k => k.b.intersectsBox(box)); if (!near.length) continue;
      for (let i = 0; i < n; i += 3) { const id = [0, 1, 2].map(k => ix ? ix.getX(i + k) : i + k); id.forEach((k, j) => p[j].fromArray(pos, k * 3)); box.setFromPoints(p); for (const k of near) if (k.b.intersectsBox(box)) k.list.push({ t: p.map(q => q.clone()), id, at }); }
    }
    const ray = new THREE.Ray(), hit = V(), bc = V(), at2 = new THREE.Vector2();
    const decode = (map, u, v, s) => { if (!map) return [0, 0, 0]; const x = clamp(u * map.w | 0, 0, map.w - 1), y = clamp(v * map.h | 0, 0, map.h - 1), i = (y * map.w + x) * 4; return [0, 1, 2].map(k => (map.d[i + k] / 255) ** 2 * s); };
    const vert = (a, id, s) => a ? [0, 1, 2].map(k => (a.getComponent(id[0], k) * bc.x + a.getComponent(id[1], k) * bc.y + a.getComponent(id[2], k) * bc.z) ** 2 * s) : [0, 0, 0];
    return (e, nx, ny) => { // a small picture of the light falling on the exhibit, for the day and for the flames
      const a = r.anchors[e.id], list = tris.get(e), side = V(e.n.z, 0, -e.n.x), lum = c => c[0][1] + c[1][1], out = [new Uint16Array(nx * ny * 4), new Uint16Array(nx * ny * 4)];
      const look = (u, v) => { // u, v: metres from the middle of the picture
        ray.origin.set(...a.p).addScaledVector(e.n, .06).addScaledVector(side, u); ray.origin.y += v; ray.direction.copy(e.n).negate(); let best = .5, got = null, w = null;
        for (const q of list) if (ray.intersectTriangle(...q.t, true, hit)) { const d = hit.distanceTo(ray.origin); if (d < best) { best = d; got = q; w = THREE.Triangle.getBarycoord(hit, ...q.t, bc).clone(); } }
        if (!got) return null; bc.copy(w); const uv = got.at.bakeUv; if (!uv) return [vert(got.at.bake0, got.id, r.lightScale), vert(got.at.bake1, got.id, r.flameScale || 0)];
        at2.set(0, 0); got.id.forEach((k, n) => { const x = bc.getComponent(n); at2.x += uv.getX(k) * x; at2.y += uv.getY(k) * x; }); return [decode(day, at2.x, at2.y, r.lightScale), decode(night, at2.x, at2.y, r.flameScale)];
      };
      // Under the picture itself the bake is dark, so the light is taken from the mount around it and drawn across
      const W = a.w / 2, H = a.h / 2, o = .025, m = r.u.uMean.value.x + r.u.uMean.value.y, or = c => c && lum(c) > 1e-5 ? c : null;
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const x = ((i + .5) / nx - .5) * a.w, y = ((j + .5) / ny - .5) * a.h, rim = [[-W - o, y, x + W], [W + o, y, W - x], [x, H + o, H - y], [x, -H - o, y + H]].map(([u, v, d]) => [or(look(u, v)), 1 / (d + .05)]).filter(q => q[0]), sum = rim.reduce((s, q) => s + q[1], 0), here = or(look(x, y));
        let c = sum ? [0, 1].map(n => [0, 1, 2].map(k => rim.reduce((s, q) => s + q[0][n][k] * q[1], 0) / sum)) : here || [[m, m, m], [0, 0, 0]]; if (here && lum(here) > lum(c) * .4) c = here;
        out.forEach((d, n) => d.set([...c[n], 1].map(THREE.DataUtils.toHalfFloat), (j * nx + i) * 4));
      }
      return out.map(d => { const t = new THREE.DataTexture(d, nx, ny, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; });
    };
  }

  // World positions of what visitors can open; photographs go into their frames, chalk onto the board
  async function hang(r, e, grid) {
    const a = r.anchors[e.id], k = new THREE.Group(); k.position.copy(e.p); k.rotation.y = Math.atan2(e.n.x, e.n.z); r.group.add(k); e.group = k; e.object = k;
    if (e.then || e.board) {
      const [day, fire] = grid(e, e.board ? 8 : 5, 4), own = { uLight: { value: day }, uFlame: { value: fire }, uGloss: { value: .15 } }; let m, face = new THREE.PlaneGeometry(a.w, a.h);
      if (e.then) {
        const [t, n] = await Promise.all([e.then, e.now].map(q => q && photos[q] ? texture(photos[q].file, { srgb: true, flip: true }) : null)); if (!t) return void (r.exhibits = r.exhibits.filter(q => q !== e), r.group.remove(k));
        m = bake(new THREE.MeshStandardMaterial({ roughness: .09, envMap: r.env || null }), 'GRID', r.u, own, { flame: !!r.flame }); for (const q of [t, n]) if (q) { q.anisotropy = Math.min(small ? 8 : 16, renderer.capabilities.getMaxAnisotropy()); r.textures.push(q); } const mix = dissolve(m, t, n, a.w, a.h); if (n) { e.mix = mix; pictures.push(e); }
      } else { const b = board(a.w, a.h, small); Object.assign(k.userData, b); m = bake(new THREE.MeshStandardMaterial({ map: b.texture, roughness: 1, transparent: true, depthWrite: false, envMap: r.env || null }), 'GRID', r.u, own, { flame: !!r.flame }); movers.push({ r, update: b.update }); }
      const s = new THREE.Mesh(face, m); s.position.z = .002; s.renderOrder = 1; k.add(s); k.userData.face = s;
    }
    const solid = a.hit, hit = new THREE.Mesh(solid ? new THREE.BoxGeometry(...solid) : new THREE.BoxGeometry(a.w + .14, a.h + .14, .06), new THREE.MeshBasicMaterial({ visible: false })); hit.userData.exhibit = e;
    if (solid) { hit.position.copy(e.p); r.group.add(hit); } else k.add(hit); pick.push(hit);
  }

  /* ----- what is outside: the picture is pinned to a far sphere, so it shifts as the visitor walks ----- */
  function windows(r, view) {
    const pos = [], day = !!r.sun, c = V(), n = V(), u = V(); for (const w of r.windows) { n.set(...w.n); u.set(n.z, 0, -n.x); c.set(...w.p).addScaledVector(n, -.42); const a = w.w / 2 + 1.1, b = w.h / 2 + 1.1; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) pos.push(...c.clone().addScaledVector(u, i * a).setY(Math.max(Math.min(.3, w.p[1] - w.h / 2), c.y + j * b)).toArray()); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
    const m = new THREE.ShaderMaterial({ uniforms: { hole: { value: r.windows.map(w => new THREE.Vector4(w.p[0], w.p[1], w.p[2] + r.zc, w.w / 2 + .05)) }, wall: { value: r.windows.map(w => V(w.n[0], w.h / 2 + .05, w.n[2])) }, map: { value: view }, gain: { value: (r.viewGain ?? (day ? 1.9 : .55)) / r.exposure }, zc: { value: r.zc }, top: r.u.uTop, day: { value: day ? 1 : 0 } }, vertexShader: 'varying vec3 w; void main() { vec4 p = modelMatrix * vec4( position, 1. ); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
      fragmentShader: `uniform sampler2D map; uniform float gain, zc, day, top; uniform vec4 hole[${r.windows.length}]; uniform vec3 wall[${r.windows.length}]; varying vec3 w;
        // seen through a window, or through a hairline gap between two logs?
        bool open( vec3 e, vec3 d ) { for ( int i = 0; i < ${r.windows.length}; i ++ ) { vec3 n = vec3( wall[i].x, 0., wall[i].z ), a = hole[i].xyz - e; float k = dot( d, n ); if ( k > -1e-4 ) continue; a = d * dot( a, n ) / k - a; if ( abs( a.y ) < wall[i].y && abs( dot( a, vec3( n.z, 0., - n.x ) ) ) < hole[i].w ) return true; } return false; }
        void main() { if ( ! open( cameraPosition, w - cameraPosition ) ) discard; vec3 o = cameraPosition - vec3( 0., 1.5, zc ), d = normalize( w - cameraPosition ); float b = dot( o, d ), t = - b + sqrt( b * b - dot( o, o ) + 1600. ); vec3 q = normalize( o + d * t );
          vec3 c = textureLod( map, vec2( atan( q.z, q.x ) * .15915494 + .5, .5 - asin( clamp( q.y, -1., 1. ) ) * .31830989 ), 0. ).rgb;
          c /= mix( vec3( 1. ), 1.12 - c, day ); gl_FragColor = vec4( min( c * gain, vec3( top ) ), 1. ); }` }); // the picture was printed for paper; give the sky its brilliance back
    const o = new THREE.Mesh(g, m); o.position.z = r.zc; r.group.add(o);
    if (!r.glazed) for (const w of r.windows) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w.w, w.h), pane(r)); p.position.set(w.p[0] - w.n[0] * .1, w.p[1], w.p[2] - w.n[2] * .1 + r.zc); p.rotation.y = Math.atan2(w.n[0], w.n[2]); p.renderOrder = 2; r.group.add(p); }
  }
  const pane = r => r.pane ||= bake(new THREE.MeshStandardMaterial({ color: 0, roughness: .02, envMap: r.env || null }), 'GRID', r.u, {}, { glass: true });

  /* ----- moving parts ----- */
  function mover(r, o, name) {
    const box = new THREE.Box3().setFromObject(o), s = box.getSize(V()), set = r.move?.[o.name.replace(/^move_/, '')] || r.move?.[name] || {}, thin = Math.min(s.x, s.y, s.z), base = o.quaternion.clone(), q = new THREE.Quaternion(), e = r.exhibits.find(k => k.id === 'bell');
    const side = s.x <= s.z ? V(1, 0, 0) : V(0, 0, 1), axis = set.axis ? V(...set.axis).normalize() : /prop|fan/.test(name) ? (thin === s.x ? V(1, 0, 0) : thin === s.y ? V(0, 1, 0) : V(0, 0, 1)) : /bell|clapper/.test(name) ? (s.x >= s.z ? V(1, 0, 0) : V(0, 0, 1)) : side;
    if (o.parent) { const w = o.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); axis.applyQuaternion(w); } const turn = a => o.quaternion.copy(q.setFromAxisAngle(axis, a)).multiply(base); let a = 0;
    return { r, update(t, dt, calm, beat) {
      if (name === 'pendulum') { if (!calm) turn(Math.sin((beat ?? t) * Math.PI / (set.beat || 1)) * (set.amp || .055)); } else if (/prop|fan/.test(name)) { if (!calm) turn(a += dt * (set.speed || 1.6)); }
      else if (/bell|clapper/.test(name) && e?.object) { const u = e.object.userData, late = name === 'clapper' ? .9 : 0; turn(Math.sin((u.phase || 0) - late) * (u.swing || 0) ** 1.5 * (set.amp || (late ? .5 : .32))); }
      else if (/curtain|cloth/.test(name) && !calm) turn(Math.sin(t * .7) * .006);
    } };
  }

  /* ----- order of loading, warm-up, doors ----- */
  let target = null, camera = null; const jobs = new Map();
  async function warm(r) { // shaders and pictures go to the graphics card before the room is shown
    const old = renderer.getRenderTarget(); if (target) renderer.setRenderTarget(target); r.group.visible = true; const p = renderer.compileAsync(r.group, camera, scene).catch(() => { }); r.group.visible = false; renderer.setRenderTarget(old); await p;
    const seen = new Set(); r.group.traverse(o => { const m = o.material; if (m) for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) seen.add(m[k]); }); r.all = new Set([...r.textures, ...seen]); await upload(r); await chop(r);
  }
  // A mesh holds everything in the room that shares a material. Where its parts are, in boxes of about half a metre, tells whether any of it is in sight.
  async function chop(r) {
    r.group.updateMatrixWorld(true); const list = []; r.group.traverse(o => { let fixed = o.isMesh && o.material.visible; for (let q = o; q && fixed; q = q.parent) if (/move_/i.test(q.name)) fixed = false; if (fixed) list.push(o); });
    const c = V(); r.parts = []; for (const o of list) {
      const at = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : at.count, cells = new Map();
      for (let i = 0; i < n; i += 3) { const p = [0, 1, 2].map(k => new THREE.Vector3().fromBufferAttribute(at, ix ? ix.getX(i + k) : i + k).applyMatrix4(o.matrixWorld)); c.copy(p[0]).add(p[1]).add(p[2]).multiplyScalar(1 / 1.8).floor(); const key = c.x + ',' + c.y + ',' + c.z; let b = cells.get(key); if (!b) cells.set(key, b = new THREE.Box3()); for (const q of p) b.expandByPoint(q); }
      r.parts.push({ o, boxes: [...cells.values()].map(b => b.expandByScalar(.01)) }); await wait();
    }
  }
  async function upload(r) { for (const t of r.all) { renderer.initTexture(t); await wait(); } }
  // All rooms together need some 2 GB on the graphics card. Rooms out of sight give theirs back and fetch it again, behind a dark doorway, before anyone gets there.
  const wake = r => r.waking ||= upload(r).then(() => { r.asleep = false; r.seen = performance.now(); r.waking = null; });
  function doze(here) {
    const now = performance.now();
    rooms.forEach((r, i) => {
      if (!r.all || !r.ready) return; if (Math.abs(i - here) < 2 || r.group.visible || r.wanted || !r.seen) r.seen = now;
      if (r.asleep) { if (Math.abs(i - here) < 2 || r.wanted) wake(r); } else if (now - r.seen > 5000) { r.asleep = true; const used = new Set(rooms.flatMap(q => q !== r && q.all && (!q.asleep || q.waking) ? [...q.all] : [])); for (const t of r.all) if (!used.has(t)) t.dispose(); }
      r.wanted = false;
    });
  }
  const load = r => { if (!jobs.has(r)) { const p = build(r), n = r.attempt; jobs.set(r, p.catch(e => { console.error(r.id, e); if (n === (r.built || r.attempt)) r.failed = !r.ready; })); } return jobs.get(r); };
  const stalled = r => performance.now() - r.moved > 8000;
  /** For a visitor who has waited long: fetch again what failed or got stuck. A load that is merely slow goes on. */
  function retry(r) {
    if (r.ready) { if (r.asleep) wake(r); return; } if (r.built || !r.failed && !stalled(r)) return;
    for (const [url, p] of cache) if (!p.good) cache.delete(url); r.failed = false; again = '?try=' + (r.attempt + 1); jobs.delete(r); load(r); again = '';
  }
  const dark = (z, mat) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(DOOR * 2 + .1, DOORH + .1), mat); m.position.set(0, DOORH / 2, z); m.renderOrder = 3; scene.add(m); return m; }, ink = () => new THREE.MeshBasicMaterial({ color: 0x060504, side: THREE.DoubleSide, transparent: true });
  const veils = rooms.slice(0, -1).map(r => dark(r.z1 - WALL / 2, ink())); // between rooms, until the next one is there
  for (const [r, z, s] of rooms.length ? [[rooms[0], rooms[0].z0, 1], [rooms.at(-1), rooms.at(-1).z1, -1]] : []) if (!r.windows?.some(w => Math.abs(w.p[0]) < 1 && Math.abs(w.p[2] + r.zc - z) < .4)) dark(z + s * .12, new THREE.MeshBasicMaterial({ color: 0x060504, side: THREE.DoubleSide })); // nothing beyond the first and the last door, unless they are glazed

  /* ----- which rooms can be seen through the doorways ----- */
  const c4 = new THREE.Vector4(), vp = new THREE.Matrix4(), frame = (z, cam) => { let x0 = 1, x1 = -1, y0 = 1, y1 = -1, back = 0; for (const x of [-DOOR, DOOR]) for (const y of [0, DOORH]) { c4.set(x, y, z, 1).applyMatrix4(vp); if (c4.w < .05) { back++; continue; } const a = c4.x / c4.w, b = c4.y / c4.w; x0 = Math.min(x0, a); x1 = Math.max(x1, a); y0 = Math.min(y0, b); y1 = Math.max(y1, b); } return back === 4 ? [1, -1, 1, -1] : back ? [-1, 1, -1, 1] : [x0, x1, y0, y1]; }; // wholly behind the camera: nothing to see; partly: anything
  // Draw only what lies behind the part of the screen that the doorways leave open
  const crop = new THREE.Matrix4(), cone = new THREE.Frustum();
  function look(r, [x0, x1, y0, y1]) {
    // a few pixels to spare at the edges
    x0 -= .012; x1 += .012; y0 -= .012; y1 += .012; const sx = 2 / (x1 - x0), sy = 2 / (y1 - y0); crop.set(sx, 0, 0, -(x0 + x1) / 2 * sx, 0, sy, 0, -(y0 + y1) / 2 * sy, 0, 0, 1, 0, 0, 0, 0, 1).multiply(vp); cone.setFromProjectionMatrix(crop);
    for (const { o, boxes } of r.parts) o.visible = boxes.some(b => cone.intersectsBox(b));
  }
  // Behind an open picture: a face seen edge-on (a stud in the wall) races away in depth within one pixel, and part of it lands in front as a thin line.
  // Such faces are pushed back by their own slope. Only then, since it costs mouldings their finest highlights.
  function behind(r, on) { for (const { o: { material: m } } of r.parts || []) if (m.defines && !('BK_GRID' in m.defines) && !/mount|frame/i.test(m.name)) { m.polygonOffset = on; m.polygonOffsetFactor = 1; } }
  function cull(cam, here) {
    vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const show = new Map([[here, [-1, 1, -1, 1]]]);
    for (const s of [1, -1]) { let w = [-1, 1, -1, 1]; for (let i = here; rooms[i + s]; i += s) { const zs = s > 0 ? [rooms[i].z1, rooms[i].z1 - WALL] : [rooms[i].z0, rooms[i].z0 + WALL]; for (const z of zs) { const f = frame(z, cam); w = [Math.max(w[0], f[0]), Math.min(w[1], f[1]), Math.max(w[2], f[2]), Math.min(w[3], f[3])]; } if (w[0] >= w[1] || w[2] >= w[3]) break; const v = veils[Math.min(i, i + s)]; if (rooms[i + s].asleep) rooms[i + s].wanted = true; if (!rooms[i + s].ready || rooms[i + s].asleep || v.visible && v.material.opacity >= 1) break; show.set(i + s, w); } }
    rooms.forEach((r, i) => { r.group.visible = !!r.ready && show.has(i); if (r.group.visible && r.parts) look(r, show.get(i)); }); return show;
  }

  /* ----- polished floors ----- */
  const glassFloor = small ? null : new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: 960, textureHeight: 540, clipBias: .002, multisample: 0 }), inv = new THREE.Matrix4();
  if (glassFloor) { glassFloor.rotation.x = -Math.PI / 2; glassFloor.updateMatrixWorld(true); inv.copy(glassFloor.matrixWorld).invert(); const t = glassFloor.getRenderTarget().texture; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; mirror.map.value = t; }

  return {
    rooms, pick, pictures, retry, stalled, load: r => load(r).then(() => r.asleep ? wake(r) : null), start: first => { const n = rooms.length, order = [...rooms.keys()].sort((a, b) => (Math.abs(a - first) - Math.abs(b - first)) || b - a); return order.slice(0, Math.min(2, n)).map(i => rooms[i]); },
    async rest(from, busy) { while (rooms.some(r => !jobs.has(r))) { while (busy()) await new Promise(q => setTimeout(q, 300)); /* first the room a visitor waits for */ const at = from(), next = rooms.map((r, i) => [r, i > at ? i - at : (at - i) * 2 + 1]).filter(([r]) => !jobs.has(r)).sort((a, b) => a[1] - b[1])[0]; await Promise.race([load(next[0]), new Promise(q => setTimeout(q, 60000))]); /* one that hangs must not keep the others */ await new Promise(q => setTimeout(q, small ? 400 : 120)); } },
    get progress() { return total ? done / total : 0; }, setup(rt, cam) { target = rt; camera = cam; },
    cull, reflect(cam, r, on) { mirror.on.value = 0; if (!glassFloor || !on || !r.shiny) return; mirror.map.value = null; const seen = rooms.filter(q => q !== r && q.group.visible); for (const q of seen) q.group.visible = false; const away = (r.parts || []).filter(q => !q.o.visible); for (const q of away) q.o.visible = true; /* the mirror looks from below and sees other things */ glassFloor.onBeforeRender(renderer, scene, cam); for (const q of seen) q.group.visible = true; for (const q of away) q.o.visible = false; mirror.map.value = glassFloor.getRenderTarget().texture; mirror.matrix.value.copy(glassFloor.material.uniforms.textureMatrix.value).multiply(inv); mirror.on.value = 1; },
    mirrorSize(w, h) { glassFloor?.getRenderTarget().setSize(w, h); },
    update(t, dt, calm, here, beat, lit) {
      for (const m of movers) if (m.r.group.visible) m.update(t, dt, calm, m.r === rooms[here] ? beat : null); for (const r of rooms) r.u.uFlick.value = r.flick;
      const u = rooms[here].exhibits.find(e => e.id === 'bell')?.object?.userData; if (u?.swing) { u.phase = (u.phase || 0) + dt * 9; u.swing = Math.max(0, u.swing - dt * .28); if (!u.swing) u.phase = 0; }
      veils.forEach((v, i) => { const open = rooms[i].ready && rooms[i + 1].ready && !rooms[i].asleep && !rooms[i + 1].asleep; if (!open) v.material.opacity = 1; else v.material.opacity = Math.max(0, v.material.opacity - dt / .9); v.visible = v.material.opacity > 0; });
      for (const r of rooms) { // the lamp over an open photograph: it sinks before it moves to the next one
        const l = r.u.uLamp.value, e = lit?.room === r && lit.then ? lit : null; if (e && l.w <= 0) { behind(r, true); r.lampAt = e; l.set(e.p.x, e.p.y, e.p.z, 1e-4); r.u.uLampAt.value.set(e.n.x, e.n.z, e.size[0] / 2, e.size[1] / 2); }
        if (l.w > 0) { r.lampUp = clamp((r.lampUp || 0) + dt * (e && e === r.lampAt ? .8 : -1.1), 0, 1); l.w = r.lampUp * r.lampUp * (3 - 2 * r.lampUp); if (l.w <= 0) behind(r, false); }
      }
      doze(here);
    },
    /** Can a visitor stand here? */
    free(x, z, gap = .3) {
      const i = rooms.findIndex(r => z > r.z1 - WALL / 2), r = rooms[i]; if (!r || !r.ready && jobs.size) return false;
      if (z > r.z0 - gap || z < r.z1 + gap) { const s = z < r.z1 + gap ? 1 : -1; if (Math.abs(x) > DOOR - .2 || !rooms[i + s]?.ready) return false; return true; }
      if (Math.abs(x) > r.half - gap) return false; for (const [a, b, c, d] of r.solids || []) if (x > a - gap && x < c + gap && z - r.zc > b - gap && z - r.zc < d + gap) return false; return true;
    },
    /** A walk round the furniture, as a list of points on the floor. */
    path(ax, az, bx, bz) {
      const S = .2, G = .24, clear = (x0, z0, x1, z1) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / .08); for (let i = 1; i < n; i++) if (!this.free(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, G)) return false; return true; }; if (clear(ax, az, bx, bz)) return [];
      const key = (i, j) => i + ',' + j, from = [Math.round(ax / S), Math.round(az / S)], to = [Math.round(bx / S), Math.round(bz / S)], open = [[0, 0, ...from, null]], done = new Map(); let end = null, tries = 0;
      while (open.length && tries++ < 6000) { let b = 0; for (let k = 1; k < open.length; k++) if (open[k][0] < open[b][0]) b = k; const n = open.splice(b, 1)[0], [, g, i, j] = n, id = key(i, j); if (done.has(id)) continue; done.set(id, n); if (Math.hypot(i - to[0], j - to[1]) < 1.5) { end = n; break; }
        for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = i + p, c = j + q; if (done.has(key(a, c)) || !this.free(a * S, c * S, G) && Math.hypot(a - to[0], c - to[1]) > 4 && Math.hypot(a - from[0], c - from[1]) > 3) continue; const cost = g + Math.hypot(p, q); open.push([cost + Math.hypot(a - to[0], c - to[1]), cost, a, c, n]); } }
      const pts = []; for (let n = end; n; n = n[4]) pts.push([n[2] * S, n[3] * S]); pts.reverse(); const out = []; let last = [ax, az]; for (let i = 1; i < pts.length; i++) if (!clear(...last, ...pts[i])) { last = pts[i - 1]; out.push(last); } return out;
    },
  };
}
