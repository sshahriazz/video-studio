---
name: video-talking
description: Recordings and filmed talking: words, cuts, pauses, captions of a speaker, short clips from a long one. Read it when the person has a video or a sound file in which someone talks.
---

# Recordings and talking videos

When the person has a video in which someone talks, do not write a voice line for it. What is said is in the recording already, and becomes the captions.

- `./studio talk FILE ...` adds each video as a scene with its own sound, or a sound file as a voice, and writes down what is said. Name files in `assets/` or anywhere else.
- `./studio words SCENE` prints every word with its number, a sentence on each line, and what is cut in `[[ ]]`. `--json` gives the seconds too.
- `./studio words SCENE --cut 12-18,25` leaves words out, in picture, sound and captions. `--keep 12-18` puts them back, `--all` puts everything back. Numbers never change, so cut in as many steps as you like.
- `--fillers` cuts um and uh, `--repeats` what was said twice, `--pauses` shortens pauses over 0.6 seconds. They can be combined. Read the result again: some repeats are meant.
- A wrong word is corrected with `captions/respell`, such as `{ "in house": "Inhouse" }`, in small letters and without signs. Names are often wrong, so read them all.
- Wrong language: `./studio words SCENE --lang es-ES`, and set `speech`.

To make a short clip from a long recording: read all the words, choose the one idea that stands alone, open with its strongest sentence, and cut everything else. Cut whole sentences or whole thoughts, never in the middle of one, and keep what the speaker meant. Keep the order, unless the scene is used twice with other cuts. Put a headline over the first seconds, show pictures where the speaker names something, and look at a few joins with `./studio stills 3.2 8.5`.

## In project.json

- `voiceCuts` and `mediaCuts`: seconds of the recording or the video that are left out. Change them only with `./studio words`. `cutZoom`, such as 0.08, shows the video closer after every second cut, so a cut looks like a second camera.
- `speech` on the whole video: the language spoken in the recordings, such as `de-DE`. Empty is the language of the Mac.
- `speed` runs the scene's video slower or faster (1 is normal), and `freeze` holds it on one second of the file.
- `captions/respell`: words that are shown in another way than they are said, in small letters, such as `{ "twenty-nine dollars": "$29" }`. Use this, and not a new recording, when only the writing is wrong.
