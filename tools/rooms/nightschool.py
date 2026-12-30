"""1915: a one-room country schoolhouse in Laurens County, opened after dark for grown people. Kerosene lamps, a potbelly stove, a trace of moon.
Also holds the hand-made pieces (oil lamp, coat, books, stove wood) that tamassee.py and airbase.py borrow."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
from PIL import ImageDraw, ImageFont, ImageFilter
ART = f'{CACHE}/art'; os.makedirs(ART, exist_ok=True); FONTS = f'{ROOT}/assets/fonts'; rad = math.radians
SERIF, SCRIPT = f'{FONTS}/besley-latin-600-normal.woff2', f'{FONTS}/playwrite-us-trad-latin-400-normal.woff2'

def bar(lo, hi, material, b=.004, along=None, fine=.45):
    """A board like kit.box with a single chamfer: a third of the triangles, for the many slats and rails."""
    o = box(lo, hi, material, 0, along); w = min(b, .45 * min(q - p for p, q in zip(lo, hi))); o['fine'] = fine
    if w > 0: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w, segments=1, affect='EDGES', profile=.5, clamp_overlap=True); bm.to_mesh(o.data); bm.free(); boxuv(o, along)
    return o
def thrift(fine=.26, **by):
    """Pieces that nobody marked as delicate carry their light at wider points: keeps the room inside its triangle budget."""
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine'): o['fine'] = by.get(o.name.split('.')[0], fine)
# ---------- drawn surfaces ----------
def scanmap(tex, key, s):
    f = kit._files(tex); k = next(x for x in f if x.lower().startswith(tuple(key))); u = f[k]['1k']['jpg']['url']; return np.asarray(Image.open(kit._get(u, f'{CACHE}/ph/{tex}/{os.path.basename(u)}')).convert('RGB').resize((s, s), Image.LANCZOS), np.float32) / 255
def painted_boards(name, S=2048, tall=3.6, rail=.86, cream=(214, 200, 165), low=(104, 110, 86), seed=5):
    """One picture as tall as the wall, from a scan of painted boards: cream above, a drab dado below, smoke-yellowed towards the ceiling, scuffed where shoes and benches reach. Worn spots are rare."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(seed); n = 3; t = lambda a: np.tile(a, (n, n, 1))[:S, :S]; s = S // n + 1; d, nm, ro = t(scanmap('white_planks_clean', ('diffuse', 'col'), s)), t(scanmap('white_planks_clean', ('nor_gl',), s)), t(scanmap('white_planks_clean', ('arm',), s))
    l = d.mean(2); l = l / l.mean(); z = (1 - (np.arange(S) + .5) / S)[:, None] * tall; big, mid, fine = (ornament.noise(S, S, c, g, 5) for c in (2, 9, 120)); streak = np.asarray(Image.fromarray(g.random((10, S // 6), np.float32)).resize((S, S), Image.BICUBIC)) - .5
    up = (z > rail)[..., None]; c = np.where(up, np.array(cream, np.float32), np.array(low, np.float32)); smoke = np.clip((z - 1.7) / 1.9 + big * .5, 0, 1) ** 1.6; hand = np.clip(1 - np.abs(z - 1.15) / .5, 0, 1) * np.clip(mid * 1.6 + .1, 0, 1); grime = np.clip(1 - z / .5, 0, 1) ** 1.5
    c = c * (l ** 1.5 * (1 + big * .10 + mid * .05 + streak * .05))[..., None]; c *= 1 - smoke[..., None] * np.array([.24, .34, .52]); c *= 1 - hand[..., None] * np.array([.10, .13, .18]); c *= 1 - grime[..., None] * np.array([.38, .40, .42])
    scuff = np.clip((np.abs(ornament.noise(S, S, 26, g, 3)) * -9 + .42 + fine * .7) * np.clip(1.15 - z / rail, 0, 1) * np.clip(mid * 3 + .2, 0, 1) * 1.6, 0, .6)[..., None]; c = c * (1 - scuff) + np.array([128, 100, 72]) * scuff
    chip = np.clip((fine * 1.0 + mid * 1.0 + big * .3 - 1.16) * 6, 0, 1)[..., None]; c = c * (1 - chip) + np.array([120, 90, 62]) * chip
    ro[..., 1] = (ro[..., 1] * .95 + smoke * .05 - hand * .08 + chip[..., 0] * .2).clip(0, 1); ro[..., 2] = 0
    for k, a in (('d', c / 255), ('n', nm), ('r', ro)): Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).save(p[k])
    return p
def sheet(name, W, H, draw):
    p = f'{ART}/{name}.png'; im = Image.new('RGB', (W, H)); draw(im, ImageDraw.Draw(im)); im.save(p); return {'d': p}
def face(name, pts, material, coll='lm', flip=False):
    """A picture on a rectangle: pts run bottom left, bottom right, top right, top left as seen."""
    return obj(name, pts, [(0, 1, 2, 3)], material, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], coll=coll)
def chalkboard():
    def draw(im, d):
        W, H = im.size; g = np.random.default_rng(3); a = np.full((H, W, 3), (38, 40, 39), np.float32); a *= (1 + ornament.noise(1024, 1024, 3, g, 5)[:H, :W, None] * .22 if W <= 1024 else 1); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
        dust = Image.new('L', im.size); e = ImageDraw.Draw(dust); r = random.Random(4)
        for _ in range(70):
            x, y, s = r.random() * W, r.random() * H, r.uniform(.05, .13) * H; t = r.uniform(-.5, .5); e.line([(x, y), (x + r.uniform(.05, .22) * W, y + t * H * .2)], fill=r.randint(10, 34), width=int(s))
        dust = dust.filter(ImageFilter.GaussianBlur(14)); im.paste((205, 203, 194), mask=dust)
        ink = Image.new('L', im.size); e = ImageDraw.Draw(ink); f = ImageFont.truetype(SCRIPT, int(H * .088))
        for i, l in enumerate(('Aa   Bb   Cc   Dd   Ee   Ff   Gg   Hh   Ii', 'Jj   Kk   Ll   Mm   Nn   Oo   Pp   Qq   Rr', 'Ss   Tt   Uu   Vv   Ww   Xx   Yy   Zz')): e.text((W * .035, H * (.025 + i * .115)), l, font=f, fill=225)
        k = np.asarray(ink, np.float32) * (.45 + .75 * g.random((H, W))); k *= g.random((H, W)) > .13; im.paste((228, 226, 216), mask=Image.fromarray(k.clip(0, 235).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))
    return sheet('chalkboard3', 1024, 520, draw)
def letters():
    def draw(im, d):
        W, H = im.size; im.paste((30, 33, 31), (0, 0, W, H)); f = ImageFont.truetype(SCRIPT, int(H * .30)); n = 26
        for i in range(n): x = W * (i + .5) / n; s = chr(65 + i) + chr(97 + i); d.text((x, H * .50), s, font=f, fill=(240, 233, 210), anchor='mm'); d.line([(W * i / n, 0), (W * i / n, H)], fill=(62, 62, 56), width=2)
        for y in (.27, .73): d.line([(0, H * y), (W, H * y)], fill=(120, 116, 100), width=1)
    return sheet('letters4', 2048, 128, draw)
def dial():
    def draw(im, d):
        S = im.size[0]; g = np.random.default_rng(2); a = np.array((226, 214, 184), np.float32) * (1 + ornament.noise(S, S, 4, g, 5)[..., None] * .22); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8))); c = S / 2; k = (28, 24, 20)
        d.ellipse((S * .06, S * .06, S * .94, S * .94), outline=k, width=3); d.ellipse((S * .10, S * .10, S * .90, S * .90), outline=k, width=2)
        for i in range(60): t = math.tau * i / 60; r0, r1 = S * .40, S * .44; d.line([(c + r0 * math.sin(t), c - r0 * math.cos(t)), (c + r1 * math.sin(t), c - r1 * math.cos(t))], fill=k, width=5 if i % 5 == 0 else 2)
        f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', int(S * .105))
        for i, s in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
            t = Image.new('L', (S // 4, S // 4)); ImageDraw.Draw(t).text((S // 8, S // 8), s, font=f, fill=255, anchor='mm'); t = t.rotate(-30 * i, Image.BICUBIC); q = math.tau * i / 12; im.paste(k, (int(c + S * .325 * math.sin(q) - S / 8), int(c - S * .325 * math.cos(q) - S / 8)), t)
        for ang, r, w in ((rad(30 * 7 + 18), .20, 13), (rad(36 * 6), .33, 8)): d.line([(c - .05 * S * math.sin(ang), c + .05 * S * math.cos(ang)), (c + r * S * math.sin(ang), c - r * S * math.cos(ang))], fill=k, width=w)
        d.ellipse((c - 11, c - 11, c + 11, c + 11), fill=k)
    return sheet('dial1', 512, 512, draw)

# ---------- shared pieces ----------
def stock():
    """Materials the hand-made pieces need; call after start()."""
    m = {}
    m['iron'] = mat('cast iron', color=(.022, .021, .020), rough=.5, metal=.6); m['brass'] = mat('brass', color=(.62, .40, .16), rough=.34, metal=1.0); m['tin'] = mat('tin', color=(.62, .62, .60), rough=.27, metal=1.0); m['wick'] = mat('lamp glass', color=(.985, .985, .97), rough=.03, glass=True, double=True)
    m['font'] = mat('milk glass', color=(.34, .47, .36), rough=.10); m['page'] = mat('book page', color=(.70, .63, .48), rough=.92); m['ink'] = mat('ink', color=(.13, .115, .10), rough=.9); m['cloths'] = [mat('book red', 'brown_leather', .3, (.75, .28, .22), .95), mat('book green', 'brown_leather', .3, (.30, .55, .42), .95), mat('book blue', 'brown_leather', .3, (.30, .42, .62), .95), mat('book tan', 'brown_leather', .3, (1.5, 1.45, 1.35), .95)]; return m
def oil_lamp(m, x, y, z, k=1, watts=24, reflector=None, size=.04, glassfont=False):
    """Table lamp with a font, burner and chimney; the flame sits .27 k above the foot. Returns the flame's place."""
    f = m['font'] if glassfont else m['brass']; o = [lathe([(0, 0), (.062, 0), (.066, .008), (.062, .014), (.050, .021), (.036, .027), (.025, .036), (.019, .05), (.016, .066), (.018, .082), (.026, .094)], m['brass'], seg=32), lathe([(.022, .092), (.036, .101), (.050, .113), (.060, .128), (.066, .145), (.0665, .158), (.063, .172), (.055, .185), (.043, .194), (.030, .198), (.030, .206), (0, .206)], f, seg=32), lathe([(.026, .206), (.032, .212), (.032, .232), (.02, .238), (.012, .25), (0, .25)], m['brass'], seg=24), lathe([(.026, .236), (.034, .262), (.040, .285), (.036, .315), (.026, .345), (.022, .40), (.023, .455)], m['wick'], seg=24, coll='glass')]
    move(o, (x, y, z), 0, k); p = (x, y, z + .275 * k); lamp(p, watts, (1, .555, .245), .011, 'lamp', size * k); return p
def bracket_lamp(m, side, u, z, watts=15):
    """Kerosene lamp in a cast bracket with a fluted tin reflector behind the chimney."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); b = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; turn = math.atan2(n.y, n.x); o = [bar((0, -.02, -.10), (.012, .02, .08), m['iron'], .004)]
    o += [tube([(.01, 0, .05), (.06, 0, .035), (.13, 0, .0)], .006, m['iron'], 6), tube([(.01, 0, -.08), (.05, 0, -.075), (.09, 0, -.03), (.13, 0, 0)], .006, m['iron'], 6), tube([(.055, 0, .012), (.03, 0, -.005), (.035, 0, -.035), (.06, 0, -.03), (.055, 0, -.012)], .004, m['iron'], 6), lathe([(.0, -.006), (.056, -.006), (.062, .0), (.062, .022), (.056, .022), (.054, .004), (0, .004)], m['iron'], (.15, 0, 0), 24)]
    o += [lathe([(0, .005), (.045, .005), (.056, .03), (.056, .055), (.04, .078), (.026, .085), (0, .085)], m['tin'], (.15, 0, 0), 24), lathe([(.026, .085), (.032, .091), (.032, .108), (.02, .114), (0, .12)], m['brass'], (.15, 0, 0), 20), lathe([(.026, .112), (.034, .137), (.040, .16), (.036, .19), (.026, .22), (.022, .275), (.023, .33)], m['wick'], (.15, 0, 0), 24, 'glass')]
    r = lathe([(0, 0), (.02, .002), (.05, .008), (.085, .019), (.105, .029), (.108, .031), (.105, .031)], m['tin'], seg=48)
    for v in r.data.vertices:
        q = math.hypot(v.co.x, v.co.y)
        if .03 < q < .1: v.co.z += .0022 * math.cos(24 * math.atan2(v.co.y, v.co.x))
    r.matrix_basis = Matrix.Translation((.052, 0, .175)) @ Matrix.Rotation(rad(90), 4, 'Y'); o += [r, tube([(.05, 0, .10), (.045, 0, .14), (.05, 0, .175)], .003, m['iron'], 6), tube([(.10, 0, .02), (.075, 0, .04), (.05, 0, .10)], .003, m['iron'], 6)]
    at = b + V((0, 0, z)); move(o, at, turn); p = at + n * .15 + V((0, 0, .155)); lamp(p, watts, (1, .555, .245), .011, 'lamp', .038); return p
def open_book(m, x, y, z, turn=0, k=1, lines=15, cover=0):
    v, f, uv = [], [], []; n = 12
    for i in range(n + 1):
        t = i / n * 2 - 1; zz = .004 + .022 * (1 - abs(t) ** 2.2) - .015 * math.exp(-(t / .08) ** 2)
        for s in (-1, 1): v.append((t * .15, s * .105, zz)); uv.append((t * .25, s * .175))
    for i in range(n): a = 2 * i; f.append((a, a + 2, a + 3, a + 1))
    a = obj('pages', v, f, m['page'], True, [uv[k_] for q in f for k_ in q], 'vx'); a['fine'] = .05; o = [a, bar((-.16, -.115, 0), (.16, .115, .005), m['cloths'][cover], .002)]
    hz = lambda t: .004 + .022 * (1 - abs(t / .15) ** 2.2) - .015 * math.exp(-(t / .15 / .08) ** 2) + .0007
    for i in range(lines):
        for s in (-1, 1):
            q = -.075 + i * .150 / lines; e = .125 if (i * 7 + s) % 4 else .08; ts = [s * (.028 + (e - .028) * j / 3) for j in range(4)]; w = .0017; vv = [p for t in ts for p in ((t, q, hz(t)), (t, q + w, hz(t)))]; ff = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1)[::1 if s > 0 else -1] for j in range(3)]; l = obj('line', vv, ff, m['ink'], coll='vx'); o.append(l)
    return move(o, (x, y, z), turn, k)
def shut_book(m, x, y, z, w=.13, d=.19, h=.025, turn=0, cover=0):
    c = m['cloths'][cover % 4]; o = [bar((-w / 2, -d / 2, .002), (w / 2 - .004, d / 2, h - .002), m['page'], 0), bar((-w / 2, -d / 2 - .003, 0), (w / 2, d / 2 + .003, .0025), c, 0), bar((-w / 2, -d / 2 - .003, h - .0025), (w / 2, d / 2 + .003, h), c, .001), bar((-w / 2 - .003, -d / 2 - .003, 0), (-w / 2 + .001, d / 2 + .003, h), c, .001)]; return move(o, (x, y, z), turn)
def ribbon(pts, w, x0, x1, material, n=5, taper=1):
    """A flat casting bar following pts in the (y, z) plane, w wide, from x0 to x1."""
    P = [V((0, *p)) for p in pts]; Q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(n): t = j / n; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q.append(P[-1]); v, f = [], []; k = len(Q)
    for i, q in enumerate(Q):
        d = (Q[min(i + 1, k - 1)] - Q[max(i - 1, 0)]).normalized(); s = V((0, -d.z, d.y)) * w / 2 * (1 + (taper - 1) * i / (k - 1)); v += [(x0, *(q + s).yz), (x0, *(q - s).yz), (x1, *(q - s).yz), (x1, *(q + s).yz)]
    for i in range(k - 1):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; f.append((a, b, b + 4, a + 4))
    f += [(3, 2, 1, 0), tuple(range((k - 1) * 4, k * 4))]; o = obj('casting', v, f, material, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=rad(50)); return boxuv(o)
def spiral(cy, cz, r, a0, turns, n=9): return [(cy + r * (1 - .72 * i / (n - 1)) * math.cos(a0 + turns * math.tau * i / (n - 1)), cz + r * (1 - .72 * i / (n - 1)) * math.sin(a0 + turns * math.tau * i / (n - 1))) for i in range(n)]
def coat(side, u, z, material, long=.95, wide=.22, seed=1, sleeves=True, collar=None):
    """A coat hung by its loop from a peg: narrow at the collar, falling in deep folds."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); base = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); r = random.Random(seed); ph = [r.random() * 6 for _ in range(6)]; na, nz = 44, 20; v, uv, f = [], [], []; size = MATS[material.name][0]
    for j in range(nz + 1):
        q = j / nz; s = min(1, q / .16); s = math.sin(s * math.pi / 2) ** .8; W = .045 + (wide * .82 - .045) * s + wide * .25 * q; D = .04 + .055 * s + .035 * q; lean = .02 * math.sin(ph[5] + q * 2)
        for i in range(na + 1):
            a = i / na * math.tau; fold = 1 + (.05 + .20 * q) * math.sin(5 * a + ph[0] + .8 * q) * (.6 + .4 * math.sin(2 * a + ph[1])) + .09 * q * math.sin(11 * a + ph[2] + 1.5 * q); open_ = .05 * q * math.exp(-((a - math.pi / 2) / .12) ** 2); x = W * math.cos(a) * fold + lean; y = max(.012, .015 + D + D * math.sin(a) * fold * 1.05 - open_); v.append(base + t * x + n * (y + .02) + V((0, 0, z - long * q - .012 * math.sin(3 * a + ph[3]) * q))); uv.append((a * .16 / size, z - long * q / size))
    for j in range(nz):
        for i in range(na): a = j * (na + 1) + i; f.append((a, a + na + 1, a + na + 2, a + 1))
    flip = t.cross(n).z < 0; f = [q[::-1] for q in f] if flip else f; o = [obj('coat', v, f, material, True, [uv[k] for q in f for k in q], 'vx')]
    if sleeves:
        for s in (-1, 1): c = [base + t * (s * (wide * .66 + .03 * math.sin(k * 1.4 + ph[4]))) + n * (.075 + .03 * math.sin(k * .9 + s)) + V((0, 0, z - .13 - .14 * k)) for k in range(5)]; q = tube(c, .048, material, 10); o.append(q)
    c = [base + t * (.062 * math.cos(a)) + n * (.075 + .05 * math.sin(a)) + V((0, 0, z - .02 - .022 * math.sin(a))) for a in [k / 8 * math.tau for k in range(8)]]; o.append(tube(c, .017, collar or material, 8, closed=True)); return o
def hat(material, band, at, normal_turn, tilt=rad(72), crown=.105, brim=.07, wide=.088, seed=0):
    """Felt or straw hat; its crown points along +x before turning, brim tilted against the wall."""
    p = [(0, crown), (wide * .55, crown), (wide * .82, crown * .93), (wide * .92, crown * .75), (wide, crown * .2), (wide * 1.02, .004), (wide * 1.12, .0), (wide + brim * .6, .002), (wide + brim, .012), (wide + brim, .009), (wide + brim * .6, -.001), (wide, -.003)]
    h = lathe(p, material, seg=32); b = lathe([(wide * 1.03, .004), (wide * 1.03, .028), (wide * .99, .028)], band, seg=32)
    for o in (h, b):
        for v in o.data.vertices:
            x, y, z = v.co; q = math.hypot(x, y); v.co.x *= 1.16; v.co.y *= .97; v.co.z += (.018 * abs(y) / .15 * (q > wide * 1.03) * math.sin(q * 9)) - (.03 * math.exp(-(y / .03) ** 2) * (z > crown * .8)) + .006 * math.sin(3 * math.atan2(y, x) + seed)
        o.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(normal_turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y'); boxuv(o)
    return [h, b]
def split_log(m_bark, m_wood, r=.05, ln=.38, arc=math.pi, seed=0):
    q = random.Random(seed); n = 7; pts = [(0, 0)] + [(r * (1 + q.uniform(-.06, .06)) * math.cos(arc * i / n - arc / 2), r * (1 + q.uniform(-.06, .06)) * math.sin(arc * i / n - arc / 2)) for i in range(n + 1)]; k = len(pts); v = [(-ln / 2, *p) for p in pts] + [(ln / 2, *p) for p in pts]; bark = [(i, i + 1, i + 1 + k, i + k) for i in range(1, k - 1)]; wood = [(0, 1, 1 + k, k), (k - 1, 0, k, 2 * k - 1), tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))]; o = []
    for f, m in ((bark, m_bark), (wood, m_wood)): a = obj('log', v, f, m, coll='vx'); bm = bmesh.new(); bm.from_mesh(a.data); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bm.to_mesh(a.data); bm.free(); o.append(boxuv(a, 0))
    return o
def dome_patch(prof, a0, a1, z0, z1, off, material, na=8, nz=8):
    """A piece of plate that follows a turned body: prof(z) is the radius, a the angle, off how far it stands proud."""
    v = [(math.cos(a0 + (a1 - a0) * i / na) * (prof(z0 + (z1 - z0) * j / nz) + off), math.sin(a0 + (a1 - a0) * i / na) * (prof(z0 + (z1 - z0) * j / nz) + off), z0 + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(na + 1)]; f = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nz) for i in range(na)]; return boxuv(obj('plate', v, f, material, True, coll='vx'))
def potbelly(m, ember, at, turn, pipe_to=2.95, wall_x=1.05, k=1, watts=20):
    """Cast-iron potbelly stove, door on its +x side, pipe up and back into the wall behind (-x)."""
    I = m['iron']; P = [(.165, .20), (.20, .20), (.205, .215), (.19, .23), (.175, .30), (.18, .325), (.195, .335), (.195, .35), (.185, .36), (.20, .42), (.235, .52), (.245, .60), (.235, .68), (.20, .77), (.185, .80), (.20, .81), (.205, .825), (.195, .84), (.18, .85), (.175, .93), (.21, .945), (.215, .96), (.20, .975), (.13, .985), (.12, .99), (0, .99)]
    zs = [q[1] for q in P]; rr = lambda z: float(np.interp(z, zs, [q[0] for q in P])); o = [lathe(P, I, seg=44)]
    for i in range(22): a = i / 22 * math.tau; o += [] if abs((a + math.pi) % math.tau - math.pi) < .62 else [tube([(math.cos(a) * (rr(z) + .002), math.sin(a) * (rr(z) + .002), z) for z in (.37, .5, .62, .76)], .006, I, 4)]
    for s in range(4): a = rad(45 + 90 * s); c, d = math.cos(a), math.sin(a); o.append(tube([(c * .15, d * .15, .23), (c * .20, d * .20, .17), (c * .20, d * .20, .09), (c * .25, d * .25, .015)], .021, I, 8)); o.append(lathe([(0, 0), (.032, 0), (.03, .012), (.012, .02), (0, .02)], I, (c * .25, d * .25, 0), 14))
    # feed door with its frame, hinges, latch and a slotted draught
    o += [dome_patch(rr, -.50, .50, .43, .745, .012, I), dome_patch(rr, -.30, .30, .535, .665, .0135, ember, 8, 4)]
    for z0, z1, a0, a1 in ((.445, .535, -.44, .44), (.665, .73, -.44, .44), (.535, .665, -.44, -.30), (.535, .665, .30, .44)): o.append(dome_patch(rr, a0, a1, z0, z1, .022, I, 8, 3))
    for i in range(6): a = -.25 + i * .10; o.append(dome_patch(rr, a - .021, a + .021, .53, .67, .022, I, 1, 4))
    o.append(tube([((rr(z) + .02) * math.cos(a), (rr(z) + .02) * math.sin(a), z) for a, z in ((-.44, .45), (0, .445), (.44, .45), (.45, .6), (.44, .725), (0, .73), (-.44, .725), (-.45, .6))], .006, I, 6, closed=True))
    for z in (.47, .69): o.append(lathe([(0, -.03), (.011, -.03), (.011, .03), (0, .03)], I, ((rr(z) + .02) * math.cos(.52), (rr(z) + .02) * math.sin(.52), z), 10))
    o.append(tube([((rr(.6) + .02) * math.cos(-.5), (rr(.6) + .02) * math.sin(-.5), .62), ((rr(.6) + .05) * math.cos(-.52), (rr(.6) + .05) * math.sin(-.52), .60), ((rr(.6) + .055) * math.cos(-.52), (rr(.6) + .055) * math.sin(-.52), .54)], .007, m['tin'], 6))
    o += [bar((.15, -.10, .215), (.195, .10, .30), I, .004), bar((.19, -.02, .25), (.205, .02, .262), m['tin'], .003), bar((.17, -.15, .20), (.31, .15, .212), I, .005), tube([(.22, -.15, .345), (.27, 0, .345), (.22, .15, .345)], .008, m['tin'], 6)]
    # lid, pipe with crimped joints, elbow into the wall
    pr = .068; o += [lathe([(.125, .985), (.125, .998), (.08, 1.0), (.075, 1.03)], I, (0, 0, 0), 28), lathe([(0, 1.0), (.012, 1.0), (.007, 1.012), (.016, 1.03), (0, 1.04)], m['tin'], (.115, 0, -.005), 14)]; T_ = pipe_to; path = [(0, 0, 1.0), (0, 0, T_ - .16), (-.02, 0, T_ - .06), (-.06, 0, T_ - .02), (-.16, 0, T_), (-wall_x, 0, T_)]
    q = sheet_pipe(path, pr, m['pipe']); o.append(q)
    for z in (1.02, 1.48, 1.94, 2.4): o.append(lathe([(pr, -.012), (pr + .005, -.006), (pr + .005, .006), (pr, .012)], m['pipe'], (0, 0, z), 24))
    c = lathe([(pr, 0), (pr + .05, 0), (pr + .052, .006), (pr + .01, .014), (pr, .014)], m['tin'], seg=28); c.matrix_basis = Matrix.Translation((-wall_x + .001, 0, T_)) @ Matrix.Rotation(rad(90), 4, 'Y'); o.append(c); w = tube([(-wall_x * .55, 0, T_ + pr), (-wall_x * .55, 0, T_ + .7)], .0015, m['tin'], 4); o.append(w)
    move(o, at, turn, k); d = V((math.cos(turn), math.sin(turn), 0)); p = V(at) + d * .36 * k + V((0, 0, .58 * k)); lamp(p, watts, (1, .36, .09), .07, 'stove', 0); room['flames'].append({'p': three(V(at) + d * .27 * k + V((0, 0, .56 * k))), 'kind': 'stove', 'size': .16 * k}); return o
def sheet_pipe(path, r, material, seg=20):
    P = [V(p) for p in path]; v, f = [], []; ref = V((0, 1, 0))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = ref; b = d.cross(a); v += [p + (a * math.cos(t) + b * math.sin(t)) * r for t in [k / seg * math.tau for k in range(seg)]]
    for i in range(len(P) - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; f.append((a, a + seg, b + seg, b))
    o = obj('pipe', v, f, material, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return boxuv(o)
def pegs(m, wood, side, u0, u1, z, n):
    H, L = room['half'], room['len'] / 2; o = []; i_ = V(INTO[side]); at = lambda u, d, z_: {'L': (-H + d, u, z_), 'R': (H - d, u, z_), 'B': (u, L - d, z_), 'F': (u, -L + d, z_)}[side]; a, b = at(u0, 0, z - .05), at(u1, .022, z + .05); o.append(bar([min(a[k], b[k]) for k in range(3)], [max(a[k], b[k]) for k in range(3)], wood, .004))
    for k in range(n):
        u = u0 + (u1 - u0) * (k + .5) / n; p = lathe([(0, 0), (.011, 0), (.009, .02), (.007, .07), (.013, .09), (.015, .10), (.009, .112), (0, .114)], wood, seg=12); p.matrix_basis = Matrix.Translation(at(u, .02, z)) @ i_.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(rad(-12) * (1 if side != 'x' else 1), 4, 'X'); o.append(p)
    return o

# ---------- the schoolhouse ----------
def school_desk(m, wood, x, y, w=1.02, seat_up=False, turn=0):
    """Double desk of about 1900: a bench seat hinged to the front of each desk, slats on scrolled cast-iron standards. The pupil sits on the -y side."""
    I = m['iron']; o = []; h = w / 2
    for s in (-1, 1):
        x0 = s * (h - .075) - .008; x1 = x0 + .016; r = lambda p, wd=.022, n=3, tp=1: o.append(ribbon(p, wd, x0, x1, I, n, tp))
        r([(.41, .012), (.36, .10), (.25, .22), (.215, .36), (.205, .50), (.225, .62), (.285, .815)], .026); r([(-.03, .012), (.03, .09), (.14, .19), (.205, .30)], .024); r([(.205, .47), (.10, .535), (-.03, .60), (-.17, .695)], .022, 3, .8); r([(-.175, .700), (.19, .738)], .02, 1); r([(.205, .30), (.29, .345), (.42, .375), (.57, .383)], .022, 3, .8); r([(-.11, .572), (.21, .572)], .014, 1)
        r(spiral(.19, .105, .062, rad(80), 1.25), .012, 2, .7); r(spiral(.11, .635, .05, rad(200), -1.2), .011, 2, .7); r(spiral(.32, .29, .036, rad(100), -1.1, 8), .010, 2, .7)
        for fy in (-.03, .41): o.append(bar((x0 - .014, fy - .035, 0), (x1 + .014, fy + .035, .014), I, .004))
    # sloping top with a flat pen ledge, book box under it
    top = bar((-h, -.20, -.011), (h, .20, .011), wood, .005, 0); top['fine'] = .13; top.matrix_basis = Matrix.Translation((0, 0, .745)) @ Matrix.Rotation(rad(5.7), 4, 'X') ; o.append(top); boxuv(top, 0); o.append(bar((-h + .09, -.10, .578), (h - .09, .195, .588), wood, 0, 0)); o.append(bar((-h + .08, .195, .575), (h - .08, .207, .74), wood, .002, 0))
    for sx in (-1, 1): o.append(lathe([(0, 0), (.024, 0), (.024, .004), (.017, .006), (0, .0065)], I, (sx * h * .45, .155, .7715), 14))
    for i in range(3): z = .475 + i * .115; a = bar((-h + .02, -.008, -.047), (h - .02, .008, .047), wood, .004, 0); a.matrix_basis = Matrix.Translation((0, .222 + .04 * i * .75 + (.012 if i == 2 else 0), z + .02)) @ Matrix.Rotation(rad(-9 - 5 * i), 4, 'X'); o.append(a)
    b = []
    for i in range(5): q = i / 4; b.append(bar((-h + .02, .265 + i * .064, .392 + .012 * (2 * q - 1) ** 2), (h - .02, .265 + i * .064 + .055, .410 + .012 * (2 * q - 1) ** 2), wood, .004, 0))
    if seat_up:
        for a in b: a.matrix_basis = Matrix.Translation((0, .27, .40)) @ Matrix.Rotation(rad(68), 4, 'X') @ Matrix.Translation((0, -.27, -.40)) @ a.matrix_basis
    o += b; move(o, (x, y, 0), turn); return o
def desk_copy(m, wood, x, y, seat_up, turn, store={}):
    """Desks are cast from one pattern: build it once, copy it, shift the grain."""
    if seat_up not in store: store[seat_up] = school_desk(m, wood, 0, 0, seat_up=seat_up); bpy.context.view_layer.update(); src = store[seat_up]; first = True
    else: src = store[seat_up]; first = False
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z'); o = []
    if first: store[seat_up] = [(q.data.copy(), q.matrix_basis.copy(), dict(q.items())) for q in src]; [setattr(q, 'matrix_basis', M @ q.matrix_basis) for q in src]; return src
    for me, b, pr in src:
        me = me.copy(); q = bpy.data.objects.new('desk', me); bpy.context.scene.collection.objects.link(q); q.matrix_basis = M @ b; [q.__setitem__(k, v) for k, v in pr.items() if k in ('bake', 'fine')]; u = me.uv_layers['uv'].data; a = np.empty(len(u) * 2, np.float32); u.foreach_get('uv', a); a = a.reshape(-1, 2) + [R.random(), R.random()]; u.foreach_set('uv', a.astype(np.float32).ravel()); o.append(q)
    return o
def slate(x, y, z, turn, frame, stone):
    s = bar((-.12, -.085, .003), (.12, .085, .007), stone, 0); s['fine'] = .06; o = [s] + [bar(a, b, frame, .003) for a, b in (((-.145, -.11, 0), (.145, -.085, .011)), ((-.145, .085, 0), (.145, .11, .011)), ((-.145, -.085, 0), (-.12, .085, .011)), ((.12, -.085, 0), (.145, .085, .011)))]; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(5.7), 4, 'X') @ Matrix.Rotation(turn, 4, 'Z')
    for q in o: q.matrix_basis = M @ q.matrix_basis
    return o
def tiny_school(m, white, shingle, lit, earth, brick, at, turn, k=1):
    """Model of a weatherboarded schoolhouse with lamplight in its windows, about 1:16."""
    o = []; W, L, H = .19, .27, .215; peak = .16; o += [bar((-.40, -.44, -.028), (.40, .44, 0), m['cloths'][3], .004, 1), bar((-.385, -.425, 0), (.385, .425, .006), earth, .003, 1)]; z0 = .035
    for sx in (-1, 1):
        for sy in (-1, -.33, .33, 1): o.append(bar((sx * (W - .015) - .013, sy * (L - .015) - .013, .004), (sx * (W - .015) + .013, sy * (L - .015) + .013, z0), brick, .001))
    def board(p, q, n): o.append(boxuv(obj('board', [p[0] + n * .0, p[1] + n * .0, p[1] + n * .0 + V((0, 0, .001)), p[0] + V((0, 0, .001))], [(0, 1, 2, 3)], white, coll='vx')))
    n = 15; h = H / n
    for s, hx, hy in ((0, L, W), (1, W, L)):       # long walls, then gable walls
        for sg in (-1, 1):
            zz = H if not s else H + peak
            for i in range(int(zz / h)):
                z = z0 + i * h; f = 1 if z - z0 < H else max(0, 1 - (z - z0 - H + h) / peak)
                if f <= .02: continue
                a, b, c = (hx * f), hy, .004
                p = [(-a, b + c, z), (a, b + c, z), (a, b, z + h + .001), (-a, b, z + h + .001), (-a, b, z), (a, b, z)]; p = [(sg * y, x * (-sg), z_) if not s else (x * -1 * sg, sg * y, z_) for x, y, z_ in p]; g = obj('weatherboard', p, [(0, 1, 2, 3), (4, 5, 1, 0)], white, coll='vx'); bm = bmesh.new(); bm.from_mesh(g.data); [x.normal_update() for x in bm.faces]; bad = [x for x in bm.faces if x.normal.dot(V((sg, 0, 0) if not s else (0, sg, 0))) < 0 and abs(x.normal.z) < .8]; bmesh.ops.reverse_faces(bm, faces=bad); bm.to_mesh(g.data); bm.free(); o.append(boxuv(g))
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(bar((sx * W - .007, sy * L - .007, z0), (sx * W + .007, sy * L + .007, z0 + H), white, .001))
    def pane(cx, cy, cz, w, hh, along, sg):
        t = .006; f = lambda a0, a1, c0, c1, d0, d1, mt: o.append(bar((cx + a0, min(cy + sg * d0, cy + sg * d1), cz + c0), (cx + a1, max(cy + sg * d0, cy + sg * d1), cz + c1), mt, 0) if along == 'x' else bar((min(cx + sg * d0, cx + sg * d1), cy + a0, cz + c0), (max(cx + sg * d0, cx + sg * d1), cy + a1, cz + c1), mt, 0))
        f(-w / 2, w / 2, 0, hh, -.002, .005, lit); f(-w / 2 - .008, -w / 2, -.004, hh + .008, 0, .010, white); f(w / 2, w / 2 + .008, -.004, hh + .008, 0, .010, white); f(-w / 2, w / 2, hh, hh + .009, 0, .011, white); f(-w / 2 - .012, w / 2 + .012, -.008, 0, 0, .014, white); f(-w / 2, w / 2, hh / 2 - .002, hh / 2 + .002, .005, .009, white)
        for q in (-w / 6, w / 6): f(q - .001, q + .001, 0, hh, .005, .008, white)
        for q in (.25, .75): f(-w / 2, w / 2, hh * q - .001, hh * q + .001, .005, .008, white)
    for sg in (-1, 1):
        for cy in (-.17, 0, .17): pane(sg * W, cy, z0 + .07, .062, .105, 'y', sg)
    for q in (-.115, .115): pane(q, -L, z0 + .07, .055, .10, 'x', -1)
    o += [bar((-.032, -L - .008, z0), (.032, -L, z0 + .145), m['cloths'][1], .001), bar((-.04, -L - .010, z0), (-.032, -L, z0 + .153), white, 0), bar((.032, -L - .010, z0), (.04, -L, z0 + .153), white, 0), bar((-.04, -L - .011, z0 + .145), (.04, -L, z0 + .154), white, 0), bar((-.055, -L - .05, .006), (.055, -L, z0 - .002), white, .001), bar((-.055, -L - .08, .006), (.055, -L - .05, z0 * .55), white, .001)]
    sl = math.atan2(peak, W); ln = math.hypot(W, peak) + .035; rows = 13
    for sg in (-1, 1):
        for i in range(rows):
            a, b = i / rows * ln, (i + 1.25) / rows * ln
            for j in range(12):
                y0 = -L - .03 + j * (2 * L + .06) / 12 + (.012 if i % 2 else 0); q = bar((a, y0 + .0008, 0), (b, y0 + (2 * L + .06) / 12 - .0008, .003), shingle, 0, 0); q.matrix_basis = Matrix.Translation((0, 0, z0 + H + peak + .006)) @ Matrix.Rotation(0 if sg > 0 else math.pi, 4, 'Z') @ Matrix.Rotation(sl, 4, 'Y') @ Matrix.Translation((0, 0, .002)) @ Matrix.Rotation(rad(-1.2), 4, 'Y'); o.append(q)
        q = bar((0, -L - .028, -.007), (ln, L + .028, -.001), white, 0, 1); q.matrix_basis = Matrix.Translation((0, 0, z0 + H + peak + .006)) @ Matrix.Rotation(0 if sg > 0 else math.pi, 4, 'Z') @ Matrix.Rotation(sl, 4, 'Y'); o.append(q)
    o.append(bar((-.03, .12, z0 + H + peak - .06), (.03, .175, z0 + H + peak + .09), brick, .001)); zb = z0 + H + peak - .02; o.append(bar((-.05, -.23, zb), (.05, -.13, zb + .055), white, .001))
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(bar((sx * .042 - .005, -.18 + sy * .042 - .005, zb + .055), (sx * .042 + .005, -.18 + sy * .042 + .005, zb + .125), white, 0))
    o.append(lathe([(.078, 0), (.074, .004), (.03, .05), (0, .085)], shingle, (0, -.18, zb + .125), 4)); o.append(lathe([(0, .036), (.01, .034), (.014, .015), (.02, 0), (.017, 0), (0, .03)], m['brass'], (0, -.18, zb + .075), 14)); move(o, at, turn, k); return o

def build():
    start('nightschool', 7.2, 9.6, 3.6, ambience='schoolnight', exposure=2.4); H, L, T = 3.6, 4.8, 3.6; m = stock()
    sky('kloppenheim_02', .22, turn=rad(180), view_exposure=.55, tint=(.42, .60, 1)); sun((.78, -.48, -.52), .6, (.42, .60, 1), .6, .5)
    wallm = mat('painted boards', files=painted_boards("painted boards2"), size=3.6, res=2048, nscale=1.2); dado = wallm; ceil = mat('ceiling pine', 'wooden_planks', 1.7, (.80, .62, .42), 1, grain='u', nscale=1.2)
    trimm = mat('trim paint', 'white_planks_clean', 1.1, (.36, .385, .30), .8, nscale=.25); floor = mat('pine floor', 'wood_floor_worn', 1.75, (.44, .41, .38), .95, grain='u', res=2048, nscale=1.3); pine = mat('old pine', 'wood_table_worn', 1.3, (.95, .85, .72), .85, grain='u', nscale=.8); desk = mat('school desk wood', 'wood_table_worn', .9, (1.05, .92, .80), .72, grain='u', nscale=.7); oak = mat('dark oak', 'lacquered_cherry_wood', 1.2, (2.0, 1.55, 1.2), .7, grain='u', nscale=.6)
    import nightschool_things as T_; glass = mat('window glass', color=(.95, .97, .96), rough=.02, glass=True); m['pipe'] = mat('stove pipe', 'rusty_metal_02', .9, (.055, .05, .048), .75, metal=0, nscale=.4); ember = mat('ember', color=(.05, .02, .01), rough=.9, emissive=(1.7, .27, .03)); stone = mat('slate', color=(.030, .032, .034), rough=.55); m['felthat'] = mat('grey felt', 'poly_wool_herringbone', .2, (.30, .25, .20), 1, nscale=.3); wool = mat('dark wool', 'poly_wool_herringbone', .30, (.16, .15, .15), 1, thin=.01); brown = mat('brown wool', 'poly_wool_herringbone', .30, (.36, .22, .13), 1, thin=.01); m['shawl2'] = shawl = mat('shawl', files=T_.plaid(), size=.30, rough=1, thin=.05, res=512); m['band'] = felt = mat('felt', color=(.045, .036, .03), rough=.95); m['straw'] = straw = mat('straw', 'hessian_230', .16, (1.25, 1.1, .72), 1, nscale=.8); bark = mat('bark', 'pine_bark', .4, (.6, .52, .46), 1); m['cleft'] = cleft = mat('split wood', 'raw_plank_wall', .8, (.72, .58, .42), 1, grain='u'); enamel = mat('enamel', color=(.70, .70, .66), rough=.18)
    m.update(pine=pine, oak=oak, stone=stone); T_.stuff(m)
    # shell: matchboarded walls over a darker dado, one plank ceiling
    ww, z0, z1 = .98, .92, 2.98; wy = (-2.95, .0, 2.95); WH = .86; door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); holes = {s: [window(s, y, ww, z0, z1, trimm, glass, cols=3, rows=2, deep=.17) for y in wy] for s in 'LR'}
    slab(0, floor, along=1); slab(T, ceil, up=False, along=0)
    for s in 'LRFB': h = holes.get(s, [door]); wall(s, wallm, WH, None, h); wall(s, dado, 0, WH, h)
    beyond('F', (.30, .22, .15), .05); beyond('B', (.30, .22, .15), .05); gl = [(s, y - ww / 2 - .16, y + ww / 2 + .16) for s in 'LR' for y in wy]
    trim([(0, 0), (.02, 0), (.02, .13), (.014, .142), (0, .142)], trimm, 0); trim([(0, -.055), (.012, -.055), (.012, -.012), (.03, -.012), (.034, 0), (.03, .012), (0, .012)], trimm, WH, gaps=gl); trim([(0, -.075), (.018, -.075), (.02, -.06), (.04, -.02), (.055, -.015), (.055, 0)], trimm, T, doors=False)
    doorway('F', trimm, floor=floor); doorway('B', trimm, floor=floor)
    for s in 'LR':
        for y in wy:
            for q in (-1, 1): a, b = sorted((y + q * (ww / 2 + .002), y + q * (ww / 2 + .165))); bar((-H if s == 'L' else H - .036, a, z0 - .155), (-H + .036 if s == 'L' else H, b, z0 - .034), trimm, .004, 1)
    # blackboard with alphabet and eraser rail, left of the far door
    bx0, bx1, bz0, bz1 = -3.36, -1.02, 1.0, 2.18; y_ = L - .03; board = mat('blackboard', files=chalkboard(), size=1, rough=.62); face('blackboard', [(bx0, y_, bz0), (bx1, y_, bz0), (bx1, y_, bz1), (bx0, y_, bz1)], board); moulding('B', bx0, bx1, bz0, bz1, [(0, 0), (0, .034), (.006, .042), (.05, .042), (.062, .034), (.066, .0)], oak, outside=True)
    bar((bx0 - .02, L - .125, bz0 - .075), (bx1 + .02, L - .04, bz0 - .058), oak, .004, 0); bar((bx0 - .02, L - .13, bz0 - .075), (bx1 + .02, L - .12, bz0 - .045), oak, .003, 0)
    for i in range(7): x = bx0 + .5 + R.random() * 1.6; c = lathe([(0, 0), (.0055, 0), (.0055, R.uniform(.025, .07)), (0, .07)], enamel, seg=6); c.matrix_basis = Matrix.Translation((x, L - .085 + R.uniform(-.02, .02), bz0 - .052)) @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'Y')
    for x, t in ((bx0 + .32, .1), (bx1 - .35, -.2)): move([bar((-.065, -.022, .014), (.065, .022, .034), oak, .003), bar((-.062, -.02, 0), (.062, .02, .014), felt, .002)], (x, L - .085, bz0 - .058), t)
    strip = mat('letter cards', files=letters(), size=1, rough=.8, res=2048); face('letters', [(bx0, L - .012, 2.36), (bx1, L - .012, 2.36), (bx1, L - .012, 2.36 + .146), (bx0, L - .012, 2.36 + .146)], strip)
    anchor('board', (-2.19, y_ - .001, 1.40), (0, -1, 0), 2.24, .76, view=(-1.75, 2.35, 1.58), to=(-2.05, L, 1.52))
    # clock over the door
    cz, cr = 2.92, .215; ring8 = lambda r, y: [(r * math.sin(rad(22.5 + 45 * i)), y, cz + r * math.cos(rad(22.5 + 45 * i))) for i in range(8)]
    sweep(ring8(cr, L), [(0, 0), (0, .075), (-.012, .085), (-.045, .08), (-.052, .065), (-.054, .04)], oak, up=(0, -1, 0), closed=True, side=1); dl = mat('clock dial', files=dial(), size=1, rough=.5); r_ = .172; n = 40; v = [(r_ * math.cos(math.tau * i / n), L - .042, cz + r_ * math.sin(math.tau * i / n)) for i in range(n)]; obj('dial', v, [tuple(range(n))], dl, uvs=[(.5 + .5 * math.cos(math.tau * i / n), .5 + .5 * math.sin(math.tau * i / n)) for i in range(n)], coll='lm')
    bz = lathe([(.170, 0), (.176, .010), (.168, .014), (.163, .004)], m['brass'], seg=40); bz.matrix_basis = Matrix.Translation((0, L - .044, cz)) @ Matrix.Rotation(rad(90), 4, 'X'); bar((-.088, L - .07, 2.55), (.088, L, 2.72), oak, .008, 2); bar((-.062, L - .073, 2.575), (.062, L - .069, 2.70), felt, 0); pd = lathe([(0, 0), (.026, .001), (.022, .006), (0, .008)], m['brass'], seg=20); pd.matrix_basis = Matrix.Translation((0, L - .074, 2.62)) @ Matrix.Rotation(rad(90), 4, 'X')
    # photograph of a one-room school, over the model
    board_ = mat('mount board', 'white_plaster_02', .8, (1.15, 1.08, .92), 1, nscale=.15); framed('rural', 'nightschoolPupils', 'B', 2.15, 2.0, oak, board_, w=1.06, border=.055)
    # who came, and where: photographs between the windows, the county map behind the teacher, the newspaper that carried the news
    framed('quitting', 'nightschoolHome', 'L', -1.64, 1.82, oak, board_, w=.94, border=.055); framed('millhands', 'nightschoolMill', 'L', 1.64, 1.82, oak, board_, w=.96, border=.055)
    framed('farmwork', 'nightschoolField', 'R', 4.16, 1.96, oak, board_, w=.86, border=.05); framed('report', 'nightschoolPaper', 'R', -1.66, 1.80, oak, board_, h=1.0, border=.04); T_.wall_map('county', 'nightschoolMap', 'L', 4.12, 1.90, .98, m)
    # wall lamps between the windows
    for s, y in (('L', -.80), ('L', .80), ('R', -.82)): bracket_lamp(m, s, y, 1.72, 15)
    bracket_lamp(m, 'F', -1.05, 1.75, 14); bracket_lamp(m, 'F', 1.02, 1.75, 13)
    # stove on its zinc
    sx, sy = 2.42, 1.48; bar((sx - .62, sy - .52, .0), (sx + .5, sy + .52, .006), m['pipe'], .002); potbelly(m, ember, (sx, sy, .006), math.pi, 2.86, H - sx, 1, 17); solid(sx - .45, sy - .4, H, sy + .4)
    # split wood in a box by the wall
    bx, by = 3.1, 2.25
    for a, b in (((-.33, -.24, 0), (.33, -.215, .30)), ((-.33, .215, 0), (.33, .24, .30)), ((-.33, -.215, 0), (-.305, .215, .30)), ((.305, -.215, 0), (.33, .215, .30)), ((-.305, -.215, 0), (.305, .215, .02))): move([bar(a, b, pine, .003)], (bx, by, 0), rad(90))
    for i in range(17):
        a = split_log(bark, cleft, R.uniform(.045, .07), R.uniform(.42, .56), R.choice((math.pi, 2.0, 1.6)), i); lay = i // 5; M = Matrix.Translation((bx - .16 + (i % 5) * .08 + R.uniform(-.01, .01), by + R.uniform(-.03, .03), .07 + lay * .078)) @ Matrix.Rotation(rad(90) + R.uniform(-.09, .09), 4, 'Z') @ Matrix.Rotation(R.random() * 6, 4, 'X')
        for q in a: q.matrix_basis = M @ q.matrix_basis
    solid(bx - .28, by - .36, H, by + .36)
    # the pupils' desks
    rows = [-2.75, -1.88, -1.01, -.14, .73]; k = 0; lampspots = {(1, 3), (0, 1)}
    for ci, (cx, rr) in enumerate(((-1.36, rows), (-2.72, rows), (1.36, rows[:5]), (2.72, rows[:3]))):
        for ri, ry in enumerate(rr):
            jx, jy = R.uniform(-.015, .015), R.uniform(-.02, .02); desk_copy(m, desk, cx + jx, ry + jy, (ci, ri) in ((0, 4), (2, 0), (3, 1), (1, 4)), R.uniform(-.012, .012)); top = lambda dx, dy: (cx + jx + dx, ry + jy + dy, .757 + dy * .0998)
            on_desk(T_, m, ci, ri, lambda dx, dy, t=0: Matrix.Translation(top(dx, dy)) @ T_.TILT @ Matrix.Rotation(t, 4, 'Z'), k); k += 1
            for i in range(R.randrange(3)): shut_book(m, cx + R.uniform(-.3, .3), ry + .02, .589, .13, .18, R.uniform(.016, .03), R.uniform(-.2, .2) + rad(90), R.randrange(4))
    for x0, x1, y1 in ((-3.25, -.84, 1.32), (.84, 1.90, 1.32), (1.9, 3.25, -.40)): solid(x0, -2.98, x1, y1)
    for x, y in ((-1.36 + .30, -1.01), (1.36 - .28, -.14), (-2.72 - .1, .73), (1.36 - .02, -2.75)): oil_lamp(m, x, y + .06, .765, .92, 13, size=.042, glassfont=True)
    anchor('class', (-1.36, -.6, .8), (1, 0, 0), 1.2, .8, view=(.35, -2.65, 1.5), to=(-1.75, .1, .72), hit=(2.6, 1.0, 4.2))
    # teacher's table and chair
    tx, ty = -2.05, 3.55; scan('small_wooden_table_01', (tx, ty, 0), 0, 1.436, None, tint=(.72, .56, .44)); solid(tx - .75, ty - .45, tx + .75, ty + .95); return_table(m, tx, ty); scan('painted_wooden_chair_02', (tx + .97, ty + .30, 0), rad(180 - 48), 1, 7000, tint=(.42, .25, .15))
    # model schoolhouse on a table under the photograph
    Y0 = -L; white = mat('white paint', 'white_planks_clean', .5, (1.15, 1.12, 1.02), .8, nscale=.2); sh = mat('shingles', 'rough_wood', .16, (.62, .52, .42), 1, grain='v'); lit = mat('lit windows', color=(.9, .6, .3), rough=.4, emissive=(5.5, 2.5, .62)); earth = mat('model ground', 'brown_mud_leaves_01', .5, (.75, .72, .55), 1); brick = mat('model brick', 'red_brick_03', .3, (.9, .8, .75), 1)
    mx, my = 2.3, 4.12; tiny_school(m, white, sh, lit, earth, brick, (mx, my, .79), rad(28), .98)
    bar((mx - .56, my - .44, .73), (mx + .56, my + .44, .762), pine, .006, 0); bar((mx - .50, my - .38, .63), (mx + .50, my + .38, .73), pine, .003, 0)
    for a in (-1, 1):
        for b in (-1, 1): bar((mx + a * .47 - .03, my + b * .35 - .03, 0), (mx + a * .47 + .03, my + b * .35 + .03, .64), pine, .005, 2)
    solid(mx - .6, my - .5, mx + .6, L)
    # the stereopticon that drew the first audience, on a table of its own
    T_.table(m, 2.48, 3.28, -.12, .60); sl = T_.stereopticon((2.92, .36, .74), rad(148), m); T_.slide_box(Matrix.Translation((2.80, .03, .74)) @ Matrix.Rotation(rad(12), 4, 'Z'), m, sl); solid(2.44, -.16, 3.32, .64); oil_lamp(m, 3.13, .0, .74, .86, 10, size=.04)
    anchor('stereopticon', (2.88, .24, .90), (-.8, -.6, 0), .8, .5, view=(2.02, -.62, 1.36), to=(2.88, .26, .86), hit=(.85, .5, .75))
    # by the stove: tools, kindling; mud from the door up the aisle
    T_.stove_tools(m, 3.38, .98, H); T_.kindling((2.62, 2.30, 0), rad(78), m)
    for i in range(13): T_.boot_print(.13 * (-1) ** i + .10 * math.sin(i * .5) + (.0 if i < 9 else .035 * (i - 9)), -4.55 + i * .36, rad(-4 + 6 * math.sin(i * 1.7)), (-1) ** i, m['mud'], i)
    for i in range(5): T_.boot_print(-.62 - i * .30, -4.05 + .11 * (-1) ** i - .05 * i, rad(80 + 5 * math.sin(i * 2)), (-1) ** i, m['mud'], 40 + i)
    # dinner pails on a shelf over the water bench
    bar((1.28, Y0, 1.700), (2.72, Y0 + .24, 1.722), pine, .004, 0)
    for x in (1.45, 2.55): bar((x - .012, Y0, 1.50), (x + .012, Y0 + .022, 1.70), pine, .002, 2); tube([(x, Y0 + .012, 1.515), (x, Y0 + .10, 1.60), (x, Y0 + .20, 1.698)], .009, m['iron'], 6)
    for x, y, t, kd, k_, mt in ((1.42, .12, .4, 0, 1, 'tin'), (1.62, .11, 1.9, 1, 1.05, 'cedar'), (1.86, .125, -.3, 0, .92, 'tin'), (2.20, .11, .9, 1, 1, 'tin'), (2.40, .13, 2.2, 0, 1.06, 'black'), (2.60, .10, .1, 1, .95, 'tin')): T_.pail((x, Y0 + y, 1.722), m, t, k_, kd, mt)
    anchor('model', (mx, my, 1.0), (-.45, -.9, 0), .95, .75, view=(1.15, 2.72, 1.42), to=(mx, my, 1.0), hit=(1.0, .75, 1.0)); bracket_lamp(m, 'B', .90 + .20, 1.62, 13)
    # coats and hats by the entry, water bench on the other side
    pegs(m, pine, 'F', -3.3, -1.45, 1.72, 7); at = lambda i: -3.3 + 1.85 * (i + .5) / 7; Y = -L
    T_.hung_coat(at(0), 1.735, wool, m, .96, .222, 5); T_.hung_coat(at(2), 1.735, brown, m, .86, .22, 8, .54, button='oak'); coat('F', at(4), 1.69, shawl, .74, .17, 5, sleeves=False); T_.hung_coat(at(6), 1.735, wool, m, .90, .225, 11)
    for i, mt, s in ((1, straw, 1), (3, felt, 2), (5, straw, 4)): hat(mt, felt, (at(i), Y + .075, 1.665), rad(90), rad(78), seed=s, brim=.085 if mt is straw else .06)
    ln_ = scan('Lantern_01', (-3.2, Y + .30, 0), .5, 1, 3000)
    for x, y, t in ((-2.62, Y + .24, 1.7), (-.96, -1.52, .4)): again(ln_, (-3.2, Y + .30, 0), (x, y, 0), t)
    wx0, wx1 = 1.15, 2.75; bar((wx0, Y + .06, .52), (wx1, Y + .44, .552), pine, .005, 0)
    for x in (wx0 + .10, wx1 - .13): bar((x, Y + .09, 0), (x + .03, Y + .41, .52), pine, .004, 2)
    bar((wx0 + .1, Y + .235, .16), (wx1 - .1, Y + .265, .24), pine, .004, 0); solid(wx0, -L, wx1, Y + .48)
    scan('wooden_bucket_01', (1.55, Y + .26, .552), .4, .8, 3200); dip = [lathe([(0, -.04), (.035, -.036), (.05, -.012), (.054, .014), (.051, .014), (.047, -.010), (0, -.034)], enamel, seg=22), tube([(.052, 0, .008), (.10, 0, .05), (.17, 0, .13), (.21, 0, .16), (.235, 0, .145)], .005, enamel, 6)]; move(dip, (1.97, Y + .20, .594), .5)
    lathe([(0, 0), (.10, 0), (.115, .008), (.165, .075), (.185, .082), (.185, .086), (.162, .080), (.112, .013), (0, .006)], enamel, (2.38, Y + .25, .552), 40)
    bar((1.42, Y, 1.36), (2.62, Y + .02, 1.44), pine, .004, 0)
    for x in (1.6, 2.0, 2.4): tube([(x, Y + .02, 1.40), (x, Y + .055, 1.392), (x, Y + .07, 1.41)], .004, m['iron'], 6)
    linen = mat('towel', 'rough_linen', .4, (1.5, 1.05, .62), 1, thin=.12); cloth('F', 2.4, .24, .84, 1.40, linen, 3, .018, .055, .9)
    scan("wooden_broom", (3.28, Y + .16, 0), 0, 1, 1400)
    room['stand'] = {'p': [0, 3.85], 'yaw': 0}
    thrift(sweep=.45, box=.6, tube=.3, small_wooden_table_01=.5, wooden_bucket_01=.4, Lantern_01=.4, wooden_broom=.5)
    finish({'enter': ((0, -4.35, 1.62), (-.1, 1, 1.32), 74), 'class': ((.35, -2.65, 1.5), (-1.75, .1, .72), 62), 'model': ((1.15, 2.72, 1.42), (2.3, 4.12, 1.12), 58), 'stove': ((.2, .1, 1.5), (3.0, 1.75, 1.15), 64), 'board': ((-.2, 1.3, 1.6), (-2.3, 4.8, 1.35), 66), 'back': ((.3, 2.3, 1.6), (-.3, -4.8, 1.2), 74), 'desk': ((-.55, -1.75, 1.25), (-1.4, -.9, .7), 50), 'stereo': ((2.02, -.62, 1.36), (2.88, .26, .86), 52), 'near': ((-1.0, -3.05, 1.2), (-1.36, -2.5, .72), 60), 'left': ((1.2, .2, 1.6), (-3.6, .5, 1.5), 74), 'right': ((-.6, -2.4, 1.6), (3.6, -1.2, 1.4), 74), 'pails': ((1.6, -2.9, 1.6), (1.95, -4.8, 1.2), 62), 'coats': ((-1.6, -3.1, 1.5), (-2.5, -4.8, 1.1), 66), 'hat': ((-2.55, -2.45, 1.2), (-2.85, -1.9, .75), 56), 'shawl': ((-.75, -3.15, 1.35), (-1.15, -2.3, .62), 50), 'county': ((-1.85, 3.9, 1.85), (-3.6, 4.12, 1.85), 56), 'mud': ((.1, -3.2, 1.6), (0, -1.6, 0), 60)})
lampheld = {(0, 2, .25), (2, 3, -.25), (1, 4, -.25)}
def again(objs, was, at, turn):
    """The same scanned piece once more, somewhere else."""
    M = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation(-V(was)); out = []
    for o in objs: q = bpy.data.objects.new(o.name, o.data.copy()); bpy.context.scene.collection.objects.link(q); q.matrix_basis = M @ o.matrix_basis; [q.__setitem__(k, v) for k, v in o.items() if k in ('bake', 'fine')]; out.append(q)
    return out
def on_desk(T, m, ci, ri, P, k):
    """A carved top for every desk, and what its two pupils left there: no two alike. P(dx, dy, turn) is a place on the sloping top."""
    top = T.cell('desktop', (1.012, .392), m['tops'][k // 2 % 2], 0, k % 2, 1, 2, 1, None, .11)
    if k % 3 == 1:
        for l in top.data.uv_layers['uv'].data: l.uv.x = 1 - l.uv.x
    T.put([top], P(0, 0) @ Matrix.Translation((0, 0, .0008))); S = lambda n, dx, t=.0, dy=-.05: (T.slate(P(dx, dy, t), m, n), T.stick(P(dx + .045, dy - .02, .9 + t) @ Matrix.Translation((0, 0, .0075)), m, 'slate')); N = lambda n, dx, t=0, dy=-.05: T.paper(P(dx, dy, t), m, n, seed=k + n); book = lambda dx, c, t=.1, dy=0: T.put(shut_book(m, 0, 0, 0, .125, .18, .022, 0, c), P(dx, dy, t)); pen = lambda dx, dy, t, q='pencil', ln=.15: T.stick(P(dx, dy, t), m, q, ln)
    things = {(0, 0): lambda: (S(1, -.25, .08), pen(.10, .115, .03), book(.31, 2, -.2)), (0, 1): lambda: (S(3, -.24, -.07), N(0, .25, .06), pen(.36, -.04, .8, 'pen'), T.ink_bottle(P(.12, .10), m)), (0, 2): lambda: (T.primer(P(-.24, -.04, .06), m, 0), T.spectacles(P(-.02, -.09, .5), m)),
        (0, 3): lambda: (N(1, -.24, -.10), pen(-.09, -.03, 1.1, 'pen'), T.ink_bottle(P(-.05, .11), m), S(0, .27, .12)), (0, 4): lambda: (book(-.28, 0, .2), pen(.2, .02, .4)), (1, 0): lambda: (T.primer(P(.24, -.04, -.08), m, 1), S(5, -.24, -.12)), (1, 1): lambda: (S(4, .24, .06), pen(-.05, .06, .5)),
        (1, 2): lambda: (N(0, .22, -.05), pen(.05, -.02, 1.3, 'pen'), book(-.26, 1, -.1)), (1, 3): lambda: (S(2, .23, -.05), pen(-.2, .1, .1)), (1, 4): lambda: (T.primer(P(.22, -.03, .1), m, 3),),
        (2, 0): lambda: (hat(m['felthat'], m['band'], (0, 0, 0), 0, 0, seed=3, brim=.055), S(2, -.25, .10)), (2, 1): lambda: (S(0, -.26, -.06), T.primer(P(.24, -.04, .05), m, 2)), (2, 2): lambda: (N(0, -.25, .08), pen(-.11, -.05, .9, 'pen'), T.ink_bottle(P(-.40, .09), m), S(4, .26, -.10)), (2, 3): lambda: (T.primer(P(.24, -.04, -.04), m, 1), pen(.42, -.02, 1.2)), (2, 4): lambda: (S(1, .25, .14), book(-.24, 2, .3)),
        (3, 0): lambda: (N(1, -.24, .05), pen(-.08, -.06, 1.0), S(3, .22, .07)), (3, 1): lambda: (S(5, -.26, .2), book(.26, 0, .1)), (3, 2): lambda: (T.primer(P(-.24, -.03, .08), m, 3), pen(.12, .03, -.4), book(.31, 1, -.15))}
    new = things[(ci, ri)]()
    if (ci, ri) == (2, 0): T.put(new[0], P(.25, -.01, .4) @ Matrix.Translation((0, 0, .006)))
    if (ci, ri) == (1, 1): T.put(hat(m['straw'], m['band'], (0, 0, 0), 0, 0, seed=5, brim=.085), P(-.27, -.02, -.5) @ Matrix.Translation((0, 0, .006)))
    if (ci, ri) == (0, 0): a = P(0, 0).translation; T.draped(Matrix.Translation((a.x, a.y, 0)) @ Matrix.Translation((.20, 0, 0)), m['shawl2'], [((-.75, .285, .40), (.35, .315, .815))], .60, .92)
def return_table(m, tx, ty):
    z = .765; oil_lamp(m, tx - .42, ty + .06, z, 1.05, 17, size=.045); open_book(m, tx + .05, ty + .02, z, math.pi + .1, 1, 15, 1)
    for i, (w, d, h, a) in enumerate(((.15, .22, .034, .1), (.14, .20, .026, -.12), (.125, .185, .03, .2))): shut_book(m, tx + .45, ty + .03, z + (0, .034, .06)[i], w, d, h, a, i)
    bell = lathe([(.0, .058), (.012, .056), (.022, .046), (.028, .02), (.042, 0), (.038, 0), (.024, .02), (0, .05)], m['brass'], (tx - .2, ty - .12, z), 28); lathe([(0, .055), (.006, .055), (.011, .075), (.013, .11), (.008, .135), (0, .138)], mat('dark oak'), (tx - .2, ty - .12, z), 16)
if __name__ == '__main__': build()
