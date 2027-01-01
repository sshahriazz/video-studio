# Video Studio

A Mac app for making short promo videos from a brief. You write what you want and add your pictures, video and sound. Claude Code, running in the app's own terminal, writes the scenes. You can then change everything by hand.

The app is written in [Blood](https://github.com/anomalyco/blood). Video and 3D are drawn by [Bloodshot](https://github.com/anomalyco/bloodshot). It is an early version, built and tested only on an Apple silicon Mac.

## What it does

- Starts a video blank, from a template, or as a copy of one of yours.
- Lets you click anything in the picture to move it, restyle it, or ask Claude Code to change it.
- Has a timeline with trimming, splitting, sound levels and undo.
- Records voice lines and composes music on your Mac.
- Makes 3D clips, with an editor for their objects, lights and colours.
- Uses your own fonts.
- Exports H.264, HEVC or ProRes, up to 4K.

Projects are ordinary folders in `~/Movies/Video Studio`. Everything in a video comes from its `project.json`, and its own layouts are in `scenes.blood`.

## Requirements

- A Mac with Apple silicon and macOS 14 or later
- Apple's Command Line Tools (`xcode-select --install`)
- [Claude Code](https://code.claude.com/docs/en/setup)

The **System** window shows what else is needed, why, and how much space it takes. It installs the voice and Bloodshot for you. Together they take about 3.3 GB. The optional expressive voice takes about 3.6 GB more.

## Build

These steps are for the author and for people who have written permission. See [Licence](#licence).

The film engine and ffmpeg are not in this repository, so get those first.

```sh
# 1. Bloodshot, at the version this app is made for. Its setup also brings the Blood compiler.
git clone https://github.com/anomalyco/bloodshot.git ../bloodshot
git -C ../bloodshot checkout ac8069bf77b0170f6466c7a34c805a3b1c2de61f
(cd ../bloodshot && ./scripts/bloodshot setup)

# 2. The film engine
mkdir -p files/bin
./engine-src/apply.sh ../bloodshot
./engine-src/build-engine.sh ../bloodshot files/bin/film

# 3. ffmpeg: a build with libx264 and libx265 that does not depend on other installed libraries
cp /path/to/ffmpeg files/bin/ffmpeg

# 4. The app
BLOOD=$(echo "$PWD"/../bloodshot/.toolchain/blood*/bin/blood) ./pack.sh
```

The result is `build/Video Studio.app`. It is signed for your own Mac only. To give it to others, sign and notarise it with an Apple developer account.

To check the source and run the tests:

```sh
cd app
BLOOD=$(echo "$PWD"/../../bloodshot/.toolchain/blood*/bin/blood)
"$BLOOD" check
"$BLOOD" test
```

## Folders

| Path | What it is |
|---|---|
| `app/` | The app and its `./studio` commands, in Blood |
| `engine-src/` | The film engine: our source and patches, applied to a Bloodshot checkout |
| `files/` | What ships inside the app: fonts, templates, the voice program, the guide for Claude Code |
| `files-src/` | The small sound player, in C |
| `pack.sh` | Builds the app |

## Licence

Video Studio is not open source. You may use the app we publish, free of charge, for personal and commercial work, and what you make with it is yours. You may read the code here, but you may not copy, change, build or reuse it without written permission. The full terms are in [LICENSE](LICENSE).

There is no published download yet. When there is, it will be under [Releases](https://github.com/sshahriazz/video-studio/releases).

## Licences of other work

- The fonts in `files/fonts` are under the SIL Open Font License.
- Bloodshot is under the MIT License. The patches here contain parts of its code.
- Both texts are in `files/licenses`.
- ffmpeg builds with libx264 or libx265 are under the GPL. Follow its terms if you hand out an app that contains one.
