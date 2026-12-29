"""1883: the front parlor of a comfortable house in Laurens. Winter afternoon sun, a fire in the grate, an oil lamp on the writing table."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
start('laurens', 7, 8, 3.7, ambience='parlor', exposure=1.8); H, L, T = 3.5, 4, 3.7; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('sunny_vondelpark', 5, turn=math.radians(20), view_exposure=1.1, tint=(1, .93, .84)); sun((.76, .34, -.50), 70, (1, .80, .56), 1.0)
walnut = mat('walnut', 'dark_wood', 1.6, (.62, .50, .44), .62, grain='u', nscale=.6); ebony = mat('ebony', 'lacquered_cherry_wood', 1.4, (1.1, .95, .9), .6, grain='u', nscale=.5)
paper = mat('wallpaper', files=ornament.wallpaper(art), size=.44, color=(1, 1, 1)); floor = mat('oak floor', 'old_wooden_floor_02', 2.2, (.82, .72, .66), .75, grain='u', res=2048); plaster = mat('ceiling plaster', 'painted_plaster_wall', 2.6, (1.05, .98, .86), 1, nscale=.7)
glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True); marble = mat('hearth marble', files=ornament.marble(art, amount=.38, vein='#8f8a7c'), size=.9, rough=.3); iron = mat('cast iron', color=(.018, .017, .016), rough=.55, metal=.6); brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); mount = mat('mount board', 'white_plaster_02', .8, (1.25, 1.2, 1.05), 1, nscale=.15)
velvet = mat('velvet', 'velour_velvet', .5, (.22, .34, .36), 1, thin=.03); lace = mat('sheer', 'rough_linen', .35, (1.6, 1.25, .85), 1, thin=.8); gilt = mat('gilt', color=(.60, .39, .15), rough=.36, metal=1.0); fire_brick = mat('fire brick', 'red_brick_03', .9, (.35, .32, .30), 1); coal = mat('coal', color=(.022, .02, .02), rough=.55); ember = mat('ember', color=(.05, .02, .01), rough=.9, emissive=(5.5, 1.1, .16)); carpet = mat('rug', files=ornament.rug(art), size=1.0, res=1536)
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
for s in (-1, 1): box((B - .035, min(s * .30, s * .56), .025), (B, max(s * .30, s * .56), .92), marble, .003, 2)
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
box((B + .33, -.28, .15), (B + .35, .28, .62), iron, .003)
for i in range(46):
    r = R.uniform(.025, .052); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(B + R.uniform(.08, .30), R.uniform(-.23, .23), .185 + R.uniform(0, .10))); o = bpy.context.object; o.scale = (1, R.uniform(.7, 1.2), R.uniform(.6, .9)); o.rotation_euler = [R.random() * 3 for _ in range(3)]; bpy.context.view_layer.update(); o.matrix_basis = o.matrix_world.copy(); o.data.materials.append(ember if R.random() < .3 else coal); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o['bake'] = 'vx'; boxuv(o)
lamp((B + .10, 0, .47), 30, (1, .42, .13), .09, 'fire', .30); lamp((B - .12, 0, .55), 75, (1, .45, .15), .12, 'fire', 0); beyond('F'); beyond('B')
# fender, tools, rug
tube([(B - .02, -.88, .10), (B - .50, -.86, .10), (B - .52, 0, .10), (B - .50, .86, .10), (B - .02, .88, .10)], .010, brass, 8); tube([(B - .02, -.88, .035), (B - .50, -.86, .035), (B - .52, 0, .035), (B - .50, .86, .035), (B - .02, .88, .035)], .008, brass, 8)
r = obj('rug', [(-2.05, -2.55, .009), (1.35, -2.55, .009), (1.35, 2.55, .009), (-2.05, 2.55, .009)], [(0, 1, 2, 3)], carpet, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
for a, b in (((-2.05, -2.55), (1.35, -2.55)), ((-2.05, 2.55), (1.35, 2.55))): box((a[0], a[1] - .012 * (1 if a[1] < 0 else -1) - .012, 0), (b[0], a[1] + .012, .009), carpet, 0)
# furniture
scan('vintage_grandfather_clock_01', (-3.18, 3.42, 0), math.radians(90 - 45 + 0), 1.02, 9000, block=True)
scan('Sofa_01', (-2.92, 0, 0), math.radians(90), .95, 14000, block=True, tint=(.42, .50, .36)); scan('ArmChair_01', (2.05, -1.42, 0), math.radians(180 - 62), .92, 11000, block=True, tint=(.42, .10, .07)); scan('GreenChair_01', (2.0, 1.45, 0), math.radians(-58), .95, 9000, block=True)
scan('side_table_tall_01', (2.72, -2.12, 0), 0, .78, 3000, block=True); scan('round_wooden_table_01', (-.35, 0, 0), 0, .72, 5000, block=True)
scan('mantel_clock_01', (B - .12, 0, 1.215), math.radians(-90), .8, 5000)
for s in (-1, 1): scan('antique_ceramic_vase_01', (B - .12, s * .72, 1.215), s, .30 / .55, 3500)
# ferns by the window, books, table things
scan('potted_plant_02', (-3.02, -3.42, 0), 1.0, 1, 9000, block=True)
scan('book_encyclopedia_set_01', (-.35, .16, .56), .3, .45, 2500)
scan('brass_candleholders', (B - .12, .36, 1.215), 0, .001, 1000) if False else None
# writing table (the teacher's desk) on the entry side, right wall far corner
def table(cx, cy, w, d, h, m):
    o = [box((cx - w / 2, cy - d / 2, h - .028), (cx + w / 2, cy + d / 2, h), m, .007, 0), box((cx - w / 2 + .05, cy - d / 2 + .05, h - .15), (cx + w / 2 - .05, cy + d / 2 - .05, h - .028), m, .003, 0)]
    for sx in (-1, 1):
        for sy in (-1, 1): x_, y_ = cx + sx * (w / 2 - .075), cy + sy * (d / 2 - .075); o += [box((x_ - .03, y_ - .03, h - .17), (x_ + .03, y_ + .03, h - .028), m, .004, 2), lathe([(0, 0), (.012, 0), (.018, .02), (.014, .05), (.017, .10), (.026, .40), (.03, .50), (.022, .53), (.032, .545), (.032, .56), (.022, .575), (.03, .59), (.03, h - .17), (0, h - .17)], m, (x_, y_, 0), 24)]
    for k in (-1, 1):
        x_ = cx + k * (w / 4 - .02); o.append(box((x_ - w / 4 + .07, cy - d / 2 + .042, h - .135), (x_ + w / 4 - .07, cy - d / 2 + .055, h - .045), m, .003, 0)); o.append(lathe([(0, 0), (.006, 0), (.006, .008), (.013, .016), (.011, .024), (0, .027)], brass, (0, 0, 0), 16)); o[-1].matrix_basis = Matrix.Translation((x_, cy - d / 2 + .042, h - .09)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    return o
dx, dy, dh = 2.05, 3.34, .76; move(table(0, 0, 1.35, .68, dh, ebony), (dx, dy, 0)); solid(dx - .72, dy - .85, dx + .72, dy + .4)
scan('painted_wooden_chair_02', (dx + .05, dy - .62, 0), math.radians(180 + 14), 1, None, tint=(.42, .22, .12))
def oil_lamp(x, y, z, k=1):
    lathe([(0, 0), (.062, 0), (.066, .008), (.058, .018), (.03, .03), (.018, .05), (.016, .085), (.03, .10), (.058, .125), (.066, .155), (.056, .185), (.03, .198), (.03, .206), (0, .206)], brass, (x, y, z), 40); lathe([(.026, .206), (.032, .212), (.032, .232), (.02, .238), (.012, .25), (0, .25)], brass, (x, y, z), 32)
    c = lathe([(.026, .236), (.034, .262), (.040, .285), (.036, .315), (.026, .345), (.022, .40), (.023, .455)], lampglass, (x, y, z), 32, 'glass'); return (x, y, z + .275)
lampglass = mat('lamp glass', color=(.98, .98, .97), rough=.03, glass=True, double=True)
lamp(oil_lamp(dx - .42, dy + .1, dh), 24, (1, .52, .20), .012, 'lamp', .042)
# an open book, papers, ink
leafm = mat('old paper', 'rough_plaster_03', .6, (1.5, 1.32, 1.0), 1, nscale=.12); cover = mat('book cloth', 'brown_leather', .3, (.6, .42, .35), .9)
def book(x, y, z, turn):
    v, f, uv = [], [], []; n = 14
    for i in range(n + 1):
        t = i / n * 2 - 1; zz = .004 + .024 * (1 - abs(t) ** 2.2) - .016 * math.exp(-(t / .07) ** 2)
        for s in (-1, 1): v.append((t * .165, s * .115, zz)); uv.append((t * .16, s * .115))
    for i in range(n): a = 2 * i; f.append((a, a + 2, a + 3, a + 1))
    a = obj('pages', v, f, leafm, True, [tuple(c / .6 for c in uv[k]) for q in f for k in q], 'vx'); a['fine'] = .03; o = [a, box((-.175, -.125, 0), (.175, .125, .005), cover, .002)]
    for i in range(15):
        for s in (-1, 1): q = -.085 + i * .0125; t0, t1 = sorted((s * .03, s * (.135 if (i * 7 + s) % 5 else .10))); o.append(obj('line', [(t0, q, .0295 - 1.0 * (t0 / .165) ** 2 * .024 + .0006), (t1, q, .0285 - (abs(t1) / .165) ** 2.2 * .024 + .0008), (t1, q + .0022, .0285 - (abs(t1) / .165) ** 2.2 * .024 + .0008), (t0, q + .0022, .0295 - (t0 / .165) ** 2 * .024 + .0006)], [(0, 1, 2, 3)], iron, coll='vx'))
    return move(o, (x, y, z), turn)
book(dx + .02, dy - .06, dh, -.06)
for i, (w, d, h, a) in enumerate(((.17, .24, .035, .1), (.16, .22, .028, -.08), (.145, .21, .04, .16))): z = dh + (0, .035, .063)[i]; move([box((-w / 2, -d / 2, .003), (w / 2 - .004, d / 2, h - .003), leafm, .001), box((-w / 2, -d / 2 - .004, 0), (w / 2, d / 2 + .004, .003), cover, .001), box((-w / 2, -d / 2 - .004, h - .003), (w / 2, d / 2 + .004, h), cover, .001), box((-w / 2 - .003, -d / 2 - .004, 0), (-w / 2, d / 2 + .004, h), cover, .001)], (dx + .47, dy + .08, z), a)
lathe([(0, 0), (.028, 0), (.03, .01), (.026, .035), (.012, .042), (.012, .052), (.016, .054), (0, .054)], iron, (dx + .26, dy + .2, dh), 24)
# curtains
for y_ in wy:
    for s in (-1, 1): cloth('L', y_ + s * .60, .46, .04, 3.16, velvet, 5, .038, .16, .62)
    tube([(-H + .15, y_ - .95, 3.17), (-H + .15, y_ + .95, 3.17)], .017, brass); [lathe([(0, -.03), (.02, -.025), (.028, 0), (.02, .025), (0, .03)], brass, (-H + .15, y_ + s * .96, 3.17), 20) for s in (-1, 1)]; cloth('L', y_, .98, 1.86, 3.06, lace, 8, .012, .05, 1)
# pictures: hung from the rail
framed('courthouse', 'laurensCourt', 'R', 0, 2.02, gilt, mount, w=1.05, off=.34, border=.07)
framed('laurens', 'laurensAir', 'B', 2.05, 2.02, ebony, mount, w=.98); framed('uncle', 'dial', 'B', -1.75, 1.98, gilt, mount, h=.86); framed('college', 'gray1903', 'L', 0, 1.95, ebony, mount, h=.80)
anchor('desk', (dx, dy, dh + .12), (0, -1, 0), 1.35, .5, view=(1.15, 1.75, 1.62), to=(dx - .02, dy, .86), hit=(1.4, 1.3, .9))
room['stand'] = {'p': [.55, 3.2], 'yaw': 0}
V0 = {'enter': ((.5, -3.7, 1.62), (.2, 1, 1.35), 75), 'fire': ((-.9, -1.7, 1.55), (3.2, .5, 1.2), 62), 'desk': ((.9, 1.5, 1.5), (dx, dy, .95), 52), 'window': ((2.6, -1.0, 1.5), (-3.4, .7, 1.4), 68)}
finish(V0)
