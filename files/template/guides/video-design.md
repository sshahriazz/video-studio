---
name: video-design
description: Fonts, objects, paints, looks, movement and what makes a scene look designed, in project.json. Read it before you add objects, effects, movement or fonts to a scene, or when a video looks plain.
---

# Make scenes look designed

- Give every scene one idea that belongs to the subject: a photo inside a drop for water, a sun on an arc that counts the hours, a ticket for an offer. Then one large word and little else.
- Depth: very large letters behind a person in the picture (`behind: "person"`, below), or a cut-out in front of them. Put the same word two or three times under each other, one filled and the others with `"color": "none"` and an `outline`.
- A picture or shape may be larger than the frame and move in from outside. Nothing of it is cut off.
- A full-frame `shape` of `box` is a ground of its own. With `from` on it and on the words above it, one scene changes its whole look on a spoken word. Read the time of a word in `voice/SCENE.json`, and let things start about 0.1 s before it.
- Things that belong together, such as a card and its text, go into a `group` with one `move`. On a button, give the shape and its words the same `arrive`, `arriveAt` and `stay`; `pop` keeps them together, `bounce` does not.
- After everything has arrived, keep a little life: a slow `move` to `"s": 1.04`, or a small `stay` on one thing.
- `"fps": 60` makes fast movement smoother.
- When it works in one format, look at the others: `./studio stills 1 4 8 --format 16:9`, and correct places and sizes in the scene's `in`.

## Place, look and movement of an element

- `place/KEY` on a scene: where the person dragged or resized something. `x`, `y` move it by percent of the frame, `s` is its size. For a full-frame picture `s` zooms in and `px`, `py` are the point that stays in view (50 is the middle). Leave these as they are. If the person asks you to move or resize one element, set `place`.
- `fx/KEY` on a scene: the look of one element. Everything is optional: `opacity` (1), `turn` in degrees, `blur`, `glow`, `shadow`, `round`, `exposure` in stops (0), `contrast` (1), `saturation` (1), `warmth` and `tint` (-1 to 1), `hidden`, `color` of the words and `fill` of the shape behind them (both are paints), `blend` (`multiply`, `screen`, `overlay`, `add`, `softlight`), and `font`, a file in `assets/fonts/`. More fields are under Looks. A green screen: `key` (0 to 1, how much to remove), `key_edge` (0.2), `screen` (the colour, such as `#00ff00`).
- `move/KEY` on a scene: how one element moves over time, on top of its `place`. A list of points such as `[{ "at": 0, "x": -40, "opacity": 0 }, { "at": 0.6 }]`. `at` is seconds from the start of the scene. `x`, `y` are percent of the frame, `s` is size, `turn` is degrees and `opacity` goes from 0 to 1; what a point leaves out is as designed. It moves softly from point to point, and with `"even": true` at one speed up to that point. Use it for a slow zoom on a picture (`media`), or for something that comes in, leaves or points at a moment. Keep it calm: one thing at a time. The layout has its own entrance too, so look at the stills.
- A point of `move` with `"rest": true` stops there for a moment. Without it the movement flows through the point.
- `vignette` and `grain` on a scene, 0 to 1: darker corners and film grain.

## Pictures and the people in them

`./studio pictures` says which of the files look best and how many faces they show. Use it before you choose.

- `fx/KEY/cut`: `person` shows only the people of a picture or video, `thing` only what stands in front, such as a product. No green screen is needed. It works best when the subject stands clear of its background, so look at the stills. On an object of type `picture`, `cut` goes directly on it.
- `fx/KEY/behind`: `person` or `thing` puts words or an object behind the people, or behind what stands in front, in the scene's own `media`. Use it for one large word that stays readable where it is covered, and never for a price or contact details.
- Faces stay in view by themselves when a picture is cut to the frame. `follow: false` turns that off.
- `brand/grade` is one colour look for all pictures: `film` (warm), `cool`, `faded`, `punch` (strong), `teal` (teal and orange), `mono`, or a `.cube` file in `assets/`. `gradeMuch`, 0 to 1, is how much of it. `fx/KEY/grade` is for one picture, and `none` leaves it out there. One look for the whole video ties pictures from different places together.

## Changing scenes

`transition` is one quiet kind for the whole video, and another one on the one or two scenes that matter. `cut`, `fade` and `blur` are calm. `slide`, `push`, `lift` and `wipe` lead on to the next thought. `whip`, `zoom`, `through` and `circle` are loud: once in a video is enough. Keep `transitionLen` between 0.3 and 0.6.

## Objects

`objects` on a scene is a list of things on top of its layout, from the back to the front, at most 28. They need no build and the person can drag and change each one. Try them before you write a layout.

```json
"objects": [
  { "id": "badge", "type": "shape", "shape": "burst", "x": 28, "y": -30, "w": 34, "color": "accent", "arrive": "pop", "arriveOn": "half" },
  { "id": "badge-words", "type": "text", "text": "50% off", "x": 28, "y": -30, "size": 7, "w": 26, "turn": -8, "color": "on-accent", "arrive": "pop", "arriveOn": "half" },
  { "id": "swoosh", "type": "line", "points": [[-30, 12], [0, 8], [26, 13]], "bend": true, "wide": 1.6, "ends": "arrow", "color": "accent", "arrive": "draw", "arriveAt": 0.8 },
  { "id": "party", "type": "pieces", "shape": "confetti", "amount": 60, "color": "accent" }
]
```

- `x`, `y`: percent of the frame from its middle. `w`, `h`, `size`, `wide`: percent of the frame's short side; `h` 0 keeps the shape. `turn` in degrees, `s` a scale.
- `type` `text`: `text`, `size`, `w` (longest line), `align` (0, 0.5, 1), `face` (`display`, `body`, `bold`).
- `shape`: `box`, `circle`, `pill`, `triangle`, `diamond`, `pentagon`, `hexagon`, `octagon`, `polygon`, `star`, `burst`, `sparkle`, `flower`, `blob`, `heart`, `drop`, `half`, `plus`, `arrow`, `bolt`, `bubble`, `shield`, `ticket`, `ribbon`, `tag`, `slant`, `cloud`. `corner`, `sides`, `hole` (0 to 0.97), and `becomes` with `becomesAt`, `becomesLen` to turn into another shape.
- `icon`, in `shape`: `check`, `cross`, `plus`, `arrow`, `up`, `clock`, `pin`, `phone`, `star`, `bolt`, `calendar`, `chat`, `cart`, `heart`, `user`, `home`, `chart`, `search`, `play`, `lock`, `tag`, `gift`, `globe`, `cup`, `mail`, `photo`, `bulb`, `team`, `bell`, `wallet`. `wide` makes its lines bolder.
- `line`: `points`, `wide`, `dash`, `bend`, `ends` (`arrow`, `both`, `dots`).
- `picture`: `file`, a picture or video. `drawing`: `file`, an SVG, sharp at any size, which takes colours and outlines. When the person gives an SVG, the app keeps both `assets/NAME.svg` and a picture `assets/NAME.png`.
- `pieces`, in `shape`: `confetti`, `burst`, `sparkles`, `snow`, `rain`, `bubbles`, `hearts`. `amount`, `size`.
- `group`: an object of type `group`; others name it in their `group` and move with it.
- `behind: true` puts it under the layout's words. `from` and `to` are the seconds it is shown.
- It also takes `move` (as above) and every field under Looks, directly on the object.

`./studio object add SCENE TYPE FIELD=VALUE ...` adds one and prints its id, `object list SCENE`, `object set SCENE ID FIELD=VALUE ...`, `object order SCENE ID front` and `object remove SCENE ID` do the rest.

## Paints

`color`, `fill`, `mark`, `depthColor`, `shadowColor`, `glowColor` and the `color` of an outline take any of these:

- `#e4572e`, or a name that follows the brand: `accent`, `text`, `background`, `on-accent`. `accent/40` is see-through, 40 percent of the colour. Prefer names, so that a new brand recolours everything.
- `linear(90, #ff2d55, #ffb340)`: degrees, then two or more colours, each with a place if you like (`accent 60%`). `radial(a, b)`, `corners(a, b, c, d)`.
- `stripes(45, 3, a, b)`: degrees and width. `dots(3, ground, dot)`: size.
- `picture(assets/x.jpg)`: a picture or video inside the letters or the shape. `none`: empty, for letters that are only an outline.

## Looks

These go in `fx/KEY` for an element of the layout, and directly on an object.

- `outline`: `[{ "color": "#ffffff", "wide": 1.2 }, { "color": "#111111", "wide": 0.6 }]`, from the letters outwards, at most 6.
- `depth` with `depthTurn` and `depthColor`: solid letters. 1 to 3 is a block, 40 and more a long shadow. `shadow` with `shadowColor`, `shadowX`, `shadowY`. `glow` with `glowColor`.
- Letters: `spacing`, `leading`, `stretch`, `slant`, `curve` (degrees of a circle), `caps` (`upper`, `lower`), and `mark`, the colour of words between *stars* in the text.
- Coming in: `arrive` (`rise`, `fall`, `left`, `right`, `pop`, `zoom`, `spin`, `swing`, `bounce`, `blur`, `scatter`, `fade`, `type`, `draw` for lines and icons, `none`), `by` (`words`, `letters`, `all`), `arriveAt`, `arriveLen`, `arriveStep`, and `arriveOn`, a word the voice says. Going out: `leave`, `leaveAt`.
- While it is there: `stay` (`float`, `wave`, `pulse`, `beat`, `swing`, `wiggle`, `spin`, `blink`), `stayMuch`, `stayLen`.
- Effects: `shine`, `glitch`, `wobble` (drawn by hand), `streak` with `streakTurn`, `noise`.

`./studio look use NAME SCENE KEY` puts a ready one on: `neon`, `neon-pink`, `chrome`, `gold`, `sticker`, `comic`, `retro`, `sunset`, `candy`, `paper`, `long-shadow`, `block`, `outline`, `brand-gradient`, `pop-dots`, `glitch`, `ink`, `speed`. `./studio look list` also shows the person's own.

One strong look in a scene is enough, on its largest words. Keep small text and captions plain so that they can be read. Look at the stills after each change.

## Fonts

`brand/font` is for headlines and `brand/bodyFont` for the rest. Use a name from this list, or a TTF or OTF file the person added, such as `assets/fonts/Acme-Bold.ttf`.

- For both: `Bricolage Grotesque`, `DM Sans`, `Poppins`, `Hind Siliguri` (Bangla and Hindi), `Space Mono` (typewriter).
- Strong headlines: `Anton` (tall and narrow), `Archivo Black` (wide), `Titan One` (round), `Bangers` (comic), `Righteous` (retro).
- Elegant headlines: `Gloock`, `Abril Fatface`, `Instrument Serif` (thin; also for quotes).
- By hand: `Caveat Brush`, `Permanent Marker`, `Pacifico` (script). `Monoton` is neon tubes, for one or two large words.

Pair a loud headline font with `DM Sans` or `Poppins`. Two families in a video are enough. One text can have its own font with `fx/KEY/font`. Use only fonts the person supplied or that are free to use, and check the letters: a font without a sign shows another font's.
