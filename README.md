# eotc-site — endofthecircle.com

Hand-built static site for End Of The Circle, hosted on Cloudflare Workers (static assets).

## Editing

All words, artists, releases and hero slides live at the top of `build.py` (the CONTENT section). Styles are in `src/assets/css/site.css`.

```
python3 build.py            # builds public/ for Cloudflare
python3 build.py preview    # builds preview/ — open preview/index.html straight from a folder
```

## Deploying

1. Push this folder to a GitHub repo named `eotc-site`.
2. Cloudflare dashboard → Workers & Pages → Create → Import a repository → pick `eotc-site`.
   - Build command: leave empty (the built site in `public/` is committed), or `python3 build.py`
   - Deploy command: `npx wrangler deploy` (reads `wrangler.jsonc`, serves `public/`)
   - After editing `build.py`, run `python3 build.py` and commit `public/` with it.
3. Every push to `main` goes live; other branches get preview links.
4. Custom domain: add `endofthecircle.com` under the Worker's Settings → Domains & Routes **only at launch** — until then the domain keeps pointing at Squarespace (see the Cloudflare move plan).

## While it's a work in progress

- Every page carries `noindex` and `robots.txt` blocks search engines. Remove both at launch.
- Photo slots are labelled boxes; the list of what's needed is in `PHOTOS.md`.
- The wordmark font (Seraphic Organism, Channel Zero, 1997) is a 1990s freeware-era font: confirm its license before launch.
