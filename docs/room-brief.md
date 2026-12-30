# Brief for improving one room

You are improving ONE room of a photorealistic walk-through three.js museum about educator Dr. Wil Lou Gray and the Wil Lou Gray Opportunity School in South Carolina. The rooms need better and more objects, better and more pictures, and photorealistic detail throughout.

START: branch claude/museum-site is checked out; work on and push only to your own branch (named below). Read README.md, tools/rooms/GUIDE.md, your room's script tools/rooms/ROOM.py, tools/rooms/kit.py and your room's block in js/content.js. Run tools/rooms/setup.sh. Then look at the room from at least five places a visitor stands before you change anything.

GOAL
1. Better objects: replace or refine whatever looks simple, plastic, repeated or too clean. Real construction (joints, seams, screws, hems, turned edges), real materials, wear where hands and feet touch, small irregularities, true size. Judge close-ups at half a metre as well as the whole room. No crude stand-ins: leave an object out rather than show a poor one.
2. More objects: fill empty walls, floors, shelves and tables with things that plausibly belonged there in that year, arranged as if people had just left. Not clutter: keep the 1.1 m path clear and leave the main exhibits easy to read.
3. More to discover: add 3 to 5 new clickable exhibits, objects or pictures, each with a short, sourced text in plain words. Keep every existing exhibit id and its meaning: the recorded tour turns the camera to them, so they must stay well framed. Do not add new ids to `shots`.
4. Better and more pictures: add 2 to 4 more real photographs, large and sharp (long side 1500 px or more; smaller only if unique and shown small), in frames that suit the period. Replace weak ones if you find a better one of the same subject.

PICTURE RULES
- Real photographs only, from sources that allow it: Library of Congress, National Archives, Wikimedia Commons, South Carolina libraries, willougray.org / wlgos.sc.gov (pictures of the school itself are used with the school's permission). Record exact title, date, maker, licence and page address. If the rights are unclear, don't use it.
- No generated or altered pictures of people. Don't redraw, colourise or change faces. Never caption a picture as Dr. Gray, the school or the place unless the source says so; if it only shows something similar, say so in the caption.
- If a site refuses automated access, don't work around it: use another source, or list what the user could fetch by hand. Requests to other sites use a generic User-Agent such as MuseumBuilder/1.0 and no personal details.
- Put them in tools/photos/ROOM.json and run: python tools/make_photos.py SOURCE_DIR ROOM   (format in the script). Prefix new photo keys with your room id.

FACT RULES
- docs/tour-script.md is the school's verified script; nothing may contradict it. Every other claim needs a source you opened, listed in your report. Mark re-created objects as reconstructions. No invented documents, names, quotes or dates on any object. Leave out what you cannot support.
- Never mention "Media and digital arts".

TECHNICAL RULES
- Change only: tools/rooms/ROOM.py (and new files tools/rooms/ROOM_*.py), assets/rooms/ROOM/, new files in assets/textures/ (prefixed with your room id unless a kit scan writes them), assets/photos/ROOM*.jpg, tools/photos/ROOM.json, js/photos/ROOM.js and your own room block in js/content.js. Do not edit kit.py, bake.py, other rooms or other js files; if you need that, describe it in your report. Eight other helpers are working on the other rooms at the same time.
- Budget: under 280k triangles, 4 MB for room.glb plus light files, about 70 materials, new textures up to 1k. It must also run on phones.
- Work with quick previews; do the final bake once you are satisfied. Then check in the real page (python3 -m http.server, Chromium with software WebGL): no script errors, every exhibit opens with a good view at 1280x720 and 390x844, nothing floats, pokes through or flickers, doorways and path free, the tour's camera targets well framed.
- Commit and push at each solid stage. Nothing private and no scratch files. No pull request, and don't publish the site.

REPORT with send_message to the session named in your starting message when finished (or if truly blocked): final commit, what was improved and added, new exhibits with their sources, new pictures with licences, size and triangle count, what you checked, what is still weak, and which photographs the user could supply. Work on your own without asking the user questions. You may use a few helpers of your own on this machine, but only one bake at a time.
