# Campus map

The map view (`site/overworld.html`) is the RHS campus drawn as a game overworld. Three files make it:

- `osm-rhs.json`: campus footprints from OpenStreetMap (buildings, fields, courts, lots, roads, walkways). Don't edit.
- `levels.json`: the level design. Edit this.
- `build_map.py`: turns both into `site/overworld.json` (5 m tiles, north up) and routes a trail along roads and walkways for every link.

## Edit the level design

```
python map/build_map.py
python -m http.server -d site 8000      # then open http://localhost:8000/overworld.html?edit
```

With `?edit` on the address, click anywhere on the map to read that tile's `[x, y]`.

In `levels.json`:

- `nodes`: one per stop. `at` is its tile. `name` is what students see. `label` is optional: a stop with a label holds every idea carrying that GitHub label. It must be a label in `labels.json`, or the build fails.
- `links`: pairs of stop ids joined by a trail. Arrow keys follow links, so a stop needs at least one.
- `start`: where the pirate begins. Ideas that match no stop's label show up here.
- `water`: ponds OpenStreetMap lacks, as `[x, y, x-radius, y-radius]` in tiles.

The build stops with a message if a link names a missing stop, a stop is off the map, or a stop can't be reached from `start`.

## Sources

- Map data © OpenStreetMap contributors, ODbL (https://www.openstreetmap.org/copyright): a small extract from the OSM API, trimmed to campus features.
- Outdoor stops and the pond were placed by eye from NC OneMap orthoimagery (public). No imagery is stored here.
- Indoor stops follow a 2012 DPS floor plan (https://ncsodurhamregional.weebly.com/uploads/8/5/7/3/8573288/riverside-map-2_orig.jpg), turned so its right edge is north. It labels the lower halls F to I; they are E to H today, paired E under A through H under D (the teacher believes this is right). Its trailer groups match the small footprints west and east of the halls. Not stored here.
