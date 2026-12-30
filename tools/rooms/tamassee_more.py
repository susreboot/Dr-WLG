"""Things of the 1921 course for tamassee.py: hewn log faces, tablecloth, coverlet, clothes, jars, flour barrel, basket work and sewing."""
from kit import *
import kit, ornament
from nightschool import ART, SCRIPT, bar, rad, scanmap
from PIL import ImageDraw, ImageFont, ImageFilter

# ---------- drawn surfaces ----------
def flat(p, S, rough): Image.fromarray(np.dstack([np.full((S, S), 255), np.full((S, S), rough), np.zeros((S, S))]).astype(np.uint8)).save(p)
def hewn(name, S=1024):
    """A scan of weathered boards, dressed with a broadaxe: shallow scoops side by side along the grain and a few deeper scoring cuts. Grain runs along u."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(21); d, n, r = scanmap('brown_planks_08', ('diffuse', 'col'), S), scanmap('brown_planks_08', ('nor_gl',), S), scanmap('brown_planks_08', ('arm',), S); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); K = 14
    warp = ornament.noise(S, S, 5, g, 3) * 46 + ornament.noise(S, S, 2, g, 2) * 50; q = ((xx + warp + yy * (K / 7 * S / K / S)) % S) / S * K; i = np.floor(q).astype(int) % K; f = q % 1; row = (np.floor(yy / S * 9 + ornament.noise(S, S, 3, g, 2) * 1.2).astype(int)) % 9
    deep = g.uniform(.25, 1, (9, K))[row, i]; h = np.minimum(f, 1 - f) ** .55 * deep   # each stroke leaves a hollow with a crisp far edge
    cut = Image.new('L', (S, S)); e = ImageDraw.Draw(cut)
    for _ in range(17):
        x, y, l, s = g.uniform(0, S), g.uniform(0, S), g.uniform(45, 105), g.uniform(-.5, .1)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): e.line([(x + ox, y + oy), (x + ox + l * s, y + oy + l)], fill=int(g.uniform(120, 255)), width=int(g.integers(2, 5)))
    c = np.asarray(cut.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255; hi = np.asarray(ornament.relief(h * -4 - c * 2.2, 1.0), np.float32) / 127.5 - 1; b = n * 2 - 1; m = np.dstack([b[..., 0] + hi[..., 0], b[..., 1] + hi[..., 1], b[..., 2]]); m /= np.linalg.norm(m, axis=2, keepdims=True)
    tone = (1 + (h - h.mean()) * .16) * (1 - c * .45) * (1 + ornament.noise(S, S, 3, g, 3) * .22); d = d * tone[..., None]
    for k, a in (('d', d), ('n', m * .5 + .5), ('r', r)): Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).save(p[k])
    return p
def calico(name, ground, flowers, n=26, S=512, r=(16, 27), leaf=(92, 108, 74), seed=1):
    """Printed cotton: five-petalled flowers with leaves strewn over a dark ground, on the weave of scanned cloth."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dn'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(seed); k = 2; im = Image.new('RGB', (S * k, S * k), ground); e = ImageDraw.Draw(im); at = []
    for _ in range(4000):
        c = g.uniform(0, S * k, 2)
        if all(math.hypot(*[min(abs(a - b), S * k - abs(a - b)) for a, b in zip(c, q)]) > S * k / math.sqrt(n) * .78 for q in at): at.append(c)
        if len(at) >= n: break
    for x, y in at:
        s, t, col = g.uniform(*r) * k, g.uniform(0, 6.3), flowers[int(g.integers(len(flowers)))]; lf = [t + g.uniform(-.5, .5) + a for a in (.4, 2.5, 4.4)]
        for ox in (-S * k, 0, S * k):
            for oy in (-S * k, 0, S * k):
                X, Y = x + ox, y + oy
                if not (-60 * k < X < (S + 60) * k and -60 * k < Y < (S + 60) * k): continue
                for a in lf: L = 1.75 * s; e.polygon([(X + math.cos(a + d) * L * q, Y + math.sin(a + d) * L * q) for q, d in ((.3, 0), (.68, .24), (1, 0), (.68, -.24))], fill=leaf)
                for j in range(5): a = t + j * math.tau / 5; px, py = X + math.cos(a) * s * .55, Y + math.sin(a) * s * .55; e.ellipse((px - s * .42, py - s * .42, px + s * .42, py + s * .42), fill=col)
                e.ellipse((X - s * .22, Y - s * .22, X + s * .22, Y + s * .22), fill=(196, 142, 58))
    a = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32); w = scanmap('rough_linen', ('diffuse', 'col'), S // 2).mean(2); w = np.tile(w / w.mean(), (2, 2)); a = a * (w ** 1.3)[..., None] * (1 + ornament.noise(S, S, 3, g, 3) * .14)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(w * 7, .22).save(p['n']); return p
def overshot(name, S=768):
    """A home-woven overshot coverlet: indigo wool over a cream cotton ground in tables, wheels and crosses."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(31); T = 96; prof = np.concatenate([np.repeat([0, 1, 2, 3, 2, 1, 0, 3], [6, 2, 3, 6, 3, 2, 6, 4]), np.repeat([1, 3, 1, 3, 1, 3, 1], 4), np.repeat([3, 0, 1, 2, 3, 2, 1, 0], [4, 6, 2, 3, 6, 3, 2, 10])])[:T]; prof = np.pad(prof, (0, T - len(prof)), 'edge'); b = prof[:, None] == prof[None]; half = (np.abs(prof[:, None] - prof[None]) % 4 == 1) | (np.abs(prof[:, None] - prof[None]) == 3); tick = (np.add.outer(np.arange(T), np.arange(T)) % 2) == 0
    a = np.where(b, 1.0, np.where(half & tick, .62, .06)); k = S // T; a = np.kron(a, np.ones((k, k))); yy, xx = np.mgrid[0:S, 0:S]; th = (np.sin(np.pi * ((yy % k) + .5) / k) ** .5 * (.8 + .2 * np.sin(np.pi * ((xx % (k / 2)) + .5) / (k / 2)))); indigo, cream = np.array((44, 58, 92), np.float32), np.array((206, 194, 164), np.float32); c = cream * (1 - a[..., None]) + indigo * (1 + ornament.noise(S, S, 48, g, 2)[..., None] * .5) * a[..., None]; c = c * (.62 + .42 * th)[..., None] * (1 + ornament.noise(S, S, 4, g, 3) * .2)[..., None]
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(th * 2.2 + a * 1.8, .34).save(p['n']); flat(p['r'], S, 240); return p
def preserves(name, S=256):
    """Halved fruit packed against the glass, in grey: each jar's contents lend the colour."""
    p = {'d': f'{ART}/{name}_d.png'}
    if os.path.exists(p['d']): return p
    g = np.random.default_rng(5); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); a = np.full((S, S), .34, np.float32)
    for i in range(46):
        x, y, rx, ry, t = g.uniform(0, S), g.uniform(0, S), g.uniform(24, 38), g.uniform(18, 28), g.uniform(0, 3.1); dx, dy = (xx - x + S / 2) % S - S / 2, (yy - y + S / 2) % S - S / 2; u, v = dx * math.cos(t) + dy * math.sin(t), dy * math.cos(t) - dx * math.sin(t); d = np.hypot(u / rx, v / ry); a = np.where(d < 1, (.55 + .45 * np.sqrt(np.clip(1 - d ** 2, 0, 1))) * g.uniform(.82, 1.0) * (1 - .10 * np.exp(-(d / .25) ** 2)), a)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32); Image.fromarray(np.dstack([a] * 3).clip(0, 255).astype(np.uint8)).save(p['d']); return p
def meal(name, S=512):
    """Wheat flour seen close: matte, faintly creamy, fine grain with soft clots and hollows."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dn'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(12); a, b, c = ornament.noise(S, S, 110, g, 2), ornament.noise(S, S, 26, g, 4), ornament.noise(S, S, 5, g, 3); h = np.maximum(0, b * 2.2) ** 1.4 * 5 + a * 2.6 + c * 4; lit = (np.roll(h, 3, 1) - np.roll(h, -2, 1)) * .6 + (np.roll(h, 3, 0) - np.roll(h, -2, 0)) * .8; sh = np.tanh(lit * .10) * .30
    for _ in range(150):   # crumbs and small lumps with their shadow side
        x, y, r = g.uniform(0, S), g.uniform(0, S), g.uniform(2.5, 9); yy, xx = np.mgrid[0:S, 0:S]; dx, dy = (xx - x + S / 2) % S - S / 2, (yy - y + S / 2) % S - S / 2; q = np.hypot(dx, dy * 1.15) / r; sh = np.where(q < 1, .04 - .24 * (dx + dy) / r / 1.4 * q, sh - .30 * np.exp(-((dx - r * .7) ** 2 + (dy - r * .7) ** 2) / (r * .8) ** 2) * (q >= 1))
    t = 1 + (h - h.mean()) * .012 + sh; d = np.array((222, 209, 184), np.float32) * t[..., None]; Image.fromarray(d.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(h, .42).save(p['n']); return p
def sums(name):
    """A slate with a pupil's sums in chalk."""
    def paint(im):
        W, H = im.size; g = np.random.default_rng(8); a = np.full((H, W, 3), (46, 48, 50), np.float32) * (1 + ornament.noise(512, 512, 3, g, 4)[:H, :W, None] * .5); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8))); ink = Image.new('L', im.size); e = ImageDraw.Draw(ink); f = ImageFont.truetype(SCRIPT, 52)
        for i, (p, q) in enumerate(((14, 9), (27, 15), (36, 8))): x = 105 + i * 160; e.text((x, 62), str(p), font=f, fill=215, anchor='rs', stroke_width=1); e.text((x, 128), f'+ {q}', font=f, fill=215, anchor='rs', stroke_width=1); e.line([(x - 95, 146), (x + 6, 143)], fill=215, width=4); e.text((x, 208), str(p + q), font=f, fill=215, anchor='rs', stroke_width=1)
        e.text((28, 300), 'cup   spoon   flour', font=ImageFont.truetype(SCRIPT, 40), fill=205); k = np.asarray(ink, np.float32) * (.5 + .6 * g.random((H, W))); im.paste((226, 224, 214), mask=Image.fromarray(k.clip(0, 225).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))
    im = Image.new('RGB', (512, 362)); paint(im); q = f'{ART}/{name}.png'; im.save(q); return {'d': q}

# ---------- helpers ----------
def rope(pts, r, material, seg=5, closed=False, ref=(0, 0, 1)):
    """A thin rod through pts, seg sides: far fewer triangles than kit.tube for long windings."""
    P = [V(p) for p in pts]; n = len(P); v, f = [], []; ref = V(ref)
    for i, p in enumerate(P):
        d = ((P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized(); a = d.cross(ref); a = (a if a.length > .05 else d.cross(V((1, 0, 0)))).normalized(); b = d.cross(a); v += [p + (a * math.cos(t) + b * math.sin(t)) * r for t in [k / seg * math.tau for k in range(seg)]]
    for i in range(n if closed else n - 1):
        for k in range(seg): j = (i + 1) % n; f.append((i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1) % seg, j * seg + k))
    if not closed: f += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    o = obj('rope', v, f, material, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return boxuv(o)
def sheet(name, fn, nu, nv, material, uv):
    """A cloth surface fn(u, t); uv(u, t) is in metres."""
    s = MATS[material.name][0]; v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; w = [tuple(c / s for c in uv(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; return obj(name, v, f, material, True, [w[k] for q in f for k in q], 'vx')
def onwall(side, u, z, off=0):
    """Axes of a wall for hung things: x along the wall, y into the room, z up."""
    n = V(kit.INTO[side]); t = V((0, 0, 1)).cross(n) * -1; H, L = room['half'], room['len'] / 2; b = {'L': V((-H, u, z)), 'R': V((H, u, z)), 'B': V((u, L, z)), 'F': V((u, -L, z))}[side] + n * off; return Matrix(((t.x, n.x, 0, b.x), (t.y, n.y, 0, b.y), (t.z, n.z, 1, b.z), (0, 0, 0, 1)))
def put(objs, M):
    for q in objs: q.matrix_basis = M @ q.matrix_basis
    return objs
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))

# ---------- cloth ----------
def tablecloth(material, cx, cy, z, r, half, turn=0, seed=2):
    """A square cloth of side 2*half over a round table of radius r: it falls in cones, longest at the corners."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(5)]; na, ne = 112, 9; rings = [(0, 0)] + [(r * k / 4, 0) for k in (1, 2, 3, 3.75)]; v, f, uv = [], [], []; size = MATS[material.name][0]; e = .014
    for j in range(5 + ne):
        for i in range(na + 1):
            a = i / na * math.tau; c, s = math.cos(a), math.sin(a)
            if j < 5: q, zz = rings[j][0], z + .001 * math.sin(a * 3 + ph[0]) * j / 4; l = q
            else:
                t = (j - 4) / ne; drop = half / max(abs(c), abs(s)) - r; l = r + drop * t; down = max(0, l - r - .004); cone = math.sin(8 * a + ph[1] + .5 * math.sin(a * 2 + ph[2])); q = r + e * min(1, t * 5) + down * (.13 + .13 * cone + .05 * math.sin(13 * a + ph[3])) * (.55 + .45 * t); zz = z - down * (1 - .035 * (1 + cone)) - .002
            v.append((q * c, q * s, zz)); uv.append((l * c / size, l * s / size))
    for j in range(4 + ne):
        for i in range(na):
            k = j * (na + 1) + i; q = (k, k + na + 1, k + na + 2, k + 1); f.append(q if j else (k, k + na + 1, k + na + 2))
    o = obj('tablecloth', v, f, material, True, [uv[k] for q in f for k in q], 'vx'); return move([o], (cx, cy, 0), turn)
def apron(side, u, z, material, seed=0, wide=.27, long=.92):
    """A bib apron on a peg: neck strap, square bib, waistband, gathered skirt, ties hanging loose."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(6)]; bib = .27; top = -.17; lean = g.uniform(-.02, .02)
    def fn(a, t):
        s = a * 2 - 1; d = t * long; w = (.115 + .018 * ease(d / bib)) if d < bib else .133 + (wide - .133) * ease((d - bib) / (long - bib) * 1.25) ** .8; k = ease((d - bib + .05) / .35); fold = k * (.024 * math.sin(s * 11 + ph[0]) + .012 * math.sin(s * 23 + ph[1])) * (.5 + d); return s * w + lean * d + .006 * math.sin(d * 9 + ph[2]) * k, .05 + .012 * math.cos(s * 1.5) + .035 * k + fold + .02 * d, top - d - .010 * k * math.sin(s * 9 + ph[3]) * t
    o = [sheet('apron', fn, 44, 26, material, lambda a, t: ((a - .5) * wide * 2.6, t * long))]
    band = lambda a, t: (lambda p: (p[0] * 1.03, p[1] + .004, p[2]))(fn(a, (bib - .02 + .045 * t) / long)); o.append(sheet('band', band, 30, 2, material, lambda a, t: (a * .3, t * .045 + .3)))
    for s in (-1, 1):
        x = s * .10 + lean * 0; o.append(sheet('strap', lambda a, t, s=s, x=x: (x * (1 - t) ** .8 + (a - .5) * .022, .062 + .045 * t, top - .008 + (.012 - top) * t - .012 * math.sin(t * 3.1)), 2, 9, material, lambda a, t: (a * .02, t * .2)))
        y0 = top - bib; o.append(sheet('tie', lambda a, t, s=s: (s * (.135 + .035 * math.sin(t * 2.4)) + (a - .5) * .026, .065 + .02 * math.sin(t * 5 + s), y0 - t * (.44 + .05 * s)), 2, 12, material, lambda a, t: (a * .026, t * .45)))
    return put(o, onwall(side, u, z))
def dress(side, u, z, material, trim, wood, iron, seed=0, long=1.08):
    """A house dress of about 1920 on a wooden hanger: round collar, elbow sleeves, dropped belt, gathered skirt."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(6)]; na, nz = 56, 30; v, f, uv = [], [], []; size = MATS[material.name][0]; Q = (0, .035, .09, .16, .30, .46, .50, .62, 1); X = (.055, .125, .190, .175, .165, .155, .160, .205, .270); Y = (.036, .044, .052, .062, .066, .060, .064, .080, .100)
    def body(a, q, out=0):
        w, d = float(np.interp(q, Q, X)), float(np.interp(q, Q, Y)); k = ease((q - .46) / .3); m = 1 + k * (.11 * math.sin(9 * a + ph[0]) + .06 * math.sin(16 * a + ph[1])) + .02 * math.sin(4 * a + ph[2] + q * 5); x = (w + out) * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * (1 + (m - 1) * .5); neck = max(0, 1 - q / .10)
        return x, max(.012, .035 + d + (d + out) * math.sin(a) * m), -.075 - long * q - .05 * (abs(x) / .19) ** 1.5 * max(0, 1 - q / .12) - .075 * max(0, math.sin(a)) ** 1.5 * neck - .006 * math.sin(6 * a + ph[3]) * k
    for j in range(nz + 1):
        q = (j / nz) ** 1.15
        for i in range(na + 1): a = i / na * math.tau; v.append(body(a, q)); uv.append((a * .15 / size, q * long / size))
    for j in range(nz):
        for i in range(na): k = j * (na + 1) + i; f.append((k, k + 1, k + na + 2, k + na + 1))
    o = [obj('dress', v, f, material, True, [uv[k] for q in f for k in q], 'vx')]
    for s in (-1, 1): o.append(sheet('collar', lambda a, t, s=s: body(math.pi / 2 + s * (.05 + a * 2.6), t * .062 * (1 - .35 * max(0, a - .6) / .4) * (1 - .5 * math.exp(-(a / .05) ** 2)), .004 + .005 * math.sin(t * 3)), 22, 5, trim, lambda a, t: (a * .2, t * .06)))
    for i in range(4): c = body(math.pi / 2, .11 + i * .085, .003); q = lathe([(0, .003), (.005, .0025), (.006, .001), (.006, 0)], trim, seg=10); q.matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(rad(-90), 4, 'X'); o.append(q)
    for s in (-1, 1):
        def arm(a, t, s=s): t_ = t; b = a * math.tau; c = V((s * (.165 + .075 * t_ - .02 * t_ * t_), .092 + .012 * t_, -.145 - .27 * t_)); r = .052 + .014 * t_ + .004 * math.sin(3 * b + ph[4]); return c.x + r * math.cos(b) * s, max(.012, c.y + r * .62 * math.sin(b)), c.z + .025 * math.cos(b)
        o.append(sheet('sleeve', arm, 18, 9, material, lambda a, t: (a * .34, t * .28))); o.append(sheet('cuff', lambda a, t, s=s, arm=arm: (lambda p: ((p[0] - s * .22) * 1.05 + s * .22, (p[1] - .10) * 1.05 + .10, p[2]))(arm(a, .90 + .10 * t)), 18, 2, trim, lambda a, t: (a * .34, t * .03)))
    o.append(sheet('belt', lambda a, t: (lambda b: (.166 * math.copysign(abs(math.cos(b)) ** .8, math.cos(b)), max(.012, .098 + .071 * math.sin(b)), -.075 - long * (.46 + .04 * t)))(a * math.tau), 40, 1, trim, lambda a, t: (a * .9, t * .04)))
    o += [rope([(-.185, .09, -.135), (-.09, .09, -.092), (0, .09, -.078), (.09, .09, -.092), (.185, .09, -.135)], .009, wood, 7, ref=(0, 1, 0)), rope([(0, .09, -.075), (0, .09, -.035), (.012, .09, -.012), (.006, .09, .008), (-.012, .09, .004)], .0018, iron, 5, ref=(0, 1, 0))]
    return put(o, onwall(side, u, z))
def towel(material, stripe, w=.40, front=.50, back=.34, r=.012, seed=0):
    """Huck towel over a rail along x at the origin; two woven stripes near each end."""
    g = random.Random(seed); ph = g.random() * 6; tot = front + back
    def fn(a, t, lift=0):
        s = (a - .5) * w; d = t * tot; k = abs(d - front) / front; y = r * 1.6 * math.tanh((front - d) / .02) + (.006 + .02 * k) * math.sin(s * 19 + ph + (d < front) * 1.3) * min(1, k * 2) + (d < front) * .012 * k; return s * (1 - .05 * k), y + (lift if d < front else -lift), -abs(d - front) + r * 1.8 + .004 * math.sin(s * 14 + ph) * k
    o = []; cuts = [0, .035, .047, .062, .074, tot - .074, tot - .062, tot - .047, tot - .035, tot]
    for i, (a0, a1) in enumerate(zip(cuts, cuts[1:])): o.append(sheet('towel', lambda a, t, a0=a0, a1=a1: fn(a, (a0 + (a1 - a0) * t) / tot), 20, 26 if i == 4 else 2, stripe if i in (1, 3, 5, 7) else material, lambda a, t, a0=a0, a1=a1: (a * w, a0 + (a1 - a0) * t)))
    return o

# ---------- kitchen ----------
def jar(glass, zinc, fill, x, y, z, k=1, turn=0, tilt=0):
    """Quart fruit jar with shoulder, threaded neck and a ribbed zinc cap."""
    o = [lathe([(0, .003), (.034, .003), (.040, .008), (.0415, .02), (.0415, .118), (.038, .132), (.030, .142), (.029, .150)], glass, seg=24, coll='glass'), lathe([(0, .006), (.036, .007), (.0385, .02), (.0385, .116), (.034, .128), (.026, .135), (0, .135)], fill, seg=20), lathe([(.0315, .144), (.033, .144), (.033, .162), (.031, .1655), (.026, .1655), (.025, .164), (0, .164)], zinc, seg=28)]
    return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(k, 4))
def kettle(enamel, rim, iron, wood, x, y, z, turn=0):
    """Preserving kettle in blue enamel with its lid pushed aside and a wire bail."""
    P = [(0, .004), (.125, 0), (.138, .010), (.150, .05), (.156, .185), (.165, .192), (.166, .198), (.156, .199), (.151, .190), (.145, .05), (.13, .014), (0, .014)]; o = [lathe(P, enamel, seg=44), lathe([(.163, .1905), (.1675, .193), (.1675, .1985), (.162, .2005)], rim, seg=44)]
    for s in (-1, 1): o.append(bar((s * .158 - .006, -.022, .150), (s * .158 + .006, .022, .182), enamel, .004))
    b = [(.168 * math.cos(a), .10 * math.sin(a) + .02, .168 + .03 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]; o.append(rope(b, .0028, iron, 6, ref=(0, 1, .2))); o.append(rope([(-.045, .12, .198), (0, .122, .200), (.045, .12, .198)], .011, wood, 10))
    lid = [lathe([(0, .042), (.05, .040), (.12, .022), (.150, .008), (.160, .006), (.161, .001), (.150, .003), (.12, .017), (0, .036)], enamel, seg=40), lathe([(.158, 0), (.1635, .002), (.1635, .0065), (.158, .008)], rim, seg=40), lathe([(0, .040), (.010, .042), (.008, .052), (.016, .060), (.015, .068), (0, .071)], rim, seg=18)]; put(lid, Matrix.Translation((-.03, -.05, .200)) @ Matrix.Rotation(rad(7), 4, 'Y')); return put(o + lid, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z'))
def barrel(stave, hoop, inside, flour, tin, x, y, h=.72, r=.225, belly=.045, n=18, seed=3):
    """A slack flour barrel: thin staves, split hickory hoops, open at the top, two thirds full, with a tin scoop."""
    g = random.Random(seed); R_ = lambda z: r + belly * (1 - (2 * z / h - 1) ** 2); o = []; m = 10; size, grain = MATS[stave.name]
    for i in range(n):
        a0, a1 = (i + .012) / n * math.tau, (i + .988) / n * math.tau; jut, top, du, dv = g.uniform(-.0016, .0016), h + g.uniform(-.003, .003), g.random() * 3, g.random() * 3; v, f, uv = [], [], []; K = 3
        for j in range(m + 1):
            z = top * j / m; q = R_(min(z, h)) + jut
            for k in range(K + 1): a = a0 + (a1 - a0) * k / K; e = .0022 if k in (0, K) else 0; v.append(((q - e) * math.cos(a), (q - e) * math.sin(a), z)); uv.append((z / size + du, (a - a0) * r / size + dv))
        for j in range(m):
            for k in range(K): c = j * (K + 1) + k; f.append((c, c + 1, c + K + 2, c + K + 1))
        c = len(v)
        for k in range(K + 1): a = a0 + (a1 - a0) * k / K; q = R_(h) + jut; v += [((q - .001) * math.cos(a), (q - .001) * math.sin(a), top), ((q - .013) * math.cos(a), (q - .013) * math.sin(a), top - .002)]; uv += [(du, k * .02 / size), (du + .013 / size, k * .02 / size)]
        f += [(c + 2 * k, c + 2 * k + 2, c + 2 * k + 3, c + 2 * k + 1) for k in range(K)]; o.append(obj('stave', v, f, stave, True, [(uv[q] if grain == 'u' else uv[q][::-1]) for F in f for q in F], 'vx')); o[-1].data.set_sharp_from_angle(angle=rad(40))
    o.append(lathe([(R_(h) - .012, h - .002), (R_(h * .85) - .012, h * .85), (R_(h * .62) - .012, h * .62), (R_(h * .62) - .004, h * .62), (R_(h * .85) - .004, h * .85), (R_(h) - .004, h - .002), (R_(h) - .012, h - .002)], inside, seg=36))   # a closed ring: the baker knows its front; o.append(lathe([(0, .012), (R_(.012) - .002, .012)], inside, seg=24))
    for z0 in (.012, .065, .118, h * .5 - .075, h * .5 + .045, h - .148, h - .095, h - .042):
        k = 1 if z0 < h / 2 else -1; o.append(lathe([(R_(z0) - .001, z0), (R_(z0) + .007, z0 + .003), (R_(z0 + .014) + .009, z0 + .015), (R_(z0 + .028) + .007, z0 + .026), (R_(z0 + .03) - .001, z0 + .029)], hoop, seg=40)); a = g.random() * 6.3; q = R_(z0 + .015) + .008; p = bar((q - .004, -.035, z0 + .001), (q + .006, .035, z0 + .028), hoop, .003, 1); put([p], Matrix.Rotation(a, 4, 'Z')); o.append(p)
    lvl = h * .86; ph = [g.random() * 6 for _ in range(6)]; rr = R_(lvl) - .013; tn = -.95; ca, sa = math.cos(tn), math.sin(tn); X0, Y0 = .02, -.01
    def top_(X, Y):   # settled flour: a low mound, a trough where the scoop went through, the ridge it pushed up, raked lines, small slides
        q = math.hypot(X, Y) / rr; u, w = (X - X0) * ca + (Y - Y0) * sa, -(X - X0) * sa + (Y - Y0) * ca; z = .030 * (1 - q * q) + .0022 * math.sin(X * 15 + ph[0]) * math.cos(Y * 17 + ph[1]); run = ease((u + .13) / .06) * ease((.15 - u) / .05); d = abs(w) / .056; z -= .025 * run * max(0, 1 - d ** 2.4) if d < 1 else 0; z += .013 * run * math.exp(-((abs(w) - .066) / .013) ** 2) * (1 + .2 * math.sin(u * 34 + ph[4])); z += .012 * math.exp(-((u + .155) / .022) ** 2 - (w / .055) ** 2)
        return lvl + z - .012 * max(0, q - .9) * 10
    N = 44; v, f, uv, at = [], [], [], {}; s_ = MATS[flour.name][0]
    for j_ in range(N + 1):
        for i_ in range(N + 1):
            a, b = i_ / N * 2 - 1, j_ / N * 2 - 1; X, Y = a * math.sqrt(1 - b * b / 2) * rr, b * math.sqrt(1 - a * a / 2) * rr; v.append((X, Y, top_(X, Y))); uv.append((X / s_, Y / s_))
    f = [(j_ * (N + 1) + i_, j_ * (N + 1) + i_ + 1, (j_ + 1) * (N + 1) + i_ + 1, (j_ + 1) * (N + 1) + i_) for j_ in range(N) for i_ in range(N)]; fl = obj('flour', v, f, flour, True, [uv[k] for q in f for k in q], 'vx'); fl['fine'] = .05; o.append(fl)
    def crumb(x_, y_, z_, r_):
        n_ = 5; vv = [(x_ + r_ * g.uniform(.7, 1.2) * math.cos(k / n_ * math.tau), y_ + r_ * g.uniform(.7, 1.2) * math.sin(k / n_ * math.tau), z_) for k in range(n_)] + [(x_ + r_ * .2, y_, z_ + r_ * g.uniform(.3, .5))]; c_ = obj('crumb', vv, [(k, (k + 1) % n_, n_) for k in range(n_)], flour, True, coll='vx'); boxuv(c_); o.append(c_)
    for _ in range(34): t = g.uniform(-.12, .14); e = g.choice((-1, 1)) * g.gauss(.070, .012); X, Y = X0 + t * ca - e * sa, Y0 + t * sa + e * ca; crumb(X, Y, top_(X, Y) - .0008, g.uniform(.0018, .0050)) if math.hypot(X, Y) < rr * .95 else None
    for _ in range(22): a = g.gauss(.6, .9); q = R_(h) - g.uniform(.002, .011); crumb(q * math.cos(a), q * math.sin(a), h + .0006, g.uniform(.0012, .0034))   # spilt along the rim
    def shell(a, t, k=1): b = math.pi * (a * 1.16 - .08); r_ = (.040 - .002 * math.cos(math.pi * t)) * k; return .150 * t * (1 - .16 * abs(a * 2 - 1) ** 2 * t), r_ * math.cos(b), .040 - r_ * math.sin(b)
    sc = [sheet('scoop', lambda a, t: shell(a, t), 20, 9, tin, lambda a, t: (a * .12, t * .15)), sheet('scoop', lambda a, t: (lambda p: (p[0], p[1], p[2]))(shell(a, t, .955)), 20, 9, tin, lambda a, t: (a * .12, t * .15)), sheet('back', lambda a, t: (0, .038 * t * math.cos(math.pi * (a * 1.16 - .08)), .040 - .038 * t * math.sin(math.pi * (a * 1.16 - .08))), 18, 3, tin, lambda a, t: (a * .1, t * .04))]
    sc[1].data.flip_normals(); rim_ = [shell(a, 1) for a in [k / 16 for k in range(17)]]; sc += [rope(rim_, .0013, tin, 5, ref=(1, 0, 0)), rope([(.001, 0, .032), (-.02, 0, .034), (-.06, 0, .038), (-.105, 0, .040)], .0085, tin, 10), lathe([(0, -.011), (.010, -.009), (.0125, 0), (.010, .009), (0, .011)], tin, (-.112, 0, .040), 14)]
    sc.append(sheet('load', lambda a, t: ((lambda x_: (x_, (a * 2 - 1) * .0365 * (1 - .1 * t), .024 + .012 * (1 - (a * 2 - 1) ** 2) * (1 - t * .8) + .0022 * math.sin(a * 17 + t * 9) - .012 * max(0, t - .7) / .3))(.004 + .118 * t)), 14, 12, flour, lambda a, t: (a * .08, t * .12)))
    put(sc, Matrix.Translation((X0 - .035 * ca, Y0 - .035 * sa, lvl + .000)) @ Matrix.Rotation(tn, 4, 'Z') @ Matrix.Rotation(rad(3), 4, 'Y'))
    return put(o + sc, Matrix.Translation((x, y, 0)))
def barrel_head(wood, r=.222):
    """Its lid: three boards cut round, held by a batten. Lies in the xy plane."""
    o = []; w = 2 * r / 3
    for i in range(3):
        y0, y1 = -r + i * w + .0008, -r + (i + 1) * w - .0008; N = 9; pts = [(math.sqrt(max(0, r * r - y * y)), y) for y in [y0 + (y1 - y0) * k / N for k in range(N + 1)]]; ring = pts + [(-x, y) for x, y in reversed(pts)]; ring = [p for k, p in enumerate(ring) if math.dist(p, ring[k - 1]) > .002]; n = len(ring); v = [(x, y, 0) for x, y in ring] + [(x, y, .014) for x, y in ring]; o.append(boxuv(obj('head', v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], wood, coll='vx'), 0))
    o.append(bar((-.03, -r * .82, .014), (.03, r * .82, .028), wood, .003, 1)); return o
def dipper(tin, x, y, z, turn=0):
    o = [lathe([(0, -.045), (.030, -.045), (.040, -.036), (.046, 0), (.0475, .002), (.0445, 0), (.038, -.034), (.028, -.0425), (0, -.0425)], tin, seg=26), rope([(.045, 0, -.004), (.07, 0, .03), (.10, 0, .13), (.118, 0, .22), (.128, 0, .235), (.137, 0, .222)], .0042, tin, 6, ref=(0, 1, 0))]; return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z'))

# ---------- lessons and handwork ----------
def shaded_lamp(m, oil_lamp, opal, x, y, z):
    """The table lamp of the 1921 photograph: a white dome shade on a wire tripod over an ordinary kerosene lamp."""
    oil_lamp(m, x, y, z, 1, .0001, glassfont=True); room['flames'].pop(); o = [lathe([(.052, .398), (.058, .398), (.070, .384), (.104, .356), (.132, .318), (.146, .276), (.148, .262), (.1455, .262), (.143, .276), (.129, .316), (.101, .353), (.068, .380), (.055, .3935), (.052, .394)], opal, seg=48), lathe([(.030, .206), (.036, .208), (.036, .213), (.030, .215)], m['brass'], seg=24)]
    for i in range(3): a = i * math.tau / 3 + .4; c, s = math.cos(a), math.sin(a); o.append(rope([(.034 * c, .034 * s, .211), (.09 * c, .09 * s, .222), (.138 * c, .138 * s, .258), (.147 * c, .147 * s, .259)], .0016, m['brass'], 5))
    o.append(rope([(.1475 * math.cos(i / 36 * math.tau), .1475 * math.sin(i / 36 * math.tau), .2595) for i in range(36)], .002, m['brass'], 5, True)); return put(o, Matrix.Translation((x, y, z)))
def scissors(steel, black, x, y, z, turn=0, gap=.17):
    o = []
    for s in (-1, 1):
        a = s * gap; f = [(0, -.006), (.115, -.0015 + .004), (.115, .004), (0, .007)] if s > 0 else [(0, -.007), (.115, -.004), (.115, .0015 - .004), (0, .006)]; n = 4; zz = .003 + (s > 0) * .0022; b = obj('blade', [(px, py, zz) for px, py in f] + [(px, py, zz + .002) for px, py in f], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], steel, coll='vx'); boxuv(b)
        loop = [(-.092 + .024 * math.cos(t), -s * .021 + .015 * math.sin(t), .0045) for t in [k / 18 * math.tau for k in range(18)]]; h = [b, rope(loop, .0034, black, 6, True), rope([(.004, 0, .0045), (-.03, -s * .004, .0045), (-.069, -s * .014, .0045)], .0042, black, 6)]; put(h, Matrix.Rotation(a, 4, 'Z')); o += h
    o.append(lathe([(0, .008), (.0045, .008), (.004, .0095), (0, .010)], steel, seg=12)); return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z'))
def pattern(paper, ink, x, y, z, turn=0, kind=0, k=1):
    """A piece of a tissue-paper dress pattern with its notches and grain line."""
    P = (((-.13, -.20), (.12, -.20), (.135, .02), (.10, .10), (.12, .19), (.055, .205), (.03, .17), (-.03, .15), (-.09, .165), (-.13, .19)), ((-.10, -.16), (.10, -.16), (.125, .06), (.07, .13), (0, .155), (-.07, .125), (-.125, .05)))[kind]; n = len(P); g = random.Random(kind + 3); lift = [.0016 + g.random() * .006 for _ in P]; v = [(0, 0, .0016)] + [(px * .55, py * .55, .0016) for px, py in P] + [(px, py, l) for (px, py), l in zip(P, lift)]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]; o = [obj('tissue', v, f, paper, True, coll='vx')]; boxuv(o[0])
    if o[0].data.polygons[0].normal.z < 0: o[0].data.flip_normals()
    ln = lambda a, b, w=.0009: o.append(obj('mark', [(a[0] - (b[1] - a[1]) / math.dist(a, b) * w, a[1] + (b[0] - a[0]) / math.dist(a, b) * w, .0034), (b[0] - (b[1] - a[1]) / math.dist(a, b) * w, b[1] + (b[0] - a[0]) / math.dist(a, b) * w, .0034), (b[0] + (b[1] - a[1]) / math.dist(a, b) * w, b[1] - (b[0] - a[0]) / math.dist(a, b) * w, .0034), (a[0] + (b[1] - a[1]) / math.dist(a, b) * w, a[1] - (b[0] - a[0]) / math.dist(a, b) * w, .0034)], [(0, 1, 2, 3)][::1], ink, coll='vx')); ln((.045, -.07), (.045, .07)); ln((.045, .07), (.038, .058)); ln((.045, .07), (.052, .058)); ln((-.05, -.08), (-.035, .02)); ln((-.02, -.08), (-.035, .02))
    for q in o[1:]: q.data.flip_normals() if q.data.polygons[0].normal.z < 0 else None
    return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(k, 4))
def pincushion(red, green, steel, x, y, z):
    """The stuffed tomato every sewing basket had."""
    o = [lathe([(0, .003), (.016, 0), (.030, .008), (.036, .022), (.031, .036), (.016, .043), (.004, .040), (0, .039)], red, seg=32)]
    for v in o[0].data.vertices: a = math.atan2(v.co.y, v.co.x); q = 1 - .11 * abs(math.cos(4 * a)) ** 6; v.co.x *= q; v.co.y *= q
    g = random.Random(4)
    for i in range(6): a = i * math.tau / 6; o.append(obj('leaf', [(0, 0, .0425), (.009 * math.cos(a - .5), .009 * math.sin(a - .5), .0445), (.021 * math.cos(a), .021 * math.sin(a), .0435), (.009 * math.cos(a + .5), .009 * math.sin(a + .5), .0445)], [(0, 1, 2, 3)], green, coll='vx'))
    for i in range(7): a, q = g.random() * 6.3, g.uniform(.012, .026); p = V((q * math.cos(a), q * math.sin(a), .038)); d = V((q * math.cos(a), q * math.sin(a), .05)).normalized(); e = p + d * g.uniform(.012, .022); o += [rope([p, e], .0004, steel, 3, ref=(1, .1, 0)), lathe([(0, -.0012), (.0012, 0), (0, .0012)], steel, tuple(e), 6)]
    return put(o, Matrix.Translation((x, y, z)))
def spool(wood, thread, x, y, z, lying=None):
    o = [lathe([(0, 0), (.015, 0), (.015, .004), (.009, .006), (.009, .034), (.015, .036), (.015, .040), (0, .040)], wood, seg=14), lathe([(.0125, .0065), (.0135, .02), (.0125, .0335)], thread, seg=14)]; return put(o, Matrix.Translation((x, y, z)) if lying is None else Matrix.Translation((x, y, z + .015)) @ Matrix.Rotation(lying, 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'Y'))
def basket(reed, x, y, z, r=.105, done=9, turn=0, seed=6):
    """A round basket half woven: wheel base, upright stakes, the weaver still hanging out."""
    g = random.Random(seed); o = []; N = 17; R_ = lambda q: r * (1 + .34 * q - .10 * q * q); H = .19
    for i in range(N):   # stakes: out over the base, up the side, ends uneven
        a = i / N * math.tau; c, s = math.cos(a), math.sin(a); top = H * g.uniform(.95, 1.22); lean = g.uniform(-.05, .05); w = V((-s, c, 0)); o.append(rope([V((c * .02, s * .02, .004)), V((c * r * .92, s * r * .92, .004)), V((c * r, s * r, .012))] + [V((c * R_(q), s * R_(q), .012 + (top - .012) * q)) + w * lean * q * q for q in (.35, .7, 1)], .0022, reed, 5))
    for k in range(9): q = .022 + k * (r - .024) / 8.5; M = 34; o.append(rope([(q * math.cos(t / M * math.tau), q * math.sin(t / M * math.tau), .004 + .0028 * (-1) ** (t + k)) for t in range(M)], .0036, reed, 5, True))
    for k in range(done):
        z0 = .014 + k * .0085; q = (z0 - .012) / (H - .012); M = 68; o.append(rope([((R_(q) + .0042 * math.cos(math.pi * (t / M * N + k))) * math.cos(t / M * math.tau), (R_(q) + .0042 * math.cos(math.pi * (t / M * N + k))) * math.sin(t / M * math.tau), z0) for t in range(M)], .0042, reed, 5, True))
    z0 = .014 + done * .0085; o.append(rope([((R_(.45) + .004) * math.cos(t * .19), (R_(.45) + .004) * math.sin(t * .19), z0 + .001 * t * .2) for t in range(9)] + [(r * 1.0 + .03 * t, r * 1.15 + .012 * t - .0012 * t * t, z0 - .006 * t * t * .35) for t in range(3, 8)], .0036, reed, 5)); return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z'))
def coil(reed, x, y, z, r=.13, n=7, seed=2, tilt=0, turn=0):
    """A hank of reed, tied twice."""
    g = random.Random(seed); o = []
    for i in range(n): M = 30; q, h, ph = r * g.uniform(.9, 1.06), g.uniform(.004, .024), g.random() * 6; o.append(rope([((q + .004 * math.sin(3 * t / M * math.tau + ph)) * math.cos(t / M * math.tau), (q + .004 * math.sin(2 * t / M * math.tau + ph)) * math.sin(t / M * math.tau) * .92, h + .004 * math.sin(2 * t / M * math.tau + ph)) for t in range(M)], .0030, reed, 5, True))
    for a in (.7, 3.6): c = V((r * .98 * math.cos(a), r * .90 * math.sin(a), .014)); e = V((math.cos(a), math.sin(a), 0)); o.append(rope([c + e * .019 * math.cos(t) + V((0, 0, .017 * math.sin(t))) for t in [k / 10 * math.tau for k in range(10)]], .0028, reed, 5, True, ref=(-math.sin(a), math.cos(a), 0)))
    return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X'))
def toothbrush(bone, bristle, x, y, z, turn=0, lean=.32):
    """Bone handle, slightly waisted, with a short block of bristles; stands in a mug."""
    o = [bar((-.0045, -.0022, 0), (.0045, .0022, .150), bone, .0018, 2), bar((-.0040, .0022, .112), (.0040, .0115, .146), bristle, .0012, 2)]
    for v in o[0].data.vertices: v.co.x *= 1 - .35 * math.exp(-((v.co.z - .100) / .016) ** 2)
    return put(o, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y'))
def case(leather, edge, brass, w=.56, h=.36, d=.17, straps=True):
    """A plain fibre suitcase standing on its long edge: seam, stitched corners, two straps, handle and locks."""
    k = 1 if straps else 0; b = box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), leather, .014); o = [b] + [bar((-w / 2 - .001, y - .0015, -.001), (w / 2 + .001, y + .0015, h + .001), edge, 0) for y in (d * .16,)]
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (0, 1): c = box((min(x * w / 2 * 1.003, x * (w / 2 - .05)), min(y * d / 2 * 1.012, y * (d / 2 - .04)), -.0012 if not z else h - .05), (max(x * w / 2 * 1.003, x * (w / 2 - .05)), max(y * d / 2 * 1.012, y * (d / 2 - .04)), .05 if not z else h + .0012), edge, .015); o.append(c)
        if k: o += [bar((x * w * .28 - .014, -d / 2 - .003, -.0015), (x * w * .28 + .014, d / 2 + .003, h + .003), edge, .001), bar((x * w * .28 - .019, -d / 2 - .006, h * .62), (x * w * .28 + .019, -d / 2 - .003, h * .62 + .034), brass, .001)]
        o += [bar((x * .10 - .013, d * .16 - .028, h), (x * .10 + .013, d * .16 + .016, h + .006), brass, .002), lathe([(.006, 0), (.010, .001), (.010, .005), (0, .006)], brass, (x * .066, -.012, h), 12)]
    o.append(rope([(-.066, -.012, h + .003), (-.062, -.012, h + .022), (-.045, -.012, h + .032), (0, -.012, h + .035), (.045, -.012, h + .032), (.062, -.012, h + .022), (.066, -.012, h + .003)], .0085, edge, 9, ref=(0, 1, 0))); return o
