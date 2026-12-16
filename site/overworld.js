// Map view: the campus as an overworld. Terrain is pixel art on a canvas; every stop is a real <button>.
// Data: overworld.json (built by map/build_map.py) and ideas.json (built by scripts/feed.py).
// All issue text is set with textContent, never innerHTML.
const P = 3;            // logical pixels per tile
const SPEED = 45;       // tiles per second when walking
const SUBMIT = "https://github.com/riverside-pirates/shipyard/issues/new?template=improvement-idea.yml";
const $ = (id) => document.getElementById(id);
const el = (tag, text, cls) => Object.assign(document.createElement(tag), text != null && { textContent: text }, cls && { className: cls });
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

const COLOR = { f: "#1f6e3d", ".": "#74cf50", p: "#b9b3a3", r: "#a39c8b", w: "#ecdfb6", g: "#58ba44", c: "#3f8fbf", t: "#cf6a40", s: "#c9c9d6", B: "#f3f0e6", T: "#d8d1bd", W: "#3d8fe0" };
const PIRATE = ["..kkkkk..", ".kkkwkkk.", "kkkkkkkkk", "..sssss..", "..kksks..", "..sssss..", ".rrwrwrr.", ".rrrrrrr.", "..bb.bb..", "..kk.kk.."];
const INK = { k: "#1b1b22", w: "#ffffff", s: "#f2c79a", r: "#d63a2f", b: "#2c4fa3" };

let m, ideas = [], feedOk = true, cur, pos, moving = false, queued = null, walkingTo = null;
const land = document.createElement("canvas"), frame = document.createElement("canvas");
const view = $("map"), buttons = {};

const hash = (x, y) => ((x * 73856093) ^ (y * 19349663)) >>> 0;

function drawLand() {
  const g = land.getContext("2d");
  const at = (x, y) => (m.rows[y] && m.rows[y][x]) || "f";
  const px = (x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x, y, w, h); };
  px(0, 0, land.width, land.height, COLOR.f);
  for (let cy = 0, row = 0; cy < land.height; cy += 4, row++)            // treetops across the woods
    for (let cx = row % 2 ? -3 : 0; cx < land.width; cx += 6) {
      px(cx + 1, cy, 4, 1, "#3fa158"); px(cx, cy + 1, 1, 1, "#3fa158"); px(cx + 5, cy + 1, 1, 1, "#3fa158");
      px(cx + 1, cy + 3, 4, 1, "#17552e");
    }
  const each = (fn) => { for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) fn(x, y, at(x, y), x * P, y * P); };
  const sides = [[0, -1, 0, 0, P, 1], [0, 1, 0, P - 1, P, 1], [-1, 0, 0, 0, 1, P], [1, 0, P - 1, 0, 1, P]];
  const edge = (x, y, X, Y, test, col) => sides.forEach(([dx, dy, ox, oy, w, h]) => test(at(x + dx, y + dy)) && px(X + ox, Y + oy, w, h, col));
  each((x, y, ch, X, Y) => {
    if (ch === "f") return;
    px(X, Y, P, P, COLOR[ch]);
    if (ch === "." && hash(x, y) % 5 === 0) px(X + 1, Y + 1, 1, 1, "#5fbb41");
    if (ch === "g" && (y >> 1) % 2) px(X, Y, P, P, "#63c64e");
    if (ch === "p" && x % 2) px(X + 1, Y, 1, P, "#cbc6b8");
    if (ch === "s") px(X, Y + 1, P, 1, "#9b9bab");
    if (ch === "W" && hash(x, y) % 3 === 0) px(X, Y + 1, 2, 1, "#9fd0f7");
  });
  each((x, y, ch, X, Y) => {
    if (ch === "f") return;
    edge(x, y, X, Y, (n) => n === "f", "#14492a");                                    // campus boundary
    if (ch === "g" || ch === "c") edge(x, y, X, Y, (n) => n !== ch && n !== "t", "#ffffff"); // field lines
    if (ch === "W") edge(x, y, X, Y, (n) => n !== "W", "#1f5fa8");
  });
  each((x, y, ch, X, Y) => {                                                           // buildings stand up a little
    if (ch !== "B" && ch !== "T") return;                                               // T: trailers, lower and plainer
    edge(x, y, X, Y, (n) => n !== ch, ch === "B" ? "#6b4a3c" : "#5d574a");
    if (at(x, y + 1) !== ch) { px(X, Y + P, P, ch === "B" ? 2 : 1, ch === "B" ? "#b9503a" : "#8d8676"); px(X, Y + P + (ch === "B" ? 2 : 1), P, 1, "rgba(0,0,0,.25)"); }
  });
  for (const pass of [0, 1])                                                           // the trails between stops
    for (const l of m.links) l.path.forEach(([x, y], i) => {
      if (!pass) px(x * P - 1, y * P - 1, P + 2, P + 2, "#5a3d1e");
      else { px(x * P, y * P, P, P, "#ffe9a0"); if (i % 2) px(x * P + 1, y * P + 1, 1, 1, "#c98f2b"); }
    });
}

const has = (i, label) => Array.isArray(i.labels) && i.labels.includes(label);
const here = (n) => ideas.filter((i) => (n.label && has(i, n.label))
  || (n.id === m.start && !m.nodes.some((o) => o.label && has(i, o.label))));           // unmatched ideas land at start

function draw() {
  const g = frame.getContext("2d");
  g.drawImage(land, 0, 0);
  for (const n of m.nodes) {                                                           // stop markers
    const cx = n.x * P + 1, cy = n.y * P + 1, full = here(n).length;
    for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) {
      const d = dx * dx + dy * dy;
      if (d > 27) continue;
      g.fillStyle = d > 14 ? "#2b1d12" : dx + dy < -3 ? "#fff6c9" : full ? "#ff5a36" : "#ffd23a";
      g.fillRect(cx + dx, cy + dy, 1, 1);
    }
  }
  const ax = Math.round(pos[0] * P) - 3, ay = Math.round(pos[1] * P) - 8;              // the pirate
  for (const [ox, oy, outline] of [[-1, 0, 1], [1, 0, 1], [0, -1, 1], [0, 1, 1], [0, 0, 0]])
    PIRATE.forEach((row, y) => [...row].forEach((c, x) => {
      if (c !== ".") { g.fillStyle = outline ? "#1b1b22" : INK[c]; g.fillRect(ax + x + ox, ay + y + oy, 1, 1); }
    }));
  const v = view.getContext("2d");
  v.imageSmoothingEnabled = false;
  v.drawImage(frame, 0, 0, view.width, view.height);
}

function fit() {                                                                       // the whole map fits the window, so the start is on screen
  const dpr = devicePixelRatio || 1, ratio = land.width / land.height;
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
  const beside = matchMedia("(max-width: 48rem)").matches ? 0 : 17.25 * rem;           // panel column (16rem) + gap, as in style.css
  const wide = Math.min($("wrap").parentElement.clientWidth - 40 - beside, 660), tall = (innerHeight - $("wrap").offsetTop - 44) * ratio;
  const css = Math.min(wide, Math.max(tall, 260));
  const s = Math.max(1, Math.round(css * dpr / land.width));                           // nearest whole scale; CSS does the last few percent
  view.width = land.width * s; view.height = land.height * s;
  view.style.width = css + "px"; view.style.height = css / ratio + "px";
  draw();
}

function show() {
  const n = m.nodes.find((o) => o.id === cur), list = here(n);
  const count = list.length ? `${list.length} idea${list.length === 1 ? "" : "s"}` : "No ideas yet";
  $("hud").replaceChildren(el("span", n.name), el("small", count));
  $("where").textContent = n.name;
  $("blurb").replaceChildren(...(n.label ? [el("span", n.label, "tag"), n.blurb || ""] : [n.id === m.start ? "Ideas that aren't sorted yet land here." : "Nothing is sorted to this stop yet."]));
  $("list").replaceChildren(...list.map((i) => {
    const li = el("li", null, "card"), h = el("h3", null, "t");
    h.append(Object.assign(el("a", i.title), { href: i.url }));
    li.append(h, ...[i.status || "not a bounty yet", i.difficulty].filter(Boolean).map((t) => el("span", t, "tag")));
    if (i.problem) li.append(el("p", i.problem));
    return li;
  }));
  if (!list.length) {
    const li = el("li", feedOk ? "No ideas here yet. " : "Couldn't load ideas right now. ");
    li.append(Object.assign(el("a", "Submit one"), { href: SUBMIT }));
    $("list").append(li);
  }
  $("status").textContent = `${n.name}. ${count}.`;
  for (const o of m.nodes) {
    const k = here(o).length;
    buttons[o.id].setAttribute("aria-label", `${o.name}: ${k ? k + (k === 1 ? " idea" : " ideas") : "no ideas yet"}`);
    o.id === cur ? buttons[o.id].setAttribute("aria-current", "true") : buttons[o.id].removeAttribute("aria-current");
  }
}

const hops = (id) => m.links.filter((l) => l.a === id || l.b === id).map((l) => ({ to: l.a === id ? l.b : l.a, path: l.a === id ? l.path : [...l.path].reverse() }));

function go(target) {                                                                  // walk the trails to any stop
  if (moving) { queued = target; return; }                                             // tapped mid-walk: go there next
  if (target === cur) return;
  const via = { [cur]: null }, queue = [cur];
  while (queue.length && !(target in via)) {
    const u = queue.shift();
    for (const h of hops(u)) if (!(h.to in via)) { via[h.to] = { from: u, path: h.path }; queue.push(h.to); }
  }
  let tiles = [];
  for (let u = target; via[u]; u = via[u].from) tiles = [...via[u].path, ...tiles.slice(1)];
  const arrive = () => {
    moving = false; walkingTo = null; cur = target; pos = tiles[tiles.length - 1]; draw(); show();
    if ($("world").contains(document.activeElement)) buttons[cur].focus();
    if (queued) { const next = queued; queued = null; go(next); }
  };
  if (still) return arrive();
  moving = true; walkingTo = target;
  const t0 = performance.now(), last = tiles.length - 1;
  const tick = (now) => {
    const f = Math.min(last, Math.max(0, now - t0) / 1000 * SPEED),   // a frame's timestamp can precede t0
    i = Math.floor(f), a = tiles[i], b = tiles[Math.min(i + 1, last)];
    pos = [a[0] + (b[0] - a[0]) * (f - i), a[1] + (b[1] - a[1]) * (f - i)];
    draw();
    f < last ? requestAnimationFrame(tick) : arrive();
  };
  requestAnimationFrame(tick);
}

function step(dx, dy) {                                                                // arrow key: the linked stop most in that direction
  const from = queued || walkingTo || cur;                                             // mid-walk: aim from where the pirate will be
  const n = m.nodes.find((o) => o.id === from);
  let best = null, score = 0.3;
  for (const h of hops(from)) {
    const o = m.nodes.find((q) => q.id === h.to), d = Math.hypot(o.x - n.x, o.y - n.y);
    const s = ((o.x - n.x) * dx + (o.y - n.y) * dy) / d;
    if (s > score) { score = s; best = o.id; }
  }
  if (best) go(best);
}

const KEYS = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0], w: [0, -1], s: [0, 1], a: [-1, 0], d: [1, 0] };

async function main() {
  const [map, feed] = await Promise.allSettled(["overworld.json", "ideas.json"].map((u) => fetch(u, { cache: "no-cache" }).then((r) => r.ok ? r.json() : Promise.reject(r.status))));
  if (map.status !== "fulfilled" || !Array.isArray(map.value.rows)) {
    $("where").textContent = "Couldn't load the map.";
    $("blurb").append("Try the ", Object.assign(el("a", "list view"), { href: "index.html" }), " instead.");
    return;
  }
  m = map.value;
  feedOk = feed.status === "fulfilled" && Array.isArray(feed.value.ideas);
  if (feedOk) ideas = feed.value.ideas;
  cur = m.start;
  pos = [m.nodes.find((n) => n.id === cur).x, m.nodes.find((n) => n.id === cur).y];
  land.width = frame.width = m.w * P; land.height = frame.height = m.h * P;
  drawLand();
  for (const n of m.nodes) {
    const b = buttons[n.id] = el("button");
    b.type = "button";
    b.style.left = (n.x + 0.5) / m.w * 100 + "%"; b.style.top = (n.y + 0.5) / m.h * 100 + "%";
    b.addEventListener("click", () => go(n.id));
    $("world").append(b);
  }
  $("world").addEventListener("keydown", (e) => { const k = !(e.ctrlKey || e.metaKey || e.altKey) && KEYS[e.key]; if (k) { e.preventDefault(); step(...k); } });
  view.addEventListener("click", (e) => {
    buttons[cur].focus();
    if (location.search.includes("edit")) {                                            // ?edit: read tile coordinates for map/levels.json
      const r = view.getBoundingClientRect(), x = Math.floor((e.clientX - r.left) / r.width * m.w), y = Math.floor((e.clientY - r.top) / r.height * m.h);
      $("hint").textContent = `tile [${x}, ${y}] terrain "${m.rows[y][x]}"`;
    }
  });
  const waiting = feedOk && feed.value.pending_review ? ` ${feed.value.pending_review} new idea${feed.value.pending_review === 1 ? " is" : "s are"} waiting for review.` : "";
  $("credit").textContent = m.credit + (feedOk ? `. Ideas updated ${feed.value.generated_at}.` : ".") + waiting;
  addEventListener("resize", fit);
  fit(); show();
}
main();
