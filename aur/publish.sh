#!/bin/bash
# Publishes a release to the AUR: publish.sh <tag>
# DRY_RUN=1 only builds and tests the package.
set -euo pipefail
cd "$(dirname "$0")"

tag=$1
[[ $tag =~ ^[0-9]+(\.[0-9]+)+-[0-9]+$ ]] || { echo "odd tag: $tag"; exit 1; }
sum() { sha256sum "$1" | cut -d' ' -f1; }

asset=radium-browser-$tag-x86_64_linux.tar.xz
digest=$(gh release view "$tag" --json assets --jq ".assets[] | select(.name == \"$asset\") | .digest")
[[ $digest =~ ^sha256:[0-9a-f]{64}$ ]] || { echo "$asset has no checksum"; exit 1; }

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/package"
cp radium-browser.sh LICENSE.ungoogled-chromium "$work/package"
sed -e "s/@VERSION@/${tag%-*}/" -e "s/@REVISION@/${tag##*-}/" \
    -e "s/@RELEASE_SUM@/${digest#sha256:}/" \
    -e "s/@LAUNCHER_SUM@/$(sum radium-browser.sh)/" \
    -e "s/@LICENSE_SUM@/$(sum LICENSE.ungoogled-chromium)/" PKGBUILD > "$work/package/PKGBUILD"
./test.sh "$work/package"
cat "$work/package/.SRCINFO"
[ -z "${DRY_RUN:-}" ] || exit 0

(umask 077 && printf '%s\n' "$AUR_KEY" > "$work/key")
export GIT_SSH_COMMAND="ssh -i $work/key -o IdentitiesOnly=yes -o UserKnownHostsFile=$PWD/known_hosts"
git clone -q ssh://aur@aur.archlinux.org/radium-browser-bin.git "$work/aur"
cp -R "$work/package/." "$work/aur"
cd "$work/aur"
git add -A
if git diff --cached --quiet; then
    echo "the AUR has $tag already"
    exit
fi
git -c user.name=phisch -c user.email=phisch@users.noreply.github.com commit -qm "$tag"
git push -q origin HEAD:master
echo "published $tag"
