#!/bin/zsh
# smoke.sh APP: proves that a packed app works, without opening its window. It makes a small project in a temporary folder,
# brings in an HDR video, exports H.264 and ProRes, and lets the app check its own files. Needs a Mac with Metal.
set -eu
app=${${1:?path of Inhouse.app}:a}
run=$app/Contents/MacOS/studio; res=$app/Contents/Resources; ff=$res/bin/ffmpeg
t=$(mktemp -d); trap 'rm -rf $t' EXIT
export HOME=$t; dir="$t/Movies/Inhouse/Smoke"; mkdir -p "$dir/assets"

python3 ${0:a:h}/reading.py  # how Bangla and Hindi are read
python3 ${0:a:h}/swap.py     # how an update takes the place of the app
python3 ${0:a:h}/history.py $app  # older versions: many programs at once, and one that is killed
codesign --verify --deep --strict $app
plist() { /usr/libexec/PlistBuddy -c "Print $1" $app/Contents/Info.plist }
print "Inhouse $(plist CFBundleShortVersionString), build $(plist CFBundleVersion), for macOS $(plist LSMinimumSystemVersion) or later"
if $ff -version | grep -q -- --enable-nonfree; then
  print "ERROR This ffmpeg may not be given to others. Build it with tools/build-ffmpeg.sh."
  [[ -n ${ALLOW_NONFREE:-} ]] || exit 1
fi
for p in $run $res/bin/*; do
  min=$(otool -l $p | awk '/minos/ { print $2; exit }')
  [[ ${min%%.*} -le $(plist LSMinimumSystemVersion | cut -d. -f1) ]] || { print "ERROR ${p:t} needs macOS $min"; exit 1 }
done

$ff -v error -f lavfi -i testsrc2=s=1280x720:r=30:d=2 -f lavfi -i sine=440:d=2 -vf format=yuv422p10le -c:v prores_ks \
  -color_primaries bt2020 -color_trc smpte2084 -colorspace bt2020nc -c:a pcm_s16le $t/hdr.mov
cat > "$dir/project.json" <<'J'
{ "name": "Smoke", "format": "9:16", "fps": 30,
  "brand": { "background": "#103c2d", "text": "#f3f7ee", "accent": "#9be15d", "font": "Bricolage Grotesque", "bodyFont": "DM Sans", "logo": "" },
  "music": { "file": "", "volume": 0.35 }, "captions": { "on": true }, "transition": "slide",
  "scenes": [
    { "id": "one", "layout": "media", "duration": 1.5, "media": "assets/hdr.mp4", "mediaSound": true, "text": { "title": "It works" } },
    { "id": "two", "layout": "list", "duration": 1.5, "text": { "title": "Points" }, "items": ["First", "Second"] } ] }
J
step() { print -r -- "> $*"; $run "$dir" "$@" }
step import $t/hdr.mov
[[ -s "$dir/assets/hdr.mp4" ]]
# Cuts by words, with words that were written down before: a new Mac has to fetch the recogniser's language first.
$res/bin/listen langs > /dev/null
mkdir "$dir/words"
print -r -- '{"file":"assets/hdr.mp4","size":'$(stat -f %z "$dir/assets/hdr.mp4")',"lang":"en-US","dur":2.0,"words":[{"w":"It","s":0.1,"e":0.3},{"w":"um","s":0.4,"e":0.8},{"w":"works.","s":1.0,"e":1.6}]}' > "$dir/words/hdr.mp4.json"
step words one --fillers
grep -q mediaCuts "$dir/project.json"
# Claude, the window and the person save at the same time. Nothing may get lost, and the file stays whole.
for i in {1..12}; do $run "$dir" object add two text id=many-$i "text=Number $i" > /dev/null & done; wait
[[ $(grep -o '"many-[0-9]*"' "$dir/project.json" | sort -u | wc -l) -eq 12 ]] || { print "ERROR Changes made at the same time were lost."; exit 1 }
for i in {1..12}; do $run "$dir" object remove two many-$i > /dev/null & done; wait
! grep -q '"many-' "$dir/project.json"
print "12 changes at the same time: none lost"
step check
step stills
[[ -s "$dir/.studio/sheet.jpg" ]]
$run --shot $t/window.png $res "$t/Movies/Inhouse" 3 'home.open|Smoke' 'app.tab|1' > /dev/null
[[ $(stat -f %z $t/window.png) -gt 50000 ]] && print "The window draws itself"
step export --size 720 --name h264
step export --size 720 --codec prores --name prores
mkdir "$t/else where"
step export --size 720 --name away --to "$t/else where"
[[ -s "$t/else where/away.mp4" ]]
for f in "$dir"/exports/*; do
  $ff -v error -i $f -f null - && print "${f:t}: $(stat -f %z $f) bytes, plays to the end"
done
[[ $(ls "$dir/exports" | wc -l) -eq 2 ]]
[[ -z ${KEEP:-} ]] || { mkdir -p $KEEP; cp "$dir/.studio/sheet.jpg" "$dir"/exports/*.mp4 $KEEP/ }
print "ok"
