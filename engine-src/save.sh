#!/bin/zsh
# save.sh SOURCE: copies our files from a working source folder back to engine-src, after a change there.
set -eu
here=${0:a:h}; src=${1:?Bloodshot folder}; mkdir -p $here/source
cp $src/src/studio/{film,layouts,mix,paint,run}.blood $src/src/host/commands/live.blood $src/src/mac/studio_emoji_mac.m $src/src/examples/studies/{studio,project_main}.blood $here/source/
