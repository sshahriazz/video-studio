#!/bin/zsh
# build-ffmpeg.sh OUT SOURCES
# Builds the ffmpeg that ships in the app, from pinned sources, into the folder OUT. The downloads stay in the folder SOURCES:
# they have to be offered beside every published app, because ffmpeg with libx264 is under the GPL.
# Needs: brew install autoconf automake libtool meson ninja pkgconf
set -eu
here=${0:a:h}
out=${${1:?folder for ffmpeg}:a}; src=${${2:?folder for the sources}:a}
work=$(mktemp -d); trap 'rm -rf $work' EXIT
mkdir -p $out $src
pre=$work/pre; jobs=$(sysctl -n hw.ncpu)
export MACOSX_DEPLOYMENT_TARGET=26.0 PKG_CONFIG_PATH=$pre/lib/pkgconfig PKG_CONFIG_LIBDIR=$pre/lib/pkgconfig

# get NAME SHA256 URL
get() {
  [[ -f $src/$1 ]] || { curl -fsSL --proto '=https' --retry 3 -o $src/$1.part $3 && mv $src/$1.part $src/$1 }
  print "$2  $src/$1" | shasum -a 256 -c - >/dev/null || { print "ERROR $1 is not the file this script expects."; rm -f $src/$1; exit 1 }
  mkdir -p $work/${1%%-*}; tar -xf $src/$1 -C $work/${1%%-*} --strip-components 1
}
get ffmpeg-8.1.4.tar.xz 8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac https://ffmpeg.org/releases/ffmpeg-8.1.4.tar.xz
get x264-b35605ac.tar.gz cd71a7515b0e9a012e1ac9b1f8415bebcaf6fc97d4db32286642ac4c0fbe24f9 https://code.videolan.org/videolan/x264/-/archive/b35605ace3ddf7c1a5d67a2eb553f034aef41d55/x264-b35605ace3ddf7c1a5d67a2eb553f034aef41d55.tar.gz
get zimg-3.0.5.tar.gz a9a0226bf85e0d83c41a8ebe4e3e690e1348682f6a2a7838f1b8cbff1b799bcf https://github.com/sekrit-twc/zimg/archive/refs/tags/release-3.0.5.tar.gz
get dav1d-1.5.1.tar.xz 401813f1f89fa8fd4295805aa5284d9aed9bc7fc1fdbe554af4292f64cbabe21 https://downloads.videolan.org/pub/videolan/dav1d/1.5.1/dav1d-1.5.1.tar.xz

print "x264: writes H.264"
(cd $work/x264 && ./configure --prefix=$pre --enable-static --disable-cli --disable-opencl && make -j$jobs && make install) >$work/x264.log 2>&1 || { tail -30 $work/x264.log; exit 1 }
print "zimg: colour conversion"
(cd $work/zimg && ./autogen.sh && ./configure --prefix=$pre --enable-static --disable-shared && make -j$jobs && make install) >$work/zimg.log 2>&1 || { tail -30 $work/zimg.log; exit 1 }
print "dav1d: reads AV1"
(cd $work/dav1d && meson setup build --prefix=$pre --libdir=lib --buildtype=release --default-library=static -Denable_tools=false -Denable_tests=false && ninja -C build install) >$work/dav1d.log 2>&1 || { tail -30 $work/dav1d.log; exit 1 }
print "ffmpeg"
# --disable-autodetect: nothing from Homebrew gets in, so the program runs on a Mac without it.
(cd $work/ffmpeg && ./configure --prefix=$pre --arch=arm64 --pkg-config-flags=--static --enable-gpl --enable-libx264 --enable-libzimg --enable-libdav1d \
  --disable-autodetect --enable-videotoolbox --enable-audiotoolbox --enable-zlib --disable-network --disable-doc --disable-ffplay --disable-ffprobe --disable-debug \
  --extra-ldflags="-L$pre/lib" --extra-libs=-lc++ && make -j$jobs ffmpeg) >$work/ffmpeg.log 2>&1 || { tail -40 $work/ffmpeg.log; tail -30 $work/ffmpeg/ffbuild/config.log 2>/dev/null; exit 1 }

new=$work/ffmpeg/ffmpeg
strip $new; codesign --force --sign - $new
if otool -L $new | tail -n +2 | grep -vE '^[[:space:]]+(/usr/lib/|/System/)'; then print "ERROR ffmpeg depends on libraries other Macs do not have."; exit 1; fi
if $new -hide_banner -version | grep -q -- --enable-nonfree; then print "ERROR This ffmpeg may not be given to others."; exit 1; fi
# The parts the app calls by name.
list=$($new -hide_banner -encoders 2>/dev/null; $new -hide_banner -filters 2>/dev/null; $new -hide_banner -decoders 2>/dev/null)
for x in libx264 prores_ks aac_at pcm_s24le zscale tonemap blackdetect volumedetect thumbnail tile hstack libdav1d; do
  grep -qE "(^| )$x( |\$)" <<< $list || { print "ERROR ffmpeg was built without $x."; exit 1 }
done
cp $new $out/ffmpeg.new && mv -f $out/ffmpeg.new $out/ffmpeg
cp $here/build-ffmpeg.sh $src/
print "ok"
