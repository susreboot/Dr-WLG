# Building a room

`tools/rooms/setup.sh` once, then `tools/rooms/run.sh ROOM preview 12 enter` for a still and `tools/rooms/run.sh ROOM bake 24` for the finished room.

What makes it look real (learned on the parlor):
- Light first. One dominant motivated source (sun through a window, a lamp), soft sky fill, deep but readable corners. Interiors need strong outside light:
  sky strength ~5, sun ~70, lamps 25-75 W, room exposure 1.5-2.5. Judge exposure in the stills; no big area may be clipped or crushed.
- beyond('F'); beyond('B') behind doorways, otherwise sky leaks in.
- Real construction: casings, sills, aprons, sash bars, skirtings with a profile, rails, reveals with depth, thresholds, screws/hooks where seen. Bevel every edge.
- No large flat empty surface: scanned materials with wear, true scale (check plank width ~8-14 cm, brick 20x6 cm), tone varied by furniture, pictures, rugs.
- Things people left: a coat, a book open, chalk dust, a cup, papers slightly askew; chairs pulled out a little; nothing on a grid. Period-correct only.
- Use scan() for furniture that fits the period; model what does not exist (lathe/tube/box/sweep/cloth), with tint= to recolour. Never a crude stand-in.
- Materials tinted via color= must stay plausible (albedo .03-.85). Pictures: framed(...) uses the real photograph and skips missing files.
- Photographs are the only pictures of people. No invented historical claims in objects: no fake documents, names or dates beyond what js/content.js says.

Baking rules
- walls, floors, ceilings, large flat blocks: coll='lm' (wall() and slab() do that). Everything else is 'vx' (light per vertex, split to 14 cm; set o['fine']=.06 on pieces that catch sharp shadows, such as a table top under a lamp).
  A long flat table top or big flat board near a light may be 'lm' too.
- Budget per room: under 280k triangles and 4 MB for room.glb with its light files (thin scans with tris=), under ~70 materials, no single texture over 1k except the floor or one hero surface (res=2048). Reuse the same scan several times rather than many different ones. Share material textures between rooms.
- Cloth, shades, leaves: material thin=.3-.8. Glass: glass=True, single-sided panes from window(). Mirrors: rough .03, metal 1.
- lamp(..., flame='lamp'|'candle'|'fire'|'stove', size=flame height) for anything that flickers; electric light: plain lamp()/panel_light() plus an emissive material on the bulb or tube (emissive= about 4-12).
- Moving parts: o['move']='bell'; o['pivot']=(x,y,z).
- Every exhibit in js/content.js for your room gets an anchor (framed() makes it; for objects use anchor(..., view=, to=, hit=)). view = how a photographer would frame it.
- solid(...) for whatever people cannot walk through (scan(block=True) does it); keep a clear path about 1.1 m wide from the entry to the exit and to each exhibit.
- windows: choose a Poly Haven HDRI that plausibly is South Carolina at that season and hour, no foreign architecture, no modern things in historical rooms.

## Room contract (Blender/Cycles bake -> three.js runtime)

Goal: every room must feel like a real, period-correct place. Rooms are modelled in Blender by script at TRUE human scale, light is
path-traced in Cycles and baked, and the browser shows it in real time. Free movement stays.

### Space
Local room coordinates, metres, three.js convention (y up). Origin = centre of the floor. A visitor enters at z=+len/2 facing -z and leaves
through the far wall at z=-len/2. Doorways are centred on x=0, 1.2 wide x 2.3 high (first room has no entry doorway, last has no exit).
Rooms sit in a row along -z; walls between rooms are 0.30 thick in total (each room models its own face of the wall plus half the reveal, 0.15).
World z of room i centre = -(sum of previous len + 0.30*i) - len/2.
Room sizes (width x len x height): entrance 8x8x4.2, laurens 7x8x3.7, nightschool 7.2x9.6x3.6, tamassee 8x9x3.2 (log beams), denmark 8.4x9.6x3.9,
airbase 7x13x3 at the eaves (open trussed gable to ~5.2), century 7x8x3.3, campus 9x10x3.2, today 9x11x3.

### Files, per room id
assets/rooms/ID/room.glb   geometry only (meshopt compressed), materials carry NAMES only. TEXCOORD_0 = surface UVs already in final tiling.
  - Meshes whose name starts with `lm` are lightmapped: TEXCOORD_1 = lightmap UV.
  - Meshes whose name starts with `vx` carry baked light per vertex: COLOR_0 = daylight/static irradiance, COLOR_1 = flame irradiance (only if room.flame).
  - Both encodings: value = sqrt(irradiance / lightScale), i.e. decode irradiance = v*v*lightScale  (lightScale and flameScale in room.json).
  - Nodes named `move_NAME` (bell, clapper, pendulum, propeller1, propeller2 ...) are separate vx meshes with their pivot at the node origin; the runtime animates them.
assets/rooms/ID/light.webp  lightmap (same sqrt encoding, RGB, load with NoColorSpace, flipY=false). light_flame.webp only if room.flame is true.
assets/rooms/ID/env.hdr     equirect 512x256 radiance seen from the room centre at y=1.5 (used for reflections only, box-projected to the room bounds).
assets/rooms/ID/view.webp   what is outside the windows: equirect, sRGB, tone-mapped photo sky/landscape (absent if the room has no windows).
assets/textures/*.webp      shared surface textures (sRGB `_d`, linear normal `_n` in OpenGL convention, `_r` packed: G=roughness, B=metalness, R=occlusion)
assets/rooms/ID/room.json   see below

### room.json
{ "id","half":width/2,"tall","len","lightScale","flameScale","flame":bool,"exposure":1.0,
  "ceiling":"flat"|"gable",
  "materials": { NAME: {"d":"wood_floor_d.webp","n":..,"r":..,"color":[r,g,b] linear multiplier,"rough":mult or value if no map,"metal":0..1,"normalScale":1,
                 "alphaTest":0.5?, "glass":true? , "emissive":[r,g,b]? (linear, may exceed 1), "double":true?} },
  "flames": [ {"p":[x,y,z],"kind":"lamp"|"candle"|"fire"|"stove","size":m} ],
  "windows": [ {"p":[x,y,z] centre of the opening,"n":[nx,0,nz] pointing INTO the room,"w","h"} ],
  "sun": {"dir":[x,y,z] travel direction of the light,"color":[r,g,b],"strength":0..1} | null,
  "anchors": { EXHIBIT_ID: {"p":[x,y,z],"n":[..] facing,"w","h" (visible picture/board area, runtime hangs the photo or canvas there, 2 mm in front of p),
                 "view":{"from":[x,y,z],"to":[x,y,z]} , "hit":[w,h,d]? } },
  "solids": [ [x0,z0,x1,z1] ... ]  footprints the visitor cannot walk through,
  "stand": {"p":[x,z],"yaw":0} where a visitor stops on entering,
  "ambience": "parlor" etc.
}
Exhibit ids are those in js/content.js. An anchor with photo aspect: the builder reads the real aspect of assets/photos/KEY.jpg (exhibit.then).
