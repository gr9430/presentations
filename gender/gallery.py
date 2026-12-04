#!/usr/bin/env python3
"""Build the public stills gallery (stills/index.html + stills/img/) from Peeper's workspace. Read-only on the workspace.
Selection: every 10th sampled frame (0010, 0020, … 0500) of each film whose frames are all sorted.
Frames flagged violent or sexualized start blurred, with a button to show them.
Public file names are film name + year + timestamp; no release/file names are published."""
import html, json, re, shutil, sys
from pathlib import Path
from PIL import Image

STEP = 10            # every 10th frame
WIDTH = 960          # px, public copies
src = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path("~/Documents/peeper/workspace").expanduser()
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "stills"
CATS = ["objects", "scenery", "bodies", "other"]
CAT_LABEL = {"objects": "objects", "scenery": "scenery", "bodies": "gendered bodies", "other": "other"}


def clean(t):  # same rule as snapshot.py: "name (year)"
    m = re.match(r"^(.*?)[ ._(]*((?:19|20)\d\d)\b", t)
    name = re.sub(r"[._]", " ", m.group(1) if m else t).strip()
    name = re.split(r" - | aka ", name, flags=re.I)[0].strip()
    name = " ".join(w[0].upper() + w[1:] if i == 0 or w.lower() not in ("of", "the", "a", "and") else w.lower()
                    for i, w in enumerate(name.split()))
    return name, (m.group(2) if m else "")


def esc(s): return html.escape(str(s))


img_dir = out / "img"
if img_dir.exists(): shutil.rmtree(img_dir)
img_dir.mkdir(parents=True)

films = sorted(json.loads((src / "films.json").read_text()), key=lambda f: f.get("order", 0))
sections, skipped, total = [], [], 0
for f in films:
    d = src / "films" / f["id"]
    name, year = clean(f["title"])
    title = f"{name} ({year})" if year else name
    frames = {}
    for p in sorted((d / "frames").glob("*.jpg")) if (d / "frames").is_dir() else []:
        m = re.search(r"_(\d{4})_(\d\d-\d\d-\d\d)\.\d+\.jpg$", p.name)
        if m: frames[m.group(1)] = (p, m.group(2))
    labels = json.loads((d / "labels.json").read_text()) if (d / "labels.json").exists() else {}
    if not frames or any(k not in labels for k in frames):
        skipped.append(f"{title} ({sum(k in labels for k in frames)}/{len(frames)} sorted)"); continue
    flags = json.loads((d / "flags.json").read_text()) if (d / "flags.json").exists() else {}
    violent, sexual = set(flags.get("violence", [])), set(flags.get("sexualized", []))
    slug = re.sub(r"[^a-z0-9]+", "-", f"{name} {year}".lower()).strip("-")
    tiles = []
    for k in sorted(frames)[STEP - 1::STEP]:
        p, ts = frames[k]
        fn = f"{slug}_{ts}.jpg"
        with Image.open(p) as im:
            im = im.convert("RGB"); im.thumbnail((WIDTH, WIDTH))
            im.save(img_dir / fn, "JPEG", quality=80, optimize=True)
        marks = [w for w, s in (("violent", violent), ("sexualized", sexual)) if k in s]
        cat = labels[k]
        cap = f"{ts.replace('-', ':')} · {CAT_LABEL.get(cat, cat)}" + (f" · {' + '.join(marks)}" if marks else "")
        alt = f"{title}, {ts.replace('-', ':')}, {CAT_LABEL.get(cat, cat)}"
        hidden = " hidden" if marks else ""
        btn = f'<button class="show" type="button">show · {esc(" + ".join(marks))}</button>' if marks else ""
        tiles.append(f'<figure class="t{hidden}" data-cat="{esc(cat)}"><div class="frame"><img loading="lazy" src="img/{fn}" '
                     f'alt="{esc(alt)}">{btn}</div><figcaption>{esc(cap)}</figcaption></figure>')
        total += 1
    sections.append(f'<section><h2>{esc(title)}</h2><div class="grid">{"".join(tiles)}</div></section>')

chips = '<button class="chip on" data-f="all">all</button>' + "".join(
    f'<button class="chip" data-f="{c}">{CAT_LABEL[c]}</button>' for c in CATS)
note = f"Every {STEP}th frame of the 500 sampled per film, in runtime order. Categories and marks are mine, sorted by hand in Peeper."

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Stills · Re-encoding the Kill</title>
<style>
:root{{--bg:#111;--ink:#fdfdfd;--mute:#c8c8c8;--rule:#424242;--accent:rgb(214,24,40);--mono:'Liberation Mono','Courier New',Consolas,Monaco,monospace}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.5 var(--mono);border-top:5px solid var(--rule)}}
.wrap{{max-width:1080px;margin:0 auto;padding:2rem 20px}}
h1{{font-weight:700;font-size:2.5rem;color:var(--accent);margin:0 0 1rem;border-bottom:2px solid var(--accent);padding-bottom:.5rem}}
h2{{font-weight:700;font-size:1.3rem;color:var(--accent);margin:2rem 0 1rem}}
.note{{color:var(--mute);font-size:.9rem;margin:.4em 0}}
a{{color:var(--accent);font-weight:600;text-decoration:none;position:relative}}
a::before{{content:'';position:absolute;bottom:-2px;left:0;width:0;height:2px;background:var(--accent);transition:width .4s ease}}a:hover::before{{width:100%}}
.bar{{position:sticky;top:0;background:var(--bg);padding:.8em 0;border-bottom:2px solid var(--accent);z-index:2;display:flex;flex-wrap:wrap;gap:.6em}}
button{{font:700 .9rem var(--mono);background:transparent;color:var(--accent);border:2px solid var(--accent);border-radius:4px;padding:.4em .9em;cursor:pointer;transition:all .3s ease}}
button:hover,.chip.on{{background:var(--accent);color:#fff}}button:hover{{transform:translateY(-2px)}}#all{{margin-left:auto}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:.7em}}
figure{{margin:0}}.frame{{position:relative;overflow:hidden;border-radius:4px;border:3px solid var(--accent);aspect-ratio:16/9;background:#000}}
.frame img{{width:100%;height:100%;object-fit:contain;display:block;transition:filter .2s}}
.hidden img{{filter:blur(28px) brightness(.5)}}
.show{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:#111}}.show:hover{{transform:translate(-50%,-52%)}}
.t:not(.hidden) .show{{display:none}}
figcaption{{font-size:.75rem;color:var(--mute);margin-top:.3em}}
.off{{display:none}}
</style></head><body><div class="wrap">
<h1>Stills</h1>
<p class="note">Re-encoding the Kill · Glenn S. Ritchey III · <a href="../">back to the talk</a></p>
<p class="note">{esc(note)} Frames I marked violent or sexualized are blurred until you choose to show them.</p>
<div class="bar">{chips}<button id="all" type="button">show all hidden</button></div>
{''.join(sections)}
<script>
document.querySelectorAll('.show').forEach(b=>b.onclick=()=>b.closest('.t').classList.remove('hidden'));
const all=document.getElementById('all');let shown=false;
all.onclick=()=>{{shown=!shown;document.querySelectorAll('.show').forEach(b=>b.closest('.t').classList.toggle('hidden',!shown));
 all.textContent=shown?'hide them again':'show all hidden'}};
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{{document.querySelectorAll('.chip').forEach(x=>x.classList.toggle('on',x===c));
 const f=c.dataset.f;document.querySelectorAll('figure.t').forEach(t=>t.classList.toggle('off',f!=='all'&&t.dataset.cat!==f));
 document.querySelectorAll('section').forEach(s=>s.classList.toggle('off',!s.querySelector('figure.t:not(.off)')))}});
</script></div></body></html>"""
(out / "index.html").write_text(page, encoding="utf-8")
size = sum(p.stat().st_size for p in img_dir.iterdir()) // 1024
print(f"gallery: {len(sections)} films · {total} stills · {size} KB → {out}")
if skipped: print("  not yet fully sorted (left out): " + "; ".join(skipped))
