# Dor LeDor

A to-scale timeline of Jewish history beside world history, from Avraham to today, with a map view that plays history forward.

## Run it

The page loads its map files (`land.json`, `rivers.json`, `lakes.json`, `borders/`) as it runs, so it must be opened from a web server, not by double-clicking the file.

- **Online:** GitHub Pages or Netlify serve it as-is (see below).
- **On your computer:** in this folder run `python3 -m http.server 8000`, then open http://localhost:8000.

### Netlify
Add new site → Import an existing project → GitHub → pick this repo. Leave the build command empty, set the publish directory to `.`, and deploy. Every push to `main` updates the site.

### GitHub Pages
Settings → Pages → Deploy from a branch → `main`, `/ (root)`.

## Files

| File | What it is |
|---|---|
| `index.html` | The app (built from `source/`); loads the map files below |
| `land.json`, `rivers.json`, `lakes.json` | Coastlines, rivers and lakes |
| `borders/*.json` | Outlines of major empires, one file per snapshot year |
| `source/src.html` | Page layout, styles and code |
| `source/data.js` | All events, people, places, eras and mix-ups — edit this to add content |
| `source/build.py` | Combines `src.html` + `data.js` into `index.html` (and an optional one-file `standalone.html`) |
| `source/empires.py` | How `borders/` was made from historical-basemaps (needs `shapely`) |

To change content, edit `source/data.js`, run `python3 build.py` inside `source/`, then commit and push.

## Data and credits

- Coastlines, rivers and lakes: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- Historical borders: derived from [historical-basemaps](https://github.com/aourednik/historical-basemaps) by André Ourednik, licensed under the **GNU GPL v3**. If you publish this repository, the `borders/` files must stay under the GPL v3, with this credit kept.
- Map drawing: [d3](https://d3js.org/), loaded from cdnjs.
- Jewish dates follow the traditional count (Seder Olam); world dates follow historians. See the About tab.
