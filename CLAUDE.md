# Working on Video Studio

- The app is in `app/`, written in Blood. Build and check steps are under "For developers" in README.md.
- FEATURES.md describes every feature for users. When you add, change, rename or remove something a person can see or use, change its description in the same commit, then run `python3 tools/features.py` and leave nothing under "Not described yet". Never edit between the `auto` marks by hand.
- Every push to `main` makes GitHub commit to FEATURES.md, so pull before you start.
- The minimum is macOS 26 on Apple silicon. It is set in `pack.sh` and `tools/build-ffmpeg.sh`, and named in README.md.
- Never put an ffmpeg built with `--enable-nonfree` in the app. Use `tools/build-ffmpeg.sh`.
- `engine-src/examples`, `backup/` and the old Tauri folders are private and ignored by git. Keep them out.
