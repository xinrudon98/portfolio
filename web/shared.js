const $ = (id) => document.getElementById(id);
function rng(seed) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const NS = "http://www.w3.org/2000/svg";
function el(n, a = {}, t) {
  const e = document.createElementNS(NS, n);
  for (const k in a) e.setAttribute(k, a[k]);
  if (t != null) e.textContent = t;
  return e;
}
function tip(e, text) {
  const t = $("tip");
  t.textContent = text;
  t.style.display = "block";
  const r = e.target.getBoundingClientRect(),
    x = e.clientX || r.right,
    y = e.clientY || r.top;
  t.style.left = Math.min(x + 14, innerWidth - t.offsetWidth - 8) + "px";
  t.style.top = Math.min(y + 14, innerHeight - t.offsetHeight - 8) + "px";
}
function untip() {
  $("tip").style.display = "none";
}
function hover(node, text) {
  node.setAttribute("tabindex", "0");
  node.setAttribute("aria-label", text.replace(/\n/g, ", "));
  node.addEventListener("pointermove", (e) => tip(e, text));
  node.addEventListener("focus", (e) => tip(e, text));
  node.addEventListener("pointerleave", untip);
  node.addEventListener("blur", untip);
}
function table(node, heads, rows) {
  node.replaceChildren();
  const mk = (cells, tag) => {
    const tr = document.createElement("tr");
    cells.forEach((c, i) => {
      const d = document.createElement(tag);
      d.textContent = c;
      if (i && (tag === "th" ? rows[0] && typeof rows[0][i] === "number" : typeof c === "number"))
        d.className = "n";
      tr.append(d);
    });
    return tr;
  };
  node.append(mk(heads, "th"), ...rows.map((r) => mk(r, "td")));
}
