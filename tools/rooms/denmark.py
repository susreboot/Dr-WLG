"""1934: an assembly room at Voorhees, in Denmark, South Carolina, on a clear afternoon. Brick and plaster, tall windows, chairs in rows, a table with books, an upright piano."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament, denmark_art, denmark_things as things
start('denmark', 8.4, 9.6, 3.9, ambience='hall', exposure=2.3); H, L, T = 4.2, 4.8, 3.9; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('dry_orchard_meadow', 6, turn=math.radians(-36), view_exposure=.9, tint=(1, .95, .86)); sun((.76, -.20, -.47), 54, (1, .85, .64), 1.0)

# ---------- helpers ----------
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
things.tube = tube
def dial(S=512):
    p = f'{art}/civicdial_d.png'
    from PIL import ImageDraw, ImageFont
    s = S * 2; im = Image.new('RGB', (s, s), '#e6dcc4'); d = ImageDraw.Draw(im); c = s / 2; f = ImageFont.load_default(size=int(s * .085))
    for k, w in ((.93, 6), (.86, 3)): d.ellipse((c - c * k, c - c * k, c + c * k, c + c * k), outline='#1b1712', width=w)
    for i in range(60): a = i * math.tau / 60; q, e = .86, .93; d.line([c + c * q * math.sin(a), c - c * q * math.cos(a), c + c * e * math.sin(a), c - c * e * math.cos(a)], fill='#1b1712', width=10 if i % 5 == 0 else 4)
    for i, t in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):
        a = i * 30; g = Image.new('L', (260, 130), 0); q = ImageDraw.Draw(g); q.text((130, 65), t, 255, font=f, anchor='mm', stroke_width=3); g = g.resize((200, 150)).rotate(-a if True else 0, expand=True, resample=Image.BICUBIC); x, y = c + c * .70 * math.sin(math.radians(a)), c - c * .70 * math.cos(math.radians(a)); im.paste('#1b1712', (int(x - g.width / 2), int(y - g.height / 2)), g)
    r = np.random.default_rng(1); a = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32) * (1 + noise(S, 3, r, 5) * .12)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}

def page_maps(S=512):
    """Good book paper gone a little warm: faint fibres and foxing, nothing that looks like plaster."""
    p = f'{art}/bookpaper_d.png'
    if not os.path.exists(p): r = np.random.default_rng(6); a = np.array((226, 212, 180))[None, None] * (1 + noise(S, 3, r, 4) * .07 + r.normal(0, .008, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p)
    return {'d': p}
def twin(objs, at, turn=0, tint=None):
    """Another copy of something that already stands in the room (its footprint middle on the floor comes along)."""
    out = []; P = [o.matrix_basis @ v.co for o in objs for v in o.data.vertices]; c = V([(min(p[k] for p in P) + max(p[k] for p in P)) / 2 if k < 2 else min(p[2] for p in P) for k in range(3)])
    for o in objs: q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q['bake'] = o['bake']; out.append(q)
    return move(out, at, turn, 1, c)
def ribbon(pts, w, t, m, up): return sweep(pts, [(-w / 2, -t / 2), (-w / 2, t / 2), (w / 2, t / 2), (w / 2, -t / 2), (-w / 2, -t / 2)], m, up=up)

# ---------- materials ----------
floor = mat('pine floor', 'wood_floor_worn', 1.5, (.52, .53, .50), .62, grain='u', res=2048); brick = mat('dado brick', 'red_brick_03', 1.05, (.92, .80, .74), 1, nscale=1.0); plaster = mat('hall plaster', 'painted_plaster_wall', 3.2, (1.14, 1.22, 1.16), 1, nscale=.4); boards = mat('beadboard', 'white_planks_clean', 1.5, (1.28, 1.30, 1.20), 1, grain='v', nscale=.8)
wood = mat('dark trim', 'dark_wood', 1.5, (.42, .36, .30), .62, grain='u', nscale=.7); tabletop = mat('table oak', 'wood_table_worn', 1.3, (.70, .62, .50), 1.0, grain='u'); ebony = mat('ebony', 'lacquered_cherry_wood', 1.4, (1.1, .95, .9), .6, grain='u', nscale=.5); glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True)
brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); iron = mat('cast iron', color=(.028, .027, .025), rough=.5, metal=.6); silver = mat('radiator paint', 'painted_plaster_wall', 1.0, (.88, .82, .70), .55, nscale=.25); opal = mat('opal globe', color=(.88, .85, .78), rough=.14, emissive=(1.15, .92, .62), thin=.6)
leafm = mat('book paper', files=page_maps(), size=.5, rough=.9, res=512); ivory = mat('piano keys', color=(.74, .68, .54), rough=.22); black = mat('sharps', color=(.02, .019, .018), rough=.25); shade_ = mat('window shade', 'rough_linen', .5, (1.5, 1.05, .62), 1, thin=.42, nscale=.6); slate = mat('lesson slate', files=denmark_art.lesson(art), size=1, res=1536); chalk = mat('chalk', color=(.80, .79, .74), rough=.95); felt = mat('felt', 'poly_wool_herringbone', .3, (.5, .46, .42), 1)
gold = mat('gilt line', color=(.72, .47, .16), rough=.35, metal=1.0); covers = [mat(n, 'brown_leather', .3, c, .9) for n, c in (('book cloth', (.6, .42, .35)), ('book cloth red', (1.1, .28, .20)), ('book cloth green', (.30, .62, .42)), ('book cloth blue', (.30, .50, .95)), ('book cloth buff', (.95, 1.10, .95)), ('book cloth black', (.13, .12, .12)))]

# ---------- shell ----------
INV = {k: V(v) for k, v in INTO.items()}
def W(side, u, d, z):
    """Point at u along the wall, d metres into the room, z up."""
    return {'L': V((-H + d, u, z)), 'R': V((H - d, u, z)), 'B': V((u, L - d, z)), 'F': V((u, -L + d, z))}[side]
def slabw(side, u0, u1, d0, d1, z0, z1, m, b=.004, along=None, coll='vx', shift=None):
    p, q = W(side, u0, d0, z0), W(side, u1, d1, z1); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along, coll, shift)
def round3(side, u, w, d, profile, m, z=0):
    """A moulding returned round the three free sides of a pilaster or plinth."""
    p = [W(side, u - w / 2, 0, z), W(side, u - w / 2, d, z), W(side, u + w / 2, d, z), W(side, u + w / 2, 0, z)]; t = (p[2] - p[1]).normalized(); return sweep(p, profile, m, side=1 if V((0, 0, 1)).cross(INV[side]).dot(-t) > 0 else -1)
WH = 1.10; wy = (-2.9, 0, 2.9); ww, z0, z1 = 1.50, 1.02, 3.32
holesL = [window('L', y, ww, z0, z1, wood, glass, cols=3, rows=2, deep=.26) for y in wy]; door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H)
slab(0, floor, along=1); slab(T, boards, up=False, along=1)
for m, a, b in ((plaster, WH - .02, None), (brick, 0, WH)): wall('L', m, a, b, holesL, along=2); wall('R', m, a, b, along=2); wall('F', m, a, b, [door], along=2); wall('B', m, a, b, [door], along=2)
trim([(0, 0), (.026, 0), (.026, .17), (.020, .185), (.010, .195), (0, .195)], wood, 0); trim([(0, -.05), (.030, -.05), (.034, -.044), (.034, -.012), (.052, -.006), (.058, .006), (.052, .018), (0, .022)], wood, WH, gaps=[('L', y - ww / 2 - .13, y + ww / 2 + .13) for y in wy])
trim([(0, -.13), (.020, -.13), (.024, -.12), (.024, -.05), (.040, -.035), (.062, -.02), (.070, -.012), (.070, 0)], wood, T, doors=False); trim([(0, -.03), (.016, -.03), (.024, -.018), (.018, 0), (.024, .012), (.010, .022), (0, .022)], wood, 2.72, gaps=[('L', y - ww / 2 - .13, y + ww / 2 + .13) for y in wy], doors=False)
for y in (-1.6, 1.6): box((-H, y - .13, T - .24), (H, y + .13, T), wood, 0, 0, 'lm')   # boxed beams
doorway('F', wood, floor=floor); doorway('B', wood, floor=floor); beyond('F'); beyond('B', glow=.2)
for s, d in (('B', 1), ('F', 1)): slabw(s, -.76, .76, 0, .032, 2.42, 2.56, wood, .004, 0); round3(s, 0, 1.52, .032, [(0, 2.55), (.014, 2.56), (.030, 2.585), (.042, 2.59), (.042, 2.615), (0, 2.625)], wood)
for y, z in zip(wy, (2.52, 2.86, 2.66)):   # roller shades, each left where the last hand put it
    n = 14; v = [(-H + .03 + .004 * math.sin(i * 1.3), y + (j - .5) * (ww - .06), z1 - .05 + (z - z1 + .05) * i / n) for i in range(n + 1) for j in (0, 1)]; obj('shade', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], shade_, True, coll='vx'); o = tube([(-H + .035, y - ww / 2 + .02, z1 - .05), (-H + .035, y + ww / 2 - .02, z1 - .05)], .022, shade_); slabw('L', y - ww / 2 + .03, y + ww / 2 - .03, .022, .038, z - .02, z + .012, wood, .004, 1); tube([(-H + .03, y, z - .02), (-H + .032, y + .004, z - .14)], .0016, leafm, 5); tube([(-H + .032, y + .004 + .012 * math.cos(a * 1.05), z - .152 + .012 * math.sin(a * 1.05)) for a in range(6)], .0022, leafm, 5, closed=True, k=2)
def standing(o, at, n=(0, -1, 0)):
    """Turns a lathed piece so that its axis points along n."""
    M = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M @ x.matrix_basis
    return o
def radiator(side, u, n=13, h=.60, d0=.075):
    p = .062
    for i in range(n):
        x = u + (i - (n - 1) / 2) * p
        for d in (d0 + .035, d0 + .105): tube([W(side, x, d, .13), W(side, x, d, .30), W(side, x, d, h - .04)], .0225, silver, 7, k=1)
        for z, r in ((.13, .034), (h - .035, .034)): tube([W(side, x, d0 + .015, z), W(side, x, d0 + .03, z + .004), W(side, x, d0 + .110, z + .004), W(side, x, d0 + .125, z)], .029, silver, 7, k=1)
        if i in (0, n - 1):
            for d in (d0 + .03, d0 + .11): tube([W(side, x, d, .11), W(side, x, d, 0)], .015, silver, 8)
    e = (n - 1) / 2 * p; tube([W(side, u - e, d0 + .07, .13), W(side, u + e, d0 + .07, .13)], .014, silver, 8); tube([W(side, u - e, d0 + .07, h - .035), W(side, u + e, d0 + .07, h - .035)], .014, silver, 8)
    k = u + e; tube([W(side, k, d0 + .07, .13), W(side, k + .08, d0 + .07, .13), W(side, k + .10, d0 + .07, .10), W(side, k + .10, d0 + .07, 0)], .013, brass, 8); standing(lathe([(0, 0), (.02, 0), (.022, .01), (.010, .02), (.010, .05), (.026, .055), (.028, .066), (0, .07)], brass, seg=16), W(side, k + .10, d0 + .07, .13), (0, 0, 1))
    solid(*W(side, u - e - .1, 0, 0)[:2], *W(side, u + e + .15, d0 + .16, 0)[:2])
for y in wy: radiator('L', y, 17, .72)

# ---------- hung lights ----------
for x in (-1.95, 1.95):
    for y in (-2.75, 0.0, 2.75):
        z = 2.82; lathe([(0, 0), (.075, 0), (.078, -.010), (.062, -.03), (.03, -.045), (.012, -.05), (0, -.05)], brass, (x, y, T), 28); tube([(x, y, T - .04), (x, y, z + .22)], .008, brass, 8)
        lathe([(0, .25), (.014, .25), (.020, .235), (.050, .215), (.078, .185), (.082, .16), (.082, .135), (.074, .13), (0, .13)], brass, (x, y, z), 32); lathe([(.070, .150), (.070, .125), (.098, .105), (.142, .070), (.168, .020), (.172, -.020), (.158, -.070), (.122, -.115), (.07, -.142), (0, -.150)], opal, (x, y, z), 40); lamp((x, y, z - .24), 52, (1, .76, .48), .14)

# ---------- blackboard and lectern ----------
bx0, bx1, bz0, bz1 = 1.10, 3.72, 1.24, 2.33
obj('board', [W('B', bx0, .030, bz0), W('B', bx1, .030, bz0), W('B', bx1, .030, bz1), W('B', bx0, .030, bz1)], [(0, 1, 2, 3)], slate, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); moulding('B', bx0, bx1, bz0, bz1, [(0, .028), (0, .042), (.010, .048), (.055, .048), (.065, .040), (.070, .030), (.070, 0)], wood, outside=True)
slabw('B', bx0 - .03, bx1 + .03, .03, .125, bz0 - .035, bz0 - .015, wood, .005, 0); slabw('B', bx0 - .03, bx1 + .03, .113, .128, bz0 - .035, bz0 + .004, wood, .004, 0)
for i, (x, a) in enumerate(((1.42, .1), (1.52, -.2), (2.9, .3))): q = tube([(-.035, 0, 0), (.03, 0, 0)], .0055, chalk, 8); move(q, W('B', x, .08, bz0 - .009), a)
for x, a in ((3.25, .12), (2.0, -.2)): move([box((-.07, -.025, 0), (.07, .025, .028), felt, .004, 0), box((-.07, -.022, .028), (.07, .022, .042), wood, .004, 0)], W('B', x, .072, bz0 - .015), a)
def openbook(x, y, z, turn, tilt=0, cover=covers[0], k=1.0, lines=True):
    """An open book with pages that swell from the gutter; the print is too fine to read."""
    v, f, uv = [], [], []; n = 14
    for i in range(n + 1):
        t = i / n * 2 - 1; zz = .004 + .024 * (1 - abs(t) ** 2.2) - .016 * math.exp(-(t / .07) ** 2)
        for s in (-1, 1): v.append((t * .165, s * .115, zz)); uv.append((t * .28, s * .19))
    for i in range(n): a = 2 * i; f.append((a, a + 2, a + 3, a + 1))
    k0 = len(v)   # the edges of the leaves, down to the boards
    for i in range(n + 1): t = i / n * 2 - 1; [(v.append((t * .167, s * .117, .0048)), uv.append((t * .28, s * .19 + s * .02))) for s in (-1, 1)]
    for i in range(n): a, b = 2 * i, k0 + 2 * i; f += [(b, b + 2, a + 2, a), (a + 1, a + 3, b + 3, b + 1)]
    o = [obj('pages', v, f, leafm, True, [uv[k_] for q in f for k_ in q], 'vx'), box((-.175, -.125, 0), (.175, .125, .005), cover, .002)]; o[0]['fine'] = .05; o[0].data.set_sharp_from_angle(angle=math.radians(50)); h = lambda t: .0045 + .024 * (1 - abs(t / .165) ** 2.2) - .016 * math.exp(-(t / .165 / .07) ** 2)
    if lines:
        v, f = [], []
        for s in (-1, 1):
            for i in range(15):
                q = .088 - i * .0125; e = .135 if (i * 7 + s) % 5 else .10; P = [s * (.032 + (e - .032) * j / 4) for j in range(5)]
                for a, b in zip(P, P[1:]): c = len(v); v += [(a, q, h(a) + .0007), (b, q, h(b) + .0007), (b, q + .0024, h(b) + .0007), (a, q + .0024, h(a) + .0007)]; f.append((c, c + 1, c + 2, c + 3) if s > 0 else (c + 3, c + 2, c + 1, c))
        o.append(obj('print', v, f, black, coll='vx'))
    if tilt: [setattr(q, 'matrix_basis', Matrix.Rotation(tilt, 4, 'X') @ q.matrix_basis) for q in o]
    return move(o, (x, y, z), turn, k)
def closed(w, d, h, cover):
    b = .0022; return [box((-w / 2 + .002, -d / 2 + .003, b), (w / 2 - .004, d / 2 - .003, h - b), leafm, 0, 1), box((-w / 2, -d / 2, 0), (w / 2, d / 2, b), cover, .0008), box((-w / 2, -d / 2, h - b), (w / 2, d / 2, h), cover, .0008), box((-w / 2 - .002, -d / 2, 0), (-w / 2 + .001, d / 2, h), cover, .0008)]
def pile(x, y, z, items):
    for w, d, h, c, a in items: move(closed(w, d, h, covers[c]), (x + R.uniform(-.008, .008), y + R.uniform(-.008, .008), z), a); z += h + .0005
lx, ly = 1.72, 3.42   # lectern: a slope on a panelled stem, its reader faces the room
o = [box((-.27, -.22, 0), (.27, .22, .06), wood, .008), box((-.17, -.13, .06), (.17, .13, 1.02), wood, .005, 2), box((-.20, -.16, 1.0), (.20, .16, 1.035), wood, .006)]
for s in (-1, 1): q = [(-.13, -.13 * 1, .14), (.13, -.13, .14), (.13, -.13, .94), (-.13, -.13, .94)]
o.append(sweep(q, [(a * 1.1, b * 1.2) for a, b in PANEL], wood, up=(0, -1, 0), closed=True, side=1 if V((0, -1, 0)).cross(V((1, 0, 0))).z > 0 else -1)); sl = [box((-.31, -.22, 0), (.31, .24, .022), wood, .006, 0), box((-.31, .225, .02), (.31, .245, .045), wood, .004, 0)]
for q in sl: q.matrix_basis = Matrix.Translation((0, 0, 1.085)) @ Matrix.Rotation(-.30, 4, 'X')
v = [(x, y, z) for x in (-.185, .185) for y, z in ((-.145, 1.03), (.145, 1.03), (.145, 1.052), (-.145, 1.128))]; o.append(boxuv(obj('wedge', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2)], wood, coll='vx'), 0))
move(o + sl, (lx, ly, 0), 0); solid(lx - .33, ly - .26, lx + .33, ly + .28); b = openbook(0, 0, 0, math.pi, 0, covers[1], 1.15)
for q in b: q.matrix_basis = Matrix.Translation((lx, ly, 1.085)) @ Matrix.Rotation(-.30, 4, 'X') @ Matrix.Translation((0, .03, .023)) @ q.matrix_basis

# ---------- chairs in rows ----------
oakc = (.66, .30, .15); first = scan('painted_wooden_chair_02', (1.42, -2.92, 0), math.pi + .03, .80, 1900, tint=oakc); chairs = []
for j, y in enumerate((-2.92, -2.00, -1.08, -.16)):
    for i, x in enumerate((1.42, 2.04, 2.66, 3.28)):
        if i or j: twin(first, (x + R.uniform(-.03, .03), y + R.uniform(-.05, .05), 0), R.uniform(-.09, .09) + (.32 if (i, j) == (0, 2) else 0))
    solid(1.18, y - .30, 3.55, y + .28)
def hymnal(x, y, a, c=1, n=1):
    for i in range(n): move(closed(.142, .205, .023, covers[c]), (x + R.uniform(-.006, .006), y + R.uniform(-.006, .006), .470 + i * .0235), a + R.uniform(-.12, .12))
for x, y, a, c, n in ((2.66, -1.04, .3, 1, 1), (2.05, -2.90, -.2, 1, 2), (1.43, -.14, .1, 1, 1), (3.27, -.12, -.35, 3, 1), (2.03, -1.10, 1.2, 1, 1), (3.29, -1.98, .15, 1, 1), (1.44, -1.96, -.12, 3, 1), (2.68, -2.90, .5, 1, 1)): hymnal(x, y, a, c, n)
openbook(2.05, -.13, .470, .12, cover=covers[1], k=.72)

# ---------- the reading table ----------
tx, ty, tw, tl, th = -2.42, .12, .98, 2.50, .765
box((tx - tw / 2, ty - tl / 2, th - .034), (tx + tw / 2, ty + tl / 2, th), tabletop, .007, 1)['fine'] = .07; I = .07
for s in (-1, 1): box((tx + s * (tw / 2 - I) - .012, ty - tl / 2 + I, th - .145), (tx + s * (tw / 2 - I) + .012, ty + tl / 2 - I, th - .034), tabletop, .003, 1); box((tx - tw / 2 + I, ty + s * (tl / 2 - I) - .012, th - .145), (tx + tw / 2 - I, ty + s * (tl / 2 - I) + .012, th - .034), tabletop, .003, 0)
for sx in (-1, 1):
    for sy in (-1, 1): x, y = tx + sx * (tw / 2 - .075), ty + sy * (tl / 2 - .075); box((x - .038, y - .038, th - .20), (x + .038, y + .038, th - .034), tabletop, .005, 2); lathe([(0, 0), (.022, 0), (.026, .02), (.022, .05), (.028, .075), (.024, .09), (.036, .20), (.040, .34), (.034, .46), (.028, .50), (.040, .515), (.040, .535), (.030, .55), (.036, .565), (0, .565)], tabletop, (x, y, 0), 24)
solid(tx - tw / 2, ty - tl / 2, tx + tw / 2, ty + tl / 2)
for x, y, a in ((tx + .66, ty - .70, .10), (tx + .80, ty + .15, -.30), (tx + .62, ty + .86, .06)): twin(first, (x, y, 0), a + math.pi / 2)
for x, y, a in ((tx - .64, ty - .62, -.07), (tx - .66, ty + .62, .12)): twin(first, (x, y, 0), a - math.pi / 2)
solid(tx + .40, ty - 1.0, tx + 1.05, ty + 1.12); solid(tx - .95, ty - .9, tx - .4, ty + .9)
openbook(tx + .22, ty - .66, th, math.pi / 2 - .12); openbook(tx - .25, ty + .52, th, -math.pi / 2 + .10, cover=covers[2]); pile(tx - .02, ty + .06, th, ((.17, .24, .034, 0, .15), (.16, .225, .026, 3, -.05), (.15, .215, .030, 1, .28), (.13, .19, .018, 2, .1))); pile(tx + .10, ty - 1.05, th, ((.16, .23, .028, 2, 1.4), (.15, .21, .022, 0, 1.62)))
papers = mat('school papers', files=denmark_art.papers(art), size=1, rough=.88)
def sheet(x, y, a, q, z=th, lift=.006): return move(things.leaf(q, papers, seed=int(x * 97 + y * 31), lift=lift), (x, y, z), a)
for x, y, a, q in ((tx + .27, ty + .28, 1.45, 0), (tx + .20, ty + .52, 1.74, 1), (tx + .27, ty + .93, 1.62, 3), (tx - .29, ty - .62, -1.44, 1), (tx - .22, ty - .33, -1.70, 0), (tx + .02, ty - .30, .5, 1)): sheet(x, y, a, q, th + R.uniform(0, .0012))
yel = mat('pencil paint', color=(.62, .33, .05), rough=.35); lead = mat('pencil wood', color=(.62, .44, .26), rough=.8)
def pencil(x, y, z, a): return move([tube([(-.085, 0, .0038), (.075, 0, .0038)], .0036, yel, 6), standing(lathe([(.0036, 0), (.0008, .015), (0, .016)], lead, seg=8), (.075, 0, .0038), (1, 0, 0)), tube([(-.098, 0, .0038), (-.085, 0, .0038)], .0040, brass, 8)], (x, y, z), a)
for x, y, a in ((tx + .30, ty + .24, .5), (tx + .08, ty - .40, 1.9), (tx - .10, ty + .92, -.4), (tx + .30, ty + .93, 1.2)): pencil(x, y, th + .002, a)
scan('round_spectacles', (tx + .02, ty + .32, th), .7, .9, 1600); lathe([(0, 0), (.036, 0), (.038, .004), (.038, .085), (.040, .09), (.036, .09), (.035, .008), (0, .008)], mat('white enamel', color=(.72, .71, .66), rough=.2), (tx - .30, ty + .12, th), 28); tube([(tx - .30, ty + .158, th + .072), (tx - .30, ty + .185, th + .065), (tx - .30, ty + .185, th + .030), (tx - .30, ty + .158, th + .022)], .004, bpy.data.materials['white enamel'], 6)
anchor('table', (tx, ty, .95), (1, 0, 0), 2.5, .6, view=(tx + 2.15, ty - 1.35, 1.62), to=(tx + .05, ty + .02, .82), hit=(1.9, 1.1, 2.7))

# ---------- the piano ----------
def piano():
    o = []; w, d = 1.50, .30; A = lambda x0_, x1, y0, y1, a, b, m=ebony, bv=.004, al=None: o.append(box((x0_, y0, a), (x1, y1, b), m, bv, al)) or o[-1]
    h = w / 2; f = -d - .02   # front face of the case; the wall is at y = 0
    for s in (-1, 1): a, b = sorted((s * h, s * (h - .038))); A(a, b, f, -.03, 0, 1.27, al=2); A(a, b, f - .30, f, .60, .745, al=1); A(a, b, f - .30, f + .02, .575, .605, al=1); A(*sorted((s * (h - .002), s * (h - .062))), f - .30, f, 0, .075, al=1)
    for s in (-1, 1): o.append(lathe([(0, .075), (.030, .075), (.034, .09), (.026, .105), (.030, .13), (.026, .20), (.034, .36), (.036, .44), (.026, .50), (.036, .515), (.036, .54), (.028, .555), (.034, .575), (0, .575)], ebony, (s * (h - .032), f - .262, 0), 24))
    A(-h - .015, h + .015, f - .025, -.02, 1.27, 1.295, bv=.007, al=0); A(-h + .038, h - .038, f + .02, -.03, .02, 1.268, bv=0, al=0); A(-h + .038, h - .038, f, f + .03, .0, .10, al=0)
    def frame(x0_, x1, a, b, y): p = [(x0_, y, a), (x1, y, a), (x1, y, b), (x0_, y, b)]; o.append(sweep(p, [(q[0] * 1.2, q[1] * 1.3) for q in PANEL], ebony, up=(0, -1, 0), closed=True, side=1 if V((0, -1, 0)).cross(V((1, 0, 0))).z > 0 else -1))
    A(-h + .04, h - .04, f + .004, f + .03, .10, .56, bv=0, al=0); frame(-h + .10, h - .10, .15, .51, f + .004); A(-h + .04, h - .04, f + .002, f + .03, .86, 1.24, bv=0, al=0)
    for a, b in ((-h + .08, -.30), (-.26, .26), (.30, h - .08)): frame(a, b, .90, 1.20, f + .002)
    A(-h + .038, h - .038, f - .285, f + .02, .60, .640, al=0); A(-h + .038, h - .038, f - .298, f - .283, .605, .672, al=0)   # key bed and slip
    q = A(-h + .04, h - .04, -.012, .012, 0, .155, bv=.005, al=0); q.matrix_basis = Matrix.Translation((0, f - .075, .70)) @ Matrix.Rotation(-.16, 4, 'X')   # open fall
    W0 = .0235; n = 52; kx = -n * W0 / 2
    for s in (-1, 1): A(*sorted((s * (n * W0 / 2 + .001), s * (h - .039))), f - .283, f - .08, .64, .715, bv=.004, al=1)
    v, g = [], []; vb, gb = [], []
    def key(v, g, x0_, x1, y0, y1, a, b, top=0):
        c = len(v); v += [(x0_, y0, a), (x1, y0, a), (x1, y1, a), (x0_, y1, a), (x0_ + top, y0 + top * 2, b), (x1 - top, y0 + top * 2, b), (x1 - top, y1, b), (x0_ + top, y1, b)]; g += [(c + 4, c + 5, c + 6, c + 7), (c, c + 1, c + 5, c + 4), (c + 1, c + 2, c + 6, c + 5), (c + 3, c, c + 4, c + 7)]
    for i in range(n):
        x = kx + i * W0; dz = R.uniform(-.0006, .0006); key(v, g, x + .0006, x + W0 - .0006, f - .235, f - .08, .655, .693 + dz, .0006)
        if (i % 7) not in (1, 4) and i < n - 1: key(vb, gb, x + W0 - .0055, x + W0 + .0055, f - .178, f - .08, .690, .705, .0012)
    for m, a, b in ((ivory, v, g), (black, vb, gb)): q = obj('keys', a, b, m, coll='vx'); o.append(q)
    q = A(-.42, .42, -.008, .008, 0, .21, bv=.004, al=0); q.matrix_basis = Matrix.Translation((0, f - .035, .895)) @ Matrix.Rotation(-.20, 4, 'X'); A(-.42, .42, f - .075, f - .005, .882, .897, al=0)   # music desk
    for i in range(3): x = (i - 1) * .075; o.append(tube([(x, f + .02, .055), (x, f - .05, .055), (x, f - .085, .048)], .008, brass, 8)); o.append(standing(lathe([(0, 0), (.022, 0), (.024, .004), (.018, .009), (0, .010)], brass, seg=20), (x, f - .095, .044), (0, 0, 1)))
    return o
pcx = -2.55; move(piano(), (pcx, L - .02, 0)); solid(pcx - .78, L - .66, pcx + .78, L); b = [move(things.leaf(2, papers, .20, .255, .003, k), (x, 0, 0), a) for k, x, a in ((5, -.105, .012), (6, .105, -.02))]; py = L - .02 - .32 - .043
for q in b: q.matrix_basis = Matrix.Translation((pcx + .03, py - .010, .900)) @ Matrix.Rotation(math.pi / 2 - .20, 4, 'X') @ Matrix.Translation((0, .125, .006)) @ q.matrix_basis
pile(pcx + .52, L - .20, 1.295, ((.19, .25, .024, 1, .2), (.18, .24, .020, 0, .05), (.17, .235, .018, 3, .34)))
def stool(x, y):
    lathe([(0, .50), (.15, .50), (.168, .508), (.172, .525), (.165, .54), (.10, .547), (0, .545)], ebony, (x, y, 0), 44); lathe([(0, .30), (.03, .30), (.04, .32), (.024, .34), (.020, .50), (0, .50)], ebony, (x, y, 0), 20); lathe([(0, .25), (.055, .25), (.065, .27), (.055, .30), (0, .31)], ebony, (x, y, 0), 28)
    for i in range(4): a = i * math.pi / 2 + .5; c = V((math.cos(a), math.sin(a), 0)); p, q = V((x, y, .285)) + c * .04, V((x, y, 0)) + c * .20; d = q - p; lathe([(0, 0), (.014, 0), (.018, .03), (.012, .05), (.020, .11), (.022, .16), (.013, .20), (.018, .22), (.012, .25), (.014, d.length - .02), (.018, d.length), (0, d.length)], ebony, (0, 0, 0), 16).matrix_basis = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
stool(pcx + .08, L - .81); solid(pcx - .15, L - .99, pcx + .3, L - .6)   # pushed in, so that one can step up to the wall

# ---------- the wall by the entry: books, clock, hats on pegs; a plant on a sill ----------
def bookcase(cx, w=1.5, h=1.55, d=.30, n=4):
    side = 'F'; A = lambda a, b, d0, d1, c, e, m=wood, bv=.003, al=None: slabw(side, a, b, d0, d1, c, e, m, bv, al)
    for s in (-1, 1): A(*sorted((cx + s * w / 2, cx + s * (w / 2 - .028))), 0, d, 0, h, al=2)
    A(cx - w / 2 - .02, cx + w / 2 + .02, 0, d + .02, h, h + .03, bv=.007, al=0); A(cx - w / 2, cx + w / 2, 0, .012, .08, h, bv=0, al=0); A(cx - w / 2 + .028, cx + w / 2 - .028, .02, d - .012, 0, .09, al=0); p = (h - .09) / n
    for i in range(n): A(cx - w / 2 + .028, cx + w / 2 - .028, .012, d - .004, .09 + i * p, .112 + i * p, al=0)
    for i in range(n):
        x = cx - w / 2 + .034; z = .112 + i * p; stop = cx + w / 2 - .06 - (.0, .34, .12, .22)[i % 4]
        while x < stop:
            t = R.uniform(.018, .045); bh = R.uniform(.19, min(.27, p - .05)); bd_ = R.uniform(.15, .20); c = covers[R.choices(range(6), (3, 2, 3, 3, 2, 2))[0]]; lean = R.random() < .05
            y1 = d - .035 - R.uniform(0, .012); m_ = 6; pr_ = [(x + t * k / m_, y1 + .005 * math.sin(math.pi * k / m_)) for k in range(m_ + 1)] + [(x + t, y1 - bd_), (x, y1 - bd_)]; k = len(pr_)   # a book with a rounded back
            q = obj('spine', [W(side, a, b, c_) for c_ in (z, z + bh) for a, b in pr_], [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)] + [tuple(range(k, 2 * k))], c, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q.data.flip_normals() if q.data.polygons[-1].normal.z < 0 else None; q.data.set_sharp_from_angle(angle=math.radians(40)); q['fine'] = .3; boxuv(q, 2)
            if t > .022 and c is not covers[4] and R.random() < .55:
                for e in ((.10, .115, .80, .815) if R.random() < .5 else (.72, .90)): slabw(side, x + .0025, x + t - .0025, y1 + .0030, y1 + .0056, z + bh * e, z + bh * e + .0018, gold, 0)
            x += t + .0008
    solid(cx - w / 2, -L, cx + w / 2, -L + d + .03)
bookcase(-2.5); scan('brass_vase_01', (-2.95, -L + .16, 1.58), 0, .7, 1800); openbook(-2.2, -L + .17, 1.58, .06, cover=covers[2])
face = mat('civic dial', files=dial(), size=1, rough=.45, res=512); cz, cu = 3.10, 0
standing(lathe([(0, 0), (.225, 0), (.232, .008), (.232, .05), (.222, .064), (.19, .070), (.165, .066), (.160, .05)], wood, seg=8), W('F', cu, 0, cz), (0, 1, 0)); standing(lathe([(.172, .064), (.176, .074), (.168, .080), (.160, .076), (.157, .062)], brass, seg=48), W('F', cu, 0, cz), (0, 1, 0)); n = 48; r_ = .160
obj('dial', [W('F', cu, .062, cz)] + [W('F', cu - r_ * math.sin(i / n * math.tau), .062, cz + r_ * math.cos(i / n * math.tau)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], face, uvs=[q for i in range(n) for q in ((.5, .5), (.5 + .5 * math.sin(i / n * math.tau), .5 + .5 * math.cos(i / n * math.tau)), (.5 + .5 * math.sin((i + 1) / n * math.tau), .5 + .5 * math.cos((i + 1) / n * math.tau)))], coll='vx')
def hand(a, l, w, d): s, c = math.sin(a), math.cos(a); return obj('hand', [W('F', cu - (s * q + c * p), d, cz + c * q - s * p) for p, q in ((-w, -.03), (w, -.03), (w * .5, l), (-w * .5, l))], [(0, 1, 2, 3)], iron, coll='vx')
hand(math.radians(15.75 * 30), .082, .006, .066); hand(math.radians(45 * 6), .125, .0045, .069)
slabw('R', -4.4, -2.6, 0, .022, 1.66, 1.76, wood, .004, 1); pegs = [-4.25 + i * .30 for i in range(6)]
for u in pegs: tube([W('R', u, .02, 1.72), W('R', u, .05, 1.725), W('R', u, .085, 1.75)], .008, brass, 8)
fel = mat('hat felt', 'poly_wool_herringbone', .3, (.33, .27, .22), 1, nscale=.4); band = mat('hat band', color=(.03, .026, .024), rough=.6)
def hat(u, m, tilt):
    o = [lathe([(.150, .012), (.148, .004), (.125, -.002), (.092, .002), (.088, .010), (.086, .055), (.080, .092), (.066, .112), (.040, .108), (0, .096)], m, seg=40), lathe([(.0895, .008), (.0890, .034), (.0865, .035)], band, seg=40)]
    for q in o: q.matrix_basis = Matrix.Translation(W('R', u, .058, 1.70)) @ Matrix.Rotation(-math.pi / 2 - tilt, 4, 'Y') @ Matrix.Scale(1.12, 4, (0, 1, 0)) @ q.matrix_basis
hat(pegs[1], fel, .22); hat(pegs[4], mat('straw', 'hessian_230', .25, (1.05, .95, .74), 1), .18)
scan('potted_plant_01', (-H - .06, 2.52, z0 + .002), .4, .42, 3500)
framed('voorhees', 'voorheesThen', 'R', 1.25, 1.90, ebony, leafm, w=1.55, border=.09); framed('wright', 'denmarkWright', 'B', pcx, 1.96, ebony, leafm, h=.76, border=.08)   # the founder's place: over the piano, facing the room


# ---------- pictures of other rooms and other classes ----------
framed('adultclass', 'denmarkClass', 'R', -1.15, 1.94, ebony, leafm, w=1.16, border=.08); framed('books', 'denmarkBooks', 'B', -1.275, 1.93, ebony, leafm, h=.66, border=.055); framed('church', 'denmarkChurch', 'F', 2.35, 1.93, ebony, leafm, w=1.22, border=.08)
anchor('lesson', W('B', (bx0 + bx1) / 2, .03, (bz0 + bz1) / 2), (0, -1, 0), bx1 - bx0, bz1 - bz0, view=((bx0 + bx1) / 2 - .15, 1.75, 1.62), to=((bx0 + bx1) / 2, L, 1.70), hit=(2.7, 1.15, .14))

# ---------- the industrial school: a joiner's bench under its tool board, a sewing machine at the window ----------
steel = mat('tool steel', color=(.42, .41, .39), rough=.34, metal=1.0); beech = mat('bench beech', 'wood_table_worn', 1.1, (1.45, 1.42, 1.22), 1.0, grain='u'); pine = mat('planed pine', 'cherry_veneer', .8, (1.25, 1.45, .92), 1.3, grain='v', nscale=.4); endgrain = mat('end grain', color=(.40, .25, .12), rough=.85); boxwood = mat('boxwood', color=(.56, .38, .13), rough=.45); rosewood = mat('rosewood', color=(.085, .036, .022), rough=.4)
japan = mat('black japan', color=(.012, .012, .013), rough=.20); gilt = gold; belt = mat('belt leather', color=(.13, .07, .035), rough=.7); thread = mat('thread', color=(.55, .52, .45), rough=.9); shav = mat('shavings', color=(.76, .55, .32), rough=.8, thin=.45); hole = mat('hole', color=(.02, .015, .01), rough=1)
M = dict(beech=beech, end=endgrain, steel=steel, brass=brass, dark=hole, pine=pine, pinedark=endgrain, dark2=rosewood, boxwood=boxwood, japan=japan, gilt=gilt, oak=tabletop, belt=belt, thread=thread)
Bx, By, Bh = H - .33, 3.36, .84; q90 = -math.pi / 2; move(things.bench(M), (Bx, By, 0), q90); solid(Bx - .41, By - .77, H, By + .77)
def on(o, along, deep, z=0, turn=0):
    """Puts pieces on the bench: along it from the vice end, deep from its front edge."""
    return move(o, (Bx - .29 + deep, By + .75 - along, Bh + z), q90 + turn)
bx_, side_ = things.dovetail_box(M); on(bx_, .78, .20, .0004, .10); on(side_, 1.08, .205, .0004, -.32)
scan('hand_plane_no4', (Bx - .29 + .14, By + .75 - .46, Bh), q90 + .22, .80, 3200)
for o in on(things.mallet(M), 1.33, .22, .0): o.matrix_basis = Matrix.Translation((0, 0, .043)) @ o.matrix_basis @ Matrix.Rotation(math.pi / 2, 4, 'Y')
for i, (w_, a) in enumerate(((.025, .05), (.018, -.06), (.010, .12))): on(things.chisel(M, w_), .16 + i * .052, .265, .0145, a)
on(things.square(M), 1.20, .16, .0004, .5); on(things.rule(M), .52, .335, .0004, -.1)
for o in pencil(Bx - .29 + .075, By + .75 - .92, Bh, 1.2): pass
for i in range(26):
    r_ = R.random(); o = things.shaving(shav, i, R.uniform(.020, .040)); g = i >= 12
    if g: move(o, (Bx - .29 - R.uniform(.02, .34), By + .75 - R.uniform(.12, .95), .001), R.uniform(0, 6.2), R.uniform(.8, 1.25))
    else: on([o], R.uniform(.28, .66), R.uniform(.03, .36), .0005, R.uniform(0, 6.2))
scan('small_oil_can_01', (Bx + .12, By - .42, .284), 2.2, .62, 1800); scan('wooden_crate_01', (Bx + .02, By + .16, .284), math.pi / 2 + .03, .72, 3200)
TR = 1.80   # height of the tool rail
slabw('R', By - .74, By + .74, 0, .020, TR + .025, TR + .115, wood, .004, 1);    # tool rail
def hang(name, u, z, turn, deep, tris, k=1, roll=0):
    """A scanned tool hung flat against the wall: the thin side towards the plaster, z the height of its middle."""
    o = scan(name, (0, 0, 0), 0, k, tris); P = [q.matrix_basis @ v.co for q in o for v in q.data.vertices]; c = V([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
    for q in o: q.matrix_basis = Matrix.Translation(W('R', u, deep, z)) @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation(-c) @ q.matrix_basis
    return o
def nail(u, z, d=.05): tube([W('R', u, .012, z), W('R', u, d, z + .004)], .0032, iron, 6)
hang('handsaw_wood', By + .44, TR - .16, 0, .045, 1800, 1, math.pi / 2); nail(By + .40, TR + .06, .07); hang('handsaw_wood', By + .20, TR - .16, 0, .045, 1800, .88, math.pi / 2); nail(By + .17, TR + .06, .07)
hang('vintage_hand_drill', By - .06, TR - .17, 0, .095, 3000, .82); nail(By - .06, TR + .06, .10); hang('wooden_hammer_01', By - .27, TR - .09, math.pi / 2, .040, 1500, 1); nail(By - .245, TR + .015, .06); nail(By - .295, TR + .015, .06)
for i, u in enumerate((By - .46, By - .53, By - .60)): hang('flathead_screwdriver', u, TR - .03 - .015 * i, 0, .042, 700, (.95, .80, .66)[i], math.pi); [nail(u + e, TR + .05, .06) for e in (-.013, .013)]
anchor('trades', (Bx, By, 1.15), (-1, 0, 0), 1.5, 1.2, view=(1.55, 2.55, 1.66), to=(Bx - .02, By, 1.22), hit=(.75, 1.9, 1.6))

sx, sy = -3.44, 2.82; move(things.sewing(M), (sx, sy, 0), math.pi / 2); solid(sx - .23, sy - .47, sx + .23, sy + .47)
print_ = mat('calico', files=denmark_art.calico(art), size=.16, rough=.9, thin=.10, res=512); cot = mat('feed cotton', 'rough_linen', .5, (1.5, 1.32, 1.02), 1, thin=.15, nscale=.5)
def swing(p): return (sx - p[1], sy + p[0], p[2])   # from the machine's own axes to the room
things.drape([swing(p) for p in ((-.17, .13, .813), (-.17, .06, .811), (-.17, -.02, .8105), (-.18, -.06, .809), (-.19, -.12, .777), (-.19, -.20, .770), (-.20, -.226, .745), (-.20, -.236, .62), (-.205, -.240, .47), (-.21, -.236, .36))], .32, print_, .013, 4, out=(1, 0, 0), across=(0, 1, 0))
for i, (w_, d_, m_) in enumerate(((.24, .19, cot), (.23, .18, print_), (.24, .185, cot))): move(box((-w_ / 2, -d_ / 2, 0), (w_ / 2, d_ / 2, .020), m_, .0085), (sx - .09, sy + .325, .765 + .0205 * i), .06 * i)
twin(first, (sx + .56, sy - .04, 0), math.pi / 2 + .14); solid(sx + .36, sy - .28, sx + .78, sy + .2)
scan('wicker_basket_02', (sx + .10, sy - .72, 0), .5, 1.0, 5200)

# ---------- globe, map, flowers ----------
move(things.globe(mat('globe', files=denmark_art.globe(art), size=1, rough=.32), wood, brass), (tx - .12, ty + .98, th), .4)
mw, mh, mu, mz = .98, .98 * 832 / 1024, -1.45, 1.76; mp = mat('state map', files=denmark_art.statemap(art), size=1, rough=.75); n = 10
P = [[W('L', mu + s * mw / 2, .020 + .010 * math.sin(math.pi * j / n) ** 2, mz - mh / 2 + mh * j / n) for s in (-1, 1)] for j in range(n + 1)]; things.grid(P, mp, [[(q, j / n) for q in (0, 1)] for j in range(n + 1)])
for z in (mz - mh / 2, mz + mh / 2): tube([W('L', mu - mw / 2 - .035, .022, z), W('L', mu + mw / 2 + .035, .022, z)], .0135, ebony, 12); [things.aim(lathe([(.0135, 0), (.019, .004), (.019, .010), (.010, .016), (.012, .024), (0, .030)], ebony, seg=14), W('L', mu + s * (mw / 2 + .035), .022, z), (0, s, 0)) for s in (-1, 1)]
tube([W('L', mu - .30, .022, mz + mh / 2 + .012), W('L', mu, .012, mz + mh / 2 + .115), W('L', mu + .30, .022, mz + mh / 2 + .012)], .0022, leafm, 5, k=1); tube([W('L', mu, 0, mz + mh / 2 + .112), W('L', mu, .022, mz + mh / 2 + .118)], .004, brass, 6)
fx, fy = 2.78, 4.36; lathe([(0, .690), (.225, .690), (.232, .696), (.234, .706), (.228, .714), (0, .715)], tabletop, (fx, fy, 0), 48); lathe([(.05, .690), (.07, .682), (.040, .66), (.024, .62), (.030, .56), (.022, .50), (.036, .36), (.044, .28), (.030, .235), (.046, .22), (.046, .17), (.028, .155), (0, .15)], tabletop, (fx, fy, 0), 26)
for i in range(3): a = i / 3 * math.tau + .5; u = V((math.cos(a), math.sin(a), 0)); c = V((fx, fy, 0)); tube([c + u * .03 + V((0, 0, .20)), c + u * .11 + V((0, 0, .185)), c + u * .18 + V((0, 0, .09)), c + u * .235 + V((0, 0, .016))], .0155, tabletop, 9)
solid(fx - .22, fy - .22, fx + .22, L)
F = dict(stem=mat('stems', color=(.10, .19, .05), rough=.6), leafy=mat('garden leaves', color=(.075, .17, .045), rough=.55, thin=.4), zinnia=mat('zinnia red', color=(.56, .055, .045), rough=.7, thin=.35), zinnia2=mat('zinnia pink', color=(.72, .20, .30), rough=.7, thin=.35), coral=mat('zinnia coral', color=(.78, .24, .10), rough=.7, thin=.35), susan=mat('susan gold', color=(.80, .43, .03), rough=.7, thin=.35), eye=mat('flower eye', color=(.075, .035, .016), rough=.95))
scan('ceramic_vase_04', (fx - .03, fy + .02, .715), .6, .60, 2600); things.bouquet(F, (fx - .03, fy + .02, .715 + .20), 13, 3, .15, .105); pile(fx + .13, fy - .08, .715, ((.13, .18, .02, 1, .4),))

# ---------- coats, an umbrella, broom and pail by the door ----------
wool = mat('coat wool', 'poly_wool_herringbone', .4, (.36, .27, .21), 1); navy = mat('coat navy', 'poly_wool_herringbone', .4, (.13, .16, .26), 1); tan = mat('coat tan', 'rough_linen', .5, (.75, .55, .36), 1, nscale=.6)
horn = mat('horn button', color=(.05, .032, .02), rough=.35); things.coat('R', pegs[2], 1.735, wool, 1.02, .21, 2, button=horn); things.coat('R', pegs[5], 1.735, navy, 1.08, .20, 6, button=horn); things.coat('R', pegs[0], 1.735, tan, .92, .19, 9, button=horn)
things.umbrella(dict(silk=mat('umbrella silk', color=(.018, .018, .022), rough=.55), cane=mat('cane', color=(.30, .15, .05), rough=.4)), (3.86, -4.62, 0), (4.13, -4.70, .86))
o = scan('wooden_broom', (0, 0, 0), 0, 1, 2600)
for q in o: q.matrix_basis = Matrix.Translation((1.02, -4.60, .004)) @ Matrix.Rotation(rad_ := math.radians(-7.5), 4, 'X') @ Matrix.Rotation(.05, 4, 'Z') @ q.matrix_basis if False else Matrix.Translation((1.06, -4.55, .004)) @ Matrix.Rotation(math.radians(7.0), 4, 'X') @ q.matrix_basis
scan('wooden_bucket_01', (1.62, -4.56, 0), .8, .62, 2200)

for o in bpy.data.objects:
    if o.name.startswith('mount'): o['bake'] = 'vx'; o['fine'] = .05   # a mount this narrow comes out blotchy in the light map
for o in bpy.data.objects:
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = {'dark trim': .28, 'radiator paint': .26, 'ebony': .22, 'table oak': .20, 'painted_wooden_chair_02': .34, 'book cloth': .2, 'book cloth red': .2, 'book cloth green': .2, 'book cloth blue': .2, 'book cloth buff': .3, 'book cloth black': .3, 'bench beech': .16, 'black japan': .3, 'tool steel': .4, 'gilt line': .5, 'thread': 9, 'belt leather': .4, 'stems': .3, 'tail': 9}.get(o.data.materials[0].name, .14)
room['stand'] = {'p': [.05, 3.75], 'yaw': 0}
V0 = {'enter': ((.0, -4.35, 1.62), (-.1, 1, 1.42), 76), 'table': ((tx + 2.15, ty - 1.35, 1.62), (tx + .05, ty + .02, .82), 52), 'piano': ((-.9, 2.2, 1.55), (-2.7, 4.8, 1.0), 58), 'board': ((-.2, .6, 1.6), (3.0, 4.8, 1.45), 62), 'back': ((-.5, 4.2, 1.62), (.4, -4.8, 1.4), 74), 'photo': ((1.6, 1.25, 1.75), (4.2, 1.25, 1.9), 50), 'trades': ((1.55, 2.55, 1.66), (Bx - .02, By, 1.22), 58), 'church': ((1.2, -1.2, 1.62), (2.4, -4.8, 1.75), 56), 'deskt': ((tx + .95, ty - .3, 1.35), (tx, ty + .1, .78), 60), 'benchtop': ((Bx - .85, By + .55, 1.35), (Bx, By + .12, .86), 50), 'sewing': ((-1.75, 1.85, 1.45), (sx, sy, .75), 46), 'sewhead': ((sx + .55, sy - .45, 1.12), (sx, sy, .85), 44), 'flowers': ((2.3, 3.55, 1.25), (fx, fy, .88), 46), 'globe': ((tx + .7, ty + .25, 1.25), (tx - .08, ty + .85, .88), 52), 'coats': ((2.0, -4.0, 1.6), (4.2, -3.6, 1.25), 60), 'left': ((.6, -.2, 1.62), (-4.2, .6, 1.3), 74), 'right': ((-.9, .3, 1.62), (4.2, .2, 1.3), 80), 'case': ((-1.9, -2.7, 1.5), (-2.5, -4.8, .95), 56), 'books': ((-1.5, 2.4, 1.62), (-1.6, 4.8, 1.6), 56)}
finish(V0)
