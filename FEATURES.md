# Video Studio features

Every feature of the app and how to use it. For installing and requirements, see [README.md](README.md).

Each build on GitHub updates this file. The parts between `auto` marks are written from the source. The rest is written by hand, and a release cannot be published while the app has a control that is not described here.

## This build

<!-- auto:build -->
**Version 0.5.0, build 21** (2027-01-01, commit `0a12d4e`), for macOS 26 or later on Apple silicon.

Changes since v0.5.0:

- Put Open Anyway first in the install steps, and explain Operation not permitted (0a12d4e)
<!-- /auto -->

## Contents

1. [The window](#1-the-window)
2. [Your videos](#2-your-videos)
3. [Working with Claude Code](#3-working-with-claude-code)
4. [The picture](#4-the-picture)
5. [The timeline](#5-the-timeline)
6. [Scenes](#6-scenes)
7. [Elements](#7-elements)
8. [Brand](#8-brand)
9. [Sound and voice](#9-sound-and-voice)
10. [3D shots](#10-3d-shots)
11. [Layouts made for one video](#11-layouts-made-for-one-video)
12. [Export](#12-export)
13. [Jobs](#13-jobs)
14. [System](#14-system)
15. [Keyboard](#15-keyboard)
16. [Commands](#16-commands)
17. [Files of a video](#17-files-of-a-video)
18. [Safety and limits](#18-safety-and-limits)
19. [Not described yet](#19-not-described-yet)

## 1. The window

| Where | What |
|---|---|
| Top | **Videos** goes back to your videos. Then the video's name, **Undo**, **Redo**, **Shortcuts**, **System** and **Export** |
| Left | Five tabs: **Brief**, **Scene**, **Element**, **Brand**, **Sound** |
| Middle | The picture, with the timeline under it |
| Right | The terminal, where Claude Code works |
| Bottom | What just happened, and what is being worked on |

Your changes are saved by themselves, shortly after you make them. **Undo** and **Redo** cover changes by you and by Claude Code. Sliders have a **Reset** that appears once a value was changed.

## 2. Your videos

The start screen shows your videos, the last changed first.

**Where your videos are:** new videos go in `~/Movies/Video Studio` until you choose another place.

- **Change folder** picks any folder on this Mac or on another disk for new videos. The videos you have stay where they are, and stay in the list. **Use the usual folder** goes back.
- **Open a video** opens one from anywhere, such as a client's folder or a disk. Choose the folder of the video, the one with `project.json` in it. From then on it is in the list too, with the name of the folder it is in.
- **Off list** takes such a video out of the list. Nothing is deleted.
- A video on a disk that is not connected is left out of the list until the disk is back. When the folder for new videos is not there, the app says so and uses the usual one meanwhile.
- macOS may ask whether Video Studio may use your Desktop, Documents, Downloads or another disk. Press Allow. You can change that later in System Settings, Privacy & Security, Files and Folders.

- **New video**: give it a **Name**, pick a **Format**, and choose what to start from. **Create** makes it, **Cancel** closes the window.
  - Formats: 9:16 for Reels, TikTok and Shorts, 4:5 for Instagram and Facebook feed, 1:1 for square posts, 16:9 for YouTube and websites.
  - **Brand**, when you have saved one: the colours, fonts, logo and caption style to start with.
  - **Start from**: **Blank** (“Start with no scenes”), one of the templates below, or a copy of one of your videos.
  - **Keep it in** shows where the video goes. **Choose folder** picks another place for this video alone.
- **Open** opens a video. **Copy** and then **Make a copy** makes a new one with the same scenes, files and voice. Finished videos stay with the original.
- **Show in Finder** shows the video's folder.
- **Restore** appears when a video cannot be opened because its `project.json` is damaged. It brings back the last version that worked and keeps the damaged file as `project-damaged.json`.

<!-- auto:templates -->
| Template | Good for | Scenes |
|---|---|---|
| Offer | A price or sale, what is included, how to get it | 4 |
| Tips | A short list people save and share | 6 |
| Customer story | A real review, in the customer's words | 4 |
| New product | Introduce something and show why it matters | 4 |
| How it works | Explain a service or a process in steps | 4 |
<!-- /auto -->

Template text is in [brackets]. Replace all of it, because the app will not export a video that still has some.

**Videos from the old app:** a message offers **Move this video to the new app**, or **Not now**. The old files are copied to an `old-app` folder first. Layouts that were written in code are written again by Claude Code. If that was not finished, press **Ask Claude Code again**. **Move this video** over the picture opens the same message.

## 3. Working with Claude Code

Claude Code runs in the terminal on the right, in your video's folder, with your own account. You can type to it at any time.

- **Write the first draft:** in **Brief**, describe the video in a few plain sentences: who it is for, what they should do, what it must say. Add your pictures, videos, logo and sound with **Add files**. Then press **Write it with Claude**.
- **Change one thing:** click it in the picture and press **Ask Claude**. Say what should change and press **Send to Claude**. Claude gets the exact scene, moment and element, and is told to leave the rest alone.
- **Change one scene:** with nothing picked, press **Ask Claude** under the picture.
- **Fix a problem:** when the picture, a 3D shot or a job fails, press **Ask Claude to fix it**.
- **Files in this video** lists what you added. Click a file to show it in Finder.

Files the app can take in: most pictures (also HEIC, WebP, AVIF and SVG), videos (MP4, MOV, M4V, WebM, MKV, AVI), sound (MP3, WAV, M4A, AAC, OGG, OPUS, FLAC, AIFF, CAF) and fonts (TTF, OTF). Videos the engine cannot step through frame by frame are converted once, and HDR becomes normal colour. Very large pictures are made smaller, still sharp enough for 4K.

### Review what changed

When Claude Code, or any other program, changes a video that was already finished, **Review 1 change** (or **Review 5 changes**) appears at the top. Your own edits are not in the list, and the first version that Claude makes of a new video needs no review.

- The window shows each changed scene before and after, and in words what is different. What belongs to the whole video, such as the brand, comes first.
- **Keep** accepts one scene, **Put back** returns it to how it was. **Keep everything** and **Put everything back** do all at once.
- **Later** closes the window. The list waits, also when you close the app.
- Putting back is one undo step. When the words of a voice line go back, record the line again.
- Changes to `scenes.blood`, the layouts made for the video, are not in the list. Ask Claude to take those back.

A mistake in the changed file, such as a number in quotes, is shown at the foot of the window. Claude Code is told at once too, so it can correct it.

## 4. The picture

- **Play** and **Pause** start and stop the preview, with sound.
- **Click** something to pick it. Click again to pick what is under it. Double-click words to change them right there.
- **Drag** to move it. It holds on to the middle, the edges and other elements. Hold Command to move freely, or Shift to keep to one direction.
- **Drag a corner** to change its size.
- **Pictures that fill the frame:** zoom in first, then drag to choose which part shows.
- A small card beside the picked element has its size, colours, **Hide** or **Show**, **Reset**, **Ask Claude** and **Show code**.
- **Hold Shift and click** to pick several things. See [several at once](#several-at-once).
- **Show code** opens the file the element comes from and says which line.
- **Show hidden** brings back everything hidden in this scene. It appears only when something is hidden.
- **Phone guides** shows what TikTok, Reels and Shorts cover with their own buttons. **Hide phone guides** takes them away.
- **100%** shows the picture at full size, and scrolling moves it. **Fit** goes back.

If your Mac cannot keep up while playing, the preview gets less sharp until you pause, and says so. During a heavy export the preview pauses to free memory.

## 5. The timeline

Rows: scenes, voice, music, effects, and the sound of videos.

| To do this | Do that |
|---|---|
| Go to a moment | Click or drag the ruler |
| Pick a scene | Click it |
| Pick more scenes | Hold Command and click each one, or hold Shift and click the last one. Command A picks all |
| Change the order | Drag a scene. Scenes that are picked together move together |
| Change how long a scene is | Drag its right edge. It never gets shorter than its voice line |
| Choose where a scene's video begins | Drag the left edge of the scene |
| Move an effect | Drag it. It belongs to the scene it starts in |
| Trim an effect | Drag its ends |
| Choose where the music file begins | Drag the music |
| Fade the music in or out | Drag the round handles on the music |
| Change how a scene comes in | Click the mark between two scenes |
| Zoom | **Zoom in**, **Zoom out** and **Fit**, or hold Command and scroll |

- **Add scene** offers the built-in layouts, and those made for this video.
- **Split at the playhead** makes two scenes out of one. A voice line is cut between two words, so both halves still speak.
- **Duplicate** and **Delete** work on the picked scenes or effect.
- **Small dots** on a picked scene are the points of the picked element's [movement](#movement).
- Things snap to each other while you drag. Hold Command to stop that.

**How a scene comes in:** Cut, Fade, Slide, Rise, Zoom or Wipe. **Takes** sets how long that lasts. **Use for all** gives every scene the same one.

## 6. Scenes

Pick a scene in the timeline and open the **Scene** tab.

- **What the voice says:** the spoken line. Leave it empty for a scene without a voice. Under it you see whether it is recorded.
  - **Record** records this line alone. **Hear it** plays it by itself.
  - **Another take** records it once more, each time a little different. It is there with the **Expressive** voice, because **Fast** says a line the same way every time. Under **Take** you choose which one the video uses. A click also plays it. The last eight are kept.
- **Layout:** how the scene is built up. A layout written for this video is marked **Made for this video**.

<!-- auto:layouts -->
| Layout | What it shows | Name in `project.json` |
|---|---|---|
| Title | Big words, with or without a picture | `title` |
| Full picture | A picture or video with words on it | `media` |
| List | Points that appear as they are said | `list` |
| Quote | What a customer said, with stars | `quote` |
| Offer | A price that counts up | `offer` |
| Closing | What to do next, with a button | `cta` |
<!-- /auto -->

- **Words on screen:** the texts of this layout. Lists and offers also have points: **Add a point**, change their order, or take one out.
- **Picture or video:** pick one of your files, **Add files**, or **Take out** the one that is there. **Edit in 3D** appears when the clip is a 3D shot.
- **Video**, for scenes with a video:
  - **Start at** skips the beginning of the file.
  - **Speed** goes from 0.25 to 4 times.
  - **Freeze frame** holds one picture, and **Stand still at** chooses which.
  - **Keep the video's own sound** makes it heard. Its volume is under **Sound**.
- **Timing:** **Length**, **How it comes in** and how long that **Takes**.
- **More:** **Dark edges**, **Film grain**, **Captions in this scene** and **Captions in the whole video**.

With several scenes picked, this tab changes all of them: **How they come in**, how long that takes, and **Captions in these scenes**.

Captions are the spoken words, timed from the recording. Their look and their words are under [Captions](#captions).

## 7. Elements

Click something in the picture, or pick it from the list in the **Element** tab.

- **Hold for before** shows the element as it was designed while you hold it (**Showing before**). **Reset all** takes away all changes to this element.
- **Copy look** and **Paste look** give one element the look of another, also in another scene: colours, font, opacity, shadow, glow, blur, corners, mix, and for pictures the corrections and green screen. Position, size, turn and words stay as they are. What the other element cannot have is left out.
- **Words** changes a text. For stars it says **How many, up to 5**.
- **Position:** **Left or right**, **Up or down**, **Size** and **Turn**.
- **Framing**, for a picture that fills the frame: **Zoom**, **Aim left or right** and **Aim up or down**.
- **Picture:** **Brightness**, **Contrast**, **Colour** and **Cool or warm**. **More** adds **Green or pink**, and **Less** hides it again.
- **Green screen:** **Take out the colour** sets how much goes, **Screen colour** which colour, and **Soft edge** how soft the border is.
- **Look:**
  - The colour of the **Words** or **Stars**, and the colour **Behind** them.
  - **Font** for this text alone. **Same as the video** goes back.
  - **Opacity** and **Hide it**.
  - Under **More**: **Round corners**, **Shadow**, **Glow**, **Blur** and **Mix with what is under it**.

| Mix | Effect |
|---|---|
| Normal | Covers what is under it |
| Multiply | Darkens what is under it |
| Screen | Lightens what is under it |
| Overlay | Stronger light and dark |
| Soft light | A gentle overlay |
| Add | Like light on light |

### Several at once

Hold Shift and click things in the picture, or press **Pick it in every scene** to pick, for example, the title of each scene.

- What you change in the **Element** tab then changes for all of them: size, colours, font, opacity, movement and the rest. Only what fits an element is changed.
- Drag one and they all move. Drag a corner and they all change size. Arrows and Delete work on all of them too.
- **Ask Claude** tells Claude Code about every one of them.
- **Only this one** or Escape lets go of the others. Each change is one undo step.

### Movement

**Movement** lets an element move, grow, turn or fade while its scene plays.

- **Ready-made:** Slow zoom in, Slow zoom out, Drift left, Drift right, Fade in, Fade out, and under **More moves** In from the left, In from the right, Drop in, Out to the right, Pulse here and Turn once. You can put several together, such as one to come in and one to leave.
- **Your own:** go to a moment and press **Add a point**. Set **Left or right**, **Up or down**, **Size**, **Turn** and **Opacity** for that moment. Go to another moment and add the next point. The element moves from one to the other.
- **Time** moves a point, **Even speed up to here** takes away the soft start and stop, and **Take out this point** removes it.
- **Stand still** takes the movement away.
- A picture that fills the frame never shows its edges, so zoom in a little when you want it to drift.

### Captions

Click the captions in the picture, or pick them in the **Element** tab. This is for the whole video.

| Style | Looks like |
|---|---|
| Box | White words on a dark box |
| Plain | White words with a shadow |
| Bold | Large, in the title font |
| One word | One large word at a time |
| Brand | On a box in the accent colour |

- **Spoken word** is the colour of the word that is being said. **Capital letters** writes everything in capitals.
- **Change a word without recording again:** pick the word, and write how it should look, such as `$29` for “twenty-nine dollars”. **Add the next word** takes in the word after it. **As it is said** goes back. It counts everywhere in the video.
- Position, size, font and colours work as for other elements.

**Choosing a colour:** use the square and the hue bar, type a code such as `#e4572e`, or take one of the brand's colours, white or black.

## 8. Brand

These settings are for the whole video.

- **Fonts:** one for **Headlines**, one for **Other text** and one for **Captions**. Four come with the app: Bricolage Grotesque, DM Sans, Gloock and Hind Siliguri, which has Bangla and Hindi letters.
- **Add font** brings in your own `.ttf` or `.otf` file, and **Use in titles** applies it. In lists it is marked **Your font**. The app tells you when a font has no shape for a letter your video uses.
- **Colours:** **Background**, **Text** and **Accent**.
- **Logo:** pick a picture, **Add files**, or **Take out** the one that is there.
- **Saved brands:** give this video's brand a name and press **Save**. It keeps the colours, fonts, logo and caption style, with their files. In any other video press **Use** to put it on. **Undo** brings the old one back. With the same name the button says **Replace**. The bin moves a saved brand to the Trash. Videos that use it stay as they are.

## 9. Sound and voice

Everything is mixed on your Mac. The **Sound** tab shows the finished sound and how loud it is.

- **Tracks:** **Voice**, **Music**, **Video sound** and **Effects**. Each has a volume, a button to mute it (**M**) and one to hear only that track (**S**).
- **Music:**
  - **Play this file** picks the music, or **No music**.
  - **Compose upbeat** and **Compose calm** make new music as long as your video.
  - **Add a sound file** brings in your own.
  - **Quieter while someone speaks** lowers the music under the voice.
  - **Start at**, **Fade in** and **Fade out**.
- **Voice volume in each scene:** how loud each line is, and which lines are not recorded yet.
- **Effects:** choose a sound to put where the playhead is, then set its volume, start and fades. **Take out this effect** removes it.
- **Loudness:** **Finished loudness** is -14 LUFS unless you change it, which suits TikTok, Reels and YouTube.

**Choosing a voice:** the **Voice** part of this tab is for the whole video.

- **How it speaks:** **Fast** is clear and even and takes a second or two. **Expressive** performs English lines with feeling. It is a separate 3.6 GB download, and takes about 4 seconds for each second of speech on an M3 Pro, longer the first time a voice is used.
- **Voice:** open the list and press **Hear this voice** beside a name to listen first. That works before anything is installed.
- **Speed of speech** is for **Fast** only.

| Language | Voices, with their name in `project.json` |
|---|---|
| English, American | Heart `af_heart`, Bella `af_bella`, Michael `am_michael`, Fenrir `am_fenrir` |
| English, British | Emma `bf_emma`, George `bm_george` |
| Hindi | Alpha `hf_alpha`, Omega `hm_omega` |
| Spanish | Dora `ef_dora`, Alex `em_alex` |
| French, Italian, Portuguese | Siwis `ff_siwis`, Sara `if_sara`, Dora `pf_dora` |

**Recording the voice:** write what each scene says, then press **Record voice**. Only lines that changed are recorded again. Another voice, way of speaking or speed makes every line count as changed. **Undo** takes that back, and the recordings fit again.

There is no Bangla voice. For Bangla, or to use your own voice, add a recording and ask Claude Code to use it for the scene.

## 10. 3D shots

3D shots are for products, glass, liquid, cloth and other things a flat layout cannot do. They need Bloodshot 3D, which **System** installs.

**To make one,** ask Claude Code, for example: "Make a slow 3D shot of our bottle on dark glass for the second scene."

**To change one,** pick its scene and press **Edit in 3D**:

- **Look around:** drag to turn the camera, scroll to zoom, hold Shift and drag to move sideways. **Moment** chooses which part of the shot you see.
- **Pick** an object, a light or the camera in the picture or in the list. Hold Shift to pick several.
- **Camera:** **Round the scene**, **Higher or lower**, **Distance**, **Lens zoom**, **Focus, near to far**, **Background blur** and **Exposure**.
- **Objects:**
  - Material: **Plastic**, **Glossy candy**, **Glass**, **Metal**, **Gold**, **Rubber** or **Matte clay**.
  - Colour: a ready one, or your own with **Hue**, **Strength of colour** and **Light or dark**.
  - **Roughness**, **Clear coat** and **Glow**.
  - **Size** and **Turn**.
  - Move it with **Left**, **Right**, **Up**, **Down**, **Closer** and **Further**, or drag it.
- **Lights:** **Turn on** or **Turn off**, **Brightness**, colour, **Angle, round the scene**, **Higher or lower** and **Size, larger is softer**. The small plan shows the lights from above, and you can drag them.
- **Compare** shows before and after side by side, and **Hide before** ends that. **Put it back** or **Put these back** undoes the changes to what is picked. **Reset all** undoes everything.
- **Quick draft** makes a small, rough clip in which you can judge the movement.
- **Use in the video** makes the clip in full quality. Press it before you export, because a draft stays a draft in the finished video.
- **Done** closes the editor. **Try again** opens a shot that failed.

The first time a shot opens it has to be built, which takes about a minute. A full-quality clip takes minutes: about 5 for 4.5 seconds on an M3 Pro, by estimate.

## 11. Layouts made for one video

When the built-in layouts do not fit, Claude Code can write new ones for your video in `scenes.blood`. Ask for the look you want. The app builds them by itself when the file changes, and the preview keeps the last version that worked until then. This needs Bloodshot 3D and Apple's Command Line Tools.

Words in such a layout stay editable in the **Scene** tab, and its elements can be picked, moved and restyled like all others.

## 12. Export

Press **Export**. Finished videos go to the `exports` folder of your video, or to a folder you choose, and are never written over.

| Setting | Choices |
|---|---|
| File name | Your own |
| Save in | **Choose folder** takes any folder on this Mac or on another disk. The app remembers it for this video. **Use its own** goes back to the video's `exports` folder |
| Size | 720p, 1080p, 1440p or 4K |
| Frames a second | 24, 30 or 60 |
| Format | H.264 plays everywhere. HEVC makes smaller files. ProRes 422 HQ is for more editing and makes very large files |
| Quality | Small file, High or Best. Not for ProRes |
| Motion blur, takes longer | On or off. Not for ProRes |
| Show in Finder when done | On or off |

- The window shows about how big the file will be and how much space is free.
- **Record voice first** appears when lines are missing or out of date (**Recording voice** while it runs).
- **Worth a look before you export** lists what a viewer would have trouble with: words that are hard to read, run off the picture, lie over each other or under the buttons of phone apps, and more than 2.5 seconds without sound. **Show** takes you there. You can export all the same.
- When the chosen folder is not there, because its disk is not connected, the app says so before it starts. If the disk goes away during the export, the video is saved in its own `exports` folder.
- The button says **Exporting** while it works.
- The app plays every finished file to the end and checks it before you get it. A file that fails is not saved.

## 13. Jobs

Long work runs in the background while you go on editing. The bottom of the window shows how far it is and how long it may still take.

- **Details** shows the running job, and **Last job** the one before. **Close** closes that window.
- **Stop** ends a job and cleans up after it.
- **Try again** starts a failed job again.
- **Open** and **Show in Finder** show what a job made.

Work that needs a lot of memory takes turns. A waiting job says what it waits for.

## 14. System

**System** lists what the app needs, what each part is for, how much space it takes and whether it works.

<!-- auto:parts -->
| Part | What it is for | Space |
|---|---|---|
| Claude Code | Writes and changes your video. It runs in the terminal with your own Claude account. |  |
| Picture and video engine | Draws every frame, mixes the sound and writes the finished file. It comes inside the app. |  |
| Voice | Speaks your lines and composes music on this Mac. Nothing you write is sent to a voice service. | 1.5 GB |
| Expressive voice | Performs English lines with more emotion. Only needed when you choose the Expressive delivery. | 3.6 GB |
| Apple Command Line Tools | Bloodshot needs them to build 3D shots and your own scene layouts. Free, from Apple, and shared with other apps. |  |
| Bloodshot 3D | Builds 3D shots such as products, glass and liquid, and scene layouts made for one video. | 1.3 GB |
| 3D shaders | Bloodshot prepares these for this Mac's graphics chip. Without them the first 3D shot takes minutes longer. | 8 MB |
| Free space | Videos, voices and exports are saved on this Mac. |  |
<!-- /auto -->

- **Install**, **Repair** and **Update** put a part right.
- **Update ready** beside Bloodshot 3D means that a new version of the app needs a newer one. Press **Update** before you make a 3D shot or a layout of your own. It takes a few minutes.
- **Appearance** makes the app light or dark. **Same as this Mac** follows macOS, also when it changes during the day. Your videos look the same in both.
- **Remove** frees the space of the Expressive voice, and **Keep** changes your mind.
- **Sign in** starts Claude Code in the terminal so you can sign in. **How to install** opens its guide.
- **Check again** looks at everything once more (**Checking** while it does).
- **Show folder** opens the folder with the installed parts. Deleting it removes them all.
- **Done** closes the window.

## 15. Keyboard

Press `?`, or **Shortcuts** at the top, to see this list in the app.

<!-- auto:keys -->
| Keys | What they do |
|---|---|
| Space | Play or pause |
| Command Z | Undo. With Shift, redo |
| Command E | Export |
| Command B | Split the scene at the playhead |
| Command D | Duplicate the picked scene or effect |
| Delete | Delete a scene or effect. A picked element is hidden |
| Left, Right | One frame back or forward. With Shift, ten frames |
| Up, Down | The scene before or after |
| Home, End | The start or end of the video |
| Option Command C | Copy the look of the picked element |
| Option Command V | Paste that look on the picked element |
| Arrows, element picked | Move it a little. With Shift, ten times as far |
| Return, text picked | Change its words |
| Command A | Pick every scene |
| Shift click | In the picture: pick one more. In the timeline: all scenes up to there |
| Command click, a scene | Pick one more scene, or let go of it |
| Command, dragging | Move freely, without snapping |
| Arrows, 3D editor | Turn the camera, or move what is picked |
| Escape | Let go of what is picked, or close the window on top |
| ? or Command / | Show this list |
<!-- /auto -->

The keys go to the terminal after you click in it. Click the picture or the timeline to use them for the video again.

## 16. Commands

Claude Code uses these in the terminal, and so can you. Run them in the video's folder.

<!-- auto:commands -->
```text
./studio status                     the video, its scenes, and what is ready on this Mac
./studio check [--quick]            problems to fix before an export; --quick reads only project.json
./studio voice [SCENE ...] [--again]  record voice lines that changed
./studio voice SCENE --take N       use an earlier take of an Expressive line
./studio music upbeat|calm          compose music as long as the video
./studio stills [SECONDS ...]       pictures side by side in .studio/sheet.jpg
./studio layouts                    build the scene layouts in scenes.blood
./studio import FILE ...            copy files into assets/
./studio brand [save|use|remove NAME]  brands kept for every video
./studio clip NAME                  build a 3D shot from clips/NAME.blood
./studio clip-check NAME FRAMES     look at frames of a 3D shot
./studio catalog [WORDS]            find things for 3D shots
./studio bloodshot ARGS             run Bloodshot itself
./studio export [--size 720|1080|1440|4k] [--fps 24|30|60] [--codec h264|hevc|prores]
                [--quality small|high|best] [--name NAME] [--blur]
                [--to FOLDER]           save there and not in the chosen folder
status, check, voice, brand and export take --json: one JSON object as the answer, with an error's code, scene and fix.
What project.json may hold is in .studio/project.schema.json.
```
<!-- /auto -->

`check` ends with code 1 when there is something to fix. Lines that begin with "Advice" are worth a look and do not count as a fault.

With `--json` the answer is one JSON object, and everything meant for people goes to the error output:

```json
{"ok":false,"problems":1,"issues":[{"code":"off_picture","level":"problem","scene":"hook","key":"text.title","path":"scenes/hook","at":1.9,"message":"hook: Title runs off the picture.","fix":"Make it shorter or smaller."}]}
{"ok":false,"error":{"code":"no_such_scene","scene":"intro","message":"There is no scene called intro. Scenes: hook, offer.","fix":""}}
```

## 17. Files of a video

Every video is a folder in `~/Movies/Video Studio`, or wherever you put it. You can copy, move and back it up like any other folder.

| File or folder | What it is |
|---|---|
| `project.json` | The whole video: scenes, words, timing, colours, sound and your changes |
| `scenes.blood` | Layouts made for this video |
| `assets/` | Your pictures, videos, sound and fonts |
| `voice/` | The recorded lines |
| `clips/` | The scripts of 3D shots |
| `exports/` | Finished videos, unless you chose another folder |
| `brief.md`, `AGENTS.md`, `CLAUDE.md`, `studio` | What Claude Code reads and uses |
| `.studio/` | Working files. The app makes them again when they are gone |

You and Claude Code can change `project.json` at the same time. When both change the same thing, yours is kept.

## 18. Safety and limits

- **Your files stay on your Mac.** Voice, music, pictures and exports are made there. Claude Code sends what it reads to Anthropic, under your own account.
- **Memory:** a job that needs more than 4 GB is stopped with a message, and the app closes itself if it ever grows far beyond its normal size. Saved changes are safe.
- **Disk:** the app refuses downloads and exports that do not fit.
- **Only Claude Code** works with the app for now.

## 19. Not described yet

Controls that are in the app's source but not in this file:

<!-- auto:missing -->
Nothing. Every control in the app is described above.
<!-- /auto -->
