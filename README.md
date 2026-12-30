# Dr. Wil Lou Gray Museum

A walk-through museum in the browser about Dr. Wil Lou Gray (1883–1984) and the school she founded, the Wil Lou Gray
Opportunity School in West Columbia, South Carolina. Nine period rooms follow the story from her childhood parlor in Laurens
to a classroom today. A narrator guides the tour, and old photographs dissolve into present ones.

This is an independent tribute. It is not an official site of the school.

## See it

It is a plain static site with no build step. Any web server works:

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000`. GitHub Pages can serve the folder as it is.

Drag to look, click the floor or use the arrow keys (or W A S D) to walk, click an exhibit to open it, or start the guided tour.

## What is where

| Path | Holds |
|---|---|
| `js/content.js` | Every word on screen: rooms, exhibits, timeline, sources |
| `js/main.js`, `js/world.js`, `js/atmosphere.js` | Walking, tour, loading of rooms, light, flames, dust |
| `js/photos.js`, `js/photos`, `assets/photos` | Photographs and their credits (generated, see below) |
| `js/cues.js`, `assets/audio` | Narration with captions, and the sound of each room (generated) |
| `assets/rooms`, `assets/textures` | The rooms with their calculated light, and shared surfaces (generated) |
| `tools` | Scripts that make the generated files |
| `vendor` | three.js and fonts, kept locally |

## Add or replace a photograph

1. Name the picture after its key in the list at the top of `tools/make_photos.py`, for example `gray1903.jpg`.
2. Put it in a folder with the other source pictures and run `python tools/make_photos.py THAT_FOLDER` (needs Pillow).
3. Check the credit and licence in the list. The museum hangs the pictures it has and skips the ones it doesn't.

A picture that had no frame in its room yet also needs that room to be made again (next section).

## How the rooms are made

Each room is a script in `tools/rooms`. It builds the room in Blender at real size, calculates how light bounces through it with
Blender's Cycles renderer, stores that light, and writes a compact model for the browser.

```bash
tools/rooms/setup.sh
```

```bash
tools/rooms/run.sh laurens preview 48
```

```bash
tools/rooms/run.sh laurens bake 24
```

`preview` writes finished stills to `.cache/rooms/out`. `bake` writes `assets/rooms/ROOM` and takes
roughly 10 to 20 minutes on four processor cores. Materials, skies and furniture are downloaded from Poly Haven the first time.
`tools/rooms/GUIDE.md` explains the method and the file format.

## Narration and sound

The narration was written and recorded for the school: `docs/tour-script.md` is the script, `assets/audio/ROOM.mp3` are the recordings,
evened out in loudness. `js/cues.js` holds the second at which each caption starts; the `shots` of each room in `js/content.js` name the
exhibit the camera turns to with each caption (`null` is the whole room, `voorhees:now` holds a then/now pair on one side). `tools/make_ambience.py` makes the background sound of each room from scratch. The music
between the rooms comes from records issued between 1905 and 1920, listed in `assets/audio/music/credits.json`.

## Credits and rights

- Photographs: credited one by one in the museum and in `js/photos.js`. The portrait and campus picture from the school's website
  are used with the school's permission.
- Room materials, skies and scanned furniture: [Poly Haven](https://polyhaven.com), CC0.
- 3D: [three.js](https://threejs.org), MIT.
- The rooms are reconstructions of typical places of their time. They don't copy documented interiors.
- Sources for the history are listed in the museum and in `js/content.js`.
