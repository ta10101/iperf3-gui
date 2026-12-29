#!/usr/bin/env bash
# Build "iperf3 GUI.app" and a .dmg for both Apple silicon and Intel Macs. Run on macOS.
# Requires: Xcode command line tools and python.org's universal2 Python 3.11+ (with tkinter).
# Set PYTHON to choose the interpreter.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-python3}"
APP_NAME="iperf3 GUI"
MIN_MACOS=11.0
IPERF_VERSION=3.22.2
IPERF_SHA256=b9c1cc6c7e16152e0fff7921bd3a88d9d242c4670edf4df6ef815e89d9b260a4

VERSION="$(sed -nE 's/^__version__ = "([^"]+)".*/\1/p' iperf3_gui.py)"
BUILD="$ROOT/build/macos"
APP="$ROOT/dist/$APP_NAME.app"
DMG="$ROOT/dist/iperf3-gui-$VERSION-macos.dmg"

echo "=== iperf3 $IPERF_VERSION (universal, no external libraries) ==="
rm -rf "$BUILD"
mkdir -p "$BUILD" dist
curl -fsSL -o "$BUILD/iperf.tar.gz" \
  "https://github.com/esnet/iperf/releases/download/$IPERF_VERSION/iperf-$IPERF_VERSION.tar.gz"
echo "$IPERF_SHA256  $BUILD/iperf.tar.gz" | shasum -a 256 -c -
tar -xzf "$BUILD/iperf.tar.gz" -C "$BUILD"
(
  cd "$BUILD/iperf-$IPERF_VERSION"
  FLAGS="-O2 -arch arm64 -arch x86_64 -mmacosx-version-min=$MIN_MACOS"
  ./configure --quiet --disable-dependency-tracking --disable-shared --enable-static \
    --without-openssl CFLAGS="$FLAGS" LDFLAGS="$FLAGS"
  make -s -j"$(sysctl -n hw.ncpu)" -C src iperf3
)
cp "$BUILD/iperf-$IPERF_VERSION/src/iperf3" "$BUILD/iperf3"
cp "$BUILD/iperf-$IPERF_VERSION/LICENSE" "$BUILD/iperf3-LICENSE.txt"
strip "$BUILD/iperf3"

echo "=== $APP_NAME.app ==="
"$PYTHON" -m pip install --quiet "pyinstaller>=6.0"
rm -rf "$APP" "$DMG"
"$PYTHON" -m PyInstaller --noconfirm --clean --windowed --name "$APP_NAME" \
  --target-arch universal2 \
  --icon "$ROOT/packaging/iperf3-gui.icns" \
  --osx-bundle-identifier io.github.ta10101.iperf3-gui \
  --add-binary "$BUILD/iperf3:." \
  --add-data "$BUILD/iperf3-LICENSE.txt:." \
  --specpath "$BUILD" --workpath "$BUILD/pyinstaller" --distpath "$ROOT/dist" \
  iperf3_gui.py
rm -rf "${ROOT:?}/dist/$APP_NAME"

plist() { plutil -replace "$1" "$2" "$3" "$APP/Contents/Info.plist"; }
plist CFBundleShortVersionString -string "$VERSION"
plist CFBundleVersion -string "$VERSION"
plist LSMinimumSystemVersion -string "$MIN_MACOS"
plist LSApplicationCategoryType -string public.app-category.utilities
plist NSLocalNetworkUsageDescription -string "Needed to run speed tests with other computers on your network."

# Ad-hoc signature: required on Apple silicon. It is not an Apple Developer ID.
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict "$APP"

echo "=== $(basename "$DMG") ==="
mkdir "$BUILD/dmg"
ditto "$APP" "$BUILD/dmg/$APP_NAME.app"
ln -s /Applications "$BUILD/dmg/Applications"
# hdiutil sometimes reports "Resource busy" when macOS is indexing the folder.
for try in 1 2 3; do
  hdiutil create -quiet -volname "$APP_NAME" -srcfolder "$BUILD/dmg" -fs HFS+ -format UDZO -ov "$DMG" && break
  [[ $try == 3 ]] && exit 1
  sleep 5
done

echo "Done: $DMG"
