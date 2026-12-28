#!/bin/bash
# Publishes the files in a folder: release.sh <tag> <folder>
set -euo pipefail

tag=$1
helium=${tag%-*}
last=$(git describe --tags --abbrev=0 2>/dev/null || true)

{
    echo "Based on [Helium $helium](https://github.com/imputnet/helium-linux/releases/tag/$helium)."
    if [ -n "$last" ]; then
        changes=$(git log --format='- %s' --invert-grep --grep='^helium [0-9.]*$' "$last..HEAD")
        [ -z "$changes" ] || printf '\n### Changes in Radium\n%s\n' "$changes"
    fi
} > notes.md
cat notes.md

gh release create "$tag" "$2"/* --target "$(git rev-parse HEAD)" --title "Radium $tag" --notes-file notes.md
