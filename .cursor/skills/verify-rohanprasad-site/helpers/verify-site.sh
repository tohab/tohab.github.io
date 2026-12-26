#!/usr/bin/env bash
# Helper for .cursor/skills/verify-rohanprasad-site
# Usage:
#   helpers/verify-site.sh launch|doctor|drive|cleanup
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
EVIDENCE_DIR="${VERIFY_EVIDENCE_DIR:-/tmp/verify-rohanprasad-site}"
PORT="${VERIFY_PORT:-4173}"
PID_FILE="${EVIDENCE_DIR}/server.pid"
BASE_URL="http://127.0.0.1:${PORT}"

mkdir -p "$EVIDENCE_DIR"
cd "$ROOT"

if ! command -v bundle >/dev/null 2>&1; then
  for gem_bin in "$HOME/.local/share/gem/ruby/3.4.0/bin" "$HOME/.gem/ruby/3.4.0/bin"; do
    if [[ -x "$gem_bin/bundle" ]]; then
      export PATH="$gem_bin:$PATH"
      break
    fi
  done
fi

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "missing command: $1" >&2
    exit 1
  }
}

launch() {
  need_cmd bundle
  need_cmd python3
  need_cmd curl
  bash bin/build
  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "server already running pid=$(cat "$PID_FILE")"
  else
    python3 -m http.server "$PORT" --bind 127.0.0.1 --directory _site \
      >"${EVIDENCE_DIR}/server.log" 2>&1 &
    echo $! >"$PID_FILE"
  fi
  for _ in $(seq 1 40); do
    if curl -sf -o /dev/null "${BASE_URL}/"; then
      echo "ready ${BASE_URL}/"
      return 0
    fi
    sleep 0.25
  done
  echo "site did not become ready at ${BASE_URL}/" >&2
  exit 1
}

doctor() {
  need_cmd curl
  local ok=0
  [[ -f _site/index.html ]] || { echo "missing _site/index.html"; ok=1; }
  [[ -f _site/assets/css/main.css ]] || { echo "missing _site/assets/css/main.css"; ok=1; }
  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "server pid=$(cat "$PID_FILE") port=${PORT}"
  else
    echo "verification server is not running"
    ok=1
  fi
  if curl -sf -o /dev/null "${BASE_URL}/"; then
    echo "http ${BASE_URL}/ responds"
  else
    echo "http ${BASE_URL}/ is not reachable"
    ok=1
  fi
  return "$ok"
}

drive() {
  need_cmd bundle
  need_cmd curl
  bundle exec ruby tests/check_site_test.rb | tee "${EVIDENCE_DIR}/check_site_test.txt"
  bundle exec ruby scripts/check_site.rb _site | tee "${EVIDENCE_DIR}/check_site.txt"
  local route
  for route in / /blog/ /music/ /work/ /etc/ /etc/tutor/ /tree/; do
    local slug
    slug="$(echo "$route" | sed 's#^/##; s#/$##; s#/#-#g')"
    [[ -z "$slug" ]] && slug=home
    curl -sf "${BASE_URL}${route}" >"${EVIDENCE_DIR}/${slug}.html"
    python3 - "$EVIDENCE_DIR/${slug}.html" "$route" <<'PY'
import sys
from html.parser import HTMLParser
from pathlib import Path

path, route = sys.argv[1], sys.argv[2]
html = Path(path).read_text(encoding="utf-8", errors="replace")

class TitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._in_title = False
        self.title = []
    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
    def handle_data(self, data):
        if self._in_title:
            self.title.append(data)

parser = TitleParser()
parser.feed(html)
title = "".join(parser.title).strip()
if not title:
    raise SystemExit(f"{route}: empty title")
if "cloudflareinsights.com/beacon.min.js" not in html:
    raise SystemExit(f"{route}: missing Cloudflare beacon")
print(f"{route}: title={title!r} bytes={len(html)}")
PY
  done | tee "${EVIDENCE_DIR}/http-dom.txt"
}

cleanup() {
  if [[ -f "$PID_FILE" ]]; then
    local pid
    pid="$(cat "$PID_FILE")"
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid" || true
      wait "$pid" 2>/dev/null || true
    fi
    rm -f "$PID_FILE"
  fi
  echo "cleaned server; evidence remains in ${EVIDENCE_DIR}"
}

case "${1:-}" in
  launch) launch ;;
  doctor) doctor ;;
  drive) drive ;;
  cleanup) cleanup ;;
  *)
    echo "usage: $0 launch|doctor|drive|cleanup" >&2
    exit 2
    ;;
esac
