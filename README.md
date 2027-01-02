# Inhouse

[![Build](https://github.com/sshahriazz/video-studio/actions/workflows/build.yml/badge.svg)](https://github.com/sshahriazz/video-studio/actions/workflows/build.yml)

**[Website and download](https://sshahriazz.github.io/video-studio/)**

**Your video team, in-house.**

Inhouse is a Mac app for small marketing teams, agencies and shop owners who need promo videos every week and have no video editor. You write what you want and add your pictures, video and sound. Claude Code, running in the app's own terminal, writes the scenes. You can then change everything by hand: most AI tools hand you a finished clip, while here every word, picture, colour and sound stays yours to change, on your own Mac.

- **30 templates** for offers, launches, reviews, tips, local businesses, agencies, explainers and loops. Fill in your facts and you have a video. Keep your own designs as templates too.
- **20 scene layouts**, from big words and price stickers to phones, charts, maps and steps.
- **Text, shapes, icons, lines, pictures and confetti** on top of every scene, with gradients, patterns, outlines, depth, glow, curved lettering and 17 font families.
- **18 ready looks**, such as neon, chrome and comic, and your own.
- **People and things cut out without a green screen**, words that stand behind them, faces that stay in view, and one colour look for all pictures.
- **Voices in seven languages**, English, Bangla, Hindi, Spanish, French, Italian and Portuguese, that can speak calmly, naturally, lively or dramatically.
- **Talking videos cut by their words.** Film yourself, or record your voice in the app. It writes down what you say, and when you delete a word, picture, sound and captions leave it out.
- **Music and sound effects composed on your Mac** from a mood or your own words, as long as the video, in three takes to choose from.
- **One press for TikTok, Reels, Shorts, YouTube or a client.** Or one video in four formats, with several openings to try, exported together.
- **Earlier versions, kept by themselves.** Look at the video as it was, and bring back all of it, one scene, or only its words, look, voice or music.
- **It says what comes next.** Each video shows how far it is, with a button for the next step. Any setting can be found by its name.
- **Everything works by hand and with Claude Code**, with the same settings and the same undo.

Voice, music, 3D and the finished video are all made on your Mac.

- **Using the app:** [For users](#for-users)
- **Every feature and how to use it:** [FEATURES.md](FEATURES.md)
- **Building and changing the app:** [For developers](#for-developers)

Before 0.8.2 the app was called Video Studio. Your videos, brands and voices stay where they are, and the new app finds them. Delete the old app yourself.

It is an early version, tested on two Macs: an M1 with 8 GB of memory and an M3 Pro with 18 GB.

## For users

### What you need

| | Minimum | Better |
|---|---|---|
| Mac | Apple silicon (M1 or later). Intel Macs do not work | M3 Pro or later |
| Memory | 8 GB. Large jobs run one at a time | 16 GB or more for 4K, 3D and the Expressive voice |
| Free space | 5 GB | 20 GB, with music, 3D, the Expressive voice and your videos |
| Screen | 1180 by 700 points | 1440 by 900 or larger |
| macOS | 26 | The newest version |
| Internet | For the first setup and for Claude Code | |

You also need:

- **[Claude Code](https://code.claude.com/docs/en/setup)** and your own Claude account. It writes the scenes. Without it you can still edit by hand.
- **Apple's Command Line Tools**, free, only for 3D shots and for layouts made for one video. To install them, run `xcode-select --install` in Terminal.

The app downloads the rest when you ask for it in its **System** window: the voice (about 1.5 GB), music and effects (5.2 GB to download, 3.3 GB on the disk), 3D (about 1.8 GB) and the Expressive voice (about 3.2 GB). Only the voice is needed for most videos.

### Install

1. Download the `.zip` file from [Releases](https://github.com/sshahriazz/video-studio/releases) and open it.
2. Move **Inhouse** to your **Applications** folder.
3. Open it once. The app is not signed with an Apple developer account, so macOS says it cannot check it. Close that message, and do not move the app to the Trash.
4. Go to **System Settings**, **Privacy & Security**, scroll down to **Security** and press **Open Anyway** next to Inhouse. macOS may ask for your login password. The button is there for about an hour after you tried to open the app.

Allow only a copy that you downloaded from this page. You do this once: from version 0.9 the app gets new versions by itself and asks you to press **Restart to update**. Turn that off in **System** if you would rather not.

#### With Terminal instead

This removes the mark macOS puts on downloads, for this app only:

```sh
xattr -dr com.apple.quarantine "/Applications/Inhouse.app"
```

If it says **Operation not permitted**, macOS probably does not let your terminal change apps. `sudo` usually does not help. Use **Open Anyway** as above, or go to **System Settings**, **Privacy & Security**, **App Management**, turn on the terminal you use, quit it, open it again and repeat the command.

If it says **No such file**, the app is not in your Applications folder yet.

#### Check the download

To check that a download is complete and unchanged, compare it with `SHA256SUMS.txt` from the same page:

```sh
shasum -a 256 ~/Downloads/Inhouse-*.zip
```

### Your first video

1. Press **System** and install **Voice**. Sign in to Claude Code there if it asks.
2. Press **Templates**, pick one, fill in your facts and press **Make this video**. Or press **New video**, give it a name, say what it is about and choose 9:16 for a reel.
3. In **Brief**, write who the video is for, what they should do and what it must say. Press **Add files** for your pictures and logo.
4. Press **Write it with Claude**, say yes to its plan, and watch the scenes appear, or fill up.
5. Click anything in the picture to change it, or press **Ask Claude** and say what you want.
6. In **Sound**, pick a mood under **Music** and press **Compose three takes**. The app asks for the composer the first time.
7. Made a mistake? Press **History** and go back to how it was.
8. Press **Export** and say where the video goes, such as **TikTok**. The finished video is in the `exports` folder of your video, or in the folder you choose there.

[FEATURES.md](FEATURES.md) explains the rest.

### When something is wrong

| Problem | What to do |
|---|---|
| "Inhouse" cannot be opened, or is damaged | Follow step 4 of Install |
| The app says to move it to Applications before it can update | Quit it, drag it from Downloads to your **Applications** folder and open it there |
| A part is missing or broken | Press **System**, then **Install** or **Repair** |
| The picture shows an error | Press **Ask Claude to fix it** |
| An export is stopped for memory | Choose a smaller size, and close other large apps |
| A 3D shot looks rough in the video | Open it with **Edit in 3D** and press **Use in the video** |

For anything else, [open an issue](https://github.com/sshahriazz/video-studio/issues). Say which build you have; it is at the top of FEATURES.md and in the app's **Get Info** window.

### Remove it

Delete the app. To free the space of the downloaded parts, delete `~/Library/Application Support/studio.video.desktop`. That folder also holds your saved brands, in `brands`, so copy them first if you want to keep them. Your videos are in `~/Movies/Inhouse`, or in the folder you chose, and stay until you delete them.

## For developers

Reading the code is welcome. Copying, changing, building or reusing it needs written permission: see [Licence](#licence).

### How it works

| Part | What it does |
|---|---|
| The app, `app/` | The window, the editing and the `./studio` commands, written in [Blood](https://github.com/anomalyco/blood) |
| The film engine, `engine-src/` | Draws every frame and mixes the sound. It is our source and patches on top of [Bloodshot](https://github.com/anomalyco/bloodshot) |
| `files/` | What ships inside the app: fonts, templates and their moving pictures, ready looks, the voice and music programs in Python, the guide for Claude Code |
| `icon/` | The app icon in layers, for the light, dark and tinted looks of macOS. `icon/make.py` draws it and says how to compile it |
| `files-src/` | Two small programs: one plays sound, in C, and one writes down speech and records the microphone, in Swift, because Apple's speech recogniser needs it |
| `tools/` | The templates, the ffmpeg build, the trial of a packed app, the move to a newer Bloodshot, and the script behind FEATURES.md |

A video is a folder, and its `project.json` holds everything. The window, Claude Code and the commands all change that one file. Long work runs as a job: the app starts itself again with a command, so a button and the terminal run the same code. The preview and the export use the same engine, so what you see is what you get.

`app/` has one file for each part of the window: `home` and `cards` (videos), `bar` (the top, and Claude's panel), `templates`, `stage` (picture), `line` (timeline), `side` (left panel), `find` (finding a setting), `shelf` (files), `history` and `history_view` (earlier versions), `thing` and `dress` (objects and how they look), `paint` (gradients and patterns), `styles` (ready looks), `layouts`, `versions` (formats and versions), `sound`, `music`, `noise` (sound effects), `look3` (3D editor), `words` and `cuts` (editing by words), `own` (recording a voice), `update` (new versions), `jobs`, `health` (System), `mend` (the button beside a problem). `core` has what they share, `film` turns the project into what the engine reads, and the `cmd_` files are the commands.

### Build it

You need what users need, and Xcode's Command Line Tools for macOS 26. For ffmpeg also `brew install autoconf automake libtool meson ninja pkgconf`.

```sh
# 1. Bloodshot, at the version this app is made for. Its setup also brings the Blood compiler.
git clone https://github.com/anomalyco/bloodshot.git ../bloodshot
git -C ../bloodshot checkout a4ad8321fb685638162e38f2cd6b572f6c2b6d7e
(cd ../bloodshot && ./scripts/bloodshot setup)

# 2. The film engine
mkdir -p files/bin
./engine-src/apply.sh ../bloodshot
./engine-src/build-engine.sh ../bloodshot files/bin/film

# 3. ffmpeg, from source. Takes some minutes, once.
./tools/build-ffmpeg.sh files/bin ffmpeg-sources

# 4. The app
export BLOOD=$(echo "$PWD"/../bloodshot/.toolchain/blood*/bin/blood)
(cd app && "$BLOOD" pkg fetch)     # the interface library, once
./pack.sh
./tools/smoke.sh "build/Inhouse.app"
python3 tools/golden.py "build/Inhouse.app"   # compares small videos with the approved ones in tests/golden
python3 tools/history.py "build/Inhouse.app"  # stops the app in the middle of its work, and looks for lost versions
```

The result is `build/Inhouse.app`. An app you build yourself opens without these steps.

Do not use just any ffmpeg. Many ready-made ones are built with `--enable-nonfree`, and an app with such a copy may not be given to anyone. `smoke.sh` refuses them.

### Check your changes

```sh
(cd app && "$BLOOD" check && "$BLOOD" test)
python3 tools/features.py
```

`features.py` lists controls that FEATURES.md does not describe yet. Describe them in the same change.

### Change a template or a look

`tools/templates/make.py` writes `files/templates.json`. With `--examples FOLDER` it also makes each template as a video with sample facts. Look at them in all four formats, then film the gallery pictures again:

```sh
python3 tools/templates/make.py --examples examples
"build/Inhouse.app/Contents/MacOS/studio" . template film examples/tips files/previews/tips.mp4
```

Ready looks are in `files/looks.json`. A new setting of an element goes into `fx` in `files/template/project.schema.json`, so that the window, Claude Code and `./studio set` all know it.

### Move to a newer Bloodshot and Blood

Bloodshot names the Blood compiler it is written for, so both move together:

```sh
./tools/update-bloodshot.sh ../bloodshot --check   # is there a newer one?
./tools/update-bloodshot.sh ../bloodshot           # move to it, build and test
```

The script changes the version everywhere it is named, updates the app's packages, and builds the film engine and a small 3D shot. When one of our patches no longer fits, it stops and says which. Before you commit, export a few videos and compare them with the version before.

[`update.yml`](.github/workflows/update.yml) tries this every Monday and writes the result in an issue.

### Builds on GitHub

[`build.yml`](.github/workflows/build.yml) runs on a Mac with macOS 26:

| When | What happens |
|---|---|
| Every push and pull request, unless only the website changes | Checks, tests, builds the engine, ffmpeg and the app, then makes a small video with the packed app. The app is under **Artifacts** for 30 days |
| A push to `main` | Also updates FEATURES.md with the new build, what changed, the commands, templates, layouts and parts, and anything not described yet. Run `git pull` before your next change |
| A tag such as `v0.2.0` | Also publishes the app under **Releases**, with checksums, the signature that the app asks for before it updates itself, and the source of ffmpeg |

The website is the `site/` folder, plain HTML, CSS and JavaScript. Its template videos, ready looks and numbers come from the app's own files: run `python3 tools/site.py` before you open it locally, and again after you change a template or a look. [`pages.yml`](.github/workflows/pages.yml) publishes it when it changes on `main`. Its download button always gets the newest release.

To publish a version, set `version` in `app/package.blood`, push, and then:

```sh
git tag v0.2.0 && git push origin v0.2.0
```

A release stops when the tag and the version differ, or when FEATURES.md leaves a control out.

### Signing

Builds are signed for no one in particular, which is why users have to press **Open Anyway** the first time. With a paid Apple developer account the app can be signed and notarised, and then it opens like any other app.

Updates have a signature of their own. The release job signs the download with `UPDATE_KEY`, a secret of this repository, and the app checks it with the public half in `app/update.blood`. Keep a copy of the private half somewhere safe. An app that is out there accepts no other key, so without it people have to download the next version by hand.

## Licence

Inhouse is not open source. You may use the app we publish, free of charge, for personal and commercial work, and what you make with it is yours. You may read the code here, but you may not copy, change, build or reuse it without written permission. The full terms are in [LICENSE](LICENSE).

### Work by others

- The fonts in `files/fonts` are under the SIL Open Font License, except Permanent Marker, which is under the Apache License 2.0.
- Bloodshot is under the MIT License. The patches here contain parts of its code.
- Music and sound effects: Powered by Stability AI. The app downloads Stable Audio 3, which is under the [Stability AI Community License](https://stability.ai/community-license), and its text reader T5Gemma, which is under the Gemma terms. Both are free to use below 1 million US dollars of yearly revenue; companies register with Stability AI. The model definitions in `files/music/sa3` are under the MIT License.
- The texts of the licences are in `files/licenses`.
- The pictures in the templates are in the public domain (CC0). `tools/templates/pictures/CREDITS.md` names where each one comes from.
- The app contains ffmpeg with x264, under the GNU GPL version 2 or later, as a separate program. Its source and build script are beside every download. zimg and dav1d are part of it.
