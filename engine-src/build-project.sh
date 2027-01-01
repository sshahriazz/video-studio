#!/bin/zsh
# build-project.sh PROJECT SOURCE
# Builds PROJECT/scenes.blood into PROJECT/.studio/film/film, with SOURCE, a Bloodshot folder that apply.sh prepared.
# Prints "ok", or the compiler's errors with their lines in scenes.blood, and then leaves the last good film alone.
set -u
dir=${${1:?project folder}:a}; src=${${2:?Bloodshot folder}:a}
mine=$dir/scenes.blood
[[ -f $mine ]] || { print "ERROR There is no scenes.blood in this project."; exit 1 }
grep -q '^namespace project' $mine || { print "ERROR scenes.blood must start with the line: namespace project"; exit 1 }
grep -q '^pub fn layouts(' $mine || { print "ERROR scenes.blood needs: pub fn layouts(f: Film, s: SceneFile, n: Now, mut p: Pen) -> bool"; exit 1 }
# One build at a time in a source folder: they share the file that holds the layouts.
if [[ -z ${VS_BUILD_LOCKED:-} ]]; then VS_BUILD_LOCKED=1 exec /usr/bin/lockf -k $src/.project.lock /bin/zsh $0 "$@"; fi
# Bloodshot names the compiler it is written for. An older one may still be in the folder.
pin=$(tr -d "[:space:]" < $src/scripts/BLOOD_SHA); blood=($src/.toolchain/blood*-${pin[1,9]}/bin/blood(N))
[[ ${#blood} -gt 0 ]] || { print "ERROR The film engine's source is not set up. Open System in Video Studio."; exit 1 }
export XDG_CACHE_HOME=${XDG_CACHE_HOME:-${src:h}/cache}
out=$dir/.studio/film; mkdir -p $out
stamp=$out/.stamp; touch $stamp   # An edit made while this runs is newer than the film, so the app builds again.
code=$src/src/examples/studies
# Layouts live in their own namespace, which keeps a build short. The engine's names are written out in full for them,
# also after the two dots of `..Fx {}`, but not after the one dot of a field or call.
/usr/bin/perl -0777 -pe '
  s/^namespace project\b/namespace bloodshot.project/m;
  my %own = map { $_ => 1 } /\bfn (\w+)\(/g;
  my $types = join "|", qw(Film SceneFile Now Pen Text Face Motion From Fx);
  my $calls = join "|", grep { !$own{$_} } qw(mix clamp01 smooth slow settle counted first_word split_words has_media ink_of black hex);
  s{("(?:\\.|[^"\\])*"|//[^\n]*)|(?<!\w)(?<!(?<!\.)\.)((?:$types)\b|(?:$calls)(?=\())}{defined $1 ? $1 : "bloodshot.studio.$2"}ge;
' $mine > $out/project.blood
cmp -s $out/project.blood $code/project.blood || cp $out/project.blood $code/project.blood
rm -f $out/project.blood
log=$out/build.log
cd $src
if $blood[1] build bloodshot.project.run --lto off -o $out/film.new >$log 2>&1; then
  # The app compares this mark with its own source, and builds again after an update.
  [[ -z ${VS_SOURCE_MARK:-} ]] || print -rn -- $VS_SOURCE_MARK > $out/source
  touch -r $stamp $out/film.new && mv -f $out/film.new $out/film && print "ok"
  rm -f $stamp; exit 0
fi
rm -f $out/film.new $stamp
sed -E 's#(\./)?src/examples/studies/project\.blood:([0-9]+):[0-9]+#scenes.blood line \2#g; s#\(src/examples/studies/project\.blood\) at ##; s#bloodshot\.studio\.##g; /^ *\| *\^+ *$/d; /^ *\| *$/d' $log
print "ERROR scenes.blood does not build."
exit 1
