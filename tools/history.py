#!/usr/bin/env python3
"""Checks the kept versions of a video where they could break: many programs at once, and a program that is killed.

  history.py APP

Works on a small video that it makes itself in a folder of its own. Nothing of the person's is touched.
"""
import json, os, pathlib, random, shutil, signal, subprocess, sys, tempfile, time

APP = pathlib.Path(sys.argv[1]).resolve()
STUDIO, RES = APP / "Contents/MacOS/studio", APP / "Contents/Resources"
HOME = pathlib.Path(tempfile.mkdtemp(prefix="inhouse-history-"))
DIR = HOME / "video"
ENV = dict(os.environ, HOME=str(HOME), VIDEO_STUDIO_RES=str(RES))
ENV.pop("VIDEO_STUDIO_JOB", None)
HIST = DIR / ".studio/history"


def studio(*args, **more):
    return subprocess.Popen([STUDIO, DIR, *args], env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **more)


def said(*args):
    p = studio(*args)
    out = p.communicate()[0]
    assert p.returncode == 0, f"{args}: {out}"
    return out


def change(i):
    video = json.loads((DIR / "project.json").read_text())
    video["brief"] = f"Change {i}"
    (DIR / "project.json").write_text(json.dumps(video))
    (DIR / f"assets/picture{i % 7}.jpg").write_bytes(os.urandom(300_000 + i))
    if i % 3 == 0:
        (DIR / "voice/one.wav").write_bytes(os.urandom(50_000))


def whole():
    """Every version that is there can be read and has all its files."""
    versions = []
    for f in HIST.glob("*.json"):
        v = json.loads(f.read_text())
        for k in v["files"]:
            stored = list((HIST / "files").glob(k["key"] + "*"))
            assert stored, f"version {v['n']} lacks {k['path']}"
            if k["path"] not in ("project.json",):
                assert stored[0].stat().st_size == k["len"], f"version {v['n']}: {k['path']} is cut off"
        versions.append(v["n"])
    return sorted(versions)


def files():
    return {str(f.relative_to(DIR)): f.read_bytes() for d in ("assets", "voice") for f in sorted((DIR / d).iterdir()) if f.is_file()}


try:
    for d in ("assets", "voice", ".studio"):
        (DIR / d).mkdir(parents=True)
    (DIR / "scenes.blood").write_text((RES / "template/scenes.blood").read_text())
    (DIR / "project.json").write_text(json.dumps({"name": "History", "format": "9:16", "fps": 30, "scenes": [{"id": "one", "layout": "title", "duration": 2, "text": {"title": "One"}}, {"id": "two", "layout": "title", "duration": 2, "text": {"title": "Two"}}]}))

    # Killed in the middle, at every moment.
    random.seed(3)
    for i in range(60):
        change(i)
        p = studio("keep", f"Version {i}")
        time.sleep(random.uniform(0, 0.05))
        p.send_signal(signal.SIGKILL)
        p.communicate()
    killed = len(whole())
    said("keep", "After the kills")
    print(f"ok: killed 60 times, {killed} versions were complete and no other is there")

    # Many at once.
    before = len(whole())
    change(100)
    many = [studio("set", "one" if k % 2 else "two", "text.title", f"scale=1.{k + 1}") for k in range(8)] + [studio("keep", f"Together {k}") for k in range(8)]
    assert all(p.wait() == 0 for p in many), "a command failed while others were at work"
    said("history")
    assert len(whole()) >= before + 1
    print("ok: 16 commands at once")

    # Going back while killed: then once more, and everything is there.
    target = files()
    text = json.loads((DIR / "project.json").read_text())
    n = json.loads(said("history", "--json"))["versions"][-1]["n"]
    for i in range(101, 112):
        change(i)
    said("keep", "Later")
    for i in range(10):
        p = studio("back", str(n))
        time.sleep(random.uniform(0, 0.04))
        p.send_signal(signal.SIGKILL)
        p.communicate()
    json.loads((DIR / "project.json").read_text())
    said("back", str(n))
    now = files()
    assert all(now[k] == v for k, v in target.items()), "a file is not as it was"
    assert json.loads((DIR / "project.json").read_text()) == text, "the project is not as it was"
    whole()
    print("ok: going back, killed ten times on the way, ends exactly where it should")
finally:
    shutil.rmtree(HOME, ignore_errors=True)
