#!/bin/zsh
# Builds the Mac app from `app/` (Blood) and `files/`, into `build/Inhouse.app`.
# usage: BLOOD=/path/to/blood ./pack.sh
# The version comes from app/package.blood. BUILD is the build's number, which GitHub gives.
set -e
cd "$(dirname "$0")"
here="$PWD"
: ${BLOOD:?set BLOOD to the blood compiler}
mkdir -p files/bin
for t in film ffmpeg; do [[ -x files/bin/$t ]] || { print "ERROR files/bin/$t is missing. See Build in README.md."; exit 1 }; done
out="${OUT:-build/Inhouse.app}"
new="build/.new.app"
version=$(sed -nE 's/^ *version: "([^"]+)".*/\1/p' app/package.blood | head -1)
rm -rf "$new"; mkdir -p "$new/Contents/MacOS" "$new/Contents/Resources"
(cd "${SRC:-app}" && "$BLOOD" build studio.main -o "$here/$new/Contents/MacOS/studio")
# The small program that plays the sound.
clang -std=c17 -O2 -arch arm64 -mmacosx-version-min=26.0 -framework AudioToolbox -framework CoreAudio files-src/sound_player.c -o files/bin/.player && mv files/bin/.player files/bin/player
# The program that writes down what is said and records the microphone. It is Apple's Swift because their recogniser is.
swiftc -O -parse-as-library -target arm64-apple-macos26.0 files-src/listen.swift -o files/bin/.listen && mv files/bin/.listen files/bin/listen
# The one that finds people, faces, things and beats. Apple's Vision is for Swift too.
swiftc -O -parse-as-library -target arm64-apple-macos26.0 files-src/see.swift -o files/bin/.see && mv files/bin/.see files/bin/see
# -L: the working copy links to its tools; the app has to carry them.
cp -RL files/. "$new/Contents/Resources/"
find "$new/Contents/Resources" -name __pycache__ -type d -prune -exec rm -r {} +
cp icon/Inhouse.icns icon/Assets.car "$new/Contents/Resources/"
cp LICENSE "$new/Contents/Resources/licenses/Inhouse-LICENSE.txt"
cat > "$new/Contents/Info.plist" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Inhouse</string>
<key>CFBundleDisplayName</key><string>Inhouse</string>
<key>CFBundleIdentifier</key><string>studio.video.app</string>
<key>CFBundleExecutable</key><string>studio</string>
<key>CFBundleIconFile</key><string>Inhouse</string>
<key>CFBundleIconName</key><string>Inhouse</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>$version</string>
<key>CFBundleVersion</key><string>${BUILD:-1}</string>
<key>LSMinimumSystemVersion</key><string>26.0</string>
<key>LSRequiresNativeExecution</key><true/>
<key>LSApplicationCategoryType</key><string>public.app-category.video</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSMicrophoneUsageDescription</key><string>Inhouse records your voice for your video when you press Record.</string>
<key>NSSpeechRecognitionUsageDescription</key><string>Inhouse writes down what is said in your recordings, on this Mac.</string>
</dict></plist>
P
for p in "$new"/Contents/Resources/bin/*; do codesign --force --sign - "$p"; done
codesign --force --deep --sign - "$new"
rm -rf "$out"; mv "$new" "$out"
du -sh "$out"
