// All issue text is set with textContent, never innerHTML.
const $ = (id) => document.getElementById(id);
const FIELDS = [["problem", "Problem"], ["idea", "Idea"], ["next", "Next steps"]];
let feed;

const el = (tag, text, cls) => {
  const n = document.createElement(tag);
  if (text != null) n.textContent = text;
  if (cls) n.className = cls;
  return n;
};

function card(i) {
  const li = el("li", null, "card");
  const h = el("h2");
  const a = el("a", i.title);
  a.href = i.url; // validated shape: https://github.com/<repo>/issues/<n>
  h.append(a);
  li.append(h);
  [i.status || "not a bounty yet", i.difficulty].filter(Boolean).forEach((t) => li.append(el("span", t, "tag")));
  for (const [k, label] of FIELDS) if (i[k]) li.append(el("h3", label), el("p", i[k]));
  li.append(el("p", null), Object.assign(el("a", `View issue #${i.number} on GitHub`), { href: i.url }));
  return li;
}

function render() {
  const q = $("q").value.trim().toLowerCase(), st = $("status").value, df = $("difficulty").value;
  const hits = feed.ideas.filter((i) =>
    (!st || (st === "none" ? !i.status : i.status === st)) &&
    (!df || i.difficulty === df) &&
    (!q || [i.title, i.problem, i.idea, i.next].join(" ").toLowerCase().includes(q)));
  $("list").replaceChildren(...hits.map(card));
  $("msg").textContent = !feed.ideas.length ? (feed.pending_review ? "New ideas are waiting for review. Check back soon." : "No ideas yet. Be the first to submit one!")
    : !hits.length ? "No ideas match. Try clearing a filter." : `${hits.length} idea${hits.length === 1 ? "" : "s"}`;
}

function options(sel, values, extra) {
  for (const v of [...(extra || []), ...values]) sel.append(Object.assign(el("option", v === "none" ? "not a bounty yet" : v), { value: v }));
}

async function main() {
  try {
    const r = await fetch("ideas.json", { cache: "no-cache" }); // relative: works under /shipyard/
    if (!r.ok) throw new Error(r.status);
    feed = await r.json();
    if (!Array.isArray(feed.ideas) || !feed.filters || !Array.isArray(feed.filters.status) || !Array.isArray(feed.filters.difficulty)) throw new Error("bad shape");
  } catch {
    $("msg").textContent = "Couldn't load ideas right now. Try again later, or browse them on GitHub.";
    const a = el("a", "Open ideas on GitHub");
    a.href = "https://github.com/riverside-pirates/shipyard/issues?q=is%3Aissue+is%3Aopen+label%3Aidea";
    $("msg").append(" ", a);
    return;
  }
  options($("status"), feed.filters.status, ["none"]);
  options($("difficulty"), feed.filters.difficulty);
  const waiting = feed.pending_review ? ` ${feed.pending_review} new idea${feed.pending_review === 1 ? " is" : "s are"} waiting for review.` : "";
  $("meta").textContent = `Updated ${feed.generated_at}.${waiting}`;
  ["q", "status", "difficulty"].forEach((id) => $(id).addEventListener("input", render));
  render();
}
main();
