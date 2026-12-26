# Homepage

The homepage is the public `/` landing page: name, portrait, selected essays, and music/film/games tiles.

## Sub-features

- `home-load` serves `/` with a non-empty title and hero content.
- `home-nav` shows the core navbar links.
- `home-portrait` loads the WebP portrait assets.
- `home-beacon` includes the Cloudflare Web Analytics snippet.

## How to get to it (user POV)

- Open `https://www.rohanprasad.org/` or the local built site at `/`.
- Use the site title/home control from another page.

## Driving it with curl and check_site.rb

Preconditions:

- The production build is served at `http://127.0.0.1:4173`.
- `helpers/verify-site.sh doctor` reports ready.

- **Open home.** Run `curl -sf http://127.0.0.1:4173/`. The HTML title is non-empty and the body contains `Rohan` and `Prasad`.
- **Portrait assets.** The same HTML references `/assets/img/prof_pic-800.webp` and `/assets/img/prof_pic-480.webp`.
- **Nav.** `#navbar` contains `/blog/`, `/music/`, `/work/`, and `/etc/`.
- **Release check.** Run `bundle exec ruby scripts/check_site.rb _site`. Exit code `0`.
- **Proof.** Save the HTML to `/tmp/verify-rohanprasad-site/home.html` and the checker stdout to `/tmp/verify-rohanprasad-site/check_site.txt`.

## Gotchas

- `/` uses the home layout inside the default chrome; assert `[role=main]` or `.home`, not a missing `<main>` tag.
- The unused file `assets/img/home/sapiens-first-mark.png` is allowlisted and is not homepage proof.
- Livereload `bin/serve` is a different process from the helper static server.
