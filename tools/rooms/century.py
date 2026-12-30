"""1957: the lounge of a public school building. Terrazzo, sea-green plaster, a long steel window with venetian blinds, a sofa, a television set, and one hundred pencils."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
start('century', 7, 8, 3.3, ambience='lounge', exposure=1.9); H, L, T = 3.5, 4, 3.3; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('eilenriede_park', 5, turn=math.radians(180), view_exposure=1.0, tint=(1, .97, .92)); sun((.80, -.24, -.335), 80, (1, .82, .58), .3)
MARKS = [(0, 'Born', '1883'), (9, 'Loses her mother', ''), (19, 'College graduate', '1903'), (32, 'First night school', '1915'), (37, 'Tamassee', '1921'), (47, 'Clemson', '1931'), (63, 'The air base', '1947'), (73, 'Retires', '1957'), (90, 'Hall of Fame', '1974'), (100, 'Dies', '1984')]   # as in js/content.js

# ---------- drawn surfaces ----------
def noise(n, cells, r, o=4): return ornament.noise(n, n, cells, r, o)
def tube(pts, r, material, seg=10, coll='vx', closed=False, k=5):
    """Round bar along a smooth curve through pts. Same as the kit's, built straight as a mesh because this room has hundreds."""
    P = [V(p) for p in pts]; n = len(P); C = []; k = 1 if n == 2 else k; seg = max(5, seg)
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; o_, e = P[i - 1] if closed or i else a * 2 - b, P[(i + 2) % n] if closed or i + 2 < n else b * 2 - a
        for j in range(k): t = j / k; C.append(.5 * (2 * a + (b - o_) * t + (2 * o_ - 5 * a + 4 * b - e) * t * t + (3 * a - o_ - 3 * b + e) * t ** 3))
    if not closed: C.append(P[-1])
    m = len(C); D = [(C[(i + 1) % m] - C[i - 1]) if closed or 0 < i < m - 1 else (C[1] - C[0] if i == 0 else C[-1] - C[-2]) for i in range(m)]; D = [d.normalized() for d in D]; x = D[0].orthogonal().normalized(); v, f, uv = [], [], []; sz = MATS[material.name][0]; run = R.random()
    for i in range(m):
        x = (x - D[i] * x.dot(D[i])).normalized(); y = D[i].cross(x); v += [C[i] + (x * math.cos(q * math.tau / seg) + y * math.sin(q * math.tau / seg)) * r for q in range(seg)]
    for i in range(m if closed else m - 1):
        j = (i + 1) % m; ln = (C[j] - C[i]).length
        for q in range(seg): z = (q + 1) % seg; f.append((i * seg + q, i * seg + z, j * seg + z, j * seg + q)); c = math.tau * r / seg / sz; uv += [(run, q * c), (run, (q + 1) * c), (run + ln / sz, (q + 1) * c), (run + ln / sz, q * c)]
        run += ln / sz
    if not closed: f += [tuple(range(seg))[::-1], tuple(range((m - 1) * seg, m * seg))]; uv += [(0, 0)] * (2 * seg)
    if MATS[material.name][1] == 'v': uv = [(b, a) for a, b in uv]
    o = obj('tube', v, f, material, True, uv, coll); o.data.set_sharp_from_angle(angle=math.radians(50)); return o

def page_maps(S=512):
    """Good book paper gone a little warm: faint fibres and foxing, nothing that looks like plaster."""
    p = f'{art}/bookpaper_d.png'
    if not os.path.exists(p): r = np.random.default_rng(6); a = np.array((226, 212, 180))[None, None] * (1 + noise(S, 3, r, 4) * .07 + r.normal(0, .008, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p)
    return {'d': p}
def terrazzo(S=2048):
    """Marble chips ground flush in a pale cement: three sizes, five colours, edges broken, a waxed polish."""
    from PIL import ImageDraw
    out = {m: f'{art}/terrazzo_{m}.png' for m in 'dr'}
    if all(os.path.exists(p) for p in out.values()): return out
    pr = random.Random(5); r = np.random.default_rng(5); im = Image.new('RGB', (S, S), '#b9b2a0'); m = Image.new('L', (S, S), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(m); pal = ['#e4decf'] * 5 + ['#8d948a'] * 3 + ['#4a4a45'] * 2 + ['#a5846a'] * 2 + ['#6f8374'] * 2 + ['#d2c4a6'] * 3
    for size, count in ((17, 2600), (10, 7500), (5, 16000)):
        for i in range(count):
            x, y, s, a = pr.random() * S, pr.random() * S, size * pr.uniform(.5, 1.25), pr.random() * 6.28; k = pr.randint(5, 7); q = [(s * pr.uniform(.65, 1.1) * math.cos(j * math.tau / k), s * pr.uniform(.45, .85) * math.sin(j * math.tau / k)) for j in range(k)]; c = tuple(int(v * pr.uniform(.88, 1.08)) for v in ornament.rgb(pr.choice(pal))); c = tuple(min(255, v) for v in c)
            for ox in ((0, S) if x < 30 else (0, -S) if x > S - 30 else (0,)):
                for oy in ((0, S) if y < 30 else (0, -S) if y > S - 30 else (0,)): p = [(x + ox + u * math.cos(a) - v * math.sin(a), y + oy + u * math.sin(a) + v * math.cos(a)) for u, v in q]; d.polygon(p, fill=c); e.polygon(p, fill=255)
    wear = noise(S, 3, r, 6); a = np.asarray(im, np.float32) * (1 + wear * .10 + r.normal(0, .015, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out['d']); Image.fromarray(np.dstack([np.full((S, S), 255.), (.30 - np.asarray(m, np.float32) / 255 * .05 + wear * .16).clip(.15, .7) * 255, np.zeros((S, S))]).astype(np.uint8)).save(out['r']); return out
def acoustic(S=1024):
    """Two by two 12-inch fibre tiles with drilled holes and bevelled joints."""
    from PIL import ImageDraw
    out = {m: f'{art}/acoustic_{m}.png' for m in 'dn'}
    if all(os.path.exists(p) for p in out.values()): return out
    pr = random.Random(3); r = np.random.default_rng(3); h = Image.new('L', (S, S), 200); d = ImageDraw.Draw(h); t = S // 2
    for i in range(2):
        for j in range(2):
            for a in range(13):
                for b in range(13): x, y = i * t + (a + 1) * t / 14, j * t + (b + 1) * t / 14; q = 3.4; d.ellipse((x - q, y - q, x + q, y + q), fill=20)
    for i in range(2):
        for w, c in ((5, 120), (2, 40)): d.rectangle((i * t - w, 0, i * t + w - 1, S), fill=c); d.rectangle((0, i * t - w, S, i * t + w - 1), fill=c); d.rectangle((S - w, 0, S, S), fill=c); d.rectangle((0, S - w, S, S), fill=c)
    g = np.asarray(h, np.float32) / 255; tone = np.repeat(np.repeat(np.array([[1, .97], [.98, 1.01]]), t, 0), t, 1); a = np.array((214, 208, 190))[None, None] * (.35 + .65 * (g / .784)[..., None]) * tone[..., None] * (1 + noise(S, 4, r, 5) * .05)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out['d']); ornament.relief(g, 1.6).save(out['n']); return out
def cards():
    """The ten small cards on the pencil rack. Words from js/content.js."""
    from PIL import ImageDraw, ImageFont
    p = f'{art}/pencilcards_d.png'; W_, H_ = 1024, 1024; im = Image.new('RGB', (W_, H_), '#ece4d0'); d = ImageDraw.Draw(im); F = lambda s, w: ImageFont.truetype(f'{ROOT}/assets/fonts/{w}.woff2', s); B_ = 'besley-latin-600-normal'; C_ = 'besley-latin-400-normal'
    for i, (a, t, y) in enumerate(MARKS): x0, y0 = i % 2 * 512, i // 2 * 204; d.rectangle((x0 + 7, y0 + 7, x0 + 504, y0 + 196), outline='#8d7c5c', width=2); d.text((x0 + 30, y0 + 102), str(a), '#8e1d17', font=F(104 if a < 100 else 80, B_), anchor='lm'); d.text((x0 + 186, y0 + (66 if y else 102)), t, '#231a10', font=F(37 if len(t) < 14 else 33, B_), anchor='lm'); d.text((x0 + 186, y0 + 136), y, '#4b3f30', font=F(44, C_), anchor='lm')
    im.save(p); return {'d': p}
def cloth_maps(name, a, b, S=512, seed=1):
    """Coarse two-tone upholstery weave of the fifties."""
    p = {m: f'{art}/{name}_{m}.png' for m in 'dn'}
    if not all(os.path.exists(q) for q in p.values()):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:S, 0:S]; k = 8; over = ((xx // k + yy // k) % 2).astype(np.float32); u = np.where(over > 0, np.sin((yy % k + .5) / k * math.pi), np.sin((xx % k + .5) / k * math.pi)); slub = np.where(over > 0, np.repeat(r.normal(0, 1, (S // k, 1)), k, 0), np.repeat(r.normal(0, 1, (1, S // k)), k, 1)); nub = np.repeat(np.repeat(r.random((S // k, S // k)), k, 0), k, 1); t = np.where(nub > .86, 1.0, .12 + .14 * over); c = ornament.rgb(a) * (1 - t[..., None]) + ornament.rgb(b) * t[..., None]; c = c * (.62 + .42 * u + .06 * slub)[..., None]; Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(u, 1.1).save(p['n'])
    return p

# ---------- materials ----------
terr = mat('terrazzo 1957', files=terrazzo(), size=1.6, res=2048); wallg = mat('sea green plaster', 'beige_wall_001', 1.8, (1.05, 1.64, 1.72), .8, nscale=.6); wallc = mat('cream wall', 'beige_wall_001', 1.8, (1.95, 2.25, 2.55), .8, nscale=.6); tiles = mat('drilled tile 1957', files=acoustic(), size=.61, rough=.95); birch = mat('birch', 'cherry_veneer', 1.3, (.60, .60, .54), .75, grain='u', nscale=.5); teak = mat('teak', 'walnut_veneer', 1.2, (.72, .50, .34), .62, grain='v', nscale=.6)
steel = mat('window steel', color=(.33, .36, .33), rough=.45); alu = mat('blind slat', color=(.80, .77, .68), rough=.38, double=True); tape = mat('blind tape', 'rough_linen', .3, (1.5, 1.2, .85), 1); glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True);  brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); chrome = mat('chrome', color=(.62, .62, .60), rough=.14, metal=1.0)
china = mat('white china', color=(.74, .73, .68), rough=.12); opal = mat('opal glass', color=(.86, .84, .78), rough=.16, emissive=(1.3, 1.12, .84), thin=.6); black = mat('black enamel', color=(.020, .019, .018), rough=.24); leafm = mat('book paper', files=page_maps(), size=.5, rough=.9, res=512)
teal = mat('sofa weave', files=cloth_maps('sofaweave', '#2f5a5c', '#a9b39a', seed=1), size=.16, rough=.95, res=512); mustard = mat('mustard weave', files=cloth_maps('mustardweave', '#a8781f', '#d9c08a', seed=2), size=.16, rough=.95, res=512); rugm = mat('flecked rug', files=cloth_maps('flecked', '#6c675c', '#cfc6ae', seed=3), size=.30, rough=1, res=512)
covers = [mat(n, 'brown_leather', .3, c, .9) for n, c in (('book cloth', (.6, .42, .35)), ('book cloth red', (1.1, .28, .20)), ('book cloth green', (.30, .62, .42)), ('book cloth blue', (.30, .50, .95)))]

# ---------- helpers ----------
INV = {k: V(v) for k, v in INTO.items()}
def W(side, u, d, z):
    """Point at u along the wall, d metres into the room, z up."""
    return {'L': V((-H + d, u, z)), 'R': V((H - d, u, z)), 'B': V((u, L - d, z)), 'F': V((u, -L + d, z))}[side]
def slabw(side, u0, u1, d0, d1, z0, z1, m, b=.004, along=None, coll='vx', shift=None):
    p, q = W(side, u0, d0, z0), W(side, u1, d1, z1); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along, coll, shift)
def topped(lo, hi, m, b, along, fine=.22):
    """A board whose flat top takes the light map and whose thin edges take vertex light: a sliver of light map is only grain."""
    o = box(lo, hi, m, b, along); o['fine'] = fine; return slab(hi[2] + .0008, m, along=along, x=(lo[0] + b, hi[0] - b), y=(lo[1] + b, hi[1] - b))
def standing(o, at, n=(0, -1, 0)):
    """Turns a lathed piece so that its axis points along n."""
    M = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M @ x.matrix_basis
    return o
def taper(p, q, r0, r1, m, foot=True):
    """A turned leg from p (top) to q (floor), with a brass ferrule."""
    p, q = V(p), V(q); d = p - q; n = d.length; R_ = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); a = lathe([(0, .045 if foot else 0), (r1 + (r0 - r1) * .06, .045 if foot else 0), (r0, n), (0, n)], m, seg=16); a.matrix_basis = Matrix.Translation(q) @ R_; o = [a]
    if foot: b = lathe([(0, 0), (r1 * .9, 0), (r1 * 1.02, .006), (r1 * 1.12, .048), (0, .048)], brass, seg=16); b.matrix_basis = Matrix.Translation(q) @ R_; o.append(b)
    return o
def cushion(lo, hi, m, r=.05, puff=.02):
    """An upholstered block: rounded edges, swelling faces, a corded seam."""
    (x, y, z), (X, Y, Z) = lo, hi; n = 7; c = V(((x + X) / 2, (y + Y) / 2, (z + Z) / 2)); h = V(((X - x) / 2, (Y - y) / 2, (Z - z) / 2)); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=n, use_grid_fill=True)
    for v in bm.verts:
        a = V([math.copysign(abs(q) ** .72, q) for q in v.co]); p = V([a[k] * h[k] for k in range(3)]); i = V([max(-(h[k] - r), min(h[k] - r, p[k])) for k in range(3)]); d = p - i; p = i + (d.normalized() * r if d.length > 1e-6 else d)
        for k in range(3):
            if abs(abs(v.co[k]) - 1) < 1e-6: u, w = [v.co[j] for j in range(3) if j != k]; p[k] += math.copysign(puff * (1 - u * u) * (1 - w * w), v.co[k])
        v.co = p + c
    me = bpy.data.meshes.new('cushion'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cushion', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); me.shade_smooth(); o['bake'] = 'vx'; return boxuv(o)

# ---------- shell ----------
door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); wu, ww, z0, z1 = -.15, 4.60, .98, 2.72
hole = window('L', wu, ww, z0, z1, steel, glass, cols=4, rows=2, sash=False, casing=False, deep=.24); slab(0, terr, along=1); slab(T, tiles, up=False)
wall('L', wallg, 0, None, [hole]); wall('R', wallc); wall('F', wallg, 0, None, [door]); wall('B', wallg, 0, None, [door]); slabw('L', wu - ww / 2 - .06, wu + ww / 2 + .06, -.22, .085, z0 - .035, z0 + .004, birch, .006, 1)
for a, b, c, d_ in ((wu - ww / 2 - .014, wu - ww / 2 + .003, z0, z1 + .014), (wu + ww / 2 - .003, wu + ww / 2 + .014, z0, z1 + .014), (wu - ww / 2, wu + ww / 2, z1 - .003, z1 + .014)): slabw('L', a, b, .0005, .004, c, d_, steel, 0)   # steel angle: covers the hairline between plaster and reveal
slabw('L', wu - ww / 2, wu + ww / 2, -.150, -.096, z0 - .004, z0 + .016, steel, .002, 1)
for i in (1, 2, 3): u = wu - ww / 2 + ww * i / 4; slabw('L', u - .024, u + .024, -.155, -.075, z0, z1, steel, .003, 2)
trim([(0, 0), (.030, 0), (.016, .008), (.008, .02), (.006, .10), (0, .102)], black, 0); trim([(0, -.045), (.016, -.045), (.022, -.03), (.022, 0)], birch, T, doors=False)
doorway('F', birch, floor=terr); doorway('B', birch, floor=terr); beyond('F'); beyond('B', (.6, .56, .46), .3)
for k in range(-3, 4): q = slab(.0006, brass, x=(k * 1.0 - .002, k * 1.0 + .002), y=(-L, L)); q['bake'] = 'vx'; q['fine'] = .4
for k in range(-3, 4): q = slab(.0006, brass, x=(-H, H), y=(k * 1.0 - .002, k * 1.0 + .002)); q['bake'] = 'vx'; q['fine'] = .4

# ---------- venetian blinds with cloth tapes: one down, one drawn up a little ----------
def blind(u0, u1, z_low, tilt, pitch=.044, w=.050):
    v, f = [], []; d = .058; top = z1 - .055; n = int((top - z_low) / pitch); slabw('L', u0, u1, .012, .092, z1 - .055, z1 + .015, alu, .006, 1); m = 4
    for i in range(n + 1):
        z = top - .02 - i * pitch; j_ = R.uniform(-.0015, .0015); t = tilt + R.uniform(-.03, .03); b = len(v)
        for u in (u0 + .006, u1 - .006):
            for k in range(m + 1): a = k / m * 2 - 1; q = a * w / 2; r_ = .0045 * (1 - a * a); v.append(W('L', u, d + q * math.cos(t) - r_ * math.sin(t), z + j_ + q * math.sin(t) + r_ * math.cos(t)))
        f += [(b + k, b + k + 1, b + m + 1 + k + 1, b + m + 1 + k) for k in range(m)]
    z = top - .02 - n * pitch; o = obj('slats', v, f, alu, True, coll='vx'); o['fine'] = .12; k = max(2, round((u1 - u0) / .75)); left = min(int((top - z0) / pitch) - n, 24); hs = left * .0028; zb = z - .012 - hs
    slabw('L', u0 + .004, u1 - .004, d - .026, d + .026, zb - .014, zb, alu, .004, 1)
    if left > 3:
        slabw('L', u0 + .008, u1 - .008, d - .021, d + .021, zb - .001, zb + hs, alu, 0, 1)
        for i in range(left // 2): slabw('L', u0 + .006, u1 - .006, d - .025, d + .025, zb + .0010 + i * .0056, zb + .0046 + i * .0056, alu, 0, 1)
    for i in range(k):
        u = u0 + .16 + (u1 - u0 - .32) * i / (k - 1)
        for s in (-1, 1): slabw('L', u - .019, u + .019, d + s * .0275 - .0006, d + s * .0275 + .0006, zb - .01, top + .01, tape, 0, 2)
    c = u1 - .10; tube([W('L', c, d + .04, top), W('L', c + .004, d + .042, top - .5), W('L', c, d + .04, z0 + .12)], .0018, leafm, 5); lathe([(0, 0), (.007, .004), (.009, .02), (.004, .035), (0, .036)], birch, W('L', c, d + .04, z0 + .09), 10)
mid = wu + .02; blind(wu - ww / 2 + .02, wu - ww / 6 - .01, z0 + .03, .10); blind(wu - ww / 6 + .01, wu + ww / 6 - .01, z0 + .03, .16); blind(wu + ww / 6 + .01, wu + ww / 2 - .02, z0 + .62, .12)

# ---------- ceiling lights ----------
for x, y in ((-1.6, -2.1), (1.6, -2.1), (-1.6, 2.1), (1.6, 2.1)):
    lathe([(0, 0), (.205, 0), (.21, -.006), (.21, -.030), (.200, -.036), (0, -.036)], brass, (x, y, T), 48); lathe([(.196, -.030), (.200, -.055), (.188, -.090), (.150, -.120), (.09, -.138), (0, -.144)], opal, (x, y, T), 48); lathe([(0, 0), (.012, 0), (.014, -.008), (.006, -.018), (0, -.019)], brass, (x, y, T - .143), 16); lamp((x, y, T - .24), 24, (1, .84, .62), .14)

# ---------- one hundred pencils on the long table by the right-hand wall ----------
cy, tl, th = .12, 3.96, .78; cx = H - .30; pitch = .0365; n = 100; W0 = pitch * n; rx = cx + .05
topped((cx - .24, cy - tl / 2, th - .032), (cx + .24, cy + tl / 2, th), teak, .006, 1); box((cx - .20, cy - tl / 2 + .05, th - .125), (cx + .22, cy + tl / 2 - .05, th - .032), teak, .004, 1)
for i in range(3): y = cy - tl / 2 + .05 + (tl - .1) * (i + .5) / 3; box((cx - .214, y - .60, th - .118), (cx - .199, y + .60, th - .040), teak, .003, 1); q = lathe([(0, 0), (.007, 0), (.006, .012), (.013, .02), (.012, .026), (0, .028)], brass, seg=16); standing(q, (cx - .214, y, th - .079), (-1, 0, 0))
for y in (-1, 1): 
    for s in (-1, 1): taper((cx + s * .15, cy + y * (tl / 2 - .20), th - .12), (cx + s * .185, cy + y * (tl / 2 - .10), 0), .021, .011, teak)
for s in (-1, 1): taper((cx + s * .15, cy, th - .12), (cx + s * .17, cy, 0), .021, .011, teak)
rk = .052; topped((rx - .055, cy - W0 / 2 - .05, th), (rx + .055, cy + W0 / 2 + .05, th + rk), teak, .005, 1); marked = [m[0] for m in MARKS]
paint = mat('pencil paint', color=(.66, .36, .045), rough=.28); red = mat('pencil red', color=(.48, .028, .020), rough=.28); pw = mat('pencil wood', color=(.62, .44, .26), rough=.8); lead = mat('pencil lead', color=(.05, .05, .052), rough=.4)
P_ = {k: ([], []) for k in ('paint', 'red', 'wood', 'lead')}
Y = lambda age: cy + W0 / 2 - (max(0, age - 1) + .5) * pitch   # her first year on the left of someone facing the table
def ringf(key, c, tilt, r0, z_0, r1, z_1, seg, a0):
    v, f = P_[key]; b = len(v)
    for r_, z in ((r0, z_0), (r1, z_1)): v += [V((c[0] + tilt[0] * z + r_ * math.cos(a0 + i * math.tau / seg), c[1] + tilt[1] * z + r_ * math.sin(a0 + i * math.tau / seg), c[2] + z)) for i in range(seg)]
    f += [(b + i, b + (i + 1) % seg, b + seg + (i + 1) % seg, b + seg + i) for i in range(seg)]
for i in range(n):
    up = .050 if i + 1 in marked or i == 0 and False else R.uniform(-.004, .004); c = (rx, Y(i + 1), th + rk - .004); a0 = R.random() * 6; t = (R.uniform(-.018, .018), R.uniform(-.014, .014)); top = .125 + up; k = 'red' if i + 1 in marked else 'paint'
    for z in range(3): ringf(k, c, t, .0042, top * z / 3, .0042, top * (z + 1) / 3, 6, a0)
    ringf('wood', c, t, .0042, top, .0012, top + .018, 6, a0); ringf('lead', c, t, .0012, top + .018, .0002, top + .0235, 6, a0)
for k, m in (('paint', paint), ('red', red), ('wood', pw), ('lead', lead)): v, f = P_[k]; o = obj('pencils', v, f, m, False, coll='vx'); o['fine'] = .2
card = mat('pencil cards', files=cards(), size=1, rough=.6)
for i, (a, t, y) in enumerate(MARKS):   # cards lean in brass slides along the front edge
    u = {0: Y(1) - .055, 32: Y(32) + .035, 37: Y(37) - .045, 100: Y(100) + .055}.get(a, Y(a)); hw, hh = .080, .064; x0, z = rx - .115, th + .006; lean = .022; q = [(x0, u + hw, z), (x0, u - hw, z), (x0 + lean, u - hw, z + hh), (x0 + lean, u + hw, z + hh)]; U0, V0_ = i % 2 * .5, 1 - (i // 2) * 204 / 1024; dv = 204 / 1024
    obj('card', q, [(0, 1, 2, 3)], card, uvs=[(U0, V0_ - dv), (U0 + .5, V0_ - dv), (U0 + .5, V0_), (U0, V0_)], coll='vx'); box((x0 - .006, u - hw - .004, th), (x0 + .010, u + hw + .004, th + .010), brass, .002, 1)
for a, *_ in MARKS: u = {0: Y(1) - .055, 32: Y(32) + .035, 37: Y(37) - .045, 100: Y(100) + .055}.get(a, Y(a)); anchor(f'age{a}', (rx - .104, u, th + .038), (-1, 0, 0), .16, .13, view=(rx - .56, u, 1.12), to=(rx - .10, u, .815), hit=(.12, .17, .17))   # every card can be opened
solid(cx - .28, cy - tl / 2 - .03, H, cy + tl / 2 + .03); anchor('pencils', (rx, cy, th + .14), (-1, 0, 0), 3.7, .3, view=(rx - 2.25, cy + .4, 1.45), to=(rx, cy, .84), hit=(.6, .6, 3.9))
framed('statehouse', 'stateThen', 'R', cy, 1.92, black, leafm, w=1.38, border=.11, profile=[(0, 0), (0, .022), (.004, .026), (.022, .026), (.026, .022), (.026, 0)])

# ---------- sofa, table, chairs ----------
sx, sy = -2.86, wu   # stands under the window, facing the room
def sofa(w=2.02, d=.80):
    o = []; h = w / 2
    o += [box((-h, .04, .22), (h, d - .04, .285), teak, .008, 0)]; [o.extend(taper((s * (h - .16), y, .225), (s * (h - .09), y + e, 0), .024, .012, teak)) for s in (-1, 1) for y, e in ((.12, -.03), (d - .12, .04))]
    for i in range(3): a = -h + .10 + i * (w - .20) / 3; b = a + (w - .20) / 3; o.append(cushion((a + .004, .06, .285), (b - .004, d - .02, .435), teal, .045, .022)); q = cushion((a + .004, -.065, -.02), (b - .004, .075, .40), teal, .05, .022); q.matrix_basis = Matrix.Translation((0, .115, .43)) @ Matrix.Rotation(.20, 4, 'X'); o.append(q)
    for s in (-1, 1): x = s * (h - .045); o += [box((x - .032, .03, .53), (x + .032, d - .02, .558), teak, .010, 1), box((x - .018, .10, .25), (x + .018, .145, .535), teak, .006, 2), box((x - .018, d - .16, .25), (x + .018, d - .115, .535), teak, .006, 2)]
    return o
move(sofa(), (-3.36, sy, 0), -math.pi / 2); solid(-H, sy - 1.05, -2.55, sy + 1.05)
q = cushion((-.20, -.055, -.20), (.20, .055, .20), mustard, .05, .035); q.matrix_basis = Matrix.Translation((-2.98, sy + .72, .64)) @ Matrix.Rotation(.35, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(.25, 4, 'Y')
rug = topped((-2.55, -1.62, 0), (.15, 1.32, .010), rugm, .003, 1, .5)
tx, ty = -1.62, -.18   # a low oval table
oval = lambda a, b, z: [(tx + a * math.copysign(abs(math.cos(i / 48 * math.tau)) ** .8, math.cos(i / 48 * math.tau)), ty + b * math.copysign(abs(math.sin(i / 48 * math.tau)) ** .8, math.sin(i / 48 * math.tau)), z) for i in range(48)]
v = sum([oval(.30 - e, .62 - e, z) for e, z in ((.03, .372), (.008, .378), (0, .388), (.004, .398), (.010, .400))], []); f = [(k * 48 + i, k * 48 + (i + 1) % 48, (k + 1) * 48 + (i + 1) % 48, (k + 1) * 48 + i) for k in range(4) for i in range(48)] + [tuple(range(192, 240)), tuple(range(48))[::-1]]; o = obj('oval', v, f, teak, True, coll='vx'); o.data.set_sharp_from_angle(angle=math.radians(40)); o['fine'] = .07; boxuv(o, 1)
for s in (-1, 1):
    for k in (-1, 1): taper((tx + s * .15, ty + k * .40, .375), (tx + s * .22, ty + k * .50, 0), .017, .009, teak)
solid(tx - .32, ty - .64, tx + .32, ty + .64)
scan('modern_arm_chair_01', (-1.30, 1.72, 0), math.radians(-32), .92, 6000, block=True)
def retint(name, c):
    m = bpy.data.materials[name]; x = next((n for n in m.node_tree.nodes if n.type == 'MIX'), None); room['materials'][name]['color'] = list(c)
    if x: x.inputs[7].default_value = (*c, 1)
    else: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*c, 1)
print('ARMCHAIR', [k for k in room['materials'] if 'arm_chair' in k])
for k in [k for k in room['materials'] if 'modern_arm_chair' in k]: retint(k, (.42, .27, .16) if 'leg' in k else (.62, .30, .06))
scan('mid_century_lounge_chair', (-1.22, -2.12, 0), math.radians(180 + 30), .96, 9000, block=True)
def closed(w, d, h, cover):
    b = .0022; return [box((-w / 2 + .002, -d / 2 + .003, b), (w / 2 - .004, d / 2 - .003, h - b), leafm, 0, 1), box((-w / 2, -d / 2, 0), (w / 2, d / 2, b), cover, .0008), box((-w / 2, -d / 2, h - b), (w / 2, d / 2, h), cover, .0008), box((-w / 2 - .002, -d / 2, 0), (-w / 2 + .001, d / 2, h), cover, .0008)]
def pile(x, y, z, items):
    for w, d, h, c, a in items: move(closed(w, d, h, covers[c]), (x + R.uniform(-.008, .008), y + R.uniform(-.008, .008), z), a); z += h + .0005
pile(tx + .02, ty + .28, .400, ((.21, .28, .016, 3, .10), (.20, .27, .014, 1, -.12), (.15, .22, .022, 0, .35)))
coffee = black
def cup(x, y, z, a): lathe([(0, .004), (.040, .003), (.045, 0), (.072, .012), (.075, .016), (.045, .008), (0, .008)], china, (x, y, z), 32); lathe([(0, .010), (.022, .010), (.024, .016), (.036, .040), (.040, .064), (.0385, .064), (.034, .040), (.022, .018), (0, .017)], china, (x, y, z), 32); lathe([(.0365, .052), (0, .052)], coffee, (x, y, z), 24); c, s = math.cos(a), math.sin(a); tube([(x + c * .037, y + s * .037, z + .054), (x + c * .060, y + s * .060, z + .050), (x + c * .058, y + s * .058, z + .030), (x + c * .031, y + s * .031, z + .025)], .003, china, 6)
cup(tx + .10, ty - .20, .400, .6)
lx, ly = -3.05, sy - 1.42   # end table with a lamp
lathe([(0, .50), (.23, .50), (.236, .506), (.236, .514), (.23, .52), (0, .52)], teak, (lx, ly, 0), 48)
for i in range(3): a = i * math.tau / 3 + .3; taper((lx + .12 * math.cos(a), ly + .12 * math.sin(a), .505), (lx + .20 * math.cos(a), ly + .20 * math.sin(a), 0), .016, .009, teak)
glaze = china; shade = mat('lamp shade', 'rough_linen', .35, (1.55, 1.25, .88), 1, thin=.7)
lathe([(0, 0), (.055, 0), (.060, .008), (.070, .05), (.086, .11), (.082, .17), (.050, .235), (.022, .275), (.016, .30), (.016, .315), (0, .315)], glaze, (lx, ly, .52), 40); lathe([(.008, .31), (.008, .42), (0, .42)], brass, (lx, ly, .52), 12); lathe([(.195, .36), (.135, .62), (.133, .62), (.193, .36)], shade, (lx, ly, .52), 48); lamp((lx, ly, 1.0), 26, (1, .70, .38), .035); solid(lx - .25, ly - .25, lx + .25, ly + .25)

# ---------- television in the far left corner ----------
def telly():
    o = []; w, d, h, b = .66, .46, .56, .34; screen = mat('picture tube', color=(.045, .055, .050), rough=.07); goldc = mat('grille cloth', files=cloth_maps('grille', '#6b5430', '#c9a964', seed=6), size=.08, rough=.8, res=512)
    o += [box((-w / 2, -d / 2, b), (w / 2, d / 2, b + h), teak, .018, 0), box((-.20, d / 2 - .02, b + .06), (.20, d / 2 + .10, b + h - .10), black, .03)]
    for s in (-1, 1): o += taper((s * .24, -.15, b + .01), (s * .29, -.20, 0), .017, .009, teak) + taper((s * .24, .15, b + .01), (s * .29, .20, 0), .017, .009, teak)
    y = -d / 2; se = lambda a, c, z, k=56, e=.42: [(a * math.copysign(abs(math.cos(i / k * math.tau)) ** e, math.cos(i / k * math.tau)), z, c * math.copysign(abs(math.sin(i / k * math.tau)) ** e, math.sin(i / k * math.tau))) for i in range(k)]; zc = b + .335; rows = [se(.275, .200, y - .001), se(.275, .200, y - .012), se(.262, .188, y - .018), se(.248, .174, y - .010)]; k = 56
    def loft(rows, m, cap=False): v = [(p[0], p[1], p[2] + zc) for r_ in rows for p in r_]; f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(rows) - 1) for i in range(k)] + ([tuple(range((len(rows) - 1) * k, len(rows) * k))] if cap else []); q = obj('tv', v, f, m, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); c = min(q.data.polygons, key=lambda p: p.center.y); q.data.flip_normals() if c.normal.y > 0 else None; q.data.set_sharp_from_angle(angle=math.radians(40)); return boxuv(q)
    o += [loft(rows, brass), loft([se(.250 * s, .176 * s, y - .009 - .030 * (1 - s * s), e=.42 + .5 * (1 - s)) for s in (1, .92, .8, .62, .4, .15)], screen, True)]
    o += [box((-.275, y - .006, b + .03), (.10, y + .01, b + .105), goldc, .003, 0), box((-.281, y - .009, b + .024), (.281, y + .002, b + .030), brass, .001, 0)]
    for x in (.155, .235): q = lathe([(0, 0), (.028, 0), (.029, .004), (.022, .008), (.019, .026), (.016, .029), (0, .029)], brass, seg=28); o.append(standing(q, (x, y, b + .068), (0, -1, 0)))
    o += [lathe([(0, 0), (.055, 0), (.058, .01), (.045, .03), (.02, .042), (0, .045)], black, (0, .05, b + h), 28)] + [tube([(s * .01, .05, b + h + .035), (s * .26, .06, b + h + .47)], .0025, chrome, 6) for s in (-1, 1)] + [lathe([(0, -.005), (.005, 0), (0, .005)], chrome, (s * .26, .06, b + h + .47), 8) for s in (-1, 1)]
    return o
vx_, vy_ = -2.78, 3.32; move(telly(), (vx_, vy_, 0), math.radians(40)); solid(vx_ - .42, vy_ - .42, vx_ + .42, vy_ + .42)

# ---------- low bookcase, cups, a sunburst clock ----------
qx, qw, qd, qh = 2.12, 1.86, .34, .80
A = lambda a, b, d0, d1, c, e, m=teak, bv=.003, al=None: slabw('B', a, b, d0, d1, c, e, m, bv, al)
A(qx - qw / 2 - .01, qx + qw / 2 + .01, 0, qd + .01, qh - .026, qh, bv=.006, al=0); A(qx - qw / 2, qx + qw / 2, 0, qd, .16, .186, al=0); A(qx - qw / 2, qx + qw / 2, 0, .012, .18, qh - .02, bv=0, al=0)
for i in range(4): x = qx - qw / 2 + .012 + (qw - .024) * i / 3; A(x - .012, x + .012, 0, qd, .17, qh - .02, al=2)
for i in range(2): a = qx - qw / 2 + .024 + (qw - .024) * i / 3; A(a, a + (qw - .024) / 3 - .024, .012, qd - .02, .475, .495, al=0)
a = qx + qw / 2 - .02 - (qw - .024) / 3 + .024; A(a - .014, qx + qw / 2 - .024, qd - .02, qd, .19, qh - .03, bv=.003, al=2); standing(lathe([(0, 0), (.007, 0), (.006, .012), (.013, .02), (.012, .026), (0, .028)], brass, seg=16), W('B', a + .03, qd, .50), (0, -1, 0))
for s in (-1, 1):
    for d in (.05, qd - .05): taper(W('B', qx + s * (qw / 2 - .14), d, .165), W('B', qx + s * (qw / 2 - .08), d + (.02 if d > .1 else -.02), 0), .018, .010, teak)
def spine(side, x, t, z, bh, y1, bd_, c):
    m_ = 6; pr_ = [(x + t * k / m_, y1 + .005 * math.sin(math.pi * k / m_)) for k in range(m_ + 1)] + [(x + t, y1 - bd_), (x, y1 - bd_)]; k = len(pr_); q = obj('spine', [W(side, a, b, c_) for c_ in (z, z + bh) for a, b in pr_], [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)] + [tuple(range(k, 2 * k))], c, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q.data.flip_normals() if q.data.polygons[-1].normal.z < 0 else None; q.data.set_sharp_from_angle(angle=math.radians(40)); q['fine'] = .3; boxuv(q, 2)
for i in range(2):
    for z, top in ((.187, .26), (.496, .25)):
        x = qx - qw / 2 + .028 + (qw - .024) * i / 3; stop = x + (qw - .024) / 3 - .07 - R.uniform(0, .22)
        while x < stop: t = R.uniform(.016, .042); spine('B', x, t, z, R.uniform(.18, top - .012), qd - .045 - R.uniform(0, .012), R.uniform(.14, .19), covers[R.choices((0, 1, 2, 3), (4, 3, 3, 3))[0]]); x += t + .0008
solid(qx - qw / 2, L - qd - .03, qx + qw / 2, L); silverm = chrome
def trophy(x, y, z, k):
    o = [box((-.055, -.055, 0), (.055, .055, .05), black, .004), lathe([(0, .05), (.042, .05), (.044, .058), (.020, .075), (.012, .095), (.016, .108), (.010, .125), (.022, .14), (.050, .165), (.064, .20), (.068, .25), (.071, .285), (.0685, .285), (.060, .20), (0, .15)], silverm, seg=40)] + [tube([(s * .066, 0, .265), (s * .108, 0, .270), (s * .112, 0, .225), (s * .080, 0, .185), (s * .052, 0, .172)], .0045, silverm, 8) for s in (-1, 1)]; return move(o, (x, y, z), R.uniform(-.3, .3), k)
trophy(qx - .62, L - .18, qh, 1.05); trophy(qx - .40, L - .21, qh, .78); scan('potted_plant_04', (qx + .62, L - .18, qh), .5, .85, 4500); pile(qx + .12, L - .19, qh, ((.18, .25, .030, 2, 1.45), (.17, .24, .024, 0, 1.62)))
kx, kz = 2.12, 1.86; standing(lathe([(0, 0), (.13, 0), (.13, .02), (.118, .032), (0, .034)], teak, seg=48), W('B', kx, .012, kz)); face = lathe([(0, 0), (.074, 0), (.078, .004), (.074, .008), (0, .008)], brass, seg=40); standing(face, W('B', kx, .046, kz))
for i in range(24): a = i * math.tau / 24; r1 = .33 if i % 2 == 0 else .24; s, c = math.sin(a), math.cos(a); tube([W('B', kx + .10 * s, .028, kz + .10 * c), W('B', kx + r1 * s, .028, kz + r1 * c)], .0035, brass if i % 2 else teak, 6); q = lathe([(0, -.012), (.010, -.004), (.011, .004), (0, .012)], brass, seg=14); q.matrix_basis = Matrix.Translation(W('B', kx + r1 * s, .028, kz + r1 * c))
for i in range(12): a = i * math.tau / 12; s, c = math.sin(a), math.cos(a); obj('tick', [W('B', kx + s * q + c * p, .0475, kz + c * q - s * p) for p, q in ((-.003, .094), (.003, .094), (.003, .112), (-.003, .112))], [(0, 1, 2, 3)], brass, coll='vx')
for a, l, w, d in ((math.radians(16.2 * 30), .062, .004, .056), (math.radians(12 * 6), .098, .003, .059)): s, c = math.sin(a), math.cos(a); obj('hand', [W('B', kx + s * q + c * p, d, kz + c * q - s * p) for p, q in ((-w, -.02), (w, -.02), (w * .4, l), (-w * .4, l))], [(0, 1, 2, 3)], black, coll='vx')

# ---------- the desk by the entry ----------
ex, ey, eh = 2.44, -3.49, .788; scan('metal_office_desk', (ex, ey, 0), math.pi, 1.0, 5000, block=True, tint=(.21, .26, .215))
chair = scan('painted_wooden_chair_01', (ex + .22, ey + .80, 0), .38, 1, 4000, tint=(.50, .33, .18)); solid(ex - .06, ey + .45, ex + .5, ey + 1.12)
box((ex - .40, ey + .02, eh), (ex + .26, ey + .44, eh + .004), mat('blotter', 'rough_linen', .4, (.16, .20, .10), 1, nscale=.3), .001, 0)
def sheet(x, y, a, z, w=.216, d=.279, m=leafm): return move(box((-w / 2, -d / 2, .0003), (w / 2, d / 2, .0014), m, 0, 1), (x, y, z), a)
for k, (x, y, a) in enumerate(((-.12, .22, .06), (-.115, .225, .10), (-.11, .218, .02), (.02, .20, -.3))): sheet(ex + x, ey + y, a, eh + .004 + k * .0012)
manila = mat('manila', color=(.55, .39, .20), rough=.85)
for k, a in enumerate((.04, -.02, .07, .0, .1)): sheet(ex + .78, ey + .12, a, eh + k * .0045, .24, .30, manila); sheet(ex + .775, ey + .115, a + .02, eh + k * .0045 + .0018)
def typewriter():
    """A desk machine of the fifties: painted shell, four banks of keys, carriage with platen, a letter rolled in."""
    o = []; shell = mat('typewriter shell', 'painted_plaster_wall', .5, (.36, .44, .40), .6, nscale=.25); key = black
    prof = [(-.185, .012), (-.185, .040), (-.178, .050), (-.170, .050)], [(.0, .098), (.020, .128), (.055, .140), (.115, .142), (.150, .130), (.165, .10), (.165, .012)]
    def loft(pr_, x0_, x1, r_=.012): v = [V((x, y, z)) for x in (x0_, x1) for y, z in pr_]; k = len(pr_); f = [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))[::-1]]; q = obj('shell', v, f, shell, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); bevel(q, r_ * .5, 2); apply(q); q.data.shade_smooth(); q['bake'] = 'vx'; q.data.set_sharp_from_angle(angle=math.radians(35)); o.append(boxuv(q)); return q
    loft([(-.150, .014), (-.150, .052), (-.02, .085), (.0, .012)], -.150, .150, .006); loft([(-.002, .012), (-.002, .100), (.020, .128), (.055, .138), (.115, .138), (.150, .126), (.165, .098), (.165, .012)], -.172, .172)
    for s_ in (-1, 1): loft([(-.185, .012), (-.185, .038), (-.170, .050), (.0, .102), (.002, .012)], s_ * .172 - (.022 if s_ > 0 else 0), s_ * .172 + (0 if s_ > 0 else .022), .008)
    loft([(-.186, .012), (-.186, .036), (-.170, .040), (-.150, .034), (-.150, .012)], -.150, .150, .005)
    for r_ in range(4):
        n = (10, 11, 11, 10)[r_]
        for i in range(n): x = (i - (n - 1) / 2) * .0243 + (r_ - 1.5) * .006; y = -.132 + r_ * .031; z = .054 + r_ * .0125; o.append(lathe([(0, z + .012), (.0088, z + .0125), (.0100, z + .010), (.0096, z + .003), (.004, z), (.003, z - .02)], key, (x, y, 0), 12))
    o.append(box((-.075, -.166, .044), (.075, -.150, .054), key, .004, 0)); o.append(standing(lathe([(0, -.165), (.0165, -.165), (.0165, .165), (0, .165)], black, seg=28), (0, .092, .158), (1, 0, 0)))
    for s_ in (-1, 1): o.append(standing(lathe([(0, 0), (.006, 0), (.006, .018), (.017, .020), (.018, .024), (.018, .038), (.015, .041), (0, .041)], black, seg=24), (s_ * .165, .092, .158), (s_, 0, 0)))
    o += [box((-.182, .105, .136), (.182, .150, .152), chrome, .004, 0), box((-.170, .066, .172), (.170, .070, .178), chrome, .001, 0), tube([(-.180, .10, .165), (-.205, .070, .170), (-.215, .030, .175)], .0035, chrome, 6)]
    v, f = [], []; path = [(.071, .150), (.074, .172), (.088, .184), (.104, .200), (.122, .235), (.142, .290), (.158, .345)]
    for i, (y, z) in enumerate(path): v += [(-.108, y, z), (.108, y, z)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)]; q = obj('letter', v, f, leafm, True, coll='vx'); o.append(q)
    v, f = [], []
    for i in range(7):
        t = i / 8; y, z = .1235 + .033 * t, .240 + .092 * t; w_ = (.16, .165, .15, .162, .09, .158, .14)[i]; b = len(v); v += [(-.082, y - .0012, z), (-.082 + w_, y - .0012, z), (-.082 + w_, y - .0006, z + .0022), (-.082, y - .0006, z + .0022)]; f.append((b, b + 1, b + 2, b + 3))
    o.append(obj('typing', v, f, black, coll='vx')); return o
move(typewriter(), (ex - .72, ey - .06, eh), math.pi - .10)
def telephone():
    """Black desk set with a chrome-rimmed dial."""
    o = []; ph = black; k = 32; se = lambda a, b, z, y0: [(a * math.copysign(abs(math.cos(i / k * math.tau)) ** .55, math.cos(i / k * math.tau)), y0 + b * math.copysign(abs(math.sin(i / k * math.tau)) ** .55, math.sin(i / k * math.tau)), z) for i in range(k)]
    rows = [se(.106, .098, 0, 0), se(.108, .100, .010, 0), se(.104, .095, .026, .002), se(.086, .066, .062, .020), se(.074, .046, .092, .032), se(.070, .038, .104, .036), se(.060, .030, .108, .036)]; v = [p for r_ in rows for p in r_]; q = obj('phone', v, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(rows) - 1) for i in range(k)] + [tuple(range(6 * k, 7 * k))], ph, True, coll='vx'); q.data.set_sharp_from_angle(angle=math.radians(50)); o.append(boxuv(q))
    c, nn = V((0, -.040, .056)), V((0, -.72, .69)).normalized(); o += [standing(lathe([(0, 0), (.046, 0), (.047, .004), (.043, .007), (.041, .005), (0, .005)], chrome, seg=40), c, nn), standing(lathe([(0, .005), (.039, .005), (.039, .008), (.016, .009), (0, .009)], ph, seg=36), c, nn), standing(lathe([(0, .009), (.0145, .009), (.014, .0105), (0, .0105)], leafm, seg=24), c, nn)]
    t = nn.cross(V((1, 0, 0))).normalized()
    for i in range(10): a = math.radians(60 + i * 29); o.append(standing(lathe([(0, .0084), (.0052, .0084)], leafm, seg=12), c + V((1, 0, 0)) * .0285 * math.cos(a) + t * .0285 * math.sin(a), nn))
    for s_ in (-1, 1): o += [box((s_ * .062 - .008, .012, .100), (s_ * .062 + .008, .024, .126), ph, .003), box((s_ * .062 - .008, .050, .100), (s_ * .062 + .008, .062, .126), ph, .003), standing(lathe([(0, 0), (.026, 0), (.029, .004), (.029, .016), (.022, .026), (.012, .032), (0, .034)], ph, seg=28), (s_ * .092, .036, .104), (s_ * .35, 0, 1))]
    o.append(tube([(-.092, .036, .132), (-.060, .036, .143), (0, .036, .147), (.060, .036, .143), (.092, .036, .132)], .0125, ph, 12)); o.append(tube([(-.09, .06, .012), (-.15, .09, .006), (-.17, .02, .006), (-.13, -.06, .006), (-.20, -.02, .006), (-.24, .12, .006)], .0032, ph, 6)); return o
move(telephone(), (ex + .46, ey - .20, eh), math.pi - .35); solid(ex - 1, ey - .47, ex + 1, ey + .47)
scan('desk_lamp_arm_01', (ex + .80, ey - .22, eh), math.radians(200), .82, 5000, tint=(.10, .13, .11)); cup(ex + .36, ey + .10, eh, 2.2)
lathe([(0, 0), (.036, 0), (.038, .004), (.038, .095), (.0355, .095), (.035, .006), (0, .006)], covers[0], (ex - .20, ey - .22, eh), 28)
for i in range(5): a = i * 1.3; tube([(ex - .20 + .018 * math.cos(a), ey - .22 + .018 * math.sin(a), eh + .010), (ex - .20 + .036 * math.cos(a), ey - .22 + .036 * math.sin(a), eh + .165 + .012 * (i % 3))], .0036, (paint, red, paint, black, pw)[i], 6)

# ---------- plants, notice board, switches ----------
for s_, u in (('B', .98), ('F', .98)): slabw(s_, u - .036, u + .036, 0, .006, 1.16, 1.275, china, .002); slabw(s_, u - .005, u + .005, .005, .016, 1.205, 1.232, china, .001)
for s_, u in (('B', -1.9), ('R', 3.1), ('F', 1.35)): slabw(s_, u - .036, u + .036, 0, .006, .28, .395, china, .002)
scan('potted_plant_02', (-2.88, -3.36, 0), 1.0, 1.25, 6000, block=True); scan('potted_plant_02', (-1.16, 3.58, 0), 2.6, 1.0, 6000, block=True)
cork = mat('cork', 'linoleum_brown', .5, (.62, .62, .58), 1); obj('cork', [W('F', x, .012, z) for x, z in ((-2.55, 1.18), (-1.05, 1.18), (-1.05, 2.08), (-2.55, 2.08))], [(0, 1, 2, 3)], cork); o = bpy.data.objects['cork']; o.data.flip_normals() if o.data.polygons[0].normal.y < 0 else None; boxuv(o); moulding('F', -2.55, -1.05, 1.18, 2.08, [(0, .010), (0, .024), (.034, .024), (.034, 0)], birch, outside=True)
for x, z, w, h, a, m in ((-2.25, 1.72, .216, .279, .03, leafm), (-1.93, 1.78, .216, .279, -.04, leafm), (-1.62, 1.66, .28, .216, .02, manila), (-1.32, 1.80, .15, .20, -.05, leafm), (-1.95, 1.42, .13, .18, .06, manila), (-1.36, 1.44, .216, .14, .0, leafm)):
    q = box((-w / 2, -h / 2, 0), (w / 2, h / 2, .0015), m, 0, 1); q.matrix_basis = Matrix.Translation(W('F', x, .0135, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(a, 4, 'Z'); standing(lathe([(0, 0), (.003, 0), (.005, .006), (.0045, .009), (0, .010)], red if x < -1.7 else brass, seg=10), W('F', x, .015, z + h / 2 - .015), (0, 1, 0))

for o in bpy.data.objects:
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = {'window steel': .30, 'teak': .22, 'birch': .28, 'metal_office_desk': .20, 'potted_plant_02_pot': .3, 'modern_arm_chair_01_legs': .26, 'mid_century_lounge_chair': .055, 'blind slat': .4, 'cove base': .3, 'blind tape': .25}.get(o.data.materials[0].name, .14)
room['stand'] = {'p': [.1, 3.0], 'yaw': 0}
V0 = {'enter': ((.1, -3.7, 1.62), (.0, 1, 1.25), 76), 'pencils': ((rx - 2.35, cy + .5, 1.55), (rx, cy, 1.0), 58), 'sofa': ((1.3, 2.3, 1.55), (-3.0, -.6, .95), 66), 'desk': ((.75, -1.75, 1.6), (2.55, -3.6, .85), 58), 'cards': ((rx - .8, cy + .9, 1.25), (rx - .1, cy + 1.05, .84), 42), 'tv': ((-.6, .9, 1.5), (-2.9, 4, .9), 58), 'back': ((-.8, 3.4, 1.62), (.8, -4, 1.2), 74)}
finish(V0, light=2048)
