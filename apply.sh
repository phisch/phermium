#!/bin/bash
# Applies the Radium changes to a helium-linux checkout, before it is built.
# apply.sh <checkout> [revision]: the revision is only part of the file names of a release.
set -euo pipefail

radium=$(cd "$(dirname "$0")" && pwd)
platform=$(cd "$1" && pwd)
helium=$platform/helium-chromium

while read -r patch; do
    grep -qxF "$patch" "$helium/patches/series" || { echo "$patch is not in Helium's series, update drop.txt"; exit 1; }
    sed -i "\|^$patch\$|d" "$helium/patches/series"
done < "$radium/drop.txt"

mkdir "$helium/patches/radium"
cp "$radium"/patches/*.patch "$helium/patches/radium"
(cd "$radium/patches" && printf 'radium/%s\n' *.patch) >> "$helium/patches/series"

while IFS='=' read -r flag value; do
    sed -i "/^$flag=/d" "$helium/flags.gn"
    echo "$flag=$value" >> "$helium/flags.gn"
done < "$radium/flags.gn"

"$radium/brand.sh" "$platform" "${2:-1}"
