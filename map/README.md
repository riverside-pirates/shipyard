# RHS campus tilemap

`campus.json` is a 5 m tile grid of Riverside High School (Durham, NC), generated from `osm-rhs.json`. North is up. Each row is a string; the legend maps characters to terrain. `buildings` lists campus buildings as `b01`... (largest first) with their tile and footprint area.

```
python map/build_map.py                 # rebuild campus.json from osm-rhs.json
python -m http.server -d map 8000       # then open http://localhost:8000
```

Source: OpenStreetMap contributors, ODbL (https://www.openstreetmap.org/copyright), fetched from the OSM API for a small bounding box. Buildings are unnamed in OSM, so `b01`... are just IDs; naming them (gym, library, CS lab...) is the next design step. Aerial photos were not used (licensing); OSM footprints are traced from imagery by volunteers.

Known rough spots: the running track isn't filled, the grid is footprints not interiors, and OSM may lag recent construction.
