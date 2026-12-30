"""Things for the West Columbia room that only this room has: worn locker doors, padlocks, a dormitory corner, what hangs and stands along the walls."""
import math, random
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V, Matrix
from school import *
import kit

def locker_doors(S=1024, n=4):
    """Four different sheet-steel doors side by side, each 30.5 x 193 cm: dents, scratches to the bare metal, kick marks, grease round the handle."""
    def make():
        Wm, Hm = .305 * n, 1.93; y, x = np.mgrid[0:S, 0:S]; X, Y = (x + .5) / S * Wm, (1 - (y + .5) / S) * Hm; g = random.Random(12); h = np.zeros((S, S)); im = Image.new('L', (S * 2, S * 2)); d = ImageDraw.Draw(im); sc = Image.new('L', (S * 2, S * 2)); e = ImageDraw.Draw(sc)
        px = lambda a, b: (a / Wm * S * 2, (1 - b / Hm) * S * 2); grime = np.zeros((S, S)); rub = np.zeros((S, S))
        for i in range(n):
            o = i * .305
            for _ in range((3, 1, 5, 2)[i]): cx, cz, r, k = o + g.uniform(.06, .24), g.choice((g.uniform(.35, .8), g.uniform(.8, 1.5))), g.uniform(.018, .050), g.uniform(.0015, .0040); h -= k * np.exp(-(((X - cx) / r) ** 2 + ((Y - cz) / (r * g.uniform(.8, 1.6))) ** 2)) * (np.abs(X - o - .1525) < .149)
            for _ in range(26): a, b = o + g.uniform(.02, .28), g.uniform(.12, 1.85); l, t = g.uniform(.01, .09), g.gauss(0, .5) + g.choice((0, 1.57)); l = min(l, .02) if not o + .02 < a + l * math.cos(t) < o + .285 else l; e.line([px(a, b), px(a + l * math.cos(t), b + l * math.sin(t))], fill=g.randint(40, 130), width=g.choice((1, 1, 2)))
            for _ in range(18): a, b = o + g.choice((g.uniform(.008, .016), g.uniform(.288, .297), g.uniform(.22, .28))), g.uniform(.12, 1.90) if g.random() < .6 else g.uniform(.94, 1.2); r = g.uniform(.0008, .0030); c = px(a, b); d.ellipse((c[0] - r / Wm * S * 2, c[1] - r * 1.4 / Hm * S * 2, c[0] + r / Wm * S * 2, c[1] + r * 1.4 / Hm * S * 2), fill=g.randint(150, 255))
            for _ in range(9): a, b = o + g.uniform(.03, .26), g.uniform(.13, .33); e.line([px(a, b), px(a + g.uniform(-.05, .05), b + g.uniform(-.01, .02))], fill=0, width=1); grime += .5 * np.exp(-(((X - a) / .03) ** 2 + ((Y - b) / .007) ** 2)) * (np.abs(X - o - .1525) < .15)
            grime += .5 * np.exp(-(((X - o - .245) / .05) ** 2 + ((Y - 1.07) / .14) ** 2)) * (np.abs(X - o - .1525) < .15)
        chip = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)).resize((S, S), Image.LANCZOS)) / 255; scr = np.asarray(sc.filter(ImageFilter.GaussianBlur(.5)).resize((S, S), Image.LANCZOS)) / 255; q = noise(S, 1.2, 4, 3, 60); f = noise(S, .5, 5, 30); low = np.clip(1 - (Y - .11) / .25, 0, 1)
        t = .80 * (1 + .035 * q + .015 * f) * (1 - .22 * np.clip(grime * (.8 + .3 * f), 0, 1)) * (1 - .16 * low * (.7 + .3 * q)); t = t[..., None] * np.array([1, 1, 1]); t = t * (1 - .55 * scr[..., None]) + np.array([.95, .98, .97]) * .55 * scr[..., None]; t = t * (1 - chip[..., None]) + np.array([.42, .36, .33]) * chip[..., None]
        h += -.0006 * chip + f * .000012 + noise(S, .3, 8, 90) * .00002; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * Wm / S); gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * Hm / S); l = np.sqrt(gx * gx + gy * gy + 1); nm = np.stack([-gx / l, -gy / l, 1 / l], 2) * .5 + .5
        return t, nm, pack(np.clip(.46 + .05 * q + .14 * np.clip(grime, 0, 1) + .12 * low - .08 * scr + .2 * chip, .2, .95))
    return once('campus_locker_doors2', make)

def place(objs, M):
    for o in objs: o.matrix_basis = M @ o.matrix_basis
    return objs
def padlock(p, n, metal, face, mark):
    """A combination padlock hanging from a locker handle. p: top of the shackle, n: way it faces."""
    o = [lathe([(0, 0), (.0215, 0), (.0235, .002), (.0235, .017), (.0215, .019), (.0175, .0192), (0, .0192)], metal, (0, 0, 0), 20), lathe([(.0165, .0190), (.0160, .0225), (.0060, .0230), (.0055, .0290), (0, .0295)], face, (0, 0, 0), 14), box((-.0006, .0095, .0228), (.0006, .0155, .0233), mark, 0), tube([(-.0135, .016, .009), (-.0135, .036, .009), (0, .0475, .009), (.0135, .036, .009), (.0135, .016, .009)], .0032, metal, 8)]
    q = V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return place(o, Matrix.Translation(V(p)) @ q @ Matrix.Translation((0, -.046, -.009)))
def soft(lo, hi, m, r=.03, puff=.012, n=(10, 10, 4), seed=1, coll='vx', fine=.08):
    """A stuffed or folded thing: a box with round edges, a little full in the middle and never quite straight."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(4)]; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) < .1], cuts=n[0], use_grid_fill=True); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > .1], cuts=n[2]); c, h = (V(lo) + V(hi)) / 2, (V(hi) - V(lo)) / 2
    for v in bm.verts:
        p = V((v.co.x * h.x, v.co.y * h.y, v.co.z * h.z)); q = V([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)]); d = p - q
        if d.length > 1e-9: p = q + d.normalized() * min(r, d.length if sum(abs(x) > 1e-9 for x in d) == 1 else r)
        f = (1 - (p.x / h.x) ** 2) * (1 - (p.y / h.y) ** 2); p.z += puff * f * (1 if p.z > 0 else -.2) + .003 * math.sin(p.x * 23 + ph[0]) * math.sin(p.y * 19 + ph[1]); p.x += .004 * math.sin(p.y * 13 + ph[2]); p.y += .004 * math.sin(p.x * 11 + ph[3]); v.co = c + p
    me = bpy.data.meshes.new('soft'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('soft', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); me.shade_smooth(); o['bake'] = coll; o['fine'] = fine; return boxuv(o)
def blanket(x0, x1, y0, y1, z, drop, m, seed=1, off=.0, foot=True, nx=46, ny=34):
    """Bedding tucked over a mattress that lies between x0 and x1: flat on top, folds down the sides, hems that wave a little."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(8)]; w = x1 - x0; full = w + 2 * drop; end = drop * .8 if foot else 0; ln = y1 - y0 + end; v, f, uv = [], [], []; s0 = MATS[m.name][0]; r = .035
    def bend(s, a, b, dr):   # length along the cloth -> place across, height below the top, how far down the side
        if s < dr: t = dr - s; return a - min(r, t) * .6 - .008, -max(0, t - r * .4), min(1, t / dr)
        if s > dr + (b - a): t = s - dr - (b - a); return b + min(r, t) * .6 + .008, -max(0, t - r * .4), min(1, t / dr)
        return a + s - dr, 0, 0
    for j in range(ny + 1):
        t = j / ny * ln; yy, zy, dy = (y1 - t, 0, 0) if t < y1 - y0 else (y0 - min(r, t - (y1 - y0)) * .6 - .01, -max(0, t - (y1 - y0) - r * .4), 1)
        for i in range(nx + 1):
            s = i / nx * full; xx, zx, dx = bend(s, x0, x1, drop); top = 1 - max(dx, dy); q = .0045 * math.sin(xx * 14 + yy * 5 + ph[0]) + .004 * math.sin(yy * 17 - xx * 6 + ph[1]) + .0025 * math.sin(xx * 37 + yy * 29 + ph[2]); k = .013 * math.sin(yy * 21 + ph[3]) + .008 * math.sin(yy * 43 + ph[4]); k2 = .012 * math.sin(xx * 23 + ph[5]) + .007 * math.sin(xx * 47 + ph[6])
            side = -1 if s < drop else 1; p = V((xx + side * dx * (.004 + k * dx), yy - dy * (.004 + k2) * min(1, -zy / drop * 2), z + off + q * top + min(zx, zy) * (1 + .03 * math.sin(yy * 9 + xx * 8 + ph[7])))); v.append(p); uv.append((s / s0, t / s0))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a + nx + 1, a + nx + 2, a + 1, a))
    o = obj('bedding', v, f, m, True, [uv[k] for q in f for k in q], 'vx'); o['fine'] = .09; return o
def coat(m, trim, at, turn=0, seed=2, long=.68, wide=.42, thick=.13):
    """A work jacket on a hook: weight pulls it into folds from the collar, sleeves hang in front of the body."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(6)]; v, f = [], []; N, M = 38, 20; o = []
    for j in range(M + 1):
        t = j / M; sh = min(1, .22 + t / .16 * .78) if t < .16 else 1; w = wide / 2 * sh * (.86 + .14 * t); d = thick / 2 * (.55 + .45 * min(1, t * 3)); z = -long * t - .03 * (1 - sh)
        for i in range(N): a = i / N * math.tau; fold = (.011 * math.sin(a * 7 + ph[0] + t * 1.6) + .008 * math.sin(a * 11 + ph[1] - t * 2)) * min(1, t * 2.2 + .15); c, s = math.cos(a), math.sin(a); v.append(((w + fold) * math.copysign(abs(c) ** .8, c) + .006 * math.sin(t * 9 + ph[2]), (d + fold) * math.copysign(abs(s) ** .8, s), z + .008 * math.sin(a * 3 + ph[3]) * t))
    for j in range(M):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    f.append(tuple(range(N))); o.append(obj('coat', v, f, m, True)); boxuv(o[0])
    for s in (-1, 1):
        v, f = [], []; P_ = [V((s * wide * .36, 0, -.035)), V((s * wide * .47, -.045, -.16)), V((s * wide * .44, -.075, -.34)), V((s * wide * .40, -.080, -.52)), V((s * wide * .38, -.078, -.60))]; K = 18; Q = 14
        for j in range(K + 1):
            t = j / K * (len(P_) - 1); i = min(int(t), len(P_) - 2); p = P_[i].lerp(P_[i + 1], t - i); r = .056 - .016 * j / K
            for a in range(Q): b = a / Q * math.tau; e = 1 + .10 * math.sin(j * 1.35 + b * 2 + ph[4]) + .06 * math.sin(j * 2.3 - b + ph[5]); v.append(p + V((r * e * math.cos(b), r * .72 * e * math.sin(b), .006 * math.sin(b * 2 + j))))
        for j in range(K):
            for a in range(Q): f.append((j * Q + a, j * Q + (a + 1) % Q, (j + 1) * Q + (a + 1) % Q, (j + 1) * Q + a))
        f.append(tuple(range(K * Q, (K + 1) * Q))[::-1]); f.append(tuple(range(Q))); q = obj('sleeve', v, f, m, True); boxuv(q); o.append(q); o.append(lathe([(.041, 0), (.043, .006), (.043, .034), (.041, .040)], m, P_[-1] + V((0, 0, .002)), 16))
    o.append(tube([(-.075, .012, -.040), (-.070, -.045, -.030), (0, -.062, -.050), (.070, -.045, -.030), (.075, .012, -.040), (0, .040, -.004)], .017, m, 10, closed=True)); o.append(box((-.0035, -thick / 2 - .021, -long + .05), (.0035, -thick / 2 + .02, -.09), trim, .001)); o.append(tube([(-.02, .035, .0), (0, .04, .028), (.02, .035, .0)], .0025, trim, 6))
    for q in o: q['bake'] = 'vx'; q['fine'] = .07
    return place(o, Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z'))
def bed(x, y, m, w=.92, l=1.98):
    """A plain steel dormitory bed, head at the wall y, made up as the handbook asked: sheet, blanket, pillow."""
    st, tick, sheet, wool, pil = (m[k] for k in ('steel', 'tick', 'sheet', 'wool', 'pillow')); a, b = x - w / 2, x + w / 2; y0 = y + .04; y1 = y0 + l
    for yy, h in ((y0, .92), (y1, .70)):
        tube([(a, yy, .01), (a, yy, h - .10), (a + .03, yy, h - .03), (a + .10, yy, h), (b - .10, yy, h), (b - .03, yy, h - .03), (b, yy, h - .10), (b, yy, .01)], .0165, st, 12); tube([(a, yy, .36), (x, yy, .36), (b, yy, .36)], .012, st, 8)
        for i in range(1, 6): u = a + w * i / 6; tube([(u, yy, .36), (u, yy, (h + .36) / 2), (u, yy, h - (.004 if 1 < i < 5 else .006))], .0065, st, 8)
        for u in (a, b): lathe([(0, 0), (.022, 0), (.024, .006), (.020, .03), (.017, .034)], m['rubber'], (u, yy, 0), 14)
    for u in (a + .012, b - .012): box((u - .003, y0, .285), (u + .003, y1, .325), st, .001); box((min(u, u + (.03 if u < x else -.03)), y0, .285), (max(u, u + (.03 if u < x else -.03)), y1, .290), st, 0)
    soft((a + .025, y0 + .03, .30), (b - .025, y1 - .03, .447), tick, .035, .004, (12, 12, 3), 3, fine=.12)
    z = .471; o = blanket(a + .028, b - .028, y0 + .035, y0 + .62, z - .004, .13, sheet, 5, .0, foot=False, nx=40, ny=14); q = blanket(a + .022, b - .022, y0 + .60, y1 - .030, z, .235, wool, 5, .009)
    q2 = blanket(a + .020, b - .020, y0 + .52, y0 + .74, z, .225, sheet, 5, .018, foot=False, ny=8)   # the sheet turned down over the blanket
    p = soft((x - .32, y0 + .07, z + .004), (x + .30, y0 + .46, z + .125), pil, .055, .030, (14, 14, 5), 7); p.matrix_basis = Matrix.Translation((x, y0 + .26, 0)) @ Matrix.Rotation(.06, 4, 'Z') @ Matrix.Translation((-x, -y0 - .26, 0)) @ p.matrix_basis
    return z
def footlocker(x0, y0, w, d, h, m, trim):
    """Plywood trunk with steel edges, hasp and handles."""
    for o in (box((x0 + .004, y0 + .004, .02), (x0 + w - .004, y0 + d - .004, h - .085), m, .003), box((x0 + .002, y0 + .002, h - .080), (x0 + w - .002, y0 + d - .002, h), m, .005)): o['fine'] = .09
    for a, b in ((x0, y0), (x0 + w, y0), (x0, y0 + d), (x0 + w, y0 + d)):
        sx, sy = (1 if a == x0 else -1), (1 if b == y0 else -1); box((min(a, a + sx * .028), min(b, b + sy * .003), .018), (max(a, a + sx * .028), max(b, b + sy * .003), h - .083), trim, .0008); box((min(a, a + sx * .003), min(b, b + sy * .028), .018), (max(a, a + sx * .003), max(b, b + sy * .028), h - .083), trim, .0008); box((min(a, a + sx * .045), min(b, b + sy * .045), h - .034), (max(a, a + sx * .045), max(b, b + sy * .045), h + .0016), trim, .004)
    for z in (h - .098, h - .078): box((x0 - .0005, y0 - .0005, z), (x0 + w + .0005, y0 + d + .0005, z + .013), trim, .001)
    for s in (.24, .76):
        q = y0 + d; u = x0 + w * s; box((u - .018, q, h - .135), (u + .018, q + .004, h - .035), trim, .001); box((u - .010, q + .003, h - .100), (u + .010, q + .012, h - .062), trim, .002)
    q = y0 + d; u = x0 + w / 2; box((u - .032, q, h - .150), (u + .032, q + .004, h - .030), trim, .001); lathe([(0, 0), (.012, 0), (.012, .006), (0, .008)], trim, (0, 0, 0), 16).matrix_basis = Matrix.Translation((u, q + .004, h - .115)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
    for s, X in ((-1, x0), (1, x0 + w)): tube([(X + s * .004, y0 + d / 2 - .055, h * .62), (X + s * .022, y0 + d / 2 - .050, h * .58), (X + s * .024, y0 + d / 2, h * .565), (X + s * .022, y0 + d / 2 + .050, h * .58), (X + s * .004, y0 + d / 2 + .055, h * .62)], .006, trim, 8)
def desk(x0, y0, w, d, h, wood, metal, dark):
    """A small dormitory desk: one drawer under the top, three at the side."""
    box((x0, y0, h - .026), (x0 + w, y0 + d, h), wood, .004, 0, coll='lm'); box((x0 + .02, y0 + .02, .0), (x0 + .042, y0 + d - .03, h - .026), wood, .002, 2); x1 = x0 + w - .38
    for u in (x1, x0 + w - .042): box((u, y0 + .02, 0), (u + .022, y0 + d - .03, h - .026), wood, .002, 2)
    box((x0 + .042, y0 + .02, h - .34), (x1, y0 + .036, h - .026), wood, .001, 0); box((x1 + .022, y0 + .02, .06), (x0 + w - .042, y0 + .034, h - .026), wood, 0, 2); box((x1 + .022, y0 + .02, .05), (x0 + w - .042, y0 + d - .05, .07), wood, 0, 0)
    q = y0 + d - .03; fr = [(x0 + .046, x1 - .004, h - .130, h - .032)] + [(x1 + .026, x0 + w - .046, a, b) for a, b in ((h - .175, h - .032), (h - .345, h - .181), (.075, h - .351))]
    for a, b, c, e in fr: box((a, q - .020, c), (b, q, e), wood, .003, 0); u = (a + b) / 2; z = (c + e) / 2 + .012; tube([(u - .045, q, z), (u - .040, q + .018, z - .004), (u, q + .022, z - .006), (u + .040, q + .018, z - .004), (u + .045, q, z)], .0042, metal, 8)
    box((x0 + .045, y0 + .04, h - .128), (x0 + w - .045, q - .022, h - .028), dark, 0); box((x1 + .023, y0 + .04, .071), (x0 + w - .043, q - .022, h - .03), dark, 0)
def rope(m, at, turns=8, r=.125, w=.0052):
    """A hank of climbing rope, coiled flat, with its tail across."""
    p = [((r - .013 * (t / math.tau % 3)) * (1 + .06 * math.sin(t * .37 + 1)) * math.cos(t) + .006 * math.sin(t * 2.3), (r - .013 * (t / math.tau % 3)) * .78 * (1 + .06 * math.cos(t * .61)) * math.sin(t) + .005 * math.cos(t * 1.7), .006 + .0095 * int(t / math.tau / 3) + .004 * abs(math.sin(t * .5 + .6))) for t in [i * math.tau / 7 for i in range(turns * 7 + 3)]]; a = p[-1]
    p += [(a[0] - .05, a[1] - .035, .045), (a[0] - .115, a[1] - .06, .036), (a[0] - .18, a[1] - .035, .016), (a[0] - .235, a[1] + .012, .007)]; o = tube(p, w, m, 5); o['fine'] = .10; return move(o, at)
def carabiner(m, at, turn=0, k=1.0):
    o = tube([(0, -.05, .005), (.026, -.046, .005), (.030, -.02, .005), (.022, .030, .005), (.010, .050, .005), (-.012, .050, .005), (-.022, .038, .005), (-.022, -.030, .005), (-.014, -.047, .005)], .005, m, 8, closed=True); b = lathe([(.0068, -.018), (.0072, -.016), (.0072, .016), (.0068, .018)], m, (0, 0, 0), 12); b.matrix_basis = Matrix.Translation((-.022, .002, .005)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); return move([o, b], at, turn, k)
def mop_bucket(x, y, m, turn=0):
    """Yellow steel-ringed bucket on casters with a wringer, a string mop standing in it."""
    ye, st, dk, cot, wd, wt = (m[k] for k in ('yellow', 'steel', 'rubber', 'cotton', 'ash', 'water')); g = random.Random(8); o = []
    rr = lambda a, b, r, n=6: [(sx * (a - r) + r * math.cos(t), sy * (b - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in [(t0 + i / n) * math.pi / 2 for i in range(n + 1)]]
    v, f = [], []; L = [(.175, .125, .06), (.215, .150, .36), (.226, .160, .36), (.226, .160, .372), (.210, .146, .372), (.170, .120, .075)]
    for a, b, z in L: v += [(p, q, z) for p, q in rr(a, b, .06)]
    n = len(v) // len(L); f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(L) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(5 * n, 6 * n))]; b_ = obj('bucket', v, f, ye, True); b_.data.set_sharp_from_angle(angle=math.radians(40)); b_['bake'] = 'vx'; boxuv(b_); o.append(b_)
    w = obj('water', [(p, q, .235) for p, q in rr(.185, .127, .05)], [tuple(range(n))], wt); w['bake'] = 'vx'; boxuv(w); o.append(w)
    for sx in (-1, 1):
        for sy in (-1, 1): wh = lathe([(0, -.011), (.026, -.011), (.030, -.007), (.030, .007), (.026, .011), (0, .011)], dk, (0, 0, 0), 18); wh.matrix_basis = Matrix.Translation((sx * .15, sy * .105, .030)) @ Matrix.Rotation(math.radians(20 * sx * sy), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'); o += [wh, box((sx * .15 - .018, sy * .105 - .017, .050), (sx * .15 + .018, sy * .105 + .017, .066), st, .003)]
    o += [box((.02, -.135, .345), (.215, .135, .395), st, .004), box((.035, -.120, .36), (.200, .120, .3955), dk, 0), box((.045, -.115, .25), (.052, .115, .392), st, .001), box((.186, -.115, .25), (.193, .115, .392), st, .001), tube([(.12, -.145, .385), (.12, -.150, .50), (.10, -.150, .64), (.09, -.150, .70)], .009, st, 10), lathe([(0, 0), (.013, 0), (.015, .01), (.015, .09), (.012, .10), (0, .10)], dk, (.088, -.150, .69), 14)]
    for _ in range(38): a = g.random() * math.tau; r = g.uniform(.01, .045); q = V((-.075 + r * math.cos(a), r * math.sin(a), .345 + g.uniform(-.01, .02))); e = V((-.085 + 2.0 * r * math.cos(a), 1.7 * r * math.sin(a), .225 + g.uniform(-.02, .02))); o.append(tube([q, (q + e) / 2 + V((g.uniform(-.008, .008), g.uniform(-.008, .008), .012)), e], .0042, cot, 4))
    o += [box((-.125, -.020, .345), (-.025, .020, .385), st, .006), tube([(-.075, 0, .37), (-.11, .012, .9), (-.155, .025, 1.52)], .0125, wd, 12)]; return move(o, (x, y, 0), turn)
def exit_sign(x, y, z, case, red, S, key):
    box((x - .165, y - .052, z), (x + .165, y - .002, z + .195), case, .006); return printed(S, key, (x, y - .0535, z + .0975), (0, -1, 0), .305, .170, material=red)
def bell(p, n, red, metal):
    """An electric gong: pressed steel dome with its works in a box underneath."""
    M = Matrix.Translation(p) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return place([lathe([(.012, .058), (.030, .057), (.058, .048), (.071, .032), (.0745, .018), (.0735, .0165), (.068, .032), (.056, .044)], red, (0, 0, 0), 36), lathe([(0, .066), (.007, .065), (.009, .058), (.012, .058)], metal, (0, 0, 0), 12), box((-.032, -.115, 0), (.032, .030, .036), red, .004), tube([(0, -.070, .036), (.004, -.074, .044), (.010, -.080, .046)], .0022, metal, 6), lathe([(0, 0), (.012, 0), (.012, .016), (0, .016)], metal, (0, 0, .001), 12)], M)
def speaker(p, n, wood, cloth_):
    M = Matrix.Translation(p) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); w, h = .27, .21; o = [box((-w / 2, -h / 2, 0), (w / 2, h / 2, .07), wood, .004, 0), box((-w / 2 + .022, -h / 2 + .022, .0695), (w / 2 - .022, h / 2 - .022, .0715), cloth_, 0)]
    o += [box((a, b, .066), (c, d, .080), wood, .003) for a, b, c, d in ((-w / 2 + .004, -h / 2 + .004, w / 2 - .004, -h / 2 + .024), (-w / 2 + .004, h / 2 - .024, w / 2 - .004, h / 2 - .004), (-w / 2 + .004, -h / 2 + .024, -w / 2 + .024, h / 2 - .024), (w / 2 - .024, -h / 2 + .024, w / 2 - .004, h / 2 - .024))]; return place(o, M)
