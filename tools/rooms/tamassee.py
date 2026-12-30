"""August 1921: the first opportunity school, in the Blue Ridge foothills at Tamassee. Hewn logs and chinking, a fieldstone chimney, morning sun over the long table."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
from nightschool import *
from nightschool import scanmap, stock

def quilt(name, S=1024, seed=1, palette=0, n=6, sash=.14):
    """Nine-patch blocks set with plain sashing, cut from scanned cloth, with the puckered relief of hand quilting. Repeats every n blocks."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(seed); weave = scanmap('hessian_380', ('diffuse', 'col'), S).mean(2); weave = (weave / weave.mean() - 1) * .7 + 1
    tiled = lambda t: (lambda a: np.tile(a / a.max(), (4, 4))[:S, :S])(scanmap(t, ('diffuse', 'col'), S // 3).mean(2)); ging, check = tiled('gingham_check'), tiled('fabric_pattern_07')
    dots = np.zeros((S, S), np.float32); yy, xx = np.mgrid[0:S, 0:S]; q = 14
    for oy, ox in ((0, 0), (q // 2, q // 2)): dots = np.maximum(dots, np.exp(-(((yy + oy) % q - q / 2) ** 2 + ((xx + ox) % q - q / 2) ** 2) / 3.2))
    stripe = .5 + .5 * np.sign(np.sin(xx / 2.6)); cols = (((58, 74, 104), (134, 52, 44), (92, 102, 84), (164, 128, 82), (104, 70, 84), (120, 132, 146), (70, 56, 50)), ((142, 60, 46), (176, 138, 82), (84, 96, 70), (72, 84, 116), (152, 100, 78)))[palette]; cream = np.array((222, 208, 180), np.float32); c = np.zeros((S, S, 3), np.float32); h = np.zeros((S, S), np.float32); B = S / n; s = B * sash; k = (B - s) / 3
    def cut(i, base): b = np.array(base, np.float32); m = (None, dots, ging, stripe, check)[i % 5]; return np.broadcast_to(b, (S, S, 3)) if m is None else b * (1 - m[..., None] * .55) + cream * m[..., None] * .55
    c[:] = cream * .97; fab = [cut(int(g.integers(0, 5)), cols[i % len(cols)]) for i in range(12)]; plain = np.broadcast_to(cream, (S, S, 3))
    for by in range(n):
        for bx in range(n):
            a, b = fab[int(g.integers(0, 12))], fab[int(g.integers(0, 12))]
            for i in range(3):
                for j in range(3):
                    y0, x0 = int(by * B + s + i * k), int(bx * B + s + j * k); y1, x1 = int(by * B + s + (i + 1) * k), int(bx * B + s + (j + 1) * k); f = a if (i + j) % 2 == 0 else (b if (bx + by) % 2 else plain); c[y0:y1, x0:x1] = f[y0:y1, x0:x1] * g.uniform(.9, 1.07); u, v = np.mgrid[0:y1 - y0, 0:x1 - x0]; h[y0:y1, x0:x1] = (np.minimum(np.minimum(u, y1 - y0 - u), np.minimum(v, x1 - x0 - v)) / k * 2.4).clip(0, 1) ** .5
    d = np.minimum((xx + yy) % (B / 4), (xx - yy) % (B / 4)); h = h * 3 + np.minimum(d / 7, 1) ** .6 * 2.5 + (weave - 1) * 4 + ornament.noise(S, S, 14, g, 3) * 5
    fade = 1 + ornament.noise(S, S, 3, g, 4)[..., None] * .18; c = c * weave[..., None] * fade * (.86 + .14 * (np.minimum(d / 7, 1) ** .6)[..., None]); grey = c.mean(2, keepdims=True); c = grey + (c - grey) * .82
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(h, .30).save(p['n']); Image.fromarray(np.dstack([np.full((S, S), 255), np.full((S, S), 238), np.zeros((S, S))]).astype(np.uint8)).save(p['r']); return p
def braid(name, S=1024):
    """A rag rug of braided strips sewn in rings. Drawn as a circle, stretched to an oval by the mesh."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(9); yy, xx = (np.mgrid[0:S, 0:S] - S / 2 + .5) / (S / 2); r, a = np.hypot(xx, yy), np.arctan2(yy, xx); n = 26; ring = np.floor(r * n).astype(int).clip(0, n + 1); f = r * n % 1
    cols = np.array([(72, 62, 58), (128, 58, 48), (96, 104, 112), (170, 150, 118), (74, 84, 74), (150, 110, 74), (58, 66, 88), (190, 176, 150), (110, 76, 66)], np.float32); pick = g.integers(0, 9, (n + 2, 3)); cnt = ((np.arange(n + 2) + .5) * math.tau * 1.25 + 4).round(); w = a / math.tau * cnt[ring] + np.where(f < .5, f, 1 - f) * .9; c = cols[pick[ring, (w % 3).astype(int)]]; h = np.sin(np.pi * f) ** .6 * (.55 + .45 * np.sin(np.pi * (w % 1)) ** .7)
    c = c * (.42 + .62 * h)[..., None] * (1 + ornament.noise(S, S, 60, g, 3) * .5 + ornament.noise(S, S, 4, g, 3) * .25)[..., None]
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(h * 9, .30).save(p['n']); Image.fromarray(np.dstack([np.full((S, S), 255), np.full((S, S), 245), np.zeros((S, S))]).astype(np.uint8)).save(p['r']); return p

def grid(name, fn, nu, nv, material, size, uvs=None, flip=False, coll='vx'):
    v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; f = [q[::-1] for q in f] if flip else f; w = uvs or (lambda u, t: (u, t)); uv = [w(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; return obj(name, v, f, material, True, [tuple(c / size for c in uv[k]) for q in f for k in q], coll)
def bedding(cx, cy, w, l, z, drop, material, size, turn=0, folds=.012, nu=34, nv=40, seed=0, foot=True, ragged=.03, thick=.05):
    """A cover laid over a mattress w by l with its top at z, hanging `drop` down both sides and the foot (-y)."""
    r = random.Random(seed); ph = [r.random() * 6 for _ in range(6)]; W = w / 2; tw = w + 2 * drop; tl = l + (drop if foot else 0); q90 = math.pi / 2
    def over(e):   # e: how far past the edge; returns sideways, down, share of the hanging part
        a = min(e / thick, q90); return thick * math.sin(a), thick * (1 - math.cos(a)) + max(0, e - thick * q90), max(0, e - thick) / max(drop, .01)
    def fn(u, t):
        s = (u - .5) * tw; q = t * tl - (drop if foot else 0); x, y, down, o, oy = s, q, 0, 0, 0
        if abs(s) > W - thick: a, down, o = over(abs(s) - W + thick); x = math.copysign(W - thick + a, s)
        if foot and q < thick: a, d2, oy = over(thick - q); y = thick - a; down = max(down, d2)
        x += math.copysign(1, s) * o * (.02 + folds * 1.6 * math.sin(q * 13 + ph[0]) + folds * math.sin(q * 23 + ph[1])); y -= oy * (.02 + folds * 1.6 * math.sin(s * 14 + ph[2])); zz = z - down + ragged * .3 * math.sin(q * 3 + ph[5]) * o
        if not o and not oy: zz += folds * .55 * math.sin(s * 9 + q * 4 + ph[3]) * math.sin(q * 5 + ph[4])
        return x, y - l / 2, zz
    return move([grid('cover', fn, nu, nv, material, size, lambda u, t: (u * tw, t * tl))], (cx, cy, 0), turn)
def pillow(cx, cy, z, w, d, h, material, turn=0, tilt=0, seed=0):
    r = random.Random(seed); a, b = r.random() * 6, r.random() * 6; size = MATS[material.name][0]
    def side(s):
        def fn(u, t): x, y = u * 2 - 1, t * 2 - 1; e = max(0, (1 - abs(x) ** 2.6) * (1 - abs(y) ** 2.6)); return x * w / 2 * (1 - .06 * (1 - x * x) * y * y), y * d / 2 * (1 - .07 * (1 - y * y) * x * x), s * h / 2 * e ** .42 * (1 + .05 * math.sin(x * 4 + a) + .05 * math.sin(y * 5 + x * 2 + b))
        return grid('pillow', fn, 16, 12, material, size, lambda u, t: (u * w, t * d), flip=s < 0)
    o = [side(1), side(-1)]; M = Matrix.Translation((cx, cy, z + h / 2)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    for q in o: q.matrix_basis = M @ q.matrix_basis
    return o
def hewn_wall(side, material, holes=(), course=.285, gap=.088, stand=.042, seed=0):
    """Courses of hewn logs in front of the chinking: faces nearly flat, edges waned and wandering."""
    r = random.Random(seed); H, L = room['half'], room['len'] / 2; U = L if side in 'LR' else H; n = V(INTO[side]); t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); base = {'L': V((-H, 0, 0)), 'R': V((H, 0, 0)), 'B': V((0, L, 0)), 'F': V((0, -L, 0))}[side]; T = room['tall']; z = 0; o = []; size, grain = MATS[material.name]; away = t.cross(V((0, 0, 1))).dot(n) < 0
    prof = ((0, 0), (.03, .70), (.13, 1.0), (.5, 1.04), (.87, 1.0), (.97, .70), (1, 0)); m = len(prof)
    while z < T - .03:
        z1 = min(z + course * r.uniform(.88, 1.12), T + .02); ph = [r.random() * 6 for _ in range(6)]; cuts = sorted((q[0], q[1]) for q in holes if q[2] < z1 - .03 and q[3] > z + .03); u = -U; runs = []
        for a, b in cuts: runs.append((u, a, z, z1)); u = max(u, b)
        runs.append((u, U, z, z1)); runs += [w for q in holes if q[2] < z1 - .03 and q[3] > z + .03 for w in ([(q[0], q[1], q[3], z1)] if z1 - q[3] > .09 else []) + ([(q[0], q[1], z, q[2])] if q[2] - z > .09 else [])]; off, vo = r.random() * 5, r.random() * 5; dep = stand * r.uniform(.8, 1.25)
        for a, b, zl, zh in runs:
            if b - a < .03: continue
            k = max(1, round((b - a) / .30)); v, uv = [], []
            for j in range(k + 1):
                x = a + (b - a) * j / k; lo = zl + gap * .5 + .010 * math.sin(x * 2.1 + ph[0]) + .006 * math.sin(x * 5.3 + ph[1]); hi = zh - gap * .5 + .010 * math.sin(x * 1.7 + ph[2]) + .006 * math.sin(x * 6.1 + ph[3])
                for q, d in prof: zz = lo + (hi - lo) * q; v.append(base + t * x + n * (dep * d * (1 + .10 * math.sin(x * 3.3 + q * 4 + ph[4]) + .05 * math.sin(x * 9 + q * 7 + ph[5])) - .004) + V((0, 0, zz))); c = (x + off) / size, (zz + vo) / size; uv.append(c if grain == 'u' else c[::-1])
            f = [(j * m + q, (j + 1) * m + q, (j + 1) * m + q + 1, j * m + q + 1) for j in range(k) for q in range(m - 1)] + [tuple(range(m))[::-1], tuple(range(k * m, k * m + m))]; f = [q[::-1] for q in f] if away else f; o.append(obj('log', v, f, material, True, [uv[c] for q in f for c in q], 'vx'))
        z = z1
    return o
def fieldstone(at, u, v, W, Hh, material, holes=(), cell=.24, aspect=1.6, relief=.045, seed=0, joint=.010):
    """Fieldstones laid in a W by Hh field: cells of a jittered grid, rounded, domed and set in mortar. at + u*x + v*y; stones stand out along u x v."""
    r = random.Random(seed); u, v = V(u), V(v); n = u.cross(v).normalized(); mats_ = material if isinstance(material, (list, tuple)) else [material]; cw, ch = cell * aspect, cell / aspect ** .15; nx, ny = max(1, round(W / cw)), max(1, round(Hh / ch)); o = []
    P = [((i + (.5 if j % 2 else 0) + r.uniform(-.30, .30)) * W / nx, (j + .5 + r.uniform(-.30, .30)) * Hh / ny) for j in range(-1, ny + 1) for i in range(-1, nx + 2)]; inside = lambda x, y: 0 < x < W and 0 < y < Hh and not any(a < x < b and c < y < d for a, b, c, d in holes)
    def clip(poly, px, py, nx_, ny_):
        out = []; s = [(x - px) * nx_ + (y - py) * ny_ for x, y in poly]
        for k in range(len(poly)):
            a, b = poly[k - 1], poly[k]; sa, sb = s[k - 1], s[k]
            if (sa < 0) != (sb < 0): t = sa / (sa - sb); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if sb <= 0: out.append(b)
        return out
    for q in P:
        if not inside(*q): continue
        poly = [(0, 0), (W, 0), (W, Hh), (0, Hh)]
        for p in P:
            if p is not q and poly and math.dist(p, q) < cell * 4: poly = clip(poly, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, p[0] - q[0], p[1] - q[1])
        for a, b, c, d in holes:
            if poly and min(x for x, _ in poly) < b and max(x for x, _ in poly) > a and min(y for _, y in poly) < d and max(y for _, y in poly) > c: g = max((a - q[0], a, 0, 1, 0), (q[0] - b, b, 0, -1, 0), (c - q[1], 0, c, 0, 1), (q[1] - d, 0, d, 0, -1)); poly = clip(poly, *g[1:])
        if len(poly) < 3: continue
        A = sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly))) / 2
        if abs(A) < .0025: continue
        cx, cy = sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly); rr = math.sqrt(abs(A) / math.pi); k = max(.5, 1 - joint / rr); poly = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in poly]
        for e in (.14, .27): poly = [(poly[i - 1][0] * (1 - w) + poly[i][0] * w, poly[i - 1][1] * (1 - w) + poly[i][1] * w) for i in range(len(poly)) for w in (e, 1 - e)]
        out = [poly[0]]; [out.append(p) for p in poly[1:] if math.dist(p, out[-1]) > .034]; poly = out if math.dist(out[0], out[-1]) > .012 else out[:-1]; m, N = len(poly), []
        if m < 4: continue
        dep = relief * r.uniform(.6, 1.35); tx, ty = r.uniform(-.10, .10), r.uniform(-.10, .10)
        for s, d in ((1.0, -.35), (.985, .55), (.93, .90), (.60, 1.0)): N += [V(at) + u * (cx + (x - cx) * s) + v * (cy + (y - cy) * s) + n * (dep * d * (1 + r.uniform(-.13, .13)) + (d > 0) * ((x - cx) * tx + (y - cy) * ty)) for x, y in poly]
        N.append(V(at) + u * cx + v * cy + n * dep * r.uniform(.95, 1.1)); f = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [(3 * m + i, 3 * m + (i + 1) % m, 4 * m) for i in range(m)]
        if A < 0: f = [q_[::-1] for q_ in f]
        s = obj('stone', N, f, r.choice(mats_), True, coll='vx'); size = MATS[s.data.materials[0].name][0]; a_ = r.random() * 6; du, dv = r.random() * 3, r.random() * 3; l = s.data.uv_layers.new(name='uv')
        for lp in s.data.loops: q_ = N[lp.vertex_index] - V(at); x, y = q_.dot(u), q_.dot(v); l.data[lp.index].uv = ((x * math.cos(a_) - y * math.sin(a_)) / size + du, (x * math.sin(a_) + y * math.cos(a_)) / size + dv)
        o.append(s)
    return o
def shuffled_floor(material, tex, n, z=0):
    """One flat floor, but every board slides its own way along the grain, so the scan's board ends never line up. n boards per repeat, grain along the picture's width."""
    size = MATS[material.name][0]; row = scanmap(tex, ('diff', 'col'), 1024).mean((1, 2)); k = 1024 // n; phase = int(np.argmin([row[[(o + i * 1024 // n) % 1024 for i in range(n)]].mean() for o in range(k)])) / 1024; H, L = room['half'], room['len'] / 2; b = size / n; v, f, uv = [], [], []; x = -H; i = 0
    while x < H - 1e-4:   # the picture runs down, v runs up
        x1 = min(x + b, H); c = len(v); v += [(x, -L, z), (x1, -L, z), (x1, L, z), (x, L, z)]; f.append((c, c + 1, c + 2, c + 3)); o = R.random(); v0 = 1 - phase + (R.randrange(n)) / n; e = v0 + (x1 - x) / size; uv += [(o, v0), (o, e), (o + 2 * L / size, e), (o + 2 * L / size, v0)]; x = x1; i += 1
    return obj('floor', v, f, material, uvs=uv)
def plank_table(wood, cx, cy, l, w, h=.76, boards_=4, turn=0):
    """Long table of loose-jointed boards on sawbuck legs, its grain along x."""
    o = []; bw = w / boards_
    for i in range(boards_): d = R.uniform(-.012, .012); q = bar((-l / 2 + d, -w / 2 + i * bw + .002, h - .034), (l / 2 + d, -w / 2 + (i + 1) * bw - .002, h - .0004), wood, .004, 0); o += [q, boxuv(obj('top', [(x, y, h) for x, y in ((-l / 2 + d + .004, -w / 2 + i * bw + .006), (l / 2 + d - .004, -w / 2 + i * bw + .006), (l / 2 + d - .004, -w / 2 + (i + 1) * bw - .006), (-l / 2 + d + .004, -w / 2 + (i + 1) * bw - .006))], [(0, 1, 2, 3)], wood), 0)]
    for sx in (-1, 1):
        x = sx * (l / 2 - .34)
        for s in (-1, 1): q = bar((-.035, -.045, -.42), (.035, .045, .41), wood, .004, 2); q.matrix_basis = Matrix.Translation((x + s * .036, 0, .372)) @ Matrix.Rotation(s * rad(33), 4, 'X'); o.append(q)
        o.append(bar((x - .05, -w / 2 + .06, h - .10), (x + .05, w / 2 - .06, h - .036), wood, .004, 1))
    o.append(bar((-l / 2 + .38, -.05, .33), (l / 2 - .38, .05, .38), wood, .004, 0)); return move(o, (cx, cy, 0), turn)
def plank_bench(wood, cx, cy, l, turn=0, h=.45, w=.27):
    o = [bar((-l / 2, -w / 2, h - .038), (l / 2, w / 2, h - .0004), wood, .006, 0), boxuv(obj('top', [(-l / 2 + .006, -w / 2 + .006, h), (l / 2 - .006, -w / 2 + .006, h), (l / 2 - .006, w / 2 - .006, h), (-l / 2 + .006, w / 2 - .006, h)], [(0, 1, 2, 3)], wood), 0)]
    for s in (-1, 1): q = bar((-.018, -w / 2 + .02, -.41), (.018, w / 2 - .02, 0), wood, .004, 2); q.matrix_basis = Matrix.Translation((s * (l / 2 - .22), 0, h - .036)) @ Matrix.Rotation(s * rad(-6), 4, 'Y'); o.append(q)
    for s in (-1, 1): o.append(bar((-l / 2 + .10, s * (w / 2 - .03) - .011, h - .11), (l / 2 - .10, s * (w / 2 - .03) + .011, h - .038), wood, .003, 0))
    return move(o, (cx, cy, 0), turn)
def bowl(material, x, y, z, r=.13, h=.075, rim=None, seg=36, foot=.45):
    o = [lathe([(0, .004), (r * foot, .0), (r * foot, .008), (r * .78, h * .42), (r * .97, h * .95), (r, h), (r * .975, h * 1.01), (r * .93, h * .94), (r * .73, h * .44), (r * .40, .016), (0, .013)], material, (x, y, z), seg)]
    if rim: o.append(lathe([(r * .985, h * .955), (r * 1.018, h * .985), (r * 1.005, h * 1.03), (r * .965, h * 1.02), (r * .96, h * .97)], rim, (x, y, z), seg))
    return o
def crock(salt, band, x, y, z, r=.10, h=.24): return [lathe([(0, 0), (r * .92, 0), (r, .01), (r, h * .88), (r * .97, h * .93), (r * 1.04, h * .95), (r * 1.04, h), (r * .93, h), (r * .90, h * .9), (r * .9, h * .4), (0, h * .4)], salt, (x, y, z), 32), lathe([(r * 1.003, h * .70), (r * 1.003, h * .715)], band, (x, y, z), 32)]
def mug(material, x, y, z, r=.041, h=.082, turn=0, rim=None): return move(bowl(material, 0, 0, 0, r, h, rim, 22, .93) + [tube([(r * .97, 0, h * .82), (r * 1.6, 0, h * .80), (r * 1.72, 0, h * .45), (r * .97, 0, h * .22)], .0045, material, 6)], (x, y, z), turn)
def paper(material, x, y, z, w=.2, d=.27, turn=0, ink=None, lines=9):
    o = [grid('sheet', lambda u, t: ((u - .5) * w, (t - .5) * d, .0012 + .007 * abs(2 * u - 1) ** 3 * (t > .5) + .004 * (1 - t) ** 4), 4, 4, material, .6, lambda u, t: (u * w, t * d))]
    if ink: o += [obj('hand', [(-w * .38, q, .0022), (w * .3, q, .0022), (w * .3, q + .0025, .0022), (-w * .38, q + .0025, .0022)], [(0, 1, 2, 3)], ink, coll='vx') for q in [d * .38 - i * d * .085 for i in range(lines)]]
    return move(o, (x, y, z), turn)
def put(objs, M):
    for q in objs: q.matrix_basis = M @ q.matrix_basis
    return objs
def at_(x, y, z, turn=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
def pencil(yellow, lead, wood, x, y, z, turn): return put([lathe([(.0036, .012), (.0036, .165)], yellow, seg=6), lathe([(0, 0), (.0036, .012)], wood, seg=6), lathe([(0, -.0005), (.0011, .003)], lead, seg=6)], at_(x, y, z + .0036, turn) @ Matrix.Rotation(rad(90), 4, 'Y'))

def build():
    import tamassee_more as more
    start('tamassee', 8, 9, 3.2, ambience='lodge', exposure=2.9); H, L, T = 4, 4.5, 3.2; m = stock()
    sky('gamrig', 10, turn=rad(0), view_exposure=.32, tint=(1, .99, .97)); sun((.78, .20, -.46), 46, (1, .93, .81), 1.1, 1.0)
    logs = mat('hewn logs', files=more.hewn('hewn logs'), size=1.5, color=(1.14, 1.12, 1.08), grain='u', nscale=1.15); chink = mat('chinking', 'white_plaster_02', .9, (1.55, 1.48, 1.32), 1); floor = mat('wide pine floor', 'wood_planks', 1.5, (1.0, 1.04, 1.08), .95, grain='u', res=2048, nscale=1.2); roof = mat('ceiling pine', 'wooden_planks', 2.0, (1.35, 1.33, 1.28), 1, grain='u', nscale=1.2); beam = logs; pine = mat('table pine', 'brown_planks_09', 1.3, (.90, .78, .64), .95, grain='u', nscale=.8); trimm = pine
    glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True); st = [mat('fieldstone a', 'rock_boulder_dry', .8, (.62, .56, .48), 1), mat('fieldstone b', 'rock_boulder_dry', .7, (.44, .40, .36), 1), mat('fieldstone c', 'rock_2', .9, (.62, .54, .46), 1)]; mortar = mat('mortar', 'rough_plaster_03', .7, (.55, .50, .43), 1); ash = mortar; soot = mat('sooted stone', 'rock_boulder_dry', .8, (.022, .019, .017), 1); ember = mat('ember', color=(.05, .02, .01), rough=.9, emissive=(2.0, .32, .035)); char = mat('charred bark', 'pine_bark', .35, (.026, .022, .019), 1); bark = mat('bark', 'pine_bark', .4, (.6, .52, .46), 1); cleft = mat('split wood', 'raw_plank_wall', .8, (.80, .64, .46), 1, grain='u')
    white = mat('white enamel', color=(.80, .80, .76), rough=.14); blue = mat('blue enamel', color=(.035, .07, .17), rough=.2); salt = mat('stoneware', color=(.42, .37, .30), rough=.32); cob = blue; q1 = mat('quilt', files=quilt('quilt'), size=1.55); q2 = mat('quilt red', files=quilt('quilt red', seed=5, palette=1, n=5), size=1.5); muslin = mat('muslin', 'rough_linen', .4, (1.6, 1.2, .78), 1, thin=.45); tick = muslin; ging = mat('blue gingham', 'fabric_pattern_07', .22, (.50, .50, .52), 1, thin=.22); rug = mat('rag rug', files=braid('rag rug'), size=1); yellow = mat('pencil', color=(.55, .30, .05), rough=.4); mount = mat('mount board', 'white_plaster_02', .8, (1.15, 1.08, .92), 1, nscale=.15); oak = mat('dark oak', 'lacquered_cherry_wood', 1.2, (2.0, 1.55, 1.2), .7, grain='u', nscale=.6); felt = m['iron']; straw = mat('straw', 'hessian_230', .16, (1.25, 1.1, .72), 1, nscale=.8)
    cali = mat('tablecloth', files=more.calico('tablecloth', (62, 34, 38), ((206, 190, 162), (188, 142, 128), (214, 202, 178)), n=15, r=(24, 36)), size=.42, thin=.12); sprig = mat('dress calico', files=more.calico('dress calico', (70, 88, 118), ((206, 202, 190), (190, 186, 180)), n=64, r=(9, 14), leaf=(96, 108, 116), seed=4), size=.26, thin=.2); cover = mat('coverlet', files=more.overshot('coverlet'), size=.62); linen = mat('apron cotton', 'rough_linen', .3, (1.75, 1.52, 1.18), 1, thin=.3); red = m['cloths'][0]
    opal = mat('opal glass', color=(.80, .79, .74), rough=.12, thin=.5, double=True); flour = mat('flour', files=more.meal('flour'), size=.20, color=(.80, .74, .63), rough=1.0, nscale=.55); stave = cleft; hoop = mat('hickory hoop', 'raw_plank_wall', .7, (.52, .38, .25), 1, grain='u'); tissue = mat('pattern tissue', color=(.62, .47, .29), rough=.85, thin=.25); reed = mat('basket reed', 'raw_plank_wall', .4, (1.05, .82, .52), .9, grain='u', nscale=.4); bone = m['page']; zinc = mat('zinc', color=(.42, .43, .44), rough=.48, metal=.85)
    fruit = more.preserves('preserves'); fills = [mat('peaches', files=fruit, size=.16, color=(1.0, .46, .10), rough=.35)]; pmap = {'d': f"{TEX}/tamassee-peaches_d.webp"}; fills += [mat('tomatoes', maps=pmap, size=.13, color=(.62, .07, .03), rough=.35), mat('beans', maps=pmap, size=.06, color=(.30, .33, .07), rough=.4)]
    # shell
    ww, z0, z1 = 1.1, .92, 2.26; wy = (-2.55, -.55, 1.45); door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); hl = [window('L', y, ww, z0, z1, trimm, glass, cols=3, rows=2, deep=.2) for y in wy]; hr = [window('R', y, ww, z0, z1, trimm, glass, cols=3, rows=2, deep=.2) for y in (-2.9, 3.35)]
    shuffled_floor(floor, 'wood_planks', 8); slab(T, roof, up=False, along=1); fy = 1.15; bw = 1.12; X0 = H - .62; pad = .115
    wall('L', chink, 0, None, hl); wall('R', chink, 0, None, hr); wall('F', chink, 0, None, [door]); wall('B', chink, 0, None, [door]); wide = lambda hs: [(a - pad, b + pad, c - .12, d + pad) for a, b, c, d in hs]; dd = [(-DOOR_W / 2 - pad, DOOR_W / 2 + pad, -1, DOOR_H + pad)]
    hewn_wall('L', logs, wide(hl), seed=1); hewn_wall('R', logs, wide(hr) + [(fy - bw - .01, fy + bw + .01, 0, T)], seed=2); hewn_wall('F', logs, dd, seed=3); hewn_wall('B', logs, dd, seed=4)
    # plank casings stand proud of the logs
    for s, hs in (('L', hl), ('R', hr)):
        w_, g_ = (-H, 1) if s == 'L' else (H, -1); bx_ = lambda y0_, y1_, c0, c1, t_, al: bar((min(w_, w_ + t_ * g_), y0_, c0), (max(w_, w_ + t_ * g_), y1_, c1), trimm, .005, al)
        for a, b, c, d in hs: bx_(a - .12, a, c - .02, d, .075, 2); bx_(b, b + .12, c - .02, d, .075, 2); bx_(a - .15, b + .15, d, d + .13, .085, 1); bx_(a - .17, b + .17, c - .045, c, .14, 1); bx_(a - .12, b + .12, c - .14, c - .045, .07, 1)
    for s, k in ((-1, 'F'), (1, 'B')):
        doorway(k, trimm, floor=floor); beyond(k); Y0, Y1 = sorted((s * L, s * (L - .08)))
        for a, b in ((-.73, -.6), (.6, .73)): bar((a, Y0, 0), (b, Y1, DOOR_H + .01), trimm, .005, 2)
        bar((-.77, Y0 - .01 * (s > 0), DOOR_H + .005), (.77, Y1 + .01 * (s < 0), DOOR_H + .14), trimm, .005, 0)
    # pole beams carry the loft boards
    for i, y in enumerate((-3.7, -2.45, -1.2, .05, 1.3, 2.55, 3.8)): boxuv(sheet_pipe([(-H - .02 + 8.04 * k / 10, y + .025 * math.sin(k * .8 + i), T - .105 + .012 * math.sin(k * 1.3 + i)) for k in range(11)], .108 * random.Random(i).uniform(.94, 1.06), beam, 14), 0)
    # chimney of fieldstone
    ow, oh = .56, .86
    for a, b, c, d in ((fy - bw, fy - ow, 0, T), (fy + ow, fy + bw, 0, T), (fy - ow, fy + ow, oh, T)): box((X0, a, c), (H, b, d), mortar, 0, 2, coll='lm')
    fieldstone((X0, fy + bw, 0), (0, -1, 0), (0, 0, 1), 2 * bw, T, st, [(bw - ow - .02, bw + ow + .02, -1, oh + .17), (-1, 9, 1.26, 1.44)], .205, seed=4, relief=.036); fieldstone((H, fy + bw, 0), (-1, 0, 0), (0, 0, 1), H - X0, T, st, cell=.20, seed=5, aspect=1.3, relief=.036); fieldstone((X0, fy - bw, 0), (1, 0, 0), (0, 0, 1), H - X0, T, st, cell=.20, seed=6, aspect=1.3, relief=.036)
    bar((X0 - .045, fy - ow - .20, oh - .005), (X0 + .3, fy + ow + .20, oh + .165), st[0], .02, 1); mant = bar((X0 - .25, fy - bw - .06, 1.27), (X0 + .02, fy + bw + .06, 1.43), beam, .018, 1); mant['fine'] = .10
    for s in (-1, 1): bar((X0 - .16, fy + s * .86 - .05, 1.10), (X0 + .02, fy + s * .86 + .05, 1.27), beam, .012, 0); a, b = sorted((fy + s * (ow - .03), fy + s * (ow + .02))); bar((X0 + .02, a, 0), (H, b, oh), soot, .004, 2)
    fieldstone((H - .02, fy + ow, .02), (0, -1, 0), (0, 0, 1), 2 * ow, oh, soot, cell=.2, relief=.02, seed=8); bar((H - .02, fy - ow, 0), (H + .02, fy + ow, oh + .1), soot, 0); bar((X0 + .02, fy - ow, oh - .03), (H, fy + ow, oh + .01), soot, 0)
    bar((X0 - .62, fy - 1.16, 0), (H, fy + 1.16, .05), mortar, .004, 1); fieldstone((X0 - .62, fy - 1.16, .046), (1, 0, 0), (0, 1, 0), .62, 2.32, st, cell=.36, relief=.016, seed=11, aspect=1.0)
    # fire: andirons, three logs, embers
    fz = .05
    for s in (-1, 1): y = fy + s * .27; tube([(X0 + .02, y, fz + .30), (X0 + .03, y, fz + .14), (X0 + .05, y, fz + .11), (X0 + .45, y, fz + .10), (X0 + .46, y, fz)], .011, m['iron'], 6); tube([(X0, y - .07, fz), (X0 + .03, y - .03, fz + .08), (X0 + .03, y + .03, fz + .08), (X0, y + .07, fz)], .010, m['iron'], 6); lathe([(0, 0), (.018, .004), (.026, .025), (.018, .046), (0, .05)], m['iron'], (X0 + .02, y, fz + .29), 14)
    for i, (dx, dz, r, l, tn) in enumerate(((.16, .185, .075, .80, .06), (.33, .19, .085, .86, -.05), (.24, .32, .065, .74, .14))): put(split_log(char, char, r, l, (5.6, 5.6, math.pi)[i], 40 + i), at_(X0 + dx, fy, fz + dz, rad(90) + tn) @ Matrix.Rotation(2.2 * i, 4, 'X'))
    for i in range(70):
        r = R.uniform(.012, .038); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(X0 + R.uniform(.06, .44), fy + R.gauss(0, .17), fz + R.uniform(0, .055))); o = bpy.context.object; o.scale = (1, R.uniform(.7, 1.3), R.uniform(.5, .8)); o.rotation_euler = [R.random() * 3 for _ in range(3)]; bpy.context.view_layer.update(); o.matrix_basis = o.matrix_world.copy(); o.data.materials.append(ember if R.random() < .45 else ash if R.random() < .5 else char); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o['bake'] = 'vx'; boxuv(o)
    lamp((X0 + .20, fy, .46), 3.5, (1, .42, .13), .09, 'fire', .42); lamp((X0 - .46, fy, .60), 50, (1, .45, .15), .12, 'fire', 0); solid(X0 - .35, fy - 1.18, H, fy + 1.18)
    # hearth side: wood, rockers and rag rug
    for i in range(16): lay = i // 5; put(split_log(bark, cleft, R.uniform(.05, .075), R.uniform(.44, .56), R.choice((math.pi, 2.0, 1.6, 6.0)), i), at_(H - .33 + R.uniform(-.03, .03), fy + 1.38 + (i % 5) * .125 + (.05 if lay % 2 else 0), .07 + lay * .105, R.uniform(-.09, .09)) @ Matrix.Rotation(R.random() * 6, 4, 'X'))
    solid(H - .65, fy + 1.2, H, fy + 2.05); n = 64; ov = [(2.05 + .78 * math.cos(math.tau * i / n), fy + 1.12 * math.sin(math.tau * i / n)) for i in range(n)]; uvr = [(.5 + .495 * math.cos(math.tau * i / n), .5 + .495 * math.sin(math.tau * i / n)) for i in range(n)]; obj('rug', [(*p, .011) for p in ov], [tuple(range(n))], rug, uvs=uvr); rim = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; obj('rugedge', [(*p, .011) for p in ov] + [(*p, 0) for p in ov], rim, rug, uvs=[uvr[k % n] for q in rim for k in q], coll='vx')
    scan('Rockingchair_01', (2.12, fy - .92, .011), rad(118), 1, 3800, block=True); scan('Rockingchair_01', (2.02, fy + .98, .011), rad(62), 1, 3800, block=True)
    scan('mantel_clock_01', (X0 - .12, fy + .12, 1.43), rad(-90), 1.35, 2500); scan('jug_01', (X0 - .13, fy - .78, 1.43), rad(20), .92, 1800); oil_lamp(m, X0 - .13, fy + .78, 1.43, .9, .0001, glassfont=True); room['flames'].pop(); bowl(blue, X0 - .13, fy - .42, 1.43, .075, .05, None, 28)
    framed('farmhouse', 'tamasseeHouse', 'R', fy, 2.17, oak, mount, w=1.12, off=.62 + .055, border=.05)
    # the long table: lessons at one end, sewing at the other
    tx, ty, Z = -2.25, -1.98, .76; plank_table(pine, tx, ty, 3.2, .92, turn=rad(90)); plank_bench(pine, tx - .72, ty, 2.8, rad(90) + .012); plank_bench(pine, tx + .74, ty + .06, 2.7, rad(90) - .02); solid(tx - .95, ty - 1.65, tx + .95, ty + 1.65)
    for dx, dy, tn, c in ((-.24, -1.22, 1.62, 0), (.22, -.80, -1.5, 2), (-.22, -.10, 1.5, 1), (.24, .30, -1.66, 3)): open_book(m, tx + dx, ty + dy, Z, tn, .92, 15, c)
    wood_ = oak; stone = mat('slate', color=(.030, .032, .034), rough=.55); chalked = mat('slate with sums', files=more.sums('slate sums'), size=1, rough=.6)
    for i, (dx, dy, tn) in enumerate(((.24, -1.30, -1.45), (-.22, -.62, 1.7), (.22, -.26, -1.62))):
        M = at_(tx + dx, ty + dy, Z, tn); put(slate(0, 0, 0, 0, wood_, stone), M @ Matrix.Rotation(rad(-5.7), 4, 'X'))
        if i: q = face('sums', [(-.119, -.084, .0076), (.119, -.084, .0076), (.119, .084, .0076), (-.119, .084, .0076)], chalked, 'vx'); q['fine'] = .06; put([q], M)
    for dx, dy, tn in ((.06, -1.02, 1.3), (-.02, -.36, 1.8), (.04, .22, 1.45), (-.27, .28, 1.62)): paper(m['page'], tx + dx, ty + dy, Z, turn=tn, ink=m['ink']); pencil(yellow, m['ink'], cleft, tx + dx + .05, ty + dy + .03, Z + .004, tn + .5)
    for i, (w, d, h, a) in enumerate(((.15, .22, .034, .1), (.14, .20, .026, -.12), (.125, .185, .03, .2))): shut_book(m, tx - .02, ty + .02, Z + (0, .034, .06)[i], w, d, h, a, i + 1)
    sy = ty + 1.05; more.put([more.sheet('dress goods', lambda u, t: ((lambda x, y: (min(x, .463) + .004 * math.sin(y * 20) * (x > .463), y + .012 * math.sin(x * 6), Z + .0016 + .003 * abs(math.sin(x * 9 + y * 5)) - max(0, x - .455) * 1.0))((u - .36) * .88, (t - .5) * .66 * (1 - .05 * u))), 40, 16, sprig, lambda u, t: (u * .88, t * .66))], at_(tx, sy + .06, 0, 0)); more.pattern(tissue, m['ink'], tx + .17, sy + .07, Z + .004, .10, 0); more.pattern(tissue, m['ink'], tx - .12, sy + .19, Z + .004, 1.45, 1, .85); more.scissors(m['tin'], m['iron'], tx + .02, sy - .10, Z + .007, 2.5)
    more.pincushion(red, green0 := mat('stems', color=(.09, .16, .045), rough=.7, thin=.3), m['tin'], tx - .30, sy - .16, Z); [more.spool(cleft, c, tx + dx, sy + dy, Z, l) for c, dx, dy, l in ((red, -.36, -.06, None), (m['cloths'][2], -.33, -.01, None), (linen, -.38, .02, None), (m['cloths'][1], -.24, -.09, 2.2))]; scan('wicker_basket_01', (tx - .27, sy + .37, Z), rad(8), .78, 2600); bedding(tx - .27, sy + .37, .19, .24, Z + .105, .035, q2, 1.5, .3, .02, 12, 12, 3)
    # wild flowers in a stone jar
    jx, jy = tx + .03, ty - .66; crock(salt, cob, jx, jy, Z, .062, .15); green = green0; petal = mat('petals', color=(.78, .74, .62), rough=.8, thin=.5); gold = yellow
    for i in range(15):
        a = i * 2.4; c, s = math.cos(a), math.sin(a); e = R.uniform(.05, .15); p1 = V((jx + e * c, jy + e * s, Z + .15 + R.uniform(.12, .24))); tube([(jx + .02 * c, jy + .02 * s, Z + .10), (jx + e * .45 * c, jy + e * .45 * s, Z + .15 + (p1.z - Z - .15) * .55), tuple(p1)], .0016, green, 4); Mq = Matrix.Translation(p1) @ V((c * .6, s * .6, .8)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); vs, fs, r_ = [], [], R.uniform(.016, .024)
        for j in range(11): t = math.tau * j / 11; b = len(vs); vs += [(q * math.cos(t + d), q * math.sin(t + d), h) for q, d, h in ((.003, 0, .001), (r_ * .7, -.2, .004), (r_, 0, .001), (r_ * .7, .2, .004))]; fs.append((b, b + 1, b + 2, b + 3))
        put([obj('petals', vs, fs, petal, coll='vx'), lathe([(.006, 0), (.0055, .003), (0, .005)], gold, seg=8)], Mq)
        if i % 2: put([obj('leaf', [(0, 0, 0), (.012, .02, .004), (0, .055, -.004), (-.012, .02, .004)], [(0, 1, 2, 3)], green, coll='vx')], Matrix.Translation(p1 * .5 + V((jx, jy, Z + .15)) * .5) @ Matrix.Rotation(a - 1.5, 4, 'Z') @ Matrix.Rotation(.5, 4, 'X'))
    # kitchen table: basin of apples, dough board, sewing at the far end
    kx, ky = 2.55, -2.75; plank_table(pine, kx, ky, 2.3, .85, turn=rad(90)); solid(kx - .5, ky - 1.2, kx + .5, ky + 1.2); plank_bench(pine, kx - .72, ky + .1, 1.7, rad(90) + .05); solid(kx - .9, ky - .8, kx - .5, ky + 1.0)
    bowl(white, kx + .06, ky - .78, Z, .205, .10, blue)
    for i, (x, y, z) in enumerate(((0, 0, .018), (.085, .02, .03), (-.05, .075, .03), (-.05, -.075, .03), (.04, -.085, .032), (.02, .03, .088), (-.03, -.02, .092), (-.28, .18, 0))): scan('food_apple_01', (kx + .06 + x, ky - .78 + y, Z + z), i * 1.3, .86, 300, res=512)
    bar((kx - .25, ky - .42, Z), (kx + .20, ky + .16, Z + .018), cleft, .004, 1); q2_ = lambda a: max(0, 1 - (a * 2 - 1) ** 4); put([grid('dough', lambda u, t: ((u * 2 - 1) * .13 * (1 + .06 * math.sin(t * 9)), (t * 2 - 1) * .15 * (1 + .05 * math.sin(u * 7)), .018 + .034 * (q2_(u) * q2_(t)) ** .5), 10, 10, m['page'], .5)], at_(kx - .04, ky - .15, Z, .3))
    put([lathe([(0, -.21), (.011, -.205), (.014, -.18), (.010, -.145), (.012, -.135), (.028, -.13), (.029, .13), (.012, .135), (.010, .145), (.014, .18), (.011, .205), (0, .21)], cleft, seg=20)], at_(kx + .13, ky - .12, Z + .048, rad(100)) @ Matrix.Rotation(rad(90), 4, 'Y'))
    crock(salt, cob, kx + .28, ky - .30, Z, .085, .20); mug(white, kx + .29, ky - .02, Z, turn=2, rim=blue); bowl(salt, kx + .24, ky + .22, Z, .11, .085, cob); scan('wooden_spoon', (kx + .20, ky + .24, Z + .075), .4, .9, 700)
    for i, (dx, dy, f, k) in enumerate(((.30, .44, 0, 1), (.31, .55, 0, 1), (.29, .66, 1, 1), (.30, .77, 1, 1), (.31, .88, 2, 1), (.19, .60, 0, 1), (.20, .82, 2, 1), (.18, .71, 1, .84))): more.jar(m['wick'], zinc, fills[f], kx + dx, ky + dy, Z, k, i * 1.7)
    more.kettle(blue, white, m['iron'], cleft, kx - .14, ky + .60, Z, 1.25); more.jar(m['wick'], zinc, fills[1], kx - .30, ky + .93, Z, .84); more.put(more.towel(linen, red, .34, .20, .17, .004, 3), at_(kx - .425, ky + .30, Z + .002, rad(90)))
    scan('wooden_bucket_01', (1.80, ky - 1.08, 0), .5, .62, 2600, block=True); more.put([lathe([(0, .235), (.095, .235)], mat('slate', color=(.030, .032, .034), rough=.55), seg=28)], at_(1.80, ky - 1.08, 0)); more.dipper(m['tin'], 1.80, ky - 1.04, .262, 1.1)
    lamp((3.0, 2.95, 2.35), 4.5, (.93, .96, 1), .35)   # sky light the two small windows would throw into the hutch corner
    # "a barrel of flour" stands by the kitchen table
    fx, fy_ = 3.44, -1.66; more.barrel(stave, hoop, cleft, flour, m['tin'], fx, fy_); solid(fx - .30, fy_ - .30, H, fy_ + .30); more.put(more.barrel_head(stave), Matrix.Translation((3.80, fy_ + .52, .232)) @ Matrix.Rotation(rad(-76), 4, 'Y') @ Matrix.Rotation(.5, 4, 'Z')); anchor('flour', (fx, fy_, .55), (-1, 0, 0), .55, .75, view=(2.62, -.72, 1.58), to=(fx - .02, fy_ + .06, .52), hit=(.62, .85, .62))
    # a table as in the photograph of 1921: flowered cloth, white-shaded lamp, something to read
    cx, cy = 1.36, -.74; scan('round_wooden_table_02', (cx, cy, 0), .3, 1, 1800); more.tablecloth(cali, cx, cy, .757, .405, .67, .5); more.shaded_lamp(m, oil_lamp, opal, cx + .08, cy + .10, .7585); open_book(m, cx - .16, cy - .16, .7585, .5, .86, 15, 2); shut_book(m, cx + .20, cy - .16, .7585, .125, .18, .024, .9, 0); solid(cx - .46, cy - .46, cx + .46, cy + .46)
    scan('painted_wooden_chair_02', (cx - .30, cy - .84, 0), rad(168), .74, None, block=True); scan('painted_wooden_chair_02', (cx + .80, cy - .30, 0), rad(-112), .74, None, block=True)
    # basket work by the hearth
    sx, sy_ = 1.08, 2.42; scan('wooden_stool_01', (sx, sy_, 0), .4, .92, 2600, block=True); more.basket(reed, sx, sy_, .405, turn=.8); more.coil(reed, sx + .37, sy_ + .10, 0, .14, 8)
    # hutch against the far wall
    hx, hy = 2.44, L - .40; scan('painted_wooden_cabinet_02', (hx, hy, 0), 0, .80, None, tint=(.95, .92, .80)); solid(hx - .45, hy - .35, hx + .45, L)
    for z, row in ((1.262, (('b', -.24, .085), ('c', -.06, .055), ('b', .12, .095), ('m', .27, 0))), (1.522, (('p', -.23, .10), ('p', -.02, .085), ('m', .13, 1), ('m', .24, 2.5))), (1.752, (('c', -.24, .05), ('b', -.07, .08), ('c', .10, .06), ('c', .25, .045)))):
        for k, dx, r in row:
            p = (hx + dx, hy + .15, z)
            if k == 'b': bowl(salt if dx < 0 else white, *p, r, r * .75, blue, 22); bowl(salt if dx < 0 else white, p[0], p[1], z + .018, r, r * .75, None, 28)
            elif k == 'c': crock(salt, cob, *p, r, r * 2.6)
            elif k == 'm': mug(white, *p, turn=r, rim=blue)
            else: [bowl(white, p[0] + .002 * i, p[1], z + .007 * i, r, .018, blue if i == 3 else None, 18, .6) for i in range(4)]
    [more.jar(m['wick'], zinc, fills[f], hx + dx, hy + dy, .932, 1, dx * 9) for dx, dy, f in ((-.31, -.02, 1), (-.30, .09, 0), (.31, .08, 2))]; mug(white, hx - .18, hy - .14, .932, turn=2.2, rim=blue); bowl(blue, hx + .10, hy - .06, .932, .13, .10, None); scan('wooden_spoon', (hx + .10, hy - .06, 1.0), 1.0, .9, 700); put(shut_book(m, 0, 0, 0, .15, .21, .03, 0, 3), at_(hx - .16, hy + .06, .932, .3))
    scan('spinning_wheel_01', (3.45, 3.60, 0), rad(-35), 1, 4500, block=True)
    # three of the boarders' beds, a wash stand between them, cases and a chest
    def bed(bx, by, top, size, foot, turned=None, seed=2, dent=.05):
        scan('old_bed_frame', (bx, by, 0), rad(180), .97, 4200); bar((bx - .41, by - .90, .44), (bx + .41, by + .90, .58), tick, .035, 1); bedding(bx, by - .12, .86, 1.52, .605, .24, top, size, 0, .012, 30, 34, seed=seed); bedding(bx, by + .52, .85, .34, .612, .20, muslin, .4, 0, .010, 26, 9, 6, foot=False, thick=.04); pillow(bx + dent * .3, by + .72, .60, .66, .40, .15, muslin, dent, .10, seed); solid(bx - .5, by - 1.05, bx + .5, by + 1.05)
        if foot: bedding(bx, by - .72, .80, .42, .635, .14, *foot, .04, .016, 24, 14, 8, thick=.05)
    bx, by = -3.42, 3.30; bed(bx, by, q1, 1.55, (q2, 1.5)); bed(-1.90, 3.30, q2, 1.5, None, seed=5, dent=-.08); bed(-3.46, .96, cover, .62, (q1, 1.55), seed=7)
    nx = -2.66; ny = L - .36; scan('painted_wooden_nightstand', (nx, ny, 0), 0, 1.05, None); solid(nx - .3, L - .65, nx + .28, L); bowl(white, nx + .03, ny - .03, .647, .165, .085, blue); scan('jug_01', (nx + .03, ny, .667), 2.5, .95, 1800); mug(white, nx - .185, ny - .115, .647, .036, .088, 2.6, blue)
    for t_, l_ in ((.4, .20), (2.3, .17), (4.2, .22)): more.toothbrush(bone, linen, nx - .185 - .012 * math.cos(t_), ny - .115 - .012 * math.sin(t_), .656, t_, l_)
    put([bar((-.036, -.024, 0), (.036, .024, .021), m['page'], .006)], at_(nx + .20, ny - .13, .648, .4)); mz = 1.48; moulding('B', nx - .135, nx + .135, mz - .18, mz + .18, [(0, 0), (0, .014), (.006, .019), (.022, .020), (.030, .012), (.032, 0)], oak, off=.052, outside=True); q = face('mirror', [(nx - .136, L - .062, mz - .181), (nx + .136, L - .062, mz - .181), (nx + .136, L - .062, mz + .181), (nx - .136, L - .062, mz + .181)], mat('mirror', color=(.80, .82, .80), rough=.05, metal=1), 'vx'); q.data.flip_normals() if q.data.polygons[0].normal.y > 0 else None
    for s_ in (-1, 1): put([lathe([(0, 0), (.011, 0), (.009, .03), (.014, .06), (0, .064)], oak, seg=12)], Matrix.Translation((nx + s_ * .25, L - .045, 1.13)) @ Matrix.Rotation(rad(90), 4, 'X'))
    put([lathe([(0, -.27), (.0075, -.27), (.0075, .27), (0, .27)], oak, seg=10)], Matrix.Translation((nx, L - .090, 1.13)) @ Matrix.Rotation(rad(90), 4, 'Y')); more.put(more.towel(linen, red, .38, .34, .24, .009, 5), Matrix.Translation((nx, L - .090, 1.13)) @ Matrix.Rotation(rad(180), 4, 'Z'))
    tan = m['cloths'][3]; dark = mat('dark leather', 'brown_leather', .3, (.20, .155, .12), .95); more.put(more.case(tan, dark, m['brass']), at_(-2.80, .30, 0, rad(97))); solid(-2.95, .0, -2.66, .60); scan('wooden_crate_01', (-1.92, 1.97, 0), .03, .92, 3000); solid(-2.32, 1.76, -1.52, 2.25); more.put(more.case(dark, dark, m['tin'], .50, .32, .15, False), at_(-1.96, 1.98, .477, .10) @ Matrix.Rotation(rad(90), 4, 'X')); shut_book(m, -3.20, 1.30, .632, .12, .18, .03, .5, 0)
    anchor('cot', (-2.66, 3.20, .62), (.6, -.8, 0), 1.0, .9, view=(-.95, .62, 1.62), to=(-2.70, 2.90, .52), hit=(2.4, 1.1, 2.1)); anchor('lessons', (tx, ty, .80), (1, 0, 0), .9, .6, view=(-.62, -.42, 1.62), to=(tx + .05, ty + .10, .74), hit=(1.0, .34, 3.2))
    framed('clemson', 'tamasseeClemson', 'B', -1.47, 1.80, oak, mount, w=1.04, off=.066, border=.05); framed('cora', 'cora', 'F', -2.35, 1.80, oak, mount, h=.78, off=.066, border=.05); framed('mountains', 'tamasseeRidge', 'L', 3.32, 1.94, oak, mount, w=1.06, off=.066, border=.05); framed('porch', 'tamasseePorch', 'R', -1.12, 1.82, oak, mount, w=1.06, off=.066, border=.05); framed('health', 'tamasseeHygiene', 'F', -1.36, 1.80, oak, mount, w=.78, off=.066, border=.05); framed('anderson', 'tamasseeAnderson', 'B', 1.38, 1.80, oak, mount, w=.88, off=.066, border=.05); framed('canning', 'tamasseeCanning', 'F', -3.36, 1.80, oak, mount, w=.84, off=.066, border=.05)
    # aprons and sun hats by the door
    Y = -L + .06; at = lambda i: 1.0 + 2.45 * (i + .5) / 6; rail = pegs(m, pine, 'F', 1.0, 3.45, 1.78, 6); put(rail, Matrix.Translation((0, .06, 0))); room['len'] -= .12
    try: more.apron('F', at(0) - .02, 1.77, linen, 3); more.dress('F', at(2) + .02, 1.775, sprig, linen, cleft, m['tin'], 8); more.apron('F', at(5), 1.77, ging, 5, .25, .86)
    finally: room['len'] += .12
    for i, s in ((1, 1), (3, 5), (4, 3)): hat(straw, (felt, m['cloths'][0], blue)[s % 3], (at(i), Y + .075, 1.73), rad(90), rad(78), seed=s, brim=.10)
    for y in wy:
        for s in (-1, 1): cloth('L', y + s * .47, .30, z0 - .02, z1 + .10, ging, 3, .024, .135, .8)
        tube([(-H + .135, y - .70, z1 + .11), (-H + .135, y + .70, z1 + .11)], .008, m['iron'], 6)
    room['stand'] = {'p': [.2, 3.55], 'yaw': 0}
    thrift(sweep=.45, box=.5, log=.45, stone=.3, pipe=.42, turned=.4, casting=.4, old_bed_frame=.4, painted_wooden_cabinet_02=.4, Rockingchair_01=.4, painted_wooden_nightstand=.4, stave=.24, rope=.3, crumb=.5, sheet=.2, vintage_suitcase=.4, wooden_crate_01=.4, wooden_stool_01=.4, wooden_bucket_01=.4, round_wooden_table_02=.5, painted_wooden_chair_02=.4)
    finish({'enter': ((.25, -4.15, 1.62), (.05, 1.5, 1.2), 76), 'fire': ((.35, -.35, 1.5), (3.6, 1.35, 1.0), 62), 'table': ((-.55, 1.15, 1.6), (-2.6, -1.8, .75), 62), 'cot': ((-1.02, .70, 1.62), (-2.72, 2.95, .66), 62), 'kitchen': ((.9, -.9, 1.55), (2.9, -3.1, .8), 62), 'back': ((.4, 2.6, 1.6), (.1, -4.5, 1.2), 74),
        'flour': ((2.62, -.72, 1.58), (3.42, -1.60, .52), 58), 'scoop': ((3.02, -1.12, 1.18), (3.43, -1.65, .62), 50), 'hutch': ((.9, 1.3, 1.6), (2.7, 4.3, 1.1), 62), 'middle': ((.3, .5, 1.6), (1.7, -1.1, .85), 62), 'sewing': ((-1.55, -.25, 1.35), (-2.3, -.95, .76), 58), 'pegs': ((1.6, -2.9, 1.5), (2.0, -4.5, 1.35), 66), 'jars': ((2.0, -1.45, 1.25), (2.75, -2.15, .82), 58), 'wash': ((-2.55, 2.85, 1.45), (-2.66, 4.4, .95), 62), 'basket': ((.75, 1.75, 1.1), (1.15, 2.45, .42), 60), 'log': ((-3.0, -.1, 1.45), (-4, .55, 1.4), 58)})
if __name__ == '__main__': build()
