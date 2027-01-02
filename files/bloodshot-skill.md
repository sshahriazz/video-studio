---
name: bloodshot
description: Direct, light, render and check real 3D shots and motion graphics for this video with Bloodshot. Use for product shots, glass, liquid, cloth, smoke, physics, 3D type, camera moves, and for any request to change a clip in clips/*.blood.
---

# Bloodshot in Inhouse

Bloodshot's own guide is in `.studio/bloodshot/SKILL.md`, with a page per craft in `.studio/bloodshot/references/`. Read `SKILL.md` first, then only the pages your shot needs.

## The steps

1. `./studio catalog "area light" --json` searches recipes and the API.
2. Write `clips/<name>.blood` with `namespace bloodshot.<name>`. Names use lowercase letters, numbers and `_`. Match the project's size and shape, and wire choices the person may ask about as controls.
3. `./studio clip-check <name> f0,f30,f60` builds it and saves stills in `.studio/clip-<name>/`, with `sheet.png` showing them side by side. Look at that, and fix it here, where it is quick.
4. `./studio clip <name> --draft` makes a quick version for the preview. `./studio clip <name>` makes the final one. Both write `assets/<name>.mp4`; use it as a scene's `media`. Render the final version before you say the video is ready.
5. `./studio clip <name> --draft --set gloss=0.8` changes a control without rewriting the scene.

The person can also open a clip in the app's 3D editor, click objects and lights, and change them by hand. For that to work well, give each separate thing its own draw and its own colour.

- `looks`: changes the person made by hand to a 3D clip, by clip name. Each entry is a thing in drawing order (`kind` and `was` say which one it is; `camera` is the whole picture) with its new `color`, `gloss`, `coat`, `metal`, `size`, `turn`, `move`, `power` or `exposure`. `./studio clip` and `clip-check` apply them on top of the script. Leave them as they are. If you change the same thing in the script, or add or remove objects, update or remove the entry so the two do not fight.

## Run its tools through the app

The guide is written for its own repository. Here, use the app's command and the name of your clip:

| The guide says | You run |
|---|---|
| `./scripts/bloodshot catalog "soft light" --json` | `./studio bloodshot catalog "soft light" --json` |
| `./scripts/bloodshot verify FILM` | `./studio clip-check FILM f0,f30,f60` (also saves stills and `sheet.png`) |
| `./scripts/bloodshot scout FILM`, `params`, `strip`, `inspect`, `qa`, `diff`, `sheet`, `frames`, `track` ... | `./studio bloodshot scout FILM` and so on |
| `./target/FILM --pick 540,960 --at f60 --json`, `--crop`, `--params`, `--lint` | `./studio bloodshot film FILM --pick 540,960 --at f60 --json` |
| a link to `src/...` or `docs/...` | `./studio bloodshot source src/geometry/io/gltf3d.blood 1-80` |
| `./scripts/bloodshot render FILM` | `./studio clip FILM --draft`, then `./studio clip FILM` |

Files of this project (`assets/...`, `clips/...`, `.studio/...`) can be named as they are. Never run `setup`, `sync` or anything that installs.

## Which page to read

| The shot needs | Read |
|---|---|
| Your first film here | `first-film.md`, `iteration.md` |
| A product that looks photographed | `lighting.md`, `materials.md`, `camera.md`, `grade.md` |
| A shape modelled from scratch, or a customer's GLB file | `geometry.md` |
| Pouring, splashes, sauce, water | `liquid.md`, then `sim-limits.md` |
| Cloth, breaking, smoke, dust | `simulation.md`, then `sim-limits.md` |
| Moving type or diagrams | `type-effects.md`, `graphics.md` |
| Timing that feels right | `direction.md`, `sound.md` |
| Filmed footage, tracking | `footage.md` |
| Noise, flicker, slow frames | `rendering.md`, `qa.md` |

## Make it look expensive

1. Work in real units: 1.0 is one metre. A sweet is 0.03, not 3.
2. Light with a large soft key, a rim and a dark side. Let long soft reflections describe the shape. Avoid flat, even light.
3. Use `Camera3D.photograph` with a 50 to 85 mm lens and an open stop, focused on the front edge.
4. Bevel every hard edge. Break up perfect surfaces with roughness and tiny bumps (`Material3D.weather`).
5. Use `CanvasSpec { deep: true, .. }` with a `CinemaGrade`, so dark gradients stay smooth.
6. Something must happen: a pour, a crack, a turn, light crossing the surface. Start mid-action; the first frame is on screen at once.
7. Leave room in the picture for the scene's words. Never put text in the clip that the person may want to edit.

The app turns on Open Image Denoise, so 16 to 32 samples (`spp`) are enough. Add samples for glass and liquid, not for noise in general.

## Give the person controls

Wire the choices a person will ask about as `FilmParams` with `run_parametric_cli`, as `examples/celadon.blood` does: colours, gloss, light strength, camera distance, the moment of the main action. Then "darker caramel" is `./studio clip NAME --draft --set caramel_dark=0.7`, without rewriting the scene. Check with `./studio bloodshot params NAME`.

## The loop

1. `./studio bloodshot catalog "..."` before writing anything yourself. It has recipes for most things.
2. Write `clips/NAME.blood`. Match the project's width, height and `fps`, and the scene's length from `./studio status`.
3. `./studio clip-check NAME f0,f20,f45,f80`. Look at `.studio/clip-NAME/sheet.png`. Fix it until the stills are good. This is much faster than rendering.
4. `./studio clip NAME --draft` and put it in the scene's `media`, so the person sees it move.
5. `./studio clip NAME` for final quality. Look at the finished clip: `./studio bloodshot frames assets/NAME.mp4 --at 0,30,60 --out .studio/look.png --json`.
