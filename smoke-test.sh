#!/bin/bash
# Checks that a packaged browser starts and renders a page: smoke-test.sh <tarball>
set -euo pipefail

dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
tar xf "$1" -C "$dir" --strip-components=1

page='data:text/html,<body><script>document.body.append(6*7)</script>'
out=$(timeout 60 "$dir/radium-browser-wrapper" --headless --no-sandbox --user-data-dir="$dir/profile" --dump-dom "$page")
grep -q '42</body>' <<< "$out" || { echo "the page didn't render: $out"; exit 1; }
echo "starts and renders"
