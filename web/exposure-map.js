const RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#0f4a96"],
  R = 23,
  cells = [],
  r0 = rng(11);
for (let q = 0; q < 18; q++)
  for (let r = 0; r < 11; r++) {
    const x = 34 + q * R * Math.sqrt(3) + ((r % 2) * R * Math.sqrt(3)) / 2,
      y = 30 + r * R * 1.62;
    const coast = 95 + 70 * Math.sin(r / 2.3) + r * 7;
    if (x < coast || x > 735) continue;
    const hot =
      Math.exp(-((x - 330) ** 2 + (y - 170) ** 2) / 9500) +
      0.8 * Math.exp(-((x - 560) ** 2 + (y - 320) ** 2) / 7000);
    const n = Math.round(hot * 9 * (0.6 + r0() * 0.7) + r0() * 1.6);
    let units = 0;
    for (let i = 0; i < n; i++) units += Math.round(4 + r0() * 13);
    cells.push({
      aq: q - (r - (r & 1)) / 2,
      id: "C" + String(cells.length + 1).padStart(3, "0"),
      q,
      r,
      x,
      y,
      n,
      units,
      quotes: Array.from({ length: Math.min(6, Math.round(n * 0.7)) }, () =>
        Math.round(85 + hot * 28 + r0() * 14),
      ),
    });
  }
const rings = (a, b) =>
    Math.max(Math.abs(a.aq - b.aq), Math.abs(a.r - b.r), Math.abs(a.aq - b.aq + a.r - b.r)),
  MINQ = 5;
const median = (a) => {
  a = [...a].sort((x, y) => x - y);
  const m = a.length >> 1;
  return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2;
};
function decide(c, o) {
  if (o.nogeo) return { d: "REVIEW", why: ["The location is uncertain, so capacity cannot be confirmed."] };
  const off = o.renew ? Math.min(10, c.units) : 0,
    after = c.units - off + o.size,
    count = c.n + (o.renew && c.n ? 0 : 1),
    why = [];
  if (after > o.lim) why.push(`Exposure would be ${after}, over the limit of ${o.lim}.`);
  if (count > o.pol) why.push(`Policy count would be ${count}, over the limit of ${o.pol}.`);
  return {
    d: why.length ? "DECLINE" : "PASS",
    why: why.length ? why : ["Exposure and policy count stay within both limits."],
    after,
    count,
  };
}
function rate(c) {
  const steps = [];
  for (let k = 0; k < 4; k++) {
    const area = cells.filter((o) => rings(o, c) <= k),
      a = area.flatMap((o) => o.quotes);
    steps.push(a.length);
    if (a.length >= MINQ) return { rate: median(a), k, n: a.length, area, steps };
  }
  return { rate: null, k: 3, n: 0, area: [], steps };
}
function nearest(c, o) {
  return cells
    .filter((x) => x !== c && decide(x, o).d === "PASS")
    .sort((a, b) => rings(a, c) - rings(b, c) || a.units - b.units)[0];
}
let sel = cells
  .filter((c) => rate(c).k === 1)
  .reduce((a, b) => (Math.abs(b.units - 62) < Math.abs(a.units - 62) ? b : a));
const opts = () => ({
  size: +$("size").value,
  lim: +$("lim").value,
  pol: +$("pol").value,
  renew: $("renew").checked,
  nogeo: $("nogeo").checked,
});
function draw() {
  const o = opts(),
    svg = $("map");
  $("sizeO").value = o.size + " units";
  $("limO").value = o.lim + " units";
  $("polO").value = o.pol;
  svg.replaceChildren(
    el("rect", { width: 760, height: 470, fill: "#eef3f6", rx: 8 }),
    el("text", { x: 22, y: 448, fill: "#666", "font-size": 13 }, "Invented coastline"),
  );
  const rt = rate(sel),
    used = new Set(rt.area);
  for (const c of [...cells.filter((c) => c !== sel), sel]) {
    const p = c.units / o.lim,
      full = c.units >= o.lim || c.n >= o.pol,
      pts = [...Array(6)]
        .map((_, i) => {
          const a = (Math.PI / 3) * i + Math.PI / 6;
          return (
            (c.x + (R - 1) * Math.cos(a)).toFixed(1) + "," + (c.y + (R - 1) * Math.sin(a) * 0.94).toFixed(1)
          );
        })
        .join(" ");
    const h = el("polygon", {
      points: pts,
      fill: c.n ? RAMP[Math.min(5, Math.floor(p * 6))] : "#ffffff",
      stroke: c === sel ? "#191919" : rt.k && used.has(c) ? "#f47230" : "none",
      "stroke-width": c === sel ? 3 : 2,
      style: "cursor:pointer",
      "data-id": c.id,
    });
    h.addEventListener("click", () => {
      sel = c;
      draw();
    });
    h.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        sel = c;
        draw();
        svg.querySelector(`[data-id=${c.id}]`).focus();
      }
    });
    hover(h, `${c.units} of ${o.lim} units\n${c.n} policies\nCell ${c.id}${full ? "\nLimit reached" : ""}`);
    svg.append(h);
    if (full)
      svg.append(
        el("path", {
          d: `M${c.x - 5},${c.y - 5}l10,10m0,-10l-10,10`,
          stroke: p > 0.5 ? "#fff" : "#191919",
          "stroke-width": 2.5,
          "pointer-events": "none",
        }),
      );
  }
  const v = decide(sel, o),
    icon = { PASS: ["\u2713", "#0aac23"], DECLINE: ["\u2715", "#dc3c3d"], REVIEW: ["!", "#fbb315"] }[v.d];
  $("cellName").textContent = "Cell " + sel.id;
  $("dec").replaceChildren();
  const s = document.createElement("span");
  s.textContent = icon[0];
  s.style.cssText = `display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:${icon[1]};color:${v.d === "REVIEW" ? "#191919" : "#fff"};font-size:17px;margin-right:9px`;
  $("dec").append(s, v.d);
  $("why").replaceChildren(
    ...v.why.map((w) => {
      const l = document.createElement("li");
      l.textContent = w;
      return l;
    }),
  );
  const mark = (b) => (b ? "\u2713 Pass" : "\u2715 Fail"),
    off = o.renew ? Math.min(10, sel.units) : 0;
  table(
    $("facts"),
    ["Rule", "Calculation", "Result"],
    [
      ["Location", o.nogeo ? "Uncertain" : "Confirmed", o.nogeo ? "! Review" : mark(true)],
      ...(o.nogeo
        ? []
        : [
            [
              "Exposure",
              `${sel.units} - ${off} + ${o.size} = ${v.after} of ${o.lim}`,
              mark(v.after <= o.lim),
            ],
            ["Policies", `${v.count} of ${o.pol}`, mark(v.count <= o.pol)],
          ]),
      ...rt.steps.map((n, k) => [
        k ? `Rate search, ring ${k}` : "Rate search, this cell",
        `${n} quote${n === 1 ? "" : "s"}, ${MINQ} needed`,
        n >= MINQ ? "✓ Enough" : "Widen",
      ]),
      [
        "Suggested rate",
        rt.rate == null ? "Too few quotes" : `Median of ${rt.n} quotes`,
        rt.rate == null ? "None" : "Index " + Math.round(rt.rate),
      ],
    ],
  );
  const nx = v.d === "DECLINE" && nearest(sel, o);
  $("next").textContent = nx
    ? `Nearest cell with capacity: ${nx.id}, ${rings(nx, sel)} ring${rings(nx, sel) > 1 ? "s" : ""} away.`
    : "";
  $("api").textContent = JSON.stringify(
    {
      request: { cell: sel.id, units: o.size, renewal: o.renew, location_confirmed: !o.nogeo },
      response: {
        decision: v.d,
        reasons: v.why,
        rate: rt.rate == null ? null : { index: Math.round(rt.rate), quotes: rt.n, rings: rt.k },
      },
    },
    null,
    1,
  );
  $("kpi1").textContent = cells.filter((c) => decide(c, o).d === "PASS").length + " of " + cells.length;
  $("kpi2").textContent = cells.filter((c) => c.units >= o.lim || c.n >= o.pol).length;
  const top = [...cells].sort((a, b) => b.units - a.units);
  const tot = cells.reduce((a, c) => a + c.units, 0);
  $("kpi3").textContent = Math.round((100 * top.slice(0, 5).reduce((a, c) => a + c.units, 0)) / tot) + "%";
  table(
    $("tbl"),
    ["Cell", "Exposure units", "Share of limit (%)", "Policies"],
    top.slice(0, 12).map((c) => [c.id, c.units, Math.round((100 * c.units) / o.lim), c.n]),
  );
}
$("leg").append(
  "Share of exposure limit used:",
  ...["Under 17%", "17-33%", "33-50%", "50-67%", "67-83%", "Over 83%"].map((t, i) => {
    const s = document.createElement("span"),
      w = document.createElement("i");
    w.className = "sw";
    w.style.background = RAMP[i];
    s.append(w, t);
    return s;
  }),
  "White: no policies.  \u2715: limit reached.  Orange outline: neighbors used as rate evidence",
);
document.querySelectorAll("input").forEach((i) => i.addEventListener("input", draw));
draw();
