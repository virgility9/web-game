"""Bulk-fetch thousands of movies from TMDB for CineFrame.

Phase 1: discover candidate IDs (popular, top-rated, per-genre, per-studio).
Phase 2: one details call per movie with append_to_response=images,credits,
         keeping only films with a runtime and 3+ wide backdrops.
Checkpoints to movies_bulk.json every 50 movies, so a restart resumes.
Needs TMDB_API_KEY in the environment.
"""
import json
import os
import threading
import time
import urllib.error
import urllib.request

KEY = os.environ.get("TMDB_API_KEY", "")
if not KEY:
    raise SystemExit("Set TMDB_API_KEY")
BASE = "https://api.themoviedb.org/3"
OUT = "/home/hatch/workspace/cineframe-game"
SLEEP = 0.3

GENRE_IDS = {"Action": 28, "Sci-Fi": 878, "Animation": 16, "Horror": 27,
             "Comedy": 35, "Drama": 18, "Fantasy": 14, "Thriller": 53}
GENRE_NAMES = {28: "Action", 878: "Sci-Fi", 16: "Animation", 27: "Horror",
               35: "Comedy", 18: "Drama", 14: "Fantasy", 53: "Thriller"}
COMPANIES = {"Pixar": 3, "Disney": 2, "Marvel": 420, "A24": 41077,
             "Warner Bros": 174, "DreamWorks": 521, "Studio Ghibli": 10342}
STUDIO_MATCH = [
    ("Pixar", lambda n: "Pixar" in n),
    ("Studio Ghibli", lambda n: "Studio Ghibli" in n),
    ("Marvel", lambda n: "Marvel Studios" in n),
    ("Disney", lambda n: "Walt Disney Pictures" in n or n.strip() == "Disney"),
    ("DreamWorks", lambda n: "DreamWorks Animation" in n),
    ("A24", lambda n: n.strip() == "A24"),
    ("Warner Bros", lambda n: "Warner Bros. Pictures" in n),
]


def get(path, retries=4):
    url = f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 10 * (attempt + 1)
                print(f"  429 on {path}, sleeping {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError(f"failed after retries: {path}")


_throttle = {"lock": threading.Lock(), "last": 0.0}


def throttled_get(path):
    with _throttle["lock"]:
        wait = 0.28 - (time.time() - _throttle["last"])
        if wait > 0:
            time.sleep(wait)
        _throttle["last"] = time.time()
    return get(path)


def discover(params, pages):
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(i, f"/discover/movie?{params}&page={p}")
            for i, p in enumerate(range(1, pages + 1), 1)]
    out = {}

    def run(job):
        i, path = job
        return i, throttled_get(path).get("results", [])

    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, results in ex.map(run, jobs):
            out[i] = [r["id"] for r in results]
    ids = []
    for i in sorted(out):
        ids.extend(out[i])
    return ids


def main():
    # ---- Phase 1: candidates ----
    cands, seen = [], set()

    def add(ids):
        for i in ids:
            if i not in seen:
                seen.add(i)
                cands.append(i)

    print("discover: popular", flush=True)
    add(discover("sort_by=popularity.desc", 25))
    print("discover: top rated", flush=True)
    add(discover("sort_by=vote_average.desc&vote_count.gte=1000", 25))
    for name, gid in GENRE_IDS.items():
        print(f"discover: genre {name}", flush=True)
        add(discover(f"sort_by=popularity.desc&with_genres={gid}", 20))
    for name, cid in COMPANIES.items():
        pages = {"Pixar": 3, "Disney": 20, "Marvel": 4, "A24": 10,
                 "Warner Bros": 25, "DreamWorks": 6, "Studio Ghibli": 2}[name]
        print(f"discover: studio {name}", flush=True)
        add(discover(f"sort_by=popularity.desc&with_companies={cid}", pages))
    with open(f"{OUT}/candidates.json", "w") as f:
        json.dump(cands, f)
    print(f"CANDIDATES {len(cands)}", flush=True)

    # ---- Phase 2: details, 8 workers behind a shared rate limiter ----
    # TMDB allows 40 requests / 10s; request starts are spaced 0.28s apart
    # (~3.5/s) so latency overlaps instead of adding up.
    from concurrent.futures import ThreadPoolExecutor, as_completed

    curated = json.load(open(f"{OUT}/movies_curated.json"))
    curated_ids = {m["id"] for m in curated}
    bulk_path = f"{OUT}/movies_bulk.json"
    done = []
    done_ids = set()
    if os.path.exists(bulk_path):
        done = json.load(open(bulk_path))
        done_ids = {m["id"] for m in done}
        print(f"resuming from checkpoint: {len(done)} already saved", flush=True)
    todo = [mid for mid in cands if mid not in curated_ids and mid not in done_ids]
    print(f"details to fetch: {len(todo)}", flush=True)

    def fetch_one(mid):
        try:
            d = throttled_get(f"/movie/{mid}?append_to_response=images,credits")
        except Exception as e:
            print(f"FAIL {mid}: {e}", flush=True)
            return None
        if d.get("adult") or not d.get("runtime") or not d.get("release_date"):
            return "skip"
        backs = sorted(d.get("images", {}).get("backdrops", []),
                       key=lambda b: (b.get("vote_average", 0), b.get("vote_count", 0)),
                       reverse=True)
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
            return "skip"
        genres = sorted({GENRE_NAMES[g["id"]] for g in d.get("genres", [])
                         if g["id"] in GENRE_NAMES})
        if not genres:
            return "skip"
        studios = []
        for sname, pred in STUDIO_MATCH:
            if any(pred(c.get("name", "")) for c in d.get("production_companies", [])):
                studios.append(sname)
        director = next((c["name"] for c in d.get("credits", {}).get("crew", [])
                         if c.get("job") == "Director"), "")
        year = (d.get("release_date") or "")[:4]
        return {
            "id": mid,
            "title": d.get("title"),
            "year": int(year) if year.isdigit() else None,
            "director": director,
            "runtime": d.get("runtime"),
            "genres": genres,
            "studios": studios,
            "frames": [f"https://image.tmdb.org/t/p/w1280{p}" for p in frames],
        }

    skipped = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_one, mid): mid for mid in todo}
        for n, fut in enumerate(as_completed(futs), 1):
            res = fut.result()
            if res is None:
                continue
            if res == "skip":
                skipped += 1
                continue
            done.append(res)
            if len(done) % 100 == 0:
                with open(bulk_path, "w") as f:
                    json.dump(done, f, indent=2)
                print(f"saved {len(done)} (finished {n}/{len(todo)})", flush=True)
    with open(bulk_path, "w") as f:
        json.dump(done, f, indent=2)
    print(f"DONE bulk={len(done)} skipped={skipped} curated={len(curated)}", flush=True)


if __name__ == "__main__":
    main()
