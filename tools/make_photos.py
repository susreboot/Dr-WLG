"""Resize source photographs into assets/photos and write js/photos.js with their credits.
Usage: python make_photos.py SOURCE_DIR [ROOM]   (needs Pillow)
With ROOM it makes only the pictures listed in tools/photos/ROOM.json and writes js/photos/ROOM.js; everything else stays as it is.
A source file is named after its key, for example SOURCE_DIR/dial.jpg. Photos that are not there are left out,
and the museum simply hangs the ones it has."""
import json, os, sys
from PIL import Image, ImageChops, ImageFilter, ImageOps
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WM, LOC = 'https://commons.wikimedia.org/wiki/File:', 'https://www.loc.gov/item/'
PD, SCHOOL = 'Public domain', '© Wil Lou Gray Opportunity School. Used with permission'
HIGH = 'Photographs in the Carol M. Highsmith Archive, Library of Congress. No known restrictions on publication'
P = [  # key, kind, date, caption, alt, by, licence, url
 ('grayLate','then','Undated','Painted portrait of Dr. Wil Lou Gray.','Historical portrait of educator Wil Lou Gray of Laurens, South Carolina.','Artist not named; from the school’s website',SCHOOL,'https://willougray.org/'),
 ('lesson','then','Undated','A lesson for grown-ups. From the school’s “100 years” collection.','Archival black-and-white photograph of adult students of various ages seated at wooden school desks with a chalkboard recommending milk.','Photographer not recorded; from the school’s website',SCHOOL,'https://willougray.org/'),
 ('names','then','Undated','Writing their names. From the school’s “100 years” collection.','Archival photograph of two young men practicing writing their names in chalk on a classroom blackboard.','Photographer not recorded; from the school’s website',SCHOOL,'https://willougray.org/'),
 ('sewing','then','Undated','At the sewing machines. From the school’s “100 years” collection.','Seven young men gather round two Singer sewing machines','Photographer not recorded; from the school’s website',SCHOOL,'https://willougray.org/'),
 ('gray1903','then','1903','Wil Lou Gray at Columbia College.','Studio portrait of Wil Lou Gray as a young woman in 1903','Photographer unknown',PD,WM+'Wil_Lou_Gray.jpg'),
 ('laurensCourt','then','1890 to 1910','Court house and Confederate monument, Laurens. Wittemann Collection.','A crowd in front of the domed courthouse in Laurens, South Carolina, around 1900','Library of Congress, Prints and Photographs Division','Published before 1931, public domain in the United States',LOC+'93510648/'),
 ('laurensNow','now','2019','Downtown Laurens.','The downtown welcome sign in Laurens, South Carolina','Gpeytoncrowder','CC BY-SA 4.0',WM+'Laurenssc.jpg'),
 ('laurensAir','then','1941','Laurens from the air, November 13, 1941.','Aerial photograph of the town of Laurens with its square and brick commercial buildings','National Archives',PD,WM+'South_Carolina_-_Laurens_-_NARA_-_68148879_(cropped).jpg'),
 ('dial','then','1918 or 1919','Senator Nathaniel B. Dial.','Portrait of Senator Nathaniel Barksdale Dial in a dark suit','Harris & Ewing, Library of Congress','No known restrictions on publication',LOC+'2016869953/'),
 ('oneRoom','now','2017','Possom Trot School, Gaffney, South Carolina, built 1880.','A small white one-room wooden schoolhouse','Carol M. Highsmith',HIGH,LOC+'2018647450/'),
 ('tamassee','now','2009','The Blue Ridge at Tamassee.','Blue Ridge mountains rising behind fields at Tamassee, South Carolina','Sbaoconee','CC BY-SA 3.0',WM+'Blue_Ridge_Mountains_at_Tamassee,_South_Carolina.jpg'),
 ('tamasseeHouse','then','After 1933','“Tamassee,” a house in Oconee County. Historic American Buildings Survey SC-284.','A white two-storey frame farmhouse with a wide latticed porch','Historic American Buildings Survey, Library of Congress','No known restrictions on U.S. Government images',LOC+'sc0312/'),
 ('cora','then','1913','Cora Wilson Stewart, founder of the Moonlight Schools.','Portrait of Cora Wilson Stewart','Harris & Ewing, Library of Congress','No known restrictions on publication',LOC+'2016864970/'),
 ('clemson','now','2017','Tillman Hall, Clemson University.','A red brick hall with a tall clock tower at Clemson University','Carol M. Highsmith',HIGH,LOC+'2017880058/'),
 ('voorheesThen','then','1910','A building of the Voorhees Industrial School.','Historic photograph of a brick academic building at Voorhees in Denmark, South Carolina, site of Opportunity School programs from 1934 to 1937.','From a book edited by Hartshorn and Penniman, 1910',PD,WM+'Voorhees_Industrial_School.jpg'),
 ('voorheesNow','now','2025','The entrance to Voorhees University.','A blue and white sign for Voorhees University beside a lawn and flowering shrubs','HBCU Collection','CC BY 4.0',WM+'VoorheesUniversity-1.jpg'),
 ('wright','then','1894','Elizabeth Evelyn Wright.','Archival portrait of Elizabeth Evelyn Wright, founder of the Denmark Industrial School (now Voorhees University).','Photographer unknown',PD,WM+'ElizabethEvelynWright.jpg'),
 ('baseThen','then','1940s','Columbia Army Air Base.','Columbia Army Air Base in the 1940s','To be credited','To be confirmed','https://willougray.org/'),
 ('baseNow','now','2006','Columbia Metropolitan Airport from the air.','Satellite view of the runways of Columbia Metropolitan Airport','U.S. Geological Survey',PD,WM+'Columbia_Metropolitan_Airport_-_South_Carolina.jpg'),
 ('stateThen','then','About 1861','The new State House, drawn by Henry Kirke Brown.','A drawing of the South Carolina State House as it was planned, with a tall tower','Library of Congress, Prints and Photographs Division','No known restrictions on publication',LOC+'2011648391/'),
 ('stateNow','now','2013','South Carolina State House.','The domed South Carolina State House and its grounds from above','HaloMasterMind','CC BY-SA 3.0',WM+'South_Carolina_State_House.JPG'),
 ('campusNow','now','2010s','The campus in West Columbia.','Pale one-storey school buildings with green metal roofs','The school’s website',SCHOOL,'https://willougray.org/'),
]
CROP = {  # left, top, right, bottom as shares: trims film edges and mounts
'dial': (.22, .10, .93, .90), 'cora': (.078, .063, .925, .95), 'tamasseeHouse': (.03, .055, .955, .94), 'laurensCourt': (.012, .02, .985, .975), 'stateThen': (.02, .03, .97, .885), 'voorheesThen': (.012, .02, .985, .985)}
GREY = {'names', 'laurensAir'}   # toned or tinted scans of black-and-white prints
def ready(im, key, size=2048):
    """A print worth framing: trimmed, evenly lit, crisp, and black-and-white pictures in one warm tone. Nothing in the picture is redrawn."""
    im = ImageOps.exif_transpose(im); im = im.convert('RGB') if im.mode != 'L' else im.convert('RGB'); w, h = im.size
    if key in CROP: l, t, r, b = CROP[key]; im = im.crop((round(l * w), round(t * h), round(r * w), round(b * h)))
    k = size / max(im.size); k = min(k, 2) if k > 1 else k; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = im.resize((64, 64)).convert('YCbCr').split(); grey = all(max(abs(v - q) for v, q in zip(ch.getextrema(), (sum(ch.get_flattened_data()) / 4096,) * 2)) < 9 for ch in c[1:])
    grey = grey or key in GREY
    if grey: y = ImageOps.autocontrast(im.convert('L'), cutoff=(.4, .25)); y = y.filter(ImageFilter.UnsharpMask(60, 16, 0)); im = ImageOps.colorize(y, (20, 17, 15), (248, 243, 232), (133, 125, 114))
    return im.filter(ImageFilter.UnsharpMask(1.3, 70 if k < 1 else 110, 2)), grey
WHAT = {}
src, room, out = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, {}
if room:   # a list of {key, kind, date, caption, alt, by, license, url, crop?: [l, t, r, b], grey?: true, what?: 'Historic map'}
    L = json.load(open(f'{ROOT}/tools/photos/{room}.json')); P = [tuple(q[k] for k in 'key kind date caption alt by license url'.split()) for q in L]
    CROP.update({q['key']: q['crop'] for q in L if q.get('crop')}); WHAT = {q['key']: q['what'] for q in L if q.get('what')}; GREY |= {q['key'] for q in L if q.get('grey')}
os.makedirs(f'{ROOT}/assets/photos', exist_ok=True)
for key, kind, date, caption, alt, by, licence, url in P:
    f = next((f'{src}/{key}.{e}' for e in ('tif', 'jpg', 'jpeg', 'png', 'JPG', 'webp', 'img') if os.path.exists(f'{src}/{key}.{e}')), None)
    if not f: print('missing', key); continue
    im, grey = ready(Image.open(f), key); im.save(f'{ROOT}/assets/photos/{key}.jpg', quality=86, optimize=True, progressive=True); print(key, im.size, 'black and white' if grey else 'colour')
    out[key] = dict(what=WHAT[key], **{}) if key in WHAT else {}; out[key] |= dict(file=f'assets/photos/{key}.jpg', kind=kind, date=date, caption=caption, alt=alt, by=by, license=licence, url=url)
where = f'js/photos/{room or "first"}.js'
open(f'{ROOT}/{where}', 'w').write('// Written by tools/make_photos.py\nexport default ' + json.dumps(out, indent=1, ensure_ascii=False) + ';\n')
print(len(out), 'photos')
