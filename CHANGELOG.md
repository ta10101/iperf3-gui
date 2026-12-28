# Changelog

## 1.3.0 — 2026-12-28

### Added
- **Mac app** (`.dmg`) for Apple silicon and Intel, macOS 11 or newer, with iperf3 3.22.2 included. It follows light and dark mode.

### Fixed
- Results now appear line by line during a test, and server mode shows that it is listening. Before, iperf3 often held everything back until the end, on all systems.
- Closing the app while a test or server mode is running now also stops iperf3, on all systems.

## 1.2.1 — 2026-12-28

### Changed
- **Linux**: modern look, app icon, and a layout that leaves room for the results. On some systems the results box was only one line high.
- **Linux**: the fine-tune form opens in its own window ("More options"), so the app fits small screens.
- **Linux**: "Fetch iperf3" is gone, since it only ever worked on Windows.

### Fixed
- **Server mode** ("Wait for someone to test to this PC") did not start with the default settings, on Windows and Linux: the app passed client-only options such as `-R`.
- **Linux**: the system's `/usr/bin/iperf3` was treated as the app's own copy, and the Help menu offered to delete it.
- **Linux**: iperf3 no longer inherits the app's bundled libraries.
- **Linux**: quoted values in "Extra iperf3 args" and Manual mode are passed without the quotes, as in a shell.
- **Linux**: Browse lists all files instead of only `*.exe`.

## 1.2.0 — 2026-12-26

### Added
- **Current public server list**: 138 servers in six regions (was 33, of which 19 no longer answered), from [iperf3serverlist.net](https://iperf3serverlist.net). Africa and Oceania are new regions.
- **Update list** button: downloads the live list and remembers it for the next start.
- Server hints show the port range, link speed, and whether UDP and IPv6 are listed.
- `tools/update_server_list.py` regenerates the built-in list before a release.

### Changed
- **Fetch iperf3** now downloads iperf3 3.22.2 (was 3.20) and checks its SHA-256.
- Port rotation also moves on when a port is closed, and stops after 10 ports.
- The `.deb` declares the glibc version its binary really needs.

### Fixed
- **Fetch iperf3** left out `cygwin1.dll`, so the downloaded `iperf3.exe` could not start on its own.

## 1.1.2 — 2026-03-26

### Added
- **Debian/Ubuntu `.deb` package** via `build_deb.sh`: installs `iperf3-gui` to `/usr/bin`, desktop entry, recommends `iperf3`.
- CI uploads the `.deb` together with the raw Linux binary.

## 1.1.1 — 2026-03-26

### Added
- **Linux**: same GUI via tkinter; `iperf3` from PATH / package manager (`apt` / `dnf` / etc.).
- **`build_linux.sh`**: local PyInstaller one-file build on Linux.
- **GitHub Actions** (`.github/workflows/build-linux.yml`): builds `dist/iperf3-gui` on Ubuntu on each `v*` tag (artifact download for releases).

### Changed
- Help menu and “not ready” hints are platform-specific (Windows MSI vs Linux packages).

## 1.1.0 — 2026-03-26

### Added
- Guided mode: regions (Europe, North America, Asia-Pacific, Latin America), public server presets, test presets.
- Manual mode: paste any iperf3 CLI arguments; optional stripping of a leading `iperf3` token.
- Extra iperf3 flags in guided mode: IPv6 (`-6`), JSON (`-J`), bidirectional (`--bidir`), TCP no delay (`-N`), interval (`-i`), window (`-w`), and a free-form “Extra args” field.
- Busy public servers: optional rotation across extra ports when the server reports busy.
- Optional download of `iperf3.exe` (ar51an build) next to the app; PATH detection.
- Help menu: `iperf3 --help`, open Windows Apps (uninstall), remove local downloaded `iperf3.exe`.
- Windows packaging: `build_release.ps1` (PyInstaller portable EXE + cx_Freeze MSI), Start menu shortcut on MSI install.

### Notes
- Source distribution contains no personal paths; do not commit `dist/`, `build/`, or `*.spec`.
- Runtime: speed tests contact third-party hosts; “Fetch iperf3” uses GitHub over HTTPS.
