# CineFrame — Guess the Movie from One Frame

Pick a genre or a studio. Type a timestamp. A frame from that exact moment
appears. Guess the movie.

## Play

1. Pick a **genre** (Action, Sci-Fi, Animation, Horror, Comedy, Drama, Fantasy,
   Thriller) or a **studio** (Pixar, Studio Ghibli, Marvel, Disney, DreamWorks,
   A24, Warner Bros).
2. Type a timestamp like `00:42:17` (or `42:17`, or `1hr 30min`), drag the slider, or jump to
   Early / Middle / Late. The frame from that moment appears. Each round has
   3 frames to find — early, middle and late in the film.
3. Guess the movie. Casual mode gives 4 choices; Cinephile mode makes you
   type the title (typos and the US/UK Harry Potter title both count) — as
   you type, the closest titles are suggested, so a typo still finds the film.
4. Hints (year, director, runtime) cost points. Casual mode gives you one
   pick — a wrong pick ends the round. Cinephile mode gives you 3 guesses.
   60 seconds per round.

Scoring: correct guess up to 1,000 pts + up to 200 speed bonus. Each extra
frame −150, each hint −100, each wrong guess −150. Best score is saved on
your device.

## The films

2,792 movies, 3 stills each (8,376 frames), with title, year, director
and runtime checked against TMDB on 30 Nov 2026. Frames are TMDB backdrops
served from `image.tmdb.org` — no API key is needed at runtime, and none is
shipped in the site. Every film has real stills — no posters or placeholders.

## Deploy

This is a single static file. No build step, no backend, no dependencies.

**Vercel (drag and drop)**
1. Go to vercel.com → Add New → Project → or just drag the `index.html`
   file onto a new project.
2. No build command, no framework preset — it deploys as a static site.

**Vercel (CLI)**
```
npx vercel --prod
```
from this folder.

**Netlify:** drag `index.html` onto app.netlify.com/drop.

**GitHub Pages:** push `index.html` to a repo, then Settings → Pages →
Deploy from branch.

## Files

- `index.html` — the whole game (markup, styles, logic, movie data)
- `movies.json` — the source movie data (title, year, director, runtime,
  genres, studios, 3 frame URLs per film)
- `fetch_data.py` — the script that built the original 42-film
  `movies_curated.json` from TMDB (needs a `TMDB_API_KEY` env var to re-run;
  not needed to deploy)
- `fetch_bulk.py` — the script that expanded the library to 2,792 films
  from TMDB (same env var; resumes from `movies_bulk.json`)
- `build_site.py` — merges the curated + bulk libraries into `movies.json`
  and injects them into `index.html`

## Notes

- Works on phone and desktop. Your best score is stored in `localStorage`.
- If a frame ever fails to load, the still is a remote TMDB image — check
  your connection; the game itself needs nothing else.
