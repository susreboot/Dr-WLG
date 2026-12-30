"""What people brought and left in the 1915 schoolhouse: carved desk tops, slates with practice on them, pen-and-ink exercises, a stereopticon, dinner pails, boot prints.
What the night schools really used comes from Wil Lou Gray's own report, The Laurens Advertiser, March 31, 1915: Palmer Method writing, farm arithmetic, stereopticon pictures of Yellowstone Park."""
from kit import *
import kit, ornament
import nightschool as ns
from nightschool import ART, SCRIPT, SERIF, rad, bar, face, scanmap
from PIL import ImageDraw, ImageFont, ImageFilter
TILT = Matrix.Rotation(rad(5.7), 4, 'X'); PRINT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
def put(objs, M):
    for o in objs: o.matrix_basis = M @ o.matrix_basis
    return objs
def fine(objs, f):
    for o in objs: o['fine'] = f
    return objs

# ---------- drawn surfaces ----------
def desk_tops(name, seed, W=1024, H=402):
    """Two desk tops above one another: old varnish, ink, rings, the pale strip where forearms rest, and what children cut into the wood."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dn'}
    if all(os.path.exists(q) for q in p.values()): return p
    g = np.random.default_rng(seed); r = random.Random(seed); wood = np.tile(scanmap('wood_table_worn', ('diffuse', 'col'), 904), (2, 2, 1)); D, N = [], []
    for k in range(2):
        a, b = r.randrange(400), r.randrange(400); d = wood[a:a + H, b:b + W].copy() * 255; n = lambda c, o=5: ornament.noise(W, W, c, g, o)[:H, :W]
        y = np.linspace(0, 1, H)[:, None]; big, mid, tiny = n(3), n(12), n(110); wear = np.clip((y - .62) / .38, 0, 1) ** 1.4 * np.clip(.75 + mid * 1.6, 0, 1); d = d * (1 + .14 * big[..., None]) * (1 - wear[..., None]) + (d * np.array([1.45, 1.42, 1.36]) + 14) * wear[..., None]
        d *= 1 - .30 * np.clip(mid * 2.2 + tiny * .5 - .15, 0, 1)[..., None] * np.array([.8, .9, 1])      # grime in patches
        cut = Image.new('L', (W, H)); e = ImageDraw.Draw(cut); e.line([(0, 34), (W, 34)], fill=235, width=5); e.line([(0, 56), (W, 56)], fill=120, width=2)
        def scratch(x, y_, dx, dy, v, w): e.line([(x, y_), (x + dx, y_ + dy)], fill=v, width=w)
        for _ in range(60): scratch(r.random() * W, r.uniform(.15, 1) * H, r.uniform(-90, 90), r.uniform(-16, 16), r.randint(18, 70), 1)
        cx = [r.uniform(.10, .30) * W, r.uniform(.42, .58) * W, r.uniform(.70, .88) * W]; r.shuffle(cx); jog = lambda q: [(x + r.uniform(-1.6, 1.6), z + r.uniform(-1.6, 1.6)) for x, z in q]
        def heart(x, z, s): e.line(jog([(x + s * .062 * 16 * math.sin(t) ** 3, z - s * .062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [i / 22 * math.tau for i in range(23)]]), fill=215, width=4)
        def tally(x, z): [e.line(jog([(x + i * 9, z), (x + i * 9 - 2, z + 34)]), fill=220, width=4) for i in range(4)]; e.line(jog([(x - 9, z + 28), (x + 38, z + 6)]), fill=220, width=4)
        def star(x, z, s): q = [(x + s * math.sin(i * math.tau * 2 / 5), z - s * math.cos(i * math.tau * 2 / 5)) for i in range(6)]; e.line(jog(q), fill=205, width=3)
        def grid(x, z, s): [(e.line(jog([(x + i * s, z), (x + i * s, z + 3 * s)]), fill=190, width=3), e.line(jog([(x, z + i * s), (x + 3 * s, z + i * s)]), fill=190, width=3)) for i in (1, 2)]; e.ellipse((x + 1.25 * s, z + 1.25 * s, x + 1.8 * s, z + 1.8 * s), outline=200, width=3); [e.line(jog([(x + .2 * s, z + .2 * s), (x + .8 * s, z + .8 * s)]), fill=200, width=3), e.line(jog([(x + .8 * s, z + .2 * s), (x + .2 * s, z + .8 * s)]), fill=200, width=3)]
        kinds = [lambda x, z: heart(x, z, 24), tally, lambda x, z: star(x, z, 24), lambda x, z: grid(x, z, 17), lambda x, z: (tally(x, z), tally(x + 56, z + 3))]; r.shuffle(kinds)
        for x, f in zip(cx, kinds): f(x, r.uniform(.42, .72) * H)
        for x in (r.uniform(.05, .9) * W for _ in range(5)): z = H - r.uniform(2, 9); e.line(jog([(x, H), (x + r.uniform(6, 16), z - 8)]), fill=200, width=5)     # nicks in the front edge
        soft = np.asarray(cut.filter(ImageFilter.GaussianBlur(.9)), np.float32) / 255; d *= 1 - .74 * soft[..., None]
        ink = Image.new('L', (W, H)); e = ImageDraw.Draw(ink)
        for _ in range(r.randint(3, 5)):
            x, z, s = r.uniform(.05, .95) * W, r.uniform(.16, .75) * H, r.uniform(7, 30); q = [(x + s * r.uniform(.72, 1.15) * math.cos(t), z + s * .8 * r.uniform(.72, 1.15) * math.sin(t)) for t in [i / 16 * math.tau for i in range(16)]]; e.polygon(q, fill=r.randint(130, 225))
            for _ in range(9): u, t = r.uniform(1.1, 2.6) * s, r.random() * 7; v = r.uniform(.8, 3.6); e.ellipse((x + u * math.cos(t) - v, z + u * math.sin(t) - v, x + u * math.cos(t) + v, z + u * math.sin(t) + v), fill=190)
        for x in (.275, .725): e.ellipse((W * x - 40, 44 - 30, W * x + 40, 44 + 34), fill=120); e.line([(W * x + 8, 70), (W * x + r.uniform(-6, 26), r.uniform(100, 170))], fill=120, width=r.randint(4, 9))   # round the inkwells
        x, z = r.uniform(.2, .8) * W, r.uniform(.4, .6) * H; e.ellipse((x - 46, z - 42, x + 46, z + 42), outline=66, width=6)
        i_ = np.asarray(ink.filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255 * np.clip(.82 + mid * 1.5 + tiny * .6, .25, 1)[..., None]; d = d * (1 - i_ * .86) + np.array([15, 18, 30]) * i_ * .86
        hgt = -soft * 3.4 + tiny * .30 + d.mean(2) * .006; dx = np.gradient(hgt, axis=1); dy = np.gradient(hgt, axis=0); nn = np.dstack([-dx, dy, np.ones_like(dx) * 1.15]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); D.append(d); N.append(nn * .5 + .5)
    for k, a in (('d', np.vstack(D)), ('n', np.vstack(N) * 255)): Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p[k])
    return p
def chalk_slates():
    """Six slates, two across and three down, written on with a slate pencil: strokes, letters, figures and the fertilizer sum from the 1915 report."""
    p = f'{ART}/slates1.png'
    if os.path.exists(p): return {'d': p}
    W, H = 512, 341; S = Image.new('RGB', (W * 2, H * 3)); f = lambda s, q=SCRIPT: ImageFont.truetype(q, s)
    def strokes(e):
        for j in range(4): z = 34 + j * 78; [e.line([(40 + i * 33 + 14, z), (40 + i * 33, z + 46)] if j % 2 == 0 else [(40 + i * 33 + 20 * math.cos(t) + 10, z + 24 + 21 * math.sin(t)) for t in np.linspace(.4, 5.6, 14)], fill=225, width=4) for i in range(13 if j < 3 else 6)]
    def letters(e): [e.text((30, 6 + j * 80), 'a a a a a a' if j == 0 else ('b b b b b' if j == 1 else ('c c c c' if j == 2 else 'd d')), font=f(46), fill=225) for j in range(4)]
    def figures(e): [e.text((34, 14 + j * 78), q, font=f(48), fill=225) for j, q in enumerate(('1 2 3 4 5', '6 7 8 9 10', '3 × 4 = 12', '6 × 7 ='))]
    def farm(e):
        for j, (a, b) in enumerate((('8 × 4¢', '32'), ('4 × 15¢', '60'), ('4 × 4¢', '16'))): e.text((56, 10 + j * 68), a, font=f(42), fill=228); e.text((392, 10 + j * 68), b, font=f(42), fill=228, anchor='ra')
        e.line([(286, 226), (404, 222)], fill=228, width=4); e.text((392, 230), '$1.08', font=f(44), fill=228, anchor='ra')
    def words(e): [e.text((30, 10 + j * 78), q, font=f(44), fill=225) for j, q in enumerate(('farm  farm', 'corn  corn', 'cotton', 'mule  mu'))]
    def wiped(e): e.text((40, 40), 'A B C D', font=f(60), fill=52); e.text((60, 170), 'E F G', font=f(60), fill=40); e.text((36, 246), 'x', font=f(48), fill=215)
    for k, draw in enumerate((strokes, letters, figures, farm, words, wiped)):
        g = np.random.default_rng(20 + k); a = np.full((H, W, 3), (43, 45, 48), np.float32) * (1 + ornament.noise(512, 512, 4, g, 5)[:H, :, None] * .30); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); r = random.Random(k); dust = Image.new('L', (W, H)); e = ImageDraw.Draw(dust)
        for _ in range(16): x, z = r.random() * W, r.random() * H; e.line([(x, z), (x + r.uniform(60, 200), z + r.uniform(-50, 50))], fill=r.randint(12, 40), width=r.randint(16, 46))
        im.paste((188, 188, 184), mask=dust.filter(ImageFilter.GaussianBlur(9))); ink = Image.new('L', (W, H)); draw(ImageDraw.Draw(ink)); ink = ink.rotate(r.uniform(-2.4, 2.4), Image.BICUBIC); q = np.asarray(ink, np.float32) * (.42 + .75 * g.random((H, W))) * (g.random((H, W)) > .10); im.paste((214, 214, 208), mask=Image.fromarray(q.clip(0, 235).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))); S.paste(im, (k % 2 * W, k // 2 * H))
    S.save(p); return {'d': p}
def pages():
    """Upper half: two ruled sheets, ovals and pushes as the Palmer Method drills them, and capitals. Lower half: an open primer of letters and single words."""
    p = f'{ART}/pages1.png'
    if os.path.exists(p): return {'d': p}
    C = 512; S = Image.new('RGB', (C * 2, C * 2)); r = random.Random(9); K = (38, 34, 58)
    for k in range(4):
        g = np.random.default_rng(40 + k); a = np.array((222, 208, 174), np.float32) * (1 + ornament.noise(C, C, 3, g, 5)[..., None] * .13 + g.normal(0, .012, (C, C, 1))); y, x = np.mgrid[0:C, 0:C] / C; edge = np.clip(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) / .10, 0, 1) ** .5; a *= (.80 + .20 * edge)[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); e = ImageDraw.Draw(im)
        if k < 2:
            for z in range(56, C, 38): e.line([(0, z), (C, z)], fill=(148, 158, 176), width=1)
            if k == 0:
                for j in range(6):
                    z = 38 + 76 * j; n = 1700 if j != 5 else 640; big = j % 2 == 0; q = []
                    for i in range(n): t = i / 1700; u = t * math.tau * (30 if big else 42); q.append((26 + t * 440 + (17 if big else 7) * math.cos(u) - (0 if big else 1) * 9 * math.sin(u), z + 17 + (32 if big else 30) * math.sin(u)))
                    if not big: q = [(b[0], b[1]) for b in q]
                    e.line(q, fill=K, width=1)
            else:
                f = ImageFont.truetype(SCRIPT, 38)
                for j, t in enumerate(('A A A A A A', 'B B B B B B', 'C C C C C', 'D D D D D', 'E E E E', 'F F')): e.text((24 + r.uniform(-4, 4), 24 + j * 76), t, font=f, fill=K)
                e.ellipse((392, 388, 420, 412), fill=K); e.ellipse((428, 420, 434, 426), fill=K)
        else:
            d = (44, 38, 32); big, f = ImageFont.truetype(PRINT.replace('Regular', 'Bold'), 122), ImageFont.truetype(PRINT, 54)
            if k == 2: e.text((C * .5, 96), 'A a', font=big, fill=d, anchor='mm'); [e.text((C * .5, 214 + i * 66), t, font=f, fill=d, anchor='mm') for i, t in enumerate(('an    ax    at', 'man    hat', 'and    hand', 'land'))]
            else: e.text((C * .5, 96), 'B b', font=big, fill=d, anchor='mm'); [e.text((C * .5, 214 + i * 66), t, font=f, fill=d, anchor='mm') for i, t in enumerate(('be    by    but', 'barn    bell', 'bread', 'book'))]
            sh = Image.new('L', (C, C)); ImageDraw.Draw(sh).rectangle((0, 0, 40, C) if k == 3 else (C - 40, 0, C, C), fill=130); im.paste((92, 74, 52), mask=sh.filter(ImageFilter.GaussianBlur(24)))
        S.paste(im, (k % 2 * C, k // 2 * C))
    S.save(p); return {'d': p}
def plaid():
    """A homespun wool plaid, one repeat: madder red crossed with indigo and cream, woven in twill."""
    p = f'{ART}/plaid1.png'
    if os.path.exists(p): return {'d': p}
    S = 512; g = np.random.default_rng(12); C = {'r': (104, 34, 28), 'b': (30, 34, 52), 'c': (176, 156, 118), 'g': (52, 56, 40)}; run = 'r' * 20 + 'b' * 9 + 'c' * 2 + 'b' * 9 + 'r' * 20 + 'g' * 14 + 'c' * 1 + 'g' * 14 + 'r' * 11; T = 128; warp = np.array([C[run[int(i * len(run) / T)]] for i in range(T)], np.float32); k = S // T; x = np.arange(S) // 2; tw = ((x[None] + x[:, None]) % 4 < 2)[..., None]
    A, B = np.repeat(warp, k, 0)[None].repeat(S, 0), np.repeat(warp, k, 0)[:, None].repeat(S, 1); a = np.where(tw, A, B); lit = 1 + .16 * np.where(tw[..., 0], np.sin(np.arange(S) * math.pi)[None], .7)[..., None] * 0 + g.normal(0, .10, (S // 2, S // 2)).repeat(2, 0).repeat(2, 1)[..., None]; Image.fromarray((a * lit).clip(0, 255).astype(np.uint8)).save(p); return {'d': p}
def lantern_slide():
    """A photograph of Old Faithful of 1898 (Photochrom Co., Library of Congress 2008678247, no known restrictions), masked like a lantern slide."""
    p = f'{ART}/slide1.png'
    if os.path.exists(p): return {'d': p}
    src = kit._get('https://tile.loc.gov/storage-services/service/pnp/ppmsca/18000/18047v.jpg', f'{ART}/oldfaithful.jpg'); im = Image.open(src).convert('RGB'); w, h = im.size; im = im.crop((int(w * .04), int(h * .24), int(w * .96), int(h * .24) + int(w * .80))).resize((404, 352), Image.LANCZOS); S = Image.new('RGB', (512, 424), (13, 12, 12)); m = Image.new('L', im.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, 403, 351), 26, fill=255); S.paste(im, (54, 36), m); S.save(p); return {'d': p}

def settle(o, frames, *what):
    """Runs the cloth and keeps the outcome in the cache, so that every later run hangs it the same way at once."""
    import hashlib; s = bpy.context.scene; a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', a); p = f'{ART}/cloth_{hashlib.md5(a.tobytes() + repr((frames, what)).encode()).hexdigest()[:12]}.npy'
    if os.path.exists(p): o.modifiers.clear(); a = np.load(p)
    else:
        for i in range(1, frames + 1): s.frame_set(i)
        q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 2; apply(o); a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', a); np.save(p, a)
    o.data.vertices.foreach_set('co', a); o.data.update(); s.frame_set(1)
# ---------- on the desks ----------
def cell(name, pts, material, c, r, cols, rows, n=1, bend=None, f=.05):
    """Part c, r of a sheet of pictures on a small flat or curling piece; pts: width, depth."""
    w, d = pts; v, fa, uv = [], [], []
    for j in range(n + 1):
        for i in range(n + 1): s, t = i / n, j / n; v.append(((s - .5) * w, (t - .5) * d, bend(s, t) if bend else 0)); uv.append(((c + s) / cols, 1 - (r + 1 - t) / rows))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; fa.append((a, a + 1, a + n + 2, a + n + 1))
    o = obj(name, v, fa, material, n > 1, [uv[k] for q in fa for k in q], 'vx'); o['fine'] = f; return o
def slate(M, m, k):
    o = [cell('slate', (.24, .17), m['slates'], k % 2, k // 2, 2, 3)]; o[0].matrix_basis = Matrix.Translation((0, 0, .0072)); o.append(bar((-.121, -.086, .001), (.121, .086, .0068), m['stone'], 0)); F = m['pine']
    for a, b in (((-.147, -.112, 0), (.147, -.084, .0115)), ((-.147, .084, 0), (.147, .112, .0115)), ((-.147, -.084, .0004), (-.119, .084, .0110)), ((.119, -.084, .0004), (.147, .084, .0110))): o.append(bar(a, b, F, .003))
    for sx in (-1, 1):
        for sy in (-1, 1): q = lathe([(.0026, 0), (.0022, .0008), (0, .0010)], m['iron'], (sx * .133, sy * .098, .0112), 8); o.append(q)     # pins of the bridle joints
    return put(o, M)
def stick(M, m, kind, ln=.15):
    """Pencil, slate pencil or pen, lying along x."""
    if kind == 'slate': o = [lathe([(0, 0), (.0012, .002), (.0028, .010), (.0028, ln * .7), (0, ln * .7)], m['stone'], seg=8)]
    elif kind == 'pencil': o = [lathe([(0, 0), (.0006, .0), (.0012, .005)], m['iron'], seg=6), lathe([(.0012, .005), (.0036, .022)], m['pine'], seg=6), lathe([(.0036, .022), (.0036, ln), (0, ln)], m['cedar'], seg=6)]
    else: o = [lathe([(0, 0), (.0004, .001), (.0021, .016), (.0024, .030), (.0033, .031), (.0035, .048)], m['tin'], seg=8), lathe([(.0035, .048), (.0046, .062), (.0040, .10), (.0028, ln + .03), (0, ln + .032)], m['black'], seg=10)]
    r = {'slate': .0028, 'pencil': .0032, 'pen': .0046}[kind]; return put(o, M @ Matrix.Translation((-ln / 2, 0, r)) @ Matrix.Rotation(rad(90), 4, 'Y'))
def paper(M, m, k, w=.20, d=.255, seed=0):
    h = random.Random(seed); a, b = h.uniform(.006, .014), h.uniform(.004, .010); return put([cell('sheet', (w, d), m['pages'], k, 0, 2, 2, 6, lambda s, t: .0012 + a * max(0, s - .7) ** 2 * 9 * t + b * max(0, .25 - t) ** 2 * 12 * (1 - s))], M)
def primer(M, m, cover=0):
    b = ns.open_book(m, 0, 0, 0, 0, .74, 0, cover); q = b[0]; q.data.materials[0] = m['pages']
    for l in q.data.uv_layers['uv'].data: u, v = l.uv; l.uv = ((u / .25 + 1) / 2, .25 * (v / .175 + 1))
    return put(b, M)
def ink_bottle(M, m):
    return put([lathe([(0, 0), (.021, 0), (.024, .003), (.024, .024), (.020, .031), (.0115, .034), (.0105, .042), (.013, .043), (.013, .047), (.0085, .047), (.0085, .036), (0, .036)], m['inkglass'], seg=20), lathe([(0, 0), (.0085, 0), (.0095, .014), (.0085, .016), (0, .016)], m['cork'], (.045, .006, 0), 12)], M)
def spectacles(M, m):
    """Wire spectacles with folded-out sides, lenses down on the page."""
    w, g, o = m['brass'], m['wick'], []
    for s in (-1, 1):
        c = V((s * .0305, 0, .019)); o.append(tube([c + V((.0205 * math.cos(t), 0, .0172 * math.sin(t))) for t in [i / 10 * math.tau for i in range(10)]], .0009, w, 6, closed=True)); n = 18; o.append(obj('lens', [c + V((.020 * math.cos(math.tau * i / n), 0, .0168 * math.sin(math.tau * i / n))) for i in range(n)], [tuple(range(n))], g, coll='glass')); boxuv(o[-1])
        o.append(tube([(s * .051, 0, .022), (s * .056, .004, .022), (s * .055, .05, .015), (s * .050, .10, .006), (s * .047, .118, .0015), (s * .044, .126, .001)], .0009, w, 6))
    o.append(tube([(-.0105, 0, .023), (-.005, -.003, .029), (.005, -.003, .029), (.0105, 0, .023)], .0011, w, 6)); return put(fine(o, .03), M)
def draped(M, material, seat, w=.62, d=1.0, seed=3, frames=46, thick=False):
    """A shawl let fall over a seat back: worked out as real cloth. seat: blocks [(lo, hi)] it lands on, in the desk's own measure."""
    keep = set(bpy.data.objects); s = bpy.context.scene; s.frame_start, s.frame_end = 1, frames
    for lo, hi in seat:
        q = box(lo, hi, None or material, .006); c = q.modifiers.new('c', 'COLLISION'); q.collision.thickness_outer = .004; q.collision.cloth_friction = 22
    nx, ny = 56, 64; top = max(hi[2] for _, hi in seat) + .05; cy = sum(seat[0][k][1] for k in (0, 1)) / 2; a = rad(13); v = []; squeeze = .74; N = 5.5
    for j in range(ny + 1):
        for i in range(nx + 1): s_ = i / nx; x, y = (s_ - .5) * w * squeeze, (j / ny - .40) * d; v.append((x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a), top + .021 * math.sin(s_ * N * math.tau + .8 * math.sin(j * .07 + seed)) + .008 * math.sin(s_ * 23 + j * .11)))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; size = MATS[material.name][0]; uv = [((k % (nx + 1)) / nx * w / size, k // (nx + 1) / ny * d / size) for q in f for k in q]
    o = obj('shawl', v, f, material, True, uv, 'vx'); c = o.modifiers.new('cloth', 'CLOTH'); t = c.settings; t.quality = 7; t.mass = .30; t.bending_stiffness = .12; t.tension_stiffness = t.compression_stiffness = 15; t.shear_stiffness = 4; t.air_damping = 2; c.collision_settings.distance_min = .004; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .004
    settle(o, frames, 'shawl'); o['bake'] = 'vx'; o['fine'] = .09; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q not in keep and q != o]; s.frame_set(1); return put([o], M)

# ---------- coats ----------
def hung_coat(u, z, material, m, long=.92, chest=.23, seed=1, sleeve=.56, frames=150, button='black'):
    """A man's coat on a peg of the entry wall, held only by the loop at the back of its collar. Cut as a pattern, then left to hang as real cloth."""
    r = random.Random(seed); keep = set(bpy.data.objects); s = bpy.context.scene; s.frame_start, s.frame_end = 1, frames; y0 = -room['len'] / 2; N, J = 48, 34; size = MATS[material.name][0]
    prof = [(.088, .030), (.098, .000), (.104, .030), (.086, .036), (.105, .010), (.150, -.018), (.195, -.045), (chest * .97, -.085)] + [(chest * (1 + .16 * q), -.085 - (long - .085) * q) for q in [i / (J - 7) for i in range(1, J - 6)]]; J = len(prof) - 1; v, f, uv = [], [], {}
    for j, (w, h) in enumerate(prof):
        for i in range(N + 1): a = .10 + (math.tau - .20) * i / N; v.append((u + w * math.sin(a), y0 + .115 + min(w, .13) * .72 * math.cos(a) + (.012 if j == 0 else .006 if j == 1 else 0) * math.cos(a), z + h)); uv[len(v) - 1] = (a * chest / size, h / size)
    at = lambda j, i: j * (N + 1) + i; holes = [(range(9, 15), range(6, 12)), (range(33, 39), range(6, 12))]
    for j in range(J):
        for i in range(N):
            if not any(i in a and j in b for a, b in holes): f.append((at(j, i), at(j + 1, i), at(j + 1, i + 1), at(j, i + 1)))
    for k, (a, b) in enumerate(holes):
        i0, i1, j0, j1 = a[0], a[-1] + 1, b[0], b[-1] + 1; loop = [at(j0, i) for i in range(i0, i1)] + [at(j, i1) for j in range(j0, j1)] + [at(j1, i) for i in range(i1, i0, -1)] + [at(j, i0) for j in range(j1, j0, -1)]; c = sum((V(v[q]) for q in loop), V()) / len(loop); sg = 1 if c.x > u else -1; d = V((sg * .24, .10, -.96)).normalized(); e1 = d.cross(V((0, 1, 0))).normalized(); e2 = d.cross(e1); n = len(loop); prev = loop; rings = 20; ph = [math.atan2((V(v[q]) - c).dot(e2), (V(v[q]) - c).dot(e1)) for q in loop]
        for t in range(1, rings + 1):
            q = t / rings; rad_ = .088 * (1 - q) + .064 * q; cur = []
            for x in range(n): w0 = max(0, 1 - q * 5); p = c + d * (sleeve * q) + (e1 * math.cos(ph[x]) + e2 * math.sin(ph[x])) * rad_; b_ = V(v[loop[x]]) + d * sleeve * q; p = p * (1 - w0) + b_ * w0; cur.append(len(v)); v.append(tuple(p)); uv[len(v) - 1] = (x / n * .5 / size, -sleeve * q / size)
            for x in range(n): f.append((prev[x], cur[x], cur[(x + 1) % n], prev[(x + 1) % n]))
            prev = cur
    o = obj('coat', v, f, material, True, [uv[k] for q in f for k in q], 'vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); g = o.vertex_groups.new(name='pin'); mid = N // 2; g.add([at(2, mid + d) for d in (-1, 0, 1)] + [at(3, mid + d) for d in (-1, 0, 1)], 1, 'REPLACE')
    w = box((u - .8, y0 - .1, z - 1.6), (u + .8, y0 + .012, z + .3), material, 0); w.modifiers.new('c', 'COLLISION'); w.collision.thickness_outer = .006; w.collision.cloth_friction = 12
    c = o.modifiers.new('cloth', 'CLOTH'); t = c.settings; t.quality = 8; t.mass = .5; t.vertex_group_mass = 'pin'; t.pin_stiffness = 1; t.bending_stiffness = 2.2 + r.random(); t.tension_stiffness = t.compression_stiffness = 30; t.shear_stiffness = 10; t.air_damping = 9; t.tension_damping = t.compression_damping = t.shear_damping = 25; t.bending_damping = 8; c.collision_settings.distance_min = .005; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .006
    settle(o, frames, 'coat', seed); o['bake'] = 'vx'; o['fine'] = .07; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q not in keep and q != o]; s.frame_set(1); me = o.data; out = [o]
    for j in (13, 18, 23, 28):      # buttons down one front edge
        if j >= J: continue
        q = me.vertices[at(j, 1)]; n = V(q.normal); n = n if n.y > 0 else -n; b = lathe([(0, .0045), (.004, .0045), (.0085, .0055), (.0105, .004), (.0105, .001), (0, .001)], m[button], seg=12); b.matrix_basis = Matrix.Translation(V(q.co) + n * .004) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b['fine'] = .1; out.append(b)
    out.append(tube([V((u - .013, y0 + .05, z - .008)), V((u, y0 + .088, z + .010)), V((u + .013, y0 + .05, z - .008))], .002, m['black'], 6)); return out

# ---------- on shelves and floor ----------
def pail(at, m, turn=0, k=1, kind=0, metal='tin'):
    """Dinner pail with a lid and a wire bail; kind 1 is a syrup bucket with a rolled rim."""
    T = m[metal]; o = []
    if kind == 0: o += [lathe([(0, 0), (.066, 0), (.068, .003), (.070, .004), (.074, .125), (.077, .127), (.077, .131), (.074, .133)], T, seg=36), lathe([(.079, .118), (.080, .134), (.074, .139), (.056, .142), (.052, .150), (.020, .153), (0, .153)], T, seg=36), lathe([(.012, .152), (.007, .160), (.012, .168), (.009, .173), (0, .174)], T, seg=14)]; h, r = .108, .076
    else: o += [lathe([(0, 0), (.058, 0), (.060, .004), (.0615, .012), (.060, .020), (.0605, .100), (.062, .108), (.0605, .116), (.063, .122), (.060, .125), (.053, .121), (0, .1205)], T, seg=36)]; h, r = .104, .063
    for s in (-1, 1): q = lathe([(.0085, 0), (.0075, .003), (0, .0035)], T, seg=10); q.matrix_basis = Matrix.Translation((s * (r - .002), 0, h)) @ Matrix.Rotation(s * rad(90), 4, 'Y'); o.append(q)
    b = rad(62); o.append(tube([(-r - .003, 0, h), (-r * .92, .035 * math.sin(b), h + .045), (0, .085 * math.sin(b), h + .072), (r * .92, .035 * math.sin(b), h + .045), (r + .003, 0, h)], .0016, m['iron'], 6)); return move(o, at, turn, k)
def boot_print(x, y, turn, left, mud, seed):
    """Dried clods in the outline of a sole and heel; most of it has already been walked off."""
    r = random.Random(seed); v, f = [], []; c = .0105; A = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z')
    def inside(u, w):
        if w < -.075: return (u / .031) ** 2 + ((w + .108) / .036) ** 2 < 1
        if w < -.048: return False
        q = .030 + .017 * math.sin((w + .05) / .20 * math.pi) ** .8 if w < .15 else 0; return abs(u - .008 * left * math.sin((w + .05) / .2 * 3)) < q
    for _ in range(150):
            u, w = r.uniform(-.052, .052), r.uniform(-.148, .155)
            if not inside(u, w) or (seed * 7 + int(w * 60)) % 5 == 0 and r.random() < .8: continue
            s = r.choice((.003, .004, .005, .008, .013)) * r.uniform(.7, 1.3); h = .0010 + s * .16; n = 6; t0 = r.random() * 6; k = len(v); sq = r.uniform(.5, 1); ring = [(u + s * r.uniform(.6, 1.25) * math.cos(t0 + t), w + s * sq * r.uniform(.6, 1.25) * math.sin(t0 + t)) for t in [q / n * math.tau for q in range(n)]]; v += [A @ V((a, b, .0006)) for a, b in ring] + [A @ V((u, w, h))]; f += [(k + q, k + (q + 1) % n, k + n) for q in range(n)]
    o = obj('mud', v, f, mud, True, coll='vx'); o['fine'] = .2; return boxuv(o)
def kindling(at, turn, m):
    r = random.Random(6); o = []
    for i in range(16):
        a, q = r.random() * math.tau, .046 * math.sqrt(r.random()); w = r.uniform(.005, .010); b = bar((-r.uniform(.14, .19), -w, -w * .8), (r.uniform(.14, .19), w, w * .8), m['cleft'], 0, 0); b.matrix_basis = Matrix.Translation((0, q * math.cos(a), .056 + q * math.sin(a) * .9)) @ Matrix.Rotation(r.uniform(-.06, .06), 4, 'Z') @ Matrix.Rotation(r.random() * 3, 4, 'X'); o.append(b)
    for x in (-.075, .08): o.append(tube([(x + .004 * math.sin(3 * t), .057 * math.cos(t), .056 + .054 * math.sin(t)) for t in [i / 12 * math.tau for i in range(12)]], .002, m['twine'], 5, closed=True))
    return move(o, at, turn)
def stove_tools(m, x, y, wall):
    """Poker and ash shovel leaning on the wall by the stove."""
    I = m['iron']; o = [tube([(x, y, .008), (x + (wall - x) * .5, y + .02, .30), (wall - .012, y + .035, .62)], .006, I, 8), tube([(wall - .012, y + .035, .62), (wall - .016, y + .036, .645), (wall - .03, y + .05, .655), (wall - .03, y + .02, .66)], .005, I, 6), tube([(x, y, .008), (x - .02, y - .003, .03), (x - .035, y - .01, .032)], .005, I, 6)]; y2 = y - .13; ax = V((wall - x - .03, 0, .56)).normalized()
    o.append(tube([V((x + .03, y2, .10)), V((x + .03, y2, .10)) + ax * .26, V((wall - .014, y2, .60))], .006, I, 8)); v, f = [], []
    for j, (t, w) in enumerate(((0, .052), (.05, .055), (.11, .055), (.15, .044), (.165, .016))):
        for i in range(7): s = i / 3 - 1; p = V((x + .035, y2, .118)) - ax * t; n = V((-ax.z, 0, ax.x)); v.append(p + V((0, s * w, 0)) + n * (.020 * abs(s) ** 3 * (1 - t * 2)))
    f = [(j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i) for j in range(4) for i in range(6)]; q = obj('shovel', v, f, m['ironsheet'], True, coll='vx'); boxuv(q); lift = max(0, .004 - min(p[2] for p in v)); q.matrix_basis = Matrix.Translation((0, 0, lift)); o.append(q); return o

# ---------- the stereopticon ----------
def stereopticon(at, turn, m):
    """Single magic lantern of about 1910: sheet-iron lamp house, slide stage, bellows and brass lens. It throws its picture towards +x."""
    I, B, O, K = m['russia'], m['brass'], m['oak'], m['black']; o = [bar((-.33, -.095, 0), (.33, .095, .020), O, .004, 0), bar((-.315, -.080, .020), (.315, .080, .030), O, .003, 0)]
    for s in (-1, 1):
        for x in (-.30, .30): o.append(lathe([(0, 0), (.014, 0), (.017, .005), (.013, .012), (0, .012)], O, (x, s * .078, -.012), 14))
        o.append(tube([(-.04, s * .058, .044), (.30, s * .058, .044)], .0055, B, 10)); [o.append(lathe([(.012, 0), (.012, .003), (.006, .005), (.006, .012)], B, (x, s * .058, .030), 12)) for x in (-.03, .29)]
    # lamp house: folded sheet with standing seams, vents, door and peephole
    x0, x1, y0, y1, z0, z1 = -.29, -.065, -.078, .078, .030, .285; o += [bar((x0, y0, z0), (x1, y1, z1), I, .004), bar((x0 - .004, y0 - .004, z0), (x1 + .004, y1 + .004, z0 + .012), I, .002), bar((x0 - .006, y0 - .006, z1), (x1 + .006, y1 + .006, z1 + .006), I, .002)]
    for s in (-1, 1):
        y = s * .078; f = lambda a, b, c, d, t, mt, bv=.001: o.append(bar((a, min(y, y + s * t), c), (b, max(y, y + s * t), d), mt, bv)); f(x0 + .035, x1 - .035, .068, .238, .0035, I, .0015)
        for z in (.095, .205): o.append(lathe([(0, -.015), (.0038, -.015), (.0038, .015), (0, .015)], B, (x0 + .034, y + s * .004, z), 10))
        q = lathe([(.0165, 0), (.0165, .004), (.0135, .006), (.0125, .003)], B, seg=22); q.matrix_basis = Matrix.Translation(((x0 + x1) / 2, y + s * .0035, .165)) @ Matrix.Rotation(-s * rad(90), 4, 'X'); o.append(q); q = lathe([(0, .0015), (.0128, .0015)], m['ruby'], seg=22); q.matrix_basis = Matrix.Translation(((x0 + x1) / 2, y + s * .0035, .165)) @ Matrix.Rotation(-s * rad(90), 4, 'X'); o.append(q)
        q = lathe([(.003, 0), (.003, .008), (.0065, .012), (.005, .017), (0, .018)], B, seg=12); q.matrix_basis = Matrix.Translation((x1 - .046, y + s * .0035, .155)) @ Matrix.Rotation(-s * rad(90), 4, 'X'); o.append(q)
        for i in range(7): f(x0 + .045 + i * .021, x0 + .056 + i * .021, .045, .058, .0018, K, 0); f(x0 + .045 + i * .021, x0 + .056 + i * .021, .255, .268, .0018, K, 0)
        for x in (x0 + .008, x1 - .008):
            for z in (.055, .11, .165, .22, .272): q = lathe([(.0028, 0), (.002, .0015), (0, .002)], I, seg=8); q.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-s * rad(90), 4, 'X'); o.append(q)
    cx = (x0 + x1) / 2; o += [lathe([(.062, .291), (.060, .296), (.046, .300), (.046, .372), (.050, .376), (.046, .380)], I, (cx, 0, 0), 32), lathe([(.050, .384), (.062, .388), (.064, .394), (.058, .404), (.030, .418), (0, .422)], I, (cx, 0, 0), 32)]; o += [bar((cx + .044 * math.cos(a) - .002, .044 * math.sin(a) - .002, .374), (cx + .044 * math.cos(a) + .002, .044 * math.sin(a) + .002, .392), I, 0) for a in (.6, 2.2, 3.8, 5.3)]
    ax = .162; cyl = lambda prof, mt, x, seg=36: o.append(put([lathe(prof, mt, seg=seg)], Matrix.Translation((x, 0, ax)) @ Matrix.Rotation(rad(90), 4, 'Y'))[0]); cyl([(.066, 0), (.066, .006), (.058, .008), (.058, .046), (.063, .048), (.063, .055), (.052, .057)], B, x1)
    # slide stage with a carrier; one slide in it
    sx = .008; o += [bar((sx - .012, -.080, .044), (sx - .004, .080, .235), O, .002, 2), bar((sx + .012, -.080, .044), (sx + .020, .080, .235), O, .002, 2), bar((sx - .014, -.084, .034), (sx + .022, .084, .046), O, .002, 1)]
    F = lambda a, b, c, d: o.append(bar((sx - .003, a, c), (sx + .011, b, d), m['pine'], .0015)); F(-.175, .10, .112, .120); F(-.175, .10, .206, .214); [F(q - .005, q + .005, .120, .206) for q in (-.170, -.058, .058, .095)]
    def glass_slide(M): a = [bar((-.0508, -.0413, -.0014), (.0508, .0413, .0014), K, .0004)]; c = cell('view', (.1005, .0815), m['view'], 0, 0, 1, 1); c.matrix_basis = Matrix.Translation((0, 0, .0017)); e = cell('view', (.1005, .0815), m['view'], 0, 0, 1, 1); e.matrix_basis = Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Translation((0, 0, .0017)); return put(a + [c, e], M)
    o += glass_slide(Matrix.Translation((sx + .004, -.114, .163)) @ Matrix.Rotation(rad(90), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X'))
    # bellows: square, tapering, folded; then the front board and the lens
    n = 15; xa, xb = sx + .020, .225; v, f = [], []
    for i in range(2 * n + 1):
        t = i / (2 * n); h = (.066 - .024 * t) * (1 if i % 2 else .86); c = h * .16; x = xa + (xb - xa) * t; ring = [(-h, -h + c), (-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c)]; v += [(x, a, ax + b) for a, b in ring]
    for i in range(2 * n):
        for j in range(8): a, b = i * 8 + j, i * 8 + (j + 1) % 8; f.append((a, b, b + 8, a + 8))
    q = obj('bellows', v, f, m['bellows'], coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q['fine'] = .05; o.append(boxuv(q))
    o += [bar((xb, -.066, .050), (xb + .012, .066, .232), O, .003, 2), bar((xb - .012, -.076, .034), (xb + .024, .076, .056), O, .003, 1)]; cyl([(.040, 0), (.040, .004), (.030, .007), (.027, .009), (.027, .070), (.0305, .073), (.0305, .078), (.025, .079), (.025, .118), (.0315, .121), (.0325, .134), (.0315, .137), (.0265, .137), (.0245, .122)], B, xb + .012); cyl([(0, .128), (.012, .1275), (.0245, .124)], m['lens'], xb + .012, 28)
    o.append(tube([(xb + .055, -.050, ax - .024), (xb + .055, .050, ax - .024)], .003, B, 8))
    for s in (-1, 1): q = lathe([(0, 0), (.0115, 0), (.013, .002), (.013, .008), (.0115, .010), (0, .010)], B, seg=20); q.matrix_basis = Matrix.Translation((xb + .055, s * .044, ax - .024)) @ Matrix.Rotation(-s * rad(90), 4, 'X'); o.append(q)
    for q in o: q['fine'] = q.get('fine') or .12
    M = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z'); put(o, M @ Matrix.Translation((0, 0, .012))); return glass_slide
def slide_box(M, m, slide):
    """Grooved wooden box of glass slides, lid leaning behind it, one slide out."""
    W, D, H, t = .30, .108, .088, .008; O = m['pine']; o = [bar((-W / 2, -D / 2, 0), (W / 2, D / 2, t), O, 0, 0), bar((-W / 2, -D / 2, t), (W / 2, -D / 2 + t, H), O, .002, 0), bar((-W / 2, D / 2 - t, t), (W / 2, D / 2, H), O, .002, 0), bar((-W / 2, -D / 2 + t, t), (-W / 2 + t, D / 2 - t, H), O, .002, 1), bar((W / 2 - t, -D / 2 + t, t), (W / 2, D / 2 - t, H), O, .002, 1)]; r = random.Random(2); x = -W / 2 + .018
    while x < W / 2 - .016:
        if r.random() > .16: q = [bar((-.0014, -.044, 0), (.0014, .044, .084), m['black'], 0), bar((-.0016, -.030, .0836), (.0016, .004, .0846), m['page'], 0)]; put(q, Matrix.Translation((x, 0, t + .001)) @ Matrix.Rotation(r.uniform(-.05, .05), 4, 'Y')); o += q
        x += .0088
    for s in (-1, 1): o.append(tube([(s * .10, -D / 2 - .001, H - .012), (s * .10, -D / 2 - .005, H - .018), (s * .10, -D / 2 - .001, H - .026)], .0014, m['brass'], 6))
    put(fine(o, .10), M); put(slide(Matrix.Translation((-.03, -.115, .0016)) @ Matrix.Rotation(.35, 4, 'Z')), M); return o
def table(m, x0, x1, y0, y1, h=.74, wood='pine'):
    """Plain pine table with tapered legs, pegged apron and a drawer facing -x."""
    P = m[wood]; bar((x0, y0, h - .024), (x1, y1, h), P, .005, 1)
    for x in (x0 + .05, x1 - .05):
        for y in (y0 + .06, y1 - .06):
            q = box((x - .024, y - .024, 0), (x + .024, y + .024, h - .024), P, 0, 2)
            for v in q.data.vertices:
                if v.co.z < .1: v.co.x = x + (v.co.x - x) * .62; v.co.y = y + (v.co.y - y) * .62
            bevel(q, .003, 1); apply(q); boxuv(q, 2)
    for x in (x0 + .038, x1 - .062): bar((x, y0 + .084, h - .135), (x + .022, y1 - .084, h - .024), P, .002, 1)
    for y in (y0 + .048, y1 - .070): bar((x0 + .074, y, h - .135), (x1 - .074, y + .022, h - .024), P, .002, 0)
    ym = (y0 + y1) / 2; bar((x0 + .030, ym - .17, h - .118), (x0 + .040, ym + .17, h - .038), P, .003, 1); k = lathe([(.006, 0), (.006, .010), (.014, .016), (.015, .022), (.010, .028), (0, .029)], P, seg=18); k.matrix_basis = Matrix.Translation((x0 + .030, ym, h - .078)) @ Matrix.Rotation(rad(-90), 4, 'Y')
def wall_map(id_, key, side, u, z, w, m):
    """The county map on linen, between two turned rollers, hung by a cord from a nail."""
    a = kit.aspect(key)
    if not a: return
    h = w / a; H, L = room['half'], room['len'] / 2; n = V(INTO[side]); e = .018; p = [V(q) + n * .012 for q in rect(side, u - w / 2 - e, u + w / 2 + e, z - h / 2 - e, z + h / 2 + e)]; o = obj('linen', p, [(0, 1, 2, 3)], m['linen']); o.data.flip_normals() if o.data.polygons[0].normal.dot(n) < 0 else None; boxuv(o); o['bake'] = 'vx'; o['fine'] = .06
    base = V({'L': (-H, u, 0), 'R': (H, u, 0)}[side]); t = V((0, 1, 0)); q90 = Matrix.Rotation(rad(-90), 4, 'X')
    for zz, r in ((z + h / 2 + e + .008, .011), (z - h / 2 - e - .010, .013)):
        k = w / 2 + e + .012; q = lathe([(0, -k - .034), (.008, -k - .032), (.013, -k - .024), (.008, -k - .014), (r, -k - .010), (r, k + .010), (.008, k + .014), (.013, k + .024), (.008, k + .032), (0, k + .034)], m['black'], seg=16); q.matrix_basis = Matrix.Translation(base + n * .014 + V((0, 0, zz))) @ q90
    top = z + h / 2 + e + .019; N = base + n * .016 + V((0, 0, top + .15)); [tube([base + n * .016 + t * (s * w * .36) + V((0, 0, top)), N], .0018, m['twine'], 5) for s in (-1, 1)]; q = lathe([(.0022, 0), (.0022, .022), (.006, .023), (.005, .026), (0, .027)], m['iron'], seg=10); q.matrix_basis = Matrix.Translation(N - n * .016) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    kit.photo(key, [V(q) + n * .0135 for q in rect(side, u - w / 2, u + w / 2, z - h / 2, z + h / 2)], n); c = base + n * .0128 + V((0, 0, z)); anchor(id_, c, n, w, h)
def stuff(m):
    """Materials for everything above."""
    m['slates'] = mat('chalked slates', files=chalk_slates(), size=1, rough=.6); m['pages'] = mat('written pages', files=pages(), size=1, rough=.92); m['tops'] = [mat(f'desk tops {k}', files=desk_tops(f'desktops{k}', 30 + k), size=1, color=(.92, .82, .74), rough=.62, nscale=.8) for k in (1, 2)]
    m['view'] = mat('lantern slide', files=lantern_slide(), size=1, rough=.12, res=512); m['cedar'] = mat('pencil paint', color=(.28, .045, .03), rough=.35); m['black'] = mat('black lacquer', color=(.016, .015, .014), rough=.34); m['inkglass'] = mat('ink bottle', color=(.02, .028, .055), rough=.06); m['cork'] = mat('cork', color=(.34, .20, .10), rough=.95)
    m['mud'] = mat('dried mud', color=(.26, .125, .062), rough=1); m['twine'] = mat('twine', color=(.36, .27, .16), rough=1); m['ironsheet'] = m['iron']; m['russia'] = mat('russia iron', color=(.040, .046, .054), rough=.33, metal=.75); m['ruby'] = mat('ruby glass', color=(.16, .006, .004), rough=.05); m['lens'] = mat('lens', color=(.03, .035, .045), rough=.02); m['bellows'] = mat('bellows leather', 'brown_leather', .16, (.55, .10, .08), .9); m['linen'] = mat('map linen', color=(.52, .44, .31), rough=.95); return m
