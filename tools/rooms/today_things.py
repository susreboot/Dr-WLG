"""Things that students and teachers leave about in today.py: caps, boots, folded uniforms, binders, calculators, the trades bench."""
import math, random
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V, Matrix
import kit, school
from kit import obj, boxuv, box, lathe, move, sweep, MATS, INTO
from school import printed, wrap, font, save, normal, noise, pack
tau, pi = math.tau, math.pi
def tube(*a, **k): return kit.tube(*a, **k)
def fine(o, f): [q.__setitem__('fine', f) for q in (o if isinstance(o, list) else [o])]; return o
def sp(a, q): return math.copysign(abs(a) ** q, a)
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# ---------- surfaces ----------
def camo(S=512):
    """Digital camouflage in three greys, made of small squares; its own pattern, 40 cm to a repeat."""
    n = 128; a, b = noise(n, 1.25, 41, 2, 26), noise(n, 1.15, 57, 3, 30); q = np.zeros((n, n, 3)); q[:] = (.60, .61, .55); q[a > .45] = (.44, .47, .43); q[b > .85] = (.72, .70, .62); q[(a < -1.25)] = (.36, .39, .37)
    t = q.repeat(S // n, 0).repeat(S // n, 1); y, x = np.mgrid[0:S, 0:S]; w = ((x // 2 + y // 2) % 2) * .035; t = t * (1 - w[..., None]) + .012 * noise(S, .3, 8)[..., None]; h = w * .004 + noise(S, .9, 9, 4, 60) * .00025; return {'d': save('today_camo_d', t), 'n': save('today_camo_n', normal(h, .4 / S, .8))}
def butcher(S=1024):
    """A workbench top of glued strips: knife cuts, glue, a few paint drips and pencil marks."""
    y, x = np.mgrid[0:S, 0:S]; g = np.random.default_rng(5); st = S // 16; k = x // st; tone = g.random(16)[k]; off = (g.random(16) * S).astype(int)[k]; grain = noise(S, .9, 12, 3, 300); grain = np.asarray(Image.fromarray(grain[: S // 14].astype(np.float32)).resize((S, S), Image.BICUBIC)); grain = np.take_along_axis(grain, (y + off) % S, 0); base = np.array([.66, .50, .33]); t = base * (.88 + .22 * tone[..., None]) * (1 + .055 * grain[..., None]); e = np.minimum(x % st, st - x % st) < 1; t[e] *= .72
    im = Image.new('L', (S, S)); d = ImageDraw.Draw(im); r = random.Random(4)
    for _ in range(90): a, b, l, an = r.random() * S, r.random() * S, r.uniform(10, 150), r.gauss(0, .5) + (pi / 2 if r.random() < .3 else 0); d.line((a, b, a + l * math.cos(an), b + l * math.sin(an)), fill=r.randint(60, 200), width=1)
    cut = np.asarray(im) / 255; t *= (1 - .45 * cut)[..., None]; stain = np.clip(noise(S, 1.5, 31, 1, 30) - .8, 0, 1.5); t *= (1 - .16 * stain)[..., None]; im = Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for c in ((214, 210, 200), (46, 92, 74), (206, 160, 60), (150, 50, 36)):
        for _ in range(7):
            a, b, q = r.random() * S, r.random() * S, r.uniform(1.5, 6); d.ellipse((a - q, b - q * .8, a + q, b + q), fill=c)
    im.save(f'{school.ART}/today_bench.png'); return {'d': f'{school.ART}/today_bench.png', 'n': save('today_bench_n', normal(-cut * .0006 - e * .0004 + grain * .00006, 1.0 / S)), 'r': save('today_bench_r', pack(np.clip(.60 + .1 * cut - .08 * stain, 0, 1)))}

# ---------- head gear ----------
def hardhat(shell, inner, web):
    """Cap-style safety helmet: domed crown with three ribs, gutter, short peak, and the harness inside."""
    N, M = 44, 13; v, f = [], []; A, B_ = .140, .113
    def rim(a): return .010 + .046 * max(0, math.cos(a)) ** 2.2
    for j in range(M + 1):
        t = j / M * pi / 2; c, s = math.cos(t), math.sin(t)
        for i in range(N):
            a = i / N * tau; r = c ** .62; x, y = A * r * math.cos(a), B_ * r * math.sin(a); fade = max(0, min(1, s * 3)) * min(1, (x + .155) / .06); rib = .0065 * math.exp(-(y / .012) ** 2) * fade + .004 * (math.exp(-((abs(y) - .043) / .008) ** 2)) * fade * (s > .3); v.append((x, y, .020 + .128 * s ** .9 + rib))
    for j in range(M):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    k = len(v)
    for e, z in ((0, .020), (.55, .015), (1, .013), (1, .009), (0, .013)):   # brim, turned under
        for i in range(N): a = i / N * tau; q = rim(a) * e; dip = -.013 * e * max(0, math.cos(a)) ** 2; v.append(((A + q) * math.cos(a), (B_ + q * .75) * math.sin(a), z + dip))
    for j in range(4):
        for i in range(N): f.append((k + j * N + (i + 1) % N, k + j * N + i, k + (j + 1) * N + i, k + (j + 1) * N + (i + 1) % N))
    o = obj('hat', v, f, shell, True, coll='vx'); boxuv(o); o.data.set_sharp_from_angle(angle=math.radians(50)); fine(o, .08)
    band = [(.118 * math.cos(i / 20 * tau), .094 * math.sin(i / 20 * tau), .012) for i in range(20)]; h = sweep(band, [(0, 0), (.003, 0), (.003, .026), (0, .026)], inner, closed=True, side=-1); knob = move(lathe([(0, 0), (.017, 0), (.017, .012), (.013, .016), (0, .016)], inner, seg=16), (0, 0, 0)); knob.matrix_basis = Matrix.Translation((-.121, 0, .022)) @ Matrix.Rotation(-pi / 2, 4, 'Y') @ knob.matrix_basis
    return [o, h, knob]
def patrol_cap(cloth):
    """Soft field cap: flat oval crown with a seam, straight sides that sag a little, stitched peak."""
    N = 40; g = random.Random(3); v, f = [], []; ring = [(1.0, .0), (1.012, .010), (1.0, .028), (1.02, .050), (1.035, .072), (1.03, .083), (.98, .088), (.72, .0865), (.35, .082), (0, .080)]
    for e, z in ring:
        for i in range(N): a = i / N * tau; w = .0025 * math.sin(3 * a + z * 90) + .0018 * math.sin(7 * a + 1 + z * 40); v.append(((.098 * e + w) * math.cos(a), (.080 * e + w) * math.sin(a), z + (.004 * math.sin(2 * a + 1) if z > .04 else 0)))
    for j in range(len(ring) - 1):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    c = obj('cap', v, f, cloth, True, coll='vx'); boxuv(c); fine(c, .06); v, f = [], []; m = 18; o = [c]
    for t in (0, .0035):
        for j in range(5):
            for i in range(m + 1): a = (i / m - .5) * 2.25; q = j / 4; out = .066 * q * math.cos(a * .72) ** .6; v.append(((.097 + out) * math.cos(a), (.079 + out * .6) * math.sin(a), .006 - .020 * q - .016 * (a * a) * q * .5 + t))
    n = m + 1
    for j in range(4):
        for i in range(m): p = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i); f.append(p); f.append(tuple(x + 5 * n for x in p[::-1]))
    for i in range(m): f.append((4 * n + i, 4 * n + i + 1, 9 * n + i + 1, 9 * n + i))
    b = obj('peak', v, f, cloth, True, coll='vx'); boxuv(b); fine(b, .06); o.append(b); return o
def beret(cloth, band):
    """A wool beret laid down flat after the parade, pulled to one side."""
    N = 44; v, f = [], []; ring = [(.082, 0, 0), (.084, .016, 0), (.098, .024, .006), (.116, .031, .013), (.121, .038, .017), (.112, .046, .018), (.080, .051, .017), (.040, .053, .014), (0, .053, .012)]
    for r, z, s in ring:
        for i in range(N): a = i / N * tau; w = 1 + .025 * math.sin(3 * a + .8) + .015 * math.sin(5 * a + z * 80); v.append((r * w * math.cos(a) + s, r * w * .92 * math.sin(a), z * (1 + .22 * math.sin(a + .6) * (r > .09)) + .003 * math.sin(4 * a) * (z > .04)))
    for j in range(len(ring) - 1):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    o = obj('beret', v, f, cloth, True, coll='vx'); boxuv(o); fine(o, .06); b = sweep([(.084 * math.cos(i / 28 * tau), .078 * math.sin(i / 28 * tau), 0) for i in range(28)], [(0, 0), (.0022, .002), (.0022, .013), (0, .015)], band, closed=True, side=-1); return [o, b]
def folded(cloth, w=.30, d=.24, n=3, h=.013, seed=1):
    """A folded garment: n doubled layers, soft fold at the front, layers not quite in line."""
    g = random.Random(seed); o = []; z = 0
    for k in range(n):
        nx, prof = 14, 9; hh = h * g.uniform(.85, 1.2); dx, dy, ww, dd = g.gauss(0, .003), g.gauss(0, .004), w * g.uniform(.97, 1.0), d * g.uniform(.96, 1.0); v, f = [], []; ph = g.random() * 6; m = 2 * prof
        for i in range(nx + 1):
            u = i / nx * 2 - 1; e = 1 - .45 * abs(u) ** 10
            for j in range(m):
                a = j / m * tau; y, zz = sp(math.cos(a), .22), sp(math.sin(a), .75); sag = .0022 * math.sin(u * 5 + ph) + .0015 * math.sin(u * 11 + y * 4 + ph); v.append((dx + u * ww / 2, dy + y * dd / 2 * (1 - .012 * abs(u) ** 8), z + hh / 2 + zz * hh / 2 * e + (sag if zz > 0 else sag * .4)))
        for i in range(nx):
            for j in range(m): f.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
        f += [tuple(range(m))[::-1], tuple(nx * m + j for j in range(m))]; q = obj('folded', v, f, cloth, True, coll='vx'); q.data.set_sharp_from_angle(angle=math.radians(70)); boxuv(q); q['fine'] = .06; o.append(q); z += hh * .93
    return o, z
def boot(hide, rub, lace, foot=1):
    """An eight-inch lace-up boot, toe towards +y, standing on its sole. foot: 1 right, -1 left."""
    N = 28; v, f = [], []
    #        z     heel   toe   width of the ball   roundness
    R_ = [(.026, -.066, .222, .050), (.040, -.069, .224, .052), (.054, -.069, .219, .051), (.068, -.067, .200, .048), (.082, -.065, .166, .045), (.096, -.064, .130, .042), (.112, -.060, .100, .038), (.135, -.058, .084, .037), (.165, -.061, .078, .039), (.198, -.068, .080, .043), (.215, -.073, .083, .045), (.217, -.069, .079, .042), (.200, -.064, .073, .038), (.150, -.055, .068, .032)]
    for z, y0, y1, w in R_:
        cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
        for i in range(N):
            a = i / N * tau; s, c = math.sin(a), math.cos(a); y = cy + ry * sp(s, .86); t = (y - y0) / (y1 - y0); ww = w * (.80 + .24 * math.sin(pi * min(1, t * .95 + .05)) ** 1.0 + .05 * t) if z < .09 else w; bend = foot * .008 * max(0, (y - .05) / .17) ** 2; cr = .0022 * math.sin(z * 260 + y * 40) * (.085 < z < .15); v.append((ww * sp(c, .80) + bend + cr * abs(c), y + cr, z + .010 * max(0, t - .72) * (z < .09)))
    m = len(R_)
    for j in range(m - 1):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    f.append(tuple((m - 1) * N + i for i in range(N))); u = obj('boot', v, f, hide, True, coll='vx'); boxuv(u); u.data.set_sharp_from_angle(angle=math.radians(60)); fine(u, .05); o = [u]
    def outline(e):
        p = []
        for i in range(30): a = i / 30 * tau; s, c = math.sin(a), math.cos(a); y = .078 + (.150 + e) * sp(s, .86); t = (y + .072) / .30; p.append(((.050 * (.80 + .24 * math.sin(pi * min(1, max(0, t * .95 + .05))) + .05 * t) + e) * sp(c, .8) + foot * .008 * max(0, (y - .05) / .17) ** 2, y))
        return p
    v, f = [], []; L = [(outline(-.004), .004), (outline(.002), .007), (outline(.003), .024), (outline(-.001), .029), (outline(-.006), .0295)]
    for p, z in L: v += [(x, y, z + .012 * max(0, (y - .15) / .08) ** 2) for x, y in p]
    for j in range(4):
        for i in range(30): f.append((j * 30 + i, j * 30 + (i + 1) % 30, (j + 1) * 30 + (i + 1) % 30, (j + 1) * 30 + i))
    f.append(tuple(range(30))[::-1]); s = obj('sole', v, f, rub, True, coll='vx'); boxuv(s); s.data.set_sharp_from_angle(angle=math.radians(40)); o.append(s); o.append(box((-.036, -.070, 0), (.036, .008, .010), rub, .003, 1))
    M_ = [(z, y1) for z, y0, y1, w in R_ if z < .21][2:10]
    def front(z):
        for (a, p), (b, q) in zip(M_, M_[1:]):
            if a <= z <= b: return p + (q - p) * (z - a) / (b - a)
        return M_[-1][1]
    zs = [.084, .096, .110, .126, .143, .160, .177, .194]
    for s_ in (-1, 1):   # eyestays: a second layer of hide on both sides of the tongue
        v, f = [], []
        for z in zs + [.206]:
            for k, d_ in ((.013, .0035), (.030, -.004)): v.append((s_ * k, front(z) + d_ - .001, z + .003))
        for i in range(len(zs)): q = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2); f.append(q if s_ > 0 else q[::-1])
        e = obj('stay', v, f, hide, True, coll='vx'); m = e.modifiers.new('s', 'SOLIDIFY'); m.thickness = .003; m.offset = 0; kit.apply(e); e['bake'] = 'vx'; boxuv(e); fine(e, .05); o.append(e)
    for i, z in enumerate(zs):
        y, z2 = front(z) + .0052, zs[min(i + 1, 7)]; y2 = front(z2) + .0052
        for s_ in (-1, 1): o.append(tube([(s_ * .019, y - .002, z), (0, (y + y2) / 2 + .003, (z + z2) / 2), (-s_ * .019, y2 - .002, z2 + (0 if i < 7 else .001))], .0017, lace, 5, k=2)); r = lathe([(.0018, 0), (.0034, 0), (.0030, .0012), (.0018, .0012)], rub, seg=8); r.matrix_basis = Matrix.Translation((s_ * .021, y - .003, z)) @ Matrix.Rotation(-pi / 2, 4, 'X'); o.append(r)
    y = front(.194) + .008
    o += [tube([(0, y, .195), (s_ * .020, y + .010, .197), (s_ * .034, y + .010, .176), (s_ * .016, y + .008, .186), (0, y, .195)], .0016, lace, 5, k=4) for s_ in (-1, 1)] + [tube([(s_ * .004, y, .194), (s_ * .012, y + .012, .165), (s_ * .016, y + .012, .135)], .0015, lace, 5, k=3) for s_ in (-1, 1)] + [tube([(-.018, -.074, .200), (-.012, -.082, .214), (.012, -.082, .214), (.018, -.074, .200)], .0028, lace, 5, k=3)]
    o.append(tube([(.044 * math.cos(a) * 1.02, .006 + .079 * math.sin(a) * 1.0, .2165) for a in [i / 16 * tau for i in range(16)]], .0042, lace, 7, closed=True, k=2)); return o
def vest(sheet, key, trim, seed=2, w=.29, h=.64):
    """A safety vest on its hook: two front halves over the back, hung from the neck. Front towards -y, hook at the origin."""
    o = []; g = random.Random(seed)
    def outer(t): return w * (.40 + 1.6 * t if t < .10 else (.56 + (.11 * (1 - math.sin(min(1, (t - .10) / .30) * pi))) if t < .40 else .72 + .16 * min(1, (t - .40) / .25))) * (.88 + .1 * t)
    def sheet_(side, back):
        nx, ny = 9, 26; v, f, uv = [], [], []; ph = g.random() * 6
        for j in range(ny + 1):
            t = j / ny
            for i in range(nx + 1):
                u = i / nx; x1 = outer(t); x0 = (.055 * max(0, 1 - t / .34) ** .8 + .012 if not back else 0); x = x0 + (x1 - x0) * u; fold = (.012 * math.sin(x * 46 + ph + t * 2) + .006 * math.sin(x * 88 + ph * 2)) * min(1, t * 2.2); y = (-.050 - .020 * math.sin(pi * min(1, t * 1.1)) * (1 - u ** 2)) + fold if not back else -.012 + fold * .4; y += .030 * u ** 3 * (not back); v.append((side * x, y, -.045 - .055 * u * (1 - .9 * t) - t * h + .008 * math.sin(x * 14 + ph) * t)); uv.append((u if side > 0 else 1 - u, 1 - t))
        for j in range(ny):
            for i in range(nx): q = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]; f.append(q[::-1] if side > 0 else q)
        return obj('vest', v, f, sheet.mat, True, [sheet.uv(key, *uv[k]) for q in f for k in q], 'vx')
    for s in (-1, 1): o += [sheet_(s, False), sheet_(s, True)]
    fine(o, .05); o.append(tube([(-.016, -.012, -.050), (-.012, -.020, -.004), (.012, -.020, -.004), (.016, -.012, -.050)], .0025, trim, 5, k=3)); return o
def glasses(lens, frame):
    """Wrap-round safety glasses, folded open, on their lenses."""
    o = []; v, f = [], []; n = 16
    for z0, k in ((0, 1.0), (.042, 1.02)):
        for i in range(n + 1): a = (i / n - .5) * 2.1; v.append((.070 * math.sin(a) * k, -.052 * math.cos(a) * k + .052, z0 + (.010 * math.exp(-(a / .16) ** 2) if z0 == 0 else -.003 * abs(a) ** 2)))
    for i in range(n): f.append((i, i + 1, n + 2 + i, n + 1 + i))
    g = obj('lens', v, f, lens, True, coll='glass'); boxuv(g); o.append(g); o.append(tube([(.071 * math.sin(a), -.053 * math.cos(a) + .052, .042 - .003 * a * a) for a in [(i / 10 - .5) * 2.15 for i in range(11)]], .0024, frame, 6, k=2))
    return o + [tube([(s * .063, .026, .036), (s * .070, .075, .038), (s * .066, .125, .030), (s * .060, .150, .012)], .0026, frame, 6, k=3) for s in (-1, 1)]
def headphones(shell, pad, metal):
    """Classroom headphones hanging by the band: origin at the top of the band."""
    o = [tube([(-.076, 0, -.100), (-.080, 0, -.060), (-.058, 0, -.018), (0, 0, 0), (.058, 0, -.018), (.080, 0, -.060), (.076, 0, -.100)], .0065, shell, 8, k=4), tube([(-.050, 0, -.024), (0, 0, -.008), (.050, 0, -.024)], .010, pad, 8, k=4)]
    for s in (-1, 1):
        cup = lathe([(0, 0), (.026, 0), (.037, .006), (.040, .016), (.040, .022)], shell, seg=22); cush = lathe([(.040, .020), (.042, .027), (.039, .036), (.030, .038), (.024, .030), (0, .028)], pad, seg=22)
        for q in (cup, cush): q.matrix_basis = Matrix.Translation((s * .094, 0, -.118)) @ Matrix.Rotation(-s * pi / 2, 4, 'Y') @ q.matrix_basis; o.append(q)
    return o + [tube([(-.094, 0, -.158), (-.096, .006, -.23), (-.080, .012, -.33), (-.05, .010, -.36), (-.03, .006, -.30)], .0018, pad, 5, k=4)]

# ---------- paper, plastic, office ----------
def binder(cover, page, ring, thick=.045, label=None, sheet=None):
    """A closed ring binder lying down, spine towards -x, front cover up."""
    t = thick; o = [box((0, 0, 0), (.262, .292, .003), cover, .0008, 1), box((.002, 0, t - .003), (.262, .292, t), cover, .0008, 1), box((-.003, 0, 0), (0, .292, t), cover, .0008, 1), box((.030, .008, .004), (.246, .287, t - .009), page, 0)]
    o += [lathe([(.009, 0), (.009, .0012), (.005, .0012), (.005, 0)], ring, seg=14)]; o[-1].matrix_basis = Matrix.Translation((-.003, .052, t / 2)) @ Matrix.Rotation(-pi / 2, 4, 'Y')
    if label: o.append(printed(sheet, label, (.135, .146, t + .0006), (0, 0, 1), .190, .246))
    return o
def open_binder(cover, page, ring, sheet, left, right):
    """A ring binder lying open, sheets on both sides of three steel rings."""
    o = [box((-.275, -.146, 0), (-.022, .146, .003), cover, .0008, 1), box((.022, -.146, 0), (.275, .146, .003), cover, .0008, 1), box((-.022, -.146, 0), (.022, .146, .0025), cover, 0), box((-.012, -.130, .0025), (.012, .130, .006), ring, .001, 1)]
    for s, h, key in ((-1, .008, left), (1, .017, right)): a, b = sorted((s * .020, s * .236)); o += [box((a, -.139, .003), (b, .139, .003 + h), page, .0008, 1), printed(sheet, key, (s * .128, 0, .0042 + h), (0, 0, 1), .214, .277, 0, .0016, .001, 4)]
    return o + [tube([(-.024, y, .010), (-.020, y, .030), (0, y, .040), (.022, y, .034), (.026, y, .018)], .0016, ring, 6, k=3) for y in (-.108, 0, .108)]
def workbook(sheet, front, page, back, w=.212, h=.275, t=.011, curl=.010):
    """A paperback practice book, its cover starting to curl."""
    return [box((-w / 2, -h / 2, 0), (w / 2, h / 2, t * .92), page, .0006, 1), box((-w / 2 - .0008, -h / 2, 0), (-w / 2 + .002, h / 2, t), back, .0006, 1), printed(sheet, front, (0, 0, t + .0004), (0, 0, 1), w + .001, h + .001, 0, .001, curl, 6)]
def open_book(sheet, left, right, page, cover, w=.205, h=.272):
    """An open workbook: two leaves arch out of the gutter."""
    o = [box((-w - .003, -h / 2 - .002, 0), (w + .003, h / 2 + .002, .0012), cover, 0)]
    for s, key in ((-1, left), (1, right)):
        nx = 9; prof = [(i / nx, .011 * math.exp(-((i / nx - .16) / .17) ** 2) + .0075 * (1 - (i / nx) ** 3) * min(1, i / nx * 9) + .002) for i in range(nx + 1)]; v, f, uv = [], [], []
        for y in (-h / 2, h / 2): v += [(s * u * w, y, z) for u, z in prof]
        v += [(s * u * w, y, .001) for y in (-h / 2, h / 2) for u, z in prof]; n = nx + 1
        for i in range(nx):
            q = (i, i + 1, n + i + 1, n + i); f.append(q if s > 0 else q[::-1])
        for q in f: uv += [sheet.uv(key, (lambda u: u if s > 0 else 1 - u)(prof[k % n][0]), k // n) for k in q]
        o.append(obj('leaf', v[:2 * n], f, sheet.mat, True, uv, 'vx')); f2 = []
        for a, b in ((0, 2 * n), (n, 3 * n)): f2 += [((a + i, b + i, b + i + 1, a + i + 1) if (a == 0) == (s > 0) else (a + i + 1, b + i + 1, b + i, a + i)) for i in range(nx)]
        q = (nx, 2 * n + nx, 3 * n + nx, n + nx); f2.append(q if s > 0 else q[::-1]); e = obj('edge', v, f2, page, False, coll='vx'); boxuv(e); o.append(e)
    return fine(o, .08) and o
def calculator(body, key, sheet, face, lcd=None):
    """School scientific calculator: keys stand up from a printed face."""
    o = [box((-.040, -.092, 0), (.040, .092, .014), body, .005, 2), printed(sheet, face, (0, 0, .01425), (0, 0, 1), .072, .172)]
    for r in range(8):
        for c in range(5): x, y = -.0272 + c * .0136, .022 - r * .0132; o.append(box((x - .0046, y - .0034, .0135), (x + .0046, y + .0034, .0172), key if r > 3 or c else body, .001, 1))
    return fine(o, 1) and o
def sanitizer(body, label, pump, sheet, key):
    o = [lathe([(0, 0), (.036, 0), (.039, .004), (.039, .118), (.034, .134), (.015, .146), (.015, .152), (0, .152)], body, seg=28), lathe([(.018, .150), (.018, .170), (.007, .172), (.007, .192), (.013, .194), (.013, .200), (0, .201)], pump, seg=18), tube([(0, 0, .196), (.020, 0, .197), (.036, 0, .192)], .0045, pump, 8, k=3)]
    v, f, uv = [], [], []; n = 12
    for i in range(n + 1): a = -pi / 2 + (i / n - .5) * 2.3; v += [(.0394 * math.cos(a), .0394 * math.sin(a), z) for z in (.020, .108)]
    for i in range(n): q = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1); f.append(q); uv += [sheet.uv(key, (k // 2) / n, k % 2) for k in q]
    return o + [obj('label', v, f, sheet.mat, True, uv, 'vx')]
def tissues(sheet, key, page):
    """A box of tissues, one pulled up."""
    o = [box((-.115, -.058, 0), (.115, .058, .078), page, .0015, 1)] + [printed(sheet, key, c, n, w, h) for c, n, w, h in (((0, -.0585, .039), (0, -1, 0), .229, .077), ((0, .0585, .039), (0, 1, 0), .229, .077), ((.1155, 0, .039), (1, 0, 0), .115, .077), ((-.1155, 0, .039), (-1, 0, 0), .115, .077), ((0, 0, .0785), (0, 0, 1), .229, .115))]
    v, f = [], []; n = 18
    for j in range(7):
        t = j / 6
        for i in range(n + 1): u = i / n * 2 - 1; r = .030 + .042 * t; v.append((u * r, .010 * math.sin(u * 7 + t * 2) * (.3 + t) + .012 * t * math.sin(u * 3), .078 + .072 * t * (1 - .45 * u * u) + .008 * math.sin(u * 11) * t))
    for j in range(6):
        for i in range(n): f.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    t = obj('tissue', v, f, page, True, coll='vx'); boxuv(t); return o + [fine(t, .05)]
def printer(shell, dark, page, glow):
    """Office laser printer with a sheet in its tray. Front towards -y, 40 cm wide."""
    o = [box((-.20, -.19, .012), (.20, .19, .155), shell, .010, 2), box((-.20, -.19, .160), (.20, .19, .262), shell, .014, 2), box((-.196, -.186, .150), (.196, .186, .168), dark, 0), box((-.165, -.1915, .030), (.165, -.189, .120), shell, .003, 1), box((-.05, -.1935, .094), (.05, -.191, .112), dark, .002, 1)]
    o += [box((-.145, -.150, .2615), (.145, .150, .2630), dark, 0), box((-.150, .050, .262), (.150, .185, .282), shell, .006, 1), box((-.106, -.165, .2635), (.106, .052, .2665), page, .0005, 1), box((.085, -.196, .185), (.185, -.189, .245), dark, .003, 1), box((.095, -.1972, .215), (.150, -.1958, .238), glow, 0)] + [box((.158, -.198, .200 + k * .016), (.172, -.195, .209 + k * .016), shell, .001, 1) for k in range(3)]
    return o + [box((s * .16 - .015, y - .015, 0), (s * .16 + .015, y + .015, .014), dark, .002, 1) for s in (-1, 1) for y in (-.15, .15)]
def file_cabinet(paint, chrome, dark, sheet, key, w=.38, d=.56, h=.72, n=2):
    """Two-drawer steel filing cabinet, front towards -y."""
    o = [box((-w / 2, -d / 2 + .018, .02), (w / 2, d / 2, h), paint, .003, 1), box((-w / 2 + .02, -d / 2 + .03, 0), (w / 2 - .02, d / 2 - .01, .02), dark, 0)]
    for i in range(n):
        z0, z1 = .035 + i * (h - .05) / n, .025 + (i + 1) * (h - .05) / n; zc = (z0 + z1) / 2; o += [box((-w / 2 + .006, -d / 2, z0), (w / 2 - .006, -d / 2 + .02, z1), paint, .004, 2), box((-.050, -d / 2 - .001, zc + .020), (.050, -d / 2 + .002, zc + .062), chrome, .001, 1), printed(sheet, key, (0, -d / 2 - .0016, zc + .041), (0, -1, 0), .084, .030), tube([(-.055, -d / 2, zc - .030), (-.050, -d / 2 - .026, zc - .030), (.050, -d / 2 - .026, zc - .030), (.055, -d / 2, zc - .030)], .0050, chrome, 7, k=3)]
    o.append(lathe([(0, 0), (.009, 0), (.009, .004), (.006, .006), (0, .006)], chrome, seg=14)); o[-1].matrix_basis = Matrix.Translation((w / 2 - .035, -d / 2, h - .045)) @ Matrix.Rotation(pi / 2, 4, 'X'); return o
def display(dark, chrome, sheet, key, w=1.24, h=.70, z=1.42):
    """Interactive panel on a wheeled stand, screen towards -y."""
    b = .018; o = [box((-w / 2 - b, -.032, z - h / 2 - b - .012), (w / 2 + b, .032, z + h / 2 + b), dark, .008, 2), printed(sheet, key, (0, -.0328, z), (0, -1, 0), w, h), box((-w / 2 + .1, .03, z - h / 2 + .1), (w / 2 - .1, .058, z + h / 2 - .1), dark, .012, 1), box((-.34, -.050, z - h / 2 - .058), (.34, -.014, z - h / 2 - .046), dark, .003, 1)]
    o += [tube([(-.10 + i * .13, -.046, z - h / 2 - .040), (-.01 + i * .13, -.044, z - h / 2 - .040)], .0055, dark if i else chrome, 8) for i in range(2)]
    for s in (-1, 1): o += [box((s * .22 - .02, .060, .10), (s * .22 + .02, .100, z + .16), dark, .004, 1), box((s * .36 - .022, -.27, .080), (s * .36 + .022, .33, .118), dark, .005, 1)]
    o += [box((-.36, .062, .085), (.36, .098, .115), dark, .003, 1), box((-.24, -.10, .78), (.24, .10, .794), dark, .004, 1)]
    for s in (-1, 1):
        for y in (-.23, .29):
            q = lathe([(0, -.012), (.030, -.012), (.034, -.008), (.034, .008), (.030, .012), (0, .012)], dark, seg=18); q.matrix_basis = Matrix.Translation((s * .36, y, .034)) @ Matrix.Rotation(pi / 2, 4, 'Y'); o += [q, box((s * .36 - .018, y - .014, .034), (s * .36 - .014, y + .014, .082), chrome, 0), box((s * .36 + .014, y - .014, .034), (s * .36 + .018, y + .014, .082), chrome, 0)]
    return o
def extinguisher(red, dark, chrome, sheet, key):
    """Ten-pound dry powder extinguisher on its wall bracket; wall at y = 0, front towards -y, base at the origin."""
    c = (0, -.092); o = [lathe([(0, 0), (.055, 0), (.064, .006), (.066, .014), (.066, .345), (.060, .372), (.042, .392), (.022, .400), (.020, .418), (0, .418)], red, (c[0], c[1], 0), 32), lathe([(.018, .414), (.020, .440), (.012, .452), (0, .452)], chrome, (c[0], c[1], 0), 18)]
    o += [box((-.010, c[1] - .010, .452), (.010, c[1] + .085, .462), dark, .003, 1), box((-.009, c[1] - .020, .470), (.009, c[1] + .095, .478), dark, .003, 1), box((-.008, c[1] - .012, .440), (.008, c[1] + .012, .474), dark, .002, 1), tube([(.012, c[1], .430), (.060, c[1] - .012, .425), (.078, c[1] - .020, .36), (.074, c[1] - .012, .22), (.071, c[1] - .012, .13)], .0085, dark, 9, k=5), box((-.030, -.030, .10), (.030, 0, .42), dark, .003, 1)]
    q = lathe([(0, 0), (.014, 0), (.014, .008), (0, .008)], chrome, seg=18); q.matrix_basis = Matrix.Translation((-.020, c[1], .432)) @ Matrix.Rotation(-pi / 2, 4, 'Y'); o += [q, tube([(-.075 * math.cos(a) * .92, c[1] - .069 * math.sin(a), .20) for a in (.0, .5, 1.0, 1.57, 2.14, 2.64, 3.14)], .004, chrome, 6, k=2)]
    v, f, uv = [], [], []; n = 12
    for i in range(n + 1): a = -pi / 2 + (i / n - .5) * 2.2; v += [(.0668 * math.cos(a), c[1] + .0668 * math.sin(a), z) for z in (.215, .335)]
    for i in range(n): q = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1); f.append(q); uv += [sheet.uv(key, (k // 2) / n, k % 2) for k in q]
    return o + [obj('label', v, f, sheet.mat, True, uv, 'vx')]
def trophy(gold, base, h=.30, cup=True):
    """A cup or a column with a star on a plain base: nothing engraved."""
    o = [box((-.050, -.050, 0), (.050, .050, .045), base, .004, 2), box((-.030, -.0512, .012), (.030, -.0498, .032), gold, .0005, 1)]
    if cup:
        k = h - .045; o.append(lathe([(0, 0), (.030, 0), (.032, .006), (.014, .018), (.009, .045), (.012, .060), (.009, .070), (.020, k * .40), (.040, k * .56), (.050, k * .80), (.056, k), (.053, k), (.046, k * .80), (.034, k * .58), (0, k * .50)], gold, (0, 0, .045), 32)); o += [tube([(s * .050, 0, .045 + k * .86), (s * .078, 0, .045 + k * .84), (s * .078, 0, .045 + k * .62), (s * .040, 0, .045 + k * .55)], .0035, gold, 7, k=5) for s in (-1, 1)]
    else:
        o.append(lathe([(0, 0), (.026, 0), (.026, .010), (.019, .014), (.019, h - .13), (.026, h - .126), (.026, h - .115), (0, h - .115)], gold, (0, 0, .045), 24)); v = []; n = 10; r = lambda i: .046 if i % 2 == 0 else .019
        for y in (-.005, .005): v += [(r(i) * math.sin(i / n * tau), y, h - .024 + r(i) * math.cos(i / n * tau)) for i in range(n)]
        v += [(0, -.012, h - .024), (0, .012, h - .024)]; f = [(20, (i + 1) % n, i) for i in range(n)] + [(21, n + i, n + (i + 1) % n) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; s = obj('star', v, f, gold, False, coll='vx'); boxuv(s); o.append(s)
    return o

# ---------- the trades bench ----------
def workbench(top, steel, wood, w, d=.60, h=.88):
    """Bench with a thick laminated top on a bolted steel frame, back towards +y."""
    o = [box((-w / 2, -d / 2, h - .045), (w / 2, d / 2, h), top, .004, 0), box((-w / 2 + .05, -d / 2 + .06, .16), (w / 2 - .05, d / 2 - .03, .178), wood, .002, 0)]; o[0]['fine'] = .09
    for s in (-1, 1):
        for y in (-d / 2 + .05, d / 2 - .05): x = s * (w / 2 - .08); o += [box((x - .028, y - .020, .012), (x + .028, y + .020, h - .045), steel, .003, 1), lathe([(0, 0), (.026, 0), (.026, .008), (.010, .012), (0, .012)], steel, (x, y, 0), 14)]
        x = s * (w / 2 - .08); o += [box((x - .018, -d / 2 + .06, z), (x + .018, d / 2 - .06, z + .035), steel, .002, 1) for z in (.125, h - .082)]
    o += [box((-w / 2 + .10, y - .012, h - .10), (w / 2 - .10, y + .012, h - .047), steel, .002, 1) for y in (-d / 2 + .045, d / 2 - .045)]
    return o
def wall_sample(stud, board, blue, copper, white, metal, w=.62, h=.50):
    """A practice piece of house wall: two-by-four frame, wire run to an outlet box, half of it closed with plasterboard."""
    t, d = .038, .089; o = [box((0, 0, 0), (w, d, t), stud, .002, 0), box((0, 0, h - t), (w, d, h), stud, .002, 0)] + [box((x, 0, t), (x + t, d, h - t), stud, .002, 2) for x in (0, .29, w - t)]
    o.append(box((.305, -.0127, .003), (w, 0, h - .003), board, .0008, 0)); b0 = (.052, -.012, .15); s = .0022
    bx = (t, .005, .16); o += [box((t, .002, .16), (t + s, .064, .255), blue, 0), box((t + .055, .002, .16), (t + .055 + s, .064, .255), blue, 0), box((t, .002, .16), (t + .057, .064, .16 + s), blue, 0), box((t, .002, .253), (t + .057, .064, .255), blue, 0), box((t, .062, .16), (t + .057, .064, .255), blue, 0)]
    o += [tube([(.066, .050, .252), (.070, .052, .30), (.10, .050, .34), (.20, .048, .345), (.30, .046, .345)], .0046, white, 7, k=4)] + [tube([(.066 + k * .006, .045, .25), (.064 + k * .008, .020, .225), (.060 + k * .010, -.012, .215 - k * .012), (.058 + k * .012, -.030, .220 - k * .015)], .0013, m, 5, k=4) for k, m in enumerate((copper, white, blue))]
    x0 = .40; o += [box((x0, -.0175, .15), (x0 + .070, -.0125, .264), white, .0015, 1)] + [box((x0 + .018, -.0195, z), (x0 + .052, -.0170, z + .030), white, .0012, 1) for z in (.166, .218)] + [box((x0 + .035 + s_ * .007 - .0010, -.0198, z + .012), (x0 + .035 + s_ * .007 + .0010, -.0194, z + .022), blue, 0) for s_ in (-1, 1) for z in (.166, .218)]
    for x in (.32, .46, .60):
        for z in (.03, .25, .47): q = lathe([(0, 0), (.0042, 0), (.003, .0006), (0, .0002)], metal, seg=8); q.matrix_basis = Matrix.Translation((x, -.0127, z)) @ Matrix.Rotation(pi / 2, 4, 'X'); o.append(q)
    return o
def rotor(iron, bright, r=.140):
    """A ventilated brake disc lying flat: turned faces, hat with five holes, vanes between the plates."""
    o = [lathe([(.074, 0), (r, 0), (r, .008), (.074, .008)], bright, seg=48), lathe([(.076, .016), (r, .016), (r, .024), (.076, .024), (.074, .058), (.070, .062), (.034, .062), (.034, .056)], iron, seg=48), lathe([(.080, .0243), (r - .002, .0243)], bright, seg=48)]
    for i in range(30): a = i / 30 * tau; q = box((.080, -.0028, .008), (r - .003, .0028, .016), iron, 0); q.matrix_basis = Matrix.Rotation(a, 4, 'Z') @ q.matrix_basis; o.append(q)
    for i in range(5): a = i / 5 * tau; o.append(lathe([(0, .0624), (.0068, .0624)], iron, (.052 * math.cos(a), .052 * math.sin(a), 0), 12))
    return o
def tool_belt(hide, web, metal, wood):
    """Carpenter's belt laid on the bench: two leather pouches, hammer in its loop, web strap with a buckle."""
    o = []
    def pouch(x, w, h, d):
        t = .003; v, f = [], []; n = 12
        for z, k in ((0, .90), (h * .15, 1.02), (h * .55, 1.05), (h, 1.0)):
            for i in range(n + 1): a = -pi / 2 - pi / 2 + i / n * pi; v.append((x + w / 2 * k * sp(math.cos(a), .45), -d * k * abs(math.sin(a)) ** .6, z))
        for j in range(3):
            for i in range(n): q = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i); f.append(q)
        q = obj('pouch', v, f, hide, True, coll='vx'); m = q.modifiers.new('s', 'SOLIDIFY'); m.thickness = t; m.offset = 0; kit.apply(q); q['bake'] = 'vx'; boxuv(q); o.append(q); o.append(box((x - w / 2 - .006, 0, -.004), (x + w / 2 + .006, .004, h + .045), hide, .0015, 2)); o.append(tube([(x + w / 2 * 1.0 * sp(math.cos(a), .45), -(d + .002) * abs(math.sin(a)) ** .6, h + .001) for a in [-pi + i / 10 * pi for i in range(11)]], .0024, hide, 5, k=2))
        for s in (-1, 1): q = lathe([(0, 0), (.005, 0), (.003, .002), (0, .0024)], metal, seg=10); q.matrix_basis = Matrix.Translation((x + s * (w / 2 - .004), -.001, h + .022)) @ Matrix.Rotation(pi / 2, 4, 'X'); o.append(q)
    pouch(-.17, .20, .20, .075); pouch(-.17, .13, .115, .105); pouch(.16, .19, .185, .070)
    v, f = [], []; P = [(-.44 + i * .055, .006 * math.sin(i * .7)) for i in range(17)]; n = len(P)
    for x, z in P: v += [(x, y, z + e) for y, e in ((.004, .198), (.004, .246), (.007, .246), (.007, .198))]
    for i in range(n - 1): f += [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for k in range(4)]
    f += [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]
    q = obj('belt', v, f, web, False, coll='vx'); boxuv(q); o.append(q); o += [tube([(.455, .004, .188), (.455, .004, .256), (.415, .004, .256), (.415, .004, .188)], .0028, metal, 6, closed=True, k=2)]
    return o
def scallops(side, u0, u1, z0, z1, paper, w=.045, off=.004, step=.052):
    """Corrugated bulletin-board border: a strip with a scalloped inner edge round a rectangle on a wall."""
    p = kit.rect(side, u0, u1, z0, z1, off); n = V(INTO[side]); o = []; c = (V(p[0]) + V(p[2])) / 2
    for a, b in zip(p, p[1:] + p[:1]):
        a, b = V(a), V(b); d = (b - a); ln = d.length; d.normalize(); q = n.cross(d); q = q if q.dot(c - a) > 0 else -q; m = max(1, round(ln / step)); s = ln / m; v, f = [], []; k = 5
        for i in range(m * k + 1): t = i / k * s; e = w * (.62 + .38 * math.sin(pi * (i % k) / k) ** .8); lift = .0022 * math.sin(t * 9); v += [a + d * t + n * .0005, a + d * t + q * e + n * (.004 + lift)]
        for i in range(m * k): f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        r = obj('border', v, f, paper, False, coll='vx'); boxuv(r)
        if r.data.polygons[0].normal.dot(n) < 0: r.data.flip_normals()
        r['fine'] = .4; o.append(r)
    return o
