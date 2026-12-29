const PR = ["Primary", "Excess"],
  RB = ["A", "B", "C", "D"],
  RG = ["North", "Central", "South"],
  MO = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
  r = rng(42),
  PN = ["Aspen", "Birch", "Cedar", "Dogwood", "Elm", "Fir", "Hazel", "Juniper"],
  WT = [0.24, 0.2, 0.15, 0.13, 0.1, 0.08, 0.06, 0.04],
  SK = [0.9, 1.25, 1.05, 0.55, 1.35, 0.95, 0.6, 1.2];
const pick = (a, w) => {
  let x = r();
  for (let i = 0; i < a.length; i++) if ((x -= w[i]) < 0) return i;
  return a.length - 1;
};
const data = Array.from({ length: 1800 }, (_, i) => {
  const m = pick(MO, [0.06, 0.065, 0.075, 0.08, 0.085, 0.09, 0.085, 0.09, 0.095, 0.1, 0.09, 0.085]),
    b = pick(RB, [0.3, 0.32, 0.24, 0.14]),
    p = pick(PN, WT),
    pr = r() < 0.68 ? 0 : 1,
    q = r() < [0.82, 0.7, 0.52, 0.33][b];
  return {
    id: "DEMO-" + (i + 1),
    month: m,
    band: RB[b],
    producer: PN[p] + " Demo Agency",
    product: PR[pr],
    region: RG[pick(RG, [0.3, 0.3, 0.4])],
    quoted: q,
    bound: q && r() < [0.4, 0.31, 0.23, 0.15][b] * SK[p] * (pr ? 0.85 : 1.05),
  };
});
[
  ["fp", PR],
  ["fr", RB],
  ["fg", RG],
].forEach(([i, a]) => $(i).append(...["All", ...a].map((v) => new Option(v, v))));
const rows = () =>
  data.filter(
    (d) =>
      ($("fp").value === "All" || d.product === $("fp").value) &&
      ($("fr").value === "All" || d.band === $("fr").value) &&
      ($("fg").value === "All" || d.region === $("fg").value),
  );
function met(a) {
  const q = a.filter((d) => d.quoted).length,
    b = a.filter((d) => d.bound).length;
  return { n: a.length, q, b, r: q ? b / q : null };
}
const pc = (v) => (v == null ? "No quotes" : (100 * v).toFixed(1) + "%");
function bar(x, y, w, h, f) {
  const k = Math.min(4, h, w / 2);
  return el("path", {
    d: `M${x},${y + h}v${-(h - k)}q0,${-k} ${k},${-k}h${w - 2 * k}q${k},0 ${k},${k}v${h - k}z`,
    fill: f,
  });
}
function draw() {
  const a = rows(),
    t = met(a);
  $("kpi1").textContent = t.n.toLocaleString("en-US");
  $("kpi2").textContent = t.q.toLocaleString("en-US");
  $("kpi3").textContent = t.b.toLocaleString("en-US");
  $("kpi4").textContent = pc(t.r);
  const ms = MO.map((_, i) => met(a.filter((d) => d.month === i))),
    mx = Math.max(...ms.map((z) => z.q), 1),
    step = [1, 2, 5, 10, 20, 25, 50, 100].find((s) => mx / s <= 4) || 200,
    top = Math.ceil(mx / step) * step,
    Y = (v) => 220 - (v / top) * 195,
    s = $("m");
  s.replaceChildren();
  for (let v = 0; v <= top; v += step)
    s.append(
      el("line", { x1: 40, x2: 712, y1: Y(v), y2: Y(v), stroke: "#e2e2e2" }),
      el("text", { x: 32, y: Y(v) + 4, "text-anchor": "end", "font-size": 12, fill: "#666" }, v),
    );
  ms.forEach((z, i) => {
    const x = 50 + i * 55.5;
    [
      [z.q, "#257de0", 0],
      [z.b, "#f47230", 20],
    ].forEach(([v, c, o]) => {
      if (v) s.append(bar(x + o, Y(v), 18, 220 - Y(v), c));
    });
    s.append(
      el("text", { x: x + 19, y: 240, "text-anchor": "middle", "font-size": 12, fill: "#666" }, MO[i]),
    );
    const h = el("rect", { x: x - 6, y: 20, width: 52, height: 202, fill: "transparent" });
    hover(h, `${MO[i]}\n${z.q} quoted\n${z.b} bound\n${pc(z.r)} quote-to-bind`);
    s.append(h);
  });
  const bs = $("b");
  bs.replaceChildren();
  RB.forEach((k, i) => {
    const z = met(a.filter((d) => d.band === k)),
      w = (z.r || 0) * 560,
      y = 24 + i * 54;
    bs.append(el("text", { x: 0, y: y + 16, "font-size": 13, fill: "#191919" }, "Band " + k));
    if (w > 0) {
      const g = el("path", {
        d: `M62,${y}h${Math.max(0, w - 4)}q4,0 4,4v14q0,4 -4,4h${-Math.max(0, w - 4)}z`,
        fill: "#257de0",
      });
      bs.append(g);
    }
    bs.append(el("text", { x: 70 + w, y: y + 16, "font-size": 13, fill: "#191919" }, pc(z.r)));
    const h = el("rect", { x: 0, y: y - 12, width: 380, height: 46, fill: "transparent" });
    hover(h, `Band ${k}\n${pc(z.r)} quote-to-bind\n${z.b} bound of ${z.q} quoted`);
    bs.append(h);
  });
  bs.append(el("line", { x1: 62, x2: 62, y1: 12, y2: 228, stroke: "#999" }));
  const K = +$("K").value,
    all = t.r || 0;
  $("kO").value = K;
  const cs = $("cr"),
    CX = (v) => 150 + v * 600;
  cs.replaceChildren();
  [0, 0.2, 0.4, 0.6].forEach((v) =>
    cs.append(
      el("line", { x1: CX(v), x2: CX(v), y1: 8, y2: 232, stroke: "#e2e2e2" }),
      el("text", { x: CX(v), y: 250, "text-anchor": "middle", "font-size": 12, fill: "#666" }, 100 * v + "%"),
    ),
  );
  cs.append(
    el("line", {
      x1: CX(all),
      x2: CX(all),
      y1: 8,
      y2: 232,
      stroke: "#666",
      "stroke-width": 1.5,
      "stroke-dasharray": "4 4",
    }),
    el("text", { x: CX(all) + 6, y: 14, "font-size": 12, fill: "#666" }, "All producers " + pc(t.r)),
  );
  PN.forEach((n, i) => {
    const z = met(a.filter((d) => d.producer.startsWith(n))),
      y = 30 + i * 27,
      w = z.q + K ? z.q / (z.q + K) : 0,
      raw = z.r == null ? all : z.r,
      adj = w * raw + (1 - w) * all,
      x = (v) => CX(Math.min(0.68, v));
    cs.append(
      el("text", { x: 0, y: y + 4, "font-size": 13, fill: "#191919" }, `${n} (${z.q})`),
      el("line", { x1: x(raw), x2: x(adj), y1: y, y2: y, stroke: "#9dc8f7", "stroke-width": 3 }),
    );
    if (z.q)
      cs.append(
        el("circle", { cx: x(raw), cy: y, r: 5, fill: "#fff", stroke: "#257de0", "stroke-width": 2 }),
      );
    cs.append(
      el("circle", { cx: x(adj), cy: y, r: 5.5, fill: "#257de0", stroke: "#fff", "stroke-width": 1 }),
    );
    const h = el("rect", { x: 0, y: y - 13, width: 580, height: 26, fill: "transparent" });
    hover(
      h,
      `${n} Demo Agency\n${pc(z.r)} observed from ${z.q} quotes\n${pc(adj)} weighted\nZ = ${w.toFixed(2)}`,
    );
    cs.append(h);
  });
  const ps = PN.map((n) => ({
    name: n + " Demo Agency",
    ...met(a.filter((d) => d.producer.startsWith(n))),
  })).sort((x, y) => y.n - x.n);
  const g = [ps.slice(0, 3), ps.slice(3, 6), ps.slice(6)],
    lab = ["High volume", "Medium volume", "Low volume"];
  table(
    $("p"),
    ["Producer", "Peer group", "Submissions", "Quoted", "Bound", "Quote-to-bind", "Compared with peer group"],
    g.flatMap((grp, i) => {
      const q = grp.reduce((s, z) => s + z.q, 0),
        b = grp.reduce((s, z) => s + z.b, 0);
      return grp.map((z) => {
        const dlt = q && z.r != null ? 100 * (z.r - b / q) : null;
        return [
          z.name,
          lab[i],
          z.n,
          z.q,
          z.b,
          pc(z.r),
          dlt == null
            ? "Not available"
            : Math.abs(dlt) < 3
              ? "\u2022 In line"
              : dlt > 0
                ? "\u25B2 Above by " + dlt.toFixed(1) + " pts"
                : "\u25BC Below by " + (-dlt).toFixed(1) + " pts",
        ];
      });
    }),
  );
  table(
    $("mt"),
    ["Month", "Submissions", "Quoted", "Bound", "Quote-to-bind"],
    ms.map((z, i) => [MO[i], z.n, z.q, z.b, pc(z.r)]),
  );
}
function ols(X, y) {
  const n = X[0].length,
    A = Array.from({ length: n }, (_, i) => [
      ...Array.from({ length: n }, (_, j) => X.reduce((s, r) => s + r[i] * r[j], 0)),
      X.reduce((s, r, k) => s + r[i] * y[k], 0),
    ]);
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let i = c; i < n; i++) if (Math.abs(A[i][c]) > Math.abs(A[p][c])) p = i;
    [A[c], A[p]] = [A[p], A[c]];
    for (let i = 0; i < n; i++)
      if (i !== c) {
        const f = A[i][c] / A[c][c];
        A[i] = A[i].map((v, k) => v - f * A[c][k]);
      }
  }
  return A.map((r, i) => r[n] / r[i]);
}
function gammaGLM(X, y) {
  const dot = (b, r) => b.reduce((s, v, i) => s + v * r[i], 0);
  let b = ols(X, y.map(Math.log));
  for (let k = 0; k < 50; k++) {
    const n = ols(
        X,
        X.map((r, i) => {
          const e = dot(b, r);
          return e + y[i] / Math.exp(e) - 1;
        }),
      ),
      d = Math.max(...n.map((v, i) => Math.abs(v - b[i])));
    b = n;
    if (d < 1e-9) break;
  }
  return b;
}
{
  const g = rng(1),
    noise = () => -Math.log((1 - g()) * (1 - g()) * (1 - g()) * (1 - g())) / 4,
    T = [1.2, 0.8, 0.18, 0.42, -0.25],
    dot = (b, r) => b.reduce((s, v, i) => s + v * r[i], 0),
    X = Array.from({ length: 6000 }, (_, k) => data[k % 1800]).map((d) => [
      1,
      Math.log(1 + 19 * g()),
      +(d.band === "B"),
      +(d.band > "B"),
      +(d.product === "Excess"),
    ]),
    y = X.map((r) => Math.exp(dot(T, r)) * noise()),
    cut = 4000,
    a = ols(X.slice(0, cut), y.slice(0, cut).map(Math.log)),
    b = gammaGLM(X.slice(0, cut), y.slice(0, cut)),
    sum = (v) => v.reduce((s, q) => s + q, 0),
    bias = (m) => 100 * (sum(X.slice(cut).map((r) => Math.exp(dot(m, r)))) / sum(y.slice(cut)) - 1),
    say = (v) => Math.abs(v).toFixed(1) + "% " + (v < 0 ? "too low" : "too high");
  const sg = (v) => (v > 0 ? "+" : "") + (100 * (Math.exp(v) - 1)).toFixed(1) + "%",
    row = (n, k, m = 1) => [n, sg(T[k] * m), sg(a[k] * m), sg(b[k] * m)];
  table(
    $("reg"),
    ["Effect on premium", "True", "OLS on log", "Gamma GLM"],
    [
      row("10% higher insured value", 1, Math.log(1.1)),
      row("Risk band B, compared with A", 2),
      row("Risk band C or D, compared with A", 3),
      row("Excess, compared with primary", 4),
    ],
  );
  $("fit").textContent =
    `Total premium on 2,000 unseen records: OLS is ${say(bias(a))}, the Gamma GLM is ${say(bias(b))}.`;
}
["fp", "fr", "fg"].forEach((i) => ($(i).onchange = draw));
$("K").oninput = draw;
$("reset").onclick = () => {
  ["fp", "fr", "fg"].forEach((i) => ($(i).value = "All"));
  draw();
};
$("csv").onclick = () => {
  const k = ["id", "month", "band", "producer", "product", "region", "quoted", "bound"],
    u = URL.createObjectURL(
      new Blob(
        [
          [k.join(","), ...rows().map((d) => k.map((c) => (c === "month" ? MO[d[c]] : d[c])).join(","))].join(
            "\n",
          ),
        ],
        { type: "text/csv" },
      ),
    ),
    x = document.createElement("a");
  x.href = u;
  x.download = "synthetic-quotes.csv";
  x.click();
  URL.revokeObjectURL(u);
};
draw();
