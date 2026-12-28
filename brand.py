"""Renames the browser to Radium. Helium's services, partners and terms keep their name."""

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ICON = ROOT / "icon"

# These still belong to Helium.
KEPT = r"services?|servers?|push server|Partner|Authors"
NAME = rf"(?<![\w.])Helium(?!\w|[ -](?:{KEPT})\b)"
KEPT_MESSAGES = {"IDS_HELIUM_ONBOARDING_PARTNER_TITLE", "IDS_HELIUM_ONBOARDING_PARTNER_TOOLTIP"}

# file in icon/: names in Helium's resources folder
RESOURCES = {
    "flat.icon": ["branding/product_logo.icon"],
    "color.icon": ["branding/product_logo_color.icon"],
    "radium.svg": ["branding/product_logo.svg"],
    "wordmark-black-32.png": ["branding/product_logo.png"],
    "wordmark-black-64.png": ["branding/product_logo_200.png"],
    "wordmark-white-32.png": ["branding/product_logo_white.png"],
    "wordmark-white-64.png": ["branding/product_logo_white_200.png"],
    "flat-22.png": ["branding/product_logo_22_mono.png"],
    "flat-16.png": ["favicons/favicon_ntp_16.png"],
    "flat-32.png": ["favicons/favicon_ntp_32.png"],
    "128.png": ["branding/onboarding_favicon.png"],
    "256.avif": ["branding/onboarding_browser.avif"],
}


def replace(path, *pairs):
    """Replaces every pair in a file, and fails if one of them isn't there."""
    text = path.read_text()
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"{path} has no {old!r}, update brand.py")
        text = text.replace(old, new)
    path.write_text(text)


def strings(helium):
    utils = helium / "utils"
    replace(
        utils / "name_substitution_utils.py",
        (r"r'\1helium://'", r"r'\1radium://'"),
        ("    (r'(?:Google )?Chrom", "    (r'Chromium Authors', r'Helium Authors'),\n    (r'(?:Google )?Chrom"),
        (r"(?!\w)', r'Helium'),", rf"(?!\w)', r'Radium')," + f"\n    (r'{NAME}', r'Radium'),"),
        # The setup page can't read its strings with an XML declaration.
        ("xml_declaration=True), fp_map", "xml_declaration=text.startswith('<?xml')), fp_map"),
        ("    had_any_match = False\n\n    if msg.text:",
         f"    had_any_match = False\n    if msg.get('name') in {sorted(KEPT_MESSAGES)}:\n        return False\n\n    if msg.text:"),
    )
    path = utils / "name_substitution.py"
    text = path.read_text()
    start, end = text.index("before_after = ["), text.index("]", text.index("before_after = ["))
    text = text[:start] + text[start:end].replace("helium://", "radium://").replace("Helium", "Radium") + text[end:]
    path.write_text(text)


def translations(helium):
    i18n = helium / "i18n"
    rename = lambda s: re.sub(NAME, "Radium", s)

    path = i18n / "source.gen.json"
    source = json.loads(path.read_text())
    for entry in source:
        if entry["name"] not in KEPT_MESSAGES:
            entry["message"] = rename(entry["message"])
    path.write_text(json.dumps(source, ensure_ascii=False))

    for path in (i18n / "translations").glob("*.json"):
        entries = json.loads(path.read_text())
        for entry in filter(None, entries):
            if entry["name"] in KEPT_MESSAGES:
                continue
            entry["source"] = rename(entry["source"])
            # Other languages order the words differently, so messages that also
            # name the services can't be told apart and keep Helium.
            if "Helium" not in entry["source"]:
                entry["message"] = entry["message"].replace("Helium", "Radium")
        path.write_text(json.dumps(entries, ensure_ascii=False))


def resources(helium):
    folder = helium / "resources"
    for name, targets in RESOURCES.items():
        for target in targets:
            shutil.copy(ICON / name, folder / target)

    # The icon is drawn for each size, so it isn't scaled.
    path = folder / "generate_resources.txt"
    text, count = re.subn(
        r"^branding/app_icon/raw\.png (\d+) ", r"branding/app_icon/\1.png ", path.read_text(), flags=re.M)
    if not count:
        raise SystemExit("generate_resources.txt has no icon sizes, update brand.py")
    path.write_text(text)
    for size in re.findall(r"app_icon/(\d+)\.png", text):
        shutil.copy(ICON / f"{size}.png", folder / "branding/app_icon")

    with (folder / "helium_resources.txt").open("a") as file:
        file.write("\nbranding/onboarding_favicon.png components/helium_onboarding/public/favicon.png\n")
        file.write("branding/onboarding_browser.avif components/helium_onboarding/node_modules/nonfree-icons/browsers/helium.avif\n")


def package(platform, revision):
    replace(platform / "package/helium.desktop",
            ("Name=Helium", "Name=Radium"), ("Exec=helium", "Exec=radium-browser"), ("Icon=helium", "Icon=radium-browser"))
    replace(platform / "scripts/package.sh",
            ('_app_name="helium"', '_app_name="radium-browser"'),
            ("--print)", f"--print)-{revision}"),
            ("|imputnet|helium-linux|", "|phisch|radium-browser|"),
            ('helium.desktop" "$_tarball_dir"', 'helium.desktop" "$_tarball_dir/radium-browser.desktop"'),
            ('helium.desktop" "$_app_dir"', 'helium.desktop" "$_app_dir/radium-browser.desktop"'),
            ('"$_tarball_dir/helium-wrapper"', '"$_tarball_dir/radium-browser-wrapper"'),
            ("$_app_dir/helium.png", "$_app_dir/radium-browser.png"),
            ("apps/helium.png", "apps/radium-browser.png"),
            ('APPIMAGETOOL_APP_NAME="Helium"', 'APPIMAGETOOL_APP_NAME="Radium"'))


def brand(platform, revision):
    helium = platform / "helium-chromium"
    strings(helium)
    translations(helium)
    resources(helium)
    package(platform, revision)
