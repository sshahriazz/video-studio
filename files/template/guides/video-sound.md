---
name: video-sound
description: Music, sound effects, voices and loudness of this video. Read it before ./studio music, ./studio sound, or a change of the voice.
---

# Sound

## Voices

`engine: "fast"` takes seconds. `engine: "expressive"` performs English lines with more emotion and takes about a minute per line; use it when the person asks for a more lively voice. Its first use downloads about 3.6 GB; `./studio status` says whether it is ready, so if it is not, tell the person and get on with other work while it runs in the background.

English: `af_heart`, `af_bella`, `am_michael`, `am_fenrir`, `bf_emma`, `bm_george`. Hindi: `hf_alpha`, `hm_omega`. Spanish: `ef_dora`, `em_alex`. French: `ff_siwis`. Italian: `if_sara`. Portuguese: `pf_dora`. There is no Bangla voice; ask for a recording and use `./studio own-voice SCENE FILE`.

## Music

`./studio music "DESCRIPTION"` composes instrumental music as long as the video, with a clear ending, or without a seam when the video has `loop: true`. It makes three takes, which the person hears and chooses among in the Sound tab. About 20 seconds of work make three takes for a 30 second video.

- Write the description in English from the brief and the look of the video: the style, three to five instruments, the feeling, and the speed in BPM. Such as "Elegant deep house, soft Rhodes chords, smooth bass, crisp minimal percussion, sophisticated, 118 BPM". Say what should be heard, not what should not. Name no artists, songs or brands.
- Fast cuts ask for 110 to 130 BPM, calm ones for 70 to 100. Under a voice, ask for few instruments and no busy melody.
- Or use a mood: `warm`, `upbeat`, `energetic`, `luxury`, `cinematic`, `corporate`, `tech`, `playful`, `lofi`, `calm`, `trap`, `festive`.
- You cannot hear it. Never say that a take sounds good: say what you asked for, and that the person can choose a take in the Sound tab.
- `./studio check` says when the video became longer or shorter than its music. Compose again then, or leave it when the person already chose a take, and tell them.
- If the composer is not installed, tell the person what the command said. They accept its licence and download it with a button in the Sound tab. Do not install it for them.

## Sound effects

`./studio sound "DESCRIPTION" --scene SCENE --at SECONDS` makes three takes of an effect with the same composer and puts the first in the scene's `sounds`, at that many seconds after the scene starts. Without `--scene` it only makes the files and names them. `--seconds` is the length, 2 by default and up to 30.

- Ready ones: `whoosh`, `pop`, `click`, `ding`, `sparkle`, `impact`, `riser`, `register`, `camera`, `typing`, `applause`, `rain`. For others say what makes the sound, on what, and how near: "coffee pours into a cup, close microphone".
- Use few, and only where something happens in the picture: a whoosh on a fast change of scene, a pop when a sticker lands, a register with the price, a riser that ends where the offer appears. More than one or two in a scene is noise. Under a voice set their `volume` to 0.3 to 0.5.
- An effect starts at once, so give the moment of the movement. A riser has to begin its own length before the moment it leads to.
- The files are `sounds/NAME-1.wav`, `-2`, `-3`. To use another take, change the number in `file`. You cannot hear them either, so leave the choice to the person.

## In project.json

- `music`: `volume` (0 to 1.5), `from` skips seconds, `fadeIn`, `fadeOut`, and `duck`, how many dB it drops while the voice speaks. The finished mix is set to `mix/loudness` (-14 LUFS suits social apps). `voiceVolume`, `voiceFadeIn` and `voiceFadeOut` on a scene are for its voice line.
- `sounds`: optional effects, `[{ "file": "sounds/pop-1.wav", "at": 0.5, "volume": 0.7 }]`, timed from the scene start. `from`, `to` cut the file, `fadeIn`, `fadeOut` are seconds.
- `voiceFile`: a recording the person supplied, used instead of the generated voice. Put it there with `./studio own-voice SCENE FILE`, which also writes down its words and leaves out the quiet at both ends. `--clean` makes a raw microphone recording clearer.
