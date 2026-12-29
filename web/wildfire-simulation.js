const N = 160,
  W = 1040,
  H = 470,
  COL = ["#257de0", "#00b894"],
  NAMES = ["Clustered", "Spread out"];
function build(k) {
  const r = rng(5 + k),
    p = [];
  const hubs = [
    [230, 140],
    [760, 150],
    [500, 330],
  ];
  const g = () => {
    let s = 0;
    for (let i = 0; i < 6; i++) s += r();
    return (s - 3) / 1.2;
  };
  for (let i = 0; i < N; i++) {
    let x, y;
    if (k === 0) {
      const h = hubs[i % 3];
      x = h[0] + g() * 165;
      y = h[1] + g() * 95;
    } else {
      const c = i % 16,
        w = Math.floor(i / 16);
      x = 40 + c * 64 + (r() - 0.5) * 34;
      y = 28 + w * 46 + (r() - 0.5) * 24;
    }
    p.push({
      x: Math.max(12, Math.min(W - 12, x)),
      y: Math.max(12, Math.min(H - 12, y)),
      risk: 0.4 + r() * 0.6,
    });
  }
  return p;
}
const ports = [build(0), build(1)];
let checks = 0;
function tree(p) {
  const make = (ids) => {
    const x = ids.reduce((s, i) => s + p[i].x, 0) / ids.length,
      y = ids.reduce((s, i) => s + p[i].y, 0) / ids.length,
      b = { x, y, ids, r: Math.max(...ids.map((i) => Math.hypot(p[i].x - x, p[i].y - y))) };
    if (ids.length > 8) {
      const w = (a) => Math.max(...ids.map((i) => p[i][a])) - Math.min(...ids.map((i) => p[i][a])),
        a = w("x") > w("y") ? "x" : "y",
        o = [...ids].sort((i, j) => p[i][a] - p[j][a]),
        h = o.length >> 1;
      b.parts = [make(o.slice(0, h)), make(o.slice(h))];
    }
    return b;
  };
  return make(p.map((_, i) => i));
}
function within(root, p, q, z) {
  const out = [],
    st = [root];
  while (st.length) {
    const b = st.pop(),
      m = Math.hypot(q.x - b.x, q.y - b.y);
    checks++;
    if (m - b.r > z) continue;
    if (m + b.r <= z) out.push(...b.ids);
    else if (b.parts) st.push(...b.parts);
    else
      for (const i of b.ids) {
        checks++;
        if (Math.hypot(q.x - p[i].x, q.y - p[i].y) <= z) out.push(i);
      }
  }
  return out;
}
function dbscan(p, z, min) {
  const root = tree(p),
    near = p.map((q) => within(root, p, q, z)),
    lab = p.map(() => -1);
  let c = 0;
  near.forEach((_, s) => {
    if (lab[s] !== -1 || near[s].length < min) return;
    lab[s] = c;
    const st = [s];
    while (st.length)
      for (const j of near[st.pop()])
        if (lab[j] === -1) {
          lab[j] = c;
          if (near[j].length >= min) st.push(j);
        }
    c++;
  });
  return lab;
}
function hull(a) {
  a = [...a].sort((u, v) => u.x - v.x || u.y - v.y);
  const half = (l) => {
    const o = [];
    for (const q of l) {
      while (
        o.length > 1 &&
        (o.at(-1).x - o.at(-2).x) * (q.y - o.at(-2).y) - (o.at(-1).y - o.at(-2).y) * (q.x - o.at(-2).x) <= 0
      )
        o.pop();
      o.push(q);
    }
    return o.slice(0, -1);
  };
  return [...half(a), ...half(a.reverse())];
}
const MINPTS = 6,
  groups = (p, d) => {
    const lab = dbscan(p, d, MINPTS);
    return Array.from({ length: Math.max(...lab) + 1 }, (_, c) => p.filter((_, i) => lab[i] === c)).sort(
      (a, b) => b.length - a.length,
    );
  };
function links(p, d) {
  checks = 0;
  const root = tree(p),
    z = d * 1.6;
  return p.map((a, i) =>
    within(root, p, a, z)
      .filter((j) => j !== i)
      .map((j) => [j, Math.exp(-Math.hypot(a.x - p[j].x, a.y - p[j].y) / (d * 0.8))]),
  );
}
function event(p, ln, s, r) {
  const b = new Set();
  let start = Math.floor(r() * p.length);
  b.add(start);
  let q = [start];
  while (q.length) {
    const next = [];
    for (const i of q)
      for (const [j, w] of ln[i])
        if (!b.has(j) && r() < s * w * p[j].risk * 1.9) {
          b.add(j);
          next.push(j);
        }
    q = next;
  }
  return b;
}
const pct = (a, q) => a[Math.min(a.length - 1, Math.ceil(q * a.length) - 1)];
let seed = 2,
  last;
function sample() {
  const d = +$("dist").value,
    s = +$("str").value / 100;
  ports.forEach((p, k) => {
    const b = event(p, links(p, d), s, rng(seed * 97 + k)),
      c = $("c" + k).getContext("2d");
    c.fillStyle = "#f4f4f2";
    c.fillRect(0, 0, W, H);
    c.lineJoin = "round";
    for (const g of groups(p, d)) {
      const h = hull(g);
      c.beginPath();
      h.forEach((o) => c.lineTo(o.x, o.y));
      c.closePath();
      c.lineWidth = 40;
      c.strokeStyle = "#666";
      c.stroke();
      c.lineWidth = 36;
      c.strokeStyle = "#e6e6e2";
      c.stroke();
      c.fillStyle = "#e6e6e2";
      c.fill();
    }
    p.forEach((o, i) => {
      c.beginPath();
      c.arc(o.x, o.y, 9, 0, 7);
      c.fillStyle = b.has(i) ? "#f47230" : "#257de0";
      c.fill();
      c.lineWidth = 3;
      c.strokeStyle = "#f4f4f2";
      c.stroke();
    });
    c.fillStyle = "#ffffffe6";
    c.fillRect(8, H - 48, 236, 40);
    c.fillStyle = "#191919";
    c.font = "600 24px Segoe UI";
    c.fillText(`${b.size} of ${N} burned`, 18, H - 18);
  });
}
function run() {
  const d = +$("dist").value,
    s = +$("str").value / 100,
    n = +$("n").value;
  $("dO").value = d;
  $("sO").value = $("str").value + "%";
  const t0 = performance.now(),
    cmp = [];
  last = ports.map((p, k) => {
    const ln = links(p, d);
    cmp.push(checks);
    const r = rng(1234 + k),
      a = [];
    for (let i = 0; i < n; i++) a.push((100 * event(p, ln, s, r).size) / N);
    return a.sort((x, y) => x - y);
  });
  const ms = Math.round(performance.now() - t0);
  const svg = $("ch"),
    L = 52,
    B = 226,
    X = (v) => L + v * 6.7,
    ex = (a, v) => (100 * a.filter((z) => z >= v).length) / a.length;
  svg.replaceChildren();
  [0, 25, 50, 75, 100].forEach((v) => {
    svg.append(
      el("line", { x1: L, x2: 722, y1: B - v * 2, y2: B - v * 2, stroke: "#e2e2e2" }),
      el(
        "text",
        { x: L - 8, y: B - v * 2 + 4, "text-anchor": "end", "font-size": 12, fill: "#666" },
        v + "%",
      ),
    );
  });
  [0, 20, 40, 60, 80, 100].forEach((v) =>
    svg.append(
      el("text", { x: X(v), y: B + 19, "text-anchor": "middle", "font-size": 12, fill: "#666" }, v + "%"),
    ),
  );
  svg.append(
    el(
      "text",
      { x: 387, y: 264, "text-anchor": "middle", "font-size": 12.5, fill: "#666" },
      "Share of portfolio lost in one event",
    ),
  );
  last.forEach((a, k) =>
    svg.append(
      el("path", {
        d:
          "M" +
          Array.from({ length: 101 }, (_, v) => X(v).toFixed(1) + "," + (B - 2 * ex(a, v)).toFixed(1)).join(
            "L",
          ),
        fill: "none",
        stroke: COL[k],
        "stroke-width": 2,
        "stroke-linejoin": "round",
      }),
    ),
  );
  NAMES.forEach((t, k) => {
    svg.append(
      el("line", { x1: 560, x2: 584, y1: 34 + k * 20, y2: 34 + k * 20, stroke: COL[k], "stroke-width": 2 }),
      el("text", { x: 592, y: 38 + k * 20, "font-size": 13, fill: "#191919" }, t),
    );
  });
  const cross = el("line", { y1: B - 200, y2: B, stroke: "#999", visibility: "hidden" }),
    hit = el("rect", { x: L, y: B - 200, width: 670, height: 200, fill: "transparent" });
  hit.addEventListener("pointermove", (e) => {
    const m = svg.getBoundingClientRect(),
      v = Math.max(0, Math.min(100, Math.round((((e.clientX - m.left) * 760) / m.width - L) / 6.7)));
    cross.setAttribute("x1", X(v));
    cross.setAttribute("x2", X(v));
    cross.setAttribute("visibility", "visible");
    tip(e, `At least ${v}% lost\n` + last.map((a, k) => `${ex(a, v).toFixed(1)}%  ${NAMES[k]}`).join("\n"));
  });
  hit.addEventListener("pointerleave", () => {
    untip();
    cross.setAttribute("visibility", "hidden");
  });
  svg.append(cross, hit);
  const f = (v) => +v.toFixed(1);
  table(
    $("t"),
    ["Measure (%)", ...NAMES],
    [
      [
        "Largest cluster",
        ...ports.map((p) => {
          const g = groups(p, d);
          return g.length ? f((100 * g[0].length) / N) : 0;
        }),
      ],
      ["Average", ...last.map((a) => f(a.reduce((x, y) => x + y) / a.length))],
      ["Median", ...last.map((a) => f(pct(a, 0.5)))],
      ["1 in 20 events", ...last.map((a) => f(pct(a, 0.95)))],
      ["1 in 100 events", ...last.map((a) => f(pct(a, 0.99)))],
      [
        "95% interval",
        ...last.map((a) => {
          const m = a.length * 0.99,
            e = 1.96 * Math.sqrt(m * 0.01),
            q = (i) => f(a[Math.min(a.length, Math.max(1, Math.ceil(i))) - 1]);
          return q(m - e) + " to " + q(m + e);
        }),
      ],
      [
        "Average beyond 1 in 100",
        ...last.map((a) => {
          const b = a.slice(Math.ceil(a.length * 0.99) - 1);
          return f(b.reduce((x, y) => x + y) / b.length);
        }),
      ],
    ],
  );
  $("eng").textContent =
    `BallTree: ${cmp[0].toLocaleString("en-US")} and ${cmp[1].toLocaleString("en-US")} distance checks instead of ${(N * (N - 1)).toLocaleString("en-US")} each. ${(2 * n).toLocaleString("en-US")} events in ${ms} ms.`;
  const a = pct(last[0], 0.99),
    b = pct(last[1], 0.99);
  $("take").textContent =
    Math.max(a, b) < 1.15 * Math.min(a, b)
      ? "With these settings, both portfolios have a similar 1-in-100 loss."
      : `With these settings, the 1-in-100 loss is ${a > b ? (a / b).toFixed(1) + " times higher when properties are clustered" : (b / a).toFixed(1) + " times higher when properties are spread out"}.`;
  sample();
}
$("run").onclick = run;
$("one").onclick = () => {
  seed++;
  sample();
};
["dist", "str", "n"].forEach((i) => $(i).addEventListener("change", run));
["dist", "str"].forEach((i) =>
  $(i).addEventListener("input", () => {
    $("dO").value = $("dist").value;
    $("sO").value = $("str").value + "%";
  }),
);
run();
