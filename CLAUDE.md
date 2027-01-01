# Working on Video Studio

- The app is in `app/`, written in Blood. Build and check steps are under "For developers" in README.md.
- FEATURES.md describes every feature for users. When you add, change, rename or remove something a person can see or use, change its description in the same commit, then run `python3 tools/features.py` and leave nothing under "Not described yet". Never edit between the `auto` marks by hand.
- Every push to `main` makes GitHub commit to FEATURES.md, so pull before you start.
- The minimum is macOS 26 on Apple silicon. It is set in `pack.sh` and `tools/build-ffmpeg.sh`, and named in README.md.
- Never put an ffmpeg built with `--enable-nonfree` in the app. Use `tools/build-ffmpeg.sh`.
- `engine-src/examples` and `backup/` are private and ignored by git. Keep them out.
- Use the newest Bloodshot and Blood. Run `tools/update-bloodshot.sh ../bloodshot --check` when you start, and the same without `--check` to move to a newer one. Then compare exports and try a 3D shot.
- Every colour of the interface is in `look()` in `app/core.blood`, once for light and once for dark. Look at changes in both: `VS_LOOK=dark` and `VS_LOOK=light` with `--shot`.
- `tools/golden.py APP` compares small fixed videos with approved ones in `tests/golden`. When a change is meant to look or sound different, run it with `--approve`, look at the new pictures, and commit them with the change.
- Before a release, also run `tools/golden.py APP --voices` and `--shot` on a Mac that has those parts. GitHub runs the voices by itself, in `voices.yml`, but not the 3D shot.
- A new voice goes in `speakers()` in `app/voice_menu.blood`, and its sample is made with `tools/voice-samples.sh APP`. The list of keys is in `app/keys.blood`, which FEATURES.md copies.
- The moods of the music are `moods()` in `app/music.blood` and the ready effects `noises()` in `app/noise.blood`; FEATURES.md copies both. `files/music/music.py` runs them. After a change to it, make a few takes, measure them (`-16 LUFS`, no gaps, an end that rings out) and let a person listen. `files/music/sa3` is other people's code and stays unchanged. Wherever the composer is offered, its terms and "Powered by Stability AI" are shown.
- A new field of `project.json` goes into `files/template/project.schema.json` too, with its limits, or `./studio check` calls it unknown.
- `app/check.blood` holds what `./studio check` finds; each finding has a short `code` that programs rely on, so do not rename one. `app/review.blood` holds the list of changes from outside.
- Templates come from `tools/templates/make.py`, never from editing `files/templates.json`. After a change to one, look at it in all four formats and film `files/previews/ID.mp4` again. Sample pictures must be CC0 and named in `tools/templates/pictures/CREDITS.md`.
- Everything a person can set by hand, Claude Code can set too, and the other way round: one field in `project.json`, a control in the panel, a line in `files/template/AGENTS.md` and the schema.
- The list of fonts is `built_fonts()` in `app/film.blood`, the shapes, signs and pieces are in `app/thing.blood`, and the ready looks in `files/looks.json`. FEATURES.md copies all three.
- With a new version, go through README.md, FEATURES.md, `files/template/AGENTS.md` and `site/` and take out what is no longer true.
