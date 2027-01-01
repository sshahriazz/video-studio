#!/bin/zsh
# check-3d.sh SOURCE: proves that the 3D editor's additions, which the app puts into Bloodshot on the person's own Mac, still
# fit SOURCE and compile. Run engine-src/apply.sh on SOURCE first. SOURCE keeps the additions.
set -eu
here=${0:a:h}; src=${${1:?Bloodshot folder}:a}
t=$(mktemp -d); trap 'rm -rf $t' EXIT
python3 - $here/../app/look3_patch.blood $t <<'P'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text()
found = re.findall(r'^const (L3_\w+): str = "((?:[^"\\]|\\.)*)"', text, re.M)
assert [name for name, _ in found] == ["L3_PATCH", "L3_FAST"], "app/look3_patch.blood has other patches than this script expects"
for i, (name, body) in enumerate(found):
    body = re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m[1], m[1]), body.replace("$$", "$"))
    pathlib.Path(sys.argv[2], f"{i}-{name}.patch").write_text(body)
P
cd $src
for p in $t/*.patch; do
  if git apply --reverse --check $p 2>/dev/null; then continue; fi   # in already
  git apply $p || { print "ERROR ${p:t:r} in app/look3_patch.blood does not fit this version of Bloodshot."; exit 1 }
done
pin=$(tr -d "[:space:]" < scripts/BLOOD_SHA); blood=($src/.toolchain/blood*-${pin[1,9]}/bin/blood(N))
[[ ${#blood} -gt 0 ]] || { print "ERROR Run $src/scripts/bloodshot setup first."; exit 1 }
cp $here/trial-3d.blood src/examples/studies/studio_trial.blood
code=0; $blood[1] build bloodshot.studio_trial.main --lto off -o $t/trial || code=$?
rm -f src/examples/studies/studio_trial.blood
[[ $code == 0 ]] || { print "ERROR The 3D editor's additions do not compile with this version of Bloodshot."; exit 1 }
print "ok"
