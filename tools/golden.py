#!/usr/bin/env python3
"""Golden tests: makes small fixed videos with a packed app and compares them with the approved ones in tests/golden.

  golden.py APP               the videos: their pictures, their sound and their length. Every build on GitHub runs this.
  golden.py APP --voices      records lines with both voices, in English, Hindi and Bangla, and has speech recognition read it back.
                              Uses the voices installed on this Mac, or installs them (several GB).
  golden.py APP --shot        draws stills of a 3D shot. Needs Bloodshot 3D, which the app installs.
  golden.py APP --approve     saves what this app makes as the approved result. Look at the pictures before you commit them.
  --other-mac                 allows the rounding of another graphics chip than the one the results were approved on.
  --keep DIR                  puts what was made, and the difference, in DIR.

A picture may differ a little: another graphics chip rounds another way. A word that is missing, another colour or a
sound that comes late is far outside what is allowed. Only Python and the app's own ffmpeg are needed.
"""
import argparse, array, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests/golden"
VIDEOS = ["layouts", "effects", "voice", "moves", "newer", "objects"]
STILLS = 12                 # from every video, spread evenly
MORE = {"newer": 28, "objects": 18}  # from those with many short scenes
MOST_SPOT, MOST_ALL = 10, 1.8   # of 255: the worst spot of 8 by 8 points, and the whole picture on average
OTHER_SPOT, OTHER_ALL = 16, 3.0  # the same on another Mac: those of GitHub came to 12 and 1.97
MOST_DB, MOST_MOMENTS = 1.5, 1   # of loudness, and how many moments of 50 ms may be further off
bad = []


def run(*args, **more):
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True, **more)
    if p.returncode:
        raise SystemExit(f"ERROR {' '.join(map(str, args))[:300]}\n{p.stdout[-2000:]}{p.stderr[-2000:]}")
    return p.stdout + p.stderr


def check(name, ok, text):
    print(f"{'ok  ' if ok else 'BAD '} {name}: {text}")
    if not ok:
        bad.append(name)


def media(ff, folder):
    """The pictures, video and sounds of the test videos, the same every time."""
    folder.mkdir(parents=True, exist_ok=True)
    make = lambda out, *a: run(ff, "-v", "error", "-y", *a, folder / out)
    make("card.png", "-f", "lavfi", "-i", "testsrc2=s=1600x1600", "-frames:v", "1")
    make("green.png", "-f", "lavfi", "-i", "color=0x00c040:s=1200x1200", "-f", "lavfi", "-i", "color=0xc8391a:s=500x500", "-filter_complex", "overlay=350:350", "-frames:v", "1")
    make("move.mp4", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=4", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "12")
    make("music.wav", "-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*2*t))':s=48000:d=12")
    make("beep.wav", "-f", "lavfi", "-i", "sine=880:r=48000:d=0.4")


def sheet(ff, film, out, frames, wide, stills):
    at = [round((i + 0.5) * frames / stills) for i in range(stills)]
    pick = "+".join(f"eq(n\\,{n})" for n in at)
    run(ff, "-v", "error", "-y", "-i", film, "-vf", f"select='{pick}',scale={wide}:-2:flags=area,tile=6x{math.ceil(stills / 6)}", "-frames:v", "1", "-fps_mode", "vfr", out)


def grey(ff, graph, *files):
    """Runs a filter over pictures and returns the points of the result, one number each."""
    args = [x for f in files for x in ("-i", f)]
    p = subprocess.run([str(a) for a in (ff, "-v", "error", *args, "-filter_complex", graph, "-f", "rawvideo", "-pix_fmt", "gray", "-")], capture_output=True)
    if p.returncode:
        raise SystemExit(f"ERROR The pictures could not be compared. {p.stderr.decode()[-800:]}")
    return p.stdout


def compare_pictures(ff, name, new, old, keep):
    # The largest difference of red, green and blue, so that a change of colour counts as much as one of light.
    small = "scale=ceil(iw/8):ceil(ih/8):flags=area"
    apart = (f"[0]format=gbrp,{small}[a];[1]format=gbrp,{small}[b];[a][b]blend=all_mode=difference,format=gbrp,split=3[r][g][b2];"
             "[r]extractplanes=r[r];[g]extractplanes=g[g];[b2]extractplanes=b[b2];[r][g]blend=all_mode=lighten[m];[m][b2]blend=all_mode=lighten")
    spots = grey(ff, apart, new, old)
    worst, mean = max(spots), sum(spots) / len(spots)
    check(f"{name} pictures", worst <= MOST_SPOT and mean <= MOST_ALL, f"worst spot {worst} (up to {MOST_SPOT}), all {mean:.2f} (up to {MOST_ALL})")
    if keep:
        run(ff, "-v", "error", "-y", "-i", new, "-i", old, "-filter_complex", apart + ",lut=y=min(val*6\\,255),scale=iw*8:-1:flags=neighbor", "-update", "1", "-frames:v", "1", keep / f"{name}-difference.png")


def loudness(ff, film):
    """How loud every 50 ms are, in dB."""
    p = subprocess.run([str(ff), "-v", "error", "-i", str(film), "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    x = array.array("h", p.stdout[:len(p.stdout) // 2 * 2])
    out = []
    for i in range(0, len(x) - 799, 800):
        out.append(round(20 * math.log10(max(math.sqrt(sum(v * v for v in x[i:i + 800]) / 800) / 32768, 1e-3)), 1))
    return out


def videos(app, a, home):
    ff = app / "Contents/Resources/bin/ffmpeg"
    for name in VIDEOS:
        place = home / name
        shutil.copytree(GOLDEN / name, place)
        media(ff, place / "assets")
        env = {**os.environ, "HOME": str(home)}
        run(app / "Contents/MacOS/studio", place, "export", "--size", "720", "--name", "golden", env=env)
        film = place / "exports/golden.mp4"
        frames = int(re.findall(r"frame=\s*(\d+)", run(ff, "-hide_banner", "-i", film, "-map", "0:v", "-f", "null", "-"))[-1])
        new = place / "sheet.png"
        sheet(ff, film, new, frames, 400 if name == "effects" else 270, MORE.get(name, STILLS))
        sound = {"frames": frames, "loudness": loudness(ff, film)}
        if a.keep:
            shutil.copy(new, a.keep / f"{name}.png")
        if a.approve:
            run(ff, "-v", "error", "-y", "-i", new, "-q:v", "2", "-update", "1", GOLDEN / name / "approved.jpg")
            (GOLDEN / name / "approved.json").write_text(json.dumps(sound) + "\n")
            print(f"approved {name}: {frames} frames")
            continue
        old = json.loads((GOLDEN / name / "approved.json").read_text())
        check(f"{name} length", frames == old["frames"], f"{frames} frames, {old['frames']} approved")
        if frames == old["frames"]:
            compare_pictures(ff, name, new, GOLDEN / name / "approved.jpg", a.keep)
        x, y = sound["loudness"], old["loudness"]
        if y and max(y) > -60 or x and max(x) > -60:
            off = sum(abs(p - q) > MOST_DB for p, q in zip(x, y) if max(p, q) > -45)
            check(f"{name} sound", abs(len(x) - len(y)) < 3 and off <= MOST_MOMENTS, f"{off} of {len(y)} moments are more than {MOST_DB} dB apart (up to {MOST_MOMENTS})")


HEARD = '''
import sys, warnings; warnings.filterwarnings("ignore")
import torch, torchaudio, soundfile
b = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
m, lab = b.get_model(), b.get_labels()
for f in sys.argv[1:]:
    x, sr = soundfile.read(f, dtype="float32")
    y = torchaudio.functional.resample(torch.tensor(x)[None], sr, 16000)
    with torch.inference_mode(): best = m(y)[0][0].argmax(-1).unique_consecutive()
    print("HEARD", "".join(lab[i] for i in best.tolist() if i).replace("|", " ").strip())
'''


def misheard(said, heard):
    """The part of the letters that is missing, extra or different. Words do not count, because "every one" is heard right too."""
    a, b = [re.sub(r"[^a-z]", "", s.lower()) for s in (said, heard)]
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        last, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (x != y))
    return row[-1] / len(a)


def voices(app, a, home):
    said = "Good morning, everyone. The new menu starts today, and every plate comes with fresh bread."
    engines = pathlib.Path.home() / "Library/Application Support/studio.video.desktop/engines"
    files = []
    lines = [(e, "af_heart", said, e) for e in ("fast", "expressive")]
    for e in ("fast", "expressive"):  # these are not read back, because the recogniser knows English only
        lines += [(e, "hf_alpha", "नमस्ते दोस्तों। आज सिर्फ़ ₹499 में नया मेन्यू शुरू हो रहा है।", f"{e} Hindi"), (e, "hm_omega", "নমস্কার বন্ধুরা। আজ মাত্র ৳৪৯৯ থেকে নতুন মেনু শুরু হচ্ছে।", f"{e} Bangla")]
    for engine, voice, text, name in lines:
        place = home / f"say-{name.replace(' ', '-')}"
        place.mkdir(parents=True)
        (place / "project.json").write_text(json.dumps({"name": "Say", "format": "9:16", "fps": 30, "voice": {"engine": engine, "name": voice}, "scenes": [{"id": "one", "layout": "title", "say": text}]}))
        print(run(app / "Contents/MacOS/studio", place, "voice").strip().split("\n")[-2])
        r = json.loads((place / "voice/one.json").read_text())
        w = r["words"]
        ordered = all(x["s"] <= x["e"] for x in w) and all(p["s"] <= q["s"] for p, q in zip(w, w[1:]))
        check(f"{name} voice", len(w) == len(text.split()) and ordered and 3.5 < r["dur"] < 9, f"{r['dur']:.1f} s, {len(w)} words with times")
        if a.keep:
            shutil.copy(place / "voice/one.wav", a.keep / f"{name.replace(' ', '-')}.wav")
        if name == engine:
            files.append((engine, place / "voice/one.wav"))
    env = {**os.environ, "TORCH_HOME": str(home / "torch")}
    heard = re.findall(r"^HEARD (.*)$", run(engines / "voice/bin/python", "-c", HEARD, *[f for _, f in files], env=env), re.M)
    for (engine, _), h in zip(files, heard):
        part = misheard(said, h)
        check(f"{engine} words", part <= 0.12, f"{part:.0%} of the letters misheard (up to 12%): {h.lower()}")


def shot(app, a, home):
    ff = app / "Contents/Resources/bin/ffmpeg"
    place = home / "shot"
    shutil.copytree(GOLDEN / "shot", place)
    run(app / "Contents/MacOS/studio", place, "clip-check", "frames", "f30,f90,f150")
    made = sorted((place / ".studio/clip-frames").glob("f*.png"), key=lambda p: [int(n) for n in re.findall(r"\d+", p.name)])
    if len(made) != 3:
        return check("3D shot", False, f"{len(made)} stills instead of 3")
    new = place / "shot.png"
    run(ff, "-v", "error", "-y", *[x for p in made for x in ("-i", p)], "-filter_complex", "[0]scale=640:-2:flags=area[a];[1]scale=640:-2:flags=area[b];[2]scale=640:-2:flags=area[c];[a][b][c]vstack=3", new)
    if a.keep:
        shutil.copy(new, a.keep / "shot.png")
    if a.approve:
        run(ff, "-v", "error", "-y", "-i", new, "-q:v", "2", "-update", "1", GOLDEN / "shot/approved.jpg")
        print("approved shot")
    else:
        compare_pictures(ff, "shot", new, GOLDEN / "shot/approved.jpg", a.keep)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("app", type=pathlib.Path)
    for x in ("approve", "voices", "shot", "other-mac"):
        p.add_argument(f"--{x}", action="store_true")
    p.add_argument("--keep", type=pathlib.Path)
    a = p.parse_args()
    a.app = a.app.resolve()
    if a.other_mac:
        global MOST_SPOT, MOST_ALL
        MOST_SPOT, MOST_ALL = OTHER_SPOT, OTHER_ALL
    if a.keep:
        a.keep.mkdir(parents=True, exist_ok=True)
        a.keep = a.keep.resolve()
    with tempfile.TemporaryDirectory() as t:
        home = pathlib.Path(t).resolve()
        for part in [voices] * a.voices + [shot] * a.shot or [videos]:
            part(a.app, a, home)
    print(f"{len(bad)} not as approved: {', '.join(bad)}" if bad else "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
