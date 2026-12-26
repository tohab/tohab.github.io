# Blog

The blog index lists posts at `/blog/` with eight posts per page and a second page at `/blog/page/2/`.

## Sub-features

- `blog-index` serves `/blog/` with a non-empty title and post list.
- `blog-pagination` shows eight posts on page 1.
- `blog-page-2` serves `/blog/page/2/`.
- `blog-nav` keeps the core navbar intact.

## How to get to it (user POV)

- Choose `blog` in the navbar.
- Open `/blog/` directly.
- Follow the pagination control to page 2.

## Driving it with curl and check_site.rb

Preconditions:

- The production build is served at `http://127.0.0.1:4173`.
- `helpers/verify-site.sh doctor` reports ready.

- **Open blog.** Run `curl -sf http://127.0.0.1:4173/blog/`. Title is non-empty and `.post-list` is present.
- **Pagination.** Count `.post-list > li` in that HTML. The release check requires 8.
- **Page 2.** Run `curl -sf http://127.0.0.1:4173/blog/page/2/`. HTTP 200 and a non-empty title.
- **Release check.** Run `bundle exec ruby scripts/check_site.rb _site`. Exit code `0`.
- **Proof.** Save `/tmp/verify-rohanprasad-site/blog.html` and the checker output.

## Gotchas

- Pagination is enforced from `_pages/blog.md` `per_page`; do not hardcode a different count in a one-off script.
- Hover previews are disabled in `_config.yml`; missing preview cards are not a failure.
- Tag and year archives live under `/blog/` after `bin/sync_archives.rb`; a stale `_generated/` tree can hide new tags.
