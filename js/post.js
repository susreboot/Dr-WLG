// From light to picture: the room is drawn in high dynamic range, then developed like film, with a little glow
// round bright things, eyes that adapt, a soft vignette and fine grain.
import * as THREE from 'three';

const VS = 'varying vec2 u; void main() { u = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const shade = (uniforms, fragmentShader, more) => new THREE.ShaderMaterial({ uniforms, vertexShader: VS, fragmentShader: 'varying vec2 u; ' + fragmentShader, depthTest: false, depthWrite: false, ...more });
const N = 33, LO = -12.47393, HI = 4.026069;
/** The colours come from the same film curve that developed the Cycles pictures (Blender's AgX, medium high contrast), kept as a table. */
export async function loadLook(url = 'assets/look.png') {
  const b = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(b.width, b.height).getContext('2d'); c.drawImage(b, 0, 0);
  const t = new THREE.Data3DTexture(new Uint8Array(c.getImageData(0, 0, b.width, b.height).data), N, N, N); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}

export function post(renderer, look) {
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), tri = new THREE.Mesh(new THREE.BufferGeometry()), size = new THREE.Vector2(), H = { type: THREE.HalfFloatType, depthBuffer: false }; tri.frustumCulled = false;
  tri.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); tri.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
  const draw = (m, to, clear = true) => { tri.material = m; renderer.autoClear = clear; renderer.setRenderTarget(to); renderer.render(tri, cam); renderer.autoClear = true; };
  const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;

  const down = shade({ t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } }, `uniform sampler2D t; uniform vec2 px; uniform float first;
    vec3 s( float x, float y ) { return texture2D( t, u + px * vec2( x, y ) ).rgb; } float w( vec3 c ) { return first > .5 ? 1. / ( 1. + max( c.r, max( c.g, c.b ) ) * .25 ) : 1.; }  // one hot pixel must not make a flickering glow
    void main() { vec3 a = ( s( -2., -2. ) + s( 0., -2. ) + s( -2., 0. ) + s( 0., 0. ) ) * .25, b = ( s( 2., -2. ) + s( 0., -2. ) + s( 2., 0. ) + s( 0., 0. ) ) * .25, c = ( s( -2., 2. ) + s( 0., 2. ) + s( -2., 0. ) + s( 0., 0. ) ) * .25, d = ( s( 2., 2. ) + s( 0., 2. ) + s( 2., 0. ) + s( 0., 0. ) ) * .25, e = ( s( -1., -1. ) + s( 1., -1. ) + s( -1., 1. ) + s( 1., 1. ) ) * .25;
      float wa = w( a ) * .125, wb = w( b ) * .125, wc = w( c ) * .125, wd = w( d ) * .125, we = w( e ) * .5; gl_FragColor = vec4( min( ( a * wa + b * wb + c * wc + d * wd + e * we ) / ( wa + wb + wc + wd + we ), vec3( 60. ) ), 1. ); }`);
  const up = shade({ t: { value: null }, px: { value: new THREE.Vector2() } }, `uniform sampler2D t; uniform vec2 px; vec3 s( float x, float y ) { return texture2D( t, u + px * vec2( x, y ) ).rgb; }
    void main() { gl_FragColor = vec4( ( s( 0., 0. ) * 4. + ( s( 1., 0. ) + s( -1., 0. ) + s( 0., 1. ) + s( 0., -1. ) ) * 2. + s( 1., 1. ) + s( -1., 1. ) + s( 1., -1. ) + s( -1., -1. ) ) / 16. * .85, 1. ); }`, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
  // The eye settles on the brightness it sees, most of all on what is in the middle. Red follows quickly, green over many seconds:
  // a room shows exactly as it was lit, and only a glance from the window into a dark corner opens the eye for a moment.
  const meter = shade({ t: { value: null }, old: { value: null }, k: { value: new THREE.Vector2() } }, `uniform sampler2D t, old; uniform vec2 k; void main() { float s = 0., n = 0.; for ( int y = 0; y < 7; y ++ ) for ( int x = 0; x < 9; x ++ ) { vec2 p = ( vec2( x, y ) + .5 ) / vec2( 9., 7. ), q = ( p - .5 ) * 2.; float w = exp( - dot( q, q ) * 1.3 ); s += w * log( .004 + dot( texture2D( t, p ).rgb, vec3( .2126, .7152, .0722 ) ) ); n += w; } gl_FragColor = vec4( mix( texture2D( old, vec2( .5 ) ).rg, vec2( s / n ), k ), 0., 1. ); }`);
  const film = shade({ t: { value: null }, glow: { value: black }, air: { value: black }, eye: { value: null }, exposure: { value: 1 }, adapt: { value: 1 }, fade: { value: 0 }, time: { value: 0 }, grain: { value: 1 }, bloom: { value: 0 }, norm: { value: 1 }, res: { value: new THREE.Vector2() }, look: { value: look } }, `precision highp sampler3D; uniform sampler3D look; uniform sampler2D t, glow, air, eye; uniform float exposure, adapt, fade, time, grain, bloom, norm; uniform vec2 res;
    float hs( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
    void main() {
      vec3 c = texture2D( t, u ).rgb + texture2D( air, u ).rgb; c = mix( c, texture2D( glow, u ).rgb * norm, bloom ); vec2 q = u - .5; q.x *= mix( 1., res.x / res.y, .45 );
      vec2 seen = texture2D( eye, vec2( .5 ) ).rg; float ev = mix( 1., clamp( exp( ( seen.g - seen.r ) * .3 ), .81, 1.23 ), adapt );
      c *= exposure * ev * mix( 1., .86, smoothstep( .12, .75, dot( q, q ) * 1.7 ) ) * ( 1. - fade ) * ( 1. - fade );
      c = ( log2( max( c, 1e-6 ) ) - ( ${LO} ) ) / ${HI - LO}; c = textureLod( look, clamp( c, 0., 1. ) * ${(N - 1) / N} + ${.5 / N}, 0. ).rgb; float y = dot( c, vec3( .2126, .7152, .0722 ) ); vec2 g = gl_FragCoord.xy + fract( time * vec2( 7.31, 3.77 ) ) * 517.;
      gl_FragColor = vec4( c, 1. );
      gl_FragColor.rgb += ( ( hs( g ) + hs( g + 91.7 ) - 1. ) * mix( .017, .008, y ) * grain + ( hs( g + 13.1 ) - .5 ) / 255. ) * ( 1. - fade ); // grain also hides the steps of 8-bit colour in the dark
    }`);

  let scene, airRT, mips = [], eyes = [0, 1].map(() => new THREE.WebGLRenderTarget(1, 1, { ...H, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })), q = {}, fresh = true;
  function resize(w, h, quality) {
    q = quality; size.set(w, h); scene?.depthTexture?.dispose(); scene?.dispose(); airRT?.dispose(); mips.forEach(m => m.dispose());
    scene = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: q.msaa, depthTexture: q.air ? new THREE.DepthTexture(w, h, THREE.UnsignedIntType) : null }); scene.resolveDepthBuffer = !!q.air;
    airRT = q.air ? new THREE.WebGLRenderTarget(w >> 1, h >> 1, H) : null; mips = []; for (let i = 0, a = w >> 1, b = h >> 1; i < 7 && Math.min(a, b) > 6; i++, a >>= 1, b >>= 1) mips.push(new THREE.WebGLRenderTarget(a, b, H)); fresh = true; return scene;
  }
  return {
    resize, film: film.uniforms, get target() { return scene; }, reset() { fresh = true; }, fade: film.uniforms.fade,
    render(world, camera, { exposure, dt, time, air, calm }) {
      renderer.setRenderTarget(scene); renderer.render(world, camera);
      if (airRT && air) { const a = air.uniforms; a.tDepth.value = scene.depthTexture; a.back.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); draw(air, airRT); }
      let src = scene; mips.forEach((m, i) => { down.uniforms.t.value = src.texture; down.uniforms.px.value.set(1 / src.width, 1 / src.height); down.uniforms.first.value = i ? 0 : 1; draw(down, m); src = m; });
      const small = mips[Math.min(4, mips.length - 1)]; meter.uniforms.t.value = small.texture; meter.uniforms.old.value = eyes[1].texture; meter.uniforms.k.value.set(fresh ? 1 : 1 - Math.exp(-dt / 1.1), fresh ? 1 : 1 - Math.exp(-dt / 9)); fresh = false; draw(meter, eyes[0]); eyes.reverse();
      for (let i = mips.length - 1; i > 0; i--) { up.uniforms.t.value = mips[i].texture; up.uniforms.px.value.set(1 / mips[i].width, 1 / mips[i].height); draw(up, mips[i - 1], false); }
      const f = film.uniforms, n = mips.length, sum = (1 - .85 ** n) / .15; f.t.value = scene.texture; f.glow.value = mips[0].texture; f.air.value = airRT ? airRT.texture : black; f.eye.value = eyes[1].texture; f.exposure.value = exposure; f.time.value = calm ? 0 : time % 10; f.res.value.copy(size); f.bloom.value = .055; up.uniforms.t.value = null;
      f.norm.value = 1 / sum; draw(film, null); renderer.setRenderTarget(null);
    },
  };
}
