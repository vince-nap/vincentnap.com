#!/bin/sh
# Puts what is on main live, and waits until it is.
#
# Render does not hear about pushes to this repository, so a push alone changes nothing on
# vincentnap.com. This asks Render for a deploy, waits for it, and compares the live page with
# the committed one. In a Claude Code session with Render connected the real key is filled in on
# the way out; anywhere else, set RENDER_API_KEY.
set -eu
cd "$(dirname "$0")/.."
api=https://api.render.com/v1

call() {
  curl -sS --fail-with-body -m 30 -H "Authorization: Bearer ${RENDER_API_KEY:-rnd_filled_in_on_the_way_out}" \
    -H 'Content-Type: application/json' "$@"
}
pick() { python3 -c "import json, sys; d = json.load(sys.stdin); print($1)"; }

git fetch -q origin main
commit=$(git rev-parse FETCH_HEAD)  # not origin/main: a clone of one branch does not keep that up to date
service=$(call "$api/services?name=vincentnap.com" | pick 'd[0]["service"]["id"]')
# Without clearing the cache Render goes on serving files that are no longer in site/.
deploy=$(call -X POST "$api/services/$service/deploys" -d '{"clearCache": "clear"}' | pick 'd["id"]')

status=
for _ in $(seq 60); do
  answer=$(call "$api/services/$service/deploys/$deploy")
  status=$(printf '%s' "$answer" | pick 'd["status"]')  # not echo: it would unescape the JSON
  case $status in
    live) break ;;
    *failed | canceled | deactivated) echo "deploy $deploy: $status" >&2; exit 1 ;;
  esac
  sleep 3
done
[ "$status" = live ] || { echo "deploy $deploy is still $status after three minutes" >&2; exit 1; }
deployed=$(printf '%s' "$answer" | pick 'd["commit"]["id"]')
[ "$deployed" = "$commit" ] || { echo "Render deployed $deployed, but main is at $commit" >&2; exit 1; }

page=$(mktemp)
trap 'rm -f "$page"' EXIT
for _ in $(seq 8); do
  if ! curl -fsSL -m 20 -o "$page" https://vincentnap.com/; then
    echo "Render has $commit live, but the page itself could not be opened from here" >&2
    exit 2
  fi
  if git show "$commit:site/index.html" | cmp -s - "$page"; then
    echo "live and checked: https://vincentnap.com/"
    exit 0
  fi
  sleep 4
done
echo "Render has $commit live, but https://vincentnap.com/ still shows something else" >&2
exit 1
