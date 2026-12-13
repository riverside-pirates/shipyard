// Draws campus.json. Click a tile to read its x,y; building ids are drawn on the map. textContent only.
const S = 8;
fetch("campus.json").then((r) => r.json()).then((m) => {
  const c = document.getElementById("c"), g = c.getContext("2d");
  c.width = m.width * S; c.height = m.height * S;
  m.rows.forEach((row, y) => [...row].forEach((ch, x) => { g.fillStyle = m.legend[ch].color; g.fillRect(x * S, y * S, S, S); }));
  g.font = "bold 10px sans-serif"; g.textAlign = "center";
  m.buildings.filter((b) => b.on_campus).forEach((b) => {
    g.fillStyle = "#fff"; g.strokeStyle = "#000"; g.lineWidth = 3;
    g.strokeText(b.id, b.tile[0] * S + S / 2, b.tile[1] * S + S); g.fillText(b.id, b.tile[0] * S + S / 2, b.tile[1] * S + S);
  });
  const info = document.getElementById("info");
  c.addEventListener("click", (e) => {
    const r = c.getBoundingClientRect(), x = Math.floor((e.clientX - r.left) * c.width / r.width / S), y = Math.floor((e.clientY - r.top) * c.height / r.height / S);
    info.textContent = `tile ${x},${y} = ${m.legend[m.rows[y][x]].name}`;
  });
  const ul = document.getElementById("legend");
  Object.values(m.legend).forEach((l) => { const li = document.createElement("li"); li.textContent = l.name; li.style.borderLeft = `1rem solid ${l.color}`; ul.append(li); });
});
