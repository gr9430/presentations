"""Render Peeper's own SHARES and RUNTIME charts (sorted films only) in headless Firefox; save them as SVG."""
import json, sys, time
from mn import M
url = open(sys.argv[1]).read().split()[0]
m = M()
m.cmd("WebDriver:Navigate", {"url": url}); time.sleep(2)
res = m.cmd("WebDriver:ExecuteAsyncScript", {"script": r"""
const done = arguments[arguments.length - 1];
(async () => {
  const app = await import('/app.js'); const ch = await import('/js/charts.js');
  // display titles: name + year only (no release/file names on public slides)
  const clean = (t) => { const m = t.match(/^(.*?)[ ._(]*((?:19|20)\d\d)\b/); const name = (m ? m[1] : t).replace(/[._]/g, ' ').trim();
    return name.split(/ - | aka /i)[0].replace(/\b\w/g, (c) => c.toUpperCase()).replace(/\b(Of|The|A|And)\b/g, (w, _, i) => i ? w.toLowerCase() : w); };  // chart labels: name only (Peeper truncates at 20 characters)
  const rows = (await app.api('GET', '/api/counts')).filter((r) => r.total !== 0 && r.unsorted < r.n).map((r) => ({ ...r, film: clean(r.film) }));
  const whole = rows.filter((r) => r.part !== 'pre-title');
  const films = [];
  for (const r of whole) { const tl = await app.api('GET', `/api/films/${r.film_id}/timeline`); films.push({ title: r.film, frames: tl.frames, film: tl.film }); }
  const ser = (svg) => new XMLSerializer().serializeToString(svg);
  const out = { rows };
  for (const form of ['giallo', 'slasher']) {
    out['shares_' + form] = ser(ch.sharesChart(rows.filter((r) => r.form === form)));
    out['runtime_' + form] = ser(ch.runtimeStrip(films.filter((f, i) => whole[i].form === form)));
  }
  done(out);
})().catch((e) => done({ error: String(e) }));
""", "args": [], "scriptTimeout": 60000})
v = res.get("value", res)
if "error" in v: sys.exit(v["error"])
for k in ("shares_giallo", "shares_slasher", "runtime_giallo", "runtime_slasher"): open(k + ".svg", "w").write(v[k])
json.dump(v["rows"], open("rows.json", "w"), indent=1)
print("films charted:", [r["film"] + " / " + r["part"] for r in v["rows"]])
