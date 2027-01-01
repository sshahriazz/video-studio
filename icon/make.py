"""Writes the app icon: Inhouse.icon, the layered icon of macOS 26. An upright video frame with a roof is a house, its door is
a play button, and the houses behind it are the next scenes.

  python3 icon/make.py icon
  xcrun actool icon/Inhouse.icon --compile icon --app-icon Inhouse --platform macosx --target-device mac \\
    --minimum-deployment-target 26.0 --output-partial-info-plist /tmp/icon.plist
"""
import json, pathlib, sys
OUT = pathlib.Path(sys.argv[1]) / "Inhouse.icon"; (OUT / "Assets").mkdir(parents=True, exist_ok=True)
WIDE, TOP, EAVE, LOW, R = 400, 196, 396, 828, 40

def house(x, fill):
    a, b = x - WIDE / 2 + R, x + WIDE / 2 - R
    return f'<path d="M{x} {TOP + R} L{b} {EAVE + R * .4} L{b} {LOW - R} L{a} {LOW - R} L{a} {EAVE + R * .4} Z" fill="{fill}" stroke="{fill}" stroke-width="{R * 2}" stroke-linejoin="round"/>'
def play(fill): return f'<path d="M367 511 L523 596 L367 681 Z" fill="{fill}" stroke="{fill}" stroke-width="34" stroke-linejoin="round"/>'
# The icon fills the whole sheet, and the system cuts its corners.
def sheet(inside, defs=""): return f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024"><defs>{defs}</defs><g transform="translate(512 512) scale(1.1) translate(-534 -512)">{inside}</g></svg>'
RED = '<linearGradient id="r" gradientUnits="userSpaceOnUse" x1="0" y1="196" x2="0" y2="828"><stop offset="0" stop-color="#ff5a3d"/><stop offset="1" stop-color="#dc1032"/></linearGradient>'
art = {"play": sheet(play("#fffaf0")), "play-plain": sheet(play("#101010")), "first": sheet(house(450, "url(#r)"), RED), "first-plain": sheet(house(450, "#ffffff")),
       "second": sheet(house(540, "#fffaf0")), "third": sheet(house(630, "#1f5df2"))}
for name, text in art.items(): (OUT / "Assets" / f"{name}.svg").write_text(text)

def rgb(h): return "srgb:" + ",".join(f"{int(h[i:i+2], 16) / 255:.5f}" for i in (1, 3, 5)) + ",1.00000"
def ground(top, low): return {"linear-gradient": [rgb(top), rgb(low)], "orientation": {"start": {"x": .5, "y": 0}, "stop": {"x": .5, "y": 1}}}
def group(layer): return {"layers": [{"glass": True, **layer}], "shadow": {"kind": "neutral", "opacity": .5}, "translucency": {"enabled": False, "value": .5}, "specular": True}
# Three looks: light, dark, and the one where the system gives every icon a single colour and only light and dark count.
def drawn(name): return group({"name": name, "image-name-specializations": [{"value": f"{name}.svg"}, {"appearance": "tinted", "value": f"{name}-plain.svg"}]})
def filled(name, dark, plain): return group({"name": name, "image-name": f"{name}.svg", "fill-specializations": [{"appearance": "dark", "value": {"solid": rgb(dark)}}, {"appearance": "tinted", "value": {"solid": rgb(plain)}}]})
(OUT / "icon.json").write_text(json.dumps({
    "fill-specializations": [{"value": ground("#ffe169", "#ffb400")}, {"appearance": "dark", "value": ground("#2a3170", "#0c0e20")}],
    "groups": [drawn("play"), drawn("first"), filled("second", "#ffd23f", "#a8a8a8"), filled("third", "#35c9f5", "#6a6a6a")],
    "supported-platforms": {"squares": ["macOS"]}}, indent=2) + "\n")
