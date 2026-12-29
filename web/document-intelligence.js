let step = 0;
const cur = () => RUNS[$("doc").value];
$("doc").append(...Object.keys(RUNS).map((k) => new Option(k, k)));
const mk = (t, x, css) => {
  const e = document.createElement(t);
  if (x != null) e.textContent = x;
  if (css) e.style.cssText = css;
  return e;
};
function badge(kind, text) {
  const m = {
      ok: ["\u2713", "#0aac23", "#fff"],
      stop: ["\u2715", "#dc3c3d", "#fff"],
      review: ["!", "#fbb315", "#191919"],
    }[kind],
    s = mk("span");
  s.append(
    mk(
      "span",
      m[0],
      `display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:${m[1]};color:${m[2]};font-size:12px;margin-right:8px`,
    ),
    text,
  );
  return s;
}
function draw() {
  const r = cur(),
    n = r.trace.length;
  step = Math.min(step, n);
  $("pos").textContent = `Step ${step} of ${n}`;
  $("back").disabled = !step;
  $("fwd").disabled = step === n;
  const seen = r.trace.slice(0, step),
    sub = seen.filter((t) => t.tool === "structured_answer").pop(),
    fields = sub ? sub.input.fields : [],
    lines = r.document.split("\n"),
    cited = new Set(fields.filter((f) => lines[f.line - 1].includes(f.quote)).map((f) => f.line));
  $("src").replaceChildren(
    ...lines.map((l, i) => {
      const d = mk(
        "div",
        null,
        "padding:0 8px;border-radius:4px;" + (cited.has(i + 1) ? "background:#dcecfe" : ""),
      );
      d.append(mk("span", String(i + 1), "color:#666;display:inline-block;width:24px"), l);
      return d;
    }),
  );
  $("tr").replaceChildren(
    ...(step ? seen : []).map((t, i) => {
      const d = mk("div", null, "padding:8px 0;border-top:" + (i ? "1px solid #ececec" : "0"));
      d.append(badge(t.ok ? "ok" : "stop", t.tool));
      const arg =
        t.tool === "structured_answer" ? `${t.input.fields.length} fields` : JSON.stringify(t.input);
      d.append(mk("span", " " + arg, "color:#666;font-size:12.5px"));
      const shown = t.tool === "search_document" ? `${t.result.split("\n").length} lines returned` : t.result;
      d.append(mk("div", shown, "margin-left:28px;font-size:13px"));
      return d;
    }),
  );
  if (!step) $("tr").append(mk("p", "Select Next step to follow the agent.", "color:#666;margin:0"));
  const done = step === n,
    ok = r.outcome === "Accepted";
  $("out").replaceChildren(
    done
      ? badge(ok ? "ok" : "review", ok ? "Accepted: every check passed" : "Sent to a person for review")
      : "Proposed fields",
  );
  $("why").replaceChildren(...(done ? r.reasons : []).map((x) => mk("li", x)));
  const bad = sub && !sub.ok ? sub.result : "";
  if (fields.length)
    table(
      $("f"),
      ["Field", "Value", "Evidence line", "Check"],
      fields.map((f) => [
        f.name.replace("_", " "),
        f.value,
        `Line ${f.line}: ${f.quote}`,
        bad.includes(f.name + ":") ? "\u2715 Failed" : "\u2713 Passed",
      ]),
    );
  else {
    $("f").replaceChildren();
  }
}
$("doc").onchange = () => {
  step = 0;
  draw();
};
$("fwd").onclick = () => {
  step++;
  draw();
};
$("back").onclick = () => {
  step--;
  draw();
};
$("end").onclick = () => {
  step = 99;
  draw();
};
step = 99;
draw();
if (EVAL) {
  const a = EVAL.rules,
    c = EVAL.claude,
    none = "Not run yet",
    of = (m) => `${m.hits} of ${m.of}`,
    col = (k) => [of(a[k]), c ? of(c[k]) : none];
  $("evh").textContent = `Accuracy on ${a.documents} labelled synthetic documents`;
  table(
    $("ev"),
    ["Measure", "Label rules", "Claude"],
    [
      ["Fields correct", ...col("fields_correct")],
      ["Valid documents accepted correctly", ...col("accepted_correctly")],
      ["Problem documents sent to review", ...col("problems_sent_to_review")],
      ["Wrong records accepted", ...col("wrongly_accepted")],
      ...(c ? [["Cost and median time", "None", `$${c.cost_usd}, ${c.median_seconds} s`]] : []),
    ],
  );
  table(
    $("kind"),
    ["Every field correct", "Label rules", "Claude"],
    Object.keys(a.by_kind).map((k) => [k, a.by_kind[k].join(" of "), c ? c.by_kind[k].join(" of ") : none]),
  );
  $("sg").replaceChildren(
    ...Object.entries(EVAL.safeguards).map(([k, [h, n]]) => {
      const d = mk(
          "div",
          null,
          "display:grid;grid-template-columns:210px 1fr 92px;gap:10px;align-items:center;font-size:13px;padding:4px 0",
        ),
        b = mk("div", null, "height:12px;background:#ececec;border-radius:4px"),
        f = mk("div", null, `height:12px;width:${(100 * h) / n}%;background:#257de0;border-radius:4px`);
      b.append(f);
      d.append(
        mk("span", k),
        b,
        mk("span", `${h === n ? "\u2713" : "\u2715"} ${h} of ${n}`, "text-align:right"),
      );
      return d;
    }),
  );
}
