# Working on Video Studio

- The app is in `app/`, written in Blood. Build and check steps are under "For developers" in README.md.
- FEATURES.md describes every feature for users. When you add, change, rename or remove something a person can see or use, change its description in the same commit, then run `python3 tools/features.py` and leave nothing under "Not described yet". Never edit between the `auto` marks by hand.
- Every push to `main` makes GitHub commit to FEATURES.md, so pull before you start.
- The minimum is macOS 26 on Apple silicon. It is set in `pack.sh` and `tools/build-ffmpeg.sh`, and named in README.md.
- Never put an ffmpeg built with `--enable-nonfree` in the app. Use `tools/build-ffmpeg.sh`.
- `engine-src/examples` and `backup/` are private and ignored by git. Keep them out.
- Use the newest Bloodshot and Blood. Run `tools/update-bloodshot.sh ../bloodshot --check` when you start, and the same without `--check` to move to a newer one. Then compare exports and try a 3D shot.
- Every colour of the interface is in `look()` in `app/core.blood`, once for light and once for dark. Look at changes in both: `VS_LOOK=dark` and `VS_LOOK=light` with `--shot`.
