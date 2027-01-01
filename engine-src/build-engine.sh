#!/bin/zsh
# build-engine.sh SOURCE OUT
# Builds the film engine with the built-in layouts: the app's `bin/film`. OUT is replaced only by a program that works.
set -eu
src=${${1:?Bloodshot folder}:a}; out=${${2:?program to write}:a}
# Bloodshot names the compiler it is written for. An older one may still be in the folder.
pin=$(tr -d "[:space:]" < $src/scripts/BLOOD_SHA); blood=($src/.toolchain/blood*-${pin[1,9]}/bin/blood(N))
[[ ${#blood} -gt 0 ]] || { print "ERROR Run $src/scripts/bloodshot setup first."; exit 1 }
export XDG_CACHE_HOME=${XDG_CACHE_HOME:-${src:a:h}/cache}
cd $src
$blood[1] build bloodshot.studio.stock -o $out.new
code=0; $out.new >/dev/null 2>&1 || code=$?
[[ $code == 2 ]] || { rm -f $out.new; print "ERROR The new engine does not start."; exit 1 }   # 2: it asks for a film file
mv -f $out.new $out
print "ok"
