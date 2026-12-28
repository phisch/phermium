#!/bin/bash
# Starts a build if the newest Helium release has no Radium release yet.
# DRY_RUN=1 only says what it would do.
set -euo pipefail

run() { echo "+ $*"; [ -n "${DRY_RUN:-}" ] || "$@"; }

latest=$(gh api repos/imputnet/helium-linux/releases/latest --jq .tag_name)
[[ $latest =~ ^[0-9]+(\.[0-9]+)+$ ]] || { echo "odd Helium version: $latest"; exit 1; }

releases=$(gh release list --limit 100 --json tagName --jq '.[].tagName')
if grep -q "^${latest//./\\.}-" <<< "$releases"; then
    echo "$latest is released"
    exit
fi

active=$(gh run list --workflow build.yml --limit 20 --json status --jq 'map(select(.status != "completed")) | length')
if [ "$active" != 0 ]; then
    echo "a build is running"
    exit
fi

if [ "$(cat helium_version.txt)" != "$latest" ]; then
    echo "new Helium release: $latest"
    [ -n "${DRY_RUN:-}" ] || echo "$latest" > helium_version.txt
    run git commit -qam "helium $latest"
    run git push -q
else
    # A failed build is tried once more, a cancelled one isn't. A new commit starts over.
    runs=$(gh run list --workflow build.yml --commit "$(git rev-parse HEAD)" --json conclusion --jq '.[].conclusion')
    if [ "$(grep -c . <<< "$runs")" -ge 2 ] || grep -q cancelled <<< "$runs"; then
        echo "$latest was tried already"
        exit
    fi
fi

run gh workflow run build.yml --ref main -f machine="${BUILD_ON:-github}"
