"""Initialize a fresh project. Never overwrites a previous job."""
import argparse
import json
from pathlib import Path
from film import SWITCHES

p = argparse.ArgumentParser()
p.add_argument("directory", type=Path)
p.add_argument("--topic", required=True)
p.add_argument("--audience", required=True)
p.add_argument("--brand", required=True)
p.add_argument("--reference", action="append", default=[])
p.add_argument("--disable", action="append", choices=SWITCHES, default=[])
for name, default in (("width",1920),("height",1080),("frames",3600),("fps",30)):
    p.add_argument("--"+name, type=int,default=default)
a = p.parse_args()
if min(a.width, a.height, a.frames, a.fps) <= 0:
    p.error("Supply positive dimensions, frame count and cadence")
a.directory.mkdir(parents=True, exist_ok=False)
cfg = {k:getattr(a,k) for k in ("topic","audience","brand","width","height","frames","fps")}
cfg["references"] = [{"uri":r,"rights":"reference-only"} for r in a.reference]
cfg["switches"] = {s:s not in a.disable for s in SWITCHES}
(a.directory/"film.json").write_text(json.dumps(cfg,indent=2)+"\n")
(a.directory/"approvals.json").write_text("[]\n")
print(a.directory/"film.json")
