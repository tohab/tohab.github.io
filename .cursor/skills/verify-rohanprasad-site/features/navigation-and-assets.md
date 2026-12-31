# Navigation and assets

Core routes share one navbar, resolve internal assets, carry the Cloudflare beacon, and keep unused images plus CSS font declarations from drifting.

## Sub-features

- `nav-core` exposes `/blog/`, `/music/`, `/work/`, `/etc/`, and `/etc/tutor/` from `#navbar` on core routes including `/tree/`.
- `links-internal` resolves built `href`/`src`/`srcset` and CSS `url()` targets.
- `beacon-public` requires the Cloudflare snippet on public non-redirect HTML.
- `assets-unused` flags unreferenced `assets/img/` files except the explicit allowlist.
- `css-sanity` keeps the key responsive markers. `icons` requires a style in `_sass/_icons.scss` for every icon class used.

## How to get to it (user POV)

- Use the navbar from `/`, `/blog/`, `/music/`, `/work/`, `/etc/`, or `/tree/`.
- Open `/etc/` and choose films, games, or tutor.

## Driving it with curl and check_site.rb

Preconditions:

- The production build is served at `http://127.0.0.1:4173`.
- `helpers/verify-site.sh doctor` reports ready.

- **Core routes.** `curl -sf` each of `/`, `/blog/`, `/music/`, `/work/`, `/etc/`, `/etc/tutor/`, `/tree/`. Each response has a non-empty title.
- **Nav links.** In `/blog/` HTML, `#navbar a[href]` includes `/blog/`, `/music/`, `/work/`, `/etc/`, and `/etc/tutor/`.
- **Tree.** `curl -sf http://127.0.0.1:4173/tree/` includes `#ft-gate` and the beacon.
- **Release check.** Run `bundle exec ruby scripts/check_site.rb _site`. Exit code `0` covers broken internal links, missing beacon, legacy `/tutor/` sitemap URLs, unused images, and CSS sanity.
- **Broken-variant proof.** Run `bundle exec ruby tests/check_site_test.rb`. Exit code `0` after the fixture mutations fail as expected.
- **Proof.** Save checker output and one core-route HTML file under `/tmp/verify-rohanprasad-site/`.

## Gotchas

- `/meet/` and `/tutor/` redirect stubs may omit the beacon.
- `assets/img/home/sapiens-first-mark.png` is allowlisted with a TODO; do not treat its presence as a homepage design change.
- `/tree/` is `nav: false` in the public navbar but still includes `#navbar` chrome and must keep core links intact.
- External links are out of scope for the offline release check.
