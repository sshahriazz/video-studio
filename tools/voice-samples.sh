#!/bin/zsh
# voice-samples.sh APP: records the short samples that the voice menu plays, with the app itself, into files/voices.
# Needs the voice, and the Expressive voice, installed on this Mac. Run it again when a voice is added to the menu.
set -eu
app=${${1:?path of Video Studio.app}:a}; cd "$(dirname "$0")/.."
t=$(mktemp -d); trap 'rm -rf $t' EXIT
mkdir -p files/voices $t/voice
typeset -A says=(
  a "Hello. This is how I sound in your video." b "Hello. This is how I sound in your video."
  h "नमस्ते। आपके वीडियो में मेरी आवाज़ ऐसी होगी।" e "Hola. Así sueno en tu vídeo." f "Bonjour. Voici comment je parle dans votre vidéo."
  i "Ciao. Ecco come parlo nel tuo video." p "Olá. É assim que eu falo no seu vídeo." )
# The voices of the menu, from its source, so none is forgotten.
for v in $(sed -nE 's/^ *Speaker \{ id: "([a-z_]+)".*/\1/p' app/voice_menu.blood); do
  for engine in fast expressive; do
    out=files/voices/$v-$engine.m4a
    [[ -s $out || ( $engine = expressive && $v != [ab]* ) ]] && continue
    print -r -- "{\"name\":\"Sample\",\"format\":\"9:16\",\"fps\":30,\"voice\":{\"engine\":\"$engine\",\"name\":\"$v\"},\"scenes\":[{\"id\":\"one\",\"layout\":\"title\",\"say\":\"${says[${v[1]}]}\"}]}" > $t/project.json
    "$app/Contents/MacOS/studio" $t voice --again > $t/log 2>&1 || { cat $t/log; exit 1 }
    files/bin/ffmpeg -v error -y -i $t/voice/one.wav -ac 1 -c:a aac -b:a 56k -map_metadata -1 $out
    print "$out, $(stat -f %z $out) bytes"
  done
done
