# Dor LeDor

A to-scale timeline of Jewish history beside world history, from Avraham to today, with a map view that plays history forward.

## Run it

The page loads its map files with `fetch`, so it needs to be served, not opened straight from disk:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

### GitHub Pages
In the repository's **Settings → Pages**, choose "Deploy from a branch", pick `main` and the `/ (root)` folder. The site appears at `https://<your-username>.github.io/<repo-name>/`.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app (built from `source/`) |
| `land.json`, `rivers.json`, `lakes.json` | Coastlines, rivers and lakes |
| `borders/*.json` | Outlines of major empires, one file per snapshot year |
| `source/src.html` | Page layout, styles and code |
| `source/data.js` | All events, people, places, eras and mix-ups — edit this to add content |
| `source/build.py` | Combines `src.html` + `data.js` into `index.html` |
| `source/empires.py` | How `borders/` was made from historical-basemaps (needs `shapely`) |

To change content, edit `source/data.js`, then run `python3 build.py` inside `source/`.

## Data and credits

- Coastlines, rivers and lakes: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- Historical borders: derived from [historical-basemaps](https://github.com/aourednik/historical-basemaps) by André Ourednik, licensed under the **GNU GPL v3**. If you publish this repository, the `borders/` files must stay under the GPL v3, with this credit kept.
- Map drawing: [d3](https://d3js.org/), loaded from cdnjs.
- Jewish dates follow the traditional count (Seder Olam); world dates follow historians. See the About tab.
