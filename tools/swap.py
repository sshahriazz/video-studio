#!/usr/bin/env python3
"""swap.py: tries the script with which the app puts a new version in its own place, from app/update.blood, on small
stand-ins in a temporary folder. A good update stays, and one that does not open or cannot be copied brings the old app back."""
import os, pathlib, re, shutil, subprocess, sys, tempfile

source = (pathlib.Path(__file__).resolve().parent.parent / "app/update.blood").read_text()
script = re.search(r'const CHANGE: str = "(.*?)(?<!\\)"\n', source, re.S).group(1).replace('\\"', '"').replace("$$", "$")
# Waiting 90 seconds for an app that never opens is right for a person and too long for a test.
assert "-lt 180" in script and "/usr/bin/open -n" in script and "/usr/bin/ditto" in script
script = script.replace("-lt 180", "-lt 4")


def app(path, name):
    (path / "Contents").mkdir(parents=True)
    (path / "Contents/name").write_text(name)


def run(opens, copies=True):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        side, at = t / "My Apps", t / "data update"
        here, new = side / "Inhouse.app", at / "new/Inhouse.app"
        app(here, "old"), app(new, "new")
        # A stand-in for macOS opening the app. The new one says that it works, or does not.
        opener = t / "open"
        opener.write_text(f'#!/bin/sh\ncat "$2/Contents/name" >> "{t}/opened"; echo >> "{t}/opened"\n'
                          + (f'grep -q new "$2/Contents/name" && printf x > "{at}/started"\n' if opens else "") + "exit 0\n")
        opener.chmod(0o755)
        text = script.replace("/usr/bin/open", f'"{opener}"')
        if not copies:
            text = text.replace("/usr/bin/ditto", "/usr/bin/false")
        old = subprocess.Popen(["/bin/sleep", "0.4"])
        job = subprocess.Popen(["/bin/sh", "-c", text, "change", str(old.pid), str(here), str(new), str(at), "9.9.9"])
        old.wait()
        job.wait(30)
        failed = at / "failed"
        return ((here / "Contents/name").read_text(), failed.read_text() if failed.exists() else "",
                (t / "opened").read_text().split(), sorted(x.name for x in side.iterdir()))


bad = 0
for what, got, want in [
    ("a good update stays", run(True), ("new", "", ["new"], ["Inhouse.app"])),
    ("one that does not open goes away again", run(False), ("old", "9.9.9", ["new", "old"], ["Inhouse.app"])),
    ("one that cannot be copied changes nothing", run(True, False), ("old", "9.9.9", ["old"], ["Inhouse.app"])),
]:
    print("ok  " if got == want else "BAD ", what, "" if got == want else f"{got}, not {want}")
    bad += got != want
sys.exit(1 if bad else 0)
