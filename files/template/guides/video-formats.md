---
name: video-formats
description: Show one video in other formats (9:16, 4:5, 1:1, 16:9) and make versions with another hook or ending. Read it when the person wants more than one format or version.
---

# Formats and versions

One project makes the video in every format. The layouts arrange themselves, so words, pictures, voice and looks are written once. Never copy the project for another format.

- What has to differ in a format goes into the scene's `in`, by format: `"in": { "16:9": { "place": { "text.title": { "x": -20 } }, "fx": { ... }, "move": { ... }, "objects": { "star": { "x": 30 } } } }`. Only the fields that differ are written; the rest comes from the scene. `null` takes out a field that the scene has. `captions/in` does the same for the captions.
- `./studio set SCENE KEY FIELD=VALUE ... --format 16:9` writes there for you.
- Look at each format that the person wants: `./studio stills --format 16:9`. Correct what is cropped badly, mostly with `px` and `py` of `media`, and what has too much or too little room.

To try several openings, add scenes that can stand in for the first one:

```json
{ "id": "hook", "layout": "title", "say": "You are paying too much for coffee.", "text": { "title": "Paying too much?" } },
{ "id": "hook-price", "instead": "hook", "layout": "numbers", "say": "Four dollars a day is fifteen hundred a year.", "text": { "title": "$1,500 a year" } },
```

- `instead` names the scene it takes the place of. It is a whole scene, with its own layout, words, voice and length. Any scene can have others, such as two calls to action.
- The video itself leaves them out. An export makes one more video with each, the rest being the same. Make them differ in the idea, not in one word: a question, a number, a result, a mistake people make.
- Look at one with `./studio stills --with hook-price`, and check them all with `./studio check --formats all --versions all`.
