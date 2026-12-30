"""Pieces made for the Voorhees room: a joiner's bench with a dovetailed box in progress, a treadle sewing machine, a school globe, coats, flowers, papers."""
from kit import *
import random as _r
tube = None   # denmark.py puts its fast tube here
rad = math.radians
def aim(o, at, n):
    """Turns pieces made along z so that z points along n, then puts them at `at`."""
    M = Matrix.Translation(at) @ V(n).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M @ x.matrix_basis
    return o
def tilt(o, at, x=0, y=0, z=0):
    M = Matrix.Translation(at) @ Euler((x, y, z)).to_matrix().to_4x4()
    for q in (o if isinstance(o, list) else [o]): q.matrix_basis = M @ q.matrix_basis
    return o
def grid(P, material, uv=None, smooth=True):
    """A sheet from rows of points."""
    n = len(P[0]); v = [q for r in P for q in r]; f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n - 1)]; u = None
    if uv: w = [q for r in uv for q in r]; u = [w[k] for q in f for k in q]
    o = obj('sheet', v, f, material, smooth, u, 'vx'); return o if uv else boxuv(o)
def loft(sections, material, seg=20, power=3.2):
    """A cast body through rounded sections: (centre, axis across, axis up, half width, half height)."""
    v, f = [], []; k = len(sections)
    for c, a, b, w, h in sections:
        for i in range(seg): t = i / seg * math.tau; s, q = math.cos(t), math.sin(t); v.append(V(c) + V(a) * w * math.copysign(abs(s) ** (2 / power), s) + V(b) * h * math.copysign(abs(q) ** (2 / power), q))
    for j in range(k - 1):
        for i in range(seg): z = (i + 1) % seg; f.append((j * seg + i, j * seg + z, (j + 1) * seg + z, (j + 1) * seg + i))
    f += [tuple(range(seg))[::-1], tuple(range((k - 1) * seg, k * seg))]; o = obj('casting', v, f, material, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=rad(48)); return boxuv(o)

# ---------- paper ----------
def leaf(quarter, material, w=.20, d=.255, lift=.006, seed=0, nx=6, ny=8):
    """A sheet with one quarter of the papers picture on it (0 letters, 1 sums, 2 music, 3 begun), a little curled."""
    r = _r.Random(seed); a, b = r.random() * 6, r.random() * 6; X, Y = quarter % 2, 1 - quarter // 2; m = .012; P, U = [], []
    for j in range(ny + 1):
        t = j / ny; P.append([]); U.append([])
        for i in range(nx + 1): s = i / nx; e = (2 * s - 1) ** 4 * abs(2 * t - 1) ** 3; P[-1].append(((s - .5) * w, (t - .5) * d, .0012 + lift * (e * (.6 + .4 * math.sin(a + 5 * s + 3 * t)) + .08 * (1 + math.sin(b + 7 * t))))); U[-1].append(((X + m + s * (1 - 2 * m)) / 2, (Y + m + t * (1 - 2 * m)) / 2))
    return grid(P, material, U)

# ---------- globe ----------
def globe(face, wood, brass, r=.148):
    n, k = 40, 22; P, U = [], []
    for j in range(k + 1): a = -math.pi / 2 + math.pi * j / k; P.append([V((r * math.cos(a) * math.cos(i / n * math.tau), r * math.cos(a) * math.sin(i / n * math.tau), r * math.sin(a))) for i in range(n + 1)]); U.append([(i / n, j / k) for i in range(n + 1)])
    ball = grid(P, face, U); ax = rad(23.5); z = .285; o = [ball]; tilt(ball, (0, 0, z), 0, ax, 0); ball.matrix_basis = ball.matrix_basis @ Matrix.Rotation(2.6, 4, 'Z')
    R1 = r + .014; arc = [(R1 * math.sin(ax + math.pi * i / 16), 0, z + R1 * math.cos(ax + math.pi * i / 16)) for i in range(-1, 18)]; o.append(sweep(arc, [(-.007, -.0016), (-.007, .0016), (.007, .0016), (.007, -.0016), (-.007, -.0016)], brass, up=(0, 1, 0)) if False else tube(arc, .0045, brass, 8, k=2))
    for s in (-1, 1): q = V((math.sin(ax), 0, math.cos(ax))) * s; o.append(aim(lathe([(0, 0), (.004, 0), (.004, .012), (.010, .013), (.010, .020), (.005, .026), (0, .027)], brass, seg=14), V((0, 0, z)) + q * (r - .002), q))
    o.append(lathe([(0, 0), (.088, 0), (.092, .006), (.090, .014), (.078, .020), (.060, .026), (.034, .034), (.020, .046), (.016, .060), (.024, .070), (.026, .078), (.016, .088), (.013, .100), (.017, .110), (.014, .119), (0, .120)], wood, seg=36)); return o

# ---------- the joiner's bench ----------
def bench(M, w=1.50, d=.58, h=.84):
    """Length along x, the worker stands on the -y side. M: beech, end, steel, brass, dark, pine, pinedark."""
    o = []; B, S = M['beech'], M['steel']; A = lambda lo, hi, m=B, b=.004, al=None: o.append(box(lo, hi, m, b, al)) or o[-1]; f = -d / 2
    for i, (a, b) in enumerate(((f, f + .205), (f + .2062, f + .405))): A((-w / 2, a, h - .07), (w / 2, b, h - .0004 * i), b=.006, al=0)
    A((-w / 2, f + .405, h - .07), (w / 2, d / 2 - .022, h - .052), b=0, al=0); A((-w / 2, d / 2 - .022, h - .10), (w / 2, d / 2, h), al=0)
    for s in (-1, 1): A((s * w / 2 - .014 * (s < 0) - .0 , f, h - .078), (s * w / 2 + .014 * (s > 0), f + .405, h - .004), b=.004, al=1)
    for sx in (-1, 1):
        for y in (f + .05, d / 2 - .13): x = sx * (w / 2 - .20); A((x - .042, y, 0), (x + .042, y + .08, h - .07), al=2)
        x = sx * (w / 2 - .20); A((x - .025, f + .05, .10), (x + .025, d / 2 - .05, .17), al=1); A((x - .025, f + .06, h - .15), (x + .025, d / 2 - .06, h - .07), al=1)
    for y in (f + .068, d / 2 - .112): A((-w / 2 + .10, y, .185), (w / 2 - .10, y + .042, .265), al=0)
    for i in range(5): a = f + .068 + i * .083; A((-w / 2 + .245, a, .265), (w / 2 - .245, a + .079, .282 + .001 * (i % 2)), M['pine'], .002, 0)
    for i in range(7): x = -w / 2 + .33 + i * .155; aim(o.append(lathe([(0, 0), (.0105, 0)], M['dark'], seg=16)) or o[-1], (x, f + .065, h + .0004), (0, 0, 1))
    x = -w / 2 + .20; A((x - .08, f - .085, h - .50), (x + .08, f - .042, h - .004), b=.012, al=2)   # leg vice: chop, wooden screw, bar
    pr = [(0, 0), (.020, 0)] + [(.020 + .003 * (i % 2), .004 + i * .005) for i in range(9)] + [(.020, .05), (.034, .052), (.037, .062), (.037, .092), (.030, .102), (0, .104)]; o.append(aim(lathe(pr, B, seg=22), (x, f - .046, h - .20), (0, -1, 0))); y = f - .046 - .078; o.append(tube([(x - .03, y, h - .335), (x + .025, y, h - .06)], .0095, B, 10))
    for p, q in (((x - .031, y, h - .339), (-.1, 0, -1)), ((x + .026, y, h - .056), (.1, 0, 1))): o.append(aim(lathe([(0, -.006), (.013, -.004), (.016, .004), (.011, .014), (0, .017)], B, seg=16), p, q))
    return o
def chisel(M, w=.018, n=.14):
    a = [box((-w / 2, 0, -.0025), (w / 2, n, .0025), M['steel'], .0006, 1), aim(lathe([(.004, 0), (.004, .012), (.010, .014), (.010, .022), (.0125, .034), (.0145, .070), (.0125, .100), (.0145, .112), (.0135, .120), (.006, .124), (0, .124)], M['beech'], seg=18), (0, .004, 0), (0, -1, 0)), aim(lathe([(.0106, .013), (.0112, .014), (.0112, .023), (.0106, .024)], M['brass'], seg=18), (0, .004, 0), (0, -1, 0))]
    tip = a[0].data   # the edge is ground on one side
    for v in tip.vertices:
        if v.co.y > n - .002 and v.co.z > 0: v.co.y -= .010
    return a
def mallet(M): return [box((-.075, -.042, -.052), (.075, .042, .052), M['beech'], .007, 0), tube([(0, 0, 0), (0, -.15, 0), (0, -.33, 0)], .0145, M['beech'], 12, k=2), box((-.016, .038, -.011), (.016, .0435, .011), M['end'], .001)]
def square(M): return [box((-.012, 0, 0), (.012, .15, .018), M['dark2'], .002, 1), box((-.012, .1505, .0002), (.012, .1525, .0178), M['brass'], 0), box((-.012, .112, .0080), (-.215, .148, .0098), M['steel'], 0, 0) if False else box((-.215, .112, .0080), (-.012, .148, .0098), M['steel'], 0, 0)]
def rule(M):
    o = []; p = V((0, 0, .002)); a = 0
    for i, t in enumerate((.1, 2.2, -2.3, 2.45)): a = t if i == 0 else a + t; q = p + V((math.cos(a), math.sin(a), 0)) * .15; b = box((0, -.008, 0), (.15, .008, .0032), M['boxwood'], .0006, 0); tilt([b], p + V((0, 0, .0034 * (i % 2))), 0, 0, a); o.append(b); o.append(tilt(lathe([(0, 0), (.0075, 0), (.0075, .0072), (0, .0076)], M['brass'], seg=14), p + V((0, 0, -.0018)))); p = q
    return o
def shaving(material, seed, w=.032, thick=0):
    """A ribbon of pine off the plane, curled the way it left the iron."""
    r = _r.Random(seed); turns = r.uniform(1.1, 2.4); r0, r1 = r.uniform(.008, .012), r.uniform(.017, .026); n = int(turns * 12); s = r.uniform(.010, .035); P = [[(q * w + s * i / n, (r0 + (r1 - r0) * i / n) * math.cos(i / n * turns * math.tau), (r0 + (r1 - r0) * i / n) * math.sin(i / n * turns * math.tau) + r1) for q in (-.5, .5)] for i in range(n + 1)]
    return grid(P, material)
def dovetail_box(M, w=.36, d=.23, h=.12, t=.014):
    """Three sides driven home and the fourth still to be fitted; tails and pins show at the corners."""
    P, E = M['pine'], M['pinedark']; o = [box((-w / 2, -d / 2, 0), (w / 2, -d / 2 + t, h), P, .0008, 0), box((-w / 2, d / 2 - t, 0), (w / 2, d / 2, h), P, .0008, 0), box((-w / 2, -d / 2 + t, 0), (-w / 2 + t, d / 2 - t, h), P, .0008, 1)]; n = 4
    def fan(x, y, ax, sg):
        for i in range(n): c = h * (i + .5) / n; a, b = h / n * .20, h / n * .32; e = .0003 * sg; q = [(0, c - a), (t, c - b), (t, c + b), (0, c + a)]; v = [((x + u * (1 if x < 0 else -1), y + e, z) if ax == 0 else (x + e, y + u * (1 if y < 0 else -1), z)) for u, z in q]; g = obj('tail', v, [(0, 1, 2, 3)], E, coll='vx'); g.data.flip_normals() if g.data.polygons[0].normal[1 if ax == 0 else 0] * sg < 0 else None; o.append(boxuv(g))
    for y, s in ((-d / 2, -1), (d / 2, 1)): fan(-w / 2, y, 0, s)
    side = [box((-t / 2, -d / 2, 0), (t / 2, d / 2, h), P, .0008, 1)]
    for s in (-1, 1):
        for i in range(n + 1): c = h * i / n; z0, z1 = max(0, c - h / n * .20), min(h, c + h / n * .20); side.append(box((-t / 2 + .0002, s * (d / 2 + (t if s > 0 else 0)) - (0 if s > 0 else t) + (-t if s > 0 else 0), z0), (t / 2 - .0002, s * (d / 2) + (t if s > 0 else 0), z1), P, .0005, 1))
    return o, side

# ---------- the sewing machine ----------
def sewing(M, w=.90, d=.42, h=.765):
    """A treadle machine: oak top and drawers on a cast-iron stand. The sewer sits on the -y side."""
    o = []; I, G, O, S = M['japan'], M['gilt'], M['oak'], M['steel']; T = lambda p, r, m=I, s=8, k=5, c=False: o.append(tube(p, r, m, s, k=k, closed=c)) or o[-1]; A = lambda lo, hi, m=O, b=.004, al=None: o.append(box(lo, hi, m, b, al)) or o[-1]
    A((-w / 2, -d / 2, h - .026), (w / 2, d / 2, h), b=.007, al=0); A((-w / 2 + .03, -d / 2 + .03, h - .055), (w / 2 - .03, d / 2 - .03, h - .026), b=0, al=0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 - .012), s * (w / 2 - .165)))
        for k in range(2):
            z1 = h - .030 - k * .112; A((x0, -d / 2 + .035, z1 - .108), (x1, d / 2 - .05, z1), al=1); A((x0 + .008, -d / 2 + .022, z1 - .100), (x1 - .008, -d / 2 + .037, z1 - .010), b=.005, al=0); o.append(aim(lathe([(0, 0), (.006, 0), (.005, .008), (.011, .014), (.012, .020), (.007, .026), (0, .027)], M['brass'], seg=16), ((x0 + x1) / 2, -d / 2 + .022, z1 - .055), (0, -1, 0)))
    for s in (-1, 1):   # the two cast sides: an open frame filled with scrolls
        x = s * .255; z = h - .055; T([(x, -.155, z), (x, -.150, .56), (x, -.105, .40), (x, -.120, .22), (x, -.170, .085), (x, -.195, .018)], .0105); T([(x, .155, z), (x, .150, .56), (x, .105, .40), (x, .120, .22), (x, .170, .085), (x, .195, .018)], .0105); T([(x, -.165, z - .006), (x, .165, z - .006)], .010, k=1); T([(x, -.168, .092), (x, -.08, .125), (x, 0, .132), (x, .08, .125), (x, .168, .092)], .009)
        for q in (-1, 1):
            T([(x, q * .110, .42), (x, q * .03, .50), (x, q * .015, .58), (x, q * .06, .625), (x, q * .095, .59), (x, q * .075, .555), (x, q * .052, .572)], .006, s=6); T([(x, q * .110, .36), (x, q * .035, .315), (x, q * .012, .23), (x, q * .05, .185), (x, q * .085, .21), (x, q * .068, .245), (x, q * .046, .232)], .006, s=6); o.append(lathe([(0, 0), (.014, 0), (.017, .008), (.012, .018), (0, .02)], I, (x, q * .196, 0), 14))
        T([(x, .045 * math.cos(a / 14 * math.tau), .405 + .045 * math.sin(a / 14 * math.tau)) for a in range(14)], .006, s=6, k=2, c=True)
    for a, b in ((.18, .60), (.60, .18)): T([(-.255, .135, a), (.255, .135, b)], .0075, k=1, s=6)
    T([(-.255, 0, .098), (.255, 0, .098)], .007, S, k=1)
    for i in range(8): y = -.115 + i * .033; A((-.165, y - .0055, .096 + y * .12), (.165, y + .0055, .104 + y * .12), I, .002, 0)   # treadle
    for x in (-.17, -.057, .057, .17): q = A((x - .007, -.125, -.0045), (x + .007, .125, .0045), I, .002, 1); tilt(q, (0, 0, .100), rad(6.8))
    wx, wy, wz, R1 = .205, .055, .345, .148; T([(wx, wy + R1 * math.cos(a / 28 * math.tau), wz + R1 * math.sin(a / 28 * math.tau)) for a in range(28)], .0105, k=2, c=True); o.append(aim(lathe([(0, 0), (.022, 0), (.022, .03), (0, .03)], I, seg=18), (wx - .015, wy, wz), (1, 0, 0)))
    for i in range(6): a = i / 6 * math.tau + .3; T([(wx, wy + .018 * math.cos(a), wz + .018 * math.sin(a)), (wx + .006, wy + .08 * math.cos(a + .12), wz + .08 * math.sin(a + .12)), (wx, wy + R1 * math.cos(a), wz + R1 * math.sin(a))], .0055, k=3, s=6)
    T([(wx, wy, wz), (.255, wy, wz)], .009, S, k=1); T([(wx - .028, wy + .035, wz - .045), (wx - .03, .02, .20), (.135, -.02, .108)], .0055, S, k=3)
    # the head: bed, pillar and arm in one casting, face, wheel
    by = .035; z = h; Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0); mx = -.02
    o.append(loft([((mx - .186, by, z + .022), Y, Z, .080, .012), ((mx - .182, by, z + .022), Y, Z, .088, .021), ((mx + .182, by, z + .022), Y, Z, .088, .021), ((mx + .186, by, z + .022), Y, Z, .080, .012)], I, 28, 7))
    o.append(loft([((mx + .130, by, z + .042), X, Y, .050, .058), ((mx + .130, by, z + .060), X, Y, .038, .044), ((mx + .131, by, z + .10), X, Y, .031, .036), ((mx + .131, by, z + .15), X, Y, .030, .034), ((mx + .126, by, z + .195), (.94, 0, .34), Y, .032, .034), ((mx + .104, by, z + .230), (.62, 0, .78), Y, .034, .033), ((mx + .066, by, z + .243), (.10, 0, .99), Y, .031, .031), ((mx + .0, by, z + .240), Z, Y, .026, .028), ((mx - .075, by, z + .238), Z, Y, .025, .026), ((mx - .125, by, z + .238), Z, Y, .029, .027)], I, 22, 2.7))
    o.append(loft([((mx - .150, by, z + .118), X, Y, .020, .021), ((mx - .150, by, z + .124), X, Y, .025, .026), ((mx - .150, by, z + .255), X, Y, .026, .028), ((mx - .150, by, z + .270), X, Y, .022, .024), ((mx - .150, by, z + .275), X, Y, .010, .012)], I, 22, 3.4)); o.append(aim(lathe([(0, 0), (.020, 0), (.021, .0015), (0, .002)], S, seg=22), (mx - .1762, by, z + .20), (-1, 0, 0)))
    T([(mx - .150, by, z + .12), (mx - .150, by, z + .060)], .0042, S, k=1); T([(mx - .141, by + .010, z + .12), (mx - .141, by + .010, z + .056)], .0035, S, k=1); T([(mx - .150, by, z + .064), (mx - .150, by, z + .046)], .0009, S, 5, 1); A((mx - .158, by - .014, z + .0485), (mx - .136, by + .012, z + .0515), S, .001); A((mx - .185, by - .055, z + .0432), (mx - .105, by + .055, z + .0440), S, .0004)
    o.append(aim(lathe([(0, 0), (.020, 0), (.022, .006), (.048, .009), (.056, .006), (.063, .008), (.065, .014), (.063, .021), (.056, .023), (.048, .017), (.024, .019), (.016, .026), (0, .027)], I, seg=34), (mx + .160, by, z + .215), (1, 0, 0))); o.append(aim(lathe([(0, .026), (.013, .026), (.013, .036), (0, .037)], S, seg=20), (mx + .160, by, z + .215), (1, 0, 0)))
    T([(mx + .175, by + .058, z + .20), (.20, wy + .1, z - .15), (wx, wy + R1 * .98, wz + .03)], .0028, M['belt'], 6, k=4); T([(mx + .175, by - .058, z + .20), (.198, wy - .10, z - .15), (wx, wy - R1 * .98, wz + .03)], .0028, M['belt'], 6, k=4)
    T([(mx + .02, by, z + .262), (mx + .02, by, z + .318)], .0022, S, 6, 1); o.append(lathe([(0, 0), (.0125, 0), (.0125, .003), (.0055, .006), (.0055, .034), (.0125, .037), (.0125, .040), (0, .040)], O, (mx + .02, by, z + .268), 18)); o.append(lathe([(.0056, .0065), (.0112, .008), (.0112, .032), (.0056, .0335)], M['thread'], (mx + .02, by, z + .268), 18)); T([(mx + .02, by - .011, z + .295), (mx - .06, by - .012, z + .278), (mx - .150, by - .006, z + .280), (mx - .150, by - .030, z + .20), (mx - .152, by - .012, z + .10), (mx - .150, by, z + .058)], .0005, M['thread'], 5, k=4)
    o.append(aim(lathe([(0, 0), (.012, .001), (.012, .004), (.006, .006), (.005, .013), (.007, .015), (0, .017)], S, seg=18), (mx - .150, by - .026, z + .175), (0, -1, 0)))
    for y in (-1, 1): T([(mx - .165, by + y * .074, z + .0436), (mx + .070, by + y * .074, z + .0436)], .0008, G, 5, 1)
    T([(mx - .10, by - .0262, z + .250), (mx + .055, by - .0300, z + .257)], .0009, G, 5, 1); T([(mx - .10, by - .0262, z + .227), (mx + .050, by - .0300, z + .225)], .0009, G, 5, 1); T([(mx + .131 + .016 * math.cos(a / 10 * math.tau), by - .0355, z + .120 + .026 * math.sin(a / 10 * math.tau)) for a in range(10)], .0009, G, 5, 2, True)
    return o
def drape(path, w, material, ripple=.012, seed=0, nx=26, out=(0, -1, 0), across=(1, 0, 0), steps=5):
    """Cloth laid along a path (list of points); where it hangs it breaks into folds."""
    r = _r.Random(seed); a, b, c = (r.random() * 6 for _ in range(3)); Q = []; P = [V(p) for p in path]
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(steps): t = j / steps; Q.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    Q.append(P[-1]); R = []; X, N = V(across), V(out); S = MATS[material.name][0]; U = []; run = 0
    for i, q in enumerate(Q):
        d = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); hang = max(0, -d.z) ** 1.5; run += (q - Q[i - 1]).length if i else 0; row, u = [], []
        for k in range(nx + 1): s = k / nx - .5; f = ripple * hang * (1 + math.sin(s * 26 + a + .6 * math.sin(i * .3)) * .9 + .5 * math.sin(s * 47 + b)); flat = .0016 * (1 - hang) * (1 + math.sin(s * 21 + i * .5 + c)); row.append(q + X * (s * w * (1 - .10 * hang) + .01 * math.sin(i * .35 + c)) + N * f + V((0, 0, flat))); u.append((s * w / S, run / S))
        R.append(row); U.append(u)
    return grid(R, material, U)

# ---------- flowers, coats, umbrella ----------
def bouquet(M, at, n=11, seed=3, top=.17, spread=.105):
    """Zinnias and black-eyed Susans from the garden, cut short for a vase."""
    r = _r.Random(seed); o = []; at = V(at)
    for i in range(n):
        a, q = i * 2.399 + r.uniform(-.2, .2), math.sqrt((i + .4) / n); e = at + V((math.cos(a) * q * spread, math.sin(a) * q * spread, top * (1.05 - .42 * q * q) + r.uniform(-.012, .012))); m = at + (e - at) * .5 + V((0, 0, .025)); o.append(tube([at - V((0, 0, .05)), m, e], .0016, M['stem'], 5, k=4)); nrm = ((e - at) * .8 + V((0, 0, .06 + .05 * r.random()))).normalized(); zin = i % 3 != 1; rows = ((15, .030, .25), (12, .024, .55), (8, .016, .95)) if zin else ((13, .036, .12),); col = M[('zinnia', 'susan', 'zinnia2')[i % 3]] if zin else M['susan']; v, f = [], []
        for cnt, ln, up in rows:
            for k in range(cnt):
                b = k / cnt * math.tau + r.uniform(-.09, .09); u, t = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0)); L_ = ln * r.uniform(.88, 1.08); s = len(v)
                for j, (x, wd) in enumerate(((.12, .22), (.45, .62), (.82, .66), (1.0, .26))): z = L_ * (math.sin(up) * x - .28 * x * x * (1 - up * .5)); [v.append(u * (L_ * x * math.cos(up * .6)) + t * (g * wd * L_ * (.36 if zin else .27)) + V((0, 0, z + .0018 * abs(g)))) for g in (-1, 1)]
                f += [(s + 2 * j, s + 2 * j + 2, s + 2 * j + 3, s + 2 * j + 1) for j in range(3)]
        p = [boxuv(obj('petals', v, f, col, True, coll='vx')), lathe([(0, -.004), (.004, -.004), (.009, 0), (.010, .003), (.007, .008 if not zin else .006), (0, .010 if not zin else .007)], M['eye'], seg=12)]; aim(p, e, nrm); o += p
        for k in range(2):   # leaves
            t = r.uniform(.45, .8); b = r.random() * math.tau; c = at + (e - at) * t + V((0, 0, .02)); u = V((math.cos(b), math.sin(b), .25)).normalized(); s = V((-math.sin(b), math.cos(b), 0)); L_ = r.uniform(.045, .07); o.append(grid([[c + u * L_ * x + s * g * L_ * wd + V((0, 0, .004 * abs(g) - .35 * L_ * x * x)) for g in (-1, 0, 1)] for x, wd in ((0, .03), (.25, .17), (.55, .20), (.8, .12), (1, .01))], M['leafy']))
    return o
def coat(side, u, z, material, long=.95, wide=.22, seed=1, collar=None, button=None):
    """A coat hung by its loop from a peg: narrow at the collar, falling in deep folds."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); base = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); r = _r.Random(seed); ph = [r.random() * 6 for _ in range(6)]; na, nz = 52, 22; v, uv, f = [], [], []; size = MATS[material.name][0]
    for j in range(nz + 1):
        q = j / nz; s = min(1, q / .16); s = math.sin(s * math.pi / 2) ** .8; W = .045 + (wide * .82 - .045) * s + wide * .25 * q; D = .04 + .055 * s + .035 * q; lean = .02 * math.sin(ph[5] + q * 2)
        for i in range(na + 1):
            a = i / na * math.tau; fold = 1 + (.05 + .20 * q) * math.sin(5 * a + ph[0] + .8 * q) * (.6 + .4 * math.sin(2 * a + ph[1])) + .09 * q * math.sin(11 * a + ph[2] + 1.5 * q); gap = .05 * q * math.exp(-((a - math.pi / 2) / .12) ** 2); x = W * math.cos(a) * fold + lean; y = max(.012, .015 + D + D * math.sin(a) * fold * 1.05 - gap); v.append(base + t * x + n * (y + .02) + V((0, 0, z - long * q - .012 * math.sin(3 * a + ph[3]) * q))); uv.append((a * .16 / size, z - long * q / size))
    for j in range(nz):
        for i in range(na): a = j * (na + 1) + i; f.append((a, a + na + 1, a + na + 2, a + 1))
    f = [q[::-1] for q in f] if t.cross(n).z < 0 else f; o = [obj('coat', v, f, material, True, [uv[k] for q in f for k in q], 'vx')]
    P = lambda x, d, h: base + t * x + n * d + V((0, 0, h)); front = lambda q: .035 + 2 * (.04 + .055 * min(1, math.sin(min(1, q / .16) * math.pi / 2) ** .8) + .035 * q)
    for s in (-1, 1):   # sleeves: set in at the shoulder, creased at the elbow, cuffs turned a little forward
        sec = [(P(s * wide * .40, .078, z - .050), t, n, .012, .030), (P(s * wide * .53, .082, z - .054), t, n, .038, .052)]
        for k in range(9):
            q = k / 8; h = z - .070 - .60 * q; x = s * (wide * (.62 + .46 * min(1, q * 2.2)) + .012 * math.sin(q * 6 + ph[4])); d = .085 + .035 * q + .020 * math.sin(q * 3 + s); r1, r2 = .058 - .014 * q + .004 * math.sin(q * 23 + ph[1]), .064 - .010 * q; dn = V((0, 0, -1)); sec.append((P(x, d, h), t, n, r1, r2))
        o.append(loft(sec, material, 18, 2.2))
    for s in (-1, 1):   # lapels folded back from the collar, lying on the chest
        R = [[P(s * (.010 + w * (.004 + .078 * math.sin(math.pi * min(1, .20 + q * .80)) ** .8)), front(.03 + q * .30) + .006 + .010 * (1 - w) + .010 * math.sin(math.pi * w), z - .035 - q * .30) for w in (0, .35, .7, 1)] for q in [i / 7 for i in range(8)]]; o.append(grid(R, collar or material))
    if button:
        for i in range(3): q = .36 + i * .13; o.append(aim(lathe([(0, 0), (.011, 0), (.0125, .002), (.0115, .004), (.008, .0032), (0, .0032)], button, seg=16), P(.014, front(q) + .004, z - long * q), n))
    c = [P(.066 * math.cos(a), .075 + .055 * math.sin(a), z - .02 - .024 * math.sin(a)) for a in [k / 8 * math.tau for k in range(8)]]; o.append(tube(c, .019, collar or material, 10, closed=True)); return o
def umbrella(M, foot, head):
    """Rolled, standing on its ferrule."""
    ln = (V(head) - V(foot)).length; p = [(0, 0), (.004, .002), (.0045, .055), (.010, .060), (.013, .10), (.021, .30), (.026, .52), (.024, .60), (.013, .66), (.007, .668), (.0065, ln)]; o = [lathe(p, M['silk'], seg=20)]
    for v in o[0].data.vertices:
        x, y, z = v.co; a = math.atan2(y, x); k = 1 + (.16 * math.sin(4 * a + z * 7) if .07 < z < .64 else 0); v.co.x, v.co.y = x * k, y * k
    R_ = .038; o.append(tube([(0, 0, .66), (0, 0, ln - .05), (0, 0, ln)] + [(R_ - R_ * math.cos(a), 0, ln + R_ * math.sin(a)) for a in (.6, 1.2, 1.8, 2.4, 3.0, 3.5)], .0085, M['cane'], 10)); return aim(o, foot, V(head) - V(foot))
