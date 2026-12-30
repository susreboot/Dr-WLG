"""Furniture and small things for the Laurens parlor that no scan exists for: reed organ, bookcase, stereoscope, hanging lamp, needlework, lace, fern, fire tools.
Pieces are built round the origin (back at y=0, front towards -y, unless noted) and returned as lists for move()."""
from kit import *
import kit, ornament
from PIL import ImageDraw, ImageFilter
from mathutils.bvhtree import BVHTree
M = {}   # materials shared with the room script
sin, cos, pi, tau = math.sin, math.cos, math.pi, math.tau

# ---------- drawn surfaces ----------
# Three stereographs from the Library of Congress: Prospect Point by Charles Bierstadt, 1873 (item 2024639430); Winter sports, wonderland, by B. W. Kilburn, 1888 (2024634431); Horse Shoe Falls by Alfred S. Campbell, 1896 (2024639440)
CARDS = {f'card{i}': f'https://tile.loc.gov/storage-services/service/pnp/stereo/1s50000/1s52000/{n[:5]}00/{n}v.jpg' for i, n in enumerate(('1s52216', '1s52455', '1s52226'))}
def _card(k):
    im = Image.open(kit._get(CARDS[k], f'{CACHE}/cards/{k}.jpg')).convert('RGB'); a = np.asarray(im.convert('L')) > 60; y, x = np.flatnonzero(a.mean(1) > .5), np.flatnonzero(a.mean(0) > .5); return im.crop((x[0] + 3, y[0] + 3, x[-1] - 2, y[-1] - 2))
RECT = {}
def _hand(d, g, x0, x1, y, h, ink):   # the look of handwriting, never a word
    x = x0
    while x < x1:
        n = g.randint(3, 8); p = []
        for i in range(n * 6): t = i / 6; p.append((x + t * h * .42 + .22 * h * sin(t * tau), y - h * (.24 + .24 * cos(t * tau)) * (1.9 if (i // 6) in (0, 4) and g.random() < .8 else 1)))
        if p[-1][0] > x1: break
        d.line(p, fill=ink, width=2); x = p[-1][0] + h * .75
def papers(out):
    """One sheet with everything that is printed or written in the room."""
    S = 1024; im = Image.new('RGB', (S, S), (222, 208, 176)); d = ImageDraw.Draw(im); g = random.Random(4)
    def put(k, x, y, w, h): RECT[k] = (x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S); return x, y, w, h
    for i, (k, f) in enumerate(((k, k) for k in CARDS)):
        x, y, w, h = put(k, 0 if i < 2 else 512, (i % 2) * 262, 508, 258); c = _card(f); im.paste(c.resize((w, h), Image.LANCZOS), (x, y))
    for k, x in (('letter', 0), ('letter2', 262)):
        x, y, w, h = put(k, x, 530, 256, 350); d.rectangle((x, y, x + w, y + h), fill=(231, 220, 194)); d.line((x + w // 2, y, x + w // 2, y + h), fill=(205, 192, 164), width=2); d.line((x, y + h // 2, x + w, y + h // 2), fill=(212, 199, 171), width=2)
        _hand(d, g, x + 140, x + 236, y + 34, 11, (62, 46, 36)); [_hand(d, g, x + 18 + (14 if not j else 0), x + w - 14 - g.randint(0, 22), y + 62 + j * 21, 11, (66, 50, 40)) for j in range(11 if k == 'letter' else 13)]
    x, y, w, h = put('envelope', 524, 530, 260, 150); d.rectangle((x, y, x + w, y + h), fill=(226, 211, 180)); [_hand(d, g, x + 62 + j * 20, x + 210, y + 66 + j * 24, 13, (60, 44, 36)) for j in range(3)]
    for k, x in (('music0', 524), ('music1', 700)):
        x, y, w, h = put(k, x, 266, 172, 256); d.rectangle((x, y, x + w, y + h), fill=(229, 217, 188))
        for j in range(6):
            y0 = y + 22 + j * 39; [d.line((x + 10, y0 + q * 4, x + w - 10, y0 + q * 4), fill=(96, 84, 70)) for q in range(5)]; d.line((x + 10, y0, x + 10, y0 + 16), fill=(70, 60, 50), width=2)
            for q in range(13): u, v = x + 24 + q * 10.8, y0 + g.randint(0, 8) * 2; d.ellipse((u - 2.6, v - 2, u + 2.6, v + 2), fill=(40, 34, 30)); d.line((u + 2, v, u + 2, v - 12), fill=(40, 34, 30)); (d.line((u + 6.5, y0, u + 6.5, y0 + 16), fill=(96, 84, 70)) if q % 4 == 3 else None)
    x, y, w, h = put('slate', 790, 530, 230, 170); d.rectangle((x, y, x + w, y + h), fill=(46, 49, 52))
    for i in range(170): a, b = x + g.randint(0, w), y + g.randint(0, h); n = g.randint(10, 60); v = g.randint(50, 66); d.line((a, b, min(x + w, a + n), b + g.randint(-12, 12)), fill=(v, v + 2, v + 3), width=g.randint(1, 5))
    def chalk(c, u, v, q, k):   # letters as a child draws them: a ring and a stick
        j = lambda: g.uniform(-1.5, 1.5); ring = [(u + (9 + j() * .5) * cos(a), v + (10 + j() * .5) * sin(a)) for a in [q0 / 14 * tau for q0 in ((range(2, 13) if c in 'ce' else range(15)))]]; d.line(ring, fill=(k, k, k - 4), width=3)
        if c in 'ad': d.line((u + 9 + j(), v - (12 if c == 'a' else 32), u + 10 + j(), v + 11), fill=(k, k, k - 4), width=3)
        if c == 'b': d.line((u - 9 + j(), v - 32, u - 9 + j(), v + 11), fill=(k, k, k - 4), width=3)
        if c == 'e': d.line((u - 9, v + j(), u + 9, v - 2 + j(), u + 8, v - 6), fill=(k, k, k - 4), width=3)
    [d.line((x + 6, y + q, x + w - 6, y + q), fill=(82, 84, 86)) for q in (62, 88, 128, 154)]; [chalk(c, x + 30 + i * 41, y + 76 + g.randint(-2, 3), 0, 205) for i, c in enumerate('abcde')]; [chalk(c, x + 30 + i * 43, y + 142 + g.randint(-4, 4), 0, 178) for i, c in enumerate('aabb')]
    for i, (c, q) in enumerate(zip('ABCDEH', ((150, 48, 34), (44, 74, 98), (62, 92, 56), (166, 116, 40), (150, 48, 34), (44, 74, 98)))):
        x, y, w, h = put('block' + c, 524 + i * 82, 710, 80, 80); d.rectangle((x, y, x + w, y + h), fill=(196, 160, 108)); d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=q, width=4); d.text((x + 40, y + 41), c, font=kitfont(50, True), fill=q, anchor='mm')
    x, y, w, h = put('stops', 524, 800, 440, 40); d.rectangle((x, y, x + w, y + h), fill=(232, 222, 196)); [d.text((x + 20 + i * 40, y + 20), t, font=kitfont(8), fill=(40, 34, 28), anchor='mm') for i, t in enumerate(('Diapason', 'Dulciana', 'Melodia', 'Viola', 'Flute', 'Tremolo', 'Celeste', 'Echo', 'Bourdon', 'Forte', 'Coupler'))]
    x, y, w, h = put('plain', 524, 850, 200, 150); d.rectangle((x, y, x + w, y + h), fill=(233, 223, 198))
    for k, x in (('page0', 736), ('page1', 878)):   # the grey of print, no words
        x, y, w, h = put(k, x, 850, 138, 172); d.rectangle((x, y, x + w, y + h), fill=(231, 220, 194))
        for j in range(25):
            u, v = x + 15 + (7 if j % 7 == 0 else 0), y + 14 + j * 5.9; e = x + w - 14 - (g.randint(20, 70) if j % 7 == 6 else 0)
            while u < e: q = g.randint(3, 11); d.line((u, v, min(e, u + q), v), fill=(120, 108, 92), width=2); u += q + 3
    a = np.asarray(im, np.float32) * (1 + ornament.noise(S, S, 9, np.random.default_rng(2))[..., None] * .10); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); p = f'{out}/papers_d.png'; im.save(p); return {'d': p}
def kitfont(n, bold=False):
    from PIL import ImageFont
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default(n)
def needlepoint(out):
    """A wreath of wool roses in cross-stitch on a dark ground."""
    n = 144; im = Image.new('RGB', (n * 4, n * 4), '#241c1c'); d = ImageDraw.Draw(im); C = n * 2; g = random.Random(8)
    for i in range(60): a = i / 60 * tau; ornament.leaf(d, C + 165 * cos(a), C + 165 * sin(a), 62, 24, a + g.uniform(-1.4, 1.4) + 1.2, g.choice(('#4c5a30', '#66713c', '#37452b')), .5)
    def rose(x, y, r, c):
        for k, (q, s) in enumerate(((1, 0), (.78, 1), (.55, 2), (.3, 3))):
            for i in range(6): a = i / 6 * tau + k * .5; d.ellipse((x + r * q * .5 * cos(a) - r * q * .55, y + r * q * .5 * sin(a) - r * q * .55, x + r * q * .5 * cos(a) + r * q * .55, y + r * q * .5 * sin(a) + r * q * .55), fill=c[(s + i % 2) % 4])
    for i in range(8): a = i / 8 * tau; rose(C + 165 * cos(a), C + 165 * sin(a), 44 if i % 2 else 34, (('#7c2a30', '#a8474a', '#c98078', '#5a1c22') if i % 2 else ('#b48a58', '#d2b080', '#e6d0a4', '#8a643c')))
    rose(C, C, 62, ('#8c3238', '#b85a58', '#d8998a', '#64202a')); [ornament.leaf(d, C + 58 * cos(a), C + 58 * sin(a), 50, 24, a, '#55632f', .4) for a in (0, .9, 2.1, 3.1, 4.2, 5.3)]
    a = np.asarray(im.resize((n, n), Image.BOX), np.float32); a = a * (1 + np.random.default_rng(1).normal(0, .06, (n, n, 1))); k = 7; big = a.repeat(k, 0).repeat(k, 1); yy, xx = np.mgrid[0:n * k, 0:n * k] % k; q = 1 - .45 * ((np.minimum(xx, yy) == 0)) - .10 * (np.abs(xx - yy) > 3); Image.fromarray((big * q[..., None]).clip(0, 255).astype(np.uint8)).save(f'{out}/needle_d.png'); ornament.relief(q, .8).save(f'{out}/needle_n.png'); return {k: f'{out}/needle_{k}.png' for k in 'dn'}
def leaves(out):
    a = np.random.default_rng(5).normal(0, 1, (256, 1)) * .10 + np.random.default_rng(6).normal(0, .03, (256, 256)); Image.fromarray((np.array([206, 190, 154.]) * (1 + a[..., None])).clip(0, 255).astype(np.uint8)).save(f'{out}/leaves_d.png'); return {'d': f'{out}/leaves_d.png'}
def _alpha(name, im):
    p = f'{TEX}/laurens-{name}_d.webp'; im.save(p, 'WEBP', quality=84, method=5, exact=True); return {'d': p}
def lace():
    """Crocheted lace: filet net with solid flowers and a scalloped edge. White on nothing."""
    S = 2; n = 512 * S; a = Image.new('L', (n, n)); d = ImageDraw.Draw(a); c = 16 * S; e = 26 * S
    for i in range(0, 33): t = i * c; d.line((t, e, t, n - e), fill=255, width=3 * S + 1); d.line((e, t, n - e, t), fill=255, width=3 * S + 1)
    hole = Image.new('L', (n, n), 0); h = ImageDraw.Draw(hole); h.rectangle((e, e, n - e, n - e), fill=255); a = ImageChops_mul(a, hole); d = ImageDraw.Draw(a)
    for k in (e, e + 3 * c): d.rectangle((k, k, n - k, n - k), outline=255, width=5 * S)
    def flower(x, y, r):
        for i in range(8): ornament.leaf(d, x, y, r, r * .55, i * tau / 8, 255)
        d.ellipse((x - r * .2, y - r * .2, x + r * .2, y + r * .2), fill=0); d.ellipse((x - r * .1, y - r * .1, x + r * .1, y + r * .1), fill=255)
    flower(n / 2, n / 2, 120 * S)
    for i in range(4): q = i * pi / 2 + pi / 4; flower(n / 2 + 205 * S * cos(q), n / 2 + 205 * S * sin(q), 58 * S); q += pi / 4; flower(n / 2 + 165 * S * cos(q), n / 2 + 165 * S * sin(q), 44 * S)
    for i in range(16):
        t = e + (i + .5) * (n - 2 * e) / 16; r = 14 * S
        for x, y in ((t, e), (t, n - e), (e, t), (n - e, t)): d.ellipse((x - r, y - r, x + r, y + r), outline=255, width=5 * S); d.ellipse((x - 4 * S, y - 4 * S, x + 4 * S, y + 4 * S), fill=255)
    a = a.resize((512, 512), Image.LANCZOS); rgb = Image.fromarray((np.array([[[236, 226, 200]]], np.float32) * (1 + np.random.default_rng(3).normal(0, .05, (512, 512, 1)))).clip(0, 255).astype(np.uint8)); rgb.putalpha(a); return _alpha('lace', rgb)
def ImageChops_mul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)
def fringe():
    """Knotted silk fringe, one repeat across, hanging down from the top edge."""
    w, h = 512, 128; a = Image.new('L', (w, h)); d = ImageDraw.Draw(a); s = Image.new('L', (w, h), 200); e = ImageDraw.Draw(s); g = random.Random(6); d.rectangle((0, 0, w, 15), fill=255); [e.line((x, 0, x + 6, 15), fill=130, width=2) for x in range(-6, w, 8)]
    for i in range(32):
        x = i * 16 + 8
        for k in range(-3, 4): q = x + k * 2.3; v = 150 + g.randint(0, 100); p = [(x + k * 1.0, 14), (x + k * .6, 34), (q + g.uniform(-1, 1), 70), (q + g.uniform(-3, 3), h - g.randint(1, 12))]; d.line(p, fill=255, width=3); e.line(p, fill=v, width=2)
        d.ellipse((x - 5, 24, x + 5, 38), fill=255); e.ellipse((x - 5, 24, x + 5, 38), fill=235); [d.line((x - 8 + 16 * k, 12, x, 28), fill=255, width=3) for k in (0, 1)]
    q = np.asarray(s, np.float32)[..., None] / 255 * np.array([255, 255, 255.]); im = Image.fromarray(q.clip(0, 255).astype(np.uint8)); im.putalpha(a); return _alpha('fringe', im)
def materials(out, **shared):
    M.update(shared); M['papers'] = mat('papers', files=papers(out), rough=.78); M['needle'] = mat('needlework', files=needlepoint(out), size=1, rough=.95); M['lace'] = mat('lace', maps=lace(), rough=.95, alpha=.42, double=True)
    F = fringe(); M['fringe'] = mat('gold fringe', maps=F, color=(.62, .40, .15), rough=.7, alpha=.45, double=True); M['wool'] = mat('rug fringe', maps=F, color=(.62, .53, .38), rough=.95, alpha=.45, double=True)
    for k, c in (('red', (1.0, .28, .20)), ('green', (.36, .52, .34)), ('brown', (.90, .56, .33)), ('blue', (.30, .38, .52)), ('tan', (1.7, 1.25, .75))): M['b' + k] = mat('binding ' + k, 'brown_leather', .3, c, .85)
    M['ivory'] = mat('ivory', color=(.72, .64, .47), rough=.32); M['keyblack'] = mat('ebony keys', color=(.018, .016, .015), rough=.35); M['opal'] = mat('opal glass', color=(.86, .81, .70), rough=.25, thin=.8, emissive=(.42, .27, .12)); M['majolica'] = mat('majolica', color=(.055, .16, .11), rough=.18); M['fern'] = mat('fern', color=(.075, .15, .035), rough=.6, thin=.5); M['soil'] = mat('soil', 'brown_mud_leaves_01', .3, (.5, .42, .36), 1)
    M['plush'] = mat('plush', 'rough_linen', .22, (.13, .165, .095), 1, nscale=.7); M['chalk'] = mat('china', color=(.80, .77, .69), rough=.22); M['steel'] = mat('polished steel', color=(.36, .35, .33), rough=.35, metal=1.0); return M

# ---------- helpers ----------
def quad(k, p, m='papers', coll='vx'):
    """A flat piece of the drawn sheet. p: corners lower left, lower right, upper right, upper left."""
    a, b, c, e = RECT[k]; o = obj('paper', p, [(0, 1, 2, 3)], M[m], uvs=[(a, b), (c, b), (c, e), (a, e)], coll=coll); return o
def sheet(k, w, h, at=(0, 0, 0), turn=0, curl=.004, tilt=0):
    """Paper that never lies quite flat."""
    a, b, c, e = RECT[k]; n = 8; v, uv, f = [], [], []
    for j in range(n + 1):
        for i in range(n + 1): s, t = i / n, j / n; v.append(((s - .5) * w, (t - .5) * h, .0012 + curl * ((2 * s - 1) ** 4 * (.3 + t) + .35 * (2 * t - 1) ** 6))); uv.append((a + (c - a) * s, b + (e - b) * t))
    for j in range(n):
        for i in range(n): q = j * (n + 1) + i; f.append((q, q + 1, q + n + 2, q + n + 1))
    o = obj('sheet', v, f, M['papers'], True, [uv[k_] for q in f for k_ in q], 'vx'); o.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X'); return o
def rim(corners, profile, m, up):
    """Mitred moulding round a flat rectangle, running inwards."""
    p = [V(c) for c in corners]; up = V(up); c = (p[0] + p[2]) / 2 - p[0]; return sweep(p, profile, m, up=up, closed=True, side=1 if up.cross((p[1] - p[0]).normalized()).dot(c) > 0 else -1)
def turn_to(o, axis, at):
    """Lay a turned piece (made along z) along another axis."""
    o.matrix_basis = Matrix.Translation(at) @ V((0, 0, 1)).rotation_difference(V(axis).normalized()).to_matrix().to_4x4(); return o
def grid(P, m, uvs=None, smooth=True):
    """Surface through rows of points."""
    h, w = len(P), len(P[0]); v = [q for r in P for q in r]; f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)]; return obj('cloth', v, f, m, smooth, [uvs[k // w][k % w] for q in f for k in q] if uvs else None, 'vx')
def strip(top, drop, m='fringe', rep=.25, flare=(0, 0, 0)):
    """Fringe hanging from a line of points."""
    ln = [0]; [ln.append(ln[-1] + (V(b) - V(a)).length) for a, b in zip(top, top[1:])]; f = V(flare); return grid([[V(p) for p in top], [V(p) + V((0, 0, -drop)) + f for p in top]], M[m], [[(l / rep, .995) for l in ln], [(l / rep, .005) for l in ln]], False)
def over(objs, axis_at, along, front, w, a0, a1, m, wave=0, lift=.006, n=(16, 26), tile=None, hug=2):
    """Cloth laid over the back of a chair. It follows the scanned upholstery: rays run in towards a line inside the top of the back."""
    bpy.context.view_layer.update(); vs, fs = [], []
    for o in objs: k = len(vs); vs += [o.matrix_basis @ v.co for v in o.data.vertices]; fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, fs); A, X, F, Z = V(axis_at), V(along).normalized(), V(front).normalized(), V((0, 0, 1)); nu, nv = n; D = np.zeros((nv + 1, nu + 1))
    for j in range(nv + 1):
        a = math.radians(a0 + (a1 - a0) * j / nv); q = F * cos(a) + Z * sin(a)
        for i in range(nu + 1): h = t.ray_cast(A + X * ((i / nu - .5) * w) + q * .9, -q, .9); D[j, i] = .9 - h[3] if h[0] else 0
    for _ in range(hug): D = np.maximum(D, np.pad(D, 1, 'edge')[1:-1, :-2] * .985); D = np.maximum(D, np.pad(D, 1, 'edge')[1:-1, 2:] * .985)
    for _ in range(3): p = np.pad(D, 1, 'edge'); D = np.maximum(D, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    P = [[A + X * ((i / nu - .5) * w * (1 + (.03 * sin(j * .5) if wave else 0))) + (F * cos(math.radians(a0 + (a1 - a0) * j / nv)) + Z * sin(math.radians(a0 + (a1 - a0) * j / nv))) * (D[j, i] + lift + wave * (1 + sin(i * 1.25 + sin(j * .3)))) for i in range(nu + 1)] for j in range(nv + 1)]
    lens = [0]; [lens.append(lens[-1] + (P[j + 1][nu // 2] - P[j][nu // 2]).length) for j in range(nv)]; k = lens[-1]; uv = [[(i / nu, 1 - l / k) if not tile else (i / nu * w / tile, l / tile) for i in range(nu + 1)] for l in lens]; return grid(P, m, uv), P

# ---------- furniture ----------
def volume(x, z, t, h, d, m, bands, lean=0, y=-.29):
    """A bound book on a shelf, spine to the front: rounded back, raised bands, paper on top."""
    n = 5; s = [(x + t * i / n, y - .16 * t * sin(pi * i / n)) for i in range(n + 1)]; ring = [(x + t, y + d), (x, y + d)]; q = s + ring; k = len(q); v = [(a, b, z) for a, b in q] + [(a, b, z + h) for a, b in q]; f = [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k, 2 * k))]
    o = [boxuv(obj('book', v, f, m, coll='vx'))]; o[0].data.set_sharp_from_angle(angle=math.radians(50)); o[0].data.shade_smooth(); o[0].data.set_sharp_from_angle(angle=math.radians(50)); o.append(obj('leaves', [(x + .003, y + .004, z + h + .0006), (x + t - .003, y + .004, z + h + .0006), (x + t - .003, y + d, z + h + .0006), (x + .003, y + d, z + h + .0006)], [(0, 1, 2, 3)], M['leaf'], coll='vx'))
    for b in bands:
        e = .0008; c = [(a, w - e) for a, w in s]; zz = z + h * b; bh = .0022; o.append(obj('band', [(a, w, zz) for a, w in c] + [(a, w, zz + bh) for a, w in c], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], M['gilt'], True, coll='vx'))
    if lean: move(o, (x, y, z), 0, 1, (x, y, z)); [setattr(p, 'matrix_basis', Matrix.Translation((x, 0, z)) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Translation((-x, 0, -z)) @ p.matrix_basis) for p in o]
    return o
def bookcase(W=1.2, D_=.36, H=2.06):
    m, o = M['walnut'], []; w = W / 2; t = .026; B = lambda a, b, r=.003, al=None: o.append(box(a, b, m, r, al))
    B((-w - .02, -D_ - .02, 0), (w + .02, 0, .09), .006); B((-w, -D_, .09), (w, 0, .40), .004)   # plinth and drawer case
    for s in (-1, 1):
        a = s * w; B((min(a, a - s * t), -D_, .40), (max(a, a - s * t), 0, H)); x0, x1 = sorted((s * .02, s * (w - .03))); box_ = box((x0, -D_ - .014, .13), (x1, -D_, .36), m, .004, 0); o.append(box_); o.append(rim([(x0 + .02, -D_ - .014, .15), (x1 - .02, -D_ - .014, .15), (x1 - .02, -D_ - .014, .34), (x0 + .02, -D_ - .014, .34)], [(0, 0), (.004, .004), (.012, .004), (.016, 0)], m, (0, -1, 0)))
        for k in (-1, 1): x = (x0 + x1) / 2 + k * .13; o.append(tube([(x - .035, -D_ - .016, .25), (x - .034, -D_ - .034, .238), (x, -D_ - .040, .226), (x + .034, -D_ - .034, .238), (x + .035, -D_ - .016, .25)], .0035, M['brass'], 8)); o += [turn_to(lathe([(0, 0), (.011, 0), (.010, .003), (.005, .006), (0, .007)], M['brass'], seg=12), (0, -1, 0), (x + q * .035, -D_ - .014, .25)) for q in (-1, 1)]
    o.append(box((-w, -.012, .4), (w, 0, H), m, 0, 2)); B((-w, -D_, H - .05), (w, 0, H), .003, 0); B((-w + t, -D_ + .004, .40), (w - t, 0, .424), .002, 0); sh = [.424, .80, 1.15, 1.48, 1.775]
    for z in sh[1:]: B((-w + t, -D_ + .05, z - .018), (w - t, -.012, z), .002, 0)
    c = [(-w, 0, H), (-w, -D_, H), (w, -D_, H), (w, 0, H)]; o.append(sweep(c, [(0, -.03), (.012, -.03), (.016, -.012), (.03, 0), (.05, .03), (.07, .045), (.075, .06), (.085, .062), (.085, .085), (0, .085)], m, side=-1)); B((-w, -D_, H + .06), (w, 0, H + .084), 0, 0)
    for s in (-1, 1):   # glazed doors, arched at the head
        x0, x1 = sorted((s * .002, s * (w - .004))); y0, y1 = -D_ - .022, -D_; st = .05; z0, z1 = .432, H - .055
        for a, b in ((x0, x0 + st), (x1 - st, x1)): B((a, y0, z0), (b, y1, z1), .003, 2)
        B((x0 + st, y0, z0), (x1 - st, y1, z0 + .075), .003, 0); B((x0 + st, y0, z1 - .06), (x1 - st, y1, z1), .003, 0); a, b = x0 + st, x1 - st; k = 12
        v = [(a + (b - a) * i / k, y, z) for y in (y0 + .002, y1) for i in range(k + 1) for z in (z1 - .06, z1 - .06 - .075 * (1 - sin(pi * i / k) ** .6) - .004)]; r = 2 * (k + 1); f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)] + [(2 * i + 1, r + 2 * i + 1, r + 2 * i + 3, 2 * i + 3) for i in range(k)]; o.append(boxuv(obj('arch', v, f, m, coll='vx'), 0))
        g = obj('pane', [(a, y0 + .012, z0 + .07), (b, y0 + .012, z0 + .07), (b, y0 + .012, z1 - .055), (a, y0 + .012, z1 - .055)], [(0, 1, 2, 3)], M['glass'], coll='glass'); boxuv(g); o.append(g)
        for z in (z0 + .16, 1.2, z1 - .16): o.append(turn_to(lathe([(0, -.022), (.004, -.022), (.004, .022), (0, .022)], M['brass'], seg=8), (0, 0, 1), (s * (w - .002), y0 - .002, z)))
    o += [turn_to(lathe([(0, 0), (.009, 0), (.007, .003), (0, .004)], M['brass'], seg=14), (0, -1, 0), (.028, -D_ - .022, 1.17)), tube([(.028, -D_ - .024, 1.17), (.028, -D_ - .05, 1.17)], .002, M['brass'], 6), tube([(.028, -D_ - .05, 1.163), (.021, -D_ - .053, 1.155), (.028, -D_ - .056, 1.146), (.035, -D_ - .053, 1.155)], .0018, M['brass'], 6, closed=True)]
    g = random.Random(12); C = [M[k] for k in ('bred', 'bgreen', 'bbrown', 'bblue', 'btan', 'bbrown')]
    for i, z in enumerate(sh):   # sets in one binding, odd volumes, a gap and a few leaning
        x = -w + .035; top = (sh + [H - .06])[i + 1] - z
        while x < w - .09:
            m_ = g.choice(C); n = g.choice((1, 1, 2, 3, 5, 6)); t_, h = g.uniform(.020, .046), min(top - .05, g.uniform(.19, .29)); b = g.choice(((.12, .86), (.1, .3, .7, .9), (.2,), (.08, .24, .42, .6, .9), ()))
            for _ in range(n):
                if x + t_ > w - .07: break
                o += volume(x, z, t_, h * g.uniform(.99, 1.01), g.uniform(.15, .19), m_, b, y=-.265 + g.uniform(0, .016)); x += t_ + g.uniform(.0008, .002)
            if g.random() < .16 and x < w - .22: o += volume(x + .004, z, .03, min(top - .05, .22), .16, g.choice(C), (.2, .8), .16); x += .075
    return o
def organ():
    """Parlor reed organ with five octaves, eleven stops and two treadles."""
    m, e, o = M['walnut'], M['ebony'], []; W, D_ = 1.26, .60; w = W / 2; B = lambda a, b, r=.004, al=None, q=None: o.append(box(a, b, q or m, r, al))
    B((-w - .015, -D_ - .012, 0), (w + .015, 0, .075), .008, 0); B((-w, -.36, .075), (w, 0, .62), .003, 0)
    for s in (-1, 1):
        a, b = sorted((s * w, s * (w - .045))); B((a - .002, -D_ - .004, .684), (b + .002, 0, .80), .006, 1); B((a, -.36, .80), (b, 0, 1.22), .006, 2); q = V((s * (w - .05), -D_ + .05, 0))
        o.append(lathe([(0, .075), (.038, .075), (.040, .09), (.030, .105), (.026, .12), (.034, .15), (.036, .17), (.026, .20), (.020, .25), (.026, .36), (.032, .44), (.024, .50), (.034, .515), (.034, .53), (.024, .545), (.036, .57), (.038, .62), (0, .62)], m, q, 28))
        x0, x1 = sorted((s * .33, s * (w - .04))); r = [(x0, -.36, .13), (x1, -.36, .13), (x1, -.36, .57), (x0, -.36, .57)]; o.append(rim(r, PANEL, m, (0, -1, 0))); c = V(((x0 + x1) / 2, -.36, .35)); o.append(turn_to(lathe([(.075, 0), (.072, .008), (.06, .004), (.05, .010), (.04, .004), (.026, .006), (.018, .014), (0, .017)], m, seg=28), (0, -1, 0), c))
        o += [obj('ray', [c + V((.03 * cos(k), -.007, .03 * sin(k))), c + V((.046 * cos(k - .16), -.012, .046 * sin(k - .16))), c + V((.062 * cos(k), -.006, .062 * sin(k))), c + V((.046 * cos(k + .16), -.012, .046 * sin(k + .16)))], [(0, 1, 2, 3)], m, coll='vx') for k in [i * tau / 10 for i in range(10)]]
        # treadle: carpet on a board, worn at the heel
        y0, z0, y1, z1 = -.62, .045, -.34, .20; p = [(s * .15 - .115, y0, z0), (s * .15 + .115, y0, z0), (s * .15 + .115, y1, z1), (s * .15 - .115, y1, z1)]; n = V((0, -(z1 - z0), -(y0 - y1))).normalized() * .018; v = [V(k) for k in p] + [V(k) - n for k in p]; o.append(boxuv(obj('treadle', v, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, coll='vx'))); o.append(obj('tread', [V(p[0]) + V((.012, .01, .008)), V(p[1]) + V((-.012, .01, .008)), V(p[2]) + V((-.012, -.02, -.005)), V(p[3]) + V((.012, -.02, -.005))], [(0, 1, 2, 3)], M['carpet'], uvs=[(.3, .3), (.62, .3), (.62, .58), (.3, .58)], coll='vx')); o.append(tube([V(p[0]) + V((0, .012, .009)), V(p[1]) + V((0, .012, .009))], .004, M['brass'], 6))
        B((s * .27 - .05, -.50, .50), (s * .27 + .05, -.485, .62), .004, 2)   # knee swells
    B((-.30, -.362, .075), (.30, -.358, .23), 0, 0, M['keyblack']); B((-w, -D_, .62), (w, 0, .685), .005, 0); B((-w + .045, -D_ + .002, .685), (w - .045, -D_ + .022, .712), .003, 0)
    kw, n = .0236, 36; x0 = -n * kw / 2; yb, yf = -.42, -D_ + .028; z = .690
    for s in (-1, 1): a, b = sorted((s * (n * kw / 2 + .002), s * (w - .045))); B((a, yf, .685), (b, yb, .728), .006, 1)
    B((-w + .045, yb, .685), (w - .045, yb + .012, .76), .001, 0, e)
    for i in range(n): d_ = .0025 if i in (9, 17, 24) else 0; o.append(box((x0 + i * kw + .0005, yf, z), (x0 + (i + 1) * kw - .0005, yb, .712 - d_), M['ivory'], .0012, 1)); (o.append(box((x0 + (i + 1) * kw - .0055, yf + .052, .708), (x0 + (i + 1) * kw + .0055, yb, .7225), M['keyblack'], .0018, 1)) if i % 7 not in (2, 6) and i < n - 1 else None)
    o.append(boxuv(obj('rail', [(-w + .045, yb + .010, .76), (w - .045, yb + .010, .76), (w - .045, yb + .055, .862), (-w + .045, yb + .055, .862)], [(0, 1, 2, 3)], e, coll='vx'), 0)); N = V((0, -.102, .045)).normalized(); a, b, c, d_ = RECT['stops']
    for i in range(11):
        p = V(((i - 5) * .088, yb + .0335, .812)); o.append(turn_to(lathe([(.013, -.002), (.013, .002), (.006, .004), (.006, .018), (.015, .021), (.0165, .026), (.0150, .031), (.0125, .032)], e, seg=16), N, p)); r = .0128; f = p + N * .0322; u, v = V((1, 0, 0)), N.cross(V((1, 0, 0))); u0 = a + (c - a) * (i + .5) / 11; q = [(cos(k), sin(k)) for k in [j * tau / 14 for j in range(14)]]; o.append(obj('face', [f + u * (r * x) + v * (r * y) for x, y in q], [tuple(range(14))], M['papers'], uvs=[(u0 + x * (c - a) / 22, (b + d_) / 2 + y * (d_ - b) / 2) for x, y in q], coll='vx'))
    B((-w + .045, -.36, .862), (w - .045, -.02, 1.19), .003, 0); B((-w - .03, -.40, 1.19), (w + .03, 0, 1.225), .010, 0); o.append(rim([(-w + .06, -.36, .885), (w - .06, -.36, .885), (w - .06, -.36, 1.17), (-w + .06, -.36, 1.17)], [(q[0] * .8, q[1]) for q in PANEL], m, (0, -1, 0)))
    for s in (-1, 1):   # swinging candle brackets
        p = V((s * .50, -.365, 1.06)); o += [turn_to(lathe([(0, 0), (.022, 0), (.020, .004), (.008, .008), (0, .009)], M['brass'], seg=18), (0, -1, 0), p), tube([p, p + V((s * .02, -.05, .012)), p + V((s * .05, -.09, -.006)), p + V((s * .05, -.105, .02))], .004, M['brass'], 8), lathe([(0, .02), (.030, .024), (.033, .030), (.012, .030), (.012, .055), (.014, .058), (.0105, .058), (0, .054)], M['brass'], p + V((s * .05, -.105, 0)), 20), lathe([(0, .05), (.0102, .05), (.0102, .13), (.008, .137), (.002, .134), (0, .134)], M['ivory'], p + V((s * .05, -.105, 0)), 14), tube([p + V((s * .05, -.105, .133)), p + V((s * .051, -.104, .145))], .0009, M['keyblack'], 4)]
    # music desk with an open book of music
    t = Matrix.Translation((0, -.405, .872)) @ Matrix.Rotation(math.radians(-5), 4, 'X'); g = [box((-.27, -.004, 0), (.27, .008, .235), e, .004, 0), box((-.27, -.045, -.006), (.27, .008, .006), e, .003, 0)]
    for s, k in ((-1, 'music0'), (1, 'music1')):
        a, b, c, d_ = RECT[k]; P, U = [], []
        for i in range(9): q = i / 8; x = s * q * .165; y = -.008 - .016 * sin(pi * q ** .6) * (1 - q * .55); P.append(((x, y - .003, .008), (x, y - .003, .226))); U.append(((a + (c - a) * (q if s > 0 else 1 - q), b), (a + (c - a) * (q if s > 0 else 1 - q), d_)))
        v = [k_ for q in P for k_ in q]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::s] for i in range(8)]; uu = [k_ for q in U for k_ in q]; g.append(obj('music', v, f, M['papers'], True, [uu[k_] for q in f for k_ in q], 'vx'))
    for q in g: q.matrix_basis = t @ q.matrix_basis
    return o + g
def bun_stool(r=.17, h=.50):
    """Round organ stool that screws up and down, with a wool-work seat."""
    m, o = M['ebony'], []; o.append(lathe([(r, h - .045), (r + .006, h - .035), (r, h - .012), (.02, h - .012), (.02, h - .045), (r, h - .045)], m, seg=36)); k = 12; prof = [(r * .985 * sin(pi / 2 * i / k), h - .012 + .038 * cos(pi / 2 * i / k)) for i in range(k + 1)][::-1]; o.append(cushion(prof))
    o += [lathe([(0, .20), (.030, .20), (.036, .22), (.030, .245), (.022, .26), (.024, .34), (.034, .37), (.034, .385), (.016, .39), (.016, h - .045)], m, seg=26), lathe([(.036, h - .06), (.05, h - .045)], M['iron'], seg=20)]
    for i in range(3): a = i * tau / 3 + .4; c, s = cos(a), sin(a); o.append(tube([(.02 * c, .02 * s, .26), (.10 * c, .10 * s, .24), (.17 * c, .17 * s, .10), (.215 * c, .215 * s, .018)], .015, m, 12)); o.append(lathe([(0, 0), (.02, 0), (.022, .012), (.012, .026), (0, .028)], M['brass'], (.215 * c, .215 * s, 0), 14))
    return o
def cushion(prof):   # a turned cushion that shows the wool-work picture from above
    o = lathe(prof, M['needle'], seg=40); r = max(p[0] for p in prof); l = o.data.uv_layers['uv']
    for f in o.data.polygons:
        for li in f.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; l.data[li].uv = (.5 + v.x / r * .49, .5 + v.y / r * .49)
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    return o
def pillow(w, h, t, m, key=None):
    n = 14; o = []
    for s in (1, -1):
        P, U = [], []
        for j in range(n + 1):
            r, q = [], []
            for i in range(n + 1): a, b = 2 * i / n - 1, 2 * j / n - 1; k = ((1 - a ** 4) * (1 - b ** 4)) ** .5; pin = 1 - .05 * (1 - abs(b)) * abs(a) ** 6 - .0; r.append(((a * w / 2) * (1 - .06 * (1 - b * b)), (b * h / 2) * (1 - .06 * (1 - a * a)), s * t / 2 * k)); q.append((i / n, j / n))
            P.append(r); U.append(q)
        g = grid(P, m, U if s > 0 or key else None); boxuv(g) if not (s > 0 or key) else None
        if (g.data.polygons[n * n // 2].normal.z > 0) != (s > 0): g.data.flip_normals()
        o.append(g)
    e = [((a * w / 2) * (1 - .06 * (1 - b * b)), (b * h / 2) * (1 - .06 * (1 - a * a)), 0) for a, b in [(-1 + i / 2, -1) for i in range(4)] + [(1, -1 + i / 2) for i in range(4)] + [(1 - i / 2, 1) for i in range(4)] + [(-1, 1 - i / 2) for i in range(4)]]; o.append(tube(e, .005, M['bred'], 6, closed=True)); return o
def footstool():
    m, o = M['ebony'], []; w, d = .20, .145
    for a in (-1, 1):
        for b in (-1, 1): o.append(lathe([(0, 0), (.014, 0), (.020, .012), (.024, .03), (.018, .05), (.013, .058), (.022, .068), (.022, .078), (0, .078)], m, (a * (w - .035), b * (d - .035), 0), 18))
    o.append(box((-w, -d, .075), (w, d, .125), m, .010, 0)); n = 16; P = [[((2 * i / n - 1) * (w - .006), (2 * j / n - 1) * (d - .006), .124 + .062 * ((1 - (2 * i / n - 1) ** 6) * (1 - (2 * j / n - 1) ** 6)) ** .5) for i in range(n + 1)] for j in range(n + 1)]; o.append(grid(P, M['needle'], [[(.08 + .84 * i / n, .2 + .6 * j / n) for i in range(n + 1)] for j in range(n + 1)]))
    c = [(-w, -d), (w, -d), (w, d), (-w, d), (-w, -d)]
    for (x, y), (X, Y) in zip(c, c[1:]): o.append(strip([(x * 1.012, y * 1.016, .128), ((x + X) / 2 * 1.012, (y + Y) / 2 * 1.016, .128), (X * 1.012, Y * 1.016, .128)], .042, rep=.2)); 
    return o
def table_cloth(r, z, drop=.24):
    """Plush cloth on a round table: flat on top, soft folds over the edge, a silk fringe below."""
    n, o = 84, []; g = random.Random(3); F = 13; ph = [g.uniform(-.25, .25) for _ in range(F + 1)]
    def pt(t, a):
        if t <= 1: return (r * t * cos(a), r * t * sin(a), z + .004)
        u = t - 1; fold = sin(a * F + .6 * sin(a * 2 + 1)) * .5 + .5 * sin(a * F * 2 + 1.7 + sin(a * 3)) * .3; q = r + .010 * min(1, u * 6) + (.012 + .030 * fold) * min(1, u * 1.5); dz = .010 * (1 - math.exp(-u * 14)) + (drop - .010) * u ** 1.05; dz *= 1 + .05 * sin(a * 4 + .5); return (q * cos(a), q * sin(a), z + .004 - dz)
    T = [0, .08, .16, .24, .32, .40, .48, .56, .64, .72, .80, .88, .95, 1.0, 1.03, 1.07, 1.13, 1.2, 1.3, 1.42, 1.55, 1.7, 1.85, 2.0]; P = [[pt(t, i / n * tau) for i in range(n + 1)] for t in T]; s = .5; U = [[((r * min(t, 1) + drop * max(0, t - 1)) * cos(i / n * tau) / s, (r * min(t, 1) + drop * max(0, t - 1)) * sin(i / n * tau) / s) for i in range(n + 1)] for t in T]; c = grid(P, M['plush'], U)
    c.data.flip_normals() if c.data.polygons[0].normal.z < 0 else None; o.append(c); o.append(strip(P[-1], .055)); return o
def doily(w, z, turn=0, sag=None):
    n = 10; return move(grid([[((i / n - .5) * w, (j / n - .5) * w, .0025 + .0012 * sin(i * 1.7) * sin(j * 1.3)) for i in range(n + 1)] for j in range(n + 1)], M['lace'], [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)]), (0, 0, z), turn)
def stereoscope():
    """Holmes stereoscope on a table stand. The eyepiece is at y=0 and looks towards +y at the card."""
    m, o = M['ebony'], []; o.append(lathe([(0, 0), (.055, 0), (.058, .006), (.050, .014), (.022, .022), (.012, .034), (.014, .06), (.010, .10), (.013, .13), (.018, .142), (0, .142)], M['walnut'], (0, .075, 0), 30)); z = .150; o.append(box((-.011, -.012, z - .008), (.011, .33, z + .006), M['walnut'], .002, 1)); zc = z + .052
    # hood: from the lens board forward to the brow, thin polished metal over velvet
    def sec(y, w, h, bow): return [(w / 2 * (abs(cos(a)) ** .35) * (1 if cos(a) > 0 else -1), y - bow * cos(a) ** 2 * (1 if y < .05 else 0) * -1, zc + h / 2 * (abs(sin(a)) ** .5) * (1 if sin(a) > 0 else -1)) for a in [i / 32 * tau for i in range(33)]]
    A, Bk = [sec(-.005, .172, .088, .045), sec(.045, .160, .082, 0), sec(.086, .150, .076, 0)], []
    for k, q in ((1.0, M['ebony']), (.965, M['bred'])): P = [[(x * k, y, zc + (zz - zc) * k) for x, y, zz in r] for r in A]; g = grid(P, q); o.append(g); boxuv(g); g.data.flip_normals() if (g.data.polygons[4].center - V((0, .04, zc))).dot(g.data.polygons[4].normal) * (1 if k == 1 else -1) < 0 else None
    r0, r1 = [(x * .965, y - .0008, zc + (q - zc) * .965) for x, y, q in A[0]], [(x, y, q) for x, y, q in A[0]]; o.append(grid([r0, r1], M['brass'])); boxuv(o[-1])
    o.append(box((-.078, .084, zc - .041), (.078, .094, zc + .041), M['walnut'], .002, 0)); o.append(box((-.0015, .094, zc - .034), (.0015, .17, zc + .036), M['ebony'], 0, 1))
    for s in (-1, 1): o += [turn_to(lathe([(.0215, 0), (.0215, .003), (.0195, .003), (.0185, .0015)], M['brass'], seg=26), (0, -1, 0), (s * .036, .0845, zc)), turn_to(lathe([(0, .0035), (.010, .003), (.0188, .0012)], M['lens'], seg=20, coll='vx'), (0, -1, 0), (s * .036, .0845, zc))]
    y = .285; o.append(box((-.075, y - .009, z + .004), (.075, y + .009, z + .012), M['walnut'], .002, 0)); [o.append(tube([(s * .068, y - .006, z + .010), (s * .070, y - .006, z + .05), (s * .062, y - .006, z + .056)], .0011, M['brass'], 5)) for s in (-1, 1)]
    a = (-.089, y, z + .012), (.089, y, z + .012), (.089, y + .004, z + .102), (-.089, y + .004, z + .102); o.append(quad('card0', a)); b = [V(p) + V((0, .0014, 0)) for p in a]; o.append(quad('plain', [b[1], b[0], b[3], b[2]])); return o
def card(k, at, turn): return [move(quad(k, [(-.089, -.045, .0014), (.089, -.045, .0014), (.089, .045, .0014), (-.089, .045, .0014)]), at, turn), move(box((-.089, -.045, 0), (.089, .045, .0012), M['leafmat'], 0), at, turn)]
def album():
    m, o = M['bred'], []; w, d, h = .235, .29, .068; o += [box((-w / 2, -d / 2, 0), (w / 2, d / 2, .010), m, .004), box((-w / 2, -d / 2, h - .012), (w / 2, d / 2, h), m, .005), box((-w / 2 + .010, -d / 2 + .008, .010), (w / 2 - .006, d / 2 - .008, h - .012), M['gilt'], .001), turn_to(lathe([(0, -d / 2), (h / 2, -d / 2), (h / 2, d / 2), (0, d / 2)], m, seg=22), (0, 1, 0), (-w / 2 + .008, 0, h / 2))]
    for k, q in ((.018, .003), (.034, .0016)): o.append(rim([(-w / 2 + k, -d / 2 + k, h), (w / 2 - k, -d / 2 + k, h), (w / 2 - k, d / 2 - k, h), (-w / 2 + k, d / 2 - k, h)], [(0, 0), (.0004, .0012), (q, .0012), (q + .0004, 0)], M['gilt'], (0, 0, 1)))
    for s in (-1, 1): o += [box((w / 2 - .022, s * .085 - .011, h - .001), (w / 2 + .004, s * .085 + .011, h + .0025), M['brass'], .001), box((w / 2 + .0005, s * .085 - .011, .012), (w / 2 + .0035, s * .085 + .011, h + .002), M['brass'], .001), box((w / 2 - .016, s * .085 - .011, -.0), (w / 2 + .0035, s * .085 + .011, .012), M['brass'], .001)]
    o.append(lathe([(0, h), (.030, h), (.029, h + .003), (.022, h + .0025), (.018, h + .005), (0, h + .006)], M['gilt'], (0, 0, 0), 28)); return o
def link(r, e, w, n, t):   # one chain link: a flat ring, three-sided in section
    c, v, f = [r - e, r + w - e * .3, r + w + e * .3, r + e, r - w + e * .3, r - w - e * .3], [], []
    for p in c: d = (p - r).normalized(); v += [p + n * t, p + d * t * 1.2, p - n * t - d * t * .4]
    for i in range(6):
        for k in range(3): a, b = 3 * i, 3 * ((i + 1) % 6); f.append((a + k, b + k, b + (k + 1) % 3, a + (k + 1) % 3))
    return boxuv(obj('link', v, f, M['brass'], True, coll='vx'))
def hanging_lamp(z):
    """Brass kerosene lamp on three chains under a white glass shade; the ring hangs at height z."""
    b, o = M['brass'], []; T = room['tall']; o.append(lathe([(0, T - .036), (.07, T - .036), (.065, T - .05), (.03, T - .062), (.012, T - .085), (0, T - .088)], b, seg=32)); o.append(lathe([(0, z + .62), (.05, z + .62), (.075, z + .60), (.07, z + .605), (.02, z + .645), (.008, z + .67), (0, z + .67)], b, seg=30)); o.append(tube([(0, 0, z + .66), (0, 0, T - .08)], .005, b, 8))
    R_ = .185; o.append(lathe([(R_ - .004, z), (R_ + .006, z), (R_ + .008, z + .012), (R_ + .002, z + .02), (R_ - .004, z + .018), (R_ - .004, z)], b, seg=48)); o.append(lathe([(R_ - .002, z + .017), (R_ * .97, z + .05), (R_ * .86, z + .10), (R_ * .64, z + .142), (R_ * .40, z + .165), (.05, z + .185), (.052, z + .20)], M['opal'], seg=48))
    for i in range(3):
        a = i * tau / 3 + .5; c, s = cos(a), sin(a); o.append(tube([(R_ * c, R_ * s, z + .01), ((R_ + .022) * c, (R_ + .022) * s, z + .03), ((R_ + .010) * c, (R_ + .010) * s, z + .055)], .004, b, 8)); p, q = V(((R_ + .010) * c, (R_ + .010) * s, z + .055)), V((.045 * c, .045 * s, z + .61)); n = 22
        for k in range(n): t = (k + .5) / n; e = (q - p) / n; x = (q - p).normalized(); y = V((0, 0, 1)).cross(x).normalized(); w = y if k % 2 else x.cross(y); r = p + (q - p) * t; o.append(link(r, e * .62, w * .0042, x.cross(w), .0012))
        o.append(tube([(R_ * c, R_ * s, z + .006), (.12 * c, .12 * s, z - .045), (.062 * c, .062 * s, z - .035)], .0045, b, 8))
    o.append(lathe([(0, z - .125), (.006, z - .125), (.010, z - .112), (.005, z - .102), (.022, z - .094), (.052, z - .075), (.068, z - .045), (.064, z - .018), (.034, z - .002), (.032, z + .006), (0, z + .006)], b, seg=36)); o.append(lathe([(.028, z + .006), (.034, z + .012), (.033, z + .030), (.012, z + .036), (0, z + .036)], b, seg=26))
    for i in range(36): a = i / 36 * tau; c, s = cos(a) * (R_ + .003), sin(a) * (R_ + .003); o.append(lathe([(0, 0), (.0045, -.008), (.006, -.034), (0, -.052)], M['crystal'], (c, s, z - .004), 5))
    o.append(lathe([(.024, z + .034), (.032, z + .058), (.036, z + .078), (.030, z + .105), (.022, z + .135), (.021, z + .25)], M['chimney'], seg=26, coll='glass')); return o
def fern(at, k=1.0, n=42):
    """Boston fern: arching fronds with paired leaflets."""
    g = random.Random(21); v, f = [], []
    for i in range(n):
        a = i * 2.39996 + g.uniform(-.2, .2); u = i / n; L = k * (.20 + .26 * u) * g.uniform(.85, 1.1); up = 1.25 - 1.15 * u + g.uniform(-.1, .1); c, s = cos(a), sin(a); P, x, z, th = [], .01 + .02 * u, 0, up; m = 20
        for j in range(m + 1): P.append(V((x * c, x * s, z))); x += L / m * cos(th); z += L / m * sin(th); th -= (.055 + .075 * u + .05 * j / m)
        for j in range(1, m):
            p = P[j]; d = (P[j + 1] - P[j - 1]).normalized(); sd = d.cross(V((0, 0, 1))).normalized(); nn = sd.cross(d); t = j / m; w = k * .050 * sin(pi * min(1, t * .86 + .12)) ** .8 * g.uniform(.9, 1.08); b = L / m * .48
            for q in (-1, 1): tip = p + sd * (q * w) + d * (w * .28) - nn * (w * .22 * g.uniform(.4, 1.5)); mid = p + sd * (q * w * .5) + d * (w * .1); e = len(v); v += [p - d * b * .5, mid - d * b * 1.0, tip, mid + d * b * 1.0 , p + d * b * .5]; f.append((e, e + 1, e + 2, e + 3, e + 4))
        for j in range(m): e = len(v); w = .0011; sd = V((-s, c, 0)); v += [P[j] - sd * w, P[j] + sd * w, P[j + 1] + sd * w * .7, P[j + 1] - sd * w * .7]; f.append((e, e + 1, e + 2, e + 3))
    return move(obj('fern', v, f, M['fern'], coll='vx'), at)
def plant_stand(h=.78):
    m, o = M['ebony'], []; o += [lathe([(0, h - .024), (.135, h - .024), (.145, h - .016), (.142, h), (0, h)], m, seg=40), lathe([(0, .17), (.028, .17), (.040, .19), (.026, .22), (.018, .27), (.024, .40), (.034, .52), (.036, .56), (.022, .59), (.030, .61), (.022, .63), (.026, .69), (.06, h - .024)], m, seg=28)]
    for i in range(3): a = i * tau / 3 + .3; c, s = cos(a), sin(a); o.append(tube([(.02 * c, .02 * s, .235), (.08 * c, .08 * s, .235), (.135 * c, .135 * s, .12), (.165 * c, .165 * s, .022), (.195 * c, .195 * s, .014)], .0135, m, 12))
    o.append(lathe([(0, 0), (.062, 0), (.068, .008), (.062, .018), (.074, .04), (.098, .085), (.108, .125), (.106, .142), (.118, .150), (.118, .160), (.104, .162), (.100, .148), (0, .146)], M['majolica'], (0, 0, h), 44)); o.append(obj('soil', [(.1 * cos(i / 24 * tau), .1 * sin(i / 24 * tau), h + .148) for i in range(24)], [tuple(range(24))], M['soil'], coll='vx')); return o + [fern((0, 0, h + .145))]
def fire_tools():
    b, s, o = M['brass'], M['steel'], []; o += [lathe([(0, 0), (.085, 0), (.090, .010), (.070, .022), (.02, .034), (.012, .05), (.012, .30), (.018, .31), (.010, .33), (.010, .60), (.020, .612), (.010, .63), (.018, .65), (.014, .672), (0, .68)], b, seg=30)]
    for i in range(3):
        a = i * tau / 3; c, q = cos(a), sin(a); r = .058; o.append(tube([(0, 0, .56), (.035 * c, .035 * q, .575), (r * c, r * q, .555), ((r + .006) * c, (r + .006) * q, .575)], .0035, b, 6)); x, y = r * c, r * q; o += [tube([(x, y, .07), (x, y, .54)], .0045, s, 8), lathe([(0, 0), (.005, 0), (.010, .012), (.006, .03), (.011, .05), (.013, .068), (.006, .082), (.008, .092), (0, .098)], b, (x, y, .535), 16)]
        if i == 0: v = [(x + w * .036, y + .003 + .010 * abs(w) + d, z) for z, d in ((.04, 0), (.08, .004), (.15, .010)) for w in (-1, -.5, 0, .5, 1)]; f = [(5 * j + k, 5 * j + k + 1, 5 * j + k + 6, 5 * j + k + 5) for j in range(2) for k in range(4)]; g = obj('shovel', v, f, s, True, coll='vx'); z_ = g.modifiers.new('s', 'SOLIDIFY'); z_.thickness = .002; apply(g); g['bake'] = 'vx'; o.append(boxuv(g))
        if i == 1: o.append(tube([(x, y, .08), (x, y, .05), (x + .02, y, .035)], .0045, s, 6))
        if i == 2: o += [tube([(x, y, .40), (x + k * .018, y, .25), (x + k * .010, y, .09), (x + k * .004, y, .06)], .0035, s, 6) for k in (-1, 1)]
    return o
def scuttle():
    """Brass helmet scuttle with coal."""
    b, o = M['brass'], []; n, P = 32, []
    for t, r, z, tip in ((0, .075, .035, 0), (.2, .10, .05, .0), (.45, .135, .11, .01), (.7, .150, .18, .03), (.9, .150, .235, .07), (1, .158, .262, .10)): P.append([(r * cos(i / n * tau) * 1.18 + tip * max(0, cos(i / n * tau)) * .7, r * sin(i / n * tau) * .86, z + tip * max(0, cos(i / n * tau)) - tip * .3 * max(0, -cos(i / n * tau))) for i in range(n + 1)])
    g = grid(P, b); m = g.modifiers.new('s', 'SOLIDIFY'); m.thickness = .003; apply(g); g['bake'] = 'vx'; o.append(boxuv(g)); o += [lathe([(0, 0), (.080, 0), (.084, .006), (.060, .018), (.055, .030), (.075, .037), (0, .037)], b, seg=32), tube([(0, -.128, .235), (-.03, -.10, .36), (-.045, 0, .415), (-.03, .10, .36), (0, .128, .235)], .006, b, 10), tube([(-.17, 0, .20), (-.23, 0, .19), (-.235, 0, .12), (-.155, 0, .10)], .006, b, 10)]; g_ = random.Random(2)
    for i in range(34):
        r = g_.uniform(.018, .036); a, q = g_.uniform(0, tau), .115 * g_.random() ** .5; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(q * cos(a) * 1.1, q * sin(a) * .8, .185 + .035 * (1 - q / .115) + g_.uniform(0, .02))); c = bpy.context.object; c.rotation_euler = [g_.random() * 3 for _ in range(3)]; c.scale = (1, g_.uniform(.7, 1.2), g_.uniform(.6, .9)); bpy.context.view_layer.update(); c.matrix_basis = c.matrix_world.copy(); c.data.materials.append(M['coal']); [c.data.uv_layers.remove(u) for u in list(c.data.uv_layers)]; c['bake'] = 'vx'; boxuv(c); o.append(c)
    return o
def yarn(r, m, at, seed):
    g = random.Random(seed); o = [lathe([(r * .97 * sin(pi * i / 10), r * .97 * -cos(pi * i / 10)) for i in range(11)], m, seg=18)]; v, f = [], []
    for k in range(17):
        n = V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); off = g.uniform(-.55, .55) * r; q = (r * r - off * off) ** .5; e = len(v); N = 22; h = r * .055
        for i in range(N): t = i / N * tau; d = (a * cos(t) * q + b * sin(t) * q + n * off); w = d.normalized(); v += [d - n * h, d + w * h * .9, d + n * h]
        for i in range(N): j = (i + 1) % N; f += [(e + 3 * i, e + 3 * j, e + 3 * j + 1, e + 3 * i + 1), (e + 3 * i + 1, e + 3 * j + 1, e + 3 * j + 2, e + 3 * i + 2)]
    s = boxuv(obj('yarn', v, f, m, True, coll='vx')); p = s.data.polygons[0]; s.data.flip_normals() if p.normal.dot(p.center) < 0 else None; return move(o + [s], at)
def slate_board(w=.27, h=.20):
    o = [quad('slate', [(-w / 2, -h / 2, .008), (w / 2, -h / 2, .008), (w / 2, h / 2, .008), (-w / 2, h / 2, .008)])]; b = .024
    for s in (-1, 1): x0, x1 = sorted((s * w / 2, s * (w / 2 + b))); o.append(box((x0, -h / 2 - b, 0), (x1, h / 2 + b, .012), M['pine'], .003, 1)); y0, y1 = sorted((s * h / 2, s * (h / 2 + b))); o.append(box((-w / 2, y0, .001), (w / 2, y1, .0112), M['pine'], .002, 0))
    return o
def block(c, at, turn, s=.042):
    o = [box((-s / 2, -s / 2, 0), (s / 2, s / 2, s), M['pine'], .002)]; h = s / 2 + .0004; q = s * .46; r = RECT
    o.append(quad('block' + c[0], [(-q, -q, s + .0004), (q, -q, s + .0004), (q, q, s + .0004), (-q, q, s + .0004)])); o += [move(quad('block' + c[1 + i % 2], [(-q, -h, s / 2 - q), (q, -h, s / 2 - q), (q, -h, s / 2 + q), (-q, -h, s / 2 + q)]), (0, 0, 0), i * pi / 2) for i in range(4)]; return move(o, at, turn)
def writing_slope():
    """Lap desk of walnut bound in brass; leather on the slope."""
    w, d, h0, h1, o = .19, .135, .035, .095, []; m = M['walnut']; v = [(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w, -d, h0), (w, -d, h0), (w, d, h1), (-w, d, h1)]; g = obj('slope', v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, coll='vx'); bevel(g, .003); apply(g); g['bake'] = 'vx'; o.append(boxuv(g, 0)); n = V((0, -(h1 - h0), 2 * d)).normalized(); up = V((0, 2 * d, h1 - h0)).normalized(); c = V((0, 0, (h0 + h1) / 2)); L = (4 * d * d + (h1 - h0) ** 2) ** .5 / 2
    P = lambda x, y, z=0: c + V((x, 0, 0)) + up * y + n * z; o.append(boxuv(obj('leather', [P(-w + .022, -L + .022, .0008), P(w - .022, -L + .022, .0008), P(w - .022, L - .05, .0008), P(-w + .022, L - .05, .0008)], [(0, 1, 2, 3)], M['bgreen'], coll='vx'))); o.append(rim([P(-w + .02, -L + .02), P(w - .02, -L + .02), P(w - .02, L - .048), P(-w + .02, L - .048)], [(0, 0), (.0005, .0012), (.003, .0012), (.0035, 0)], M['gilt'], n))
    for s in (-1, 1): o.append(box((s * w - .002 if s > 0 else -w - .001, -d - .001, 0), (s * w + .001 if s > 0 else -w + .002, -d + .018, h0 + .002), M['brass'], .0005))
    o.append(box((-.014, -d - .0015, .008), (.014, -d + .001, .028), M['brass'], .0005)); t = math.atan2(h1 - h0, 2 * d); o.append(sheet('letter', .125, .19, P(-.03, -.005, .002), .06, .003, 0)); o[-1].matrix_basis = Matrix.Translation(P(-.03, -.008, .0016)) @ Matrix.Rotation(t, 4, 'X') @ Matrix.Rotation(.07, 4, 'Z'); o += [tube([P(.045, -.07, .006), P(.085, .07, .006)], .0032, M['ebony'], 8), tube([P(.045, -.07, .006), P(.039, -.092, .003)], .0014, M['steel'], 6)]; return o
def inkstand():
    o = [box((-.09, -.045, 0), (.09, .045, .014), M['ebony'], .004)]
    for s in (-1, 1): o += [lathe([(0, .014), (.024, .014), (.026, .020), (.024, .048), (.014, .054), (.014, .060), (.010, .060), (.010, .05), (0, .05)], M['inkglass'], (s * .055, .008, 0), 18), lathe([(0, .060), (.015, .060), (.016, .066), (.010, .074), (.004, .080), (0, .081)], M['brass'], (s * .055, .008, 0), 18)]
    return o + [tube([(-.075, -.03, .019), (.07, -.027, .019)], .003, M['bred'], 8)]
def handbell():
    return [lathe([(.040, 0), (.043, .003), (.038, .016), (.030, .036), (.026, .056), (.018, .068), (.006, .072)], M['brass'], seg=30), lathe([(0, .068), (.008, .070), (.006, .078), (.010, .090), (.013, .115), (.011, .140), (.007, .148), (.010, .156), (.006, .166), (0, .168)], M['ebony'], seg=20)]
def mantel_scarf(x0, y0, y1, z, drop=.15, depth=.18):
    """Plush scarf along the mantel shelf (front edge at x0, facing -x), cut in points and fringed."""
    n = 96; P, U = [], []; per = 5
    for i in range(n + 1):
        t = i / n; y = y0 + (y1 - y0) * t; k = abs(sin(pi * t * per)); d = drop * (.62 + .38 * k ** .8); w = .004 * sin(t * 57) + .003 * sin(t * 31); P.append([(x0 + depth, y, z + .003), (x0 + .02, y, z + .003), (x0 + .003, y, z + .002), (x0 - .004, y, z - .008), (x0 - .006 + w * .4, y, z - d * .45), (x0 - .007 + w, y, z - d)]); U.append([(t * (y1 - y0) / .5, v) for v in (.36, .04, 0, -.02, -.02 - d, -.02 - 2 * d)])
    g = grid(P, M['plush'], U); g.data.flip_normals() if g.data.polygons[0].normal.z < 0 else None; return [g, strip([V(r[-1]) + V((-.001, 0, .008)) for r in P], .045)]
