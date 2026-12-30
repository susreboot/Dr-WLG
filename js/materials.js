// How a baked room is shown: the light that Cycles traced is the only diffuse light, and three.js adds what depends
// on where the visitor stands: reflections, and the way grain and joints catch the light.
import * as THREE from 'three';

export const mirror = { map: { value: null }, matrix: { value: new THREE.Matrix4() }, on: { value: 0 } }; // the floor's reflection, one for all rooms
const LIGHTS = 4, none = () => Array.from({ length: LIGHTS }, () => new THREE.Vector4(0, 2, 0, 0));

const VERT = `
varying vec3 vWp;
// centroid: at the edge of a triangle the middle of a pixel can lie outside it, where the light would be extrapolated, even below zero: black specks along bright edges
#ifdef BK_LM
  attribute vec2 bakeUv; centroid varying vec2 vBk;
#endif
#ifdef BK_GRID
  centroid varying vec2 vBk;
#endif
#ifdef BK_VX
  attribute vec3 bake0; centroid varying vec3 vB0;
  #ifdef BK_FLAME
    attribute vec3 bake1; centroid varying vec3 vB1;
  #endif
#endif
`;
const FRAG = `
varying vec3 vWp;
uniform float uFlick, uGloss, uTop; uniform vec2 uScale, uMean; uniform vec3 uLampLight, uMin, uMax, uProbe; uniform vec4 uSun, uLamp, uLampAt, uWin[${LIGHTS}], uFire[${LIGHTS}];
#if defined( BK_LM ) || defined( BK_GRID )
  centroid varying vec2 vBk; uniform sampler2D uLight, uFlame;
#endif
#ifdef BK_VX
  centroid varying vec3 vB0;
  #ifdef BK_FLAME
    centroid varying vec3 vB1;
  #endif
#endif
#ifdef BK_MIRROR
  uniform sampler2D uMirror; uniform mat4 uMirrorM; uniform float uMirrorOn;
#endif
// Lightmaps are read with a cubic filter: shadow edges stay round instead of showing the texels
vec3 bakeTex( sampler2D t, vec2 uv ) {
  #ifdef BK_CUBIC
    vec2 s = vec2( textureSize( t, 0 ) ), p = uv * s - .5, f = fract( p ); p -= f;
    vec2 a = 1. - f, w0 = a * a * a / 6., w1 = ( 4. - 6. * f * f + 3. * f * f * f ) / 6., w3 = f * f * f / 6., w2 = 1. - w0 - w1 - w3;
    vec2 g0 = w0 + w1, g1 = w2 + w3, h0 = ( p - .5 + w1 / g0 ) / s, h1 = ( p + 1.5 + w3 / g1 ) / s;
    return ( texture2D( t, h0 ).rgb * g0.x + texture2D( t, vec2( h1.x, h0.y ) ).rgb * g1.x ) * g0.y + ( texture2D( t, vec2( h0.x, h1.y ) ).rgb * g0.x + texture2D( t, h1 ).rgb * g1.x ) * g1.y;
  #else
    return texture2D( t, uv ).rgb;
  #endif
}
// The bake knows how much light arrives but not from where. The windows (or the flames) are a good guess:
// compare what they give the bumpy surface with what they give the flat one.
float relief( vec4 L[${LIGHTS}], vec3 flat_, vec3 bumpy ) {
  float a = 0., b = 0., sum = 1e-5;
  for ( int i = 0; i < ${LIGHTS}; i ++ ) {
    vec3 d = L[ i ].xyz - vWp; float q = dot( d, d ) + .2, w = L[ i ].w / q; d /= sqrt( q );
    a += w * max( dot( flat_, d ) * .85 + .15, 0. ); b += w * max( dot( bumpy, d ) * .85 + .15, 0. ); sum += w;
  }
  return clamp( pow( ( b + sum * .22 ) / ( a + sum * .22 ), .75 ), .35, 1.7 ); // part of the relief is in the bake already
}
`;
const LIGHT = `
vec3 wV = transformDirectionByInverseViewMatrix( geometryViewDir, viewMatrix ), wN = transformNormalByInverseViewMatrix( normal, viewMatrix ), wN0 = transformNormalByInverseViewMatrix( nonPerturbedNormal, viewMatrix );
vec3 day = vec3( 0. ), fire = vec3( 0. );
#ifdef BK_LM
  day = bakeTex( uLight, vBk ); day *= day * uScale.x;
  #ifdef BK_FLAME
    fire = bakeTex( uFlame, vBk ); fire *= fire * uScale.y;
  #endif
#endif
#ifdef BK_VX
  day = vB0;
  #ifdef BK_FLAME
    fire = vB1;
  #endif
#endif
#ifdef BK_GRID
  day = texture2D( uLight, vBk ).rgb; fire = texture2D( uFlame, vBk ).rgb;
#endif
#ifdef BK_FLAME
  fire = mix( fire, min( fire, fire.r * vec3( 1., .62, .28 ) ), smoothstep( .8, .95, fire.r / uScale.y ) ); // right beside a flame the bake runs out of range and turns white
#endif
#ifdef USE_NORMALMAP
  day *= relief( uWin, wN0, wN );
  #ifdef BK_FLAME
    fire *= relief( uFire, wN0, wN );
  #endif
#endif
vec3 baked = day + fire * uFlick;
if ( uLamp.w > 0. ) { // a gallery lamp turned up over the open photograph: full on the picture, a little on its mount and frame. uLampAt: normal x and z, half width, half height
  vec3 d = vWp - uLamp.xyz; vec2 q = max( abs( vec2( d.x * uLampAt.y - d.z * uLampAt.x, d.y ) ) - uLampAt.zw, 0. ); float out_ = length( q );
  float pool = ( out_ < .004 ? 1. : .5 * exp( - out_ * 7. ) ) * ( 1. - smoothstep( .12, .25, abs( d.x * uLampAt.x + d.z * uLampAt.y ) ) );
  baked = mix( baked, uLampLight * max( 1., dot( baked, vec3( .2126, .7152, .0722 ) ) / uLampLight.y ), .88 * uLamp.w * pool );
}
irradiance += baked * PI;
#ifndef BK_GLASS
if ( uSun.w > 0. ) { // the glint of the sun. Only sunlit spots are this much brighter than the rest of the room, so the bake tells where it falls.
  float nl = saturate( dot( wN, uSun.xyz ) ), nv = saturate( dot( wN, wV ) ) + 1e-4, al = max( material.roughness * material.roughness, .02 ); vec3 h = normalize( uSun.xyz + wV ), direct = day * max( 1. - uMean.x * 6. / max( max( day.r, max( day.g, day.b ) ), 1e-4 ), 0. ) * ( 1. - .85 * smoothstep( .6, .95, material.roughness ) ); // scaled, not subtracted, or warm light would lose its blue; wool and plaster hardly glint
  reflectedLight.directSpecular += min( direct * PI * D_GGX( al, saturate( dot( wN, h ) ) ) * V_GGX_SmithCorrelated( al, nl, nv ) * F_Schlick( material.specularColorBlended, material.specularF90, saturate( dot( wV, h ) ) ), vec3( 30. ) ) * smoothstep( 0., .1, nl ) * uGloss;
}
#endif
#ifdef BK_FLAME
{ // the glint of each flame on brass, varnish and glaze. The bake says how much flame light gets here, so shadows are right without tracing any.
  float w[ ${LIGHTS} ], all = 1e-6; vec3 l[ ${LIGHTS} ];
  for ( int i = 0; i < ${LIGHTS}; i ++ ) { vec3 d = uFire[ i ].xyz - vWp; float q = dot( d, d ) + .001; l[ i ] = d / sqrt( q ); w[ i ] = uFire[ i ].w * saturate( dot( wN, l[ i ] ) + .02 ) / q; all += w[ i ]; }
  reflectedLight.directSpecular += fire * uFlick * metalnessFactor * material.specularColorBlended * .16; // brushed metal scatters it widely as well: this is what fills a lamp's tin reflector
  float nv = saturate( dot( wN, wV ) ) + 1e-4, al = material.roughness * material.roughness;
  for ( int i = 0; i < ${LIGHTS}; i ++ ) { vec3 h = normalize( l[ i ] + wV ); float wide = saturate( al + ( .012 + .012 * uFire[ i ].w ) * .5 / distance( uFire[ i ].xyz, vWp ) ), nl = saturate( dot( wN, l[ i ] ) );
    reflectedLight.directSpecular += min( fire * uFlick * PI * w[ i ] / all * D_GGX( wide, saturate( dot( wN, h ) ) ) * V_GGX_SmithCorrelated( wide, nl, nv ) * F_Schlick( material.specularColorBlended, material.specularF90, saturate( dot( wV, h ) ) ) * pow2( al / wide ) * .8, vec3( 30. ) ) * step( 1e-3, nl ) * uGloss; }
}
#endif
#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_PMREM )
{
  float ro = material.roughness; vec3 r = normalize( mix( reflect( - wV, wN ), wN, ro * ro * ro * ro ) ) + 1e-5, p = clamp( vWp, uMin + .01, uMax - .01 );
  vec3 k = ( mix( uMin, uMax, step( vec3( 0. ), r ) ) - p ) / r; float d = min( min( k.x, k.y ), k.z ); vec3 h = p + r * d - uProbe; // where the reflected ray meets the walls
  float near = mix( clamp( d / max( length( h ), .05 ), .25, 1.6 ), 1., ro );                                                // reflections are sharper close to what they mirror; at low angles they stretch instead of spreading sideways
  vec3 env = textureLod( envMap, envMapRotation * h, roughnessToMip( clamp( ro * near * mix( .5, 1., saturate( dot( wN, wV ) * 1.6 ) ), .03, 1. ) ) ).rgb * envMapIntensity;
  float lit = ( dot( day, vec3( .2126, .7152, .0722 ) ) + min( dot( fire, vec3( .2126, .7152, .0722 ) ), uMean.y ) ) / ( uMean.x + uMean.y );                                                             // a corner that gets no light has nothing bright in front of it
  env *= mix( 1., clamp( pow( lit * 1.2, .9 ), .01, 1. ), mix( .7, 1., smoothstep( .1, .4, ro ) ) );
  #ifdef BK_FLAME
    env *= mix( 1., uFlick, .6 );
  #endif
  #ifdef BK_MIRROR
    if ( uMirrorOn > 0. && wN0.y > .9 && vWp.y < .03 ) {
      vec4 q = uMirrorM * vec4( vWp, 1. ); vec2 u = q.xy / q.w + wN.xz * vec2( .035, .05 ); float lod = ro * 7.5; vec2 e = exp2( lod ) * .55 / vec2( textureSize( uMirror, 0 ) );
      vec3 m = textureLod( uMirror, u, lod ).rgb * 2. + textureLod( uMirror, u + e, lod ).rgb + textureLod( uMirror, u - e, lod ).rgb + textureLod( uMirror, u + vec2( e.x, - e.y ), lod ).rgb + textureLod( uMirror, u + vec2( - e.x, e.y ), lod ).rgb;
      env = mix( env, min( m / 6., vec3( 40. ) ), uMirrorOn * ( 1. - smoothstep( .16, .42, ro ) ) );
    }
  #endif
  #ifdef BK_PICTURE
    float graze = 1. - saturate( dot( wN, wV ) ); env *= .1 + 2.6 * smoothstep( .45, .95, graze ); // from in front good picture glass is not seen, only from the side
  #endif
  radiance += env * uGloss;
}
#endif
`;

/** What all materials of one room share. */
export function roomUniforms(r) {
  return {
    uFlick: { value: 1 }, uTop: { value: 7 / r.exposure }, uLamp: { value: new THREE.Vector4( 0, 0, 0, 0 ) }, uLampAt: { value: new THREE.Vector4( 0, 1, 1, 1 ) }, uLampLight: { value: new THREE.Vector3( 1, .955, .88 ).multiplyScalar( .85 / r.exposure ) }, uScale: { value: new THREE.Vector2(r.lightScale || 1, r.flameScale || 1) }, uMean: { value: new THREE.Vector2(1, 0) }, uSun: { value: r.sun ? new THREE.Vector4(...new THREE.Vector3(...r.sun.dir).normalize().negate().toArray(), 1) : new THREE.Vector4() }, uGloss: { value: 1 },
    uMin: { value: new THREE.Vector3(-r.half, 0, r.z1) }, uMax: { value: new THREE.Vector3(r.half, r.top, r.z0) }, uProbe: { value: new THREE.Vector3(0, 1.5, r.zc) },
    uWin: { value: none() }, uFire: { value: none() }, uLight: { value: null }, uFlame: { value: null },
  };
}

/** Make a standard material take its light from the bake. kind: LM (lightmap), VX (per vertex) or GRID (a few samples, for pictures). */
export function bake(m, kind, room, own = {}, { flame = false, mirrored = false, cubic = false, glass = false } = {}) {
  m.defines = { ...m.defines, ['BK_' + kind]: '' }; if (flame) m.defines.BK_FLAME = ''; if (mirrored) m.defines.BK_MIRROR = ''; if (cubic) m.defines.BK_CUBIC = ''; if (glass) m.defines.BK_GLASS = '';
  m.customProgramCacheKey = () => 'baked' + glass; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, room, own); if (mirrored) Object.assign(s.uniforms, { uMirror: mirror.map, uMirrorM: mirror.matrix, uMirrorOn: mirror.on });
    s.vertexShader = VERT + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      vWp = ( modelMatrix * vec4( transformed, 1. ) ).xyz;
      #ifdef BK_LM
        vBk = bakeUv;
      #endif
      #ifdef BK_GRID
        vBk = uv;
      #endif
      #ifdef BK_VX
        vB0 = bake0 * bake0 * uScaleV.x;
        #ifdef BK_FLAME
          vB1 = bake1 * bake1 * uScaleV.y;
        #endif
      #endif`);
    s.uniforms.uScaleV = room.uScale; s.vertexShader = 'uniform vec2 uScaleV;\n' + s.vertexShader;
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', LIGHT).replace('void main() {', FRAG + '\nvoid main() {');
    // Glass adds its reflection and lets the rest through; bent glass (a lamp chimney) goes dark at its edges: no sorting trouble, no second pass
    if (glass) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float edge = 1. - saturate( abs( dot( normal, geometryViewDir ) ) ), through = ' + (glass === 'round' ? '1. - .04 - .8 * smoothstep( .72, 1., edge )' : '1. - .05 - .5 * pow( edge, 4. )') + '; gl_FragColor = vec4( totalSpecular, through );');
    // Far beyond white the smoothing of edges fails: one sunlit sample outweighs all dark ones, and edges turn to steps
    else s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight *= min( 1., uTop / max( max( outgoingLight.r, max( outgoingLight.g, outgoingLight.b ) ), 1e-4 ) );\n#include <opaque_fragment>');
  };
  if (glass) Object.assign(m, { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.SrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  return m;
}

/** Dissolve between a historic and a present-day photograph, spreading from the centre in soft grains. */
export function dissolve(m, a, b, w, h) {
  const frame = w / h;
  const aspect = t => t.image.width / t.image.height, u = { pB: { value: b || a }, mixv: { value: 0 }, ra: { value: aspect(a) / frame }, rb: { value: aspect(b || a) / frame }, size: { value: new THREE.Vector2(w, h) } }, before = m.onBeforeCompile;
  m.map = a; m.defines.BK_PICTURE = ''; m.customProgramCacheKey = () => 'picture'; m.onBeforeCompile = s => {
    before(s); Object.assign(s.uniforms, u);
    s.fragmentShader = `uniform sampler2D pB; uniform float mixv, ra, rb; uniform vec2 size;
      float hs( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
      float ns( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( hs( i ), hs( i + vec2( 1, 0 ) ), f.x ), mix( hs( i + vec2( 0, 1 ) ), hs( i + vec2( 1, 1 ) ), f.x ), f.y ); }
      vec2 cover( vec2 u, float r ) { vec2 c = u - .5; if ( r > 1. ) c.x /= r; else c.y *= r; return c + .5; }
      ` + s.fragmentShader.replace('irradiance += baked * PI;', `
      { // a photograph keeps its whites: the room's light, a good deal less coloured, and never so little that nobody can see it
        float l = dot( baked, vec3( .2126, .7152, .0722 ) ) + 1e-5, least = uLampLight.y * .42; baked = mix( baked / l, uLampLight / uLampLight.y, .62 ) * ( l < least ? least * pow( l / least, .3 ) : l ); }
      irradiance += baked * PI;`).replace('#include <map_fragment>', `
      { vec2 u = vMapUv; float g = ns( u * 5. ) * .5 + ns( u * 17. ) * .3 + ns( u * 60. ) * .2, e = distance( u, vec2( .5 ) ) * .55 + g * .5, k = smoothstep( e - .09, e + .09, mixv * 1.15 - .09 );
        vec3 c = mix( texture2D( map, cover( u, ra ), -.45 ).rgb, texture2D( pB, cover( u, rb ), -.45 ).rgb, k ); c += vec3( 1., .72, .38 ) * k * ( 1. - k ) * step( .001, mixv ) * step( mixv, .999 );
        vec4 rim = vec4( u.x, 1. - u.x, 1. - u.y, u.y ) * size.xxyy, sh = exp( - rim * rim / 1.8e-5 ) * vec4( .3, .3, .48, .16 ); // the mount stands a few millimetres in front and throws a fine shadow, most of it from above
        diffuseColor.rgb = c * ( 1. - sh.x ) * ( 1. - sh.y ) * ( 1. - sh.z ) * ( 1. - sh.w ); }`);
  };
  return u.mixv;
}
