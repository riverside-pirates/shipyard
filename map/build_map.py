"""Build site/overworld.json: a tile map of the RHS campus, the level nodes, and the paths between them.

Inputs:  map/osm-rhs.json  campus features from OpenStreetMap (ODbL)
         map/levels.json   the level design, edited by hand: nodes, links, labels
         labels.json       a node's "label" must be a label defined here
Run:     python map/build_map.py          (add --ascii to print the grid)
Stdlib only. Fails loudly if the level design is broken (unknown label, dangling link, unreachable node).
"""
import heapq, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TILE, MARGIN = 5.0, 25                       # metres per tile; metres of woods kept around the boundary
LAT0, LON0 = 36.0622, -78.9433
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110574
SCHOOL = 29558964                            # OSM way: the school grounds
MIN_BUILDING_M2 = 200                        # smaller footprints are trailers and huts
MIN_TRAILER_M2 = 60                          # below this: sheds and dugouts, not drawn
# What a path pays to enter a tile, so routes follow roads and walkways and avoid roofs and woods.
COST = {"r": 1, "w": 1, "p": 1, ".": 3, "g": 5, "c": 5, "t": 5, "s": 8, "B": 15, "T": 15, "f": 25, "W": 40}
TURN = 2                                     # keeps paths in straight runs instead of staircases

osm = json.loads((ROOT / "map/osm-rhs.json").read_text())["elements"]
nodes = {e["id"]: ((e["lon"] - LON0) * KX, (e["lat"] - LAT0) * KY) for e in osm if e["type"] == "node"}
ways = {e["id"]: e for e in osm if e["type"] == "way"}
pts = lambda w: [nodes[n] for n in w["nodes"] if n in nodes]
tags = lambda w: w.get("tags", {})


def inside(poly, x, y):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def area(p):
    return abs(sum(a1 * b2 - a2 * b1 for (a1, b1), (a2, b2) in zip(p, p[1:] + p[:1]))) / 2


school = pts(ways[SCHOOL])
x0 = min(p[0] for p in school) - MARGIN; x1 = max(p[0] for p in school) + MARGIN
y0 = min(p[1] for p in school) - MARGIN; y1 = max(p[1] for p in school) + MARGIN
W, H = math.ceil((x1 - x0) / TILE), math.ceil((y1 - y0) / TILE)
centre = lambda i, j: (x0 + (i + .5) * TILE, y0 + (H - 1 - j + .5) * TILE)      # row 0 is north
cells = [(i, j) for j in range(H) for i in range(W)]
campus = {c for c in cells if inside(school, *centre(*c))}
grid = [["." if (i, j) in campus else "f" for i in range(W)] for j in range(H)]


def fill(poly, ch, keep=""):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    for i, j in cells:
        x, y = centre(i, j)
        if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys) and grid[j][i] not in keep and inside(poly, x, y):
            grid[j][i] = ch


def line(poly, ch, keep="", campus_only=True):
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / (TILE / 2)))
        for k in range(n + 1):
            i = int((ax + (bx - ax) * k / n - x0) / TILE); j = H - 1 - int((ay + (by - ay) * k / n - y0) / TILE)
            if 0 <= i < W and 0 <= j < H and grid[j][i] not in keep and ((i, j) in campus or not campus_only):
                grid[j][i] = ch


def box(poly, ch):
    """Tennis courts and trailers are narrower than three tiles and rasterize ragged, so paint their bounding box."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    for i in range(round((min(xs) - x0) / TILE), round((max(xs) - x0) / TILE)):
        for j in range(H - round((max(ys) - y0) / TILE), H - round((min(ys) - y0) / TILE)):
            grid[j][i] = ch


closed = [w for w in ways.values() if w["nodes"][0] == w["nodes"][-1]]
# Painted in order; later layers cover earlier ones.
for w in closed:
    if tags(w).get("amenity") == "parking": fill(pts(w), "p")
for w in closed:
    if tags(w).get("leisure") == "pitch": box(pts(w), "c") if tags(w).get("sport") == "tennis" else fill(pts(w), "g")
for rel in (e for e in osm if e["type"] == "relation" and tags(e).get("leisure") == "track"):
    ring = {r: pts(ways[m["ref"]]) for m in rel["members"] for r in [m["role"]] if m["ref"] in ways}
    for i, j in cells:
        if inside(ring["outer"], *centre(i, j)) and not inside(ring["inner"], *centre(i, j)): grid[j][i] = "t"
for w in ways.values():
    h = tags(w).get("highway")
    if h == "tertiary": line(pts(w), "r", campus_only=False)
    elif h == "service": line(pts(w), "r", keep="p")
for w in ways.values():
    if tags(w).get("highway") in ("footway", "path", "pedestrian", "steps"): line(pts(w), "w", keep="prgct")
for w in closed:
    if tags(w).get("leisure") == "bleachers": fill(pts(w), "s")
for w in closed:
    p = pts(w)
    if "building" in tags(w) and inside(school, sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)):
        if area(p) >= MIN_BUILDING_M2: fill(p, "B")
        elif area(p) >= MIN_TRAILER_M2: box(p, "T")

design = json.loads((ROOT / "map/levels.json").read_text())
for cx, cy, rx, ry in design.get("water", []):          # features OSM lacks, as tile ellipses
    for i, j in cells:
        if ((i - cx) / rx) ** 2 + ((j - cy) / ry) ** 2 <= 1: grid[j][i] = "W"

# ---- level design checks -------------------------------------------------------------------------------
labels = {l["name"]: l["description"] for group in json.loads((ROOT / "labels.json").read_text()).values() for l in group}
by_id = {n["id"]: n for n in design["nodes"]}
assert len(by_id) == len(design["nodes"]), "duplicate node id"
assert design["start"] in by_id, "start is not a node"
for n in design["nodes"]:
    assert 0 <= n["at"][0] < W and 0 <= n["at"][1] < H, f"{n['id']}: off the map"
    assert n.get("label") is None or n["label"] in labels, f"{n['id']}: label {n['label']!r} is not in labels.json"
for a, b in design["links"]:
    assert a in by_id and b in by_id, f"link {a}-{b} names a missing node"
seen, todo = {design["start"]}, [design["start"]]
while todo:
    u = todo.pop()
    for a, b in design["links"]:
        for v in ((b,) if a == u else (a,) if b == u else ()):
            if v not in seen: seen.add(v); todo.append(v)
assert seen == set(by_id), f"unreachable from start: {sorted(set(by_id) - seen)}"


def route(a, b):
    """Cheapest tile path a -> b (Dijkstra over tile + heading, so turns cost extra)."""
    best, prev, pq = {(a, None): 0}, {}, [(0, a, None)]
    while pq:
        d, u, hd = heapq.heappop(pq)
        if u == b: break
        if d > best[(u, hd)]: continue
        for step in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v = (u[0] + step[0], u[1] + step[1])
            if 0 <= v[0] < W and 0 <= v[1] < H:
                nd = d + COST[grid[v[1]][v[0]]] + (TURN if hd not in (None, step) else 0)
                if nd < best.get((v, step), 1e9):
                    best[(v, step)] = nd; prev[(v, step)] = (u, hd); heapq.heappush(pq, (nd, v, step))
    path, key = [], (u, hd)
    while key in prev: path.append(key[0]); key = prev[key]
    return [list(a)] + [list(p) for p in reversed(path)]


out = {
    "credit": "Map data © OpenStreetMap contributors (ODbL)",
    "w": W, "h": H, "rows": ["".join(r) for r in grid], "start": design["start"],
    "nodes": [{"id": n["id"], "name": n["name"], "x": n["at"][0], "y": n["at"][1], "label": n.get("label"),
               "blurb": labels.get(n.get("label"))} for n in design["nodes"]],
    "links": [{"a": a, "b": b, "path": route(tuple(by_id[a]["at"]), tuple(by_id[b]["at"]))} for a, b in design["links"]],
}
(ROOT / "site/overworld.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
print(f"wrote site/overworld.json: {W}x{H} tiles, {len(out['nodes'])} nodes, {len(out['links'])} links")
if "--ascii" in sys.argv:
    for n in design["nodes"]: grid[n["at"][1]][n["at"][0]] = "@"
    print("\n".join("".join(r) for r in grid))
