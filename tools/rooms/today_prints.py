"""Everything printed, written or pinned up in today.py. The words on the boards come from js/content.js; exercises and safety notes are our own."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from school import wrap, font, Sheet, dial
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
INK, SOFT = C('#1f2224'), C('#565b5e')
def para(d, x, y, text, f, w, fill, gap):
    for l in wrap(d, text, f, w): d.text((x, y), l, font=f, fill=fill); y += gap
    return y

# ---------- icons, drawn with a few plain shapes in a box of side s ----------
def ic_calendar(d, x, y, s, c, paper):
    d.rounded_rectangle((x, y + s * .10, x + s * 1.5, y + s), s * .05, outline=c, width=max(3, int(s * .03))); d.rectangle((x, y + s * .10, x + s * 1.5, y + s * .27), fill=c); g = random.Random(4)
    for i in range(14):
        a, b = x + s * (.09 + (i % 7) * .192), y + s * (.35 + (i // 7) * .31); d.rectangle((a, b, a + s * .165, b + s * .25), outline=c, width=2); d.text((a + s * .022, b + s * .010), str(i + 1), font=font('sans', s * .085), fill=c)
        if i < 9: q = [g.uniform(-.012, .012) * s for _ in range(4)]; d.line((a + s * .03 + q[0], b + s * .08 + q[1], a + s * .14, b + s * .22 + q[2]), fill=C('#b8372b'), width=max(3, int(s * .022))); d.line((a + s * .14 + q[3], b + s * .07, a + s * .035, b + s * .225 + q[1]), fill=C('#b8372b'), width=max(3, int(s * .022)))
def ic_book(d, x, y, s, c, paper):
    for k in (-1, 1): m = x + s * .62; d.polygon([(m, y + s * .30), (m + k * s * .30, y + s * .20), (m + k * s * .60, y + s * .26), (m + k * s * .60, y + s * .86), (m + k * s * .30, y + s * .80), (m, y + s * .90)], outline=c, fill=paper, width=max(3, int(s * .03))); [d.line((m + k * s * .10, y + s * (.42 + i * .11), m + k * s * .50, y + s * (.37 + i * .11)), fill=c, width=max(2, int(s * .015))) for i in range(4)]
    p = [(x + s * 1.02, y + s * .02), (x + s * 1.12, y + s * .10), (x + s * .72, y + s * .58), (x + s * .60, y + s * .63), (x + s * .62, y + s * .50)]; d.polygon(p, fill=C('#d99a1f'), outline=c, width=max(2, int(s * .02)))
def ic_cap(d, x, y, s, c, paper):
    d.pieslice((x + s * .10, y + s * .18, x + s * 1.20, y + s * 1.02), 180, 360, fill=c); d.rectangle((x + s * .10, y + s * .56, x + s * 1.20, y + s * .70), fill=c); d.polygon([(x + s * .95, y + s * .62), (x + s * 1.48, y + s * .74), (x + s * 1.44, y + s * .82), (x + s * .80, y + s * .72)], fill=c); d.line((x + s * .12, y + s * .575, x + s * 1.18, y + s * .575), fill=paper, width=max(2, int(s * .018)))
def ic_tools(d, x, y, s, c, paper):
    k = Image.new('L', (int(s * 1.6), int(s * 1.1)), 0); q = ImageDraw.Draw(k); q.rounded_rectangle((s * .70, s * .30, s * .80, s * 1.02), s * .04, fill=255); q.polygon([(s * .52, s * .10), (s * .95, s * .10), (s * 1.02, s * .20), (s * .95, s * .30), (s * .60, s * .30), (s * .48, s * .22)], fill=255); a = k.rotate(-38, center=(s * .75, s * .55)); k = Image.new('L', k.size, 0); q = ImageDraw.Draw(k); q.rounded_rectangle((s * .69, s * .25, s * .81, s * .90), s * .03, fill=255)
    for yy, o in ((.20, -1), (.92, 1)): q.ellipse((s * .59, s * (yy - .12), s * .91, s * (yy + .16)), fill=255); q.rectangle((s * .69, s * (yy + (.02 if o > 0 else -.14)), s * .81, s * (yy + (.18 if o > 0 else .02))), fill=0)
    b = k.rotate(38, center=(s * .75, s * .55)); im = d._image; ox, oy = int(x), int(y); im.paste(c, (ox, oy), b); im.paste(paper, (ox, oy), a.filter(ImageFilter.MaxFilter(9))); im.paste(C('#8a3328'), (ox, oy), a)
def ic_forklift(d, x, y, s, c, paper):
    w = max(3, int(s * .05)); d.polygon([(x + s * .10, y + s * .45), (x + s * .42, y + s * .45), (x + s * .55, y + s * .60), (x + s * .92, y + s * .60), (x + s * .92, y + s * .82), (x + s * .10, y + s * .82)], fill=c); d.line([(x + s * .16, y + s * .46), (x + s * .24, y + s * .08), (x + s * .72, y + s * .08), (x + s * .86, y + s * .62)], fill=c, width=w, joint='curve'); d.rectangle((x + s * .97, y + s * .02, x + s * 1.03, y + s * .90), fill=c); d.rectangle((x + s * 1.03, y + s * .84, x + s * 1.48, y + s * .89), fill=c); d.rectangle((x + s * 1.08, y + s * .44, x + s * 1.44, y + s * .82), outline=c, width=w); d.line((x + s * 1.26, y + s * .44, x + s * 1.26, y + s * .58), fill=c, width=w)
    for q, r in ((.28, .13), (.78, .13)): d.ellipse((x + s * (q - r), y + s * (.86 - r), x + s * (q + r), y + s * (.86 + r)), fill=c, outline=paper, width=max(3, int(s * .03))); d.ellipse((x + s * (q - .04), y + s * .82, x + s * (q + .04), y + s * .90), fill=paper)
def ic_steps(d, x, y, s, c, paper):
    for i in range(3): d.rectangle((x + s * i * .36, y + s * (.74 - i * .20), x + s * (i * .36 + .36), y + s * .94), fill=c)
    d.line([(x + s * .10, y + s * .56), (x + s * 1.08, y + s * .06)], fill=C('#b8372b'), width=max(5, int(s * .05))); d.polygon([(x + s * 1.20, y), (x + s * 1.04, y + s * .16), (x + s * .97, y + s * .02)], fill=C('#b8372b'))
CARDS = [('14 weeks', 'on campus, each session', '#fdf8ea', '#2f5a4c', ic_calendar), ('GED', 'the goal for the classroom', '#f7e3a4', '#5b4310', ic_book), ('Army JROTC', 'uniforms and leadership', '#e6efe9', '#24302a', ic_cap), ('Building and automotive', 'hands-on trades', '#fbf6e8', '#35597f', ic_tools), ('Forklift and OSHA 10', 'safety courses', '#f6d3b0', '#33302c', ic_forklift), ('Next step', 'technical college links', '#dfe8f4', '#35597f', ic_steps)]
def card(a, b, bg, ink, icon):
    def go(d, w, h, im):
        p = C(bg); im.paste(p, (0, 0, w, h)); d._image = im; s = h * .40; f = font('besley', h * .145); L = wrap(d, a, f, w * .90); y = h * .955 - h * .130 - len(L) * h * .150 - h * .030; icon(d, w * .07, h * .055, s if len(L) < 2 else h * .33, C(ink), p)
        for l in L: d.text((w * .06, y), l, font=f, fill=INK); y += h * .150
        d.text((w * .062, y + h * .045), b, font=font('sans', h * .080), fill=C('#3a3632'))
    return go

# ---------- lesson material ----------
def ged_cover(head, sub, a, b, pat):
    def go(d, w, h, im):
        im.paste(C('#f6f3ea'), (0, 0, w, h)); d.rectangle((0, 0, w, h * .58), fill=C(a)); g = random.Random(pat)
        for i in range(9): x, y, r = g.uniform(0, w), g.uniform(.05, .5) * h, g.uniform(.05, .20) * w; [d.ellipse((x - r, y - r, x + r, y + r), outline=C(b), width=5) if pat % 3 == 0 else d.rectangle((x - r, y - r, x + r, y + r), outline=C(b), width=5) if pat % 3 == 1 else d.line((x - r, y + r, x + r, y - r), fill=C(b), width=6)]
        d.rectangle((0, h * .50, w, h * .60), fill=C('#f6f3ea')); d.rectangle((0, h * .58, w, h * .595), fill=C(b)); y = h * .635
        for l in wrap(d, head, font('besley', h * .085), w * .86): d.text((w * .07, y), l, font=font('besley', h * .085), fill=INK); y += h * .098
        d.text((w * .07, y + h * .035), sub, font=font('sans6', h * .040), fill=C(a)); d.text((w * .07, h * .515), 'GED practice', font=font('sans6', h * .046), fill=C(a))
    return go
def page_math(d, w, h, im):
    im.paste((248, 246, 239), (0, 0, w, h)); d.text((w * .10, h * .06), 'Area and perimeter', font=font('besley', h * .038), fill=C('#35597f')); f = font('sans', h * .0225); y = h * .125
    y = para(d, w * .10, y, 'A garden bed is 12 feet long and 4 feet wide. Boards for the edge are sold in 8-foot lengths.', f, w * .80, INK, h * .031) + h * .02; d.rectangle((w * .16, y, w * .80, y + h * .16), outline=INK, width=3, fill=(226, 236, 220)); d.text((w * .48, y + h * .165), '12 ft', font=f, fill=INK, anchor='ma'); d.text((w * .82, y + h * .08), '4 ft', font=f, fill=INK, anchor='lm'); y += h * .22
    for i, t in enumerate(('What is the area of the bed?', 'What is the distance around it?', 'How many boards must you buy?', 'Soil is 1 foot deep. How many cubic feet do you need?')): y = para(d, w * .15, y, t, f, w * .74, INK, h * .031); d.text((w * .10, y - h * .031), str(i + 1), font=font('sans6', h * .0225), fill=C('#35597f')) if d.textlength(t, font=f) < w * .74 else d.text((w * .10, y - h * .062), str(i + 1), font=font('sans6', h * .0225), fill=C('#35597f')); d.line((w * .15, y + h * .042, w * .70, y + h * .042), fill=(150, 150, 150), width=2); (i < 3) and d.text((w * .18, y + h * .006), ('48 sq ft', '32 ft', '4 boards')[i], font=font('hand', h * .026), fill=(60, 64, 88)); y += h * .065
    d.text((w * .10, h * .95), '46', font=f, fill=SOFT)
def page_math2(d, w, h, im):
    im.paste((248, 246, 239), (0, 0, w, h)); f = font('sans', h * .0225); d.rectangle((w * .08, h * .06, w * .90, h * .33), fill=(231, 238, 245)); d.text((w * .12, h * .08), 'Remember', font=font('sans6', h * .026), fill=C('#35597f')); y = h * .125
    for t in ('Area of a rectangle = length × width', 'Perimeter = 2 × length + 2 × width', 'Volume of a box = length × width × height'): d.text((w * .12, y), t, font=f, fill=INK); y += h * .046
    gx, gy, gw = w * .14, h * .40, w * .66
    for i in range(11): d.line((gx + gw * i / 10, gy, gx + gw * i / 10, gy + gw), fill=(178, 190, 202), width=1); d.line((gx, gy + gw * i / 10, gx + gw, gy + gw * i / 10), fill=(178, 190, 202), width=1)
    d.line((gx + gw * .5, gy, gx + gw * .5, gy + gw), fill=INK, width=3); d.line((gx, gy + gw * .5, gx + gw, gy + gw * .5), fill=INK, width=3); d.line((gx + gw * .1, gy + gw * .9, gx + gw * .8, gy + gw * .2), fill=(60, 64, 100), width=4); [d.ellipse((gx + gw * a - 7, gy + gw * b - 7, gx + gw * a + 7, gy + gw * b + 7), fill=(60, 64, 100)) for a, b in ((.3, .7), (.6, .4))]
    para(d, w * .10, gy + gw + h * .03, 'Draw the line that passes through (−2, −2) and (1, 1). Where does it cross the axes?', f, w * .80, INK, h * .031); d.text((w * .86, h * .95), '47', font=f, fill=SOFT)
def page_read(d, w, h, im):
    im.paste((249, 247, 240), (0, 0, w, h)); d.text((w * .10, h * .06), 'Find the main idea', font=font('besley', h * .038), fill=C('#8a3328')); f = font('besley4', h * .0235); y = para(d, w * .10, h * .125, 'Tomatoes do best when the soil is warm. A plant set out too early sits still for weeks, and a late frost can kill it in one night. Gardeners who wait lose nothing: the plants that go in later soon catch up.', f, w * .80, INK, h * .034) + h * .03; [d.rectangle((w * .10, h * .125 + h * .034 * k, w * (.90 if k < 6 else .5), h * .125 + h * .034 * k + h * .030), outline=None) for k in range(1)]
    f = font('sans', h * .0225); d.text((w * .10, y), 'Which sentence says it best?', font=font('sans6', h * .0225), fill=INK); y += h * .045
    for i, t in enumerate(('Frost is a danger to gardens.', 'It pays to wait for warm soil.', 'Tomatoes need a great deal of water.')): d.ellipse((w * .11, y + 3, w * .11 + h * .022, y + 3 + h * .022), outline=INK, width=2, fill=(60, 64, 88) if i == 1 else None); d.text((w * .17, y), t, font=f, fill=INK); y += h * .043
    y += h * .02; y = para(d, w * .10, y, 'Now write one sentence of your own that agrees with the writer.', font('sans6', h * .0225), w * .8, INK, h * .031) + h * .02
    for i in range(5): d.line((w * .10, y + h * .045 * (i + 1), w * .90, y + h * .045 * (i + 1)), fill=(160, 170, 185), width=2)
    d.text((w * .11, y + h * .040), 'If you plant too early', font=font('hand', h * .025), fill=(60, 64, 88), anchor='ls'); d.text((w * .11, y + h * .085), 'you just plant twice.', font=font('hand', h * .025), fill=(60, 64, 88), anchor='ls')
def calc_face(d, w, h, im):
    im.paste((36, 42, 54), (0, 0, w, h)); d.rounded_rectangle((w * .04, h * .06, w * .96, h * .30), 6, fill=(16, 18, 20)); d.rectangle((w * .09, h * .085, w * .91, h * .275), fill=(158, 172, 150)); d.text((w * .12, h * .10), '12×4', font=font('sans', h * .060), fill=(30, 36, 32)); d.text((w * .88, h * .262), '48', font=font('sans6', h * .070), fill=(30, 36, 32), anchor='rs'); d.rectangle((w * .30, h * .015, w * .70, h * .045), fill=(58, 34, 32))
    for r in range(8):
        for c in range(5): x, y = w * (.5 + (-.0272 + c * .0136) / .072), h * (.5 - (.022 - r * .0132) / .172); d.rectangle((x - w * .07, y - h * .0225, x + w * .07, y + h * .0225), fill=(20, 24, 32))
def binder_label(d, w, h, im):
    im.paste((240, 240, 238), (0, 0, w, h)); d.rounded_rectangle((w * .16, h * .16, w * .84, h * .52), 6, fill=(252, 252, 250), outline=(80, 90, 110), width=3); d.text((w * .5, h * .27), 'Math', font=font('hand', h * .085), fill=(40, 46, 84), anchor='mm'); d.text((w * .5, h * .41), 'homework + notes', font=font('hand', h * .042), fill=(40, 46, 84), anchor='mm'); g = random.Random(6)
    for _ in range(5): x, y = g.uniform(.15, .85) * w, g.uniform(.6, .92) * h; [d.arc((x - r, y - r, x + r, y + r), 0, 330, fill=(70, 78, 120), width=2) for r in (8, 14, 20)]
def notes(lines, seed):
    def go(d, w, h, im):
        im.paste((250, 248, 240), (0, 0, w, h)); g = random.Random(seed); st = h * .0365; k = int((h * .92 - h * .10) / st); [d.line((0, h * .10 + i * st, w, h * .10 + i * st), fill=(172, 196, 220), width=2) for i in range(k + 1)]; d.line((w * .13, 0, w * .13, h), fill=(224, 150, 150), width=2); [d.ellipse((w * .045 - 7, h * y - 7, w * .045 + 7, h * y + 7), fill=(120, 116, 108)) for y in (.12, .5, .88)]
        for i, l in enumerate(lines): d.text((w * .15 + g.uniform(0, 8), h * .10 + (i + 1) * st - 4), l, font=font('hand', h * .026), fill=(62, 66, 92), anchor='ls')
    return go
def lesson_screen(d, w, h, im):
    im.paste(C('#f3f5f4'), (0, 0, w, h)); d.rectangle((0, 0, w, h * .10), fill=C('#2f5a4c')); d.text((w * .03, h * .05), 'Today’s lesson', font=font('sans6', h * .046), fill=C('#f3ecd8'), anchor='lm'); d.text((w * .05, h * .15), 'How much lumber?', font=font('besley', h * .080), fill=INK); f = font('sans', h * .042)
    para(d, w * .05, h * .32, 'A garden bed is 12 feet long and 4 feet wide. How many feet of board go around it?', f, w * .42, C('#33393b'), h * .060)
    x0, y0, x1, y1 = w * .54, h * .22, w * .93, h * .52; d.rectangle((x0, y0, x1, y1), fill=C('#cfe0c2'), outline=C('#7a5a34'), width=9); d.text(((x0 + x1) / 2, y1 + h * .015), '12 ft', font=f, fill=INK, anchor='ma'); d.text((x1 + w * .010, (y0 + y1) / 2), '4 ft', font=f, fill=INK, anchor='lm')
    for t, x, y, c in (('12 + 12 = 24', .07, .64, '#1c2c68'), ('4 + 4 = 8', .07, .76, '#1c2c68'), ('24 + 8 = 32 ft', .40, .70, '#b02620')): d.text((w * x, h * y), t, font=font('hand', h * .075), fill=C(c), stroke_width=1, stroke_fill=C(c))
    d.arc((w * .385, h * .665, w * .725, h * .86), 10, 368, fill=C('#b02620'), width=5)
    for i in range(6): d.ellipse((w * (.80 + i * .030), h * .925, w * (.80 + i * .030) + h * .035, h * .96), fill=C(('#1c2c68', '#b02620', '#146042', '#e2b94f', '#565b5e', '#aebbb7')[i]))

# ---------- small print ----------
def vest_art(d, w, h, im):
    im.paste((206, 224, 44), (0, 0, w, h)); g = random.Random(2)
    for y in range(0, h, 3): d.line((0, y, w, y), fill=(198 + g.randint(-3, 3), 217 + g.randint(-3, 3), 40), width=1)
    for a, b in ((.52, .61), (.74, .83)): d.rectangle((0, h * a, w, h * b), fill=(236, 108, 38)); d.rectangle((0, h * (a + .017), w, h * (b - .017)), fill=(206, 208, 204))
    d.rectangle((w * .46, 0, w * .72, h * .52), fill=(236, 108, 38)); d.rectangle((w * .50, 0, w * .68, h * .52), fill=(206, 208, 204)); d.rectangle((0, 0, w * .035, h), fill=(44, 46, 44)); d.rectangle((w * .965, 0, w, h * .44), fill=(44, 46, 44)); d.rectangle((0, h * .985, w, h), fill=(44, 46, 44))
def sani(d, w, h, im): im.paste((236, 243, 246), (0, 0, w, h)); d.rectangle((0, h * .72, w, h), fill=C('#2b7a9b')); d.text((w / 2, h * .26), 'Hand sanitizer', font=font('sans6', h * .20), fill=C('#1d566e'), anchor='mm'); d.text((w / 2, h * .53), 'kills germs, dries fast', font=font('sans', h * .12), fill=C('#1d566e'), anchor='mm')
def tissue_art(d, w, h, im):
    im.paste(C('#8fb7c4'), (0, 0, w, h)); g = random.Random(8)
    for _ in range(26): x, y, r = g.uniform(0, w), g.uniform(0, h), g.uniform(.05, .16) * h; d.ellipse((x - r, y - r, x + r, y + r), fill=C(g.choice(('#a9cad3', '#f0ead8', '#7aa5b4', '#dfe9e6'))))
def drawer(d, w, h, im): im.paste((246, 243, 232), (0, 0, w, h)); d.text((w / 2, h / 2), 'Math A–M', font=font('hand', h * .42), fill=(40, 44, 70), anchor='mm')
def ext_label(d, w, h, im):
    im.paste((238, 236, 228), (0, 0, w, h)); d.rectangle((0, 0, w, h * .24), fill=(150, 26, 22)); d.text((w / 2, h * .12), 'FIRE EXTINGUISHER', font=font('sans6', h * .115), fill=(250, 246, 238), anchor='mm')
    for i, t in enumerate(('Pull the pin', 'Aim at the base of the fire', 'Squeeze the handle', 'Sweep from side to side')): d.text((w * .10, h * (.32 + i * .155)), t, font=font('sans6', h * .098), fill=INK)
def exit_art(d, w, h, im): im.paste((236, 238, 234), (0, 0, w, h)); d.text((w / 2, h / 2), 'EXIT', font=font('sans6', h * .74), fill=(196, 26, 20), anchor='mm', stroke_width=5, stroke_fill=(196, 26, 20))
def flyer(head, bg, ink, body, big=.095):
    def go(d, w, h, im):
        im.paste(C(bg), (0, 0, w, h)); y = h * .07
        for l in wrap(d, head, font('besley', h * big), w * .84): d.text((w * .08, y), l, font=font('besley', h * big), fill=C(ink)); y += h * big * 1.12
        d.rectangle((w * .08, y + h * .040, w * .34, y + h * .050), fill=C(ink)); y += h * .090; f = font('sans', h * .050)
        for t in body: y = para(d, w * .08, y, t, f, w * .84, C('#26282a'), h * .064) + h * .026
    return go
FLY = [('Garden', '#d3e6c8', '#1f4a2c', ('Water early, before the sun is high.', 'Label every row.', 'Put the tools back clean.')),
       ('Army JROTC', '#f3d2c2', '#4a1f17', ('The mission: “to motivate young people to become better citizens.”',)),
       ('Forklift safety', '#f6de96', '#3c2a08', ('Walk around the truck first.', 'Wear the seat belt.', 'Look before you back up.', 'Keep the load low.')),
       ('GED', '#fbf8ee', '#1c1a19', ('Four tests:', 'Language arts', 'Mathematics', 'Science', 'Social studies')),
       ('Building construction', '#dbe4f1', '#1d2c44', ('Board feet =', 'inches thick × inches wide × feet long ÷ 12',)),
       ('Automotive', '#f6f2e6', '#7a2a1e', ('Before you lift a car:', 'chock the wheels,', 'find the lift points,', 'keep everyone clear.'))]
def mission_page(text, s):
    def go(d, w, h, im):
        im.paste(C('#fdf9ec'), (0, 0, w, h)); f = font('sans', s); L = wrap(d, text, f, w * .86); st = s * 1.30; y = (h - st * len(L)) / 2 - s * .06
        for l in L: d.text((w * .07, y), l, font=f, fill=INK); y += st
    return go
MISSION = ('It is still the school’s motto.', 'The students have changed, from mill and farm workers to veterans to teenagers starting over.', 'The offer has not: come and live here a while, work hard, and begin again.')
def papers():
    S = Sheet('today papers'); A = S.add
    for k, h, s, a, b, p in (('gedmath', 'Mathematical reasoning', 'Lessons and exercises', '#2c5b86', '#e2b94f', 3), ('gedread', 'Reading and writing', 'Lessons and exercises', '#8a3328', '#e9c9a0', 5), ('gedsci', 'Science', 'Lessons and exercises', '#2f6d50', '#bcd6a2', 7), ('gedsoc', 'Social studies', 'Lessons and exercises', '#6a4a80', '#d8b6c8', 9)): A(k, 300, 390, ged_cover(h, s, a, b, p))
    A('flabel', 168, 60, drawer); A('sani', 230, 96, sani); A('exit', 240, 110, exit_art)
    A('pmath', 440, 584, page_math); A('pmath2', 440, 584, page_math2); A('pread', 440, 584, page_read)
    A('nline1', 340, 440, notes(('The offer', '', 'She opened a school', 'for people who had', 'missed theirs.', '', 'Say it. Show it.', 'Explain it.', 'Close it.'), 3)); A('ext', 260, 146, ext_label)
    A('nline2', 440, 570, notes(('Boards for the bed', '', '12 + 12 + 4 + 4 = 32 ft', '32 ÷ 8 = 4 boards', '', 'Soil', '12 × 4 × 1 = 48 cu ft', '', 'Ask: how deep is it', 'really?'), 5)); A('blabel', 300, 388, binder_label); A('vest', 300, 560, vest_art); A('calc', 180, 430, calc_face); A('tissue', 340, 120, tissue_art)
    for i, (a, b, c, t) in enumerate(FLY): A(f'fly{i}', 320, 416, flyer(a, b, c, t))
    return S
def boards():
    S = Sheet('today cards')
    for i, c in enumerate(CARDS): S.add(f'card{i}', 660, 484, card(*c))
    for i, t in enumerate(MISSION): S.add(f'mission{i}', 660, 470, mission_page(t, 82 if i == 0 else 54))
    S.add('lesson', 1000, 565, lesson_screen); return S
