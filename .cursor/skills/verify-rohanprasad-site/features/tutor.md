# Tutor

Tutor is the public method-book hub at `/etc/tutor/`. Legacy `/tutor/` URLs remain HTML redirects only.

## Sub-features

- `tutor-hub` serves `/etc/tutor/` with title, nav, and main content.
- `tutor-legacy-redirect` keeps `/tutor/` as a redirect stub to `/etc/tutor/`.
- `tutor-sitemap` keeps `/tutor/` out of `sitemap.xml`.
- `tutor-beacon` includes the Cloudflare beacon on `/etc/tutor/` and omits it on the redirect stub.
- `tutor-word-ratchet` keeps each Tutor chapter at or below the ceiling in `scripts/tutor_word_ratchets.json`.

## How to get to it (user POV)

- Choose `etc.` then `tutor` in the navbar.
- Open `/etc/tutor/` directly.
- An old `/tutor/` bookmark redirects to `/etc/tutor/`.

## Driving it with curl and check_site.rb

Preconditions:

- The production build is served at `http://127.0.0.1:4173`.
- `helpers/verify-site.sh doctor` reports ready.

- **Open hub.** Run `curl -sf http://127.0.0.1:4173/etc/tutor/`. Title contains `Tutor`, `#navbar` is present, and `<main id="main">` has text.
- **Legacy redirect.** Run `curl -sf http://127.0.0.1:4173/tutor/`. HTML contains `url=/etc/tutor/` and does not need the beacon.
- **Sitemap.** Read `_site/sitemap.xml`. No `<loc>` path is `/tutor/` or under `/tutor/`.
- **Release check.** Run `bundle exec ruby scripts/check_site.rb _site`. Exit code `0`. This includes the Tutor chapter word-count ratchet against `scripts/tutor_word_ratchets.json`.
- **Ratchet regression.** Run `bundle exec ruby tests/check_site_test.rb`. Exit code `0` after fixture chapters at or below baseline pass, an over-ceiling mutant fails with `fix:`, and a new untracked chapter fails with `fix:`.
- **Proof.** Save `/tmp/verify-rohanprasad-site/etc-tutor.html`, `/tmp/verify-rohanprasad-site/tutor-redirect.html`, and checker output.

## Gotchas

- `/etc/tutor/` is committed static HTML, not a Jekyll `_pages` file.
- Redirect stubs under `/tutor/` may omit the Cloudflare beacon.
- Tutor book rebuilds belong to `.github/workflows/tutor.yml`; this journey checks the published site output, not LilyPond/WeasyPrint.
- Word-count ceilings live in `scripts/tutor_word_ratchets.json`. Intentional chapter expansion requires raising that file's integer and committing it with the chapter. See `docs/build-validation.md`.
