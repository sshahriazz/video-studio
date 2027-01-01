#!/bin/zsh
# Builds the Mac app from `app/` (Blood) and `files/`, into `build/Video Studio.app`.
# usage: BLOOD=/path/to/blood ./pack.sh
set -e
cd "$(dirname "$0")"
here="$PWD"
: ${BLOOD:?set BLOOD to the blood compiler}
mkdir -p files/bin
for t in film ffmpeg; do [[ -x files/bin/$t ]] || { print "ERROR files/bin/$t is missing. See Build in README.md."; exit 1 }; done
out="${OUT:-build/Video Studio.app}"
new="build/.new.app"
rm -rf "$new"; mkdir -p "$new/Contents/MacOS" "$new/Contents/Resources"
(cd "${SRC:-app}" && "$BLOOD" build studio.main -o "$here/$new/Contents/MacOS/studio")
# The small program that plays the sound.
clang -std=c17 -O2 -arch arm64 -arch x86_64 -framework AudioToolbox -framework CoreAudio files-src/sound_player.c -o files/bin/.player && mv files/bin/.player files/bin/player
# -L: the working copy links to its tools; the app has to carry them.
cp -RL files/. "$new/Contents/Resources/"
cp icon.icns "$new/Contents/Resources/icon.icns"
cp LICENSE "$new/Contents/Resources/licenses/VideoStudio-LICENSE.txt"
cat > "$new/Contents/Info.plist" <<'P'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Video Studio</string>
<key>CFBundleDisplayName</key><string>Video Studio</string>
<key>CFBundleIdentifier</key><string>studio.video.app</string>
<key>CFBundleExecutable</key><string>studio</string>
<key>CFBundleIconFile</key><string>icon.icns</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>0.2.0</string>
<key>CFBundleVersion</key><string>2</string>
<key>LSMinimumSystemVersion</key><string>14.0</string>
<key>LSApplicationCategoryType</key><string>public.app-category.video</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
P
for p in "$new"/Contents/Resources/bin/*; do codesign --force --sign - "$p"; done
codesign --force --deep --sign - "$new"
rm -rf "$out"; mv "$new" "$out"
du -sh "$out"
