"""Merge the curated 42 with the bulk fetch into movies.json, then inject
the merged library (without overviews) into index.html's MOVIES const.
"""
import json
import re

OUT = "/home/hatch/workspace/cineframe-game"

curated = json.load(open(f"{OUT}/movies_curated.json"))
bulk = json.load(open(f"{OUT}/movies_bulk.json"))
merged = {m["id"]: m for m in curated}
for m in bulk:
    merged.setdefault(m["id"], m)
movies = sorted(merged.values(), key=lambda m: (m.get("title") or "").lower())
with open(f"{OUT}/movies.json", "w") as f:
    json.dump(movies, f, indent=2)

embedded = [{
    "id": m["id"], "title": m["title"], "year": m["year"],
    "director": m["director"], "runtime": m["runtime"],
    "genres": m["genres"], "studios": m["studios"], "frames": m["frames"],
} for m in movies]
blob = json.dumps(embedded, separators=(",", ":"))
html = open(f"{OUT}/index.html").read()
new_html, n = re.subn(r"const MOVIES = \[.*?\];",
                      lambda m: "const MOVIES = " + blob + ";",
                      html, count=1, flags=re.S)
assert n == 1, "MOVIES const not found"
open(f"{OUT}/index.html", "w").write(new_html)

from collections import Counter
gc, sc = Counter(), Counter()
for m in movies:
    for g in m["genres"]:
        gc[g] += 1
    for s in m["studios"]:
        sc[s] += 1
print(f"TOTAL {len(movies)} movies (curated {len(curated)}, bulk {len(bulk)})")
print("genres:", dict(sorted(gc.items())))
print("studios:", dict(sorted(sc.items())))
print("index.html bytes:", len(new_html))
print("frames:", sum(len(m["frames"]) for m in movies))
