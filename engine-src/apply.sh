#!/bin/zsh
# apply.sh SOURCE
# Turns a clean Bloodshot checkout (commit a4ad8321fb685638162e38f2cd6b572f6c2b6d7e, after its own `scripts/bloodshot setup`)
# into Video Studio's film engine. Running it again only refreshes the files.
set -eu
here=${0:a:h}; src=${1:?Bloodshot folder}
[[ -f $src/src/package.blood ]] || { print "ERROR $src is not a Bloodshot folder."; exit 1 }
# The 3D editor's changes, unless they are in already.
for look in $here/bloodshot-look.patch $here/../files/bloodshot-look.patch $here/../bloodshot-look.patch; do
  if [[ -f $look ]]; then (cd $src && git apply --check $look 2>/dev/null && git apply $look) || true; break; fi
done
# Bloodshot keeps every picture and video of a film in memory. These changes put away what is not on screen.
less=(src/host/capture/{mip_cache,capture_post,capture_mesh}.blood src/mac/{canvas_mesh_mac.m,video_reader_mac.m,video_reader_internal.h,pathtrace_oidn_mac.m})
(cd $src && git checkout -q HEAD -- $less && git apply $here/source/bloodshot-memory.patch) || { print "ERROR This version of Bloodshot is laid out differently. Use the commit named in apply.sh."; exit 1 }
# Letters with outlines and depth need more triangles than Bloodshot allows one layer. The buffer grows to what is used, 16 MB at most.
perl -pi -e 's/n > TEXT_MESH_MAX_TRIS/n > 262144/' $src/src/host/capture/capture_mesh.blood
perl -pi -e 's/BS_PROJECT_TRIS = 32768/BS_PROJECT_TRIS = 262144/' $src/src/mac/canvas_mesh_mac.m
grep -q 'n > 262144' $src/src/host/capture/capture_mesh.blood && grep -q 'BS_PROJECT_TRIS = 262144' $src/src/mac/canvas_mesh_mac.m || { print "ERROR This version of Bloodshot is laid out differently. Use the commit named in apply.sh."; exit 1 }
mkdir -p $src/src/studio $src/src/examples/studies
cp $here/source/{art,film,kit,layouts,mesh,mix,paint,run,thing}.blood $src/src/studio/
cp $here/source/live.blood $src/src/host/commands/
cp $here/source/studio_emoji_mac.m $src/src/mac/
cp $here/source/{studio,project_main}.blood $src/src/examples/studies/
[[ -f $src/src/examples/studies/project.blood ]] || cp $here/source/project.blood $src/src/examples/studies/
p=$src/src/package.blood
grep -q studio_emoji_mac.m $p || perl -pi -e 's|^( *)"mac/image_png_mac.m",\n|$&$1"mac/studio_emoji_mac.m",\n|' $p
grep -q '"src/studio/\*.blood"' $p || perl -pi -e 's|^( *)Batch \{ name: "leaf"|$1Batch { name: "studio", include: ["src/studio/*.blood"] }\n$&|' $p
grep -q studio_emoji_mac.m $p && grep -q '"src/studio/\*.blood"' $p || { print "ERROR This version of Bloodshot is laid out differently. Use the commit named in apply.sh."; exit 1 }
print "ok"
