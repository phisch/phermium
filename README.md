<div align="center">
  <img src="icon/phermium.svg" alt="" width="128">
  <h1>Phermium</h1>
</div>

A browser for Linux x86_64, based on
[Helium](https://github.com/imputnet/helium). Not affiliated with Helium,
please report issues here and not there.

## Changes

- Chromecast discovery works again: mDNS and DIAL are enabled, and the page
  context menu has its Cast item.
- More theme colors, see [Theme colors](#theme-colors).
- Menus and the address bar popup have an outline.
- Classic layout: the active tab is connected to the toolbar, like in Chromium.
  This can be turned off in the settings, under Appearance.
- Vertical tabs: the address bar lines up with the page, and the outline of the
  page is complete.
- Vertical tabs: more space at the sides, and a new tab button with a
  background. The button can be turned back in the settings, under Appearance.
- Vertical tabs: the page keeps a rounded corner next to the tabs when its frame is
  turned off.
- All layouts: more and even spacing around the tabs and the address bar.
- "OLED black" theme in the customize panel.
- Own name, icon and profile folder (`~/.config/phermium`). Helium's services,
  partners and terms keep their name, as they are still Helium's.
- No crash reports are sent to Helium.

## Theme colors

Themes can use these keys in `colors`, in addition to Chromium's:

| Key | Color |
| --- | --- |
| `active_tab`, `active_tab_outline` | Active tab |
| `background_tab_outline` | Other tabs. Their background is Chromium's `background_tab` |
| `hover_tab`, `hover_tab_outline` | Other tabs on hover |
| `new_tab_button`, `new_tab_button_outline` | New tab button below vertical tabs |
| `omnibox_idle_background`, `omnibox_idle_outline` | Address bar |
| `omnibox_hover_background`, `omnibox_hover_outline` | Address bar on hover |
| `omnibox_focus_outline` | Focused address bar. Its background is Chromium's `omnibox_background` |
| `menu_background` | Menus |
| `page_outline` | Outline of the page and of the pinned tabs |
| `popup_outline` | Outline of menus and other popups |
| `ntp_shortcut_background` | Shortcuts on the new tab page |

For a tab or button that is only an outline, give it the background color of what
is behind it.

## How it works

`apply.py` changes a checkout of
[helium-linux](https://github.com/imputnet/helium-linux) before it is built:

- `helium_version.txt`: the release to build
- `drop.txt`: patches of Helium to leave out
- `patches/`: patches to apply after Helium's
- `flags.gn`: GN flags to override
- `brand.py`: renames the browser and puts in the files from `icon/`

The build runs on GitHub's standard runners, split over several jobs.

## License

GPL-3.0, like Helium.
