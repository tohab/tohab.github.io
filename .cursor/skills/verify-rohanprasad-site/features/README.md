# rohanprasad.org verification map

This directory is the maintained source for verifying the public Jekyll site. Read this index, then drive the matching feature file.

## Baseline preconditions

- Build with `bash bin/build` and serve `_site` at `http://127.0.0.1:4173`.
- Run `helpers/verify-site.sh doctor` and require `_site/index.html`, a live helper PID, and HTTP 200 on `/`.
- Keep evidence in `/tmp/verify-rohanprasad-site/`.
- Never drive a server this verification run did not start.

## Driving conventions

- Start from the production `_site` build unless a journey says otherwise.
- Prefer route paths and stable handles (`#navbar`, `[role=main]`, `main`, `.post-list`) over CSS position.
- Treat helper commands as literal.
- Use `curl` for HTML/DOM proof. Use a browser only when a journey needs interaction the static HTML cannot show.
- Cleanup stops the helper server and keeps proof artifacts.

## Proof and skip reporting

- Capture the request or check command and the resulting HTML or checker output.
- Record the feature ID and route with every artifact.
- Report an unreachable path with the attempted command and the unmet precondition.
- Do not treat a different route as proof of a skipped entry point.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph. It then uses exactly four H2 sections in this order: `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, and `Gotchas`.

## Features

- [Homepage](./homepage.md) covers `/`, hero content, and outbound home links.
- [Blog](./blog.md) covers `/blog/`, eight-post pagination, and page 2.
- [Tutor](./tutor.md) covers `/etc/tutor/`, the legacy `/tutor/` redirect, and sitemap exclusion.
- [Navigation and assets](./navigation-and-assets.md) covers core nav, internal links, beacon, unused images, and CSS sanity.
