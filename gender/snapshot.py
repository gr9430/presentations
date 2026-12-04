#!/usr/bin/env python3
"""Copy Peeper's workspace (labels, flags, meta, frame file names) to a throwaway folder, with video paths blanked.
Read-only on the real workspace. Frames are copied as empty placeholder files: only their names are needed for counting."""
import json, shutil, sys
from pathlib import Path
src = Path(sys.argv[1]).expanduser(); dst = Path(sys.argv[2])
if dst.exists(): shutil.rmtree(dst)
(dst / "films").mkdir(parents=True)
films = json.loads((src / "films.json").read_text())
import re
def clean(t):
    m = re.match(r"^(.*?)[ ._(]*((?:19|20)\d\d)\b", t)
    name = re.sub(r"[._]", " ", m.group(1) if m else t).strip()
    name = re.split(r" - | aka ", name, flags=re.I)[0].strip()
    name = " ".join(w[0].upper() + w[1:] if i == 0 or w.lower() not in ("of", "the", "a", "and") else w.lower() for i, w in enumerate(name.split()))
    return name + (f" ({m.group(2)})" if m else "")
for f in films:
    f["title"] = clean(f["title"])  # public slides: name + year, no release/file names
    f["video_name"] = Path(f["path"]).name if f.get("path") else f.get("video_name"); f["path"] = None
(dst / "films.json").write_text(json.dumps(films, indent=1))
for d in (src / "films").iterdir():
    if not d.is_dir(): continue
    o = dst / "films" / d.name; (o / "frames").mkdir(parents=True)
    for name in ("labels.json", "flags.json", "meta.json"):
        if (d / name).exists(): shutil.copy2(d / name, o / name)
    if (d / "frames").is_dir():
        for p in (d / "frames").glob("*.jpg"): (o / "frames" / p.name).touch()
print(f"snapshot: {len(films)} films → {dst}")
