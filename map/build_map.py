"""Rasterize map/osm-rhs.json (OpenStreetMap, ODbL) into map/campus.json, a tile grid.
Run: python map/build_map.py   Prints an ASCII preview. Stdlib only."""
import json, math
from pathlib import Path

HERE = Path(__file__).parent
TILE = 5.0          # metres per tile
MARGIN = 25         # metres around the school boundary
LAT0, LON0 = 36.0622, -78.9433
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110574

# char -> (name, colour). Later in LEGEND order = drawn on top.
LEGEND = {".": ("grass", "#8fd16a"), "f": ("woods", "#2f7d3a"), "p": ("parking", "#8a8f98"),
          "t": ("track", "#c0603a"), "g": ("pitch", "#5fb04a"), "r": ("road", "#4b4f56"),
          "w": ("walkway", "#d8cfae"), "s": ("bleachers", "#b8a37a"), "H": ("off-campus building", "#b9a7a0"),
          "B": ("campus building", "#c0392b"), "o": ("outside campus", "#6aa84f")}
ORDER = ".fptgrwsHB"

d = json.loads((HERE / "osm-rhs.json").read_text())["elements"]
nodes = {e["id"]: (( e["lon"] - LON0) * KX, (e["lat"] - LAT0) * KY) for e in d if e["type"] == "node"}
ways = {e["id"]: e for e in d if e["type"] == "way"}
pts = lambda w: [nodes[n] for n in w["nodes"] if n in nodes]


def inside(poly, x, y):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


school = pts(ways[29558964])
x0 = min(p[0] for p in school) - MARGIN; x1 = max(p[0] for p in school) + MARGIN
y0 = min(p[1] for p in school) - MARGIN; y1 = max(p[1] for p in school) + MARGIN
W, H = math.ceil((x1 - x0) / TILE), math.ceil((y1 - y0) / TILE)
grid = [["." for _ in range(W)] for _ in range(H)]          # row 0 = north
tile = lambda x, y: (int((x - x0) / TILE), H - 1 - int((y - y0) / TILE))
centre = lambda i, j: (x0 + (i + .5) * TILE, y0 + (H - 1 - j + .5) * TILE)


def fill(poly, ch, only=None):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    for j in range(H):
        for i in range(W):
            x, y = centre(i, j)
            if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys) and inside(poly, x, y):
                if only is None or ORDER.index(ch) >= ORDER.index(grid[j][i]):
                    grid[j][i] = ch


def line(poly, ch):
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / (TILE / 2)))
        for k in range(n + 1):
            i, j = tile(ax + (bx - ax) * k / n, ay + (by - ay) * k / n)
            if 0 <= i < W and 0 <= j < H and ORDER.index(ch) >= ORDER.index(grid[j][i]):
                grid[j][i] = ch


def kind(t):
    if t.get("landuse") == "forest" or t.get("natural") == "wood": return "f"
    if t.get("amenity") == "parking": return "p"
    if t.get("leisure") in ("pitch", "stadium"): return "g"
    if t.get("leisure") == "bleachers": return "s"
    if t.get("leisure") == "track": return "t"
    return None

# areas, low priority first so ORDER wins
for ch in "fptgs":
    for w in ways.values():
        if kind(w.get("tags", {})) == ch and w["nodes"][0] == w["nodes"][-1]:
            fill(pts(w), ch, only=True)
for e in d:                                  # track multipolygon: fill the outer ring
    if e["type"] == "relation" and e.get("tags", {}).get("leisure") == "track":
        for m in e["members"]:
            if m["role"] == "outer" and m["ref"] in ways: fill(pts(ways[m["ref"]]), "t", only=True)
for w in ways.values():
    t = w.get("tags", {}); h = t.get("highway")
    if h in ("service", "residential", "tertiary", "unclassified"): line(pts(w), "r")
    elif h in ("footway", "path", "pedestrian", "steps"): line(pts(w), "w")

buildings = []
for w in sorted((w for w in ways.values() if "building" in w.get("tags", {})), key=lambda w: w["id"]):
    p = pts(w)
    cx, cy = sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)
    on = inside(school, cx, cy)
    fill(p, "B" if on else "H", only=True)
    area = abs(sum(a1 * b2 - a2 * b1 for (a1, b1), (a2, b2) in zip(p, p[1:] + p[:1]))) / 2
    i, j = tile(cx, cy)
    buildings.append({"osm": w["id"], "tile": [i, j], "area_m2": round(area), "on_campus": on})
# mark everything outside the school boundary that is plain grass, so the playable area reads clearly
for j in range(H):
    for i in range(W):
        if grid[j][i] == "." and not inside(school, *centre(i, j)): grid[j][i] = "o"

campus = sorted((b for b in buildings if b["on_campus"]), key=lambda b: -b["area_m2"])
for n, b in enumerate(campus, 1): b["id"] = f"b{n:02d}"
out = {"source": "OpenStreetMap contributors (ODbL), fetched via api.openstreetmap.org; see README",
       "tile_m": TILE, "origin": {"lat": LAT0, "lon": LON0, "x0_m": round(x0), "y0_m": round(y0)},
       "width": W, "height": H, "legend": {k: {"name": v[0], "color": v[1]} for k, v in LEGEND.items()},
       "rows": ["".join(r) for r in grid],
       "buildings": campus + [b for b in buildings if not b["on_campus"]]}
(HERE / "campus.json").write_text(json.dumps(out, indent=1) + "\n")
print(f"{W}x{H} tiles @ {TILE} m; {len(campus)} campus buildings")
print("\n".join(out["rows"]))
