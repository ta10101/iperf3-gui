# iperf3 GUI

A simple **Windows, Mac and Linux desktop app** for **[iperf3](https://github.com/esnet/iperf)** — the standard tool for measuring **how fast your network really is** (upload, download, UDP, and more).

![Main window on Linux after a finished test](docs/linux-main.png)

<details>
<summary>More options window (Linux)</summary>

![Options window with address, port, length, UDP and other iperf3 settings](docs/linux-options.png)

</details>

*Shown on Ubuntu, testing against a server on the same machine. On Windows, the options are part of the main window.*

---

## What is iperf3?

**iperf3** runs a controlled test between two computers: one side is the **client**, the other is the **server**. It reports **throughput** (e.g. Mbits/sec) so you can check your ISP, Wi‑Fi, VPN, or a link to another site.

Normally you use iperf3 in a **terminal** and remember flags like `-c`, `-p`, `-t`, `-R`, `-u`, etc. That works well for experts, but it is **easy to mistype** and **hard for people who do not live in the command line**.

---

## Why we built this GUI

| Without this app | With this app |
|------------------|---------------|
| Open a terminal, type long commands | Pick a **region** and a **preset**, click **Run** |
| Look up which **public test servers** exist and which **ports** they use | Presets include 130+ public hosts from [iperf3serverlist.net](https://iperf3serverlist.net), and **Update list** fetches the latest (use politely) |
| Copy errors from a black window | **Results** stay in one scrollable window |
| Install **iperf3** yourself (Windows: winget / download; Mac: Homebrew; Linux: package manager) | **Windows:** **Fetch iperf3** can download a build next to the app. **Mac:** iperf3 is included. **Linux:** install `iperf3` once with `apt`/`dnf`/… |
| Advanced users still want **every** iperf3 option | **Manual** mode: paste the **same arguments** you would use on the command line |

In short: **the GUI does not replace iperf3** — it **starts iperf3 for you**, builds the right command (or runs exactly what you paste), and **shows the output clearly**. Experts keep full control; everyone else gets a gentler path to real measurements.

---

## Requirements

- **Windows**, **macOS 11 or newer** (Apple silicon or Intel), or **Linux** (with **tkinter** — on Debian/Ubuntu: `sudo apt install python3-tk`).
- **Python 3.11+** only if you run **from source**.
- **iperf3**: included in the Mac app. Elsewhere on your PATH (Linux: `sudo apt install iperf3` or your distro equivalent). **Windows:** PATH, or **Fetch iperf3** in the app ([ar51an build](https://github.com/ar51an/iperf3-win-builds)).

---

## Download (pre-built)

**Windows:** portable `.exe` and `.msi` installers, **Mac:** `.dmg`, **Linux:** binary and `.deb`, are attached to **[GitHub Releases](https://github.com/ta10101/iperf3-gui/releases)** (not committed in git — only source lives on `main`).

### Installing on a Mac

1. Open `iperf3-gui-<version>-macos.dmg` and drag **iperf3 GUI** onto **Applications**.
2. Open the app. The first time, macOS says it cannot check the app, because it is not signed with a paid Apple developer account. Click **Done**.
3. Go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway** next to iperf3 GUI. (On macOS 14 and older you can instead right-click the app and choose **Open**.)

You only do this once per version. If macOS asks to find devices on your local network, allow it if you want to test against computers at home.

---

## Run from source

**Windows**

```powershell
python iperf3_gui.py
```

**Mac and Linux** (on a Mac: Python from [python.org](https://www.python.org/downloads/), and `brew install iperf3`)

```bash
python3 iperf3_gui.py
```

---

## Build portable Windows EXE and MSI

```powershell
powershell -ExecutionPolicy Bypass -File .\build_release.ps1
```

Outputs (not stored in git):

- `dist\iperf3-gui.exe`
- `dist\iperf3-gui-<version>-win64.msi` (uninstall via **Settings → Apps**)

If the script says the `.exe` is in use, **close iperf3 GUI** and run again.

---

## Build the Mac app (on a Mac)

Needs the Xcode command line tools (`xcode-select --install`) and Python 3.11+ from [python.org](https://www.python.org/downloads/).

```bash
./build_macos.sh
```

Produces **`dist/iperf3 GUI.app`** and **`dist/iperf3-gui-<version>-macos.dmg`**, for Apple silicon and Intel, with [iperf3](https://github.com/esnet/iperf) built in.

---

## Build Linux single binary (on Linux)

On a Linux machine (or WSL with X11/Wayland for the GUI):

```bash
chmod +x build_linux.sh
./build_linux.sh
```

Produces **`dist/iperf3-gui`** (executable, no `.exe`). You need **python3-tk** installed to **run** the app (`apt install python3-tk`).

## Debian/Ubuntu package (`.deb` installer)

Builds the binary (if needed) and a **dpkg**-installable package:

```bash
chmod +x build_deb.sh
./build_deb.sh
```

Install on Debian/Ubuntu (pick the file name printed by the script):

```bash
sudo apt install ./dist/iperf3-gui_*_amd64.deb
# or: sudo dpkg -i dist/iperf3-gui_*_amd64.deb && sudo apt-get install -f
```

This installs **`/usr/bin/iperf3-gui`**, a **desktop menu** entry, and **Recommends: iperf3** (install with `sudo apt install iperf3` if you want the CLI on PATH). On **arm64** (e.g. some Chromebooks), the `.deb` is built as `_arm64.deb` when you run `build_deb.sh` on that architecture.

Requires **`dpkg-deb`**: `sudo apt install dpkg-dev`.

### CI / GitHub Releases

Pushing a **git tag** like `v1.2.0` runs [`.github/workflows/build-linux.yml`](.github/workflows/build-linux.yml) on **Ubuntu** and uploads an artifact containing **`iperf3-gui`** and **`iperf3-gui_*_amd64.deb`** for your GitHub Release (alongside Windows `.exe` / `.msi`). [`build-macos.yml`](.github/workflows/build-macos.yml) does the same for the Mac `.dmg`, and tests it on Apple silicon and Intel.

---

## Version

Same version in `iperf3_gui.py` (`__version__`) and `freeze_setup.py` (`version=`). See [CHANGELOG.md](CHANGELOG.md) and [RELEASING.md](RELEASING.md).

---

## License

[LICENSE](LICENSE) (MIT).
