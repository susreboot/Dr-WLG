"""What people brought, used and left in the barracks of 1947: sewing machines, a typewriter, a radio, tools, crates of surplus, washing, shaving things.
Every maker returns its pieces built round the origin, standing on z=0; move() puts them in place. bind() lends this file the helpers and materials of airbase.py."""
import math, random
from mathutils import Vector as V, Matrix
rad = math.radians
def bind(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and k not in OWN})

def turned(prof, m, at=(0, 0, 0), axis=(0, 0, 1), seg=14): return standing(lathe(prof, m, seg=seg), at, axis)
def prism(poly, t0, t1, m, axis='y', soft=0):
    """A shape cut from board or plate: poly holds (x, z) seen from the front, t0..t1 is the thickness along the axis."""
    n = len(poly); at = {'y': lambda a, b, t: (a, t, b), 'x': lambda a, b, t: (t, a, b), 'z': lambda a, b, t: (a, b, t)}[axis]; v = [at(a, b, t) for t in (t0, t1) for a, b in poly]
    o = obj('cut', v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if soft: bevel(o, soft, 1); apply(o); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=rad(40)); o['bake'] = 'vx'
    return boxuv(o)
def loft(rings, m, caps=True, sharp=45):
    """A skin over closed cross-sections of equal count."""
    n = len(rings[0]); v = [p for r in rings for p in r]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    if caps: f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]
    o = obj('loft', v, f, m, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=rad(sharp)); return boxuv(o)
def oval(c, a, b, ax, ay, n=12, sq=2.6):
    """One squarish cross-section round c in the plane of the vectors ax, ay."""
    f = lambda t: math.copysign(abs(t) ** (2 / sq), t); return [tuple(V(c) + V(ax) * a * f(math.cos(math.tau * (i + .5) / n)) + V(ay) * b * f(math.sin(math.tau * (i + .5) / n))) for i in range(n)]
def cloth_over(w, drop1, drop2, m, r=.014, seed=0, nu=12, nv=12, size=None, wave=.012):
    """Wet or folded cloth over a rail that runs along x at z=0."""
    q = random.Random(seed); a, b = q.random() * 6, q.random() * 6; L_ = drop1 + drop2
    def fn(u, t):
        s = t * L_ - drop1; arc = r * math.pi / 2; k = max(-1, min(1, s / arc)); e = max(0, abs(s) - arc); y = math.copysign(r * math.sin(abs(k) * math.pi / 2), s); z = r * math.cos(k * math.pi / 2) - e; f = min(1, e / .12)
        return (u - .5) * w * (1 - .05 * f) + .006 * math.sin(t * 9 + a), y + wave * f * math.sin(u * 11 + a) + wave * .5 * f * math.sin(u * 23 + b), z + .010 * f * math.sin(u * 5 + b)
    return grid('cloth', fn, nu, nv, m, size or MATS[m.name][0], lambda u, t: (u * w, t * L_))

# ---------- the sewing machine ----------
def sewing(seed=0, work=None):
    """A treadle machine of the kind in the school's photograph: black japanned head on an oak table with drawers, cast-iron stand, treadle, wheel and belt."""
    q = random.Random(seed); o = []; T = .745; blk, gold, wood, iron = japan, brass_, oak, castiron
    o += [box((-.46, -.215, T - .022), (.46, .215, T), wood, .004, 0), box((-.40, -.17, T - .10), (.40, .19, T - .022), wood, .003, 0)]
    for s in (-1, 1):   # two drawers a side, with turned pulls and a carcass
        x0, x1 = sorted((s * .275, s * .445)); o.append(box((x0, -.175, T - .30), (x1, .185, T - .022), wood, .004, 2))
        for k in range(2): z = T - .165 - k * .125; o += [box((x0 + .010, -.190, z), (x1 - .010, -.172, z + .108), wood, .004, 0), turned([(.004, 0), (.005, .008), (.013, .014), (.013, .020), (.007, .025), (0, .025)], gold, ((x0 + x1) / 2, -.190, z + .054), (0, -1, 0), 10)]
        # stand: two curved legs a side, joined by a scroll
        x = s * .335
        for e in (-1, 1): o.append(tube([(x, e * .17, .0), (x, e * .185, .02), (x, e * .10, .16), (x, e * .055, .32), (x, e * .12, .44), (x, e * .16, T - .30)], .0115, iron, 6, k=4)); o.append(turned([(.0, 0), (.020, 0), (.018, .012), (.008, .020), (0, .020)], iron, (x, e * .178, 0), seg=10))
        o += [tube([(x, -.055, .32), (x, 0, .27), (x, .055, .32), (x, 0, .37)], .008, iron, 6, closed=True, k=4), tube([(x, -.10, .16), (x, 0, .21), (x, .10, .16)], .008, iron, 6, k=4), tube([(x, -.17, .035), (x, .17, .035)], .009, iron, 6)]
    for z, y in ((.21, 0), (.41, .11)): o.append(tube([(-.335, y, z), (.335, y, z)], .009, iron, 6))
    # treadle grid, drive wheel, rod, belt
    M = Matrix.Translation((0, -.01, .085)) @ Matrix.Rotation(rad(9), 4, 'X'); tr = [box((-.19, y - .009, -.004), (.19, y + .009, .004), iron, .002, 0) for y in (-.13, -.13 / 2, 0, .13 / 2, .13)] + [box((x - .009, -.14, -.005), (x + .009, .14, .005), iron, .002, 1) for x in (-.185, -.09, 0, .09, .185)]
    for p in tr: p.matrix_basis = M @ p.matrix_basis
    o += tr; wx, wy, wz = .162, .03, .335; o.append(turned([(.142, -.010), (.156, -.010), (.158, -.004), (.153, 0), (.158, .004), (.156, .010), (.142, .010), (.142, -.010)], iron, (wx, wy, wz), (1, 0, 0), 30)); o.append(turned([(0, -.02), (.018, -.02), (.018, .02), (0, .02)], iron, (wx, wy, wz), (1, 0, 0), 10))
    for i in range(6): a = i * math.tau / 6 + .3; o.append(tube([(wx, wy + .015 * math.cos(a), wz + .015 * math.sin(a)), (wx, wy + .145 * math.cos(a), wz + .145 * math.sin(a))], .0055, iron, 5))
    o.append(tube([(wx - .02, wy - .05, wz - .04), (.13, -.10, .10)], .0045, iron, 5)); hx = .162
    for e in (-1, 1): o.append(tube([(wx, wy + e * .155, wz), (hx, .03 + e * .0595, T + .155)], .0028, leather, 5))
    # the head: bed, pillar, arm and nose in one casting
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); y0 = .03; o.append(box((-.185, y0 - .088, T), (.185, y0 + .088, T + .018), blk, .006, 0)); o.append(box((-.188, y0 - .091, T - .001), (.188, y0 + .091, T + .004), gold, .001, 0))
    body = [oval((.125, y0, T + .018), .050, .052, X, Y), oval((.125, y0, T + .035), .036, .036, X, Y), oval((.125, y0, T + .09), .029, .029, X, Y), oval((.122, y0, T + .14), .031, .029, X, Y), oval((.113, y0, T + .175), .036, .030, (.8, 0, .6), Y), oval((.085, y0, T + .200), .035, .028, (.25, 0, .97), Y), oval((.03, y0, T + .206), .027, .024, Z, Y), oval((-.05, y0, T + .204), .023, .021, Z, Y), oval((-.105, y0, T + .200), .026, .022, Z, Y), oval((-.13, y0, T + .196), .032, .024, Z, Y), oval((-.150, y0, T + .193), .034, .024, Z, Y), oval((-.156, y0, T + .193), .030, .020, Z, Y)]; o.append(loft(body, blk))
    o.append(box((-.158, y0 - .021, T + .120), (-.112, y0 + .021, T + .19), blk, .008, 2)); o.append(box((-.161, y0 - .018, T + .125), (-.157, y0 + .018, T + .222), chrome, .001, 2))
    o += [turned([(.0, 0), (.062, 0), (.066, .006), (.060, .012), (.066, .018), (.062, .024), (.030, .024), (.028, .032), (0, .032)], blk, (.150, y0, T + .155), (1, 0, 0), 26), turned([(.0610, 0), (.0668, .0062), (.0672, .0064), (.0615, 0)], chrome, (.1505, y0, T + .155), (1, 0, 0), 26), turned([(0, 0), (.024, 0), (.024, .008), (0, .010)], chrome, (.182, y0, T + .155), (1, 0, 0), 16)]
    # needle bar, presser foot, plate, tension discs, spool with its thread
    nx = -.135; o += [tube([(nx, y0, T + .125), (nx, y0, T + .062)], .0038, chrome, 6), tube([(nx, y0, T + .065), (nx, y0, T + .022)], .0011, chrome, 4), tube([(nx, y0 + .014, T + .125), (nx, y0 + .014, T + .036)], .0045, chrome, 6), box((nx - .010, y0 - .020, T + .0215), (nx + .010, y0 + .018, T + .0245), chrome, .001), box((nx - .030, y0 - .030, T + .018), (nx + .030, y0 + .030, T + .0195), chrome, 0), tube([(nx, y0 + .018, T + .11), (nx, y0 + .05, T + .105), (nx, y0 + .062, T + .09)], .003, chrome, 5)]
    o += [turned([(0, 0), (.013, 0), (.013, .003), (.006, .005), (.006, .009), (.008, .012), (.004, .016), (0, .016)], chrome, (-.10, y0 - .023, T + .196), (0, -1, 0), 12), tube([(.02, y0, T + .228), (.02, y0, T + .285)], .0022, chrome, 5), turned([(0, 0), (.013, 0), (.013, .004), (.0095, .005), (.0105, .02), (.0095, .036), (.013, .037), (.013, .041), (0, .041)], thread[seed % len(thread)], (.02, y0, T + .230), seg=12)]
    o.append(tube([(.011, y0 - .003, T + .25), (-.06, y0 - .012, T + .232), (-.10, y0 - .036, T + .205), (-.128, y0 - .024, T + .218), (nx, y0 - .003, T + .13), (nx, y0 - .003, T + .03)], .0006, linen, 3, k=3))
    for x0, x1, z in ((-.09, .075, T + .186), (-.08, .07, T + .220)): o.append(box((x0, y0 - .0285, z), (x1, y0 - .0255 + .002, z + .0014), gold, 0, 0))
    if work:   # the piece being sewn, under the foot and down over the front edge
        a = q.random() * 6
        def fn(u, t):
            x = -.40 + u * .37 + .02 * math.sin(t * 5 + a); y = .13 - t * .42; over = max(0, -.217 - y); z = T + .0205 + .010 * max(0, math.sin(u * 9 + t * 4 + a)) * min(1, abs(y - y0) / .06) + (.006 * math.sin(u * 17 + a) if t < .3 else 0)
            if x < -.19 or abs(y - y0) > .10: z -= .016 * min(1, max((-.19 - x) / .03, (abs(y - y0) - .10) / .02, 0))
            return x, y if not over else -.222 - .012 * abs(math.sin(u * 8 + a)) - over * .10, max(z, T + .003) - over * 1.6
        c = grid('work', fn, 14, 16, work, MATS[work.name][0], lambda u, t: (u * .37, t * .5)); c['fine'] = .05; o.append(c)
    return o

# ---------- typewriter ----------
def typewriter(page):
    """A standard office typewriter of the 1930s or 40s, a sheet in the roller, no maker's name."""
    o = []; B = crinkle; w = .165
    side = [(-.165, .012), (-.165, .040), (-.080, .072), (-.030, .125), (.020, .152), (.120, .152), (.135, .130), (.135, .012)]
    for s in (-1, 1): a, b = sorted((s * w, s * (w - .016))); o.append(prism(side, a, b, B, 'x', .003))
    o += [box((-w, -.165, .010), (w, .135, .022), B, .003, 0), box((-w + .016, .118, .02), (w - .016, .135, .145), B, .003, 0), box((-w + .016, -.168, .012), (w - .016, -.155, .036), B, .003, 0), prism([(-.030, .118), (.012, .150), (.030, .150), (.030, .142), (.014, .142), (-.024, .112)], -w + .016, w - .016, B, 'x')]
    for x in (-1, 1): o += [turned([(0, 0), (.012, 0), (.013, .010), (0, .010)], rubber, (x * .14, y, 0), seg=8) for y in (-.145, .115)]
    # type basket: a fan of bars lying in a half circle
    for i in range(21): a = rad(202 + i * 136 / 20); o.append(tube([(.062 * math.cos(a), .020 + .010 * math.sin(a), .128 + .012), (.088 * math.cos(a) * 1.0, -.012 + .052 * math.sin(a) * .9, .098 + .012 * math.sin(a))], .0014, chrome, 3))
    o += [turned([(.018, 0), (.046, 0), (.048, .004), (.046, .007), (.010, .007), (.010, .012), (0, .012)], B, (s * .098, .035, .152), seg=18) for s in (-1, 1)]
    o.append(tube([(-.07, -.01, .158), (-.02, .040, .172), (.02, .040, .172), (.07, -.01, .158)], .0018, rubber, 3, k=3))
    # keys: four rows on their levers, space bar
    v, f = [], []
    for r in range(4):
        y, z = -.140 + r * .0225, .050 + r * .0135
        for c in range(11 if r % 2 else 10):
            x = (c - (5 if r % 2 else 4.5)) * .0232 - .003 * (r % 2); o.append(turned([(.0076, 0), (.0082, .0012), (.0076, .0032), (0, .0026)], keycap, (x, y, z), (0, -.12, 1), 9)); p = len(v); v += [(x - .001, y, z - .001), (x + .001, y, z - .001), (x + .001, y + .035, z - .026), (x - .001, y + .035, z - .026)]; f.append((p, p + 1, p + 2, p + 3))
    o.append(boxuv(obj('levers', v, f, chrome, coll='vx'))); o.append(box((-.072, -.163, .040), (.072, -.152, .047), rubber, .003, 0))
    # carriage: rails, roller with knobs, paper table, bail, return lever
    cx = .022; zc = .176; o += [box((cx - .19, .055, .155), (cx + .19, .100, .163), chrome, .001, 0), turned([(0, -.150), (.0185, -.150), (.0185, .150), (0, .150)], rubber, (cx, .072, zc), (1, 0, 0), 18), tube([(cx - .178, .072, zc), (cx + .178, .072, zc)], .004, chrome, 6), tube([(cx - .15, .049, zc + .012), (cx + .15, .049, zc + .012)], .0022, chrome, 5)]
    o += [turned([(0, 0), (.0175, 0), (.0185, .003), (.0175, .018), (.012, .021), (0, .021)], rubber, (cx + s * .160, .072, zc), (s, 0, 0), 14) for s in (-1, 1)]
    o += [box((cx + s * .152 - .003, .040, .150), (cx + s * .152 + .003, .115, .196), B, .001) for s in (-1, 1)]; o.append(prism([(.092, .165), (.128, .238), (.131, .238), (.096, .163)], cx - .13, cx + .13, B, 'x')); o.append(tube([(cx - .158, .062, .178), (cx - .186, .045, .186), (cx - .205, .012, .188)], .0036, chrome, 6, k=3))
    def sh(u, t): a = rad(-70 + 160 * min(1, t / .22)); k = max(0, t - .22) / .78 * .19; return cx + (u - .5) * .205, .072 - .0193 * math.cos(a) + k * .42 + (.026 if t > .22 else 0) * min(1, k / .02) * 0, zc + .0193 * math.sin(a) + k * .90 - .03 * (k / .19) ** 2 * (1 - .4 * u)
    s = grid('page', sh, 5, 14, page, .6, lambda u, t: (u * .2, t * .28)); s['fine'] = .05; o.append(s); return o

# ---------- radio ----------
def radio():
    """A small wooden table radio of the late 1930s: rounded cabinet, cloth behind slats, a dial and two knobs."""
    o = []; w, d, h = .20, .095, .205; pr = [(-w, .008), (-w, h - .055), (-w + .008, h - .028), (-w + .028, h - .008), (-w + .055, h), (w - .055, h), (w - .028, h - .008), (w - .008, h - .028), (w, h - .055), (w, .008)]; o.append(prism(pr, -d + .012, d, veneer, 'y', .003)); face_ = [(x * .985, .012 + (z - .012) * .985) for x, z in pr]; o.append(prism(face_, -d, -d + .012, veneer, 'y', .003))
    o += [box((-.175, -d - .0010, .055), (.030, -d + .001, .178), grille, 0, 0)] + [box((-.180, -d - .006, .066 + i * .023), (.034, -d, .074 + i * .023), veneer, .002, 0) for i in range(5)] + [box((-.184, -d - .007, .048), (-.174, -d, .186), veneer, .002, 2), box((.028, -d - .007, .048), (.038, -d, .186), veneer, .002, 2)]
    o += [turned([(0, 0), (.050, 0), (.050, .001), (0, .001)], dial, (.112, -d - .0005, .118), (0, -1, 0), 26), turned([(.049, 0), (.055, 0), (.056, .004), (.052, .007), (.049, .005)], brass_, (.112, -d, .118), (0, -1, 0), 26), box((.1112, -d - .004, .116), (.1128, -d - .0025, .160), hard, 0)]
    for i in range(19): a = rad(-30 + i * 240 / 18); r0 = .034 if i % 3 else .029; p, c = V((.112, -d - .0018, .118)), V((math.cos(a), 0, math.sin(a))); o.append(tube([p + c * r0, p + c * .043], .0007, rubber, 3))
    for x in (.072, .152): o.append(turned([(0, 0), (.013, 0), (.0135, .003), (.0115, .015), (0, .017)], rubber, (x, -d, .040), (0, -1, 0), 14))
    o += [box((s * .15 - .03, -d + .015, 0), (s * .15 + .03, d - .015, .008), rubber, .001) for s in (-1, 1)]; o.append(tube([(.10, d, .05), (.13, d + .03, .012), (.20, d + .03, .004), (.27, d + .01, .004)], .003, rubber, 5, k=3)); return o

# ---------- workshop ----------
def handsaw():
    """Lies flat, blade towards +x."""
    n = 54; top = [(.0, .055), (.30, .050), (.62, .020), (.632, .0)]; teeth = [(.632 - .632 * i / n, -.040 - (.004 if i % 2 else 0)) for i in range(n + 1)]; o = [prism(top + teeth, .0100, .0112, steel_, 'z')]
    grip = [(.04, .060), (-.005, .078), (-.045, .070), (-.070, .058), (-.066, .044), (-.085, .020), (-.094, -.020), (-.108, -.040), (-.098, -.058), (-.070, -.056), (-.050, -.046), (.0, -.050), (.035, -.040), (.030, -.030), (-.020, -.028), (-.045, -.010), (-.050, .018), (-.036, .036), (-.010, .030), (.0, -.005), (.040, .0)]; o.append(prism(grip, 0, .021, beech, 'z', .004)); o += [turned([(0, 0), (.006, 0), (.006, .0015), (0, .002)], brass_, (x, y, .021), seg=8) for x, y in ((.022, .040), (.024, .015), (-.02, .058))]; return o
def hammer():
    o = [loft([oval((x, 0, .014), a, b, (0, 1, 0), (0, 0, 1), 10) for x, a, b in ((-.02, .010, .0075), (.07, .010, .0075), (.16, .0125, .0085), (.24, .0145, .010), (.29, .016, .011), (.30, .013, .009))], beech)]; o.append(box((-.036, -.012, .002), (-.010, .012, .027), hard, .003)); o.append(turned([(0, 0), (.0125, 0), (.0135, .004), (.0135, .016), (.009, .022), (.009, .034), (0, .034)], steel_, (-.023, -.046, .0145), (0, 1, 0), 12))
    for s in (-1, 1): o.append(loft([oval((-.023 + s * .006, y, z), a, b, (1, 0, 0), (0, 0, 1), 6) for y, z, a, b in ((.010, .015, .006, .010), (.040, .017, .0055, .006), (.066, .008, .005, .0025), (.076, .002, .004, .001))], steel_))
    return o
def plane():
    """A wooden jack plane with its iron and wedge."""
    return [box((-.19, -.034, 0), (.19, .034, .062), beech, .005, 0), prism([(-.020, .060), (.008, .012), (.012, .012), (-.012, .118), (-.016, .118)], -.024, .024, steel_, 'y'), prism([(-.024, .060), (-.022, .100), (-.014, .108), (.004, .055)], -.022, .022, oak, 'y', .002), prism([(-.155, .058), (-.150, .118), (-.128, .150), (-.108, .148), (-.112, .130), (-.120, .112), (-.108, .080), (-.092, .058)], -.012, .012, beech, 'y', .004), turned([(0, 0), (.013, 0), (.011, .010), (.017, .022), (.013, .034), (0, .036)], beech, (.14, 0, .061), seg=12)]
def chisel(w=.02, m=None): return [loft([oval((x, 0, .013), a, a, (0, 1, 0), (0, 0, 1), 8, 2) for x, a in ((-.125, .010), (-.115, .0135), (-.05, .0125), (-.012, .0095), (0, .0075))], m or beech), box((0, -w / 2, .011), (.13, w / 2, .015), steel_, .001, 0), prism([(.13, .011), (.143, .011), (.13, .015)], -w / 2, w / 2, steel_, 'y'), turned([(.0135, 0), (.0135, .008), (.012, .008)], brass_, (-.122, 0, .013), (1, 0, 0), 8)]
def square(): return [box((-.012, -.012, 0), (.012, .11, .016), oak, .002, 1), box((-.010, -.002, .007), (.20, .030, .009), steel_, 0, 0)] + [turned([(0, 0), (.004, 0), (0, .001)], brass_, (0, y, .016), seg=6) for y in (.03, .06, .09)]
def brace():
    """Carpenter's brace with an auger bit, lying down."""
    p = [(-.17, 0, .02), (-.10, 0, .02), (-.075, .02, .02), (-.07, .095, .02), (.03, .095, .02), (.035, .02, .02), (.06, 0, .02), (.11, 0, .02)]; return [tube(p, .0055, steel_, 7, k=3), turned([(0, 0), (.034, .002), (.038, .010), (.030, .022), (.012, .030), (0, .030)], beech, (-.195, 0, .036), (1, 0, 0), 16), turned([(.007, 0), (.014, .010), (.015, .04), (.012, .07), (.007, .08)], beech, (-.060, .095, .02), (1, 0, 0), 12), turned([(0, 0), (.012, 0), (.013, .02), (.010, .045), (0, .05)], hard, (.10, 0, .02), (1, 0, 0), 10)] + [tube([(.15 + .012 * i, .006 * math.cos(i * 1.7), .02 + .006 * math.sin(i * 1.7)) for i in range(11)], .0028, steel_, 4, k=2)]
def folding_rule(): return [move(box((0, -.008, i * .0032), (.20, .008, .003 + i * .0032), rulewood, 0, 0), (0, 0, 0), t) for i, t in enumerate((0, .5, -.02))]
def shavings(n, r, seed=1):
    """Curls off a plane."""
    q = random.Random(seed); v, f = [], []
    for _ in range(n):
        a, d = q.random() * math.tau, r * q.random() ** .7; c = V((d * math.cos(a), d * math.sin(a), 0)); t = q.random() * math.tau; ax, sd = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0)); w = q.uniform(.010, .024); r0 = q.uniform(.006, .014); m = q.randint(7, 11); k = len(v); dr = q.uniform(.003, .010)
        for i in range(m + 1): b = i * .62; rr = r0 * (1 - .035 * i); p = c + sd * rr * math.sin(b) + ax * i * dr * .5 + V((0, 0, .0012 + r0 - rr * math.cos(b))); v += [p - ax * w / 2, p + ax * w / 2]
        f += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(m)]
    o = obj('shavings', v, f, curl, True, coll='vx'); o['fine'] = 1; return [boxuv(o)]
def vise():
    """Bench vise: wooden jaws, steel screw and a sliding bar. Hangs on the front edge at y=0, jaw towards -y, top at z=0."""
    return [box((-.11, -.030, -.15), (.11, 0, 0), beech, .006, 0), box((-.11, -.105, -.15), (.11, -.070, .0), beech, .008, 0), tube([(0, .0, -.085), (0, -.165, -.085)], .0125, steel_, 10), turned([(0, 0), (.020, 0), (.022, .006), (.022, .026), (.016, .034), (0, .034)], hard, (0, -.150, -.085), (0, -1, 0), 12), tube([(-.085, -.166, -.115), (.085, -.166, -.055)], .0062, steel_, 7)] + [turned([(0, -.008), (.010, -.006), (.010, .006), (0, .008)], steel_, (s * .085, -.166, -.085 + s * .030), (1, 0, .35), 8) for s in (-1, 1)] + [tube([(s * .075, 0, -.115), (s * .075, -.10, -.115)], .008, steel_, 7) for s in (-1, 1)]
def workbench(l=2.3, w=.62, h=.86):
    o = []; q = random.Random(3)
    for i in range(4): a = -w / 2 + i * w / 4; b = box((-l / 2 + q.uniform(-.004, .006), a + .001, h - .052), (l / 2 + q.uniform(-.006, .004), a + w / 4 - .001, h + q.uniform(-.0015, 0)), benchtop, .004, 0); b['fine'] = .12; o.append(b)
    for x in (-l / 2 + .16, 0, l / 2 - .16):
        for y in (-w / 2 + .05, w / 2 - .05): o.append(box((x - .043, y - .043, 0), (x + .043, y + .043, h - .052), pine2, .005, 2))
        o += [box((x - .02, -w / 2 + .09, h - .15), (x + .02, w / 2 - .09, h - .052), pine2, .003, 1), box((x - .02, -w / 2 + .09, .14), (x + .02, w / 2 - .09, .23), pine2, .003, 1)]
    o.append(box((-l / 2 + .02, -w / 2 + .006, h - .19), (l / 2 - .02, -w / 2 + .030, h - .052), pine2, .003, 0))
    for i in range(3): y = -w / 2 + .10 + i * .145; o.append(box((-l / 2 + .06, y, .23), (l / 2 - .06 + q.uniform(-.02, .02), y + .137, .252), pine2, .002, 0))
    o += [turned([(0, 0), (.008, 0), (.007, .003), (0, .004)], hard, (x + dx, -w / 2 + .006, h - .12 + dx), (0, -1, 0), 6) for x in (-l / 2 + .16, 0, l / 2 - .16) for dx in (-.025, .025)]; return o
def toolbox():
    """An open carpenter's box with a round handle, half full."""
    e = [(-.115, 0), (-.115, .13), (-.03, .26), (.03, .26), (.115, .13), (.115, 0)]; o = [prism(e, s * .30 - .010, s * .30 + .010, pine2, 'x', .002) for s in (-1, 1)] + [box((-.29, s * .110 - .008, .0), (.29, s * .110 + .008, .125), pine2, .003, 0) for s in (-1, 1)] + [box((-.29, -.10, 0), (.29, .10, .014), pine2, .001, 0), tube([(-.32, 0, .225), (.32, 0, .225)], .015, beech, 10)]
    a = handsaw(); [setattr(p, 'matrix_basis', Matrix.Translation((-.17, .068, .125)) @ Matrix.Rotation(rad(90), 4, 'X') @ Matrix.Rotation(rad(-6), 4, 'Z') @ Matrix.Scale(.72, 4) @ p.matrix_basis) for p in a]; o += a
    for k, (x, y, t, th) in enumerate(((-.12, -.05, .25, 24), (.06, .02, -.3, 32), (.12, -.04, .1, 18))): c = hammer() if k == 1 else chisel(.016 + .008 * k); M = Matrix.Translation((x, y, .045)) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Rotation(rad(-th), 4, 'Y'); [setattr(p, 'matrix_basis', M @ p.matrix_basis) for p in c]; o += c
    return o
def stool(h=.46, unfinished=True):
    o = [box((-.17, -.125, h - .028), (.17, .125, h), pine2, .006, 0)]
    for a in (-1, 1): o.append(prism([(-.105, 0), (-.055, 0), (0, .07), (.055, 0), (.105, 0), (.090, h - .028), (-.090, h - .028)], a * .125 - .011, a * .125 + .011, pine2, 'x', .002))
    for s in (-1, 1): o.append(box((-.114, s * .088 - .008, h - .095), (.114, s * .088 + .008, h - .028), pine2, .002, 0))
    return o

# ---------- surplus ----------
def crate(l=.62, w=.42, h=.36, seed=0, lid=None):
    """A slatted shipping crate, cleats outside at the corners, nail heads rusting."""
    q = random.Random(seed); o = [box((-l / 2, -w / 2, .02), (l / 2, w / 2, .034), cratewood, .002, 0)] + [box((s * l * .36 - .035, -w / 2, 0), (s * l * .36 + .035, w / 2, .02), cratewood, .002, 1) for s in (-1, 1)]; n = 3; hh = (h - .034) / n
    for i in range(n):
        z0, z1 = .034 + i * hh + .006, .034 + (i + 1) * hh - .004
        for s in (-1, 1): o += [box((-l / 2 - q.uniform(0, .006), min(s * w / 2, s * (w / 2 - .013)), z0), (l / 2 + q.uniform(0, .006), max(s * w / 2, s * (w / 2 - .013)), z1 + q.uniform(-.004, .002)), cratewood, .002, 0), box((min(s * l / 2, s * (l / 2 - .015)), -w / 2 + .013, z0), (max(s * l / 2, s * (l / 2 - .015)), w / 2 - .013, z1), cratewood, .002, 1)]
        for s in (-1, 1):
            for e in (-1, 1): o += [turned([(0, 0), (.0042, 0), (0, .0008)], rust, (e * (l / 2 - .035), s * (w / 2 + .012), z), (0, s, 0), 5) for z in (z0 + .025, z1 - .025)]
    for s in (-1, 1):
        for e in (-1, 1): o += [box((e * (l / 2 - .035) - .03, min(s * w / 2, s * (w / 2 + .012)), .02), (e * (l / 2 - .035) + .03, max(s * w / 2, s * (w / 2 + .012)), h), cratewood, .002, 2)]
    if lid is not None:
        b = [box((-l / 2 + .002, -w / 2 + i * w / 4 + .002, h), (l / 2 - .002, -w / 2 + (i + 1) * w / 4 - .002, h + .014), cratewood, .002, 0) for i in range(4)] + [box((s * l * .32 - .03, -w / 2 + .01, h + .014), (s * l * .32 + .03, w / 2 - .01, h + .027), cratewood, .002, 1) for s in (-1, 1)]; o += move(b, lid[:3], lid[3], pivot=(0, 0, 0))
    return o
def jerrycan():
    """The 5-gallon can: pressed ribs in the sides, three handles, a flip cap."""
    p = olive; o = [box((-.172, -.080, .004), (.172, .080, .425), p, .022, 2), box((-.176, -.004, .010), (.176, .004, .422), p, .003, 2)]
    for s in (-1, 1): o += [beam((-.10, s * .080, .12), (.10, s * .080, .32), .028, .010, p, up=(0, 1, 0)), beam((-.10, s * .080, .32), (.10, s * .080, .12), .028, .010, p, up=(0, 1, 0))] + [tube([(-.12, s * .081, .10), (.12, s * .081, .10), (.12, s * .081, .34), (-.12, s * .081, .34)], .006, p, 5, closed=True, k=1)]
    o += [tube([(-.09, y, .415), (-.082, y, .455), (.055, y, .455), (.063, y, .415)], .0085, p, 6, k=2) for y in (-.048, 0, .048)] + [turned([(0, 0), (.030, 0), (.031, .028), (.027, .036), (0, .038)], p, (.120, 0, .418), (.25, 0, 1), 14), tube([(.150, -.02, .43), (.158, -.02, .475), (.158, .02, .475), (.150, .02, .43)], .003, hard, 5, k=2)]; return o
def canteen(m):
    """Felt-lined cover, metal neck and cap, strap."""
    n = 14; o = [loft([[(a * f * math.cos(math.tau * i / n), b * f * math.sin(math.tau * i / n) + .010 * k, z) for i in range(n)] for z, f, k in ((0, .78, 0), (.008, .93, 0), (.05, 1, 0), (.12, 1, 0), (.150, .90, 0), (.168, .62, 0), (.176, .30, 0))], m, True, 60) for a, b in ((.062, .038),)]; o += [turned([(.016, 0), (.016, .010), (.019, .010), (.019, .030), (.016, .033), (0, .033)], rubber, (0, 0, .174), seg=12), tube([(-.055, -.030, .13), (-.02, -.041, .165), (.02, -.041, .165), (.055, -.030, .13)], .006, m, 5, k=2)]; return o
def mess_tins(n=4):
    o = []
    for i in range(n): z = i * .017; o.append(loft([[(a * math.cos(math.tau * j / 18), b * math.sin(math.tau * j / 18), z + zz) for j in range(18)] for a, b, zz in ((.072, .055, .0), (.088, .068, .006), (.094, .074, .034), (.098, .078, .036), (.092, .072, .034), (.084, .064, .008))], alu_, False, 60)); 
    o.append(tube([(.095, 0, n * .017 + .012), (.14, 0, n * .017 + .017), (.205, .006, n * .017 + .014), (.205, -.006, n * .017 + .014), (.14, 0, n * .017 + .017)], .0035, alu_, 5, k=2)); return o
def helmet(m):
    """The steel shell, open side down."""
    n = 26; rows = [(1.0, .0), (1.0, .010), (.965, .030), (.93, .070), (.84, .115), (.66, .150), (.40, .170), (.14, .177)]
    def pt(f, z, a): c, s = math.cos(a), math.sin(a); fl = max(0, 1 - z / .035); return ((.132 + .012 * fl * (c > 0)) * f * c, .112 * f * s, z + .012 * (1 - c) * .5 * fl - .010 * abs(s) * fl)
    v = [[pt(f, z, math.tau * i / n) for i in range(n)] for f, z in rows]; o = [loft(v, m, True, 80)]; o.append(tube([pt(1.004, .004, math.tau * i / n) for i in range(n)], .0022, m, 4, closed=True, k=1)); return o
def rope(r=.13, turns=4, m=None):
    p = [(r * (1 - .03 * math.sin(i * .9)) * math.cos(i * math.tau / 12), r * math.sin(i * math.tau / 12), .012 + (i / 12) * .0165 + .003 * math.sin(i * 2.1)) for i in range(int(turns * 12) + 1)]; return [tube(p, .0095, m or hemp, 6, k=2)]
def straw(l, w, z, n=90, seed=2):
    """Packing excelsior, thin curled strips."""
    q = random.Random(seed); v, f = [], []
    for _ in range(n):
        c = V((q.uniform(-l, l), q.uniform(-w, w), z + q.uniform(0, .035))); a = q.random() * math.tau; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)) * .0022; k = len(v); m = 5; b = q.uniform(-.03, .03)
        for i in range(m): t = i / (m - 1) - .5; p = c + d * t * .13 + V((-d.y, d.x, 0)) * b * math.cos(t * 5) + V((0, 0, .02 * math.cos(t * 4 + b * 60))); p.x = max(-l, min(l, p.x)); p.y = max(-w, min(w, p.y)); v += [p - s, p + s]
        f += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(m - 1)]
    o = obj('straw', v, f, curl, coll='vx'); o['fine'] = 1; return [boxuv(o)]

# ---------- wash day ----------
def washtub():
    r = [(0, .010), (.215, .010), (.218, 0), (.222, .010), (.232, .070), (.236, .076), (.236, .084), (.240, .088), (.262, .215), (.266, .221), (.266, .229), (.270, .233), (.276, .262), (.283, .268), (.281, .276), (.272, .272), (.256, .20), (.224, .025), (0, .022)]; o = [lathe(r, galv, seg=36)]
    for s in (-1, 1): o += [box((s * .270 - .006, -.045, .222), (s * .270 + .006 + s * .006, .045, .256), galv, .003), tube([(s * .278, -.036, .240), (s * .315, -.040, .236), (s * .325, 0, .232), (s * .315, .040, .236), (s * .278, .036, .240)], .005, galv, 6, k=3)]
    water = lathe([(0, 0), (.245, 0)], suds, (0, 0, .160), 30); return o + [water]
def washboard():
    """Lies on its back; the ribbed zinc faces up."""
    n = 26; f = lambda u, t: ((u - .5) * .27, (t - .5) * .34 + .045, .010 + .0045 * math.sin(t * n * math.pi)); z = grid('zinc', f, 1, n * 3, galv, .5); z['fine'] = 1; o = [z, box((-.135, -.135, .002), (.135, .22, .006), pine2, 0, 1)]
    for s in (-1, 1): a, b = sorted((s * .135, s * .162)); o.append(box((a, -.33, 0), (b, .25, .022), pine2, .004, 1))
    return o + [box((-.135, .205, 0), (.135, .245, .022), pine2, .004, 0), box((-.135, -.160, 0), (.135, -.125, .020), pine2, .003, 0)]
def airer(w=.95, h=1.12):
    """A folding wooden clothes horse in two leaves with washing on it."""
    o = []
    for s in (-1, 1):
        for x in (-w / 2, w / 2): o.append(beam((x, s * .24, 0), (x, s * .02, h), .020, .030, pine2, up=(1, 0, 0)))
        for k in (.38, .70, .96): y = s * (.24 - .22 * k); o.append(tube([(-w / 2 - .004, y, h * k), (w / 2 + .004, y, h * k)], .0085, beech, 7))
    rail = lambda s, k: (s * (.24 - .22 * k), h * k + .0)
    for s, k, x, wd, a, b, m, sd in ((-1, .96, -.20, .46, .56, .44, khaki, 3), (-1, .96, .27, .30, .40, .36, linen, 5), (1, .70, .10, .54, .34, .30, denim, 7), (-1, .38, -.05, .34, .22, .20, linen, 9)): y, z = rail(s, k); c = cloth_over(wd, a, b, m, .013, sd, wave=.010); o.append(move(c, (x, y, z)))
    for i, x in enumerate((-.38, -.30, .30, .39)):   # socks over the lower rail
        y, z = rail(1, .38); prof = [(-.030, .0), (.030, .0), (.030, -.17), (.085, -.215), (.080, -.245), (.0, -.240), (-.030, -.20)]; c = prism(prof, -.006, .006, wool2 if i < 2 else wool, 'x', .004); o.append(move(c, (x, y + .012, z + .012)))
    return o
def coffeepot(m, rim):
    """Speckled enamel, hinged lid, soot at the bottom."""
    o = [lathe([(0, 0), (.080, 0), (.084, .004), (.080, .030), (.062, .150), (.056, .178), (.060, .183), (.056, .186), (0, .186)], m, seg=26), lathe([(.057, .186), (.052, .200), (.030, .212), (.010, .216), (.008, .222), (.013, .230), (.011, .238), (0, .240)], m, seg=22), lathe([(.0585, .181), (.0615, .184), (.0585, .187)], rim, seg=26)]
    o.append(loft([oval(c, a, b, u, (0, 1, 0), 8, 2) for c, a, b, u in (((.066, 0, .085), .030, .020, (-.35, 0, .94)), ((.098, 0, .125), .018, .013, (-.6, 0, .8)), ((.122, 0, .165), .011, .010, (-.7, 0, .7)), ((.140, 0, .182), .009, .009, (-.6, 0, .8)))], m)); o.append(tube([(-.057, 0, .172), (-.100, 0, .170), (-.118, 0, .130), (-.108, 0, .075), (-.074, 0, .050)], .0065, rim, 7, k=3)); return o

# ---------- in the pocket and on the locker ----------
def razor_kit():
    """Leather case open flat, safety razor, brush, soap in a mug, a round mirror on its stand, a comb."""
    o = [box((-.13, -.075, 0), (.13, .075, .006), leather, .003, 0), box((-.13, .078, 0), (.13, .140, .018), leather, .006, 0)]
    r = [tube([(0, 0, .010), (.082, 0, .010)], .0052, chrome, 8), turned([(.0052, 0), (.0066, .002), (.0052, .004)], chrome, (.02, 0, .010), (1, 0, 0), 8), box((-.006, -.021, .006), (.003, .021, .0125), chrome, .002, 1)]; o += move(r, (-.07, -.03, .004), .25)
    o += move([turned([(0, 0), (.014, 0), (.015, .004), (.009, .016), (.012, .034), (.010, .044), (.012, .050), (.019, .085), (.016, .097), (0, .101)], bristle, (0, 0, .014), (1, 0, 0), 12), turned([(0, -.0004), (.0144, -.0004), (.0154, .004), (.0094, .016), (.0124, .034), (.0104, .0445)], keycap, (0, 0, .014), (1, 0, 0), 12)], (-.03, .022, .006), -.3)
    o += move([box((-.062, -.013, 0), (.062, .013, .004), rubber, .001, 0)], (.07, -.045, .006), .5); m = mug(white, 0, 0, 0, turn=2.2, rim=rubber, r=.036, h=.062); o += move(m, (.17, .055, 0)); o.append(lathe([(0, 0), (.034, 0)], suds, (.17, .055, .048), 14)); return o
def mirror():
    M = Matrix.Translation((0, 0, .105)) @ Matrix.Rotation(rad(78), 4, 'X'); o = [lathe([(0, .003), (.070, .003)], glassy, seg=26), lathe([(.068, .003), (.072, .006), (.077, .003), (.077, -.003), (0, -.004)], chrome, seg=26)]
    for p in o: p.matrix_basis = M @ p.matrix_basis
    return o + [tube([(-.082, .002, .105), (-.078, .012, .012), (-.05, .03, .003), (.05, .03, .003), (.078, .012, .012), (.082, .002, .105)], .0022, chrome, 5, k=2), tube([(-.05, .03, .003), (-.05, -.05, .003), (.05, -.05, .003), (.05, .03, .003)], .0022, chrome, 5, k=1)]
def harmonica():
    o = [box((-.050, -.013, .0045), (.050, .013, .0125), beech, .0005, 0)]
    for z0, z1 in ((0, .0045), (.0125, .0175)): o.append(box((-.052, -.0125, z0), (.052, .0135, z1), chrome, .0022, 0))
    v = [(x + dx, -.01305, z) for i in range(10) for x in (-.045 + i * .0095,) for dx, z in ((0, .0062), (.0055, .0062), (.0055, .0112), (0, .0112))]; o.append(boxuv(obj('holes', v, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(10)], rubber, coll='vx'))); return o
def letters(ink, n=3, seed=1):
    """Envelopes and a letter somebody was reading; the writing is only the look of writing."""
    q = random.Random(seed); o = []
    for i in range(n): b = [box((-.082, -.048, 0), (.082, .048, .0016), paperm[i % 2], 0, 0), box((.052, .018, .0016), (.074, .042, .0019), thread[i % len(thread)], 0, 0)] + [box((-.03, -.004 - k * .014, .0016), (.03 - k * .008, -.0025 - k * .014, .0018), ink, 0, 0) for k in range(3)]; o += move(b, (q.uniform(-.03, .03), q.uniform(-.02, .02), i * .0022), q.uniform(-.5, .5))
    return o
OWN = {k for k in globals() if not k.startswith('__')} - {'rad', 'math', 'random', 'V', 'Matrix'}
def open_locker(paint, cloths, seed=0):
    """A plywood foot locker standing open, tray and all, somebody half unpacked. Hinged at the back (+y)."""
    w, d, h = .39, .20, .235; q = random.Random(seed); o = [box((-w, -d, .022), (w, d, .032), paint, 0, 0), box((-w, -d, .022), (w, -d + .010, h), paint, .002, 0), box((-w, d - .010, .022), (w, d, h), paint, .002, 0)] + [box((min(s * w, s * (w - .010)), -d + .010, .022), (max(s * w, s * (w - .010)), d - .010, h), paint, .002, 1) for s in (-1, 1)] + [box((s * .30 - .02, -d, 0), (s * .30 + .02, d, .022), paint, .002, 1) for s in (-1, 1)]
    lid = [box((-w, -2 * d, .088), (w, 0, .098), paint, .002, 0), box((-w, -2 * d, 0), (w, -2 * d + .010, .088), paint, .002, 0), box((-w, -.010, 0), (w, 0, .088), paint, .002, 0)] + [box((min(s * w, s * (w - .010)), -2 * d + .010, 0), (max(s * w, s * (w - .010)), -.010, .088), paint, .002, 1) for s in (-1, 1)] + [box((-.022, -2 * d - .005, -.02), (.022, -2 * d, .035), hard, .001)]; M = Matrix.Translation((0, d, h)) @ Matrix.Rotation(rad(-99), 4, 'X')
    for p in lid: p.matrix_basis = M @ p.matrix_basis
    for s in (-1, 1):
        for e in (-1, 1): o.append(box((min(s * w, s * (w + .004)) - (.018 if s > 0 else 0), min(e * d, e * (d + .004)) - (.018 if e > 0 else 0), .02), (max(s * w, s * (w + .004)) + (.018 if s < 0 else 0), max(e * d, e * (d + .004)) + (.018 if e < 0 else 0), .07), hard, 0))
    o += [tube([(-.20, d - .012, h + .002), (-.20, d + .02, h + .17)], .002, hard, 4)] + lid
    # tray at the left, folded things at the right
    o += [box((-w + .012, -d + .012, .165), (0, d - .012, .172), pine2, 0, 0), box((-.008, -d + .012, .165), (0, d - .012, .222), pine2, .001, 1), box((-.20, -d + .012, .172), (-.194, d - .012, .215), pine2, 0, 1)]
    for i, m in enumerate(cloths): b = box((.02 + q.uniform(0, .01), -d + .02, .034 + i * .042), (w - .02 - q.uniform(0, .01), d - .025 - q.uniform(0, .03), .072 + i * .042), m, .015, 0); b['fine'] = .1; o.append(b)
    for i, (x, y) in enumerate(((-.33, -.10), (-.255, -.09), (-.32, .0), (-.25, .02))): o.append(turned([(0, -.045), (.022, -.044), (.030, -.02), (.031, .02), (.024, .044), (.008, .040), (0, .043)], (wool2, denim, wool, linen)[i], (x, y, .203), (.2 * (-1) ** i, 1, 0), 10))
    o += [box((-.17, -.15, .172), (-.05, -.08, .206), white, .006, 0)]; return o
OWN = {k for k in globals() if not k.startswith('__')} - {'rad', 'math', 'random', 'V', 'Matrix'}

# ---------- the school's campus of 1947 to 1968, traced from the plan on page 25 of George M. Smith's history (2000) ----------
PLAN = {'B12': (615, 113, 730, 132), 'C12': (808, 171, 922, 192), 'M': (522, 207, 566, 232), 'B11': (615, 220, 727, 240), 'C11': (808, 238, 922, 258), 'B10': (615, 286, 727, 306), 'N1': (520, 295, 543, 380), 'B9': (615, 350, 727, 371), 'C10': (808, 366, 920, 388), 'B8': (615, 414, 722, 438), 'O': (465, 418, 484, 465),
    'N2': (518, 418, 541, 510), 'J2': (270, 420, 294, 494), 'J1': (330, 420, 354, 494), 'B7': (607, 483, 723, 504), 'C8': (806, 488, 895, 506), 'B6': (612, 549, 720, 570), 'C7': (806, 553, 928, 580), 'A': (516, 551, 540, 660), 'A2': (540, 553, 556, 588), 'E': (968, 563, 1008, 614), 'H': (330, 532, 354, 603), 'H2': (290, 580, 330, 603), 'I': (232, 530, 253, 610),
    'F': (720, 590, 744, 606), 'G': (720, 617, 744, 632), 'B5': (605, 645, 722, 665), 'C6': (805, 648, 874, 666), 'D4': (943, 648, 1018, 666), 'B4': (605, 707, 720, 730), 'C5': (805, 704, 874, 720), 'D3': (943, 703, 1018, 719), 'R': (458, 700, 476, 775), 'Q': (518, 700, 536, 772), 'B3': (605, 772, 695, 794), 'C4': (805, 758, 874, 774),
    'D2': (943, 758, 1018, 774), 'D1': (943, 810, 988, 824), 'B1': (516, 832, 598, 851), 'B2': (606, 832, 695, 851), 'B2a': (606, 808, 640, 832), 'C3': (796, 868, 844, 886)}
WALKS = [((611, 115), (611, 640)), ((602, 640), (602, 832)), ((525, 173), (808, 173)), ((528, 173), (528, 207)), ((804, 173), (802, 775)), ((470, 402), (611, 402)), ((530, 380), (530, 418)), ((474, 402), (474, 418)), ((540, 611), (968, 611)), ((940, 611), (940, 812)), ((476, 778), (602, 778))]
ROADS = [([(430, 1090), (416, 1000), (410, 900), (410, 700), (410, 510), (414, 130), (426, 88), (460, 78), (700, 78), (930, 82), (966, 98), (976, 150), (974, 490), (1000, 524), (1074, 548), (1097, 590), (1098, 780), (1096, 930), (1140, 1000), (1290, 1190)], 15), ([(1096, 940), (1060, 954), (780, 954), (500, 950), (412, 965)], 15), ([(766, 84), (766, 300), (764, 540)], 13),
    ([(752, 655), (750, 800), (748, 950)], 13), ([(195, 508), (300, 510), (408, 512)], 13), ([(414, 505), (455, 530), (490, 570), (497, 610), (484, 650), (450, 685), (412, 705)], 12), ([(470, 948), (530, 915), (580, 868), (650, 860), (700, 900), (742, 950)], 11)]
def campus(cx, cy, z, k=.0012, seed=4):
    """The model on its table. Plan right is table +y, the foot of the plan lies towards the path."""
    q = random.Random(seed); w, l = .60, .80; roofs = (cm_['roof'], cm_['roof2'], cm_['roof']); cream, road, turf, dark = cm_['wall'], cm_['road'], cm_['turf'], cm_['pane']; T = lambda px, py: ((py - 522) * k, (px - 625) * k)
    o = [box((-w, -l, -.045), (w, l, 0), pine2, .003, 1)] + [box(a, b, pine, .003) for a, b in (((-w - .022, -l - .022, -.06), (-w, l + .022, .014)), ((w, -l - .022, -.06), (w + .022, l + .022, .014)), ((-w, -l - .022, -.06), (w, -l, .014)), ((-w, l, -.06), (w, l + .022, .014)))]
    g = grid('turf', lambda u, t: ((u - .5) * 2 * w, (t - .5) * 2 * l, .001), 12, 16, turf, .5, lambda u, t: (u * 2 * w, t * 2 * l)); o.append(g)
    def strip(pts, wd, m, h):
        P = [V((*T(*p), 0)) for p in pts]; C = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for j in range(4): t = j / 4; C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        C.append(P[-1]); v = []
        for i, c in enumerate(C): d = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s = V((-d.y, d.x, 0)) * wd * k / 2; v += [c + s + V((0, 0, h)), c - s + V((0, 0, h))]
        keep = [i for i in range(len(C) - 1) if all(abs(v[2 * i + e].x) < w and abs(v[2 * i + e].y) < l for e in range(4))]; a = obj('road', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in keep], m, coll='vx'); a['fine'] = .06; bm = bmesh.new(); bm.from_mesh(a.data); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(a.data); bm.free(); o.append(boxuv(a, 1))
    for i, (p, wd) in enumerate(ROADS): strip(p, wd, road, .0018 + i * .00025)
    def disc(px, py, r, m, h, n=20): x, y = T(px, py); a = obj('disc', [(x + r * k * math.cos(math.tau * i / n), y + r * k * math.sin(math.tau * i / n), h) for i in range(n)], [tuple(range(n))], m, coll='vx'); o.append(boxuv(a, 1))
    disc(757, 562, 23, road, .0037); disc(757, 562, 9, turf, .0040); disc(754, 646, 21, road, .0037); disc(754, 646, 8, turf, .0040); disc(262, 262, 34, road, .0019)   # the two turning circles, the infield of the ball field
    def hut(x0, y0, x1, y1, h, rise, win=0, walls=cream, over=.0035, top=None):
        """Long side found from the plan; low gable roof, windows, chimney."""
        a, b = T(x0, y0), T(x1, y1); lx, ly = abs(b[0] - a[0]), abs(b[1] - a[1]); turn = 0 if ly >= lx else rad(90); a_, b_ = min(lx, ly) / 2, max(lx, ly) / 2; ov = over; p = [box((-a_, -b_, 0), (a_, b_, h), walls, 0, 1)]
        v = [(-a_ - ov, -b_ - ov, h - .0015), (0, -b_ - ov, h + rise), (a_ + ov, -b_ - ov, h - .0015), (-a_ - ov, b_ + ov, h - .0015), (0, b_ + ov, h + rise), (a_ + ov, b_ + ov, h - .0015)]; r = obj('roof', v + [(x, y, z_ + .002) for x, y, z_ in v], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 9, 10, 7), (7, 10, 11, 8), (0, 6, 7, 1), (1, 7, 8, 2), (3, 4, 10, 9), (4, 5, 11, 10), (0, 3, 9, 6), (2, 8, 11, 5)], top or roofs[q.randrange(3)], coll='vx'); bm = bmesh.new(); bm.from_mesh(r.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(r.data); bm.free(); p.append(boxuv(r, 1))
        for s in (-1, 1): e = obj('gable', [(-a_, s * b_, h - .0005), (a_, s * b_, h - .0005), (0, s * b_, h + rise - .001)], [(0, 1, 2) if s < 0 else (2, 1, 0)], walls, coll='vx'); p.append(boxuv(e, 0))
        vv, ff = [], []
        for s in (-1, 1):
            for i in range(win): y_ = -b_ + (i + .5) * 2 * b_ / win; n = len(vv); xx = s * (a_ + .0004); vv += [(xx, y_ - .0026, h * .38), (xx, y_ + .0026, h * .38), (xx, y_ + .0026, h * .76), (xx, y_ - .0026, h * .76)]; ff.append((n, n + 1, n + 2, n + 3) if s > 0 else (n + 3, n + 2, n + 1, n))
            if win: n = len(vv); vv += [(-.0036, s * (b_ + .0004), .0005), (.0036, s * (b_ + .0004), .0005), (.0036, s * (b_ + .0004), h * .72), (-.0036, s * (b_ + .0004), h * .72)]; ff.append((n, n + 1, n + 2, n + 3) if s < 0 else (n + 3, n + 2, n + 1, n))
        if vv: p.append(boxuv(obj('panes', vv, ff, dark, coll='vx')))
        if win > 5: p.append(box((a_ * .35 - .0017, -b_ * .3 - .0017, h), (a_ * .35 + .0017, -b_ * .3 + .0017, h + rise + .007), redbrick, 0, 2))
        for c in p: c['fine'] = .12
        o.extend(move(p, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .001), turn))
    for key, r in PLAN.items(): n = max(r[2] - r[0], r[3] - r[1]); hut(*r, *( (.030, .012) if key == 'E' else (.0195, .0085)), max(2, round(n / 11)))
    for (x0, y0), (x1, y1) in WALKS: e = 3.2; hut(min(x0, x1) - e * (x0 == x1 or abs(x0 - x1) < 5), min(y0, y1) - e * (abs(y0 - y1) < 5), max(x0, x1) + e * (abs(x0 - x1) < 5), max(y0, y1) + e * (abs(y0 - y1) < 5), .0105, .0030, 0, cream, .0012, cm_['roof'])
    # the tall chimney of the boiler house
    x, y = T(958, 585); o.append(lathe([(.0052, 0), (.0050, .004), (.0034, .105), (.0038, .107), (.0038, .110), (.0025, .110), (.0024, .100)], redbrick, (x, y, .001), 12)); x, y = T(507, 606); o += [tube([(x, y, 0), (x, y, .062)], .0007, cm_['white'], 5)]
    # a truck, two cars
    def car(px, py, t, long, tall, m):
        x, y = T(px, py); b = long / 2; c = [box((-.0042, -b, .0016), (.0042, b, .0052), m, .0010), box((-.0036, -b * .45, .0050), (.0036, b * .35, tall), m, .0010), box((-.0038, -b * .38, .0056), (.0038, b * .28, tall - .0012), dark, 0)] + [standing(lathe([(0, -.0008), (.0019, -.0008), (.0019, .0008), (0, .0008)], black_, seg=8), (s * .0038, e * b * .62, .0019), (1, 0, 0)) for s in (-1, 1) for e in (-1, 1)]; o.extend(move(c, (x, y, .0030), t))
    car(414, 640, rad(90), .024, .0092, cm_['drab']); car(765, 330, rad(90), .022, .0088, black_); car(600, 951, 0, .022, .0088, bm_['inside']); car(1097, 720, rad(90), .030, .0110, cm_['drab'])
    # longleaf pines: scattered between the huts, thick towards the edges, as in the photograph of 1947
    boxes = [(a - 9, b - 9, c + 9, d + 9) for a, b, c, d in PLAN.values()] + [(min(a[0], b[0]) - 7, min(a[1], b[1]) - 7, max(a[0], b[0]) + 7, max(a[1], b[1]) + 7) for a, b in WALKS]
    def seg(p, a, b): d = V((b[0] - a[0], b[1] - a[1], 0)); u = max(0, min(1, (V((p[0] - a[0], p[1] - a[1], 0))).dot(d) / d.length_squared)); return (V((p[0] - a[0], p[1] - a[1], 0)) - d * u).length
    free = lambda x, y, m: not any(a < x < c and b < y < d for a, b, c, d in boxes) and all(seg((x, y), a, b) > m for r, _ in ROADS for a, b in zip(r, r[1:])) and math.hypot(x - 757, y - 562) > 32 and math.hypot(x - 754, y - 646) > 30
    leaf = [([], []), ([], [])]; trunks = ([], [])
    def pine_(px, py, h):
        x, y = T(px, py); vs, fs = leaf[q.randrange(2)]; lean = V((q.uniform(-.06, .06), q.uniform(-.06, .06), 0)); n = len(trunks[0]); r0 = h * .017
        trunks[0].extend([V((x + r * math.cos(a), y + r * math.sin(a), zz)) + lean * zz for r, zz in ((r0, 0), (r0 * .4, h * .95)) for a in (0, 2.1, 4.2)]); trunks[1].extend([(n + i, n + (i + 1) % 3, n + 3 + (i + 1) % 3, n + 3 + i) for i in range(3)])
        for lv in range(6):
            r = h * (.23 - .030 * lv) * q.uniform(.75, 1.15); zz = h * (.45 + .095 * lv)
            for _ in range(4):
                a = q.random() * math.tau; d = V((math.cos(a), math.sin(a), q.uniform(-.05, .5))).normalized(); c = V((x, y, zz)) + lean * zz + d * r * q.uniform(.45, 1)
                for _ in range(3): e = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.4, 1))).normalized(); s = d.cross(e).normalized() * h * .032; n = len(vs); vs.extend([c - s, c + s, c + e * h * .11 * q.uniform(.7, 1.2)]); fs.append((n, n + 1, n + 2))
    n = 0
    while n < 118:   # inside the loop road and round it
        x, y = q.uniform(425, 1085), q.uniform(100, 935)
        if free(x, y, 16): pine_(x, y, q.uniform(.036, .058)); n += 1
    n = 0
    while n < 130:
        x, y = q.uniform(-30, 1280), q.uniform(35, 1012)
        if (x < 395 and y > 635 or x > 1125 or y > 984 or x < 395 and y < 60) and free(x, y, 18): pine_(x, y, q.uniform(.040, .064)); n += 1
    for (vs, fs), m in zip(leaf, (cm_['pine'], cm_['pine2'])): t = obj('needles', vs, fs, m, False, coll='vx'); t['fine'] = 1; o.append(boxuv(t))
    t = obj('trunks', *trunks, cm_['trunk'], True, coll='vx'); t['fine'] = 1; o.append(boxuv(t)); return move(o, (cx, cy, z))
OWN = {k for k in globals() if not k.startswith('__')} - {'rad', 'math', 'random', 'V', 'Matrix'}
