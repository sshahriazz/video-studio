#!/usr/bin/env python3
"""Keeps FEATURES.md up to date with the app's source.

  features.py                     rewrites the parts of FEATURES.md that come from the source
  features.py --build 41 --commit SHA --date 2027-01-01
                                  the same, and says which build this is and what changed (used by every build on GitHub)
  features.py --strict            also fails when the app has a control that FEATURES.md does not describe (used for releases)
  features.py --notes             prints what changed since the last release, for the release page

Only the text between `<!-- auto:NAME -->` and `<!-- /auto -->` is rewritten. Everything else is written by hand.
"""
import argparse, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "app"
FEATURES = ROOT / "FEATURES.md"
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')

# Functions that put a control with a name on the screen. Their capitalised texts are the names people see.
CONTROLS = ("push_button|ui.kit.button|ui.kit.icon_button|ui.kit.checkbox|num_row|side_flag|side_switch|side_pick|side_section"
            "|side_colour|side_font_pick|side_small_button|sound_strip|choice|SideChoice|side_box"
            "|side_part|next_step|bar_icon|new_tile|file_row|side_paint|ThingKind|chips|pick_row|l3_slide|line_icon|home_start|sound_toggle|sg_button").replace(".", r"\.")
CALL = re.compile(rf"(?<![\w.])(?:{CONTROLS})\b\s*[({{]")
# Lists that the panels turn into controls.
LISTS = re.compile(r"(?:const (?:SIDE_TABS|L3_KINDS)\b[^=]*= |for [mx] in )(?=\[)")


def read(name):
    return (APP / name).read_text()


def version():
    return re.search(r'version: "([^"]+)"', read("package.blood")).group(1)


def minimum():
    return re.search(r"LSMinimumSystemVersion</key><string>([\d.]+)<", (ROOT / "pack.sh").read_text()).group(1)


def call_text(source, start):
    """From the opening bracket at `start` to the one that closes it. Brackets inside texts do not count."""
    depth, i, n = 0, start, len(source)
    while i < n:
        c = source[i]
        if c == '"':
            i = STRING.match(source, i).end() if STRING.match(source, i) else i + 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return source[start:i + 1]
        i += 1
    return source[start:]


def controls():
    """The name of every control, with the file it is in."""
    found = {}
    for path in sorted(APP.glob("*.blood")):
        if path.stem.endswith("_tests"):
            continue
        source = "\n".join("" if l.lstrip().startswith("//") else l for l in path.read_text().split("\n"))
        for start in [m.end() - 1 for m in CALL.finditer(source)] + [m.end() for m in LISTS.finditer(source)]:
            for text in STRING.findall(call_text(source, start)):
                name = text.strip()
                if re.match(r"[A-Z0-9][^$\\]*$", name) and 2 < len(name) <= 48 and not name.endswith((".", "?")) and re.search("[a-z]", name) and not re.search("[:=]", name):
                    found.setdefault(name, path.name)
    return found


# Lines in the left panel that the box Find a setting leaves out on purpose: they say the same as another one.
NOT_FOUND = {"How they come in", "Captions in these scenes", "Look", "Word", "Spoken word", "Colour 1", "Top left"}


def not_findable():
    """Settings of the left panel that the box Find a setting does not know."""
    known = set(re.findall(r'Setting \{ name: "([^"]+)"', read("find.blood")))
    missing = {}
    for path in sorted(APP.glob("*.blood")):
        if path.stem.endswith("_tests") or path.stem == "find":
            continue
        source = "\n".join("" if l.lstrip().startswith("//") else l for l in path.read_text().split("\n"))
        for m in re.finditer(r"(?<![\w.])(?:num_row|side_pick|side_flag|side_colour|side_font_pick)\(a, mut v, ", source):
            names = [t for t in STRING.findall(call_text(source, m.end() - len("(a, mut v, "))) if re.match("[A-Z]", t)]
            if names and "$" not in names[0] and names[0] not in known | NOT_FOUND:
                missing[names[0]] = path.name
    return missing


def table(head, rows):
    clean = lambda c: str(c).replace("|", "\\|")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(clean, r)) + " |" for r in rows])


def commands():
    text = re.search(r'const HELP: str = "(.*?)"\n', read("jobs.blood"), re.S).group(1)
    return "```text\n" + "\n".join(l[2:] if l.startswith("  ") else l for l in text.split("\n")[1:]) + "\n```"


def templates():
    rows = []
    for t in json.loads((ROOT / "files/templates.json").read_text()):
        rows.append((t["title"], t["group"], t["about"], len(t["project"]["scenes"])))
    goals = re.findall(r'"([^"]+)"', re.search(r"const TEMPLATE_GROUPS.*?= \[(.*?)\]", read("templates.blood")).group(1))
    rows.sort(key=lambda r: goals.index(r[1]))
    return table(("Template", "Goal", "Good for", "Scenes"), rows)


def layouts():
    rows = re.findall(r'LayoutInfo \{ value: "([^"]+)", name: "([^"]+)", note: "([^"]+)"', read("layouts.blood"))
    return table(("Layout", "What it shows", "Name in `project.json`"), [(n, w, f"`{v}`") for v, n, w in rows])


def things():
    """Shapes, signs and pieces, with the names that project.json uses."""
    text, rows = read("thing.blood"), []
    for name, what in (("shapes", "Shape"), ("icons", "Icon"), ("pieces", "Confetti and more")):
        found = re.findall(r'value: "([^"]+)", name: "([^"]+)"', re.search(rf"fn thing_{name}\(\).*?\n\] }}", text, re.S).group(0))
        rows.append((what, len(found), ", ".join(f"{n} `{v}`" for v, n in found)))
    return table(("Object", "How many", "Which, with their name in `project.json`"), rows)


def looks():
    return ", ".join(f"{l['name']} `{l['id']}`" for l in json.loads((ROOT / "files/looks.json").read_text())) + "."


def fonts():
    return ", ".join(re.findall(r'BuiltFont \{ name: "([^"]+)"', read("film.blood"))) + "."


def moods():
    """The moods of the music and the ready sound effects, with the names that the commands use."""
    named = lambda kind, file: ", ".join(f"{n} `{i}`" for i, n in re.findall(rf'{kind} \{{ id: "([^"]+)", name: "([^"]+)"', read(file)))
    return f"- **Moods:** {named('Mood', 'music.blood')}.\n- **Ready effects:** {named('Noise', 'noise.blood')}."


def keys():
    return table(("Keys", "What they do"), re.findall(r'KeyRow \{ keys: "([^"]+)", what: "([^"]+)" \}', read("keys.blood")))


def parts():
    rows = []
    for m in re.finditer(r'Need \{ id: "(\w+)", name: "([^"]+)", why: "([^"]+)"(.*)', read("cmd_health.blood")):
        size = re.search(r"expect: (\d+)", m.group(4))
        n = int(size.group(1)) if size else 0
        why = m.group(3).replace("$COMPOSER_TERMS", re.search(r'COMPOSER_TERMS: str = "([^"]+)"', read("music.blood")).group(1))
        rows.append((m.group(2), why, "" if not n else f"{n / 1e9:.1f} GB" if n >= 1e9 else f"{n / 1e6:.0f} MB"))
    return table(("Part", "What it is for", "Space"), rows)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout.strip()


def changes(before="HEAD"):
    """What changed since the last release. Without a release, the newest 15 changes."""
    last = git("describe", "--tags", "--abbrev=0", "--match", "v*", f"{before}")
    log = git("log", "--no-merges", "--format=%h%x09%an%x09%s", *([f"{last}..HEAD"] if last else ["-15"]))
    lines = [l.split("\t", 2) for l in log.split("\n") if l]
    lines = [f"- {s} ({h})" for h, who, s in lines if "[bot]" not in who]
    return last, "\n".join(lines) or "- No changes."


def undescribed(text):
    text = text.lower()
    return {n: f for n, f in controls().items() if n.lower() not in text}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build"); p.add_argument("--commit", default=""); p.add_argument("--date", default="")
    p.add_argument("--strict", action="store_true"); p.add_argument("--notes", action="store_true")
    a = p.parse_args()
    if a.notes:
        print(changes("HEAD^")[1])
        return 0
    text = FEATURES.read_text()
    auto = re.compile(r"(<!-- auto:(\w+) -->\n).*?(<!-- /auto -->)", re.S)
    blocks = {"commands": commands(), "templates": templates(), "layouts": layouts(), "parts": parts(), "keys": keys(), "things": things(), "looks": looks(), "fonts": fonts(), "moods": moods()}
    missing = undescribed(auto.sub("", text) + "".join(blocks.values()))
    blocks["missing"] = "Nothing. Every control in the app is described above."
    if missing:
        blocks["missing"] = table(("Control", "Where in the source"), [(n, f"`app/{f}`") for n, f in sorted(missing.items())])
    if a.build:
        last, log = changes()
        blocks["build"] = (f"**Version {version()}, build {a.build}** ({a.date}, commit `{a.commit[:7]}`), for macOS {minimum().split('.')[0]} or later on Apple silicon.\n\n"
                           f"Changes since {last or 'the start'}:\n\n{log}")
    seen = []

    def put(m):
        seen.append(m.group(2))
        return m.group(0) if m.group(2) not in blocks else f"{m.group(1)}{blocks[m.group(2)]}\n{m.group(3)}"

    new = auto.sub(put, text)
    lost = {"build", *blocks} - set(seen)
    if lost:
        print(f"FEATURES.md has no place for: {', '.join(sorted(lost))}")
        return 1
    if new != text:
        FEATURES.write_text(new)
    print(f"FEATURES.md: {'updated' if new != text else 'up to date'}, {len(controls())} controls, {len(missing)} not described")
    for n, f in sorted(missing.items()):
        print(f"{'::warning::' if a.build else '  '}FEATURES.md does not describe \"{n}\" (app/{f})")
    lost = not_findable()
    for n, f in sorted(lost.items()):
        print(f"Find a setting does not know {n} (app/{f}): add it to settings() in app/find.blood.")
    return 1 if (missing or lost) and a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
