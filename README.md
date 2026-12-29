<div align="center">
  <img src="icon/radium.svg" alt="" width="112">
  <h1>Radium</h1>
  <p>An opinionated build of <a href="https://github.com/imputnet/helium">Helium</a> with visual patches and Chromecast support.</p>
  <img src="screenshots/radium.webp" alt="Radium with the light, dark and OLED black theme" width="800">
</div>

## All credit goes to Helium

Radium is a few patches on top of
[Helium](https://github.com/imputnet/helium), a private, fast and honest web
browser. The Helium team does the heavy lifting: they build the browser and keep
it up to date. If you like this, [use and support Helium](https://helium.computer).

Radium isn't affiliated with Helium. Please report issues with it
[here](https://github.com/phisch/radium-browser/issues), not to them.

It's made for Linux x86_64. Install
[`radium-browser-bin`](https://aur.archlinux.org/packages/radium-browser-bin) from the AUR, or
[download](https://github.com/phisch/radium-browser/releases/latest) an AppImage or a tarball.

## Patches

Everything not listed here is the same as in Helium. Settings are under
**Settings › Appearance**.

### Chromecast

| Patch | What it does |
| --- | --- |
| [`drop.txt`](drop.txt), [`flags.gn`](flags.gn) | Leaves out the two patches that turn off device discovery, and enables mDNS |
| [`cast-context-menu`](patches/cast-context-menu.patch) | Brings back **Cast…** in the context menu of pages |

### Tabs and layout

| Patch | What it does | Setting |
| --- | --- | --- |
| [`connected-tabs`](patches/connected-tabs.patch) | Connects the active tab to the toolbar in the classic layout | **Connect the active tab to the toolbar** |
| [`new-tab-button`](patches/new-tab-button.patch) | Gives the new tab button below vertical tabs a background | **Highlight the new tab button** |
| [`sidebar-padding`](patches/sidebar-padding.patch) | More space at the sides of vertical tabs | |
| [`toolbar-padding`](patches/toolbar-padding.patch) | More space above and below the tabs and the address bar | |
| [`vertical-layout`](patches/vertical-layout.patch) | Lines up the address bar with the page when tabs are vertical | |
| [`page-outline`](patches/page-outline.patch) | Keeps the page's corner next to vertical tabs rounded without a frame, and its outline even | **Show a rounded frame around web contents** (Helium's) |

<table>
  <tr>
    <th>Helium</th>
    <th>Radium</th>
  </tr>
  <tr>
    <td><img src="screenshots/sidebar-helium.webp" alt="Vertical tabs in Helium" width="400"></td>
    <td><img src="screenshots/sidebar-radium.webp" alt="Vertical tabs in Radium" width="400"></td>
  </tr>
  <tr>
    <th>Connected tabs off</th>
    <th>Connected tabs on</th>
  </tr>
  <tr>
    <td><img src="screenshots/tabs-separate.webp" alt="The active tab is separate from the toolbar" width="400"></td>
    <td><img src="screenshots/tabs-connected.webp" alt="The active tab is connected to the toolbar" width="400"></td>
  </tr>
</table>

### Themes

| Patch | What it does |
| --- | --- |
| [`oled-theme`](patches/oled-theme.patch) | Adds a pure black theme for OLED screens. Pick **OLED black** in the menu under **Customize Radium**, in dark mode |
| [`theme-active-tab`](patches/theme-active-tab.patch) | Lets themes color the active tab |
| [`theme-colors`](patches/theme-colors.patch) | Lets themes color the address bar, menus and shortcuts. Menus and the open address bar get an outline |
| [`theme-tabs`](patches/theme-tabs.patch) | Lets themes color the background and outline of tabs, the new tab button and the page |

<details>
<summary>Theme keys</summary>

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
is behind it:

<img src="screenshots/outline-theme.webp" alt="A theme that marks the active tab with an outline" width="500">

</details>

### Branding

| Patch | What it does |
| --- | --- |
| [`branding`](patches/branding.patch), [`brand.sh`](brand.sh) | Own name, icon and profile folder (`~/.config/radium-browser`), so it can be installed next to Helium. Doesn't send crash reports to Helium |

Helium's services, partners and terms keep their name, because they are still
Helium's.

## Building

`apply.sh` adds the changes to a checkout of
[helium-linux](https://github.com/imputnet/helium-linux), at the release in
[`helium_version.txt`](helium_version.txt):

```sh
git clone --recurse-submodules -b "$(cat helium_version.txt)" https://github.com/imputnet/helium-linux
./apply.sh helium-linux
cd helium-linux && scripts/docker-build.sh
```

The [workflow](.github/workflows/build.yml) does the same on GitHub's runners.

## AI disclosure

Radium was made with the help of AI. This doesn't refer to Helium itself.

## License

[GPL-3.0](LICENSE), like Helium.
