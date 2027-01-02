---
name: video-layouts
description: Write a layout of your own in scenes.blood, for a scene that the built-in layouts with objects and looks cannot give.
---

# Custom layouts

The built-in layouts with objects and looks reach far, and all of it stays easy to change by hand. For scenes that need a design or motion they cannot give, write your own in `scenes.blood`, in Blood, the language Bloodshot is written in. A layout is a function that draws one moment of a scene with a pen. `layouts` picks the function by the scene's `layout`, and answers `false` for a name it does not know, so the built-in ones still work.

```blood
namespace project

fn my_pass(f: Film, s: SceneFile, n: Now, mut p: Pen) {
    let (safe, u) = (f.safe(), f.u)
    // The picture, coming slowly closer, darker towards the foot.
    p.ground(f, black(1.0))
    p.media(f, s, n, Motion { scale: mix(1.02, 1.14, n.p) })
    p.shade(f.frame(), black(0.1), black(0.6))
    p.vignette = 0.4
    // A headline and a card, stacked in the middle of the safe area.
    let start = p.mark()
    let _ = p.text(f, "text.title", s.line("title"), ui.Rect { h: 0.0, ..safe }, Text { size: 13.0 * u, ink: hex("#ffffff"), max_h: 0.3 * f.h, from: 0.1, shadow: 3.0 * u }, Motion {})
    // The card drops in when the voice says "Dubai", or at 0.6 s when it never does.
    let at = s.word("dubai") ?? 0.6
    let card = p.open("card", hex("#ffffff"), 4.0 * u, 8.0 * u, n.enter(f, at, From.Drop))
    let city = p.text(f, "text.city", s.line("city"), ui.Rect.new(safe.x + 6.0 * u, safe.y, safe.w - 12.0 * u, 0.0), Text { size: 12.0 * u, ink: f.accent, align: 0.0, max_h: 16.0 * u }, Motion {})
    let _ = p.text(f, "text.gate", s.line("gate"), ui.Rect.new(city.x, city.y + city.h + 2.0 * u, safe.w - 12.0 * u, 0.0), Text { size: 4.0 * u, face: Face.Bold, ink: hex("#5b554c"), align: 0.0, leading: 1.3 }, Motion { alpha: n.since(at + 0.4, 0.3) })
    p.close(card, 6.0 * u, safe.w)
    p.column(start, safe, 5.0 * u, 0.5)
}

pub fn layouts(f: Film, s: SceneFile, n: Now, mut p: Pen) -> bool {
    if s.layout == "boarding-pass" { my_pass(f, s, n, mut p) }
    else { return false }
    true
}
```

Run `./studio layouts` after each change. It builds the layouts in about 5 to 20 seconds and prints mistakes with their line in `scenes.blood`; the preview keeps the last good version until then. Changes to `project.json` need no build. This needs Bloodshot 3D and Apple's Command Line Tools; `./studio status` says whether they are there, and the app's System window installs them.

The picture must depend only on the moment `n`: no clock, no random numbers. Frames are drawn out of order.

**Give every element the key of the field it shows**: `text.title` for `text/title`, `items.0`, `media`, `logo`, and any other name for shapes, such as `card`. The key is how a click finds the element, and how `place` and `fx` reach it. If you rename a key, move its `place` and `fx` entries too.

What a layout is given:

| | |
|---|---|
| `f.w`, `f.h`, `f.u` | the frame in points, and one percent of its short side. Size everything with `f.u` so all formats work |
| `f.safe()`, `f.frame()`, `f.wide()` | the box clear of captions and app buttons, the whole frame, and whether it is landscape |
| `f.back`, `f.ink`, `f.accent`, `f.on_accent`, `f.logo` | the brand |
| `s.line("title")`, `s.items`, `s.media`, `s.id` | the scene's copy and picture |
| `s.value("photos.0.file") ?? ""`, `s.number("photos.0.x", 50.0)` | anything you put in the scene's `data`, by path. The part after `??` is used when it is not there |
| `s.word("dubai")` | the second the voice says a word, or nothing: `s.word("dubai") ?? 0.6` |
| `n.t`, `n.dur`, `n.p` | seconds from the scene's start, its length, and the share that has passed, 0 to 1 |
| `n.since(at, len)` | 0 before `at`, then up to 1 over `len` seconds |
| `n.enter(f, at, From.Up)` | a ready entrance: `Up`, `Left`, `Right`, `Small`, `Drop`, `Fade` |

What the pen draws, from the back to the front:

| | |
|---|---|
| `p.ground(f, colour)` | one colour behind everything |
| `p.media(f, s, n, motion)` | the scene's picture or video over the whole frame |
| `p.picture(f, key, file, box, second, motion)` | any picture or video of the project, cut to a box. `p.aim(x, y)` after it picks what stays in view |
| `p.backdrop(f, s, n, zoom)` | what the built-in layouts stand on: the picture with a shade, or the brand's ground |
| `p.shade(box, top, low)` | colour from top to bottom, over a picture |
| `p.text(f, key, words, box, Text { .. }, motion)` | words that wrap to the box, share the lines evenly and shrink to `max_h`. Returns the box they took |
| `p.panel(key, box, colour, radius, shadow, motion)` | a rounded shape |
| `let c = p.open(key, colour, radius, shadow, motion)` ... `p.close(c, pad, width)` | a card that grows around what you draw in between, and carries it along |
| `p.star(key, box, colour, motion)`, `p.check(key, box, colour, motion)` | signs |
| `p.look(Fx { exposure: -0.8, blur: 1.0, ..Fx {} })`, `p.blend("screen")` | grade or blend the last thing drawn |
| `p.grain = 0.1`, `p.vignette = 0.4` | for the whole scene |
| `let m = p.mark()` ... `p.column(m, box, gap, at)` | stack everything since the mark, `at` 0 top, 0.5 middle, 1 bottom; it shrinks when it is too tall. `p.join()` ... `p.part()` keeps things side by side as one row |

- `Text`: `size`, `ink`, `face` (`Face.Display`, `Face.Body`, `Face.Bold`), `align` (0 left, 0.5 middle, 1 right), `valign`, `leading`, `max_h`, `shadow`, `fill` with `pad_x`, `pad_y`, `radius` for a pill or button, `from` and `step` to bring words in one after another, `lit` and `lit_ink` to colour one word. A box with height 0 lets the text take what it needs.
- `Motion`: `dx`, `dy`, `scale`, `turn` in degrees, `alpha`, `blur`. Curves: `slow`, `smooth`, `settle` (lands with a small overshoot), `mix(a, b, k)`, `clamp01`. `counted("$1,250", k)` counts a number up.
- Colours: `hex("#ffd05a")`, `black(0.5)`. Boxes: `ui.Rect.new(x, y, w, h)`. Sines: `std.f32.sin(n.t)`.
- Blood: `let` can be changed later. Numbers here are `f32`, so write `4.0`, not `4`. Turn a count into one with `i.to_f32()`. Loop with `for i in 0..s.items.len() { .. }`. Pass the pen on as `mut p`. Start your own function names with one word, such as `my_`, so they do not clash.

The app builds `scenes.blood` by itself when it changes, but run the command anyway: it shows the mistakes here.
