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
- Themes can set the color of the active tab with `active_tab`.
- Classic layout: the active tab is connected to the toolbar, like in Chromium.
  This can be turned off in the settings, under Appearance.
- Vertical tabs: the address bar lines up with the page, and the outline of the
  page is complete.
- Vertical tabs: more space at the sides, and a new tab button with a
  background. The button can be turned back in the settings, under Appearance.
- All layouts: more and even spacing around the tabs and the address bar.
- "OLED black" theme in the customize panel.
- Own name, icon and profile folder (`~/.config/phermium`). Helium's services,
  partners and terms keep their name, as they are still Helium's.
- No crash reports are sent to Helium.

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
