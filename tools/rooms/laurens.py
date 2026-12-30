"""1883: the front parlor of a comfortable house in Laurens. Winter afternoon sun, a fire in the grate, oil lamps on the tables and overhead."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament, laurens_things as things
from laurens_things import M
start('laurens', 7, 8, 3.7, ambience='parlor', exposure=2.6); H, L, T = 3.5, 4, 3.7; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('sunny_vondelpark', 9, turn=math.radians(20), view_exposure=1.1, tint=(1, .93, .84)); sun((.76, .34, -.50), 62, (1, .80, .56), 1.0)
walnut = mat('walnut', 'dark_wood', 1.6, (.80, .68, .57), .62, grain='u', nscale=.6); ebony = mat('ebony', 'lacquered_cherry_wood', 1.4, (1.1, .95, .9), .6, grain='u', nscale=.5)
paper = mat('wallpaper', files=ornament.wallpaper(art), size=.44, color=(1.26, 1.24, 1.14)); floor = mat('oak floor', 'old_wooden_floor_02', 2.2, (.82, .72, .66), .75, grain='u', res=2048); plaster = mat('ceiling plaster', 'painted_plaster_wall', 2.6, (1.05, .98, .86), 1, nscale=.3)
glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True); marble = mat('hearth marble', files=ornament.marble(art, amount=.2, vein='#7d776a'), size=.9, rough=.3); iron = mat('cast iron', color=(.018, .017, .016), rough=.55, metal=.6); brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); mount = mat('mount board', 'white_plaster_02', .8, (1.25, 1.2, 1.05), 1, nscale=.15)
velvet = mat('velvet', 'velour_velvet', .5, (.22, .34, .36), 1, thin=.03); lace = mat('sheer', 'rough_linen', .35, (1.45, 1.28, .98), 1, thin=.8); gilt = mat('gilt', color=(.60, .39, .15), rough=.36, metal=1.0); fire_brick = mat('fire brick', 'red_brick_03', .9, (.35, .32, .30), 1); coal = mat('coal', color=(.012, .011, .011), rough=.7); ember = mat('ember', color=(.05, .02, .01), rough=.9, emissive=(1.7, .32, .045)); carpet = mat('rug', files=ornament.rug(art), size=1.0, res=1536)
leafm = mat('page edges', files=things.leaves(art), size=.05, rough=.95); cover = mat('book cloth', 'brown_leather', .3, (.6, .42, .35), .9); lampglass = mat('lamp glass', color=(.98, .98, .97), rough=.03, glass=True, double=True)
things.materials(art, walnut=walnut, ebony=ebony, brass=brass, gilt=gilt, iron=iron, glass=glass, carpet=carpet, coal=coal, leaf=leafm, chimney=lampglass, leafmat=mat('card', color=(.62, .52, .36), rough=.9), lens=mat('lens', color=(.10, .12, .12), rough=.04), crystal=mat('crystal', color=(.72, .74, .74), rough=.08), inkglass=mat('ink glass', color=(.03, .045, .06), rough=.08), pine=mat('light wood', 'oak_veneer_01', .7, (1.05, .82, .56), .9))
# shell
wy = (-1.75, 1.75); ww, z0, z1 = 1.12, .62, 3.02; WH = 1.02
holesL = [window('L', y, ww, z0, z1, walnut, glass, cols=1, rows=1) for y in wy]; door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); fire = (-.48, .48, 0, .86)
slab(0, floor, along=1); slab(T, plaster, up=False)
wall('L', paper, WH - .03, None, holesL); wall('R', paper, WH - .03); wall('F', paper, WH - .03, None, [door]); wall('B', paper, WH - .03, None, [door])
wall('L', walnut, 0, WH, holesL); wall('R', walnut, 0, WH); wall('F', walnut, 0, WH, [door]); wall('B', walnut, 0, WH, [door])
gl = [('L', y - ww / 2 - .16, y + ww / 2 + .16) for y in wy]; ch = ('R', -.95, .95)
trim([(q[0], q[1]) for q in BASE], walnut, 0, gaps=[ch]); trim(RAIL, walnut, WH, gaps=gl + [ch]); trim([(a * 1.35, b * 1.35) for a, b in CROWN], plaster, T, doors=False, gaps=[]); trim([(0, -.02), (.018, -.02), (.024, 0), (.012, .022), (0, .022)], gilt, 3.12, doors=False, gaps=[ch] )
doorway('F', walnut, floor=floor); doorway('B', walnut, floor=floor)
def panels(side, a, b, n):
    w = (b - a) / n
    for i in range(n): moulding(side, a + i * w + .07, a + (i + 1) * w - .07, .30, WH - .12, [(q[0], q[1] * 1.3) for q in PANEL], walnut)
D = DOOR_W / 2 + .13
panels('F', -H, -D, 4); panels('F', D, H, 4); panels('B', -H, -D, 4); panels('B', D, H, 4); panels('R', -L, -.95, 4); panels('R', .95, L, 4); panels('L', -L, wy[0] - ww / 2 - .15, 2); panels('L', wy[0] + ww / 2 + .15, wy[1] - ww / 2 - .15, 3); panels('L', wy[1] + ww / 2 + .15, L, 2)
# ceiling rose and picture rail hooks
for r, z in ((.50, 0), (.36, .02), (.2, .035)): lathe([(r, 0), (r, -.012 - z), (r * .96, -.03 - z), (r * .86, -.022 - z), (r * .8, -.035 - z), (0, -.03 - z)], plaster, (0, 0, T), 64)
for i in range(16): a = i / 16 * math.tau; tube([(.27 * math.cos(a), .27 * math.sin(a), T - .035), (.36 * math.cos(a + .06), .36 * math.sin(a + .06), T - .062), (.44 * math.cos(a), .44 * math.sin(a), T - .03)], .018, plaster, 8)
# chimney breast and mantel
B = 3.5 - .34
box((B, -.95, 0), (3.5, -.50, T), paper, 0, 2, coll='lm', shift=(0, 0)); box((B, .50, 0), (3.5, .95, T), paper, 0, 2, coll='lm', shift=(0, 0)); box((B, -.50, .88), (3.5, .50, T), paper, 0, 2, coll='lm', shift=(0, 0))
for s in (-1, 1): box((B + .0, min(s * .30, s * .52), 0), (3.7, max(s * .30, s * .52), .9), fire_brick, 0, coll='vx')
box((3.6, -.5, 0), (3.72, .5, .9), fire_brick, 0, coll='vx'); box((B, -.5, .80), (3.7, .5, .92), fire_brick, 0); box((B - .55, -.92, 0), (3.6, .92, .025), marble, .006)
for s in (-1, 1): box((B - .035, min(s * .30, s * .56), .025), (B, max(s * .30, s * .56), .74), marble, .003, 2)
box((B - .035, -.56, .74), (B, .56, .92), marble, .003, 1)
def y(s, a, b): return min(s * a, s * b), max(s * a, s * b)
for s in (-1, 1):
    a, b = y(s, .56, .84); box((B - .09, a, .025), (B, b, .20), ebony, .006); box((B - .07, a + .012, .20), (B, b - .012, 1.0), ebony, .004, 2); a2, b2 = y(s, .60, .80)
    up = V((-1, 0, 0)); p = [(B - .07, a2, .27), (B - .07, b2, .27), (B - .07, b2, .92), (B - .07, a2, .92)]; sweep(p, PANEL, ebony, up=up, closed=True, side=-1 if up.cross(V((0, 1, 0))).z < 0 else 1)
    lathe([(.0, .20), (.040, .20), (.046, .215), (.040, .235), (.030, .25), (.034, .30), (.037, .5), (.034, .78), (.028, .90), (.040, .915), (.046, .93), (.040, .95), (.05, .98), (.05, 1.0), (0, 1.0)], ebony, (B - .11, s * .70, 0), 28); box((B - .17, s * .70 - .06, .025), (B - .05, s * .70 + .06, .20), ebony, .006)
box((B - .15, -.86, 1.0), (B, .86, 1.13), ebony, .006, 1); sweep([(B - .15, .86, 1.13), (B - .15, -.86, 1.13)], [(0, -.0), (.012, .0), (.02, .02), (.045, .035), (.05, .05)], ebony, side=1 if False else -1); box((B - .235, -.96, 1.18), (B, .96, 1.215), ebony, .008, 1)
up = V((-1, 0, 0)); sweep([(B - .15, -.5, 1.03), (B - .15, .5, 1.03), (B - .15, .5, 1.10), (B - .15, -.5, 1.10)], [(0, 0), (.004, .008), (.012, .01), (.02, 0)], ebony, up=up, closed=True, side=-1 if up.cross(V((0, 1, 0))).z < 0 else 1)
# iron grate with coals
for z in (.17, .23, .29, .35): tube([(B + .06, -.27, z), (B + .015, 0, z), (B + .06, .27, z)], .008, iron, 8)
for i in range(9): q = -.24 + i * .06; box((B + .05, q - .005, .15), (B + .36, q + .005, .162), iron, 0)
for s in (-1, 1): lathe([(0, .03), (.03, .03), (.024, .06), (.014, .1), (.014, .38), (.028, .40), (.03, .425), (.02, .45), (0, .46)], brass, (B + .045, s * .285, 0), 20)
box((B + .33, -.28, .15), (B + .35, .28, .62), mat('soot', color=(.016, .014, .013), rough=1), .003)
for i in range(46):
    r = R.uniform(.025, .052); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(B + R.uniform(.08, .30), R.uniform(-.23, .23), .185 + R.uniform(0, .10))); o = bpy.context.object; o.scale = (1, R.uniform(.7, 1.2), R.uniform(.6, .9)); o.rotation_euler = [R.random() * 3 for _ in range(3)]; bpy.context.view_layer.update(); o.matrix_basis = o.matrix_world.copy(); o.data.materials.append(ember if R.random() < .3 else coal); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o['bake'] = 'vx'; boxuv(o)
lamp((B + .10, 0, .47), 16, (1, .42, .13), .09, 'fire', .30); lamp((B - .12, 0, .55), 75, (1, .45, .15), .12, 'fire', 0); beyond('F', (.74, .72, .66), .7); beyond('B', (.74, .72, .66), .3)
for y_ in wy:   # the open winter sky, softened by the sheers
    a = bpy.data.lights.new('daylight', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = ww, z1 - z0; a.energy = 140; a.color = (.90, .95, 1); q = bpy.data.objects.new('daylight', a); q.location = (-H - .24, y_, (z0 + z1) / 2); q.rotation_euler = V((-1, 0, .25)).to_track_quat('Z', 'Y').to_euler(); q.visible_camera = q.visible_glossy = False; bpy.context.scene.collection.objects.link(q)
# fender, tools, rug
for z_, r_ in ((.105, .010), (.035, .008)):   # brass fender with bowed front and round corners
    F_ = [(B - .02 - .50 * math.sin(min(1, t / .22) * math.pi / 2) - .03 * math.sin(max(0, (t - .22) / .78) * math.pi / 2), .88 * math.cos(max(0, (t - .06) / .94) * math.pi / 2) ** .55 if t < 1 else 0, z_) for t in [i / 18 for i in range(19)]]; tube(F_ + [(p[0], -p[1], p[2]) for p in F_[-2::-1]], r_, brass, 8)
for i in range(29): u = -.80 + i * 1.6 / 28; x_ = B - .52 - .03 * (1 - (u / .8) ** 2) + .05 * abs(u / .8) ** 6; lathe([(0, .035), (.0035, .035), (.0055, .07), (.0035, .105), (0, .105)], brass, (x_, u, 0), 6)
r = obj('rug', [(-1.7, -2.55, .009), (1.7, -2.55, .009), (1.7, 2.55, .009), (-1.7, 2.55, .009)], [(0, 1, 2, 3)], carpet, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
for e in (-1, 1):   # the warp ends, lying on the boards
    n = 34; o = things.grid([[(-1.7 + 3.4 * i / n + .006 * math.sin(i * 2.3) * k, e * (2.548 + .075 * k + .008 * math.sin(i * 1.7) * k), .009 - .0065 * k) for i in range(n + 1)] for k in (0, 1)], M['wool'], [[(3.4 * i / n / .3, .99 - .98 * k) for i in range(n + 1)] for k in (0, 1)], False)
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()
# furniture
scan('vintage_grandfather_clock_01', (-3.18, 3.42, 0), math.radians(90 - 45 + 0), 1.02, 6500, block=True)
sofa = scan('Sofa_01', (-2.92, 0, 0), math.radians(90), 0.95, 13000, block=True, tint=(.42, .50, .36)); armchair = scan('ArmChair_01', (2.32, -1.72, 0), math.radians(118), .92, 10000, block=True, tint=(.10, .022, .024)); side = scan('GreenChair_01', (2.12, 1.5, 0), math.radians(-58), .95, 9000, block=True)
scan('side_table_tall_01', (2.72, -2.36, 0), 0, .78, 3000, block=True); TZ, TR = .744, .52; scan('round_wooden_table_01', (0, 0, 0), 0, .74, 5000); solid(-.5, -.5, .5, .5)
def pick(name, parts, at, turn=0, scale=1, tris=None, drop=()):
    """Some pieces of a scanned set, standing on `at`. drop: materials to leave out (candle flames)."""
    got = scan(name); keep = [got[i] for i in parts]; [bpy.data.objects.remove(o) for o in got if o not in keep]; bpy.context.view_layer.update()
    for o in keep:
        o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); bad = {i for i, m in enumerate(o.data.materials) if any(d in m.name for d in drop)}
        if bad: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in bad], context='FACES'); b.to_mesh(o.data); b.free()
        if tris: n = sum(len(f.vertices) - 2 for q in keep for f in q.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n); m.use_collapse_triangulate = True
    if tris: [(apply(o), o.__setitem__('bake', 'vx')) for o in keep]
    q = [v.co for o in keep for v in o.data.vertices]; lo, hi = [[f(p[k] for p in q) for k in range(3)] for f in (min, max)]; return move(keep, at, turn, scale, ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
# mantel: a plush scarf, the clock, vases and two candlesticks
MZ = 1.219; things.mantel_scarf(B - .238, -.93, .93, 1.215); scan('mantel_clock_01', (B - .115, 0, MZ), math.radians(-90), 1.25, 4500)
for s in (-1, 1): scan('antique_ceramic_vase_01', (B - .12, s * .76, MZ), s, .30 / .55, 2200); pick('brass_candleholders', [0], (B - .12, s * .43, MZ), s * .7, .68, 1500, ('flame',))
# hearth
move(things.fire_tools(), (2.86, .79, .025), .5); move(things.scuttle(), (2.86, -.70, .025), 1.9, .82); move(things.footstool(), (2.02, -.98, 0), .5)
# needlework and lace on the seats
fr = lambda a: (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); al = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
things.over(sofa, (-3.12, 0, .62), al(90), fr(90), .46, -8, 150, M['lace'], lift=.011, n=(24, 36), hug=4)
f = V(fr(118)); things.over(armchair, V((2.32, -1.72, .80)) - f * .24, al(118), f, .38, -16, 150, M['lace'], lift=.010, n=(24, 36), hug=4)
for x, y_, a, t, w in ((-2.84, -.52, 1.72, 1.12, .40), (-2.83, .50, 1.40, 1.2, .38)):
    c = things.pillow(w, w, .13, M['needle']); [setattr(o, 'matrix_basis', Matrix.Translation((x, y_, .585)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(t, 4, 'X') @ o.matrix_basis) for o in c]
# the centre table: plush cloth, lace, lamp, stereoscope with its cards, album
things.table_cloth(TR, TZ); Z = TZ + .0055; move(things.doily(.40, Z, .25), (0, .16, 0)); lp = pick('vintage_oil_lamp', [0, 2], (0, .22, Z + .002), .6, .86, 4500)
lamp((0, .22, Z + .425), 13, (1, .52, .20), .012, 'lamp', .042)
move(things.stereoscope(), (.30, -.17, Z + .001), 1.0); move(things.album(), (-.27, -.09, Z + .001), .28)
for i, (k, x, y_, a) in enumerate((('card2', .005, -.335, .24), ('card1', .03, -.350, -.06))): things.card(k, (x, y_, Z + .0012 + i * .0016), a)
# a kerosene lamp hangs from the rose
things.hanging_lamp(2.13); lamp((0, 0, 2.13 + .075), 46, (1, .60, .30), .03, 'lamp', .05); lamp((0, 0, 2.02), 26, (1, .60, .30), .10, 'lamp', 0)
# parlor organ against the far wall
move(things.organ(), (-1.75, L - .036, 0)); solid(-2.42, L - .72, -1.08, L); move(things.bun_stool(), (-1.62, 2.98, 0), .3); solid(-1.84, 2.78, -1.40, 3.2)
things.over([box((-2.16, L - .43, 1.10), (-1.34, L - .04, 1.2255), walnut, 0)], (-1.75, L - .25, 1.16), (1, 0, 0), (0, -1, 0), .52, 42, 128, M['lace'], n=(12, 8)); pick('brass_vase_03', [0], (-2.12, L - .19, 1.226), .4, 1.05, 1500)
# bookcase in the corner by the entry
move(things.bookcase(), (H - .036, -3.20, 0), math.radians(-90)); solid(H - .42, -3.85, H, -2.55)
pick('tea_set_01', [0, 4], (2.70, -2.33, .5945), .5, 1, 2200)
# by the window: a rocker with a shawl, knitting, a plant; a child's blocks and slate on the floor
scan('potted_plant_02', (-3.02, -3.45, 0), 1.0, .95, 7000, block=True); rock = scan('Rockingchair_01', (-2.32, -2.62, 0), math.radians(127), .98, 6500, block=True)
f = V(fr(127)); sh, P = things.over(rock, V((-2.32, -2.62, .74)) - f * .25, al(127), f, .46, -14, 205, mat('shawl', 'hessian_230', .30, (.34, .27, .36), 1), wave=.007, n=(30, 36), tile=.3, hug=9)
for row in (P[0], P[-1]): things.strip(row, .07, 'wool', .22)
pick('wicker_basket_01', [0], (-1.62, -3.12, 0), .5, .92, 5000); wools = [mat('wool ' + k, 'hessian_230', .12, c, 1) for k, c in (('madder', (.55, .13, .09)), ('indigo', (.13, .20, .34)), ('cream', (1.25, 1.1, .85)))]
for i, (m, x, y_, z, q) in enumerate(((wools[0], -1.70, -3.12, .068, .056), (wools[1], -1.58, -3.17, .064, .052), (wools[2], -1.565, -3.055, .066, .050))): things.yarn(q, m, (x, y_, z), i + 3)
for a, b in (((-1.77, -3.05, .075), (-1.50, -3.10, .215)), ((-1.74, -3.20, .08), (-1.50, -3.03, .20))): tube([a, b], .0022, M['steel'], 6); lathe([(0, -.006), (.005, -.004), (.006, 0), (.005, .004), (0, .006)], ebony, b, 10)
for c, x, y_, z, a in (('ABC', -2.16, -1.20, 0, .3), ('CDE', -2.105, -1.215, 0, -.15), ('EHA', -2.135, -1.21, .0425, .55), ('BDH', -1.98, -1.10, 0, 1.0), ('DAC', -2.02, -1.31, 0, .1)): things.block(c, (x, y_, z), a)
move(things.slate_board(), (-2.30, -.96, 0), -.45); tube([(-2.20, -1.05, .012), (-2.13, -1.0, .004)], .003, M['leafmat'], 6)
# a fern on its stand
move(things.plant_stand(), (3.13, 2.12, 0)); solid(2.9, 1.9, H, 2.35)
# writing table (the teacher's desk) on the entry side, right wall far corner
def table(cx, cy, w, d, h, m):
    o = [box((cx - w / 2, cy - d / 2, h - .028), (cx + w / 2, cy + d / 2, h), m, .007, 0), box((cx - w / 2 + .05, cy - d / 2 + .05, h - .15), (cx + w / 2 - .05, cy + d / 2 - .05, h - .028), m, .003, 0)]
    for sx in (-1, 1):
        for sy in (-1, 1): x_, y_ = cx + sx * (w / 2 - .075), cy + sy * (d / 2 - .075); o += [box((x_ - .03, y_ - .03, h - .17), (x_ + .03, y_ + .03, h - .028), m, .004, 2), lathe([(0, 0), (.012, 0), (.018, .02), (.014, .05), (.017, .10), (.026, .40), (.03, .50), (.022, .53), (.032, .545), (.032, .56), (.022, .575), (.03, .59), (.03, h - .17), (0, h - .17)], m, (x_, y_, 0), 24)]
    for k in (-1, 1):
        x_ = cx + k * (w / 4 - .02); o.append(box((x_ - w / 4 + .07, cy - d / 2 + .042, h - .135), (x_ + w / 4 - .07, cy - d / 2 + .055, h - .045), m, .003, 0)); o.append(lathe([(0, 0), (.006, 0), (.006, .008), (.013, .016), (.011, .024), (0, .027)], brass, (0, 0, 0), 16)); o[-1].matrix_basis = Matrix.Translation((x_, cy - d / 2 + .042, h - .09)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    return o
dx, dy, dh = 2.05, 3.34, .76; move(table(0, 0, 1.35, .68, dh, ebony), (dx, dy, 0)); solid(dx - .72, dy - .85, dx + .72, dy + .4)
scan('painted_wooden_chair_02', (dx + .05, dy - .64, 0), math.radians(180 + 14), 1, None, tint=(.42, .22, .12))
def oil_lamp(x, y, z, k=1):
    lathe([(0, 0), (.062, 0), (.066, .008), (.058, .018), (.03, .03), (.018, .05), (.016, .085), (.03, .10), (.058, .125), (.066, .155), (.056, .185), (.03, .198), (.03, .206), (0, .206)], brass, (x, y, z), 40); lathe([(.026, .206), (.032, .212), (.032, .232), (.02, .238), (.012, .25), (0, .25)], brass, (x, y, z), 32)
    c = lathe([(.026, .236), (.034, .262), (.040, .285), (.036, .315), (.026, .345), (.022, .40), (.023, .455)], lampglass, (x, y, z), 32, 'glass'); return (x, y, z + .275)
lamp(oil_lamp(dx - .42, dy + .1, dh), 24, (1, .52, .20), .012, 'lamp', .042)
# an open book, papers, ink
def book(x, y, z, turn):
    o = [box((-.175, -.125, 0), (.175, .125, .005), cover, .002)]; n = 10
    for s, k in ((-1, 'page0'), (1, 'page1')):   # two swelling halves of printed pages, with the edges of the leaves below
        a, b, c, d = things.RECT[k]; P, U = [], []
        for i in range(n + 1): q = i / n; h = .006 + .023 * (1 - q ** 2.4) * min(1, (q / .10 + .25)) - .0; P.append([(s * q * .162, w, h) for w in (-.113, .113)]); u = a + (c - a) * (q if s > 0 else 1 - q); U.append([(u, b), (u, d)])
        g = things.grid(P, M['papers'], U); g.data.flip_normals() if g.data.polygons[0].normal.z < 0 else None; g['fine'] = .03; o.append(g)
        for w in (-.113, .113): g = things.grid([[(p[0][0], w, .005) for p in P], [(p[0][0], w, p[0][2]) for p in P]], leafm); boxuv(g); (g.data.flip_normals() if g.data.polygons[0].normal.y * w < 0 else None); o.append(g)
    return move(o, (x, y, z), turn)
book(dx + .44, dy - .13, dh, -.16)
for i, (w, d, h, a) in enumerate(((.17, .24, .035, .1), (.16, .22, .028, -.08), (.145, .21, .04, .16))): z = dh + (0, .035, .063)[i]; move([box((-w / 2, -d / 2, .003), (w / 2 - .004, d / 2, h - .003), leafm, .001), box((-w / 2, -d / 2 - .004, 0), (w / 2, d / 2 + .004, .003), cover, .001), box((-w / 2, -d / 2 - .004, h - .003), (w / 2, d / 2 + .004, h), cover, .001), box((-w / 2 - .003, -d / 2 - .004, 0), (-w / 2, d / 2 + .004, h), cover, .001)], (dx + .50, dy + .18, z), a)
move(things.writing_slope(), (dx + .01, dy - .10, dh), .05); move(things.inkstand(), (dx + .02, dy + .18, dh), -.05); move(things.handbell(), (dx - .25, dy + .21, dh)); move(things.slate_board(), (dx - .47, dy - .17, dh), .22)
for i, (k, w, h, x, y_, a) in enumerate((('letter2', .125, .175, .225, .16, .5), ('envelope', .14, .081, .24, .20, .1), ('envelope', .14, .081, .235, .165, -.22))): things.sheet(k, w, h, (dx + x, dy + y_, dh + .0006 + i * .0035), a)
# curtains
for y_ in wy:
    for s in (-1, 1): cloth('L', y_ + s * .60, .46, .04, 3.16, velvet, 5, .038, .16, .62)
    tube([(-H + .15, y_ - .95, 3.17), (-H + .15, y_ + .95, 3.17)], .017, brass); [lathe([(0, -.03), (.02, -.025), (.028, 0), (.02, .025), (0, .03)], brass, (-H + .15, y_ + s * .96, 3.17), 20) for s in (-1, 1)]; cloth('L', y_, .98, 1.86, 3.06, lace, 8, .012, .05, 1)
# pictures: hung from the rail
framed('courthouse', 'laurensCourt', 'R', 0, 2.02, gilt, mount, w=1.05, off=.34, border=.07)
framed('laurens', 'laurensAir', 'B', 2.05, 2.02, ebony, mount, w=.98); framed('uncle', 'dial', 'B', -1.75, 1.98, gilt, mount, h=.86); framed('college', 'entranceYoung', 'L', 0, 1.84, gilt, mount, h=.34, border=.13)
framed('house', 'laurensHouse', 'R', 2.30, 1.99, gilt, mount, w=.95); framed('vanderbilt', 'laurensVanderbilt', 'F', -2.74, 1.98, ebony, mount, h=.72); framed('library', 'laurensLibrary', 'F', -1.50, 1.98, ebony, mount, w=.88)
room['anchors']['vanderbilt']['view'] = {'from': three((-2.12, -1.72, 1.66)), 'to': three((-2.12, -L, 1.80))}   # the tour names both universities in one breath, so it shows both pictures
room['anchors']['college']['view']= {'from': three((-2.38, 0, 1.62)), 'to': three((-H, 0, 1.76))}; framed('school', 'laurensSchool', 'F', 2.02, 1.96, ebony, mount, w=1.12)
anchor('desk', (dx, dy, dh + .12), (0, -1, 0), 1.35, .5, view=(1.15, 1.75, 1.62), to=(dx - .02, dy, .86), hit=(1.4, 1.3, .9))
anchor('organ', (-1.75, 3.62, .66), (0, -1, 0), 1.26, 1.2, view=(-.62, 1.72, 1.55), to=(-1.72, 3.6, .80), hit=(1.3, 1.3, .7)); anchor('stereo', (.16, -.10, .87), (0, -1, 0), .4, .25, view=(.50, -1.05, 1.32), to=(.10, -.10, .85), hit=(.34, .26, .42))
for o in [o for o in bpy.data.objects if o.name.startswith('cloth') and o.data.materials[0] in (lace, velvet)]: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .55; m.use_collapse_triangulate = True; apply(o); o['bake'] = 'vx'
for o in bpy.data.objects:   # mouldings, panels and curtains lie in even light: fewer points will do
    k = o.name.split('.')[0]
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and (k == 'sweep' or k in ('box', 'cloth') and o.data.materials[0] in (walnut, velvet, lace)): o['fine'] = .26
room['stand'] = {'p': [.55, 3.2], 'yaw': 0}
V0 = {'enter': ((.5, -3.7, 1.62), (.2, 1, 1.35), 75), 'fire': ((-.9, -1.7, 1.55), (3.2, .5, 1.2), 62), 'desk': ((.9, 1.5, 1.5), (dx, dy, .95), 52), 'window': ((2.6, -1.0, 1.5), (-3.4, .7, 1.4), 68),
      'stereo': ((.50, -1.05, 1.32), (.10, -.10, .85), 42), 'organ': ((-.62, 1.72, 1.55), (-1.72, 3.6, .80), 50), 'corner': ((-.5, -.6, 1.6), (3.2, -3.0, 1.0), 62), 'sewing': ((-.6, -1.4, 1.5), (-2.4, -2.5, .6), 60), 'back': ((-.6, 3.4, 1.62), (.3, -3.5, 1.2), 78), 'mantel': ((2.0, .1, 1.55), (3.2, 0, 1.15), 60), 'hearth': ((1.6, .0, 1.0), (2.9, 0, .3), 72), 'fern': ((1.2, 2.4, 1.5), (3.2, 2.1, 1.25), 62), 'slope': ((1.9, 2.5, 1.35), (2.05, 3.3, .78), 58), 'music': ((-1.5, 2.85, 1.35), (-1.75, 3.6, .85), 60), 'unis': ((-2.12, -1.72, 1.66), (-2.12, -4, 1.92), 68), 'grad': ((-2.05, 0, 1.74), (-3.5, 0, 1.84), 60), 'page': ((-1.75, 3.0, 1.15), (-1.75, 3.6, 1.02), 36), 'sofa': ((-1.3, -.9, 1.35), (-3.0, .05, .6), 56), 'blocks': ((-1.4, -1.9, .9), (-2.15, -1.15, .05), 40), 'books': ((2.2, -3.0, 1.45), (3.2, -3.2, 1.2), 62)}
finish(V0)
