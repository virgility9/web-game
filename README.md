# CineFrame - Guess the Movie from One Frame

Pick a genre or a studio. Type a timestamp. A frame from near that moment
appears. Guess the movie.

## Play

1. Pick a **genre** (Action, Sci-Fi, Animation, Horror, Comedy, Drama, Fantasy,
   Thriller) or a **studio** (Pixar, Studio Ghibli, Marvel Animation, MCU, Disney, DreamWorks,
   A24, Warner Bros).
2. Type a timestamp like `00:42:17` (or `42:17`, or `1hr 30min`), drag the slider, or jump to
   Early / Middle / Late. The game deals a film with a still near that moment
   and shows the closest of its 2 or 3 frames.
3. Guess the movie. Casual mode gives 4 choices; Cinephile mode makes you
   type the title (typos and the US/UK Harry Potter title both count).
4. Hints (year, director, runtime) cost points. Casual mode gives you one
   pick - a wrong pick ends the round. Cinephile mode gives you 3 guesses.
   60 seconds per round. If a frame fails to load, another still from the
   same film appears instead. Films you have already played stay out of the
   rotation until you have seen the whole library.

Scoring: correct guess up to 1,000 pts + up to 200 speed bonus. Each extra
frame −150, each hint −100, each wrong guess −150. Best score is saved on
your device.

## The films

2,588 movies, 2 or 3 verified stills each (7,521 frames), with title, year,
director and runtime checked against TMDB on 30 Nov 2026. Frames are TMDB
backdrops served from `image.tmdb.org` - no API key is needed at runtime,
and none is shipped in the site. Every kept frame is a genuine still from
the film - no posters, key art, or promo shots: all candidate backdrops
were CLIP-screened (still vs poster/art, threshold 0.80, validated on
hand-labeled samples; Animation films got a second pass with
animation-specific prompts), plus a hand-checked blocklist
(`frame_blocklist.json`). The first screen left 937 films; a rescue pass
then fetched deeper TMDB backdrops (up to 12 per film) for the dropped
films and the two-frame films and screened them the same way, bringing
1,651 films back and topping 622 up to 3 frames. 204 films are still
dropped for having fewer than 2 verified stills rather than showing
artwork, and their TMDB backdrop pools are exhausted. Avatar and The
Electric State are still gone entirely (each has only 1 provable still
in its 12-backdrop pool); The Ninth Gate survives with 3. Screening
pipeline and scores live in `~/workspace/.framefix` (repo run in
`.framefix/repo/`).

## Deploy

This is a single static file. No build step, no backend, no dependencies.

**Vercel (drag and drop)**
1. Go to vercel.com → Add New → Project → or just drag the `index.html`
   file onto a new project.
2. No build command, no framework preset - it deploys as a static site.

**Vercel (CLI)**
```
npx vercel --prod
```
from this folder.

**Netlify:** drag `index.html` onto app.netlify.com/drop.

**GitHub Pages:** push `index.html` to a repo, then Settings → Pages →
Deploy from branch.

## Files

- `index.html` - the whole game (markup, styles, logic, movie data)
- `movies.json` - the source movie data (title, year, director, runtime,
  genres, studios, 2 or 3 verified frame URLs per film)
- `fetch_data.py` - the script that built the original 42-film
  `movies_curated.json` from TMDB (needs a `TMDB_API_KEY` env var to re-run;
  not needed to deploy)
- `fetch_bulk.py` - the script that expanded the library to 2,792 films
  from TMDB (same env var; resumes from `movies_bulk.json`)
- `build_site.py` - merges the curated + bulk libraries into `movies.json`
  and injects them into `index.html`
- `clean_frames.py` - re-fetches every film's TMDB backdrops and keeps only
  language-free, 1280px+ stills, applying `frame_blocklist.json`; drops
  films with fewer than 3 clean stills (needs a `TMDB_API_KEY` env var)
- `frame_blocklist.json` - verified-bad frames (poster/key art found in
  TMDB backdrops) that no filter may reintroduce

## Notes

- Works on phone and desktop. Your best score is stored in `localStorage`.
- If a frame ever fails to load, the still is a remote TMDB image - check
  your connection; the game itself needs nothing else.
