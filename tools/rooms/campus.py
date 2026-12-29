"""1960s: the front hall of the school in West Columbia. Morning sun through the glazed wall, waxed tile, steel lockers, and the campus model under glass."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from school import *
import kit
RAY = (1, .42, -.78); outdoors('wlg_grounds_1960s', 2, False, RAY)
start('campus', 9, 10, 3.2, ambience='corridor', exposure=1.0); H, L, T = 4.5, 5, 3.2
sky('wlg_grounds_1960s', 4.0, view_exposure=1.0); sun(RAY, 24, (1, .90, .74), .7); beyond('F', (.75, .72, .64), .10); beyond('B', (.75, .72, .64), .10)

# ---------- materials ----------
block = cmu(); cream = mat('cmu cream', files=block, size=1.624, color=hexc('#f2ecd9'), rough=1); drawn = lambda n_: {k: f'{TEX}/campus-{n_}_{k}.webp' for k in 'dnr'}; share = drawn('cmu-cream')
green = mat('cmu green', maps=share, size=1.624, color=hexc('#a7c0a8'), rough=.85); floor = mat('vinyl tile floor', files=vct(), size=2.438, res=2048, color=(1.10, 1.05, .95)); tiles = mat('acoustic tile', files=acoustic(), size=2.4384, color=(1, 1, .98), res=2048); leak = mat('acoustic stained', files=stained(), size=1, rough=.95, res=1024)
brick = mat('buff brick', 'brick_wall_13', 1.6, (1.75, 1.52, 1.22), 1, nscale=1.2); alu = mat('aluminium', color=(.60, .60, .59), rough=.34, metal=1.0); dark = mat('dark rubber', color=(.025, .025, .027), rough=.6); enamel = mat('white enamel', color=(.80, .80, .77), rough=.35)
steel = mat('stainless', color=(.62, .62, .61), rough=.20, metal=1.0); chrome = steel; locker = mat('locker enamel', 'painted_plaster_wall', 1.3, tuple(c * 1.9 for c in hexc('#5e7f76')), .55, nscale=.12); lockin = locker; forest = mat('door paint', color=hexc('#2f5a4c'), rough=.38); stripe = forest
glass = mat('window glass', color=(.965, .985, .975), rough=.02, glass=True); vitrine = mat('vitrine glass', color=(.985, .995, .99), rough=.02, glass=True, double=True); [setattr(q.inputs['IOR'], 'default_value', 1.16) for q in vitrine.node_tree.nodes if q.type == 'FRESNEL']; oak = mat('oak', 'oak_veneer_01', 1.1, (.92, .80, .66), .72, nscale=.6); stone = mat('precast sill', 'concrete_pavement', 2.9, (2.0, 1.92, 1.75), .8, nscale=.4); vinylseat = mat('seat vinyl', 'leather_red_02', .5, (1.30, .88, .24), .75, nscale=.6); corkm = mat('cork', files=cork(), size=1.0)
heater = mat('convector enamel', color=hexc('#cfc8b4'), rough=.42); gb = mat('grille shadow', color=(.02, .02, .02), rough=.8)
cool, warm = mat('tube cool', color=(.9, .9, .9), rough=.4, emissive=(7.6, 8.4, 8.6)), mat('tube warm', color=(.9, .9, .9), rough=.4, emissive=(8.6, 7.7, 5.9))

# ---------- printed things ----------
S = Sheet('campus prints'); C = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
S.add('dial', 420, 420, dial)
def label(text):
    def go(d, w, h, im): d.rectangle((0, 0, w, h), fill=(236, 233, 222)); d.rectangle((3, 3, w - 4, h - 4), outline=(120, 116, 104), width=1); d.text((w / 2, h / 2 + 1), text, font=font('sans6', h * .56), fill=(28, 32, 30), anchor='mm')
    return go
CAMPUS = [('Gymnasium', -1.22, -.62, .3, .3, .16), ('Educational building G1', -.55, -.58, .78, .14, .1), ('Educational building G2', -.17, -.46, .15, .5, .1), ('Administration', -.8, -.36, .27, .17, .11), ('Auditorium', -.21, -.22, .26, .17, .15), ('Vocational building J', .36, -.44, .22, .28, .1), ('Vocational education', .37, -.88, .38, .09, .09), ('Shop and offices', .98, -.44, .18, .22, .09), ('Warehouse', .62, -.02, .13, .17, .1), ('Cafeteria', .08, .1, .36, .13, .1), ('Girls’ dorms', -.82, .3, .42, .4, .09, 1), ('Boys’ dorm E', .08, .42, .42, .22, .09, 1), ('Boys’ dorms C and D', .68, .3, .46, .38, .09, 1)]  # after the school's 2019 campus map, as in js/props.js
lw = {c[0]: int(font('sans6', 64 * .56).getlength(c[0])) + 34 for c in CAMPUS}
for c in CAMPUS: S.add(c[0], lw[c[0]], 64, label(c[0]))
def plaque(d, w, h, im):
    im.paste((38, 66, 56), (0, 0, w, h)); d.rectangle((8, 8, w - 9, h - 9), outline=(205, 190, 140), width=2); d.text((w / 2, h * .36), 'The campus today', font=font('besley', h * .30), fill=(240, 232, 205), anchor='mm'); d.text((w / 2, h * .72), 'Model after the school’s 2019 campus map. Positions are approximate', font=font('sans', h * .125), fill=(226, 218, 190), anchor='mm')
S.add('plaque', 960, 200, plaque)
def typed(d, w, h, im):
    im.paste((244, 240, 226), (0, 0, w, h)); f = font('sans', 23); y = 74; d.text((48, y), 'West Columbia', font=font('besley', 44), fill=C('#2f5a4c')); y += 84
    for l in wrap(d, 'In the late 1960s the school opened its doors wider: to veterans, to people in job training and vocational rehabilitation, and to young people whom ordinary schools had lost. Its home is still the ground Gray won for it in 1947.', f, w - 96): d.text((48, y), l, font=f, fill=(40, 38, 36)); y += 36
S.add('typed', 460, 600, typed)
def flyer(head, bg, ink, rows=9, seed=1, big=.115):
    def go(d, w, h, im):   # headings are names on the campus map; the small print is only the look of print
        g = random.Random(seed); im.paste(C(bg), (0, 0, w, h)); y = h * .09
        for l in wrap(d, head, font('besley', h * big), w * .84): d.text((w * .08, y), l, font=font('besley', h * big), fill=C(ink)); y += h * big * 1.15
        y += h * .05; k = tuple((a * 2 + b * 3) // 5 for a, b in zip(C(ink), C(bg)))
        for i in range(rows):
            x = w * .08; end = w * (.92 if i % 4 < 3 else g.uniform(.4, .7))
            while x < end: q = g.uniform(.02, .10) * w; d.rounded_rectangle((x, y, min(x + q, end), y + h * .012), 2, fill=k); x += q + w * .016
            y += h * .048
            if y > h * .93: break
    return go
for i, (k, a, b) in enumerate((('Cafeteria', '#f3efe0', '#1c1a19'), ('Auditorium', '#f2d98a', '#5a2c14'), ('Gymnasium', '#bcd8c8', '#17382d'), ('Vocational education', '#f3c3a8', '#3a1c10'), ('Administration', '#f6f2e6', '#22303a'), ('Shop and offices', '#c9d7e8', '#1d2c44'))): S.add(k + '!', 300, 390, flyer(k, a, b, 9, i))
def numbers(n):
    def go(d, w, h, im): im.paste((196, 194, 186), (0, 0, w, h)); d.rounded_rectangle((3, 3, w - 4, h - 4), 8, outline=(110, 110, 104), width=2); d.text((w / 2, h / 2), str(n), font=font('sans6', h * .66), fill=(22, 24, 24), anchor='mm')
    return go
for i in range(13): S.add(f'n{i}', 90, 44, numbers(101 + i))
S.material(.55)
def who():
    W_, H_ = 2048, 1229; w, h = 2.9, 1.74; s = W_ / w; f = slate(1024, (.10, .23, .18)); im = Image.open(f['d']).convert('RGB').resize((W_, H_ * W_ // W_), Image.LANCZOS); t = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(t); x0 = .16 * s; d.text((x0, .13 * s), 'Who came', font=font('besley', .185 * s), fill=250)
    for i, (a, b) in enumerate((('1920s', 'Mill and farm workers'), ('1930s', 'Men and women together'), ('1947', 'Adults, all year round'), ('Late 1960s', 'Veterans and job trainees'), ('Today', 'Teenagers, 16 to 19'))):
        y = (.50 + i * .232) * s; d.text((x0, y + .125 * s), a, font=font('besley', .118 * s), fill=245, anchor='ls'); d.text((x0 + .95 * s, y + .125 * s), b, font=font('sans', .115 * s), fill=235, anchor='ls'); d.line([(x0, y + .183 * s), (W_ - x0, y + .183 * s)], fill=95, width=3)
    wear = np.clip(1.02 - .16 * np.clip(noise(W_, .7, 5, 30, 1e9, H_), 0, 2) - .05 * noise(W_, 1.4, 6, 2, 40, H_), 0, 1); a = np.asarray(t.filter(ImageFilter.GaussianBlur(.8))) / 255 * wear; b = np.asarray(im) / 255 * .92; ink = np.array([.93, .915, .85]); o = b * (1 - a[..., None]) + ink * a[..., None]; return save('who_d', o)
board = mat('who board', files={'d': who()}, size=1, rough=.62, res=2048)

# ---------- shell ----------
wins = []; z0, z1 = .80, 2.80; DH = 1.218
for u in (-2.85, 2.85): wins.append(glazing('L', u, 2.95, z0, z1, alu, glass, 3, (2.12,))[0])
gate, bar = glazing('L', 0, 1.95, .02, z1, alu, glass, 2, (2.16,)); wins.append(gate)
troff = []
for ix in (-4, 3):
    for iy in (-3, -1, 1, 3):
        k = (ix * 7 + iy * 3) % 5; before = set(bpy.data.objects); troff.append(troffer((ix + .5) * .6096, (iy + .5) * 1.2192, T, enamel, [cool, cool, cool] if k != 1 else [cool, warm, warm], 26 if k != 1 else 20, (.94, 1, .98) if k != 1 else (1, .93, .84), dead=k % 3)); [o.__setitem__('fine', .5) for o in bpy.data.objects if o not in before and o.type == 'MESH']
plate(0, floor, up=True); plate(T, tiles, troff + [(1.2192, 2.4384, 1.8288, 3.6576), (-.6096, -3.6576, 0, -2.4384)]) 
for a, b, c, d, f_ in ((1.2192, 2.4384, 1.8288, 3.6576, 0), (-.6096, -3.6576, 0, -2.4384, 1)): u = [(1, 0), (0, 0), (0, 1), (1, 1)] if f_ else [(0, 1), (1, 1), (1, 0), (0, 0)]; obj('leak', [(a, b, T), (c, b, T), (c, d, T), (a, d, T)], [(3, 2, 1, 0)], leak, uvs=u[::-1])
door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H)
wall('L', brick, 0, None, wins)
for s_, h_ in (('R', ()), ('F', (door,)), ('B', (door,))): wall(s_, green, 0, DH, h_, along=2); wall(s_, cream, DH, None, h_, along=2)
gaps = [('L', a - .0, b + .0) for a, b, *_ in wins[2:]] + [('R', .58, 4.62)]
cove(dark, gaps=gaps); trim([(0, -.022), (.0012, -.022), (.0012, .022), (0, .022)], stripe, DH, gaps=[('L', -L, L)]); trim([(0, 0), (.02, 0), (.022, -.003), (.022, -.02), (.003, -.02), (0, -.02)], enamel, T, doors=False)
steel_frame('F', forest, floor); steel_frame('B', forest, floor)
for a, b, c0, c1 in wins:   # reveals: brick returns, stone sill
    for y in (a, b): box((-H - .15, min(y, y + (.012 if y == b else -.012)), c0), (-H, max(y, y + (.012 if y == b else -.012)), c1), brick, 0, 2, coll='lm', shift=(0, 0))
    box((-H - .15, a, c1), (-H, b, c1 + .012), brick, 0, 1, coll='lm')
    if c0 > .1: box((-H - .15, a - .04, c0 - .06), (-H + .035, b + .04, c0), stone, .006, 1)
# the outside doors: stiles, push bars, pulls, sweep, mat
for s in (-1, 1):
    a, b = sorted((s * .03, s * .93)); m = [bar(a, a + .07, .03, 2.13, .06, .11), bar(b - .07, b, .03, 2.13, .06, .11), bar(a + .07, b - .07, .03, .25, .06, .11), bar(a + .07, b - .07, 2.03, 2.13, .06, .11)]
    bar(a + .03, b - .03, 1.00, 1.035, .010, .035, chrome, .006); [bar(q - .015, q + .015, .985, 1.05, .010, .062, chrome, .004) for q in (a + .04, b - .04)]; bar(a + .10, b - .10, 1.18, 1.20, .062, .064, dark, 0)
box((-H + .05, -.95, 0), (-H + 1.25, .95, .012), mat('door mat', 'dirty_carpet', .9, (.55, .55, .5)), .004, 1, coll='lm')
# steel convector cabinets under the windows
for u in (-2.85, 2.85):
    a, b = u - 1.42, u + 1.42; x = -H + .235; box((-H, a, .10), (x, b, .70), heater, .008, 1); box((-H, a + .01, .0), (x - .03, b - .01, .10), dark, 0, 1)
    for i in range(1, 3): q = a + (b - a) * i / 3; box((x - .0005, q - .0015, .11), (x + .0012, q + .0015, .69), gb, 0)
    box((-H + .05, a + .10, .7002), (x - .05, b - .10, .7008), gb, 0)
    for i in range(58): q = a + .115 + i * (b - a - .23) / 57; r = box((-H + .05, q - .008, .7008), (x - .05, q + .008, .706), heater, 0); r['fine'] = .3
    for i in range(3): c = a + (b - a) * (i + .5) / 3; [box((x - .001, c - .32, .16 + j * .022), (x + .0015, c + .32, .168 + j * .022), gb, 0) for j in range(4)]
solid(-H, -4.35, -H + .26, -1.4); solid(-H, 1.4, -H + .26, 4.35)

# ---------- lockers ----------
n, w = 13, .305; y0 = .62; D = .38; X = H - D
box((X + .03, y0, 0), (H, y0 + n * w, .10), dark, 0, 1); ao = y0 + 8 * w; [box((X + .012, a, c), (H, b, d), lockin, 0, 2) for a, b, c, d in ((y0, ao + .006, .10, 1.93), (ao + w - .006, y0 + n * w, .10, 1.93), (ao, ao + w, .10, .116), (ao, ao + w, 1.90, 1.93))]; box((H - .008, ao, .10), (H, ao + w, 1.93), lockin, 0, 2); sl = [(X, y0, 1.93), (X, y0 + n * w, 1.93), (H, y0 + n * w, 2.10), (H, y0, 2.10)]; boxuv(obj('slope', sl + [(X, y0 + n * w, 1.90), (X, y0, 1.90), (H, y0 + n * w, 1.90), (H, y0, 1.90)], [(3, 2, 1, 0), (0, 1, 4, 5), (1, 2, 6, 4), (3, 0, 5, 7)], locker, coll='vx')); box((X + .002, y0 - .012, .0), (H, y0, 1.93), locker, .002, 2); box((X + .002, y0 + n * w, .0), (H, y0 + n * w + .012, 1.93), locker, .002, 2); solid(X - .02, y0, H, y0 + n * w)
def locker_door(k, left=False):   # left: hung on the other side, handle at the left
    a, b = .006, w - .006; e = w - .06 if not left else .06; p = [box((-.016, a, .112), (0, b, 1.915), locker, .004, 2)]
    for q in (1.60, .26):
        for j in range(5): z = q + j * .035; p += [box((-.0215, .07, z), (-.0155, w - .07, z + .011), locker, 0), box((-.0168, .07, z - .009), (-.0162, w - .07, z), gb, 0)]
    p += [box((-.018, e - .025, .98), (-.0158, e + .025, 1.16), steel, .001), box((-.0186, e - .018, .99), (-.018, e + .018, 1.15), gb, 0), box((-.034, e - .008, 1.03), (-.018, e + .008, 1.11), steel, .004), lathe([(0, 0), (.021, 0), (.022, .012), (.016, .018), (.010, .020), (0, .020)], gb if k % 3 else steel, (0, 0, 0), 14)]
    p[-1].matrix_basis = Matrix.Translation((-.0158, e, .93)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
    p.append(printed(S, f'n{k}', (-.0172, w / 2, 1.83), (-1, 0, 0), .062, .030)); return p
for i in range(n):
    a = y0 + i * w; q = locker_door(i, i == 8)
    if i == 8:
        for o in q: o.matrix_basis = Matrix.Translation((X, a + w, 0)) @ Matrix.Rotation(math.radians(-74), 4, 'Z') @ Matrix.Translation((0, -w, 0)) @ o.matrix_basis
    else: move(q, (X + (.0008 * ((i * 5) % 3)), a, 0))
# inside the open one
a = ao; box((X + .02, a + .006, 1.55), (H - .008, a + w - .006, 1.562), locker, 0)
LOCK = [(.175, .235, .034), (.17, .225, .028), (.165, .235, .022)]

# ---------- water cooler ----------
cy, cx = -.42, H; body = heater
box((cx - .30, cy - .205, .36), (cx, cy + .205, .86), body, .012, 2)
for j in range(9): box((cx - .3012, cy - .15, .42 + j * .024), (cx - .2995, cy + .15, .431 + j * .024), gb, 0)
v, f = [], []; N, M = 22, 18
for j in range(M + 1):
    for i in range(N + 1):
        u, t = i / N * 2 - 1, j / M * 2 - 1; e = max(abs(u) ** 5, abs(t) ** 5, 0); bowl = max(0, 1 - (abs(u * .98) ** 2.6 + abs(t * 1.02) ** 2.6)) ** .55; x = cx - .185 + t * .185; y = cy + u * .225; v.append((x, y, .925 - .055 * bowl - .012 * e ** 3))
for j in range(M):
    for i in range(N): q = j * (N + 1) + i; f.append((q, q + N + 1, q + N + 2, q + 1))
bas = obj('basin', v, f, steel, True, coll='vx'); boxuv(bas)
if bas.data.polygons[0].normal.z < 0: bas.data.flip_normals()
box((cx - .371, cy - .226, .855), (cx, cy + .226, .914), steel, .010, 1); lathe([(0, 0), (.024, 0), (.024, .006), (.012, .012), (.011, .05), (.016, .056), (.016, .066), (.009, .078), (0, .08)], chrome, (cx - .09, cy - .12, .905), 20); tube([(cx - .09, cy - .12, .975), (cx - .105, cy - .11, .992), (cx - .125, cy - .095, .985)], .007, chrome, 10); lathe([(0, 0), (.020, 0), (.020, .012), (.013, .02), (0, .021)], chrome, (cx - .325, cy + .15, .921), 20); lathe([(0, .0), (.02, .0), (.022, .003), (.02, .004), (0, .002)], gb, (cx - .19, cy + .01, .872), 16)
for r_ in (-.12, .12): tube([(cx - .05, cy + r_, .36), (cx - .05, cy + r_, .26), (cx - .008, cy + r_, .24)], .011, chrome, 8)
solid(cx - .40, cy - .26, cx, cy + .26)

# ---------- pictures, boards, notices ----------
blackwood = mat('black frame', 'lacquered_cherry_wood', 1.2, (1.6, 1.5, 1.45), .7, grain='u', nscale=.4); mount = mat('mount board', color=(.78, .75, .67), rough=.95); SLIM = [(0, 0), (0, .02), (.004, .026), (.018, .026), (.022, .022), (.022, 0)]
framed('building', 'campusNow', 'R', -2.55, 1.66, blackwood, mount, w=1.32, border=.10, profile=SLIM)
def rimmed(side, u0, u1, a, b, m, prof, back, uv=False, coll='lm', off=0):
    moulding(side, u0, u1, a, b, prof, m, off=off, outside=True); p = [V(q) + V(INTO[side]) * .012 for q in rect(side, u0, u1, a, b, off)]; o = obj('board', p, [(0, 1, 2, 3)], back, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)] if uv else None, coll=coll)
    if o.data.polygons[0].normal.dot(V(INTO[side])) < 0: o.data.flip_normals()
    if not uv: boxuv(o)
    return o
ALU = [(0, 0), (0, .022), (.003, .026), (.026, .026), (.03, .022), (.03, 0)]
rimmed('B', -4.12, -1.22, .98, 2.72, alu, ALU, board, True); box((-4.0, L - .085, .945), (-1.34, L - .012, .957), alu, .003, 0); box((-4.0, L - .087, .945), (-1.34, L - .081, .972), alu, .002, 0)
anchor('who', (-2.67, L - .013, 1.85), (0, -1, 0), 2.9, 1.74, view=(-2.55, L - 3.0, 1.66), to=(-2.67, L, 1.82), hit=(2.95, 1.8, .2))
for i, x in enumerate((-3.6, -2.2, -1.75)): o = tube([(x, L - .055, .966), (x + .035, L - .052, .966), (x + .07, L - .050, .966)], .0055, enamel, 8)
move([box((-.065, -.025, 0), (.065, .025, .022), forest, .003), box((-.065, -.025, .022), (.065, .025, .036), oak, .003)], (-2.9, L - .05, .957), .1)
rimmed('B', 1.35, 3.95, 1.12, 2.36, oak, [(0, 0), (0, .02), (.006, .026), (.038, .024), (.045, .016), (.045, 0)], corkm)
def pin(c): lathe([(0, 0), (.0055, 0), (.0055, .004), (.003, .006), (.004, .010), (0, .011)], pins[R.randrange(3)], (0, 0, 0), 8).matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'X')
pins = [mat('extinguisher red', color=(.48, .025, .02), rough=.22), stripe, vinylseat]
for key, x, z, ww, hh, t in (('typed', 2.62, 1.76, .46, .60, .008), ('Cafeteria!', 1.62, 1.98, .24, .312, -.03), ('Auditorium!', 1.98, 1.90, .25, .325, .02), ('Gymnasium!', 1.72, 1.50, .24, .312, .045), ('Vocational education!', 2.10, 1.44, .24, .312, -.02), ('Administration!', 3.16, 1.96, .24, .312, .015), ('Shop and offices!', 3.52, 1.86, .24, .312, -.04), ('Cafeteria!', 3.30, 1.47, .22, .286, .03), ('Gymnasium!', 3.70, 1.42, .20, .26, -.02)):
    p = printed(S, key, (x, L - .014, z), (0, -1, 0), ww, hh, t, .004, .03, 5); p['fine'] = .2; pin((x, L - .015, z + hh / 2 - .018))
clock((0, L - .002, 2.76), (0, -1, 0), alu, S, 'dial', .165, 9, 24, gb)
# raised aluminium letters above the lockers
def letters(text, side, u, z, size, material, depth=.018, off=.012):
    c = bpy.data.curves.new('letters', 'FONT'); c.font = bpy.data.fonts.load(f'{ROOT}/assets/fonts/{FONTS["besley"]}.woff2', check_existing=True); c.body = text; c.size = size; c.extrude = depth / 2; c.resolution_u = 2; c.align_x = 'CENTER'; c.space_character = 1.03
    o = bpy.data.objects.new('letters', c); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new('letters', me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(material); [me.uv_layers.remove(q) for q in list(me.uv_layers)]; me.transform(Matrix.Translation((0, 0, depth / 2)))
    n_ = V(INTO[side]); r = V((0, 0, 1)).cross(n_); B_ = Matrix((r, V((0, 0, 1)), n_)).transposed().to_4x4(); base = {'L': (-H, u, z), 'R': (H, u, z), 'B': (u, L, z), 'F': (u, -L, z)}[side]; o.matrix_basis = Matrix.Translation(V(base) + n_ * off) @ B_; o['bake'] = 'vx'; o['fine'] = 1; boxuv(o); return o
letters('West Columbia', 'R', y0 + n * w / 2, 2.44, .52, alu)
# fire alarm, extinguisher, switch, conduit
scan('fire_alarm', (0, 0, 0), 0, 1, 900, tint=(.62, .05, .035))
al = [o for o in bpy.data.objects if o.name.startswith('fire_alarm')]; bpy.context.view_layer.update(); pts = [o.matrix_basis @ v.co for o in al for v in o.data.vertices]; thick = max(p.y for p in pts) - min(p.y for p in pts); [setattr(o, 'matrix_basis', Matrix.Translation((.98, L - thick / 2, 1.30)) @ o.matrix_basis) for o in al]
tube([(.98, L - .012, 1.46), (.98, L - .012, 2.3), (.98, L - .012, T)], .009, enamel, 8)
box((.93, L - .006, 1.02), (1.0, L, 1.135), steel, .002, 2); box((.960, L - .016, 1.065), (.970, L - .004, 1.09), enamel, .002)
def extinguisher(x, y):
    red = mat('extinguisher red', color=(.48, .025, .02), rough=.22); lathe([(0, 0), (.068, 0), (.076, .008), (.078, .03), (.078, .36), (.072, .40), (.05, .435), (.026, .45), (.026, .47), (0, .47)], red, (x, y, .95), 28); lathe([(0, .47), (.02, .47), (.02, .50), (.012, .505), (.012, .53), (0, .53)], chrome, (x, y, .95), 16); box((x - .012, y - .06, 1.485), (x + .012, y + .05, 1.495), gb, .002); box((x - .010, y - .07, 1.515), (x + .010, y + .05, 1.524), gb, .002); tube([(x, y - .02, 1.475), (x - .07, y - .05, 1.46), (x - .10, y - .02, 1.30), (x - .09, y, 1.10)], .009, dark, 8); lathe([(.0782, .15), (.0786, .15), (.0786, .30), (.0782, .30)], enamel, (x, y, .95), 28)
extinguisher(H - .092, .28); box((H - .012, .24, 1.02), (H, .32, 1.42), steel, .002)
# ---------- bench, bin, plant ----------
by = -2.55
for s in (-.62, .62):
    tube([(H - .52, by + s, 0), (H - .51, by + s, .36), (H - .49, by + s, .40)], .013, chrome, 8); tube([(H - .13, by + s, 0), (H - .14, by + s, .36), (H - .16, by + s, .40)], .013, chrome, 8); box((H - .53, by + s - .012, .385), (H - .12, by + s + .012, .40), chrome, .003)
box((H - .56, by - .82, .40), (H - .09, by + .82, .415), oak, .003, 1)
for i in range(3): a = by - .81 + i * .54; c = box((H - .555, a + .004, .415), (H - .095, a + .536, .482), vinylseat, .024, 1, shift=(i * .3, 0)); c['fine'] = .07
solid(H - .58, by - .84, H, by + .84)
bag = mat('canvas bag', 'denim_fabric', .5, (1.0, .95, .62), 1); strap = mat('leather strap', 'brown_leather', .3, (.9, .7, .55), .8); page = mount
backpack(bag, strap, chrome, (H - .30, by + .42, .482), math.radians(-90), -9, 4, .92)
for i, (w_, d_, h_, t_, c_) in enumerate(((.17, .24, .034, .10, forest), (.16, .23, .026, -.10, vinylseat), (.15, .21, .030, .22, strap))): z = .482 + (0, .034, .060)[i]; move([box((-w_ / 2, -d_ / 2, .002), (w_ / 2 - .003, d_ / 2, h_ - .002), page, .001), box((-w_ / 2, -d_ / 2 - .003, 0), (w_ / 2, d_ / 2 + .003, .0025), c_, .001), box((-w_ / 2, -d_ / 2 - .003, h_ - .0025), (w_ / 2, d_ / 2 + .003, h_), c_, .001), box((-w_ / 2 - .002, -d_ / 2 - .003, 0), (-w_ / 2, d_ / 2 + .003, h_), c_, .001)], (H - .33, by - .38, z), t_)
lathe([(0, 0), (.15, 0), (.155, .01), (.16, .60), (.168, .615), (.168, .63), (.158, .64), (.150, .63), (.146, .60), (.13, .06), (0, .05)], steel, (1.12, L - .24, 0), 36); solid(.94, L - .42, 1.30, L)
scan('potted_plant_02', (-H + .62, 4.48, 0), 1.2, 1.05, 7000, block=True)
# two easy chairs for people who wait
for x, t, c_ in ((1.98, 6, '#8a6a22'), (3.42, -9, '#8a6a22')):
    for o in scan('modern_arm_chair_01', (x, L - .60, 0), math.radians(t), 1, 2500, block=True, tint=tuple(q * 1.5 for q in hexc(c_)), tag=c_[1:4]):
        for i, m in enumerate(o.data.materials):
            if 'legs' in m.name: o.data.materials[i] = oak
box((2.42, L - .80, .40), (2.98, L - .28, .425), oak, .005, 0)
for x in (2.47, 2.93):
    for y in (L - .75, L - .33): lathe([(0, 0), (.009, 0), (.015, .40), (0, .40)], oak, (x, y, 0), 12)
solid(2.42, L - .80, 2.98, L - .28); printed(S, 'Gymnasium!', (2.62, L - .52, .4262), (0, 0, 1), .21, .273, .3); printed(S, 'Administration!', (2.76, L - .56, .4270), (0, 0, 1), .21, .273, -.2)
# what someone left in the open locker
backpack(bag, strap, chrome, (X + .20, ao + .155, .118), math.radians(-90), -4, 6, .80)
for i, (w_, d_, h_) in enumerate(LOCK): c_ = (strap, vinylseat, forest)[i]; z = 1.562 + (0, .034, .062)[i]; move([box((-w_ / 2, -d_ / 2, .002), (w_ / 2, d_ / 2 - .003, h_ - .002), page, 0), box((-w_ / 2 - .002, -d_ / 2, 0), (w_ / 2 + .002, d_ / 2, .0025), c_, 0), box((-w_ / 2 - .002, -d_ / 2, h_ - .0025), (w_ / 2 + .002, d_ / 2, h_), c_, 0)], (X + .16, ao + .15, z), (.05, -.08, .12)[i])
tube([(H - .06, ao + .15, 1.46), (H - .09, ao + .15, 1.455), (H - .10, ao + .15, 1.49)], .004, steel, 6)
# entry wall: a varnished office door with wired glass
def side_door(x, m):
    y = -L; box((x - .50, y, 0), (x - .45, y + .03, 2.17), forest, .002, 2); box((x + .45, y, 0), (x + .50, y + .03, 2.17), forest, .002, 2); box((x - .45, y, 2.12), (x + .45, y + .03, 2.17), forest, .002, 0)
    for a, b, c, d in ((-.445, .445, .01, 1.12), (-.445, -.24, 1.12, 1.86), (.24, .445, 1.12, 1.86), (-.445, .445, 1.86, 2.115)): box((x + a, y, c), (x + b, y + .012, d), m, .0, 2, shift=(.2, .3))
    box((x - .24, y - .001, 1.12), (x + .24, y + .003, 1.86), gb, 0); moulding('F', x - .24, x + .24, 1.12, 1.86, [(0, 0), (0, .016), (.012, .020), (.018, .012), (.018, 0)], m, outside=True); lathe([(0, 0), (.030, 0), (.030, .006), (.012, .012), (.011, .035), (.022, .042), (.027, .055), (.022, .068), (0, .072)], chrome, (0, 0, 0), 24).matrix_basis = Matrix.Translation((x + .385, y + .012, 1.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); box((x - .445, y + .012, .02), (x + .445, y + .0135, .24), steel, 0)
side_door(2.7, oak)
rimmed('F', -3.5, -1.6, 1.10, 2.20, oak, [(0, 0), (0, .02), (.006, .026), (.038, .024), (.045, .016), (.045, 0)], corkm)
for key, x, z, ww, hh, t in (('Administration!', -3.1, 1.75, .26, .338, .02), ('Auditorium!', -2.6, 1.70, .26, .338, -.03), ('Shop and offices!', -2.1, 1.62, .24, .312, .03), ('Cafeteria!', -2.84, 1.36, .22, .286, .05), ('Vocational education!', -1.80, 1.86, .23, .30, -.02), ('Gymnasium!', -3.32, 1.40, .20, .26, -.04)): p = printed(S, key, (x, -L + .014, z), (0, 1, 0), ww, hh, t, .004, .03, 5); p['fine'] = .2

# ---------- the campus model ----------
tx, ty = -2.18, .42; LX, LY = 2.14, 3.50; TH = .80   # long side runs along the room; the front of the map faces the path
def P(mx, mz, z=0): return (tx + mz + .02, ty + mx + .20, TH + .034 + z)
def mb(cx, cz, w_, d_, a, b, m, bv=0, along=None): x, y, _ = P(cx, cz); return box((x - d_ / 2, y - w_ / 2, TH + .034 + a), (x + d_ / 2, y + w_ / 2, TH + .034 + b), m, bv, along)
x0, x1, y0_, y1_ = tx - LX / 2, tx + LX / 2, ty - LY / 2, ty + LY / 2; bass = mat('basswood', 'cherry_veneer', .8, (.98, .92, .80), .85, nscale=.4); lawn = mat('model lawn', files=flock(), size=.30, color=(1.28, 1.27, 1.12), res=512); foam = mat('model foliage', maps=drawn('model-lawn'), size=.05, color=(1.0, 1.35, .72), nscale=1.8); foam2 = mat('model pine foliage', maps=drawn('model-lawn'), size=.04, color=(.55, .85, .52), nscale=1.8)
box((x0 - .035, y0_ - .035, TH - .02), (x1 + .035, y1_ + .035, TH), oak, .004, 1, coll='lm')
for a, b, c, d in ((x0 - .035, y0_ - .035, x0 - .012, y1_ + .035), (x1 + .012, y0_ - .035, x1 + .035, y1_ + .035), (x0 - .012, y0_ - .035, x1 + .012, y0_ - .012), (x0 - .012, y1_ + .012, x1 + .012, y1_ + .035)): box((a, b, TH), (c, d, TH + .022), oak, .003, 1 if d - b > 1 else 0)
for a, b, c, d in ((x0 + .07, y0_ + .07, x1 - .07, y0_ + .095), (x0 + .07, y1_ - .095, x1 - .07, y1_ - .07), (x0 + .07, y0_ + .07, x0 + .095, y1_ - .07), (x1 - .095, y0_ + .07, x1 - .07, y1_ - .07)): box((a, b, TH - .13), (c, d, TH - .02), oak, .003, 1 if d - b > 1 else 0)
for sx in (-1, 1):
    for sy in (-1, 0, 1): lathe([(0, 0), (.014, 0), (.016, .004), (.028, TH - .13), (.028, TH - .02), (0, TH - .02)], oak, (tx + sx * (LX / 2 - .115), ty + sy * (LY / 2 - .115), 0), 18); lathe([(0, 0), (.0165, 0), (.0195, .055), (.0185, .056), (0, .056)], alu, (tx + sx * (LX / 2 - .115), ty + sy * (LY / 2 - .115), 0), 18)
for i in range(3): e = .006 * (2 - i); box((x0 + .014 - e * .0 + (2 - i) * .000, y0_ + .014, TH + .0005 + i * .0105), (x1 - .014 - i * .003, y1_ - .014, TH + .0100 + i * .0105), bass, .0, 1, shift=(i * .31, .1), coll='vx')
top = obj('model ground', [(x0 + .016, y0_ + .016, TH + .034), (x1 - .024, y0_ + .016, TH + .034), (x1 - .024, y1_ - .016, TH + .034), (x0 + .016, y1_ - .016, TH + .034)], [(0, 1, 2, 3)], lawn); boxuv(top)
solid(x0 - .04, y0_ - .04, x1 + .04, y1_ + .04)
road = mat('model road', color=(.115, .115, .11), rough=.85); lot = mat('model lot', color=(.20, .195, .185), rough=.9); walk = mat('model walk', color=(.52, .49, .43), rough=.9); white = enamel; card = mat('model walls', 'brick_wall_13', .42, (2.9, 2.75, 2.45), 1, nscale=.6); roofm = mat('model roof', color=(.045, .215, .140), rough=.36, metal=.15); mglass = mat('model window', color=(.03, .04, .045), rough=.15); soil = mat('model soil', color=(.13, .075, .045), rough=1); wire = soil
layer = [0]
def strip(cx, cz, w_, d_, m=road, z=.0012):   # each strip lies a hair above the one before, paint above them all
    layer[0] += 1; z = .0030 + layer[0] % 3 * .00008 if m is white else z + layer[0] % 9 * .00012; a, b = P(cx - w_ / 2, cz - d_ / 2, z), P(cx + w_ / 2, cz + d_ / 2, z); o = obj('strip', [a, (b[0], a[1], a[2]), b, (a[0], b[1], a[2])], [(0, 1, 2, 3)], m, coll='vx'); boxuv(o); o['fine'] = .16; return o
for q in ((-1.12, -.02, .05, 1.96), (0, .82, 2.29, .05), (1.17, -.02, .05, 1.96), (.025, -1.0, 2.34, .045)): strip(*q)
strip(-1.45, .82, .70, .05); strip(1.36, .82, .34, .05)
for q in ((-.72, -.08, .44, .30), (.30, -.10, .36, .20), (.85, -.42, .085, .40), (-.98, .82, .0, .0)):
    if q[2]: strip(*q, lot, .0014)
strip(-.985, -.08, .22, .036, lot, .0015); strip(1.03, -.29, .24, .036, lot, .0015)
for a, b, c, d in ((-1.09, .82, 1.14, 0), (-1.78, .82, -1.15, 0), (-.06, -1.0, 0, 0)):
    k = int((c - a) / .05) if c > a else 0
    for i in range(k): strip(a + .025 + i * .05, b, .022, .0016, white, .0016)
for i in range(38): strip(-1.12, -.96 + i * .047, .0016, .022, white, .0016) if abs(-.96 + i * .047 - .82) > .04 else None; strip(1.17, -.96 + i * .047, .0016, .022, white, .0016) if abs(-.96 + i * .047 - .82) > .04 else None
for cx, cz, nn, half in ((-.72, -.08, 15, .44), (.30, -.10, 12, .36)):
    for r_ in (-1, 1):
        for i in range(nn): strip(cx - half / 2 + .02 + i * (half - .04) / (nn - 1), cz + r_ * (.105 if nn == 15 else .07), .0012, .036, white, .0017)
# walks between the buildings
for q in ((-.80, -.255, .02, .05), (-.55, -.482, .8, .016), (-.36, -.30, .016, .38), (-.10, -.10, .55, .016), (.08, .19, .016, .05), (.08, .235, 1.25, .016), (-.50, .30, .016, .14), (.44, -.27, .016, .10), (.68, .11, .016, .24), (.62, -.60, .5, .014), (-1.05, -.45, .12, .016), (-.82, .62, .016, .36), (.08, .66, .016, .28), (.68, .65, .016, .30)): strip(*q, walk, .0011)
# airfield edge at the near end
rw = strip(-1.70, -.18, .20, 1.72, lot, .0013)
for i in range(11): strip(-1.70, -.92 + i * .15, .006, .075, white, .0017)
for i in range(6): strip(-1.70 + (i - 2.5) * .028, -.99, .014, .05, white, .0017); strip(-1.70 + (i - 2.5) * .028, .63, .014, .05, white, .0017)
strip(-1.535, -.62, .14, .05, lot, .0013)
for i in range(27): x, y, z = P(-1.475, -1.0 + i * .066); tube([(x, y, z), (x, y, z + .011), (x, y, z + .022)], .0009, wire, 4)
for k in (.010, .020): x, y, z = P(-1.475, -1.0, k); x2 = P(-1.475, .716)[0]; o = box((x, y - .0004, z), (x2, y + .0004, z + .0007), wire, 0); o['fine'] = 2
windows_v, windows_f = [], []
def pane(cx, cz, w_, a, b, nx, nz):   # a printed window on a model wall; (nx, nz) is the way it faces
    x, y, _ = P(cx, cz); t = V((0, 1, 0)) if nx == 0 else V((1, 0, 0)); n_ = V((nz, nx, 0)); c = V((x, y, 0)) + n_ * .0006; i = len(windows_v); q = [c - t * w_ / 2 + V((0, 0, TH + .034 + a)), c + t * w_ / 2 + V((0, 0, TH + .034 + a)), c + t * w_ / 2 + V((0, 0, TH + .034 + b)), c - t * w_ / 2 + V((0, 0, TH + .034 + b))]
    if (q[1] - q[0]).cross(q[3] - q[0]).dot(n_) < 0: q.reverse()
    windows_v.extend(q); windows_f.append((i, i + 1, i + 2, i + 3))
def ribs(p0, p1, q0, q1, step=.017):
    """Standing seams on the roof plane eave p0-p1, top q0-q1."""
    p0, p1, q0, q1 = map(V, (p0, p1, q0, q1)); ln = (p1 - p0).length; n_ = (p1 - p0).cross(q0 - p0).normalized(); n_ = n_ if n_.z > 0 else -n_; e = (p1 - p0).normalized(); k = max(2, int(ln / step)); t0, t1 = (q0 - p0).dot(e) / ln, (q1 - p0).dot(e) / ln; rise = (q0 - p0) - e * (q0 - p0).dot(e); v, f = [], []
    for i in range(k + 1):
        t = i / k; s = 1 if t0 - 1e-6 <= t <= t1 + 1e-6 else (t / t0 if t < t0 else (1 - t) / (1 - t1)); a = p0 + (p1 - p0) * t; b = a + rise * max(s, .02); j = len(v); v += [a - e * .0008, a + n_ * .0022, a + e * .0008, b - e * .0008, b + n_ * .0022, b + e * .0008]; f += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4)]
    o = obj('seams', v, f, roofm, coll='vx'); boxuv(o); o['fine'] = .4
def house(cx, cz, w_, d_, h, over=.014, pitch=.34, caps=()):
    mb(cx, cz, w_, d_, 0, h, card, 0, 1); z = h; a, b = w_ / 2 + over, d_ / 2 + over; s = min(a, b) * (.92 if min(w_, d_) < .2 else .72); t = s * pitch; g_ = lambda x, y, z_: P(cx + x, cz + y, z_)
    E = [g_(-a, -b, z), g_(a, -b, z), g_(a, b, z), g_(-a, b, z)]; rx, rz = max(.0, a - s), max(.0, b - s); Q = [g_(-rx, -rz, z + t), g_(rx, -rz, z + t), g_(rx, rz, z + t), g_(-rx, rz, z + t)]
    o = obj('model roof', E + Q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], roofm, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if o.data.polygons[4].normal.z < 0: o.data.flip_normals()
    boxuv(o); [ribs(E[i], E[(i + 1) % 4], Q[i], Q[(i + 1) % 4]) for i in range(4)]; mb(cx, cz, 2 * a, 2 * b, h - .006, h - .0002, roofm, 0)
    for ux, uz in caps:   # square lantern with sloping sides
        c0, c1 = .032, .024; za, zb = z + t * .55, z + t + .034; v = [g_(ux + sx * c, uz + sy * c, q) for c, q in ((c0, za), (c1, zb)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k = obj('lantern', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], roofm, coll='vx'); bm = bmesh.new(); bm.from_mesh(k.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(k.data); bm.free(); boxuv(k); k.data.flip_normals() if k.data.polygons[4].normal.z < 0 else None
    for ln, fx, fz, nx, nz in ((w_, 1, 0, 0, 1), (w_, 1, 0, 0, -1), (d_, 0, 1, 1, 0), (d_, 0, 1, -1, 0)):
        k = max(1, int(ln / .034)); door_ = k // 2
        for i in range(k):
            u = (i + .5) / k * ln - ln / 2; off = (d_ if nz else w_) / 2; px, pz = (cx + u, cz + nz * off) if nz else (cx + nx * off, cz + u)
            if i == door_ and nz == 1: pane(px, pz, .012, .001, h * .62, nx, nz)
            else: pane(px, pz, .015, h * .36, h * .74, nx, nz)
K = .56   # wall heights are nearer to scale than in the first sketch of the model
for name, cx, cz, w_, d_, h, *wing in CAMPUS:
    h *= K if name != 'Gymnasium' else .72
    if wing: house(cx - w_ * .2, cz - d_ * .28, w_ * .6, .085, h); house(cx + w_ * .10, cz + .0, .085, d_ * .98, h * 1.001); house(cx - w_ * .14, cz + d_ * .3, w_ * .56, .085, h * .999)
    else: house(cx, cz, w_, d_, h, caps=((0, 0),) if name in ('Administration', 'Auditorium') else ((-.05, 0), (.05, 0)) if name == 'Cafeteria' else ())
    lx = lw[name] / 64 * .029; x, y, z = P(cx, cz + d_ / 2 + .035); q = printed(S, name, (x + .002, y, z + .015), V((1, 0, .75)), lx, .029); bd = box((-.0009, -lx / 2, -.0145), (-.0001, lx / 2, .0145), white, 0); bd.matrix_basis = Matrix.Translation((x + .002, y, z + .015)) @ Matrix.Rotation(-math.atan2(.75, 1), 4, 'Y')
for i in range(8): x, y, z = P(-.93 + i * .037, -.262); box((x - .002, y - .002, z), (x + .002, y + .002, z + .05), white, 0)
mb(-.80, -.268, .285, .022, .050, .053, roofm, 0)
wo = obj('model windows', windows_v, windows_f, mglass, coll='vx'); boxuv(wo)
# garden rows, a ropes course among the pines, little cars
mb(-.42, .62, .20, .13, 0, .0025, soil, .001)
for i in range(6): mb(-.42, .575 + i * .018, .18, .007, .002, .007, foam, .001)
rp = [P(.38 + a, .68 + b) for a, b in ((0, 0), (.09, .01), (.17, -.015), (.24, .03), (.12, .07))]
for x, y, z in rp: tube([(x, y, z), (x, y, z + .03), (x, y, z + .062)], .0016, wire, 5)
for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 4)):
    for k in (.050, .034): p, q = V(rp[a]) + V((0, 0, k)), V(rp[b]) + V((0, 0, k)); tube([p, (p + q) / 2 - V((0, 0, .004)), q], .0005, white, 4)
paints = [white, pins[0], mglass, vinylseat]
g = random.Random(4)
for i in range(17):
    if i < 10: cx, cz, tn = -.72 + (g.randrange(14) - 6.5) * .0286, -.08 + g.choice((-1, 1)) * .105, 1
    elif i < 14: cx, cz, tn = .30 + (g.randrange(11) - 5) * .0291, -.10 + g.choice((-1, 1)) * .07, 1
    else: cx, cz, tn = ((-.3, .809, 0), (.75, .831, 0), (1.159, .3, 1))[i - 14]
    a, b = (.011, .026) if tn else (.026, .011); m = paints[g.randrange(4)]; mb(cx, cz, a, b, .0034, .0084, m, .0014); mb(cx, cz, a * (.82 if tn else .5), b * (.5 if tn else .82), .0081, .0121, mglass, .0014)
def flakes(blobs_, seed, per, size):
    """Clump foliage: a dark core and a skin of small torn flakes, the way modelmakers glue it."""
    q = random.Random(seed); v, f, n_ = [], [], []
    for (x, y, z, r, fl) in blobs_:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); k = len(v); v += [(x + p.co.x * r * .58 * q.uniform(.6, 1.15), y + p.co.y * r * .58 * q.uniform(.6, 1.15), z + p.co.z * r * fl * .58 * q.uniform(.7, 1.1)) for p in bm.verts]; f += [[c.index + k for c in g_.verts] for g_ in bm.faces]; bm.free()
        for _ in range(per):
            d = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.12, 1))).normalized(); c = V((x, y, z)) + V((d.x, d.y, d.z * fl)) * r * q.uniform(.55, 1.04); e = d.cross(V((q.random(), q.random(), q.random() + .1))).normalized(); t = d.cross(e); s_ = size * q.uniform(.7, 1.4); tip = d * s_ * .5; k = len(v); v += [c - e * s_ - tip * .4, c + e * s_ * q.uniform(.5, 1) - tip * .4, c + t * s_ + tip]; f.append([k, k + 1, k + 2])
    return v, f
KINDS = []
for i in range(3):
    q = random.Random(20 + i); h = (.150, .135, .165)[i]; bl = [(q.gauss(0, .009) + .012 * math.cos(j * 2.4 + i) * (1 - j / 9), q.gauss(0, .004) + .012 * math.sin(j * 2.4 + i) * (1 - j / 9), h * (.55 + .052 * j), .0165 * (1 - .055 * j) * q.uniform(.85, 1.15), .55) for j in range(8)]; KINDS.append((foam2, *flakes(bl, 30 + i, 10, .0053), .0021, h * .93))
for i in range(2):
    q = random.Random(40 + i); h = (.060, .052)[i]; bl = [(.017 * math.cos(j * 1.26 + i), .017 * math.sin(j * 1.26 + i), h * q.uniform(.80, 1.05), .0185 * q.uniform(.85, 1.15), .85) for j in range(5)] + [(0, 0, h * 1.30, .021, .85)]; KINDS.append((foam, *flakes(bl, 50 + i, 24, .0058), .0026, h))
shrub = flakes([(0, 0, .006, .009, .8)], 60, 10, .0035)
blobs = {id(foam): ([], [], foam), id(foam2): ([], [], foam2)}; trunks = ([], [])
def put(m, vf, x, y, z, s=1.0, turn=0.0):
    v, f, _ = blobs[id(m)]; k = len(v); c_, s_ = math.cos(turn), math.sin(turn); v.extend([(x + (a[0] * c_ - a[1] * s_) * s, y + (a[0] * s_ + a[1] * c_) * s, z + a[2] * s) for a in vf[0]]); f.extend([[a + k for a in q] for q in vf[1]])
def trunk(x, y, z, r, h):
    v, f = trunks; k = len(v); v.extend([(x + r * s * math.cos(a), y + r * s * math.sin(a), z + q) for q, s in ((0, 1.25), (h, .45)) for a in (0, 1.57, 3.14, 4.71)]); f.extend([(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)])
free = lambda x, z: all(abs(x - a) > w_ / 2 + .055 or abs(z - b) > d_ / 2 + .05 for _, a, b, w_, d_, *_r in CAMPUS) and abs(x + 1.12) > .055 and abs(z - .82) > .05 and abs(x - 1.17) > .055 and abs(z + 1) > .045 and not (-.97 < x < -.47 and abs(z + .08) < .18) and not (.09 < x < .51 and abs(z + .10) < .13) and not (.78 < x < .92 and abs(z + .42) < .23) and not (-1.86 < x < -1.44 and z < .74) and not (abs(x + .42) < .13 and abs(z - .62) < .09)
seen = []; tries = 0
while len(seen) < 126 and tries < 6000:
    tries += 1; mx, mz = g.uniform(-1.90, 1.50), g.uniform(-1.02, 1.0)
    if not free(mx, mz) or any((mx - a) ** 2 + (mz - b) ** 2 < .055 ** 2 for a, b in seen): continue
    wood = math.sin(mx * 3.1 + 1) + math.cos(mz * 4.3 + mx * 2)
    if wood < -.35 and g.random() < .75: continue
    if any(a - w_ / 2 - .05 < mx < a + w_ / 2 + .05 and b + d_ / 2 < mz < b + d_ / 2 + .10 for _, a, b, w_, d_, *_r in CAMPUS): continue
    seen.append((mx, mz)); x, y, z = P(mx, mz); s = g.uniform(.8, 1.2); m, v, f, tr, th = KINDS[g.randrange(3) if g.random() < .66 else 3 + g.randrange(2)]; put(m, (v, f), x, y, z, s, g.random() * 6.28); trunk(x, y, z, tr * s, th * s)
for name, cx, cz, w_, d_, *_r in CAMPUS[:11]:   # clipped shrubs along the fronts
    for i in range(int(w_ / .042)):
        u = cx - w_ / 2 + .02 + i * .042
        if abs(u - cx) > .03 and not _r[1:]: put(foam, shrub, *P(u, cz + d_ / 2 + .016), .8, i)
for v, f, m in blobs.values(): o = obj('model trees', v, f, m, True, coll='vx'); boxuv(o)
boxuv(obj('model trunks', *trunks, wire, True, coll='vx'))
# the case
gz0, gz1 = TH + .004, TH + .31; e = .011
for q in ([(x0 - e, y0_ - e), (x1 + e, y0_ - e)], [(x1 + e, y0_ - e), (x1 + e, y1_ + e)], [(x1 + e, y1_ + e), (x0 - e, y1_ + e)], [(x0 - e, y1_ + e), (x0 - e, y0_ - e)]): boxuv(obj('case', [(*q[0], gz0), (*q[1], gz0), (*q[1], gz1), (*q[0], gz1)], [(0, 1, 2, 3)], vitrine, coll='glass'))
boxuv(obj('case', [(x0 - e, y0_ - e, gz1), (x1 + e, y0_ - e, gz1), (x1 + e, y1_ + e, gz1), (x0 - e, y1_ + e, gz1)], [(0, 1, 2, 3)], vitrine, coll='glass')); q = .0045
for x in (x0 - e, x1 + e):
    for y in (y0_ - e, y1_ + e): box((x - q, y - q, gz0), (x + q, y + q, gz1 + q), alu, .001, 2)
    box((x - q, y0_ - e, gz1 - q), (x + q, y1_ + e, gz1 + q), alu, .001, 1)
for y in (y0_ - e, y1_ + e): box((x0 - e, y - q, gz1 - q), (x1 + e, y + q, gz1 + q), alu, .001, 0)
printed(S, 'plaque', (x1 - .0690, ty, TH - .075), (1, 0, 0), .40, .0833)
anchor('map', (tx, ty, TH + .08), (1, 0, 0), LY, LX, view=(-.62, -.62, 1.92), to=(-2.02, .46, .82), hit=(LX, .7, LY))
for o in bpy.data.objects:   # long plain pieces need fewer points of light
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = .3 if 'chair' in o.name else {'aluminium': .45, 'white enamel': .6, 'door paint': .4, 'locker enamel': .30, 'basswood': .35, 'convector enamel': .35, 'dark rubber': .5, 'oak': .22, 'grille shadow': .7, 'stainless': .4, 'modern_arm_chair_01_pillow_8a6': .3}.get(o.data.materials[0].name, .16)
room['stand'] = {'p': [.35, 3.9], 'yaw': 0}
V0 = {'enter': ((.45, -4.6, 1.62), (-.75, 1, 1.28), 75), 'map': ((-.62, -.62, 1.92), (-2.02, .46, .82), 64), 'who': ((-2.55, 2.0, 1.66), (-2.67, 5, 1.82), 62), 'lockers': ((-.2, .6, 1.6), (4.5, 1.9, 1.3), 75), 'back': ((.6, 4.4, 1.62), (-.6, -4, 1.3), 75), 'building': ((1.5, -1.6, 1.62), (4.5, -2.1, 1.3), 68), 'open': ((2.3, 1.2, 1.55), (4.4, 3.0, 1.1), 50), 'model': ((-1.02, .1, 1.35), (-2.3, .35, .85), 45)}
finish(V0)
