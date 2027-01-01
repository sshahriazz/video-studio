#!/usr/bin/env python3
"""Gives the website what it shows from the app itself: the templates with their moving pictures, and the ready looks.

Writes site/made/, which git ignores, and the numbers in site/index.html that stand in <b data-n="NAME">. The website's
workflow runs it before it publishes. Run it too before you open site/index.html on your Mac.
"""
import json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
MADE = ROOT / "site/made"


def main():
    templates = json.loads((ROOT / "files/templates.json").read_text())
    looks = json.loads((ROOT / "files/looks.json").read_text())
    shutil.rmtree(MADE, ignore_errors=True)
    MADE.mkdir(parents=True)
    cards = []
    for t in templates:
        shutil.copy(ROOT / f"files/previews/{t['id']}.mp4", MADE)
        brand = t["project"]["brand"]
        cards.append({"id": t["id"], "title": t["title"], "group": t["group"], "about": t["about"],
                      "asks": [f["name"] for f in t["facts"]], "ground": brand["background"]})
    (MADE / "data.js").write_text(f"const TEMPLATES = {json.dumps(cards, ensure_ascii=False)}\nconst LOOKS = {json.dumps(looks, ensure_ascii=False)}\n")
    app = lambda name: (ROOT / "app" / name).read_text()
    things = lambda name: len(re.findall(r"ThingKind \{", re.search(rf"fn thing_{name}\(\).*?\n\] }}", app("thing.blood"), re.S).group(0)))
    count = {"templates": len(templates), "looks": len(looks), "layouts": len(re.findall(r'LayoutInfo \{ value: "', app("layouts.blood"))),
             "fonts": len(re.findall(r'BuiltFont \{ name: "', app("film.blood"))), "shapes": things("shapes"), "icons": things("icons")}
    page = ROOT / "site/index.html"
    text = page.read_text()
    new = re.sub(r'(<b data-n="(\w+)">)\d+(</b>)', lambda m: f"{m.group(1)}{count[m.group(2)]}{m.group(3)}", text)
    if new != text:
        page.write_text(new)
    print(", ".join(f"{v} {k}" for k, v in count.items()))


main()
