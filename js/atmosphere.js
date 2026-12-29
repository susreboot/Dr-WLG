// The air of the rooms: flames and the flicker they share with the baked light, dust in the sunbeams, the beams themselves.
import * as THREE from 'three';

const NOISE = `
float h1( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * f * ( f * ( f * 6. - 15. ) + 10. ); return mix( mix( h1( i ), h1( i + vec2( 1, 0 ) ), f.x ), mix( h1( i + vec2( 0, 1 ) ), h1( i + vec2( 1, 1 ) ), f.x ), f.y ); }
float fbm( vec2 p ) { float a = .5, s = 0.; for ( int i = 0; i < 4; i ++ ) { s += a * vn( p ); p = mat2( 1.6, 1.2, -1.2, 1.6 ) * p + 7.3; a *= .5; } return s; }
`;
// Smooth noise in one dimension, for flicker and for the visitor's breath
const rnd = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
export const drift = (t, seed = 0) => { const i = Math.floor(t), f = t - i, k = f * f * (3 - 2 * f); return (rnd(i + seed) * (1 - k) + rnd(i + 1 + seed) * k) * 2 - 1; };
function flicker(kind, t, seed) {
  if (kind === 'fire') return 1 + drift(t * 2.1, seed) * .1 + drift(t * 5.7, seed + 9) * .08 + drift(t * 13, seed + 21) * .035;
  if (kind === 'stove') return 1 + drift(t * 1.4, seed) * .1 + drift(t * 4, seed + 9) * .05;
  const gust = Math.max(0, drift(t * .31, seed + 40) - .45); return 1 + drift(t * 1.7, seed) * .025 + drift(t * 7.3, seed + 5) * .02 * (1 + gust * 6) - gust * .16;
}

/* ---------- flames ---------- */
const FLAME_V = `uniform float size; varying vec2 p; varying float away;
void main() { p = position.xy; vec4 c = modelMatrix * vec4( 0., 0., 0., 1. ); vec3 v = cameraPosition - c.xyz; vec2 f = normalize( v.xz ); // turns with the visitor, but always stands upright
  vec3 w = c.xyz + vec3( f.y, 0., - f.x ) * position.x * size + vec3( 0., position.y * size, 0. ) + vec3( f.x, 0., f.y ) * position.z * size; away = length( v ); gl_Position = projectionMatrix * viewMatrix * vec4( w, 1. ); }`;
const WICK = `uniform float time, flick, seed, gain, flat_; varying vec2 p; varying float away; ${NOISE}
void main() {
  float y = ( p.y + .06 ) / ( .86 + .2 * flick ), t = time + seed * 17.; if ( y < 0. || y > 1.2 ) discard;
  float x = p.x - ( vn( vec2( t * 1.1, 2. ) ) - .5 ) * .14 * y * y - ( vn( vec2( t * 4.3, y * 1.6 - t * 1.7 ) ) - .5 ) * .05 * y;
  float tip = mix( 1., 1.02 - .1 * smoothstep( .05, .4, abs( x ) ) + .05 * vn( vec2( x * 6. + t, t * 1.3 ) ), flat_ ), v = clamp( y / tip, 0., 1. );
  float w = mix( .2, .3, flat_ ) * ( pow( sin( 3.14159 * pow( v, mix( .5, .62, flat_ ) ) ), .8 ) + .28 * ( 1. - v ) );                         // round shoulders low down, drawn out to a soft tip
  float d = 1. - abs( x ) / max( w, .001 ), body = smoothstep( -.12, .55, d ) * smoothstep( 1., .8, v ), core = smoothstep( .1, 1., d );
  float wick = smoothstep( .04, .5, y + ( 1. - core ) * .16 );                                      // the dark cone of vapour round the wick
  vec3 c = mix( vec3( 1., .27, .03 ), vec3( 1., .62, .2 ), core * ( .4 + .6 * smoothstep( .1, .55, y ) ) ) * body * body * mix( .1, 1., wick ) * mix( 1., .55, smoothstep( .6, 1., v ) );
  c += vec3( .06, .17, 1. ) * .07 * smoothstep( .34, .04, y ) * smoothstep( -.05, .35, d ) * ( 1. - core * .6 );
  c += vec3( 1., .4, .08 ) * .01 * exp( -7. * dot( vec2( x, y - .45 ), vec2( x, y - .45 ) ) ) * smoothstep( 1.2, .9, y );
  gl_FragColor = vec4( c * gain * flick, 1. );
}`;
const FIRE = `uniform float time, flick, seed, gain; varying vec2 p; varying float away; ${NOISE}
void main() {
  float t = time * .9 + seed * 11., y = p.y + .12 - .05 * vn( vec2( p.x * 7. + seed * 31., t * .3 ) ), x = p.x + ( vn( vec2( p.x * 1.5 + seed, y * 1.3 - t * .9 ) ) - .5 ) * .5 * y;
  vec2 q = vec2( x * 4.4 + seed * 5., y * 1.5 - t * 1.5 ); float warp = fbm( q * .8 ), n = fbm( q + vec2( warp * 1.6, warp * .9 ) );      // sheets of flame that fold into each other
  float tall = .22 + .95 * pow( vn( vec2( p.x * 2.9 + seed * 9., t * .55 ) ), 1.6 ), k = y / tall, side = 1. - smoothstep( .35, .85, abs( x ) );
  float f = n * 1.75 - .28 - k * .62 - ( 1. - side ) * 1.1, heat = clamp( f, 0., 1. ) * smoothstep( -.02, .1, y );
  float crease = smoothstep( .0, .28, abs( n - .5 ) );                                                                                      // darker folds keep it from becoming one blob
  heat *= mix( .55, 1., crease );
  vec3 c = vec3( 1., .17, .012 ) * smoothstep( .02, .4, heat ) * .3 + vec3( 1., .36, .05 ) * smoothstep( .18, .6, heat ) * .55 + vec3( 1., .62, .2 ) * smoothstep( .45, .95, heat ) * .9;
  gl_FragColor = vec4( c * gain * flick * smoothstep( 1.08, .75, p.y ) * smoothstep( -.12, .02, p.y ), 1. );
}`;
// Coals breathe: bright in the cracks, ash in between
const COALS = `uniform float time, flick, seed, gain; varying vec2 p; varying float away; ${NOISE}
void main() { float n = fbm( p * vec2( 5., 7. ) + seed * 9. ), b = .6 + .4 * sin( time * .7 + n * 9. ), e = smoothstep( .85, .35, abs( p.x ) ) * smoothstep( -.62, -.4, p.y ) * smoothstep( .16, -.12, p.y );
  gl_FragColor = vec4( mix( vec3( 1., .13, .01 ), vec3( 1., .38, .06 ), smoothstep( .5, .75, n ) ) * pow( smoothstep( .3, .8, n ), 1.6 ) * b * e * gain * flick, 1. ); }`;
const GLOW = `uniform float time, flick, seed, gain; varying vec2 p; varying float away; ${NOISE}
void main() { float r = length( p ), k = smoothstep( 1., .1, r ), n = fbm( p * 2.4 + vec2( seed, - time * .5 ) ); gl_FragColor = vec4( mix( vec3( 1., .16, .015 ), vec3( 1., .46, .1 ), n * k * 1.4 ) * k * ( .35 + n * 1.3 ) * gain * flick, 1. ); }`;
const quad = (x, y0, y1, z = 0) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-x, y0, z, x, y0, z, x, y1, z, -x, y1, z], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 3); return g; };
const add = o => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, ...o });

// Sparks that rise with the smoke, slow down and go out
function embers(f, u) {
  const n = 26, g = new THREE.BufferGeometry(), s = new Float32Array(n * 3).map(Math.random); g.setAttribute('position', new THREE.BufferAttribute(s, 3)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 3);
  return new THREE.Points(g, add({ uniforms: u, vertexShader: `uniform float time, size, px; varying float a; ${NOISE}
    void main() { float life = 1.6 + position.y * 2.4, c = time / life + position.z * 9., k = fract( c ), id = floor( c ); float x0 = h1( vec2( id, position.x * 91. ) ) - .5;
      vec3 q = vec3( x0 * .9 + ( vn( vec2( k * 5., position.x * 50. + id ) ) - .5 ) * .5 * k, .08 + pow( k, .75 ) * ( .7 + position.y * .8 ), ( position.x - .5 ) * .3 ) * size;
      a = smoothstep( 0., .06, k ) * pow( 1. - k, 1.6 ) * step( .45, h1( vec2( id, position.y * 77. ) ) ); vec4 m = modelViewMatrix * vec4( q, 1. ); gl_Position = projectionMatrix * m; gl_PointSize = clamp( px * .0035 / - m.z, 1., 5. ); }`,
    fragmentShader: 'uniform float gain; varying float a; void main() { float d = length( gl_PointCoord - .5 ); gl_FragColor = vec4( vec3( 1., .36, .06 ) * a * gain * smoothstep( .5, .1, d ), 1. ); }' }));
}

/* ---------- dust ---------- */
const MOTE_V = `uniform float time, px, gain; uniform vec3 sun; uniform vec4 wn; uniform vec3 wp; uniform vec2 ws; attribute vec4 seed; varying float a; ${NOISE}
void main() {
  float t = time * ( .5 + seed.w * .6 ); vec3 n = vec3( wn.x, 0., wn.z ), side = vec3( wn.z, 0., - wn.x ), q = position;
  q += vec3( vn( vec2( t * .11, seed.x * 99. ) ) - .5, vn( vec2( t * .09 + 40., seed.y * 99. ) ) - .5 - fract( t * .012 + seed.z ) * .5 + .25, vn( vec2( t * .1 + 80., seed.z * 99. ) ) - .5 ) * .9;
  vec3 o = q - wp; float s = dot( o, n ) / dot( sun, n ); vec3 e = o - sun * s; float u = abs( dot( e, side ) ) / ws.x, v = abs( e.y ) / ws.y;           // is this speck in the beam?
  a = smoothstep( 1., .86, u ) * smoothstep( 1., .86, v ) * step( 0., s ) * exp( - s * .18 ) * smoothstep( 0., .05, q.y );
  vec4 w = modelMatrix * vec4( q, 1. ); vec3 d = normalize( w.xyz - cameraPosition ); float c = - dot( d, sun ); a *= .25 + 1.5 * pow( .5 + .5 * c, 3. );                 // brighter against the light
  vec4 m = viewMatrix * w; float z = - m.z; a *= smoothstep( .15, .6, z ) * ( .5 + .5 * sin( t * 1.3 + seed.x * 60. ) * step( .5, seed.w ) + .25 ) * gain;
  float r = px * ( .0007 + .0012 * seed.y * seed.y ) / z; gl_PointSize = clamp( r, 1.3, 9. ); a *= min( 1., r * r / 1.7 ) * mix( 1., .35, smoothstep( 3., 9., r ) ); gl_Position = projectionMatrix * m; if ( a < .002 ) gl_Position.z = 9e9;
}`;
function motes(r, w, u, n) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), seed = new Float32Array(n * 4).map(Math.random), d = r.sun.dir, N = w.n, reach = 1 / Math.max(.15, d[0] * N[0] + d[2] * N[2]), deep = Math.min((w.p[1] + w.h / 2) / Math.max(.1, -d[1]), r.half * 2 * reach);
  for (let i = 0; i < n; i++) { const a = (Math.random() - .5) * w.w, b = (Math.random() - .5) * w.h, s = Math.pow(Math.random(), .8) * deep; pos.set([w.p[0] + N[2] * a + d[0] * s, w.p[1] + b + d[1] * s, w.p[2] - N[0] * a + d[2] * s], i * 3); }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('seed', new THREE.BufferAttribute(seed, 4)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(...w.p), 9);
  return new THREE.Points(g, add({ uniforms: { ...u, sun: { value: new THREE.Vector3(...d) }, tint: { value: new THREE.Color(...r.sun.color) }, wn: { value: new THREE.Vector4(...N, 0) }, wp: { value: new THREE.Vector3(...w.p) }, ws: { value: new THREE.Vector2(w.w / 2, w.h / 2) }, gain: { value: 1.1 * (r.sun.strength ?? 1) / r.exposure } }, vertexShader: MOTE_V,
    fragmentShader: 'uniform vec3 tint; varying float a; void main() { float d = length( gl_PointCoord - .5 ); gl_FragColor = vec4( tint * a * smoothstep( .5, .12, d ), 1. ); }' }));
}

/* ---------- light in the air: one pass over the picture, at half size ---------- */
const MAXW = 6, MAXF = 6;
function airMaterial() {
  const list = (n, f) => ({ value: Array.from({ length: n }, f) });
  return new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, uniforms: { tDepth: { value: null }, back: { value: new THREE.Matrix4() }, eye: { value: new THREE.Vector3() }, time: { value: 0 }, nw: { value: 0 }, nf: { value: 0 }, wp: list(MAXW, () => new THREE.Vector3()), wn: list(MAXW, () => new THREE.Vector3()), ws: list(MAXW, () => new THREE.Vector2()), wc: list(MAXW, () => new THREE.Vector2()), sun: { value: new THREE.Vector3(0, -1, 0) }, tint: { value: new THREE.Color() }, fl: list(MAXF, () => new THREE.Vector4()), haze: { value: 0 } },
    vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4( position.xy, 0., 1. ); }',
    fragmentShader: `uniform sampler2D tDepth; uniform mat4 back; uniform vec3 eye, sun, tint, wp[${MAXW}], wn[${MAXW}]; uniform vec2 ws[${MAXW}], wc[${MAXW}]; uniform vec4 fl[${MAXF}]; uniform float time, haze; uniform int nw, nf; varying vec2 u; ${NOISE}
      float bars( float x, float n ) { if ( n < 1.5 ) return 1.; float f = abs( fract( ( x * .5 + .5 ) * n ) - .5 ) * 2.; return smoothstep( 1., .8, f ); }
      void main() {
        vec4 e = back * vec4( u * 2. - 1., texture2D( tDepth, u ).r * 2. - 1., 1. ); vec3 d = e.xyz / e.w - eye; float far = length( d ); d /= far; vec3 sum = vec3( 0. );
        float jit = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( .06711056, .00583715 ) ) ) + fract( time * 7.13 ) );
        for ( int i = 0; i < nw; i ++ ) {
          vec3 n = wn[ i ], side = vec3( n.z, 0., - n.x ), o = eye - wp[ i ]; float k = dot( sun, n ), s0 = dot( o, n ) / k, sd = dot( d, n ) / k; vec3 a = o - sun * s0, b = d - sun * sd;
          vec2 p0 = vec2( dot( a, side ), a.y ) / ws[ i ], pd = vec2( dot( b, side ), b.y ) / ws[ i ] + 1e-6, x0 = ( -1. - p0 ) / pd, x1 = ( 1. - p0 ) / pd;                // the beam is a slanted box: find where the line of sight enters and leaves
          float t0 = max( max( min( x0.x, x1.x ), min( x0.y, x1.y ) ), 0. ), t1 = min( min( max( x0.x, x1.x ), max( x0.y, x1.y ) ), far ), ts = - s0 / ( sd + 1e-6 ); if ( sd > 0. ) t0 = max( t0, ts ); else t1 = min( t1, ts ); if ( t1 <= t0 ) continue;
          float dt = ( t1 - t0 ) / 8., acc = 0.;
          for ( int j = 0; j < 8; j ++ ) { float t = t0 + dt * ( float( j ) + jit ), s = s0 + sd * t; vec2 q = p0 + pd * t; vec3 w = eye + d * t; float soft = .06 + s * .035;
            float m = smoothstep( 1., 1. - soft, abs( q.x ) ) * smoothstep( 1., 1. - soft, abs( q.y ) ); m *= mix( bars( q.x, wc[ i ].x ) * bars( q.y, wc[ i ].y ), 1., clamp( .25 + s * .2, 0., 1. ) );
            acc += m * exp( - s * .22 ) * ( .55 + .9 * vn( w.xz * 1.3 + vec2( time * .05, w.y * 1.7 - time * .03 ) ) ) * dt; }
          float c = - dot( d, sun ), g = .5; sum += tint * acc * ( 1. - g * g ) / pow( 1. + g * g - 2. * g * c, 1.5 );
        }
        for ( int i = 0; i < nf; i ++ ) { vec3 q = fl[ i ].xyz - eye; float b = dot( q, d ), c = sqrt( max( dot( q, q ) - b * b, 0. ) + .012 ); sum += vec3( 1., .5, .18 ) * fl[ i ].w * ( atan( ( far - b ) / c ) + atan( b / c ) ) / c; }  // lamplight scattered by the air, summed along the line of sight
        gl_FragColor = vec4( sum * haze, 1. );
      }`,
  });
}

export function atmosphere(rooms, { small, calm }) {
  const time = { value: 0 }, px = { value: 900 }, air = airMaterial(), A = air.uniforms; let shown = -1, fade = 0;
  function furnish(r) { // called once the room is there
    r.fires = []; (r.flames || []).forEach((f, i) => {
      const u = { time, px, size: { value: f.size }, flick: { value: 1 }, seed: { value: rnd(i + r.zc) }, gain: { value: ({ fire: 3.4, stove: 5 }[f.kind] || 6.5) / r.exposure }, flat_: { value: f.kind === 'lamp' ? 1 : 0 } }, at = new THREE.Vector3(f.p[0], f.p[1], f.p[2] + r.zc), put = o => { o.position.copy(at); if (f.kind === 'lamp' || f.kind === 'candle') o.position.y -= f.size * .35; o.renderOrder = 4; r.group.add(o); };
      if (f.kind === 'fire') { put(new THREE.Mesh(quad(1, -.7, .2, .22), add({ uniforms: { ...u, gain: { value: 2.6 / r.exposure } }, vertexShader: FLAME_V, fragmentShader: COALS }))); for (const z of [-.16, 0, .15]) put(new THREE.Mesh(quad(1, -.16, 1.1, z), add({ uniforms: { ...u, seed: { value: u.seed.value + z * 7 }, gain: { value: u.gain.value * (z ? .55 : .8) } }, vertexShader: FLAME_V, fragmentShader: FIRE }))); put(embers(f, { ...u, gain: { value: 16 / r.exposure } })); }
      else put(new THREE.Mesh(f.kind === 'stove' ? quad(.5, -.5, .5) : quad(.8, -.08, 1.2), add({ uniforms: u, vertexShader: f.kind === 'stove' ? FLAME_V.replace('p = position.xy', 'p = position.xy * 2.') : FLAME_V, fragmentShader: f.kind === 'stove' ? GLOW : WICK })));
      r.fires.push({ f, u, at, seed: i * 13 + r.len, power: { fire: 3.2, stove: 1.2, candle: .35 }[f.kind] || 1 });
    });
    if (r.sun && r.windows?.length) { const lit = r.windows.filter(w => w.n[0] * r.sun.dir[0] + w.n[2] * r.sun.dir[2] > .08); r.beams = lit.slice(0, MAXW); const n = Math.round((small ? 260 : 900) / Math.max(1, lit.length)); for (const w of lit) { const m = motes(r, w, { time, px }, n); m.position.z = r.zc; m.renderOrder = 5; r.group.add(m); } }
    r.furnished = true;
  }
  return {
    air, furnish,
    update(t, dt, here, camera, height) {
      if (!calm) time.value = t; px.value = height / Math.tan(camera.fov * Math.PI / 360);
      for (const r of rooms) if (r.fires?.length && r.group.visible) { let s = 0, w = 0; for (const k of r.fires) { const v = calm ? 1 : flicker(k.f.kind, t, k.seed); k.u.flick.value = v; s += v * k.power; w += k.power; } r.flick = s / w; }
      const r = rooms[here]; if (shown !== here) { fade -= dt * 2.5; if (fade <= 0 || shown < 0) { fade = 0; if (r.furnished) shown = here; } } else fade = Math.min(1, fade + dt * .8);
      const s = rooms[shown]; if (!s) return void (A.nw.value = A.nf.value = 0); const b = s.beams || [], f = s.fires || []; A.nw.value = b.length; A.nf.value = Math.min(MAXF, f.length); A.haze.value = fade * (s.haze ?? 1) * .024 / s.exposure; if (s.sun) { A.sun.value.set(...s.sun.dir).normalize(); A.tint.value.setRGB(...s.sun.color).multiplyScalar(s.sun.strength ?? 1); }
      b.forEach((w, i) => { A.wp.value[i].set(w.p[0], w.p[1], w.p[2] + s.zc); A.wn.value[i].set(...w.n); A.ws.value[i].set(w.w / 2, w.h / 2); A.wc.value[i].set(w.cols || 1, w.rows || 1); }); f.slice(0, MAXF).forEach((k, i) => A.fl.value[i].set(k.at.x, k.at.y + k.f.size * .5, k.at.z, k.power * k.u.flick.value * .025));
      A.time.value = t; A.eye.value.copy(camera.position);
    },
    settle(here) { shown = rooms[here].furnished ? here : -1; fade = 1; },
  };
}
