#!/bin/zsh
# update-bloodshot.sh SOURCE [--check]
# Moves Video Studio to the newest Bloodshot and the Blood compiler it brings. SOURCE is a Bloodshot folder used for nothing
# else: our files in it are replaced. --check only says whether there is something newer (exit code 10 when there is).
# It changes the version everywhere it is named and the packages of the app, then builds the engine and runs every check.
# When a step fails the version stays changed, so the cause can be mended: `git checkout -- .` takes it all back.
# SETUP goes to Bloodshot's own setup, for example SETUP=--no-oidn.
set -eu
here=${0:a:h}; root=${here:h}; src=${${1:?Bloodshot folder}:a}
url=https://github.com/anomalyco/bloodshot.git
now=$(sed -nE 's/^ *BLOODSHOT_SHA: ([0-9a-f]{40})$/\1/p' $root/.github/workflows/build.yml)
new=$(git ls-remote $url HEAD | cut -f1)
[[ ${#now} == 40 && ${#new} == 40 ]] || { print "ERROR The versions could not be read."; exit 1 }
if [[ $now == $new ]]; then print "Bloodshot ${now[1,9]} is the newest."; [[ ${2:-} == --check ]] && exit 0
else print "Bloodshot ${now[1,9]} can become ${new[1,9]}."; [[ ${2:-} == --check ]] && exit 10; fi

step() { print "> $1" }
step "Get Bloodshot ${new[1,9]} and its compiler"
[[ -d $src/.git ]] || { mkdir -p $src; git -C $src init -q; git -C $src remote add origin $url }
was=$(cat $src/scripts/BLOOD_SHA 2>/dev/null || true)
git -C $src cat-file -e "$new^{commit}" 2>/dev/null || git -C $src fetch -q --depth 1 origin $new
git -C $src checkout -q --force $new
git -C $src clean -fdq -- src
# Its setup refuses to go on with the packages of another version.
[[ $was == $(cat $src/scripts/BLOOD_SHA) ]] || rm -rf $src/.toolchain $src/pkg $src/target
(cd $src && ./scripts/bloodshot setup ${=SETUP:-})
pin=$(tr -d "[:space:]" < $src/scripts/BLOOD_SHA); blood=($src/.toolchain/blood*-${pin[1,9]}/bin/blood)

step "Name the new version"
for f in README.md .github/workflows/build.yml engine-src/apply.sh app/cmd_health.blood; do
  grep -q $now $root/$f || { print "ERROR $f does not name the version."; exit 1 }
  perl -pi -e "s/$now/$new/g" $root/$f
done
perl -pi -e "s/\"\.ready-${now[1,9]}-/\".ready-${new[1,9]}-/" $root/app/cmd_health.blood
grep -q "\.ready-${new[1,9]}-" $root/app/cmd_health.blood || { print "ERROR app/cmd_health.blood has no SHOT_READY for the new version."; exit 1 }

step "Update the packages of the app"
(cd $root/app && $blood[1] pkg update >/dev/null)
step "Check and test the app"
(cd $root/app && $blood[1] check && $blood[1] test)
step "Build the film engine"
mkdir -p $root/files/bin
$here/../engine-src/apply.sh $src
$here/../engine-src/build-engine.sh $src $root/files/bin/film
step "Build a 3D shot with the editor's additions"
$here/check-3d.sh $src
print "Video Studio now uses Bloodshot ${new[1,9]}, $(basename ${blood[1]:h:h}). Pack the app, try it, and compare a few exports before you commit."
