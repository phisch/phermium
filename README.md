# phelium

Personal, unofficial builds of the [Helium](https://github.com/imputnet/helium)
browser for Linux x86_64. Not affiliated with Helium, please don't report
issues of these builds there.

## Changes

- Chromecast discovery works again: mDNS and DIAL are enabled, and the page
  context menu has its Cast item.
- Themes can set the color of the active tab with `active_tab`.

## How it works

`apply.py` changes a checkout of
[helium-linux](https://github.com/imputnet/helium-linux) before it is built:

- `helium_version.txt`: the release to build
- `drop.txt`: patches of Helium to leave out
- `patches/`: patches to apply after Helium's
- `flags.gn`: GN flags to override

The build runs on GitHub's standard runners, split over several jobs.

## License

GPL-3.0, like Helium.
