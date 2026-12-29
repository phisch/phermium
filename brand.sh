#!/bin/bash
# Renames the browser to Radium. Helium's services, partners and terms keep their name.
# brand.sh <checkout> <revision>
set -euo pipefail
export LC_ALL=C.UTF-8

icon=$(cd "$(dirname "$0")" && pwd)/icon
platform=$1
revision=$2
helium=$platform/helium-chromium

name='(?<![\w.])Helium(?!\w|[ -](?:services?|servers?|push server|Partner|Authors)\b)'
kept_messages="'IDS_HELIUM_ONBOARDING_PARTNER_TITLE', 'IDS_HELIUM_ONBOARDING_PARTNER_TOOLTIP'"

# replace <file> [<old> <new>]...: fails if one of them isn't there
replace() {
    local file=$1 text
    text=$(<"$file")
    shift
    while [ $# -gt 0 ]; do
        [[ $text == *"$1"* ]] || { echo "$file has no '$1', update brand.sh"; exit 1; }
        text=${text//"$1"/"$2"}
        shift 2
    done
    printf '%s\n' "$text" > "$file"
}

### Strings

# The setup page can't read its strings with an XML declaration.
replace "$helium/utils/name_substitution_utils.py" \
    "r'\1helium://'" "r'\1radium://'" \
    "    (r'(?:Google )?Chrom" "    (r'Chromium Authors', r'Helium Authors'),
    (r'(?:Google )?Chrom" \
    "(?!\w)', r'Helium')," "(?!\w)', r'Radium'),
    (r'$name', r'Radium')," \
    "xml_declaration=True), fp_map" "xml_declaration=text.startswith('<?xml')), fp_map" \
    "    had_any_match = False

    if msg.text:" "    had_any_match = False
    if msg.get('name') in [$kept_messages]:
        return False

    if msg.text:"

sed -i '/before_after = \[/,/\]/ { s|helium://|radium://|g; s/Helium/Radium/g }' "$helium/utils/name_substitution.py"

# Texts in the code, like the button on the Chrome Web Store. Comments stay.
find "$helium/chromium" -type f \( -name '*.cc' -o -name '*.h' -o -name '*.js' -o -name '*.ts' -o -name '*.html' \) -print0 |
    name=${name/'[ -]('/'["\s-]+('} xargs -0 perl -0pi -e \
        's{^\s*(?://|/?\*).*$(*SKIP)(*F)|$ENV{name}(?!["\s]+flag\b)}{Radium}mg'

### Translations

# translate <file> <filter>: for every message that isn't kept
translate() {
    jq --arg name "$name" --argjson kept "[${kept_messages//\'/\"}]" \
        "map(if . == null or (.name | IN(\$kept[])) then . else $2 end)" "$1" > "$1.new"
    mv "$1.new" "$1"
}

translate "$helium/i18n/source.gen.json" '.message |= gsub($name; "Radium")'

# Other languages order the words differently, so messages that also name the
# services can't be told apart and keep Helium.
for file in "$helium"/i18n/translations/*.json; do
    translate "$file" '
        .source |= gsub($name; "Radium")
        | if .source | contains("Helium") then . else .message |= gsub("Helium"; "Radium") end'
done

### Icons

resources=$helium/resources
branding=$resources/branding
cp "$icon/flat.icon" "$branding/product_logo.icon"
cp "$icon/color.icon" "$branding/product_logo_color.icon"
cp "$icon/radium.svg" "$branding/product_logo.svg"
cp "$icon/wordmark-black-32.png" "$branding/product_logo.png"
cp "$icon/wordmark-black-64.png" "$branding/product_logo_200.png"
cp "$icon/wordmark-white-32.png" "$branding/product_logo_white.png"
cp "$icon/wordmark-white-64.png" "$branding/product_logo_white_200.png"
cp "$icon/flat-22.png" "$branding/product_logo_22_mono.png"
cp "$icon/flat-16.png" "$resources/favicons/favicon_ntp_16.png"
cp "$icon/flat-32.png" "$resources/favicons/favicon_ntp_32.png"
cp "$icon/128.png" "$branding/onboarding_favicon.png"
cp "$icon/256.avif" "$branding/onboarding_browser.avif"

# The icon is drawn for each size, so it isn't scaled.
sed -i -E 's|^branding/app_icon/raw\.png ([0-9]+) |branding/app_icon/\1.png |' "$resources/generate_resources.txt"
sizes=$(grep -oP 'app_icon/\K[0-9]+(?=\.png)' "$resources/generate_resources.txt") \
    || { echo "generate_resources.txt has no icon sizes, update brand.sh"; exit 1; }
for size in $sizes; do
    cp "$icon/$size.png" "$branding/app_icon"
done

cat >> "$resources/helium_resources.txt" <<END

branding/onboarding_favicon.png components/helium_onboarding/public/favicon.png
branding/onboarding_browser.avif components/helium_onboarding/node_modules/nonfree-icons/browsers/helium.avif
END

### Package

replace "$platform/package/helium.desktop" \
    Name=Helium Name=Radium \
    Exec=helium Exec=radium-browser \
    Icon=helium Icon=radium-browser

replace "$platform/scripts/package.sh" \
    '_app_name="helium"' '_app_name="radium-browser"' \
    '--print)' "--print)-$revision" \
    '|imputnet|helium-linux|' '|phisch|radium-browser|' \
    'helium.desktop" "$_tarball_dir"' 'helium.desktop" "$_tarball_dir/radium-browser.desktop"' \
    'helium.desktop" "$_app_dir"' 'helium.desktop" "$_app_dir/radium-browser.desktop"' \
    '"$_tarball_dir/helium-wrapper"' '"$_tarball_dir/radium-browser-wrapper"' \
    '$_app_dir/helium.png' '$_app_dir/radium-browser.png' \
    apps/helium.png apps/radium-browser.png \
    'APPIMAGETOOL_APP_NAME="Helium"' 'APPIMAGETOOL_APP_NAME="Radium"'
