"""Makes the colour looks that come with the app, as .cube files in files/looks/.

usage: python3 tools/grades.py
Each look is a short formula on red, green and blue from 0 to 1, as the screen shows them.
"""
import os

SIDE = 17
HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "files", "looks")


def light(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def mix(a, b, k): return a + (b - a) * k
def curve(x, k): return mix(x, x * x * (3 - 2 * x), k)
def strong(c, k): l = light(c); return [mix(l, x, k) for x in c]


def split(c, dark, bright):
    """Adds one colour to the shadows and another to the lights, and keeps black and white nearly so."""
    l = light(c)
    low, high = (1 - l) ** 2 * l * 4, l * l * (1 - l) * 4
    return [x + dark[i] * low + bright[i] * high for i, x in enumerate(c)]


def film(c): return [mix(0.025, 0.975, curve(x, 0.45)) for x in split(strong(c, 0.92), (0.0, 0.02, 0.035), (0.075, 0.03, -0.06))]
def cool(c): return [curve(x, 0.35) for x in split(strong(c, 0.88), (-0.03, 0.01, 0.08), (-0.03, 0.012, 0.045))]
def faded(c): return [mix(0.085, 0.94, curve(x, 0.15)) for x in split(strong(c, 0.72), (0.02, 0.0, 0.04), (0.03, 0.015, -0.03))]
def punch(c): return [curve(x, 0.65) for x in strong(c, 1.28)]
def teal(c): return [curve(x, 0.4) for x in split(strong(c, 1.05), (-0.09, 0.03, 0.08), (0.10, 0.02, -0.09))]
def mono(c): l = curve(0.34 * c[0] + 0.56 * c[1] + 0.10 * c[2], 0.5); return [l, l, l]


os.makedirs(HOME, exist_ok=True)
for name, title, how in [("film", "Warm film", film), ("cool", "Cool", cool), ("faded", "Faded", faded), ("punch", "Strong colours", punch), ("teal", "Teal and orange", teal), ("mono", "Black and white", mono)]:
    out = [f'TITLE "{title}"', f"LUT_3D_SIZE {SIDE}"]
    for b in range(SIDE):
        for g in range(SIDE):
            for r in range(SIDE):
                out.append(" ".join(f"{min(max(x, 0), 1):.4f}" for x in how([v / (SIDE - 1) for v in (r, g, b)])))
    open(os.path.join(HOME, name + ".cube"), "w").write("\n".join(out) + "\n")
    print(name, len(out))
