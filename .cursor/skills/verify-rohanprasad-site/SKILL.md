---
name: verify-rohanprasad-site
description: Drive the built rohanprasad.org Jekyll site locally, run deterministic release checks, and capture proof for homepage, blog, tutor, and navigation/asset journeys.
---

# Verify rohanprasad.org

Use this skill when a change needs proof against the real built site in this repository. The user-facing surface is the static Jekyll site. Tutor books are committed HTML under `etc/tutor/`. Do not drive a server this run did not start.

Helper: `.cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh`

```bash
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh launch
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh doctor
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh drive
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh cleanup
```

Evidence persists in `/tmp/verify-rohanprasad-site/` unless `VERIFY_EVIDENCE_DIR` is set. Default port is `4173` (`VERIFY_PORT`).

## Launch

From the repository root:

```bash
bash bin/build
python3 -m http.server 4173 --bind 127.0.0.1 --directory _site
```

`bash bin/build` regenerates `_generated/` archives and writes `_site/`. Ready means `curl -sf -o /dev/null http://127.0.0.1:4173/` succeeds and `_site/index.html` exists. The helper `launch` command does both steps and waits for HTTP readiness.

Teardown: stop only the PID recorded in `/tmp/verify-rohanprasad-site/server.pid`. Do not kill by process name. `bin/serve` is the live-reload preview on `http://127.0.0.1:4000`; use it only when a journey needs unpublished drafts. Release proof uses the production `_site` build.

This site has one local static tree. Do not start a second server on port 4173.

## Doctor

Read-only:

```bash
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh doctor
```

The instance is worth driving only when `_site/index.html` and `_site/assets/css/main.css` exist, the helper PID is alive, and `http://127.0.0.1:4173/` responds. If doctor fails, rebuild and relaunch. Do not reuse an unrelated process already bound to the port.

## Drive

1. Run the deterministic checks:

```bash
bundle exec ruby tests/check_site_test.rb
bundle exec ruby scripts/check_site.rb _site
```

2. Fetch core routes from the launched server and confirm non-empty `<title>` plus the Cloudflare beacon:

```bash
curl -sf http://127.0.0.1:4173/
curl -sf http://127.0.0.1:4173/blog/
curl -sf http://127.0.0.1:4173/etc/tutor/
```

3. Drive the mapped feature for the change under test. Start with [`features/README.md`](features/README.md). Prefer route paths and stable handles (`#navbar`, `[role=main]`, `main`, `.post-list`, `#ft-gate`) over coordinates.

The helper `drive` command runs the two Ruby checks and the core-route HTTP/DOM assertions. `scripts/check_site.rb` also enforces Tutor chapter word-count ceilings from `scripts/tutor_word_ratchets.json`.

## Evidence

Capture the action and the resulting state:

- `bundle exec ruby scripts/check_site.rb _site` stdout/stderr and exit code
- `bundle exec ruby tests/check_site_test.rb` stdout/stderr and exit code
- HTTP bodies for each driven route
- Optional screenshot of the served page when a browser is available

Write proof under `/tmp/verify-rohanprasad-site/`. Record the feature ID and route with every artifact. Exercise the built public HTML, not unpublished `_pages/reference.md` or excluded RCG output.

## Cleanup

```bash
bash .cursor/skills/verify-rohanprasad-site/helpers/verify-site.sh cleanup
```

Stop the helper server PID. Leave `/tmp/verify-rohanprasad-site/` in place. `_site/` and `_generated/` are gitignored build output; do not commit them. Confirm `git status` is clean apart from the intended source change.

## Helpers

`helpers/verify-site.sh` is the executable entry point:

- `launch` builds `_site`, starts `python3 -m http.server` on `127.0.0.1:4173`, and waits until `/` responds
- `doctor` checks build artifacts, PID, and HTTP readiness
- `drive` runs `tests/check_site_test.rb`, `scripts/check_site.rb`, and core-route title/beacon checks
- `cleanup` stops the recorded PID and keeps evidence
