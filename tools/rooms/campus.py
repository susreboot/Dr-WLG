"""1960s to 1980s: the front hall of the school in West Columbia. Morning sun through the glazed wall, waxed tile, steel lockers, and the campus model under glass."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from school import *
import kit, campus_model, campus_things as things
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
lw = {c[0]: int(font('sans6', 64 * .56).getlength(c[0])) + 34 for c in campus_model.NAMES}
for c in campus_model.NAMES: S.add(c[0], lw[c[0]], 64, label(c[0]))
def plaque(d, w, h, im):
    im.paste((38, 66, 56), (0, 0, w, h)); d.rectangle((8, 8, w - 9, h - 9), outline=(205, 190, 140), width=2); d.text((w / 2, h * .36), 'The campus today', font=font('besley', h * .30), fill=(240, 232, 205), anchor='mm'); d.text((w / 2, h * .72), 'Traced from the school’s 2019 campus map. Trees, garden and ropes course placed by eye', font=font('sans', h * .112), fill=(226, 218, 190), anchor='mm')
S.add('plaque', 960, 200, plaque)
def typed(d, w, h, im):
    im.paste((244, 240, 226), (0, 0, w, h)); f = font('sans', 23); y = 74; d.text((48, y), 'West Columbia', font=font('besley', 44), fill=C('#2f5a4c')); y += 84
    for l in wrap(d, 'In the late 1960s the school opened its doors wider: to veterans, to people in job training and vocational rehabilitation, and to young people whom ordinary schools had lost. Its home is still the ground Gray won for it in 1947.', f, w - 96): d.text((48, y), l, font=f, fill=(40, 38, 36)); y += 36
S.add('typed', 460, 600, typed)
def note(head, rows, source, bg, ink):
    """A typed notice. Its words come from the school's own handbook and reports, named at the foot."""
    def go(d, w, h, im):
        im.paste(C(bg), (0, 0, w, h)); y = h * .07; f = font('besley', h * .085); k = C(ink)
        for l in wrap(d, head, f, w * .84): d.text((w * .08, y), l, font=f, fill=k); y += h * .10
        d.line([(w * .08, y + h * .015), (w * .92, y + h * .015)], fill=k, width=2); y += h * .05
        for a in rows:
            if isinstance(a, tuple): f = font('sans', h * .050); d.text((w * .08, y), a[0], font=f, fill=k); d.text((w * .92, y), a[1], font=f, fill=k, anchor='ra'); y += h * .070; continue
            f = font('sans6' if a.endswith(':') else 'sans', h * .050)
            for l in wrap(d, a, f, w * .84): d.text((w * .08, y), l, font=f, fill=k); y += h * .064
            y += h * .012
        assert y < h * .93, head; d.text((w * .08, h * .925), source, font=font('sans', h * .034), fill=tuple((a * 7 + b * 3) // 10 for a, b in zip(k, C(bg))))
    return go
BOOK = 'From the school’s handbook, 1989'; NOTES = {
    'meals': ('Cafeteria', ['Monday to Friday:', ('Breakfast', '7:30'), ('Lunch', '12:25'), ('Dinner', '5:00'), 'Saturday and Sunday:', ('Brunch', '11:00'), ('Dinner', '4:00')], BOOK, '#f3efe0', '#1c1a19'),
    'classes': ('Classes', ['Monday to Thursday:', '8:15 a.m. to 3:00 p.m.', 'Friday:', '8:15 a.m. to 12:00 noon'], BOOK, '#bcd8c8', '#17382d'),
    'bring': ('What to bring', ['Bed linen for a single bed', 'Blanket', 'Pillow', 'Towels', 'Health articles', 'TVs and radios only once you have earned them'], BOOK, '#f2d98a', '#5a2c14'),
    'trades': ('Learn a trade', ['Auto mechanics', 'Building construction', 'Food service', 'Industrial sewing', 'Welding', 'Horticulture'], 'From the annual report, 1977', '#f3c3a8', '#3a1c10'),
    'night': ('Evening courses', ['Art', 'Ceramics', 'Woodcraft', 'Typing', 'Shorthand', 'Bookkeeping'], 'From the annual report, 1976', '#c9d7e8', '#1d2c44'),
    'sport': ('After class', ['Softball', 'Volleyball', 'Table tennis', 'Archery', 'Tennis'], 'From the annual report, 1976', '#f6f2e6', '#22303a')}
for k, q in NOTES.items(): S.add(k, 330, 429, note(*q))
def exit_(d, w, h, im): im.paste((236, 230, 212), (0, 0, w, h)); d.text((w / 2, h / 2), 'EXIT', font=font('sans6', h * .92), fill=(176, 22, 18), anchor='mm')
S.add('exit', 330, 184, exit_); S.add('us', 200, 120, im=us_flag(200, 120)); S.add('sc', 200, 120, im=sc_flag(200, 120))
def smile(d, w, h, im): im.paste((236, 186, 30), (0, 0, w, h)); d.ellipse((w * .30, h * .26, w * .40, h * .46), fill=(20, 18, 16)); d.ellipse((w * .60, h * .26, w * .70, h * .46), fill=(20, 18, 16)); d.arc((w * .2, h * .16, w * .8, h * .80), 20, 160, fill=(20, 18, 16), width=max(2, int(w * .035)))
def stripes(d, w, h, im): [d.rectangle((0, h * i / 5, w, h * (i + 1) / 5), fill=c) for i, c in enumerate(((92, 48, 28), (196, 92, 34), (232, 204, 150), (196, 92, 34), (92, 48, 28)))]
S.add('smile', 128, 128, smile); S.add('stripes', 160, 60, stripes)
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
T1 = .30475; inlay = mat('vinyl tile green', maps={k: f'{TEX}/campus-vinyl-tile-floor_{k}.webp' for k in 'dnr'}, size=2.438, color=(.26, .43, .35)); bx, by_ = 11 * T1, 14 * T1
edge = [(-bx, -by_, bx, -by_ + T1), (-bx, by_ - T1, bx, by_), (-bx, -by_ + T1, -bx + T1, by_ - T1), (bx - T1, -by_ + T1, bx, by_ - T1)]; plate(0, floor, edge, up=True); [slab(0, inlay, x=(a, c), y=(b, d)) for a, b, c, d in edge]
plate(T, tiles, troff + [(1.2192, 2.4384, 1.8288, 3.6576), (-.6096, -3.6576, 0, -2.4384)]) 
for a, b, c, d, f_ in ((1.2192, 2.4384, 1.8288, 3.6576, 0), (-.6096, -3.6576, 0, -2.4384, 1)): u = [(1, 0), (0, 0), (0, 1), (1, 1)] if f_ else [(0, 1), (1, 1), (1, 0), (0, 0)]; obj('leak', [(a, b, T), (c, b, T), (c, d, T), (a, d, T)], [(3, 2, 1, 0)], leak, uvs=u[::-1])
door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H)
wall('L', brick, 0, None, wins)
for s_, h_ in (('R', ()), ('F', (door,)), ('B', (door,))): wall(s_, green, 0, DH, h_, along=2); wall(s_, cream, DH, None, h_, along=2)
gaps = [('L', a - .0, b + .0) for a, b, *_ in wins[2:]] + [('R', .58, 4.62)]
cove(dark, gaps=gaps); trim([(0, -.022), (.0012, -.022), (.0012, .022), (0, .022)], stripe, DH, gaps=[('L', -L, L)]); trim([(0, 0), (.02, 0), (.022, -.003), (.022, -.02), (.003, -.02), (0, -.02)], enamel, T, doors=False)
[box((min(s * .65, s * .732), y - (.0012 if y > 0 else 0), DH - .022), (max(s * .65, s * .732), y + (.0012 if y < 0 else 0), DH + .022), stripe, 0, 0) for s in (-1, 1) for y in (-L, L)]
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
doorm = mat('locker door', files=things.locker_doors(), size=1.0, color=tuple(c * 1.25 for c in hexc('#5e7f76')), rough=1.0); lockm, face_ = steel, dark
STICK = {2: (('stripes', .20, 1.42, .105, .039, .06),), 5: (('sc', .13, 1.44, .095, .057, -.05),), 7: (('smile', .11, 1.33, .058, .058, .15),), 11: (('stripes', .16, 1.36, .09, .034, -.12), ('us', .14, 1.47, .085, .051, .03))}
def skin(o, k):   # one of the four painted doors, laid over this one
    l = o.data.uv_layers['uv'].data; [setattr(l[i], 'uv', ((k % 4 + max(.012, min(.988, o.data.vertices[o.data.loops[i].vertex_index].co.y / w))) / 4, max(.002, min(.998, o.data.vertices[o.data.loops[i].vertex_index].co.z / 1.93)))) for i in range(len(l))]
def locker_door(k, left=False):   # left: hung on the other side, handle at the left
    a, b = .006, w - .006; e = w - .06 if not left else .06; p = [box((-.016, a, .112), (0, b, 1.915), doorm, .004, 2)]; skin(p[0], (k * 7 + k // 4) % 4); p[0]['fine'] = .32
    for q in (1.60, .26):
        for j in range(5): z = q + j * .035; p += [box((-.0215, .07, z), (-.0155, w - .07, z + .011), locker, 0), box((-.0168, .07, z - .009), (-.0162, w - .07, z), gb, 0)]
    p += [box((-.018, e - .025, .98), (-.0158, e + .025, 1.16), steel, .001), box((-.0186, e - .018, .99), (-.018, e + .018, 1.15), gb, 0), box((-.034, e - .008, 1.03), (-.018, e + .008, 1.11), steel, .004), lathe([(0, 0), (.021, 0), (.022, .012), (.016, .018), (.010, .020), (0, .020)], gb if k % 3 else steel, (0, 0, 0), 14)]
    p[-1].matrix_basis = Matrix.Translation((-.0158, e, .93)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
    p += [printed(S, q[0], (-.0168, q[1], q[2]), (-1, 0, 0), q[3], q[4], q[5]) for q in STICK.get(k, ())]
    if k in (0, 3, 6, 9, 10): p += things.padlock((-.0300, e, 1.034), (-1, .12, 0), lockm, face_, enamel)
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
framed('site', 'campusMap', 'R', -4.17, 1.62, oak, mount, w=.96, border=.05, profile=SLIM); framed('art', 'campusArt', 'R', -1.25, 1.74, blackwood, mount, w=.52, border=.065, profile=SLIM); framed('ropes', 'campusRopes', 'R', -.48, 1.74, blackwood, mount, w=.52, border=.065, profile=SLIM); framed('parade', 'campusParade', 'F', 1.42, 1.66, blackwood, mount, w=.70, border=.08, profile=SLIM)
framed('building', 'campusNow', 'R', -2.55, 1.66, blackwood, mount, w=1.32, border=.10, profile=SLIM)
def rimmed(side, u0, u1, a, b, m, prof, back, uv=False, coll='lm', off=0):
    moulding(side, u0, u1, a, b, prof, m, off=off, outside=True); p = [V(q) + V(INTO[side]) * .012 for q in rect(side, u0, u1, a, b, off)]; o = obj('board', p, [(0, 1, 2, 3)], back, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)] if uv else None, coll=coll)
    if o.data.polygons[0].normal.dot(V(INTO[side])) < 0: o.data.flip_normals()
    if not uv: boxuv(o)
    return o
ALU = [(0, 0), (0, .022), (.003, .026), (.026, .026), (.03, .022), (.03, 0)]
rimmed('B', -4.12, -1.22, .98, 2.72, alu, ALU, board, True); box((-4.0, L - .085, .945), (-1.34, L - .012, .957), alu, .003, 0); box((-4.0, L - .087, .945), (-1.34, L - .081, .972), alu, .002, 0)
anchor('who', (-2.67, L - .013, 1.85), (0, -1, 0), 2.9, 1.74, view=(-1.38, 2.30, 1.66), to=(-2.62, L, 1.82), hit=(2.95, 1.8, .2))
for i, x in enumerate((-3.6, -2.2, -1.75)): o = tube([(x, L - .055, .966), (x + .035, L - .052, .966), (x + .07, L - .050, .966)], .0055, enamel, 8)
move([box((-.065, -.025, 0), (.065, .025, .022), forest, .003), box((-.065, -.025, .022), (.065, .025, .036), oak, .003)], (-2.9, L - .05, .957), .1)
rimmed('B', 1.35, 3.95, 1.12, 2.36, oak, [(0, 0), (0, .02), (.006, .026), (.038, .024), (.045, .016), (.045, 0)], corkm)
def pin(c): lathe([(0, 0), (.0055, 0), (.0055, .004), (.003, .006), (.004, .010), (0, .011)], pins[R.randrange(3)], (0, 0, 0), 8).matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'X')
pins = [mat('extinguisher red', color=(.48, .025, .02), rough=.22), stripe, vinylseat]
for key, x, z, ww, hh, t in (('typed', 2.65, 1.75, .46, .60, .008), ('meals', 1.72, 1.90, .29, .377, -.02), ('classes', 2.11, 1.72, .27, .351, .02), ('trades', 3.19, 1.80, .29, .377, .015), ('night', 3.61, 1.88, .27, .351, -.03), ('sport', 1.74, 1.42, .22, .286, .03)):
    p = printed(S, key, (x, L - .014, z), (0, -1, 0), ww, hh, t, .004, .03, 5); p['fine'] = .2; pin((x, L - .015, z + hh / 2 - .018))
clock((0, L - .002, 2.845), (0, -1, 0), alu, S, 'dial', .150, 9, 24, gb); things.exit_sign(0, L, 2.405, enamel, None, S, 'exit'); things.bell((.62, L, 2.84), (0, -1, 0), mat('extinguisher red', color=(.48, .025, .02), rough=.22), alu); things.speaker((1.35, L, 2.78), (0, -1, 0), oak, mat('grille cloth', 'hessian_230', .16, (.62, .52, .38), 1))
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
solid(2.42, L - .80, 2.98, L - .28); printed(S, 'classes', (2.60, L - .50, .4262), (0, 0, 1), .21, .273, .3); printed(S, 'night', (2.80, L - .55, .4270), (0, 0, 1), .21, .273, -.2)
# what someone left in the open locker: a jacket, boots, books
things.coat(mat('jacket cloth', 'denim_fabric', .5, (.95, .86, .52), 1), alu, (H - .20, ao + .150, 1.485), math.radians(-90), 2, .74, .215, .15)
side = lambda o: min((o.matrix_basis @ v.co).x for v in o.data.vertices); q = sorted(scan('rubber_boots', (0, 0, 0), 0, .84, 5200, tint=(.75, .62, .55)), key=side); [bpy.data.objects.remove(a) for a in q[2:]]; q = q[:2]
c = [o.matrix_basis @ v.co for o in q for v in o.data.vertices]; lo, hi = [min(a[i] for a in c) for i in range(3)], [max(a[i] for a in c) for i in range(3)]; print('[boots]', lo, hi); move(q, (X + .165, ao + .152, .117), math.radians(-90), 1, pivot=((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
for i, (w_, d_, h_) in enumerate(LOCK): c_ = (strap, vinylseat, forest)[i]; z = 1.562 + (0, .034, .062)[i]; move([box((-w_ / 2, -d_ / 2, .002), (w_ / 2, d_ / 2 - .003, h_ - .002), page, 0), box((-w_ / 2 - .002, -d_ / 2, 0), (w_ / 2 + .002, d_ / 2, .0025), c_, 0), box((-w_ / 2 - .002, -d_ / 2, h_ - .0025), (w_ / 2 + .002, d_ / 2, h_), c_, 0)], (X + .16, ao + .15, z), (.05, -.08, .12)[i])
tube([(H - .008, ao + .15, 1.50), (H - .14, ao + .15, 1.515), (H - .20, ao + .15, 1.505), (H - .215, ao + .15, 1.525)], .004, steel, 6)
# entry wall: a varnished office door with wired glass
def side_door(x, m):
    y = -L; box((x - .50, y, 0), (x - .45, y + .03, 2.17), forest, .002, 2); box((x + .45, y, 0), (x + .50, y + .03, 2.17), forest, .002, 2); box((x - .45, y, 2.12), (x + .45, y + .03, 2.17), forest, .002, 0)
    for a, b, c, d in ((-.445, .445, .01, 1.12), (-.445, -.24, 1.12, 1.86), (.24, .445, 1.12, 1.86), (-.445, .445, 1.86, 2.115)): box((x + a, y, c), (x + b, y + .012, d), m, .0, 2, shift=(.2, .3))
    box((x - .24, y - .001, 1.12), (x + .24, y + .003, 1.86), gb, 0); moulding('F', x - .24, x + .24, 1.12, 1.86, [(0, 0), (0, .016), (.012, .020), (.018, .012), (.018, 0)], m, outside=True); lathe([(0, 0), (.030, 0), (.030, .006), (.012, .012), (.011, .035), (.022, .042), (.027, .055), (.022, .068), (0, .072)], chrome, (0, 0, 0), 24).matrix_basis = Matrix.Translation((x + .385, y + .012, 1.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); box((x - .445, y + .012, .02), (x + .445, y + .0135, .24), steel, 0)
side_door(2.7, oak)

# ---------- a corner of a dormitory, set up on a low stage ----------
steelp = mat('bed enamel', color=hexc('#8d8672'), rough=.42); bm_ = {'steel': steelp, 'rubber': dark, 'tick': mat('bed sheet', 'rough_linen', .5, (2.5, 1.70, 1.04), 1, nscale=.35), 'sheet': mat('bed sheet', 'rough_linen', .5, (2.5, 1.70, 1.04), 1, nscale=.35), 'wool': mat('wool blanket', 'poly_wool_herringbone', .35, (.55, .72, .62), 1), 'pillow': mat('bed sheet', 'rough_linen', .5, (2.5, 1.70, 1.04), 1, nscale=.35)}
sx0, sx1, sy1, sh_ = -4.20, -1.72, -2.62, .075; stage = oak
box((sx0, -L, 0), (sx1, sy1, sh_ - .012), stage, .003, 0); box((sx0 - .004, -L, sh_ - .012), (sx1 + .012, sy1 + .012, sh_), stage, .005, 0, coll='lm'); solid(sx0 - .05, -L, sx1 + .02, sy1 + .02)
stay = set(bpy.data.objects); top_z = things.bed(-3.62, -L, bm_)
terry = {k: f'{TEX}/terry_cloth_1k_{k}.webp' for k in 'nr'}; towel = mat('towel', maps=terry, size=.12, color=(.42, .20, .055)); towel2 = mat('towel pale', maps=terry, size=.12, color=(.66, .62, .52))
things.footlocker(-3.98, -2.96, .76, .30, .36, forest, alu)
things.desk(-2.86, -L + .01, 1.00, .50, .745, oak, chrome, gb)
for i, q in enumerate((towel, towel2)): things.soft((-3.80 + i * .008, -3.62 + i * .006, top_z + .014 + i * .046), (-3.46, -3.38 - i * .01, top_z + .062 + i * .046), q, .020, .003, (8, 8, 2), 20 + i)
tv = scan('Television_01', (-2.13, -L + .27, .745), math.radians(173), .80, tris=1900); scan('desk_lamp_arm_01', (-2.60, -L + .16, .745), math.radians(200), .62, tris=2600)
scan('SchoolChair_01', (-2.38, -L + .86, 0), math.radians(158), .92, tris=3600)
o = printed(S, 'classes', (-2.66, -L + .36, .7462), (0, 0, 1), .16, .208, .12); page_ = mount; move([box((-.075, -.105, 0), (.075, .105, .012), forest, .001), box((-.073, -.103, .0015), (.077, .103, .0105), page_, 0)], (-2.44, -L + .37, .745), -.2)
for o in bpy.data.objects:
    if o not in stay: o.matrix_basis = Matrix.Translation((0, 0, sh_)) @ o.matrix_basis
rimmed('F', -3.98, -3.26, 1.42, 2.06, oak, [(0, 0), (0, .02), (.006, .026), (.030, .024), (.036, .016), (.036, 0)], corkm)
for key, x, z, ww, t_ in (('bring', -3.78, 1.76, .27, -.02), ('meals', -3.46, 1.72, .25, .03)): q = printed(S, key, (x, -L + .014, z), (0, 1, 0), ww, ww * 1.3, t_, .004, .03, 5); q['fine'] = .2; lathe([(0, 0), (.0055, 0), (.0055, .004), (.003, .006), (.004, .010), (0, .011)], pins[int(x * 10) % 3], (0, 0, 0), 8).matrix_basis = Matrix.Translation((x, -L + .015, z + ww * .65 - .018)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
anchor('dorm', (-2.95, -3.9, .7), (.45, .9, 0), 2.4, 1.3, view=(-1.38, -2.12, 1.58), to=(-3.02, -4.32, .74), hit=(2.3, 1.3, 2.2))
# mop bucket, broom and a warning sign in the corner by the office door
things.mop_bucket(4.02, -4.50, {'yellow': mat('bucket yellow', color=(.62, .37, .03), rough=.38), 'steel': alu, 'rubber': dark, 'cotton': mat('mop cotton', color=(.50, .47, .40), rough=1), 'ash': oak, 'water': mat('model window', color=(.03, .04, .045), rough=.15)}, math.radians(62)); solid(3.72, -5, 4.5, -4.22)
scan('WetFloorSign_01', (3.50, -4.42, 0), math.radians(150), 1); solid(3.32, -4.62, 3.70, -4.22)
# ---------- things to learn with, in a case ----------
cx0, cx1, cy0, cy1, ch = 1.80, 2.36, -.30, 1.30, .84; cloth_ = mount; kx = (cx0 + cx1) / 2
box((cx0 + .04, cy0 + .04, 0), (cx1 - .04, cy1 - .04, .09), dark, 0, 1); box((cx0, cy0, .09), (cx1, cy1, ch), oak, .004, 1, coll='lm', shift=(.4, .7)); solid(cx0 - .02, cy0 - .02, cx1 + .02, cy1 + .02)
for a, b, c, d in ((cx0 - .012, cy0 - .012, cx1 + .012, cy0 + .016), (cx0 - .012, cy1 - .016, cx1 + .012, cy1 + .012), (cx0 - .012, cy0 + .016, cx0 + .016, cy1 - .016), (cx1 - .016, cy0 + .016, cx1 + .012, cy1 - .016)): box((a, b, ch - .03), (c, d, ch + .018), oak, .003, 1 if d - b > 1 else 0)
for q in range(1, 3): u = cy0 + (cy1 - cy0) * q / 3; [box((x_ - .0008, u - .002, .10), (x_ + .0008, u + .002, ch - .032), gb, 0) for x_ in (cx0, cx1)]
deck = obj('deck', [(cx0 + .016, cy0 + .016, ch + .004), (cx1 - .016, cy0 + .016, ch + .004), (cx1 - .016, cy1 - .016, ch + .004), (cx0 + .016, cy1 - .016, ch + .004)], [(0, 1, 2, 3)], cloth_, coll='vx'); boxuv(deck); deck['fine'] = .05; cz = ch + .0045
scan('garden_gloves_01', (kx - .06, cy0 + .22, cz), math.radians(65), .92, tris=2600); scan('trowel_01', (kx + .13, cy0 + .24, cz), math.radians(170), .92, tris=1500); scan('seeding_tray_01', (kx - .02, cy0 + .50, cz), math.radians(14), .95, tris=2600)
scan('hand_plane_no4', (kx + .02, cy0 + .80, cz), math.radians(78), 1, tris=2200); scan('combination_wrench', (kx - .15, cy0 + .76, cz), math.radians(-6), 1, tris=900)
ropem = mat('climbing rope', 'cotton_jersey', .06, (1.0, .36, .12), 1); things.rope(ropem, (kx + .06, cy0 + 1.22, cz), 8); things.carabiner(alu, (kx - .16, cy0 + 1.08, cz), .5, .95); things.carabiner(alu, (kx - .10, cy0 + 1.05, cz), -.3, .95)
gz_, gt = ch + .018, ch + .27
for q in ([(cx0, cy0), (cx1, cy0)], [(cx1, cy0), (cx1, cy1)], [(cx1, cy1), (cx0, cy1)], [(cx0, cy1), (cx0, cy0)]): boxuv(obj('case', [(*q[0], gz_), (*q[1], gz_), (*q[1], gt), (*q[0], gt)], [(0, 1, 2, 3)], vitrine, coll='glass'))
boxuv(obj('case', [(cx0, cy0, gt), (cx1, cy0, gt), (cx1, cy1, gt), (cx0, cy1, gt)], [(0, 1, 2, 3)], vitrine, coll='glass')); q = .004
for x_ in (cx0, cx1): [box((x_ - q, y_ - q, gz_), (x_ + q, y_ + q, gt + q), alu, .001, 2) for y_ in (cy0, cy1)]; box((x_ - q, cy0, gt - q), (x_ + q, cy1, gt + q), alu, .001, 1)
for y_ in (cy0, cy1): box((cx0, y_ - q, gt - q), (cx1, y_ + q, gt + q), alu, .001, 0)
anchor('hands', (kx, (cy0 + cy1) / 2, ch + .08), (-1, 0, 0), 1.6, .56, view=(.70, .34, 1.80), to=(2.05, .50, ch), hit=(.62, .5, 1.66))

# ---------- the campus model ----------
tx, ty = -2.18, .42; LX, LY = 2.14, 3.50; TH = .80   # long side runs along the room; the front of the map faces the path
x0, x1, y0_, y1_ = tx - LX / 2, tx + LX / 2, ty - LY / 2, ty + LY / 2; bass = mat('basswood', 'cherry_veneer', .8, (.98, .92, .80), .85, nscale=.4); 
box((x0 - .035, y0_ - .035, TH - .02), (x1 + .035, y1_ + .035, TH), oak, .004, 1, coll='lm')
for a, b, c, d in ((x0 - .035, y0_ - .035, x0 - .012, y1_ + .035), (x1 + .012, y0_ - .035, x1 + .035, y1_ + .035), (x0 - .012, y0_ - .035, x1 + .012, y0_ - .012), (x0 - .012, y1_ + .012, x1 + .012, y1_ + .035)): box((a, b, TH), (c, d, TH + .022), oak, .003, 1 if d - b > 1 else 0)
for a, b, c, d in ((x0 + .07, y0_ + .07, x1 - .07, y0_ + .095), (x0 + .07, y1_ - .095, x1 - .07, y1_ - .07), (x0 + .07, y0_ + .07, x0 + .095, y1_ - .07), (x1 - .095, y0_ + .07, x1 - .07, y1_ - .07)): box((a, b, TH - .13), (c, d, TH - .02), oak, .003, 1 if d - b > 1 else 0)
for sx in (-1, 1):
    for sy in (-1, 0, 1): lathe([(0, 0), (.014, 0), (.016, .004), (.028, TH - .13), (.028, TH - .02), (0, TH - .02)], oak, (tx + sx * (LX / 2 - .115), ty + sy * (LY / 2 - .115), 0), 18); lathe([(0, 0), (.0165, 0), (.0195, .055), (.0185, .056), (0, .056)], alu, (tx + sx * (LX / 2 - .115), ty + sy * (LY / 2 - .115), 0), 18)
for i in range(3): e = .006 * (2 - i); box((x0 + .014 - e * .0 + (2 - i) * .000, y0_ + .014, TH + .0005 + i * .0105), (x1 - .014 - i * .003, y1_ - .014, TH + .0100 + i * .0105), bass, .0, 1, shift=(i * .31, .1), coll='vx')
solid(x0 - .04, y0_ - .04, x1 + .04, y1_ + .04)
flk = flock(); fol = mat('model foliage', files=flk, size=.05, color=(.62, .92, .42), nscale=1.8, res=512); share_ = drawn('model-foliage')
mm = {'brick': mat('model walls', 'brick_wall_13', .16, (3.0, 2.78, 2.5), 1, nscale=.5), 'roof': mat('model roof', color=hexc('#3d6f5c'), rough=.45, metal=.15), 'gable': enamel, 'white': enamel, 'silver': alu, 'pane': mat('model window', color=(.03, .04, .045), rough=.15), 'pave': stone, 'wood': oak, 'wire': dark, 'metal': heater, 'red': pins[0], 'blue': forest, 'tan': heater, 'soil': mat('bark dark', color=(.12, .078, .052), rough=1), 'pine': mat('model pine foliage', maps=share_, size=.04, color=(.36, .60, .30), nscale=1.8), 'leaf': fol, 'bloom': mat('model blossom', maps=share_, size=.05, color=(1.25, .52, .62), nscale=1.8), 'bark': mat('bark dark', color=(.12, .078, .052), rough=1)}
campus_model.build(tx, ty, TH, LX, LY, mm, S, lw)
# the case
gz0, gz1 = TH + .004, TH + .31; e = .011
for q in ([(x0 - e, y0_ - e), (x1 + e, y0_ - e)], [(x1 + e, y0_ - e), (x1 + e, y1_ + e)], [(x1 + e, y1_ + e), (x0 - e, y1_ + e)], [(x0 - e, y1_ + e), (x0 - e, y0_ - e)]): boxuv(obj('case', [(*q[0], gz0), (*q[1], gz0), (*q[1], gz1), (*q[0], gz1)], [(0, 1, 2, 3)], vitrine, coll='glass'))
boxuv(obj('case', [(x0 - e, y0_ - e, gz1), (x1 + e, y0_ - e, gz1), (x1 + e, y1_ + e, gz1), (x0 - e, y1_ + e, gz1)], [(0, 1, 2, 3)], vitrine, coll='glass')); q = .0045
for x in (x0 - e, x1 + e):
    for y in (y0_ - e, y1_ + e): box((x - q, y - q, gz0), (x + q, y + q, gz1 + q), alu, .001, 2)
    box((x - q, y0_ - e, gz1 - q), (x + q, y1_ + e, gz1 + q), alu, .001, 1)
for y in (y0_ - e, y1_ + e): box((x0 - e, y - q, gz1 - q), (x1 + e, y + q, gz1 + q), alu, .001, 0)
printed(S, 'plaque', (x1 - .0690, ty, TH - .075), (1, 0, 0), .40, .0833)
anchor('map', (tx, ty, TH + .08), (1, 0, 0), LY, LX, view=(-.55, -.42, 1.90), to=(-2.10, .50, .80), hit=(LX, .7, LY))
for o in bpy.data.objects:   # long plain pieces need fewer points of light
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = .3 if 'chair' in o.name else {'aluminium': .45, 'white enamel': .6, 'door paint': .4, 'locker enamel': .30, 'basswood': .35, 'convector enamel': .35, 'dark rubber': .5, 'oak': .22, 'grille shadow': .7, 'stainless': .4, 'modern_arm_chair_01_pillow_8a6': .3}.get(o.data.materials[0].name, .16)
room['stand'] = {'p': [.35, 3.9], 'yaw': 0}
V0 = {'dorm': ((-1.38, -2.12, 1.58), (-3.02, -4.32, .74), 62), 'hands': ((.98, .34, 1.72), (2.05, .50, .84), 62), 'site': ((3.0, -4.17, 1.62), (4.5, -4.17, 1.62), 62), 'close': ((-.98, -.2, 1.22), (-1.75, .1, .86), 50), 'west': ((-1.4, -1.65, 1.35), (-2.0, -.6, .88), 55), 'cork': ((2.6, 2.9, 1.6), (2.65, 5, 1.7), 55), 'right': ((.5, -1.0, 1.6), (4.4, -2.9, 1.2), 75), 'enter': ((.45, -4.6, 1.62), (-.75, 1, 1.28), 75), 'map': ((-.55, -.42, 1.90), (-2.10, .50, .80), 64), 'who': ((-2.55, 2.0, 1.66), (-2.67, 5, 1.82), 62), 'lockers': ((-.2, .6, 1.6), (4.5, 1.9, 1.3), 75), 'back': ((.6, 4.4, 1.62), (-.6, -4, 1.3), 75), 'building': ((1.5, -1.6, 1.62), (4.5, -2.1, 1.3), 68), 'open': ((2.3, 1.2, 1.55), (4.4, 3.0, 1.1), 50), 'model': ((-1.02, .1, 1.35), (-2.3, .35, .85), 45)}
V0.update(boots=((3.1, 3.12, 1.35), (4.4, 3.22, .7), 50), parade=((1.42, -3.6, 1.62), (1.42, -5, 1.5), 62), doors=((3.25, 1.75, 1.45), (3.95, 1.75, 1.2), 62))
if sys.argv[1:2] == ['count']:   # how many triangles the browser will get, by material
    kit._tidy(); n = {}; [kit._split_long(o, o.get('fine', .14) if o.get('bake') == 'vx' else 1e9) for o in bpy.data.objects if o.type == 'MESH' and o.get('bake') != 'helper']
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.get('bake') != 'helper': k = o.data.materials[0].name; n[k] = n.get(k, 0) + len(o.data.polygons)
    print('[tris]', sum(n.values()), len(n), 'materials', sorted(n.items(), key=lambda q: -q[1])[:34]); sys.exit()
finish(V0)
