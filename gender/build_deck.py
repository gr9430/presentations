#!/usr/bin/env python3
"""Build the talk as ONE self-contained HTML file (charts, screenshot and images embedded) that works on a
projector, a laptop or a phone. Inputs (made by the rebuild script): rows.json, shares.svg, runtime.svg, peeper.png.
Optional images listed in ASSETS; missing ones show as [QUERY] boxes. Text marked QUERY(...) is still to be supplied."""
import base64, html, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"

# images the user supplies later (path → embedded); leave None until saved
ASSETS = {
    "meme": str(HERE / "modern-horror.png"),  # anonymized by the user
    "still_objects": None,
    "still_scenery": None,
    "still_bodies": None,
}
STILL = {
    "black_christmas": "black-christmas-1974_00-09-00.jpg",
    "halloween": "halloween-1978_00-13-00.jpg",
    "who_decides": "deep-red-1975_00-04-56.jpg",   # Deep Red: the theatre audience
}
CONTACT = None             # e.g. "you@example.edu · yoursite.org"


def esc(s): return html.escape(str(s))
def Q(text): return f'<div class="query">[QUERY: {esc(text)}]</div>'
def img(key, label, alt):
    p = ASSETS.get(key)
    if not p or not Path(p).expanduser().exists():
        return Q(f"{label} — save the image and give me its path")
    p = Path(p).expanduser()
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}[p.suffix.lower().lstrip(".")]
    return f'<img src="data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}" alt="{esc(alt)}">'
def png(path, alt):
    return f'<img src="data:image/png;base64,{base64.b64encode(Path(path).read_bytes()).decode()}" alt="{esc(alt)}">'
def svg(path, label):
    s = Path(path).read_text()
    return s.replace("<svg ", f'<svg aria-label="{esc(label)}" ', 1)


rows = json.loads((HERE / "rows.json").read_text())
whole = [r for r in rows if r["part"] == "whole"]

slides = []
def slide(body, cls="", part=None):
    slides.append(f'<section class="slide {cls}">{body}</section>')

# ---- data pulled from Peeper (via the ws snapshot) -------------------------------------------------------
import re
films_meta = json.loads((HERE / "ws" / "films.json").read_text())
CAT_LABEL = {"objects": "objects", "scenery": "scenery", "bodies": "gendered bodies", "other": "other"}
FLAG_LABEL = {"violence": "violent", "sexualized": "sexualized"}
cats_seen, flags_seen, examples = [], [], {}
for f in films_meta:
    d = HERE / "ws" / "films" / f["id"]
    labels = json.loads((d / "labels.json").read_text()) if (d / "labels.json").exists() else {}
    flags = json.loads((d / "flags.json").read_text()) if (d / "flags.json").exists() else {}
    for c in labels.values():
        if c not in cats_seen: cats_seen.append(c)
    for k, v in flags.items():
        if v and k not in flags_seen: flags_seen.append(k)
    marked = {x for v in flags.values() for x in v}
    m = re.match(r"^(.*?) \((\d{4})\)$", f["title"])
    slug = re.sub(r"[^a-z0-9]+", "-", (f"{m.group(1)} {m.group(2)}" if m else f["title"]).lower()).strip("-")
    frames = sorted((d / "frames").glob("*.jpg")) if (d / "frames").is_dir() else []
    for p in frames[9::10]:  # the same every-10th frames the stills page publishes
        fm = re.search(r"_(\d{4})_(\d\d-\d\d-\d\d)\.\d+\.jpg$", p.name)
        if not fm or fm.group(1) in marked: continue  # never use violent/sexualized frames as examples
        c = labels.get(fm.group(1))
        jpg = HERE / "stills" / "img" / f"{slug}_{fm.group(2)}.jpg"
        if c and c not in examples and jpg.exists() and f["title"] not in [e[1] for e in examples.values()]:
            examples[c] = (jpg, f["title"], fm.group(2).replace("-", ":"))
order = [c for c in ("objects", "scenery", "bodies", "other") if c in cats_seen] + [c for c in cats_seen if c not in CAT_LABEL]
n_sorted = len(whole)
EXPLORE = '<p class="contact"><a href="explore.html">Explore these patterns in detail →</a></p>'

def jpg(path, alt):
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(Path(path).read_bytes()).decode()}" alt="{esc(alt)}">'

# 1 · title
slide("""<h1><span class="typed">Re-encoding the Kill</span></h1>
<p class="sub">Computing Gendered Violence and Aesthetics in Giallo and Slasher Cinema</p>
<p class="by">Glenn S. Ritchey III · Gender in Texts &amp; Technology · Dr. Mel Stanfill · 4 December 2026</p>""", "title")

# 2 · research-creation and critical making
slide("""<h2>Research-Creation and Critical Making</h2><ul class="limits">
<li>This project is downstream of <i>Francoism</i>.</li>
<li><i>Francoism</i>: 500 proportionately sampled still frames per film, across roughly 183 Franco films, run through OpenCV image analysis.</li>
<li><i>Francoism</i> advocates “transparent algorithmic processes that can be examined and critiqued alongside the generated text.”</li>
<li>Peeper is a developed, GUI version of those script protocols.</li></ul>""", part="discussion")

# 3 · background: the first slasher?
slide(f"""<h2>The first slasher?</h2>
<div class="stills two"><figure>{jpg(HERE / 'stills' / 'img' / STILL['black_christmas'], 'Black Christmas (1974)')}<figcaption>Black Christmas (1974)</figcaption></figure>
<figure>{jpg(HERE / 'stills' / 'img' / STILL['halloween'], 'Halloween (1978)')}<figcaption>Halloween (1978)</figcaption></figure></div>
<ul class="limits">
<li>Fan rankings put <i>Black Christmas</i> ahead of <i>Halloween</i>, using the final girl as a deciding criterion.</li></ul>""", "dense")

# 3 · exigence: the meme + the user's point
slide(f"""<h2>Contemporary Reviews and the Shortness of Closeness</h2>
<div class="fig meme">{img('meme', 'anonymized modern-horror-reviewer meme', 'A horror reviewer meme: a gory kill is cheered; a sexualized shot “didn’t age well.”')}</div>
<ul class="limits">
<li>The meme is reductive.</li>
<li>Critiques like this display the shortcomings of close reading alone, no matter which way they are sliced.</li>
<li>That necessitates looking at gathered data, and distant reading.</li>
<li>But distant readings do necessitate familiarity.</li></ul>""", "dense", part="exigence")

# 4 · why
slide(f"""<h2>Who decides what a film is about, and from where?</h2>
<div class="fig meme">{jpg(HERE / 'stills' / 'img' / STILL['who_decides'], 'Deep Red (1975): a theatre audience')}</div>
<ul class="limits">
<li>The viewer is the original site where a film's meaning is decided, and then the platform.</li>
<li>Platforms “rely on the rhetoric of neutrality, discursively constructing these sites as blank slates” (Lawson 820).</li>
<li>This part of the study reports on the viewer-end.</li></ul>""", "dense")

# 5 · the process (user's description)
slide("""<h2>The process</h2><ul class="limits">
<li>Surveying roughly 40 years of proto-slasher, proto-giallo, slasher and giallo.</li>
<li>Sampling: about 500 frames per film, spread evenly across the film.</li>
<li>Sorting: each frame classified by hand in Peeper, with violence and sexualization marked separately.</li>
<li>Counting: Peeper tallies the sorted frames into computationally-collected patterns.</li>
<li>Comparing (next): those patterns against keywords generated from reviews of these very films.</li></ul>""", "dense", part="methodology")

# 6 · categories, pulled from the sorted data
figs = "".join(
    f"<figure>{jpg(examples[c][0], f'{CAT_LABEL.get(c, c)}: {examples[c][1]}, {examples[c][2]}')}"
    f"<figcaption>{esc(CAT_LABEL.get(c, c))} · {esc(examples[c][1])}</figcaption></figure>" if c in examples else ""
    for c in order)
slide(f"""<h2>The categories</h2>
<div class="stills four">{figs}</div>
<ul class="limits">
<li>Marked separately: {' · '.join(esc(FLAG_LABEL.get(k, k)) for k in flags_seen)}.</li>
<li>Steele refuses to scrape platforms, for the sake of deep reading (12). Can analysis at scale be done in a way that respects context?</li></ul>""", "dense", part="methodology")

# 7 · Peeper as image
slide(f"""<div class="fig shot">{png(HERE / 'peeper.png', 'Peeper, the frame-sorting app, showing the runtime chart')}</div>""", part="methodology")

# 8 · the finding (user's points; numbers computed from Peeper's counts, "other" left out)
def is_us(r): return bool(r.get("country_United States"))
def stat(group, key):
    v = [r[key] for r in group]
    return f"{round(100 * sum(v) / len(v))}% on average ({round(100 * min(v))}–{round(100 * max(v))}%)"
us, non = [r for r in whole if is_us(r)], [r for r in whole if not is_us(r)]
bmin, bmax = round(100 * min(r["share_bodies"] for r in whole)), round(100 * max(r["share_bodies"] for r in whole))
slide(f"""<h2>The finding</h2><ul class="limits">
<li>A big moment: realizing that bodies are a given and dominate the scenes: {bmin}–{bmax}% of sorted frames in every one of the {n_sorted} films.</li>
<li>This despite the fact that a lot of viewers (myself included) tend to focus on fashion and set design.</li>
<li>Scenery and bodies vary with US vs non-US production:
<br>US ({len(us)} films): bodies {stat(us, 'share_bodies')}, scenery {stat(us, 'share_scenery')}.
<br>Non-US ({len(non)} films): bodies {stat(non, 'share_bodies')}, scenery {stat(non, 'share_scenery')}.</li></ul>
{EXPLORE}""", "dense")

# 9 · mise-en-scène (user's wording)
slide(f"""<h2>What I am finding so far: mise-en-scène</h2>
<ul class="limits">
<li>The effectiveness of mise en scene becomes clear when hand-sorting frames.</li>
<li>In <i>Halloween</i> (1978), Michael Myers stands toward the background rather than the foreground.</li>
<li>He may be more readily classified as part of scenery rather than an outright imposing presence.</li>
<li>Similar to <i>Terrified</i> (1963), where shadows obscure the masked killer, even when in the foreground, revealing him only during the kill or for dramatic emphasis.</li>
<li>This encourages me to think of how these movies have developed.</li></ul>
{EXPLORE}""", "dense", part="results")

# 11 · limitations
slide("""<h2>Limitations</h2><ul class="limits">
<li>The availability of films makes this project a bit difficult.</li>
<li>I have not seen some of these movies in many years, so aspects of my classifications are a bit hazy and depend on the context of the frames immediately surrounding ones I am stumped on.</li>
<li>What I mark as sexual comes from my own close reading. Someone else could mark it differently, and might not grant these films any value at all.</li></ul>""", "dense")

# 12 · future development
slide("""<h2>Future development</h2><ul class="limits">
<li>Next: comparing these patterns with keywords from Letterboxd reviews of these films, sorted by activity. So far: 468 <i>Deep Red</i> reviews.</li>
<li>review-collector copies each film's reviews into a spreadsheet: link, username, star rating and review text, kept as the site shows it.</li>
<li>“I selected the most highly circulated texts” (Lawson 822). Whose voices does it amplify, and whose might it miss?</li>
<li>The method could travel to cinema from marginalized folks, such as Blaxploitation.</li>
<li>Peeper is a first step in ongoing generative writing work: making remix literacies available to average users.</li></ul>""", "dense")

# 13 · close
slide(f"""<h2>Takeaways</h2>
<ul class="limits">
<li>Bodies are a given and dominate the scenes, even when viewers (myself included) focus on fashion and set design.</li>
<li>Close reading alone falls short, but distant reading necessitates familiarity.</li>
<li>Peeper, downstream of <i>Francoism</i>, is research-creation and critical making; next, these patterns meet keywords from reviews of the same films.</li>
</ul>
<p class="contact"><a href="explore.html">Explore the data →</a> <a href="stills/">Browse the stills →</a></p>""", "dense")

# ---- explore page: Peeper's charts and counts, for the audience ------------------------------------------
groups = {}
for f in films_meta:
    groups.setdefault(f"{f.get('role') or 'unassigned'} · {f.get('form') or '?'}", []).append(f["title"])
film_cols = "".join(f"<div><h3>{esc(k)}</h3><ul>{''.join(f'<li>{esc(t)}</li>' for t in v)}</ul></div>" for k, v in sorted(groups.items()))
ex = [f"""<section><h2>The films</h2><div class="cols">{film_cols}</div></section>"""]
for form in ("giallo", "slasher"):
    rws = "".join(
        f"<tr><th scope='row'>{esc(r['film'])}</th><td>{r['bodies']}</td><td>{r['violent_bodies']}</td>"
        f"<td>{r['sexualized_bodies']}</td><td>{r['violent_objects'] + r['violent_scenery']} of {r['violent']}</td></tr>"
        for r in whole if r["form"] == form)
    ex.append(f"""<section><h2>{form}: what each film puts on screen</h2><div class="fig">{svg(HERE / f'shares_{form}.svg', f'Share of sorted frames per {form} film')}</div>
<h2>{form}: how bodies are shown</h2>
<table><thead><tr><th></th><th>body frames</th><th>…violent</th><th>…sexualized</th><th>violence on objects / scenery</th></tr></thead><tbody>{rws}</tbody></table>
<h2>{form}: across the runtime</h2><div class="fig">{svg(HERE / f'runtime_{form}.svg', f'Across the runtime, {form} films')}</div></section>""")
EXPLORE_PAGE = "".join(ex)

CSS = """
:root{--bg:#111;--ink:#fdfdfd;--mute:#828282;--rule:#424242;--accent:rgb(214,24,40);--accent-dark:rgb(160,14,28);
 --o:#8a72f0;--s:#1fa3a3;--b:#e8394d;--mono:'Liberation Mono','Courier New',Consolas,Monaco,'Andale Mono','Ubuntu Mono',monospace}
*{box-sizing:border-box}html{scroll-snap-type:y mandatory;scroll-behavior:smooth;overflow-x:clip}
body{margin:0;background:var(--bg);color:var(--ink);font:400 clamp(1.2rem,2.4vw,2.2rem)/1.45 var(--mono);font-kerning:normal}
.slide{min-height:100vh;min-height:100svh;scroll-snap-align:start;display:flex;flex-direction:column;justify-content:center;
  padding:5vh 7vw;border-top:5px solid var(--rule);position:relative;gap:.6em}
.slide::after{content:attr(data-n);position:absolute;right:2vw;bottom:2vh;font-size:.5em;color:var(--mute)}
h1,h2,h3{color:var(--accent);font-family:var(--mono)}
h1{font-weight:700;font-size:clamp(2.2rem,6.5vw,5.5rem);line-height:1.05;margin:0 0 .3em;border-bottom:2px solid var(--accent);padding-bottom:.25em}
h2{font-weight:700;font-size:clamp(1.5rem,3.6vw,3rem);line-height:1.15;margin:0 0 .4em;border-bottom:2px solid var(--accent);padding-bottom:.2em;align-self:flex-start}
h3{font-weight:700;font-size:.7em;letter-spacing:.1em;text-transform:uppercase;margin:.2em 0}
.typed{display:inline-block;overflow:hidden;white-space:nowrap;animation:thermal-print 2s steps(20,end) forwards;position:relative;padding-right:.3em}
.typed::after{content:'|';color:var(--accent);animation:thermal-cursor 1s infinite;position:absolute;right:0}
@keyframes thermal-print{from{width:0;opacity:0}to{width:100%;opacity:1}}
@keyframes thermal-cursor{0%,50%{opacity:1}51%,100%{opacity:0}}
.sub{font-size:1em;margin:.2em 0}.by{color:var(--mute);font-size:.7em}
.big{font-size:1.15em;font-weight:700}
blockquote{margin:.2em 0;padding-left:.8em;border-left:4px solid var(--rule);color:#c8c8c8;font-style:italic;font-size:1.05em}
blockquote.small{font-size:.85em}cite{display:block;font-size:.6em;color:var(--mute);margin-top:.4em;font-style:normal}
.query{border:2px solid var(--accent);color:var(--accent);padding:.5em .8em;font-size:.7em;border-radius:4px;align-self:flex-start}
.fig{max-width:100%;display:flex;justify-content:center}.fig svg{width:100%;}.fig img{width:auto;max-width:100%;}.fig svg,.fig img{max-height:68vh;height:auto;object-fit:contain}
.meme img{max-height:30vh}
img{border:3px solid var(--accent)}
.stills.two{grid-template-columns:repeat(2,1fr);max-width:80%}.stills.two img{aspect-ratio:16/9;object-fit:cover}
.stills.four{grid-template-columns:repeat(4,1fr)}.stills.four img{aspect-ratio:16/9;object-fit:cover}
.contact a{margin-right:.6em}
.dense{gap:.3em;font-size:.85em}.dense p{margin:.2em 0}.limits li{margin:.35em 0}
.shot img{border-radius:4px}
.cap{color:var(--mute);font-size:.65em}
.cols{display:grid;grid-template-columns:repeat(4,1fr);gap:2vw;font-size:.55em}.cols ul{margin:0;padding-left:1em}
.cats span{display:inline-block;padding:.1em .5em;border-radius:4px;margin:.1em .2em;font-weight:700;color:#111}
.cats .o{background:var(--o)}.cats .s{background:var(--s)}.cats .b{background:var(--b)}.cats .v{background:#fff}.cats .x{background:#e8b84a}
.stills{display:grid;grid-template-columns:repeat(3,1fr);gap:2vw}.stills figure{margin:0}.stills img{width:100%;border-radius:4px}
figcaption{font-size:.6em;color:var(--mute);text-align:center;margin-top:.3em}
table{border-collapse:collapse;font-size:.7em;width:100%;border:1px solid var(--rule)}th,td{padding:.3em .6em;border:1px solid var(--rule);text-align:right}
th[scope=row],thead th:first-child{text-align:left}thead th{font-size:.75em;color:var(--accent);background:#1a1a1a}
tbody tr:nth-child(even){background:#161616}
ul.big li{margin:.4em 0;font-weight:400}.contact{font-size:.8em}
.contact a{display:inline-block;color:var(--accent);font-weight:700;text-decoration:none;border:2px solid var(--accent);border-radius:4px;
  padding:.3em .8em;transition:all .3s ease}
.contact a:hover{background:var(--accent);color:#fff;transform:translateY(-2px)}
.kicker{font-size:.5em;color:var(--mute);text-transform:uppercase;letter-spacing:.3em;margin:0}
.reserve{font-size:.55em;color:var(--mute);text-transform:uppercase;letter-spacing:.3em;margin:0}
@media (max-width:700px){.stills{grid-template-columns:1fr}.slide{padding:4vh 5vw}table{font-size:.58em}.typed{white-space:normal;animation:none}}
#timer{position:fixed;left:2vw;bottom:2vh;font:700 1.4em var(--mono);color:var(--accent);cursor:pointer;z-index:9;user-select:none}
#timer.paused{opacity:.75}#timer.low{color:#fff;background:var(--accent);padding:0 .3em}#timer.done{animation:thermal-cursor 1s infinite}
@media print{#timer{display:none}.slide{page-break-after:always;min-height:auto}}
"""
JS = """
const T0=13.5*60;let left=T0,run=false,iv=null;const tm=document.createElement('div');tm.id='timer';document.body.appendChild(tm);
const show=()=>{const a=Math.max(0,left),m=Math.floor(a/60),s=Math.floor(a%60);tm.textContent=`${m}:${String(s).padStart(2,'0')}`;
 tm.classList.toggle('low',left<=60);tm.classList.toggle('done',left<=0);tm.classList.toggle('paused',!run)};
const start=()=>{if(run)return;run=true;iv=setInterval(()=>{left-=1;show()},1000);show()};
const pause=()=>{run=false;clearInterval(iv);show()};
addEventListener('keydown',(e)=>{if(e.key==='t'){run?pause():start()}else if(e.key==='r'){pause();left=T0;show()}
 else if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key))start()});
tm.onclick=()=>run?pause():start();show();start();
const S=[...document.querySelectorAll('.slide')];S.forEach((s,i)=>s.dataset.n=`${i+1} / ${S.length}`);
const cur=()=>{let b=0,d=1e9;S.forEach((s,i)=>{const t=Math.abs(s.getBoundingClientRect().top);if(t<d){d=t;b=i}});return b};
const go=(i)=>S[Math.max(0,Math.min(S.length-1,i))].scrollIntoView({behavior:'smooth'});
addEventListener('keydown',(e)=>{if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();go(cur()+1)}
 else if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();go(cur()-1)}
 else if(e.key==='Home')go(0);else if(e.key==='End')go(S.length-1);
 else if(e.key==='f'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}});
"""

OUT.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Re-encoding the Kill · Glenn S. Ritchey III</title>
<style>{CSS}</style></head><body>
{''.join(slides)}
<script>{JS}</script></body></html>""", encoding="utf-8")
(OUT.parent / "explore.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Explore the data · Re-encoding the Kill</title>
<style>{CSS}
body{{font-size:16px}}.page{{max-width:1080px;margin:0 auto;padding:2rem 20px}}.page section{{margin:2.5rem 0}}
.page h1{{font-size:2.5rem}}.page h2{{font-size:1.4rem;margin-top:1.6rem}}.page .fig svg{{max-height:none}}.page .cols{{font-size:.9rem}}
.page table{{font-size:.9rem}}.page a{{color:var(--accent);font-weight:700}}.page .note{{color:var(--mute)}}
</style></head><body><div class="page">
<h1>Explore the data</h1>
<p class="note">Re-encoding the Kill · Glenn S. Ritchey III · <a href="index.html">back to the talk</a> · <a href="stills/">browse the stills</a></p>
<p class="note">Counts and charts from Peeper: about 500 frames per film, sorted by hand. {n_sorted} films sorted so far.</p>
{EXPLORE_PAGE}</div></body></html>""", encoding="utf-8")
print(f"wrote {OUT} · {len(slides)} slides · {OUT.stat().st_size // 1024} KB · open QUERY boxes: {''.join(slides).count('[QUERY')}")
