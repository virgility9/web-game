import json, os, urllib.request, urllib.error, time

KEY = os.environ.get("TMDB_API_KEY", "")
if not KEY:
    raise SystemExit("Set TMDB_API_KEY to re-run this script (it only builds movies.json; the game itself needs no key).")
BASE = "https://api.themoviedb.org/3"

# (tmdb_id, genres, studios) - genres/studios are our game categories
MOVIES = [
 (27205, ["Sci-Fi","Action"], ["Warner Bros"]),
 (157336, ["Sci-Fi","Drama"], ["Warner Bros"]),
 (155, ["Action","Drama"], ["Warner Bros"]),
 (76341, ["Action","Sci-Fi"], ["Warner Bros"]),
 (245891, ["Action","Thriller"], []),
 (361743, ["Action","Drama"], []),
 (335984, ["Sci-Fi","Drama"], ["Warner Bros"]),
 (438631, ["Sci-Fi","Fantasy"], ["Warner Bros"]),
 (862, ["Animation","Comedy"], ["Pixar","Disney"]),
 (129, ["Animation","Fantasy"], ["Studio Ghibli"]),
 (324857, ["Animation","Action"], []),
 (354912, ["Animation","Fantasy"], ["Pixar","Disney"]),
 (14160, ["Animation","Comedy"], ["Pixar","Disney"]),
 (150540, ["Animation","Comedy"], ["Pixar","Disney"]),
 (8392, ["Animation","Fantasy"], ["Studio Ghibli"]),
 (128, ["Animation","Fantasy"], ["Studio Ghibli"]),
 (4935, ["Animation","Fantasy"], ["Studio Ghibli"]),
 (419430, ["Horror","Thriller"], ["A24"]),
 (447332, ["Horror","Thriller"], []),
 (493922, ["Horror","Drama"], ["A24"]),
 (138843, ["Horror","Thriller"], ["Warner Bros"]),
 (120467, ["Comedy","Drama"], []),
 (496243, ["Drama","Thriller"], []),
 (313369, ["Drama","Comedy"], []),
 (278, ["Drama"], ["Warner Bros"]),
 (13, ["Drama","Comedy"], []),
 (671, ["Fantasy","Action"], ["Warner Bros"]),
 (120, ["Fantasy","Action"], ["Warner Bros"]),
 (807, ["Thriller","Drama"], []),
 (210577, ["Thriller","Drama"], []),
 (1726, ["Action","Sci-Fi"], ["Marvel"]),
 (299534, ["Action","Sci-Fi"], ["Marvel"]),
 (118340, ["Action","Sci-Fi"], ["Marvel"]),
 (284054, ["Action","Sci-Fi"], ["Marvel"]),
 (545611, ["Sci-Fi","Comedy"], ["A24"]),
 (376867, ["Drama"], ["A24"]),
 (8587, ["Animation","Drama"], ["Disney"]),
 (109445, ["Animation","Fantasy"], ["Disney"]),
 (277834, ["Animation","Fantasy"], ["Disney"]),
 (808, ["Animation","Comedy"], ["DreamWorks"]),
 (10191, ["Animation","Fantasy"], ["DreamWorks"]),
 (9502, ["Animation","Comedy"], ["DreamWorks"]),
]

def get(path):
    url = f"{BASE}{path}?api_key={KEY}"
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

out = []
for mid, genres, studios in MOVIES:
    try:
        d = get(f"/movie/{mid}")
        imgs = get(f"/movie/{mid}/images")
        cred = get(f"/movie/{mid}/credits")
        director = next((c["name"] for c in cred.get("crew", []) if c.get("job") == "Director"), "")
        backs = sorted(imgs.get("backdrops", []), key=lambda b: (b.get("vote_average", 0), b.get("vote_count", 0)), reverse=True)
        # top 3 distinct, width >= 1280, prefer no language
        frames = []
        for b in backs:
            if b.get("width", 0) < 1280:
                continue
            p = b["file_path"]
            if p not in frames:
                frames.append(p)
            if len(frames) == 3:
                break
        if len(frames) < 3:
            print(f"WARN {mid} only {len(frames)} frames")
        if not frames:
            print(f"SKIP {mid} no frames")
            continue
        year = (d.get("release_date") or "")[:4]
        out.append({
            "id": mid,
            "title": d.get("title"),
            "year": int(year) if year.isdigit() else None,
            "director": director,
            "runtime": d.get("runtime"),
            "genres": genres,
            "studios": studios,
            "frames": [f"https://image.tmdb.org/t/p/w1280{p}" for p in frames],
            "overview": d.get("overview", ""),
        })
        print(f"OK {mid} {d.get('title')} ({year}) {d.get('runtime')}m dir={director} frames={len(frames)}")
    except Exception as e:
        print(f"FAIL {mid}: {e}")
    time.sleep(0.15)

with open("/home/hatch/workspace/cineframe-game/movies.json", "w") as f:
    json.dump(out, f, indent=2)
print(f"TOTAL {len(out)} movies")
