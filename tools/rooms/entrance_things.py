"""Furniture and small things of the vestibule: the school bell in its cast-iron stand, a visitors' table, a glazed case of school things, hats and coats."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
from PIL import ImageDraw, ImageFont, ImageFilter
FONT = f'{ROOT}/assets/fonts/'; Z_ = V((0, 0, 1)); M = {}

# ---------- shapes ----------
def tube(pts, r, material, seg=10, coll='vx', closed=False, k=5):
    """Round bar along a smooth curve through pts. r may be a list, one radius for each point."""
    P = [V(p) for p in pts]; n = len(P); rr = r if isinstance(r, (list, tuple)) else [r] * n; C, Q = [], []; k = 1 if n == 2 else k; seg = max(5, seg)
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; o_, e = P[i - 1] if closed or i else a * 2 - b, P[(i + 2) % n] if closed or i + 2 < n else b * 2 - a
        for j in range(k): t = j / k; C.append(.5 * (2 * a + (b - o_) * t + (2 * o_ - 5 * a + 4 * b - e) * t * t + (3 * a - o_ - 3 * b + e) * t ** 3)); Q.append(rr[i] + (rr[(i + 1) % n] - rr[i]) * t)
    if not closed: C.append(P[-1]); Q.append(rr[-1])
    m = len(C); D = [(C[(i + 1) % m] - C[i - 1]) if closed or 0 < i < m - 1 else (C[1] - C[0] if i == 0 else C[-1] - C[-2]) for i in range(m)]; D = [d.normalized() for d in D]; x = D[0].orthogonal().normalized(); v, f, uv = [], [], []; sz = MATS[material.name][0]; run = R.random()
    for i in range(m):
        x = (x - D[i] * x.dot(D[i])).normalized(); y = D[i].cross(x); v += [C[i] + (x * math.cos(q * math.tau / seg) + y * math.sin(q * math.tau / seg)) * Q[i] for q in range(seg)]
    for i in range(m if closed else m - 1):
        j = (i + 1) % m; ln = (C[j] - C[i]).length; c = math.tau * max(rr) / seg / sz
        for q in range(seg): z = (q + 1) % seg; f.append((i * seg + q, i * seg + z, j * seg + z, j * seg + q)); uv += [(run, q * c), (run, (q + 1) * c), (run + ln / sz, (q + 1) * c), (run + ln / sz, q * c)]
        run += ln / sz
    if not closed: f += [tuple(range(seg))[::-1], tuple(range((m - 1) * seg, m * seg))]; uv += [(0, 0)] * (2 * seg)
    if MATS[material.name][1] == 'v': uv = [(b, a) for a, b in uv]
    o = obj('tube', v, f, material, True, uv, coll); o.data.set_sharp_from_angle(angle=math.radians(50)); return o
def loft(rings, material, caps=True, sharp=40, uvs=None, close=True):
    """Skin over a row of rings that all have the same number of points."""
    n = len(rings[0]); v = [V(p) for q in rings for p in q]; f, uv = [], []; m = n if close else n - 1
    for i in range(len(rings) - 1):
        for j in range(m): k = (j + 1) % n; f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); uv += [uvs(i, j), uvs(i, j + 1), uvs(i + 1, j + 1), uvs(i + 1, j)] if uvs else []
    if caps and close: f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]; uv += [(0, 0)] * (2 * n) if uvs else []
    o = obj('loft', v, f, material, True, uv or None, 'vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o if uvs else boxuv(o)
def standing(o, at, n=(0, -1, 0)):
    """Turns a lathed piece so that its axis points along n."""
    T_ = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = T_ @ x.matrix_basis
    return o
def rim(x0, y0, x1, y1, z, profile, m): return sweep([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], profile, m, closed=True, side=-1)
def made(fn):
    """Everything a function builds, as a list."""
    old = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in old]
def fine(o, f):
    for x in (o if isinstance(o, list) else [o]): x['fine'] = f
    return o
def screw(at, n, m, r=.004):
    o = lathe([(0, 0), (r, 0), (r, r * .15), (r * .75, r * .45), (0, r * .5)], m, seg=10); return standing(o, at, n)
def bolt(at, n, m, r=.012):
    a = lathe([(0, 0), (r * 1.5, 0), (r * 1.5, r * .22), (0, r * .22)], m, seg=16); b = lathe([(0, r * .2), (r, r * .2), (r, r * .95), (r * .8, r * 1.1), (0, r * 1.1)], m, seg=6); return standing([a, b], at, n)

# ---------- drawn surfaces ----------
def noise(h, cells, r, o=4, w=None): return ornament.noise(h, w or h, cells, r, o)
def keep(art, name, make):
    """name: file stem, with a number to raise when the drawing changes. make returns {d: array, n: array, r: array}."""
    def done(): return {k: f'{art}/{name}_{k}.png' for k in 'dnr' if os.path.exists(f'{art}/{name}_{k}.png')}
    if not done():
        for k, a in make().items(): (a if isinstance(a, Image.Image) else Image.fromarray(np.asarray(a).clip(0, 255).astype(np.uint8))).save(f'{art}/{name}_{k}.png')
    return done()
def orm(rough, metal=0): return np.dstack([np.full_like(rough, 255.), rough.clip(.04, 1) * 255, np.full_like(rough, 255. * metal)])
def bell_skin(W=1024, H=1024):
    """Bell bronze. The picture is wrapped round the bell once and runs from the inside of the crown, over the lip, up to the top."""
    r = np.random.default_rng(12); a, b, c = noise(H, 3, r, 6), noise(H, 9, r, 5), noise(H, 70, r, 3); t = np.linspace(1, 0, H)[:, None] * np.ones((1, W))   # v runs upwards
    s = np.asarray(Image.fromarray(noise(H, 48, r, 3).astype(np.float32)).resize((W, 8), Image.BICUBIC).resize((W, H), Image.BICUBIC)); g = lambda m, w: np.exp(-((t - m) / w) ** 2)
    worn = (.95 * g(.505, .022) + .50 * g(.60, .06) + .16 + a * .75 + b * .25).clip(0, 1); col = np.array((78, 54, 33.)) * (1 - worn[..., None]) + np.array((168, 124, 70.)) * worn[..., None]; col *= (1 + s * .34 + c * .16 + b * .30)[..., None]
    dirt = (.75 * g(.765, .012) + .6 * g(.815, .010) + .55 * g(.56, .010) + .5 * g(.98, .03) + .25 * (s > .12) * (t > .55)).clip(0, .85) * (.8 + b).clip(0, 1); col += (np.array((38, 30, 22.)) - col) * dirt[..., None]
    green = ((b * 1.2 + s * .7 - .22) * 2.2).clip(0, .45) * (.35 + g(.79, .05) + g(.97, .06)).clip(0, 1); col += (np.array((86, 112, 92.)) - col) * green[..., None]; col[t < .47] *= .62
    scr = np.zeros((H, W), np.float32); im = Image.fromarray(scr); d = ImageDraw.Draw(im)
    for _ in range(90): x, y = r.uniform(0, W), r.uniform(0, H); q = r.uniform(-.5, .5); l = r.uniform(8, 60); d.line((x, y, x + l * math.cos(q), y + l * math.sin(q)), fill=float(r.uniform(.2, .8)), width=1)
    scr = np.asarray(im); col *= (1 + scr * .35)[..., None]; rough = (.56 - worn * .22) + dirt * .3 + green * .5 + c * .10 + a * .1 - scr * .08; return {'d': col, 'r': orm(rough, 1)}
def cast_iron(S=512):
    r = np.random.default_rng(3); a, b, c = noise(S, 4, r, 5), noise(S, 24, r, 4), noise(S, 90, r, 2); col = np.array((33, 31, 30.))[None, None] * (1 + a * .5 + c * .5)[..., None]; rust = ((a + b * .9 - .22) * 3).clip(0, .7)[..., None]; col = col * (1 - rust) + np.array((74, 45, 29.)) * rust
    return {'d': col, 'n': ornament.relief(b * .35 + c * .8, 1.6), 'r': orm(.60 + rust[..., 0] * .35 + c * .15)}
def tin(S=512):
    r = np.random.default_rng(5); a, b, c = noise(S, 3, r, 5), noise(S, 30, r, 4), noise(S, 100, r, 2); col = np.array((132, 130, 124.))[None, None] * (1 + a * .55 + c * .16 + b * .25)[..., None]; rust = ((b * .8 + a * .5 + c * .4 - .30) * 2.4).clip(0, .55)[..., None]; col = col * (1 - rust) + np.array((92, 66, 46.)) * rust
    z = orm(.44 + a * .25 + b * .15 + rust[..., 0] * .4); z[..., 2] = (1 - rust[..., 0]) * 150; return {'d': col, 'n': ornament.relief(a * 3 + b * .5, 1.0), 'r': z}
def paper(S, seed, base=(228, 216, 188)):
    r = np.random.default_rng(seed); h, w = S; n = max(h, w); a, c = noise(n, 3, r, 5)[:h, :w], noise(n, 120, r, 2)[:h, :w]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h); q = np.array(base, float)[None, None] * (1 + a * .10 + c * .035)[..., None]; k = np.exp(-e * 26)[..., None]; return q * (1 - k * np.array((.12, .19, .32)))
def font(name, s): return ImageFont.truetype(FONT + name, s)
def guest_pages(W=1024, H=640):
    """Two empty pages of a visitors' book: faint blue lines, a red rule for the date and one for the place."""
    im = Image.fromarray(paper((H, W), 4, (196, 181, 148)).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    for p in (0, W // 2):
        for i in range(17): y = 96 + i * 31; d.line((p + 14, y, p + W // 2 - 14, y), fill=(62, 80, 116, 175), width=2)
        for x in (96, 372): d.line((p + x, 58, p + x, H - 22), fill=(158, 62, 52, 125), width=2)
        d.line((p + 14, 60, p + W // 2 - 14, 60), fill=(158, 62, 52, 140), width=2); d.line((p + 14, 65, p + W // 2 - 14, 65), fill=(158, 62, 52, 90), width=1)
    a = np.asarray(im, np.float32); x = np.abs(np.arange(W) - W / 2) / W; return {'d': a * (1 - .38 * np.exp(-x * 34))[None, :, None]}
def primer_pages(W=1024, H=704):
    """An alphabet page of the plainest kind."""
    im = Image.fromarray(paper((H, W), 9, (206, 188, 152)).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); ink = (38, 30, 24, 225); f, g = font('besley-latin-600-normal.woff2', 62), font('besley-latin-400-normal.woff2', 46)
    for i, c in enumerate('ABCDEFGHIJKL'): d.text((92 + (i % 3) * 142 + 36, 128 + (i // 3) * 142), f'{c} {c.lower()}', ink, font=f, anchor='mm')
    for i, t in enumerate(('a cat', 'a hen', 'a cup', 'the sun', 'We can read.')): d.text((W * .75 + 4, 130 + i * 112), t, ink, font=g, anchor='mm')
    d.line((W * .56, 636, W * .94, 636), fill=(38, 30, 24, 150), width=2); d.line((60, 636, W * .44, 636), fill=(38, 30, 24, 150), width=2); a = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), np.float32); x = np.abs(np.arange(W) - W / 2) / W; return {'d': a * (1 - .42 * np.exp(-x * 30))[None, :, None]}
def slate_face(text, W=768, H=544, seed=6):
    r = np.random.default_rng(seed); a, b, c = noise(W, 3, r, 6)[:H], noise(W, 12, r, 4)[:H], noise(W, 160, r, 2)[:H]; col = np.array((46, 49, 52.))[None, None] * (1 + a * .4 + c * .12)[..., None]; s = np.repeat(noise(W, 30, r, 3)[:H, :24].mean(1, keepdims=True), W, 1); wipe = (.09 + a * .28 + b * .12 + s * .3).clip(0, .26)[..., None]; col += (np.array((168, 170, 168.)) - col) * wipe
    im = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(im); f = font('playwrite-us-trad-latin-400-normal.woff2', 150)
    for i in range(1, 4): y = 330 * i - 60; d.line((40, y, W * 2 - 40, y + 3), fill=46, width=3)
    for i, t in enumerate(text): d.text((90 + i * 12, 330 * (i + 1) - 58), t, 235, font=f, anchor='ls')
    k = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255; k = (k * (1.05 + c * 2.6)).clip(0, 1)[..., None] * .82; col += (np.array((226, 226, 220.)) - col) * k; return {'d': col, 'r': orm(.52 + wipe[..., 0] + k[..., 0] * .3)}
def felt_noise(col, S=512, seed=4, amp=.18):
    r = np.random.default_rng(seed); a, c = noise(S, 5, r, 5), noise(S, 100, r, 2); return {'d': np.array(col, float)[None, None] * (1 + a * amp * 1.6 + c * amp)[..., None], 'n': ornament.relief(c + a * .5, 1.2)}
def straw(S=512):
    y, x = np.mgrid[0:S, 0:S]; r = np.random.default_rng(1); n = noise(S, 40, r, 3); w = np.sin(y * math.tau / 32) * .5 + .5; t = np.sin((x + (y // 32 % 2) * 8) * math.tau / 16) * .5 + .5; h = w * .7 + t * .5; return {'d': np.array((206, 176, 118.))[None, None] * (.66 + h * .30 + n * .3)[..., None], 'n': ornament.relief(h, 1.6)}
def wool(col, S=512, seed=2):
    y, x = np.mgrid[0:S, 0:S]; r = np.random.default_rng(seed); n, c = noise(S, 6, r, 5), noise(S, 128, r, 2); q = np.abs((x % 32) - 16) * 2; t = np.sin((y + q) * math.tau / 16) * .5 + .5; return {'d': np.array(col, float)[None, None] * (.80 + t * .28 + n * .3 + c * .35)[..., None], 'n': ornament.relief(t * .5 + c * 1.2, .9)}

def materials(art):
    F = lambda n, stem, fn, **k: M.__setitem__(n, mat(n, files=keep(art, stem, fn), **k))
    F('bell bronze', 'bellskin7', bell_skin, size=1, metal=1.0); F('stand iron', 'castiron2', cast_iron, size=.22, nscale=.45, res=512); F('tinplate', 'tin6', tin, size=.45, metal=1.0, res=512)
    F('guest book pages', 'guest5', guest_pages, size=1, rough=.9, color=(.66, .66, .66)); F('primer pages', 'primer4', primer_pages, size=1, rough=.92, color=(.85, .85, .85)); F('slate one', 'slate5', lambda: slate_face(['a  b  c  d', 'e  f  g  h']), size=1); F('slate two', 'slateb5', lambda: slate_face(['1  2  3  4', '5  6  7  8'], seed=8), size=1)
    F('hat felt', 'hatfelt2', lambda: felt_noise((74, 62, 52), seed=6, amp=.12), size=.25, rough=.95, res=512); F('straw', 'straw3', straw, size=.12, rough=.7, res=512); F('coat wool', 'coatwool3', lambda: wool((52, 50, 50)), size=.10, rough=1, res=512)
    M['linen'] = mat('case linen', 'hessian_230', .16, (1.9, 1.75, 1.45), 1, nscale=.3)
    M['ribbon'] = mat('ribbon', color=(.018, .017, .020), rough=.55); M['steel'] = mat('nib steel', color=(.42, .42, .43), rough=.3, metal=1.0); M['horn'] = mat('horn', color=(.075, .045, .028), rough=.3); M['page edge'] = mat('page edges', color=(.62, .54, .39), rough=.95)
    M['red cloth'] = mat('book cloth red', 'poly_wool_herringbone', .16, (.50, .10, .07), .9, nscale=.25); M['green cloth'] = mat('book cloth green', 'poly_wool_herringbone', .16, (.20, .34, .20), .9, nscale=.25); M['blue cloth'] = mat('book cloth blue', 'poly_wool_herringbone', .16, (.17, .25, .42), .9, nscale=.25)
    M['tin'] = M['tinplate']; M['cherry'] = mat('cherry', 'lacquered_cherry_wood', .6, (.55, .42, .36), .8, nscale=.5); M['wine'] = mat('pen lacquer', color=(.10, .012, .012), rough=.22)
    M['calf'] = mat('book leather', 'brown_leather', .5, (.62, .40, .30), .8, nscale=.5); M['ink'] = mat('ink', color=(.004, .005, .012), rough=.08); M['ink glass'] = mat('ink bottle glass', color=(.72, .80, .76), rough=.05, glass=True, double=True); M['case glass'] = mat('vitrine glass', color=(.97, .985, .975), rough=.02, glass=True)
    M['shade green'] = mat('green shade', color=(.002, .030, .013), rough=.10); M['shade opal'] = mat('shade lining', color=(.85, .82, .74), rough=.35, emissive=(.55, .41, .25)); M['maple'] = mat('maple', 'oak_veneer_01', .7, (.95, .74, .50), .8, nscale=.4); M['nickel'] = mat('worn nickel', color=(.55, .52, .47), rough=.30, metal=1.0); M['copper'] = mat('old copper', color=(.55, .235, .115), rough=.30, metal=1.0); M['rubber'] = mat('rubber', color=(.022, .020, .018), rough=.75)
    M['blot'] = mat('blotting paper', color=(.44, .29, .25), rough=1); M['holland'] = mat('holland cloth', 'hessian_230', .22, (.95, .92, .72), 1, nscale=.18, thin=.5); return M

# ---------- the bell ----------
def bell(bx, by, PH, iron, oak, stone, brass, rope, hw=.40):
    """Bronze bell of about 52 cm in a cast-iron stand, with its yoke, rope wheel and rope, on a panelled oak plinth with a stone top."""
    w0 = hw - .045
    box((bx - w0 + .012, by - w0 + .012, .09), (bx + w0 - .012, by + w0 - .012, PH - .07), oak, .002, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = bx + sx * (w0 - .035), by + sy * (w0 - .035); box((x - .038, y - .038, .10), (x + .038, y + .038, PH - .065), oak, .005, 2)
    for z0, z1 in ((.10, .185), (PH - .15, PH - .065)):
        for s in (-1, 1): box((bx - w0 + .07, by + s * w0 - .012, z0), (bx + w0 - .07, by + s * w0 + .001, z1), oak, .003, 0); box((bx + s * w0 - .012, by - w0 + .07, z0), (bx + s * w0 + .001, by + w0 - .07, z1), oak, .003, 1)
    P0 = [(0, 0), (-.004, .010), (-.013, .015), (-.024, .010), (-.030, .002)]; P0 = [(-a, b - .004) for a, b in P0]
    for s in (-1, 1):
        for ax in (0, 1):
            f = (lambda u, z: (bx + u, by + s * w0, z)) if ax == 0 else (lambda u, z: (bx + s * w0, by + u, z)); e = w0 - .073; q = [f(-e, .185), f(e, .185), f(e, PH - .15), f(-e, PH - .15)]; up = V((0, s, 0)) if ax == 0 else V((s, 0, 0)); d = (V(q[1]) - V(q[0])).normalized(); sweep(q, P0, oak, up=up, closed=True, side=1 if up.cross(d).z > 0 else -1)
    rim(bx - w0, by - w0, bx + w0, by + w0, 0, [(0, 0), (.040, 0), (.040, .075), (.034, .085), (.022, .092), (.018, .108), (.008, .116), (0, .118)], oak)
    rim(bx - w0, by - w0, bx + w0, by + w0, PH - .075, [(0, 0), (.006, .002), (.010, .012), (.024, .022), (.030, .036), (.030, .040)], oak)
    t = .036; rim(bx - hw, by - hw, bx + hw, by + hw, PH - t, [(-.02, 0), (.028, 0), (.034, .005), (.035, .012), (.030, .019), (.024, .022), (.022, .028), (.016, .034), (.008, t), (-.02, t)], stone); box((bx - hw + .004, by - hw + .004, PH - t + .002), (bx + hw - .004, by + hw - .004, PH - .0002), stone, 0, 0)
    pv = PH + .72; P = (bx, by, pv); H8 = [(-.024, -.012), (.024, -.012), (.024, -.004), (.006, -.0035), (.006, .0035), (.024, .004), (.024, .012), (-.024, .012), (-.024, .004), (-.006, .0035), (-.006, -.0035), (-.024, -.004), (-.024, -.012)]
    for s in (-1, 1):   # side frames: ribbed legs that curve in to the bearing, a cast ring and a bar between them
        x_ = bx + s * .335; Z = lambda z: PH + z
        for k in (-1, 1):
            sweep([(x_, by + k * y, Z(z)) for y, z in ((.262, .016), (.235, .035), (.212, .09), (.190, .17), (.165, .27), (.135, .38), (.100, .50), (.070, .59), (.048, .66), (.040, .70))], [(b, a) for a, b in H8], iron, up=(1, 0, 0)); box((x_ - .042, by + k * .245 - .055, PH), (x_ + .042, by + k * .245 + .055, PH + .020), iron, .007); bolt((x_ + .020, by + k * .272, PH + .020), Z_, iron, .009); bolt((x_ - .020, by + k * .272, PH + .020), Z_, iron, .009)
        q = [(x_, by - .200, Z(.135)), (x_, by - .10, Z(.165)), (x_, by, Z(.175)), (x_, by + .10, Z(.165)), (x_, by + .200, Z(.135))]; sweep(q, [(b, a * .8) for a, b in H8], iron, up=(1, 0, 0))
        standing(lathe([(.058, -.009), (.074, -.009), (.077, -.005), (.077, .005), (.074, .009), (.058, .009), (.055, .005), (.055, -.005), (.058, -.009)], iron, seg=36), (x_, by, Z(.45)), (1, 0, 0)); tube([(x_, by - .112, Z(.45)), (x_, by - .074, Z(.45))], .009, iron, 8); tube([(x_, by + .074, Z(.45)), (x_, by + .112, Z(.45))], .009, iron, 8); tube([(x_, by, Z(.525)), (x_, by, Z(.66))], .010, iron, 8); tube([(x_, by, Z(.375)), (x_, by, Z(.18))], .008, iron, 8)
        box((x_ - .032, by - .070, pv - .040), (x_ + .032, by + .070, pv - .020), iron, .005); standing(lathe([(.0155, -.034), (.036, -.034), (.040, -.029), (.040, .029), (.036, .034), (.0155, .034)], iron, seg=32), (x_, by, pv), (1, 0, 0))
        for k in (-1, 1): bolt((x_, by + k * .056, pv - .020), Z_, iron, .008)
        lathe([(0, 0), (.006, 0), (.006, .010), (.011, .012), (.012, .026), (.008, .030), (0, .031)], brass, (x_, by, pv + .038), 16)
    # everything that swings
    mz = pv - .560; prof = [(0, .425), (.085, .420), (.118, .395), (.130, .35), (.137, .28), (.148, .20), (.168, .13), (.196, .075), (.222, .03), (.236, .006), (.243, .0005), (.250, 0), (.257, .004), (.260, .012), (.258, .024), (.252, .040), (.243, .054), (.2405, .0575), (.2415, .0610), (.2385, .0645), (.2345, .0665), (.230, .076), (.212, .100), (.194, .134), (.180, .172), (.1705, .212), (.1645, .250), (.1610, .284), (.1595, .296), (.1625, .2985), (.1630, .3030), (.1605, .3055), (.1580, .3080), (.1575, .3170), (.1600, .3195), (.1605, .3240), (.1580, .3265), (.1555, .329), (.153, .352), (.147, .384), (.135, .410), (.114, .430), (.086, .442), (.062, .447), (0, .449)]
    prof = [(r * 1.0, z) for r, z in prof]; b = lathe(prof, M['bell bronze'], (bx, by, mz), 80); ln = [0]; [ln.append(ln[-1] + math.dist(prof[j], prof[j + 1])) for j in range(len(prof) - 1)]; T_ = ln[-1]; l = b.data.uv_layers['uv'].data; key = sorted((z, r, i) for i, (r, z) in enumerate(prof))
    for f in b.data.polygons:
        A = []
        for li in f.loop_indices: c = b.data.vertices[b.data.loops[li].vertex_index].co; r_, z = math.hypot(c.x - bx, c.y - by), c.z - mz; j = min(range(len(prof)), key=lambda i: (prof[i][0] - r_) ** 2 + (prof[i][1] - z) ** 2); A.append([li, (math.atan2(c.y - by, c.x - bx) / math.tau) % 1, ln[j] / T_, r_])
        u = [a[1] for a in A if a[3] > 1e-4]
        for li, x, t_, r_ in A:
            if r_ < 1e-4: x = sum(u) / len(u) if max(u) - min(u) < .5 else 0
            elif max(u) - min(u) > .5 and x < .5: x += 1
            l[li].uv = (x, t_)
    mv = [b]; crown = mz + .447
    mv.append(lathe([(0, -.004), (.074, -.004), (.076, .004), (.070, .012), (.050, .016), (.046, .028), (0, .028)], iron, (bx, by, crown), 36)); yk = []
    for i in range(-14, 15):   # the yoke: a heavy bar that dips to the bell and tapers to its gudgeons
        x = i / 14 * .305; a = abs(i) / 14; dip = -.060 * math.exp(-(a / .30) ** 2) + .030 * math.exp(-((a - .60) / .28) ** 2); hh = .030 - .010 * a + .012 * math.exp(-(a / .22) ** 2); dd = .036 - .014 * a + .012 * math.exp(-(a / .2) ** 2); yk.append([(bx + x, by + dd * (abs(math.cos(q)) ** .55) * (1 if math.cos(q) > 0 else -1), pv + dip + hh * (abs(math.sin(q)) ** .55) * (1 if math.sin(q) > 0 else -1)) for q in [math.tau * (k + .5) / 16 for k in range(16)]])
    mv.append(loft(yk, iron)); mv += [box((bx - .046, by - .040, crown + .024), (bx + .046, by + .040, pv - .055), iron, .010)]
    for s in (-1, 1): mv += bolt((bx + s * .030, by, pv - .020 + .001), Z_, iron, .009); mv.append(standing(lathe([(0, 0), (.026, 0), (.028, .004), (.028, .012), (.0155, .018), (.0150, .075 if s < 0 else .150), (0, .075 if s < 0 else .150)], iron, seg=24), (bx + s * .298, by, pv), (s, 0, 0)))
    xw = bx + .412; rw = .285   # grooved wheel for the rope, on the far side
    mv.append(standing(lathe([(rw - .012, -.010), (rw - .004, -.015), (rw + .013, -.017), (rw + .015, -.013), (rw + .004, -.004), (rw + .002, 0), (rw + .004, .004), (rw + .015, .013), (rw + .013, .017), (rw - .004, .015), (rw - .012, .010), (rw - .015, 0), (rw - .012, -.010)], iron, seg=88), (xw, by, pv), (1, 0, 0))); mv.append(standing(lathe([(0, -.026), (.030, -.026), (.036, -.018), (.036, .018), (.030, .026), (0, .026)], iron, seg=28), (xw, by, pv), (1, 0, 0))); mv += bolt((xw + .026, by, pv), (1, 0, 0), iron, .011)
    for i in range(6): a = i * math.tau / 6 + .26; c, s = math.cos(a), math.sin(a); mv.append(tube([(xw, by + .030 * c, pv + .030 * s), (xw, by + .15 * c, pv + .15 * s), (xw, by + (rw - .010) * c, pv + (rw - .010) * s)], [.013, .0085, .012], iron, 8, k=3))
    for x in mv: x['move'] = 'bell'; x['pivot'] = P; x['fine'] = .05
    ck = [lathe([(0, 0), (.012, .002), (.032, .018), (.041, .044), (.035, .070), (.018, .092), (.011, .112), (.0095, .20), (.0095, .36), (.014, .385), (.016, .40), (.010, .418), (0, .42)], iron, (bx, by, mz + .012), 28)]
    for x in ck: x['move'] = 'clapper'; x['pivot'] = P; x['fine'] = .05
    room['move'] = {'bell': {'axis': [1, 0, 0]}, 'clapper': {'axis': [1, 0, 0], 'amp': .38}}
    line = [V((xw, by + rw * math.sin(q) * -1 * 1.012, pv + rw * math.cos(q) * 1.012)) for q in [k * math.pi / 2 / 12 for k in range(-3, 13)]]; e = line[-1]; line += [V((xw, e.y - .001 * k, pv - .045 * k)) for k in range(1, 11)]; fine(cord(line, .0062, rope), .10); e = line[-1]
    lathe([(0, .030), (.0075, .028), (.012, .016), (.011, .006), (.008, 0), (.010, -.010), (.017, -.040), (.0185, -.062), (.015, -.090), (.011, -.108), (.013, -.120), (.011, -.132), (0, -.135)], oak, tuple(e), 22); return pv
def cord(line, r, m, lay=.034):
    """Three-strand rope laid along a line."""
    P = [V(p) for p in line]; L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]; n = max(8, round(L[-1] / lay * 5)); C = []; j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        C.append(P[j].lerp(P[j + 1], (s - L[j]) / max(1e-6, L[j + 1] - L[j])))
    out = []; x = (C[1] - C[0]).orthogonal().normalized(); fr = []
    for i in range(n + 1): d = (C[min(n, i + 1)] - C[max(0, i - 1)]).normalized(); x = (x - d * x.dot(d)).normalized(); fr.append((x.copy(), d.cross(x)))
    for q in range(3): out.append(tube([C[i] + (fr[i][0] * math.cos(q * math.tau / 3 + i / 5 * math.tau) + fr[i][1] * math.sin(q * math.tau / 3 + i / 5 * math.tau)) * r * .52 for i in range(n + 1)], r * .56, m, 5, k=1))
    return out

# ---------- tables ----------
LEG = [(.0, 0), (.017, 0), (.020, .006), (.020, .016), (.015, .026), (.017, .036), (.025, .050), (.027, .068), (.022, .090), (.016, .102), (.018, .110), (.022, .118), (.024, .16), (.028, .30), (.030, .40), (.029, .455), (.022, .492), (.018, .500), (.024, .508), (.031, .524), (.031, .540), (.024, .556), (.020, .562), (.026, .570), (.030, .580), (.030, .590)]
def table(cx, cy, w, d, h, m, drawer=None, knob=None):
    """Oak table with turned legs, a stretcher and a moulded top. The leg profile is drawn for .59 m under a square block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2; i = .055; zt = h - .028; za = zt - .115; k = (za - .02) / .59
    for x in (x0 + i, x1 - i):
        for y in (y0 + i, y1 - i): lathe([(r, z * k) for r, z in LEG], m, (x, y, 0), 28); box((x - .031, y - .031, za - .022), (x + .031, y + .031, zt), m, .003, 2); box((x - .026, y - .026, .135), (x + .026, y + .026, .205), m, .004, 2)
    for y in (y0 + i - .012, y1 - i - .010): box((x0 + i + .03, y, za), (x1 - i - .03, y + .022, zt), m, .002, 0)
    for x in (x0 + i, x1 - i): box((x - .011, y0 + i + .03, za), (x + .011, y1 - i - .03, zt), m, .002, 1); box((x - .013, y0 + i + .02, .150), (x + .013, y1 - i - .02, .190), m, .005, 1)
    box((x0 + i + .008, cy - .014, .152), (x1 - i - .008, cy + .014, .188), m, .005, 0)
    n = 3; b = (d + .0) / n
    for q in range(n): fine(box((x0, y0 + q * b + (.0004 if q else 0), zt), (x1, y0 + (q + 1) * b, h), m, .0012, 0), .10)   # three boards, planed flush
    for (a, c) in (((x0, y0), (x1, y0)),): sweep([(a[0], a[1], zt), (c[0], c[1], zt)], [(0, 0), (.004, 0), (.010, .006), (.012, .014), (.009, .022), (.003, .028), (0, .028)], m, side=-1)
    for s in (-1, 1): p = [(cx + s * w / 2, cy - s * -1 * -d / 2, zt), (cx + s * w / 2, cy + s * d / 2, zt)]; sweep(p, [(0, 0), (.004, 0), (.010, .006), (.012, .014), (.009, .022), (.003, .028), (0, .028)], m, side=-1)
    if drawer:
        for c in drawer: fy = y0 + i - .012; box((c - .19, fy - .006, za + .014), (c + .19, fy + .004, zt - .010), m, .002, 0); standing(lathe([(0, 0), (.012, 0), (.012, .003), (.006, .006), (.006, .014), (.013, .020), (.015, .027), (.011, .033), (0, .034)], knob, seg=20), (c, fy - .006, (za + zt) / 2), (0, -1, 0))
def curl(cx, cy, z, w, d, m, pages, sag=.012, edge=None, turn=0):
    """An open book lying flat: the pages rise from the fold and fall to the edges. w x d is the whole spread."""
    def go():
        n = 28; prof = []
        for i in range(n + 1): s = i / n * 2 - 1; a = abs(s); prof.append((s * w / 2, .006 + sag * (1 - (1 - min(1, a / .28)) ** 2.2) * (1 - .55 * max(0, a - .28) / .72)))
        v = [(x, y, h) for y in (-d / 2, d / 2) for x, h in prof]; k = n + 1; o = obj('pages', v, [(i, i + 1, i + 1 + k, i + k) for i in range(n)], pages, True, [q for i in range(n) for q in ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))], 'vx'); o['fine'] = .035
        for y, s in ((-d / 2, 1), (d / 2, -1)): v = [(x, y, h * q) for q in (0, 1) for x, h in prof]; f = [(i, i + 1, i + 1 + k, i + k)[::s] for i in range(n)]; boxuv(obj('edge', v, f, M['page edge'], coll='vx'))
        for s in (-1, 1): h = prof[0][1]; q = [(s * w / 2, -d / 2, 0), (s * w / 2, d / 2, 0), (s * w / 2, d / 2, h), (s * w / 2, -d / 2, h)]; boxuv(obj('edge', q, [(0, 1, 2, 3)[::s]], M['page edge'], coll='vx'))
        for s in (-1, 1): box((min(s * .004, s * (w / 2 + .007)), -d / 2 - .007, -.0035), (max(s * .004, s * (w / 2 + .007)), d / 2 + .007, .0005), m, .0012, 1)
        box((-.012, -d / 2 - .007, -.0038), (.012, d / 2 + .007, -.0012), m, .001, 1)
    o = made(go); move(o, (cx, cy, z + .0040), turn); return o
def book(w, d, h, cloth, at, turn=0):
    """A closed book lying down, spine to the left, with overhanging boards and a rounded back."""
    def go():
        t = .0028; box((0, -d / 2, 0), (w, d / 2, t), cloth, .001, 1); box((0, -d / 2, h - t), (w, d / 2, h), cloth, .001, 1); box((.004, -d / 2 + .004, t), (w - .004, d / 2 - .004, h - t), M['page edge'], 0, 1); q = [(.004 - .008 * math.sin(math.pi * i / 8), h / 2 - (h / 2) * math.cos(math.pi * i / 8)) for i in range(9)]; loft([[(x, y, z) for x, z in q] + [(x + .0022, y, h - (h - z)) for x, z in q[::-1]] for y in (-d / 2, d / 2)], cloth)
    o = made(go); move(o, at, turn, pivot=(w / 2, 0, 0)); return o
def pen(at, turn):
    def go(): standing(lathe([(0, 0), (.0022, 0), (.0032, .02), (.0040, .05), (.0034, .10), (.0024, .165), (.0014, .178), (0, .179)], M['wine'], seg=12), (0, 0, .0042), (1, 0, 0)); standing(lathe([(.0030, 0), (.0034, -.004), (.0034, -.016), (.0026, -.018), (0, -.018)], M['nickel'], seg=12), (0, 0, .0042), (1, 0, 0)); v = [(-.016, -.0024, .0052), (-.016, .0024, .0052), (-.026, .0028, .0046), (-.026, -.0028, .0046), (-.040, 0, .0014)]; o = obj('nib', v, [(0, 1, 2, 3), (3, 2, 4)], M['steel'], coll='vx'); boxuv(o)
    o = made(go); return fine(move(o, at, turn), .05)
def inkstand(at, m, turn=0):
    """A brass tray with a groove for pens and a pressed-glass well."""
    def go():
        rim(-.105, -.055, .105, .055, .004, [(-.004, 0), (.004, 0), (.008, .006), (.010, .013), (.006, .015), (.003, .010), (-.004, .004)], m); box((-.106, -.056, 0), (.106, .056, .0055), m, .002, 0)
        for x in (-.09, .09):
            for y in (-.04, .04): lathe([(0, -.004), (.006, -.004), (.007, 0), (0, .001)], m, (x, y, 0), 10)
        n = 28; pr = [(.030, .006), (.034, .009), (.034, .034), (.031, .040), (.017, .046), (.016, .053), (.019, .055), (.019, .058), (.013, .058), (.012, .046), (.022, .038), (.026, .034), (.026, .013), (0, .012)]; lathe(pr, M['ink glass'], (.045, .014, 0), n)['bake'] = 'glass'; lathe([(0, .0125), (.0255, .0125), (.0255, .028), (0, .028)], M['ink'], (.045, .014, 0), 24)
        lid = made(lambda: lathe([(0, 0), (.020, 0), (.021, .004), (.018, .010), (.010, .015), (.005, .017), (.006, .021), (.004, .025), (0, .026)], m, seg=24)); move(lid, (.045, .036, .062), 0); lid[0].matrix_basis = Matrix.Translation((.045, .042, .070)) @ Matrix.Rotation(-1.15, 4, 'X')
        lathe([(0, .006), (.016, .006), (.018, .010), (.016, .020), (.020, .026), (.020, .029), (.014, .028), (.012, .016), (0, .014)], m, (-.055, .018, 0), 22)
    return fine(move(made(go), at, turn), .06)
def blotter(at, turn):
    def go():
        n = 14; q = [(-.060 + .12 * i / n, .004 + .030 * (abs(i / n * 2 - 1)) ** 2) for i in range(n + 1)]; loft([[(x, y, z) for x, z in q] + [(x, y, .040) for x, z in q[::-1]] for y in (-.030, .030)], M['cherry']); loft([[(x, y, z - .0018) for x, z in q] + [(x, y, z) for x, z in q[::-1]] for y in (-.0305, .0305)], M['blot']); box((-.062, -.032, .039), (.062, .032, .044), M['cherry'], .002, 0); lathe([(0, 0), (.007, 0), (.006, .008), (.012, .018), (.013, .026), (.008, .032), (0, .033)], M['cherry'], (0, 0, .043), 20)
    return fine(move(made(go), at, turn), .06)
def desk_lamp(at, m, watts=7, turn=0):
    """Office lamp of the 1910s: brass foot and arm, a green cased-glass shade over one bulb."""
    x, y, z = at; lathe([(0, 0), (.088, 0), (.092, .004), (.090, .011), (.074, .018), (.050, .023), (.030, .034), (.018, .048), (.012, .060), (.010, .075)], m, at, 40); lathe([(.010, .07), (.0085, .12), (.0125, .128), (.0125, .138), (.0080, .146), (.0075, .285), (.011, .292), (.014, .304), (.010, .316), (.004, .322), (0, .323)], m, at, 20)
    c = V((x, y - .070, z + .300)); tube([(x, y, z + .300), (x, y - .028, z + .318), (x, y - .055, z + .322), (x, y - .070, z + .333)], .0052, m, 8)
    def shade(k, mt, flip):   # a trough: half an ellipse in section, rounded at its ends
        n, g = 32, 13; v, f = [], []
        for i in range(n + 1):
            s = i / n * 2 - 1; e = max(.0, 1 - abs(s) ** 5) ** .5; r1, r2 = (.074 + k) * (.42 + .58 * e), (.062 + k) * (.40 + .60 * e)
            for j in range(g + 1): a = -.20 + (math.pi + .40) * j / g; v.append((c.x + s * (.122 + k), c.y + r1 * math.cos(a) * (1 + .10 * (math.sin(a) < .3)), c.z - .030 + r2 * math.sin(a) + (.004 if math.sin(a) < 0 else 0)))
        for i in range(n):
            for j in range(g): q = (i * (g + 1) + j, i * (g + 1) + j + 1, (i + 1) * (g + 1) + j + 1, (i + 1) * (g + 1) + j); f.append(q if flip else q[::-1])
        for i, s in ((0, 0), (n, 1)): b = i * (g + 1); q = tuple(range(b, b + g + 1)); f.append(q if s == flip else q[::-1])
        o = obj('shade', v, f, mt, True, coll='vx'); boxuv(o); o['fine'] = .04; return o
    shade(0, M['shade green'], False); shade(-.0028, M['shade opal'], True); lathe([(0, 0), (.013, 0), (.013, .006), (.008, .010), (.006, .018), (0, .019)], m, (c.x, c.y, c.z + .031), 18); tube([(c.x + .050, c.y - .050, c.z - .040), (c.x + .050, c.y - .052, c.z - .10)], .0010, m, 5); lathe([(0, 0), (.0035, .002), (.0045, .007), (.002, .012), (0, .012)], m, (c.x + .050, c.y - .052, c.z - .112), 10); lamp((c.x, c.y, c.z - .050), watts, (1, .72, .42), .025)
    tube([(x, y + .08, z + .008), (x + .02, y + .13, z + .004), (x + .01, y + .185, z + .004), (x + .01, y + .215, z - .06)], .0028, M['rubber'], 6)
def standing_frame(x, y, z, w, h, m, card, key, id_, view, to, oval=True):
    """A small easel frame with an oval or a plain mount, facing the room (towards -y). The browser hangs the picture on its anchor."""
    b = .030 if oval else .024; prof = [(0, 0), (0, .009), (.004, .012), (.010, .010), (.016, .015), (.022, .012), (.026, .006), (.026, 0)]; yb = y + .004; zc = z + .026 + b + h / 2; a, c = w / 2 + b, h / 2 + b; q = [(x - a, yb, zc - c), (x + a, yb, zc - c), (x + a, yb, zc + c), (x - a, yb, zc + c)]; up = V((0, -1, 0)); d = V((1, 0, 0)); fine(sweep(q, prof, m, up=up, closed=True, side=-1 if up.cross(d).z > 0 else 1), .06)
    if not oval: b_ = [(x + e * (w / 2 - .003), y - .0055, zc + f * (h / 2 - .003)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = 64 if oval else 4; inn = b_ if not oval else [(x + (w / 2 - .0045) * math.cos(t), y - .0055, zc + (h / 2 - .003) * math.sin(t)) for t in [math.tau * i / n for i in range(n)]]; out = []
    for i in range(n) if oval else ():
        t = math.tau * i / n; cx_, sx_ = math.cos(t), math.sin(t); k = min(a / abs(cx_) if abs(cx_) > 1e-6 else 9, c / abs(sx_) if abs(sx_) > 1e-6 else 9); out.append((x + k * cx_, y - .0055, zc + k * sx_))
    if not oval: out = [(x + e * a, y - .0055, zc + f * c) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for sx in (-1, 1) if oval else ():   # the board has true corners
        for sz in (-1, 1): i = min(range(n), key=lambda i: (out[i][0] - x - sx * a) ** 2 + (out[i][2] - zc - sz * c) ** 2); out[i] = (x + sx * a, y - .0055, zc + sz * c)
    o = obj('mount', inn + out, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], card, coll='vx'); o.data.flip_normals() if o.data.polygons[0].normal.y > 0 else None; boxuv(o); o['fine'] = .03
    o = obj('bevel', inn + [(px, y - .0002, zc + (pz - zc) * 1.012) for px, _, pz in inn], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat('mount core', color=(.84, .82, .76), rough=.9), True, coll='vx'); o.data.flip_normals() if V(o.data.polygons[0].normal).dot(V((x, y, zc)) - V(inn[0])) < 0 else None; boxuv(o); o['fine'] = .03
    box((x - a + .002, yb, zc - c + .002), (x + a - .002, yb + .006, zc + c - .002), M['ribbon'], .001); s = made(lambda: box((x - .028, yb + .006, z), (x + .028, yb + .010, zc + .02), M['ribbon'], .001)); s[0].matrix_basis = Matrix.Translation((0, yb + .006, zc)) @ Matrix.Rotation(.42, 4, 'X') @ Matrix.Translation((0, -yb - .006, -zc))
    for s_ in (-1, 1): lathe([(0, 0), (.007, 0), (.009, .006), (.006, .014), (.008, .024), (0, .028)], m, (x + s_ * (a + .008), yb - .004, z), 16)
    photo(key, [(x - w / 2, y - .001, zc - h / 2), (x + w / 2, y - .001, zc - h / 2), (x + w / 2, y - .001, zc + h / 2), (x - w / 2, y - .001, zc + h / 2)], V((0, -1, 0))); anchor(id_, (x, y + .0015, zc), (0, -1, 0), w, h, view=view, to=to)

# ---------- school things in the glazed case ----------
def slate(at, turn, face, lean=0, w=.265, d=.195):
    def go():
        t = .011; e = .026
        for y in (-1, 1): box((-w / 2, min(y * d / 2, y * (d / 2 - e)), 0), (w / 2, max(y * d / 2, y * (d / 2 - e)), t), M['maple'], .004, 0)
        for x in (-1, 1): box((min(x * w / 2, x * (w / 2 - e)), -d / 2 + e * .5, .0006), (max(x * w / 2, x * (w / 2 - e)), d / 2 - e * .5, t - .0006), M['maple'], .003, 1)
        v = [(-w / 2 + e, -d / 2 + e, t - .004), (w / 2 - e, -d / 2 + e, t - .004), (w / 2 - e, d / 2 - e, t - .004), (-w / 2 + e, d / 2 - e, t - .004)]; obj('slate', v, [(0, 1, 2, 3)], face, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], coll='vx')['fine'] = .05
        for x in (-1, 1):
            for y in (-1, 1): lathe([(0, t), (.0022, t), (.0015, t + .0008), (0, t + .001)], M['tin'], (x * (w / 2 - .013), y * (d / 2 - .013), 0), 8)
    o = made(go); move(o, (0, 0, 0), turn)
    for q in o: q.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(lean, 4, 'X') @ q.matrix_basis
    return fine(o, .06)
def hand_bell(at, m):
    lathe([(0, .076), (.030, .072), (.036, .05), (.045, .025), (.058, .004), (.061, 0), (.0635, .003), (.061, .010), (.0535, .024), (.0465, .040), (.0415, .060), (.0395, .074), (.0345, .083), (.022, .0885), (.012, .0895), (.012, .0935), (0, .0935)], m, at, 48); lathe([(.0085, .092), (.0125, .097), (.0115, .103), (.0090, .108), (.0110, .118), (.0155, .140), (.0165, .158), (.0130, .176), (.0095, .184), (.0135, .192), (.0145, .200), (.0095, .208), (0, .210)], M['cherry'], at, 24); lathe([(0, .004), (.008, .008), (.010, .016), (.006, .024), (.002, .030), (.002, .07)], M['stand iron'], at, 12)
def pail(at, turn=.5):
    """A tin lunch pail with a pressed lid and a wire bail."""
    def go():
        r = .072; h = .135; T_ = M['tin']; lathe([(0, .003), (r - .004, .003), (r - .002, 0), (r + .001, .001), (r + .001, .005), (r, .008), (r, .030), (r + .0016, .032), (r + .0016, .035), (r, .037), (r, h - .024), (r + .0016, h - .022), (r + .0016, h - .019), (r, h - .017), (r, h)], T_, seg=48); lathe([(r + .001, h - .012), (r + .0032, h - .012), (r + .0032, h + .002), (r + .001, h + .005), (r - .006, h + .006), (r - .010, h + .003), (.030, h + .003), (.026, h + .006), (0, h + .007)], T_, seg=48); lathe([(0, h + .006), (.010, h + .006), (.009, h + .010), (.013, h + .016), (.011, h + .021), (0, h + .022)], M['ribbon'], seg=16)
        for s in (-1, 1): box((s * r - .003, -.010, h - .044), (s * r + .003, .010, h - .016), T_, .002); tube([(s * (r + .003), 0, h - .030), (s * (r + .010), 0, h - .031), (s * (r + .010), 0, h - .022)], .0014, M['steel'], 6)
        a = .95; tube([(-(r + .010), 0, h - .024)] + [((r + .010) * math.cos(t), -math.sin(a) * .088 * math.sin(t), h - .024 + math.cos(a) * .088 * math.sin(t)) for t in [math.pi * (1 - i / 10) for i in range(1, 10)]] + [((r + .010), 0, h - .024)], .0014, M['steel'], 6, k=3); q = (0, -math.sin(a) * .088, h - .024 + math.cos(a) * .088); tube([(-.032, q[1] + .003, q[2] - .002), (0, q[1], q[2]), (.032, q[1] + .003, q[2] - .002)], [.0052, .0062, .0052], M['cherry'], 10)
    return fine(move(made(go), at, turn), .07)
def ruler(at, turn):
    def go():
        box((-.1525, -.014, 0), (.1525, .014, .0045), M['maple'], .0012, 0)
        for i in range(49): x = -.1525 + .00635 * i + .0001; l = .0105 if i % 4 == 0 else .0065 if i % 2 == 0 else .004; obj('tick', [(x - .0003, .0136 - l, .0046), (x + .0003, .0136 - l, .0046), (x + .0003, .0136, .0046), (x - .0003, .0136, .0046)], [(0, 1, 2, 3)], M['ribbon'], uvs=[(0, 0)] * 4, coll='vx')
    return move(made(go), at, turn)
def vitrine(x0, y0, x1, y1, z, h, m, lining):
    """Brass-edged glass box, open to the wall side, which is a lined board."""
    e = .013; B = lambda a, b, al=None: fine(box(a, b, m, .0018, al), .12); box((x0, y0, z), (x1, y1, z + .012), lining, .002, 0); box((x0 + .002, y1 - .012, z + .010), (x1 - .002, y1 - .001, z + h - .003), lining, .001, 0)
    for x in (x0, x1 - e):
        for y in (y0, y1 - e): B((x, y, z + e), (x + e, y + e, z + h - e), 2)
        for zz in (z, z + h - e): B((x, y0, zz), (x + e, y1, zz + e), 1)
    for y in (y0, y1 - e):
        for zz in (z, z + h - e): B((x0 + e, y, zz), (x1 - e, y + e, zz + e), 0)
    G = [[(x0 + .006, y0 + .006, z), (x1 - .006, y0 + .006, z), (x1 - .006, y0 + .006, z + h - .006), (x0 + .006, y0 + .006, z + h - .006)], [(x0 + .006, y0, z + h - .006), (x1 - .006, y0, z + h - .006), (x1 - .006, y1, z + h - .006), (x0 + .006, y1, z + h - .006)], [(x0 + .006, y1, z), (x0 + .006, y0, z), (x0 + .006, y0, z + h - .006), (x0 + .006, y1, z + h - .006)], [(x1 - .006, y0, z), (x1 - .006, y1, z), (x1 - .006, y1, z + h - .006), (x1 - .006, y0, z + h - .006)]]
    for q in G: boxuv(obj('pane', q, [(0, 1, 2, 3)], M['case glass'], coll='glass'))
    lock = ((x0 + x1) / 2, y0, z + .0065); standing(lathe([(0, 0), (.011, 0), (.011, .0015), (.008, .003), (0, .003)], m, seg=20), lock, (0, -1, 0)); box((lock[0] - .001, y0 - .0036, z + .003), (lock[0] + .001, y0 - .002, z + .009), M['ribbon'], 0)

# ---------- hats, a coat, a stand for them ----------
def hat(at, turn, m, band, kind='fedora', tilt=0):
    """Felt hat with a pinched crown and a snapped brim, or a flat straw one."""
    def go():
        n = 56; flat = kind == 'boater'; rows = []
        pr = [(.150, .000), (.151, .003), (.148, .005), (.092, .005), (.0885, .009), (.0880, .070), (.085, .077), (.075, .080), (.035, .081), (.0, .081)] if flat else [(.140, .002), (.1415, .005), (.139, .0075), (.120, .0060), (.100, .0060), (.0925, .011), (.0905, .030), (.0880, .060), (.0850, .090), (.0790, .108), (.066, .117), (.045, .113), (.022, .104), (.0, .100)]
        for r, z in pr:
            q = []
            for i in range(n):
                t = math.tau * i / n; c, s = math.cos(t), math.sin(t); rx, ry = r * 1.0, r * 1.18; h = z
                if not flat:
                    if r > .095: k = (r - .095) / .046; h += k * (.016 * abs(c) ** 1.6 - (.017 if s < 0 else -.010) * abs(s) ** 2)   # brim: up at the sides, down in front
                    elif z > .06: k = min(1, (z - .06) / .045); rx *= 1 - .26 * k * max(0, -s) ** 1.2 * abs(c) ** .5; h += .012 * k * s + (.0 if r < .02 else .006 * k * (abs(c) - .5))
                q.append((rx * c, ry * s, h))
            rows.append(q)
        loft(rows, m, caps=False, sharp=60); r0, r1 = (.0888, .0884) if flat else (.0934, .0905); h0, h1 = (.010, .042) if flat else (.012, .036)
        loft([[(r * math.cos(t), r * 1.18 * math.sin(t), h) for t in [math.tau * i / n for i in range(n)]] for r, h in ((r0, h0), (r0 + .0008, h0), (r1 + .0012, h1), (r1 - .001, h1))], band, caps=False); x = r0 + .001; box((x - .001, -.020, h0 + .002), (x + .0035, .020, h1 - .002), band, .001); box((x + .001, -.005, h0 + .001), (x + .0052, .005, h1 - .001), band, .001)
        under = [[(p[0] * .998, p[1] * .998, p[2] - .0028) for p in rows[k]] for k in ((0, 3, 4, 5, 7) if flat else (0, 4, 5, 8, 12))]; o = loft(under, m, caps=False, sharp=60); o.data.flip_normals()
    o = made(go); move(o, (0, 0, 0), turn)
    for q in o: q.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, 'X') @ q.matrix_basis
    return fine(o, .06)
def coat(at, turn, m, h=1.02):
    """An overcoat hung by its loop: the cloth gathers at the hook, widens over the shoulders and falls in folds."""
    def go():
        n = 72; rows = []; ph = [R.random() * 6 for _ in range(6)]
        for i in range(34):
            q = i / 33; z = -q * h; w = .030 + .155 * (1 - math.exp(-q * 9)) + .045 * q; d = .026 + .066 * (1 - math.exp(-q * 7)) + .040 * q; fold = (.10 + .90 * min(1, q * 2.4)); ring_ = []
            for j in range(n):
                t = math.tau * j / n; c, s = math.cos(t), math.sin(t); k = 1 + fold * (.115 * math.sin(6 * t + ph[0] + .5 * math.sin(3 * q + ph[1])) + .075 * math.sin(11 * t + ph[2] + q * 1.4) + .03 * math.sin(19 * t + ph[3])); sg = lambda a, p: abs(a) ** p * (1 if a > 0 else -1); ring_.append((w * k * sg(c, .85), d * k * sg(s, .85) + .012 * math.sin(q * 5 + ph[4]), z + (.018 * math.sin(3 * t + ph[5]) if i == 33 else 0) - .05 * max(0, -s) * (q < .001)))
            rows.append(ring_)
        inner = [[(x * .97, y * .95, z + .002) for x, y, z in rows[k]] for k in (33, 30, 24)]; loft(rows + inner, m, caps=False, sharp=70)
        for s in (-1, 1):   # sleeves
            rr = []; path = [(s * .125, -.012, -.085), (s * .185, -.022, -.16), (s * .212, -.030, -.30), (s * .218, -.040, -.45), (s * .205, -.052, -.62), (s * .200, -.056, -.665)]
            for i in range(26):
                u = i / 25 * 5; a = min(4, int(u)); t = u - a; p = V(path[a]).lerp(V(path[a + 1]), t); g = (.070 - .018 * i / 25) if i else .055; rr.append([(p.x + g * .62 * math.cos(b) * (1 + .10 * math.sin(3 * b + i * .55) + .05 * math.sin(i * 1.3)), p.y + g * math.sin(b) * (1 + .09 * math.sin(2 * b + i * .8)), p.z + .010 * math.sin(b + i * .4)) for b in [math.tau * k / 20 for k in range(20)]])
            e = rr[-1]; c = sum((V(p) for p in e), V()) / 20; rr += [[tuple(c + (V(p) - c) * .86 + V((0, 0, .001))) for p in e], [tuple(c + (V(p) - c) * .82 + V((0, 0, .05))) for p in e]]; loft(rr, m, caps=False, sharp=70)
        def skin(q, t, o_=0):   # a point on the front of the coat, o_ metres out
            u = q * 33; i = min(32, int(u)); f = (t % math.tau) / math.tau * n; j = int(f) % n; g = f - int(f); A = lambda i: V(rows[i][j]).lerp(V(rows[i][(j + 1) % n]), g); p = A(i).lerp(A(i + 1), u - i); return p + V((math.cos(t) * .35, math.sin(t), 0)) * o_
        def patch(edge0, edge1, q0, q1, o_, k=18):   # cloth lying on the front between two edges, with a turned hem
            g = 6; T2 = []
            for i in range(k + 1): q = q0 + (q1 - q0) * i / k; a, b = edge0(i / k), edge1(i / k); T2.append([skin(q, a + (b - a) * j / g, o_ * (1 if 0 < j < g else .35)) for j in range(g + 1)] + [skin(q, a + (b - a) * j / g, -.004) for j in range(g, -1, -1)])
            loft(T2, m, sharp=60)
        c0 = -math.pi / 2; patch(lambda s: c0 - .20, lambda s: c0 + .10, .30, .995, .007)
        for s_ in (-1, 1): patch(lambda s: c0 + s_ * .02 * (1 - s) - .02 * s, lambda s: c0 + s_ * (.95 * (1 - s) ** .7 * (1 if s < .30 else .80) + .03), .035, .37, .012)
        for s_ in (-1, 1): patch(lambda s: c0 + s_ * .50, lambda s: c0 + s_ * 1.15, .56, .61, .007, 3)
        n2 = 30; cr = []   # the collar, turned down over the back
        for k, (o_, z) in enumerate(((.0, .004), (.012, .014), (.022, .006), (.034, -.035), (.040, -.075), (.036, -.078), (.026, -.040), (.012, .002))): cr.append([((.040 + o_ + .040 * (k > 2)) * math.cos(t) * (1 + .05 * math.sin(5 * t)), (.030 + o_ * .9) * math.sin(t), z - .022 - .035 * max(0, -math.sin(t))) for t in [-.9 + (math.pi + 1.8) * i / n2 for i in range(n2 + 1)]])
        loft(cr, m, caps=False, close=False, sharp=70)
        for i in range(3): standing(lathe([(0, 0), (.0125, 0), (.013, .002), (.0105, .0045), (.007, .0035), (0, .0035)], M['horn'], seg=16), tuple(skin(.41 + i * .13, c0 - .04, .0075)), (0, -1, 0))
        tube([(-.010, .004, -.012), (-.004, .002, .020), (.004, 0, .020), (.010, 0, -.012)], .0018, m, 6)
    o = made(go); move(o, at, turn); return fine(o, .08)
def hall_tree(x, y, wood, brass):
    """Bentwood stand: a turned pole, four bowed feet, scrolled hooks."""
    lathe([(0, .30), (.020, .30), (.024, .32), (.024, .40), (.019, .43), (.0175, 1.62), (.021, 1.64), (.026, 1.66), (.021, 1.68), (.021, 1.84), (.027, 1.86), (.029, 1.88), (.020, 1.905), (.012, 1.915), (.020, 1.935), (.022, 1.955), (.014, 1.975), (0, 1.98)], wood, (x, y, 0), 28)
    for i in range(4):
        a = i * math.pi / 2 + .5; c, s = math.cos(a), math.sin(a); q = lambda r, z: (x + r * c, y + r * s, z); tube([q(.024, .62), q(.060, .50), q(.120, .36), q(.185, .24), q(.225, .12), q(.262, .030), q(.300, .014)], .0135, wood, 10); standing(lathe([(0, 0), (.005, 0), (.004, .003), (0, .003)], brass, seg=8), q(.036, .60), (c, s, .3))
    tube([(x + .185 * math.cos(t), y + .185 * math.sin(t), .245) for t in [math.tau * i / 16 for i in range(16)]], .0095, wood, 10, closed=True, k=3); tips = []
    for i in range(6):
        a = i * math.pi / 3 + .15; c, s = math.cos(a), math.sin(a); q = lambda r, z: (x + r * c, y + r * s, z); tube([q(.018, 1.58), q(.060, 1.615), q(.115, 1.67), q(.150, 1.74), q(.142, 1.805), q(.108, 1.825), q(.090, 1.795), q(.104, 1.772)], [.011, .011, .0105, .0105, .010, .0095, .009, .008], wood, 10); tube([q(.018, 1.52), q(.055, 1.475), q(.095, 1.470), q(.112, 1.505), q(.098, 1.528)], [.010, .010, .0095, .009, .008], wood, 8); tips.append((q(.146, 1.835), q(.095, 1.480), a))
    solid(x - .24, y - .24, x + .24, y + .24); return tips

# ---------- odds and ends ----------
def cuspidor(at, m): lathe([(0, .004), (.075, .004), (.080, 0), (.086, .004), (.084, .012), (.076, .022), (.082, .036), (.104, .060), (.114, .088), (.108, .114), (.086, .134), (.062, .146), (.056, .158), (.066, .172), (.098, .188), (.120, .194), (.123, .198), (.119, .201), (.094, .195), (.060, .178), (.050, .160), (.052, .146), (.075, .120), (.080, .08), (0, .06)], m, at, 56)
def extinguisher(W, u, z, brass, copper):
    """Soda-acid fire extinguisher on its wall bracket: riveted copper, brass cap with a wheel, a rubber hose."""
    c = W('F', u, .115, z); lathe([(0, .012), (.060, .010), (.078, .004), (.083, 0), (.086, .004), (.086, .020), (.083, .024), (.083, .440), (.086, .444), (.086, .456), (.082, .462), (.076, .488), (.058, .515), (.036, .530), (.028, .536), (.028, .552), (.040, .556), (.040, .576), (.030, .582), (.012, .586), (0, .587)], copper, c, 52)
    lathe([(.0865, .004), (.0880, .007), (.0880, .018), (.0865, .021)], brass, c, 52); lathe([(.0835, .19), (.0850, .192), (.0850, .330), (.0835, .332)], brass, c, 52); lathe([(.0405, .556), (.0425, .559), (.0425, .573), (.0405, .576)], brass, c, 28)
    tube([c + V((math.cos(t) * .038, math.sin(t) * .038, .612)) for t in [math.tau * i / 14 for i in range(14)]], .006, brass, 8, closed=True, k=2); lathe([(0, .585), (.010, .585), (.010, .618), (0, .620)], brass, c, 14)
    for i in range(3): t = i * math.tau / 3; tube([c + V((0, 0, .612)), c + V((math.cos(t) * .036, math.sin(t) * .036, .612))], .004, brass, 6)
    h = c + V((-.075, .030, .492)); tube([c + V((-.056, .010, .505)), h, c + V((-.108, .045, .40)), c + V((-.112, .060, .20)), c + V((-.100, .070, .09)), c + V((-.070, .080, .075))], .0085, M['rubber'], 10); tube([c + V((-.074, .079, .076)), c + V((-.030, .090, .085)), c + V((.005, .094, .100))], [.010, .008, .005], brass, 10)
    slab_ = lambda a0, a1, z0, z1: box([min(p, q) for p, q in zip(W('F', u + a0, 0, z + z0), W('F', u + a1, .034, z + z1))], [max(p, q) for p, q in zip(W('F', u + a0, 0, z + z0), W('F', u + a1, .034, z + z1))], brass, .002); slab_(-.030, .030, .02, .07); tube([c + V((math.cos(t) * .092, math.sin(t) * .092, .045)) for t in [math.pi * (-.9 + 1.8 * i / 16) + math.pi / 2 for i in range(17)]], .0035, brass, 6)
def blind(W, u, w, z1, drop, brass, oak):
    """A holland roller blind, let down a little, with a scalloped hem board and a ring to pull it."""
    r = .017; zc = z1 - .035; a, b = W('L', u - w / 2 + .015, -.052, zc), W('L', u + w / 2 - .015, -.052, zc); tube([a, b], r, M['holland'], 14); n = 14; x = a.x + r; v = []
    for j in (0, 1, 2, 3):
        for i in range(n + 1): s = i / n; v.append((x - .0 + .0025 * math.sin(s * 7 + j) * j / 3, a.y + (b.y - a.y) * s, zc - (drop - .02) * j / 3))
    k = n + 1; f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(3) for i in range(n)]; o = obj('blind', v, f, M['holland'], True, coll='vx'); boxuv(o); o['fine'] = .12
    box((x - .006, a.y + .004, zc - drop - .008), (x + .006, b.y - .004, zc - drop + .022), oak, .003, 1); y = (a.y + b.y) / 2; tube([(x + .004, y, zc - drop - .006), (x + .005, y, zc - drop - .085)], .0011, M['holland'], 5); tube([(x + .005, y + .013 * math.cos(t), zc - drop - .098 + .013 * math.sin(t)) for t in [math.tau * i / 10 for i in range(10)]], .0017, brass, 6, closed=True, k=2)
def sash_fittings(W, u, z0, mid, w, brass):
    for s in (-1, 1): y = u + s * w * .24; o = W('L', y, -.085, z0 + .052); tube([o + V((0, -.032, 0)), o + V((.016, -.026, -.002)), o + V((.022, 0, -.004)), o + V((.016, .026, -.002)), o + V((0, .032, 0))], .0042, brass, 8)
    o = W('L', u, -.074, mid + .020); box(o - V((.012, .030, 0)), o + V((.012, .030, .004)), brass, .001); lathe([(0, .004), (.010, .004), (.010, .011), (.005, .014), (0, .015)], brass, o, 16); tube([o + V((0, 0, .011)), o + V((.006, .022, .012)), o + V((.012, .036, .013))], [.004, .0035, .0045], brass, 8)
def hinge(W, side, u, d, z, m):
    c = W(side, u, d, z); tube([c + V((0, 0, -.052)), c + V((0, 0, .052))], .0075, m, 10)
    for s in (-1, 1): lathe([(.0075, 0), (.0085, .002), (.006, .008), (.003, .013), (0, .014)] if s > 0 else [(0, -.014), (.003, -.013), (.006, -.008), (.0085, -.002), (.0075, 0)], m, c + V((0, 0, s * .052)), 12)
def switch(W, side, u, z, m):
    o = [min(p, q) for p, q in zip(W(side, u - .037, 0, z - .060), W(side, u + .037, .003, z + .060))], [max(p, q) for p, q in zip(W(side, u - .037, 0, z - .060), W(side, u + .037, .003, z + .060))]; box(*o, m, .001)
    for k, h, mt in ((.017, .006, M['page edge']), (-.017, .003, M['ribbon'])): standing(lathe([(0, 0), (.0085, 0), (.0085, .0015), (.0065, .002), (.0065, h), (.0055, h + .001), (0, h + .001)], mt, seg=20), W(side, u, .003, z + k), INTO[side])
    for k in (-.048, .048): screw(W(side, u, .003, z + k), INTO[side], m, .0035)
