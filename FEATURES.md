# Inhouse features

Every feature of the app and how to use it. For installing and requirements, see [README.md](README.md).

Each build on GitHub updates this file. The parts between `auto` marks are written from the source. The rest is written by hand, and a release cannot be published while the app has a control that is not described here.

## This build

<!-- auto:build -->
**Version 0.10.0, build 52** (2027-01-02, commit `632a4df`), for macOS 26 or later on Apple silicon.

Changes since v0.10.0:

- No changes.
<!-- /auto -->

## Contents

1. [The window](#1-the-window)
2. [Your videos](#2-your-videos)
3. [Templates](#3-templates)
4. [Working with Claude Code](#4-working-with-claude-code)
5. [The picture](#5-the-picture)
6. [The timeline](#6-the-timeline)
7. [Scenes](#7-scenes)
8. [Elements](#8-elements)
9. [Objects and looks](#9-objects-and-looks)
10. [Brand](#10-brand)
11. [Sound and voice](#11-sound-and-voice)
12. [3D shots](#12-3d-shots)
13. [Layouts made for one video](#13-layouts-made-for-one-video)
14. [Export](#14-export)
15. [Jobs](#15-jobs)
16. [System](#16-system)
17. [Keyboard](#17-keyboard)
18. [Commands](#18-commands)
19. [Files of a video](#19-files-of-a-video)
20. [Safety and limits](#20-safety-and-limits)
21. [Not described yet](#21-not-described-yet)

## 1. The window

| Where | What |
|---|---|
| Top | **Videos** goes back to your videos. Then the video's name and whether it is **Saved**, the format, two arrows for undo and redo, the keyboard, **History**, **Claude**, **System** and **Export** |
| Left | Five tabs: **Brief**, **Scene**, **Element**, **Brand**, **Sound** |
| Middle | The picture, with the timeline under it |
| Right | Claude, in a terminal. It folds away and goes on working |
| Bottom | What just happened, and what is being worked on |

Your changes are saved by themselves, shortly after you make them. **Undo** and **Redo** cover changes by you and by Claude Code, also after you closed the video. Claude Code can do everything that you can do by hand, because both change the same file. Sliders have a **Reset** that appears once a value was changed.

- **The arrows say what they do.** Hold the pointer still over one to read what would be undone or redone, such as “Undo: Headline”. An arrow is grey when there is **Nothing to undo** or **Nothing to redo**. The other pictures without words, such as **Keyboard shortcuts**, say their name in the same way.
- **The next step is always on the screen.** In **Brief** and **Sound** a box says what comes next, with the button that does it.
- **A problem comes with its way out.** A message that names one has a button beside it that puts it right or goes to the spot, such as **See why**, **Show it**, **Record voice** or **Try again**.
- **The keyboard is enough.** Tab goes from one control to the next, and Space or Return presses it. VoiceOver reads the name of each, and whether a section is open or a choice is the one in use.
- **Light and dark.** The whole window follows the look you choose in [System](#16-system), the terminal too.

### Find a setting

**Scene**, **Element**, **Brand** and **Sound** have a box, **Find a setting**. Type a word, such as blur, font or speed, and press the one you mean. The app goes to its tab and shows that setting alone. Other words for the same thing work too, such as “rotate” for **Turn**. **Show everything** brings the rest back, and the cross, **Clear the search**, empties the box.

The settings are in sections. Press the name of one to open or close it. The app remembers which ones you opened. A section with nothing in it starts closed and says so beside its name.

### The history

**History** at the top, or Command Y, shows what the video was like before, so a mistake never means starting over and you need not ask Claude.

- **Every step is kept by itself:** when you open the video, before and after Claude works, before each recording, music, sound effect and export, and shortly after your own changes. Each version has a picture, the time, who made it (you, Claude or the app) and what changed.
- **Look first.** Click a version and the player shows that video, with its own voice, music and files. Play it, and move through it in the timeline. Nothing in your video changes while you look. **Back to now** or Escape returns to it.
- **Go back to this version** brings all of it back. **Words**, **Look**, **Voice** or **Music** bring back only that part. Choose **Only** and the name of the scene beside **Whole video** to do the same for one scene, and **Bring this scene back** for all of that scene.
- Going back is a step like any other: **Undo** takes it back, and the version from before is in the list too.
- **Keep the video as it is now** with a name, such as "Client liked it". **Give it a name** does that for an older version, and **Change its name** with an empty name takes it away again.
- Versions with a name, and those you exported, stay for ever. The others thin out: all of the last day stay, then one for each hour of the last week, then one for each day. **Show older versions** lists more than the last 60.
- Files that you delete stay as long as a version needs them. What the versions share with the video takes no room on a Mac disk. On other disks, such as most USB sticks, files of more than 20 MB are listed but not kept.

| Part | What it brings back |
|---|---|
| Words | What the voice says, the words on the screen and in objects |
| Look | Layouts, pictures, colours, fonts, places, sizes, movement, transitions and lengths |
| Voice | Who speaks and how, the lines and their recordings |
| Music | The music, the sound effects and the mix |

In the terminal: `./studio history`, `./studio keep "NAME"` and `./studio back 12 --scene hook --only look`.

## 2. Your videos

The start screen has two pages: **Your videos** and [**Templates**](#3-templates).

- **Every card says how far the video is:** “No scenes yet”, “Plan waits for you”, “Words to fill in”, how many lines there are to record, “Not exported yet”, “Changed since the export” or “Exported”.
- **Search your videos** looks through their names and folders. **Newest**, **By name** or **Waits for you** puts them in order, and the app remembers which.
- A click on the picture opens the video. **Rename** changes its name. The folder keeps the name it has, so nothing that points to it breaks.

**Where your videos are:** new videos go in `~/Movies/Inhouse` until you choose another place. Before 0.8.2 the app was called Video Studio. If you have a `~/Movies/Video Studio` folder, the app goes on using it.

- **Change folder** picks any folder on this Mac or on another disk for new videos. The videos you have stay where they are, and stay in the list. **Use the usual folder** goes back.
- **Open a video** opens one from anywhere, such as a client's folder or a disk. Choose the folder of the video, the one with `project.json` in it. From then on it is in the list too, with the name of the folder it is in.
- **Off list** takes such a video out of the list. Nothing is deleted.
- A video on a disk that is not connected is left out of the list until the disk is back. When the folder for new videos is not there, the app says so and uses the usual one meanwhile.
- macOS may ask whether Inhouse may use your Desktop, Documents, Downloads or another disk. Press Allow. You can change that later in System Settings, Privacy & Security, Files and Folders.

- **New video** asks what to start from:
  - **Blank** starts with no scenes. Say in **What is it about?** who it is for and what they should do. That becomes the brief, and the name of the video if you give none.
  - **Template** opens the page with [templates](#3-templates), and takes along what you wrote.
  - **Copy of a video** takes the scenes, files and voice of one you have. Pick it in the list. Finished videos stay with the original.
  - **Format**: 9:16 for Reels, TikTok and Shorts, 4:5 for Instagram and Facebook feed, 1:1 for square posts, 16:9 for YouTube and websites.
  - **Brand**, when you have saved one: the colours, fonts, logo and caption style to start with.
  - **Keep it in** shows where the video goes. **Choose folder** picks another place for this video alone.
  - **Create** makes it, **Cancel** closes the window.
- **Copy** on a card, and then **Make a copy**, makes a new video from that one.
- **Show in Finder** shows the video's folder.
- **Restore** appears when a video cannot be opened because its `project.json` is damaged. It brings back the last version that worked and keeps the damaged file as `project-damaged.json`.

## 3. Templates

A template is a finished design that asks for your facts. The app comes with the ones below, and you can keep your own. Press **Templates** on the start screen.

- **Look around:** every template plays its own moving picture. Press a goal, such as **Sell** or **Local business**, type in **Search templates**, or press the star to put one under **Favourites**. **All** shows everything and **Yours** the ones you made.
- **Make a video:** click a template. Give the **Name of the video**, choose the **Format** and, when you have saved one, the **Brand**. **As it is** keeps the template's own colours. Fill in **Your facts** and press **Make this video**. The video belongs to you from then on, and everything in it can be changed.
- **What you leave empty** keeps its [brackets]. Fill it in later, or ask Claude Code to. The app will not export a video that still has some.
- The pictures in a template are examples. Put your own in their place.

<!-- auto:templates -->
| Template | Goal | Good for | Scenes |
|---|---|---|---|
| Limited offer | Sell | A sale with an end date | 5 |
| Product launch | Sell | Build it up, then show it | 5 |
| Product showcase | Sell | One product from every side | 4 |
| Choose a plan | Sell | Your prices next to each other, and which to pick | 4 |
| Before and after | Build trust | Show the change, then how you did it | 5 |
| Customer review | Build trust | One happy customer, in their own words | 4 |
| Case study | Build trust | The problem, what you did, and the numbers | 5 |
| Why us | Build trust | Three good reasons, and proof | 6 |
| Myth or fact | Get followers | Three things people believe, and the truth | 5 |
| Three tips | Get followers | Quick, useful, easy to save | 5 |
| Common mistakes | Get followers | What people get wrong, and what to do instead | 5 |
| Question and answer | Get followers | A question people really ask, answered fast | 5 |
| Dish of the week | Local business | A plate, what is in it, where to eat it | 4 |
| Property tour | Local business | Walk through a home in twenty seconds | 6 |
| Event invite | Local business | What, when, where, and why to come | 4 |
| Opening day | Local business | We are open, and here is a reason to come | 4 |
| Monthly results | Agency | What happened this month, in numbers a client enjoys | 5 |
| Service explainer | Agency | What you do, for whom, and what it costs | 5 |
| We are hiring | Agency | A job ad people watch to the end | 5 |
| Announcement | Agency | One piece of news for clients, said clearly | 4 |
| Explainer | Explain | The problem, your answer, how it works | 5 |
| How to, in three steps | Explain | Show how something is done, one step at a time | 6 |
| App walkthrough | Explain | Show your app or website and what it does | 5 |
| What is it? | Explain | A hard word made easy in twenty seconds | 6 |
| The numbers | Explain | A few figures that tell a story | 4 |
| Offer loop | Loop | Plays round and round, for ads and shop screens | 2 |
| Product loop | Loop | One product turning in the light, without an end | 2 |
| Quote loop | Loop | A line worth reading twice | 1 |
| Name loop | Loop | Your name or logo in the light, for screens and endings | 1 |
| Word loop | Loop | Only words, large and in motion | 3 |
<!-- /auto -->

**Your own templates:**

- **From a video:** open it, and in **Brief** open **Keep as a template**. Give it a name, choose the goal it belongs to, or **Mine**, and tick the words that change from video to video. Press **Keep as a template**. The template then asks for those words.
- **From one of the app's:** pick it and press **Make it mine**. You get a copy that you can change.
- **Edit** opens your template like a video. Press **Videos** when you are done, and its moving picture is made again. Videos you made from it stay as they are.
- **Rename**, **Duplicate** and **Delete** do what they say. Delete moves it to the Trash.
- **Save as a file** writes one `.vstemplate` file with the design, pictures and fonts, for a colleague or another Mac. **Open a template file** adds such a file to yours.

Claude Code can do the same: ask it, for example, to "make this video again as a template for other shops", or use the `template` [commands](#18-commands).

## 4. Working with Claude Code

Claude Code runs in the terminal on the right, in your video's folder, with your own account. You can type to it at any time.

**The Claude panel.** Its top line says what Claude is doing: “Works” and its task, “Asks you something” when it waits for an answer, or “Ready”. Press the arrow there or Command J to fold it away and give the picture the room. Claude goes on working. **Claude** at the top of the window brings it back, and says **Claude works** or **Claude asks you** meanwhile.

**What comes next.** The box under the brief looks at the video and offers the next step:

| It says | When | Button |
|---|---|---|
| Say what the video is about, or Claude can start | There are no scenes | **Write it with Claude**, or **Add scene** to do it by hand |
| Claude is working | Claude does something | **Watch it** |
| Claude asks you something | Claude waits for an answer | **Answer** |
| The plan waits for you | The scenes are written and nothing is made yet | **Build it** |
| 1 line to record | Lines are new or changed | **Go to Sound** the first time, then **Record voice** |
| The voice is being recorded | It is | **Show it** |
| No music yet | The voice is done | **Go to Sound**, or **Export** |
| Ready to export | Voice and music are there | **Export**, or **Review the video** |
| This video is exported | Nothing changed since | **Review the video**, or **Export again** |
| Changed since the export | You changed something | **Export** |

- **Write the first draft:** in **Brief**, describe the video in a few plain sentences: who it is for, what they should do, what it must say. Add your pictures, videos, logo and sound with **Add files**. Then press **Write it with Claude**.
- **See the plan first:** with **Show me the plan first** on, Claude writes the scenes and stops. You see what each scene shows and says before anything is recorded or drawn, and say yes or what should be different.
- **Get a second opinion:** **Review the video** asks a second Claude that has not seen the work. It looks at every scene in movement and gives points for the opening, how well it reads, the pace, the variety, the look and how clear it is. It cannot hear, so judge the voice and the music yourself.
- **What Claude remembers**, in **Brand**, holds what you like in all your videos, such as "short headlines, no emoji". Claude adds to it when you correct something that holds for the next video too. Write one yourself and press **Add**, or press **Forget this** to take one out.
- **Claude checks its own work:** when it ends a turn in which the video changed, the app runs the check and sends it back while something is wrong or was never looked at.
- **Change one thing:** click it in the picture and press **Ask Claude**. Say what should change and press **Send to Claude**. Claude gets the exact scene, moment and element, and is told to leave the rest alone.
- **Change one scene:** with nothing picked, press **Ask Claude** under the picture.
- **Fix a problem:** when the picture, a 3D shot or a job fails, press **Ask Claude to fix it**.
- **Your files:** **Brief** shows a few of them and says how many there are. **Show files** opens a page with all of them, by **Pictures**, **Videos** and **Sounds**. Press a file to show it in Finder.

Files the app can take in: most pictures (also HEIC, WebP, AVIF and SVG), videos (MP4, MOV, M4V, WebM, MKV, AVI), sound (MP3, WAV, M4A, AAC, OGG, OPUS, FLAC, AIFF, CAF) and fonts (TTF, OTF). Videos the engine cannot step through frame by frame are converted once, and HDR becomes normal colour. Very large pictures are made smaller, still sharp enough for 4K. An SVG is kept as a drawing too, so it stays [sharp at any size](#9-objects-and-looks).

### Review what changed

When Claude Code, or any other program, changes a video that was already finished, **Review 1 change** (or **Review 5 changes**) appears at the top. Your own edits are not in the list, and the first version that Claude makes of a new video needs no review.

- The window shows each changed scene before and after, and in words what is different. What belongs to the whole video, such as the brand, comes first.
- **Keep** accepts one scene, **Put back** returns it to how it was. **Keep everything** and **Put everything back** do all at once.
- **Later** closes the window. The list waits, also when you close the app.
- Putting back is one undo step. When the words of a voice line go back, record the line again.
- Changes to `scenes.blood`, the layouts made for the video, are not in the list. Take those back with the [history](#the-history).

A mistake in the changed file, such as a number in quotes, is shown at the foot of the window. Claude Code is told at once too, so it can correct it.

## 5. The picture

- **Play** and **Pause** start and stop the preview, with sound.
- **Click** something to pick it. Click again to pick what is under it. Double-click words to change them right there.
- **Drag** to move it. It holds on to the middle, the edges and other elements. Hold Command to move freely, or Shift to keep to one direction.
- **Drag a corner** to change its size.
- **Pictures that fill the frame:** zoom in first, then drag to choose which part shows.
- A small card beside the picked element has its size, colours (also **Brand accent**, **Brand text colour** and **Brand background**), **Hide** or **Show**, **Reset**, **Ask Claude** and **Show code**.
- **Hold Shift and click** to pick several things. See [several at once](#several-at-once).
- **Show code** opens the file the element comes from and says which line.
- **Show hidden** brings back everything hidden in this scene. It appears only when something is hidden.
- **Add object** opens the list of things you can [put on the picture](#9-objects-and-looks).
- **9:16, 4:5, 1:1 and 16:9**, above the picture, show the same video in each format. See [One video in every format](#one-video-in-every-format).
- **Phone guides** shows what TikTok, Reels and Shorts cover with their own buttons. **Hide phone guides** takes them away.
- **100%** shows the picture at full size, and scrolling moves it. **Fit** goes back.

If your Mac cannot keep up while playing, the preview gets less sharp until you pause, and says so. During a heavy export the preview pauses to free memory.

### One video in every format

You make a video once. Press another format above the picture, and the layouts arrange themselves for it: words, pictures, voice and looks are the same.

- **What you move or size there stays in that format.** So you can move a title in 16:9 and leave it where it is in 9:16. A note in the left panel, such as “In 16:9”, says so.
- **Looks only here too** keeps colours, fonts and effects to this format as well. Without it they change in all of them.
- Words, voice, timing and order are always shared.
- **[Export](#14-export)** makes all formats in one go.

Ask Claude Code to look at the other formats: it can see them and correct what is cropped badly.

## 6. The timeline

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

**How a scene comes in:** Cut, Fade, Slide, Rise, Zoom, Wipe, Push, Push up, Whip, Fly through, Blur or Circle. **Takes** sets how long that lasts. **Use for all** gives every scene the same one.

## 7. Scenes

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
| Full-width words | Every line as wide as the frame, one on a block of colour | `words` |
| Running rows | Rows of words that run past each other | `rows` |
| Before and after | A line sweeps over the first picture and leaves the second | `before-after` |
| Product | One thing to sell, with its price on a sticker | `product` |
| Labels on a picture | Names that point at parts of the picture | `labels` |
| Phone | Your app or website on a phone | `phone` |
| Browser | Your website in a browser window | `browser` |
| Chart | Bars that grow to their numbers | `chart` |
| Big numbers | Numbers that count up | `numbers` |
| Steps | Numbered steps on a line that draws itself | `steps` |
| True or false | A stamp lands on what people believe | `verdict` |
| Prices | Prices next to each other | `plans` |
| Map | A street map, a pin and the address | `place` |
| One idea | A large drawn sign and what it means | `idea` |
<!-- /auto -->

- **Words on screen:** the texts of this layout. Many layouts also have points: **Add a point**, change their order, or take one out. A point with more than one part is written with `|` between them, such as `March | 60` in a chart. The name above the field says what the parts are.
- **Colours of this scene:** **On the background colour**, **On the accent colour** or **On the text colour**. The words change with it, so they stay readable.
- **Picture before** is the first picture of a before and after.
- **Picture or video:** **Choose a file** opens the page with your files, and a click on one puts it in the scene. **Another file** takes its place, and **Take out** removes it. Add new ones with **Add files**. **Edit in 3D** appears when the clip is a 3D shot.
- **Video**, for scenes with a video:
  - **Start at** skips the beginning of the file.
  - **Speed** goes from 0.25 to 4 times.
  - **Freeze frame** holds one picture, and **Stand still at** chooses which.
  - **Keep the video's own sound** makes it heard. Its volume is under **Sound**.
- **Timing:** **Length**, **How it comes in** and how long that **Takes**.
- **More:** **Dark edges**, **Film grain**, **Captions in this scene**, **Captions in the whole video** and **The video runs round for ever**, which lets the end run into the start without a seam, for a loop.

### Talking videos and your own voice

Film yourself, or anyone who talks, and cut the video by its words. The words are written down on your Mac by Apple's speech recogniser. Nothing is sent anywhere.

**Add a video of someone talking:** press **Add a recording** in the **Brief** tab. Each file becomes a scene that shows the video and plays its sound, and its words become the captions. A sound file becomes a scene with that voice. For a video that is in a scene already, press **Write it down** under **What is said**.

**Use your own voice for a line:** under **What the voice says**, press **Record yourself**.

1. The line is there in large letters to read from. Press **Start recording**. The first time, macOS asks whether Inhouse may use the microphone. If you said no before, **Open System Settings** brings you to the switch.
2. You get three seconds to take a breath. Then speak, and press **Stop**. The bars show how loud you are, and the window tells you when it is too loud or when nothing is heard.
3. **Hear it**, **Record again**, or **Use it**. The app takes out rumble and some of the hiss of the room, makes it as loud as the other voices, and leaves out the quiet at both ends.

**Use a recording** takes a sound or video file you have, as it is. **Take out** goes back to the made voice. The recording stays in the files of the video.

**Cut by words:** under **What is said** you see every word. The word being said has the accent colour, and a click on a word goes there.

- Mark words with the mouse and press **Delete** or **Cut these words**. Picture, sound and captions leave them out together, and the scene gets shorter. Click twice to mark a sentence, hold Shift to mark up to a word, and use the arrow keys to walk through the text. **Mark nothing** lets go.
- What is cut stays there, struck through. Mark it and press **Put back**, or **Put everything back**. The file itself is never changed.
- **Cut um and uh** takes out the sounds people make while they think. **Cut words said twice** keeps the last of what was started again, as in “and it, and it works”. Look them over: sometimes people mean it.
- Pauses longer than 0.6 seconds are in the text with their length, such as (1.4 s). Cut one and a short breath stays. **Shorten long pauses** does it for all.
- When a word was written down wrong, mark it, write it as it should be and press **Correct**. The captions use it everywhere in the video.
- **Closer after every second cut** makes the picture a little larger after every second cut, so a cut looks like a second camera. It is for videos.
- **Language spoken** is **The language of this Mac** until you choose another one of 30. Press **Listen again** after you changed it. There is no Bangla. The first time for a language, macOS fetches it from Apple, which takes a moment.

A scene that is split keeps its cuts. A recording can be as long as you like, but the finished video can be 15 minutes at most, so cut a long interview down by its words first. Videos that run slower or faster than normal play without their sound, and so without captions.

With several scenes picked, this tab changes all of them: **How they come in**, how long that takes, and **Captions in these scenes**.

### Versions

Try several openings, or several endings, of the same video. Under **Versions of this scene**:

- **Add a version** makes another scene that can take this one's place. Give it other words, another picture or another layout. The rest of the video stays the same. A scene can have up to twelve.
- **1**, **2** and so on show each version in the video.
- **Use this one in the video** makes the shown one the usual one.
- **[Export](#14-export)** makes a video with each version, so you can see which one people watch longest.

Captions are the spoken words, timed from the recording. Their look and their words are under [Captions](#captions).

## 8. Elements

Click something in the picture, or pick it from the list in the **Element** tab.

- **Hold for before** shows the element as it was designed while you hold it (**Showing before**). **Reset all** takes away all changes to this element.
- **Copy look** and **Paste look** give one element the look of another, also in another scene: colours, outlines, lettering, effects, font, opacity, shadow, glow, blur, corners, mix, and for pictures the corrections and green screen. Position, size, turn and words stay as they are. What the other element cannot have is left out.
- **Words** changes a text. For stars it says **How many, up to 5**.
- **Position:** **Left or right**, **Up or down**, **Size** and **Turn**.
- **Framing**, for a picture that fills the frame: **Zoom**, **Aim left or right** and **Aim up or down**.
- **Picture:** **Brightness**, **Contrast**, **Colour** and **Cool or warm**. **More** adds **Green or pink**, and **Less** hides it again.
- **Cut out without a green screen:** under **Show**, **Only the people** or **Only what stands in front** (a product, an animal, a plant) leaves the rest of a picture or video away. No green screen needed. **The whole picture** brings it back. Your Mac does this by itself, once for each file.
- **Words behind people:** for words and objects, **In the picture of the scene** is **In front of everything**, **Behind the people** or **Behind what stands in front**.
- **Keep faces in view** is on by default: when a picture is cut to another shape, the people in it stay in the frame, also when they walk.
- **Colour look:** **As filmed**, **Warm film**, **Cool**, **Faded**, **Strong colours**, **Teal and orange** or **Black and white**, and **How much of it**. Your own `.cube` files are in the list too, marked **From your files**. **None** leaves out the look of the whole video for this picture.
- **Green screen:** **Take out the colour** sets how much goes, **Screen colour** which colour, and **Soft edge** how soft the border is.
- **Ready looks, outlines, lettering, effects and how it arrives** work for every element, not only for objects. They are under [Objects and looks](#9-objects-and-looks).
- **Look:**
  - The colour of the **Words** or **Stars**, and the colour **Behind** them. Each can also be a gradient, a pattern or a picture: see [what to fill with](#what-to-fill-with).
  - **Font** for this text alone. **Same as the video** goes back.
  - **Opacity** and **Hide it**.
  - Under **More**: **Round corners**, **Blur** and **Mix with what is under it**.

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
- **Stop here for a moment** lets the element rest at a point. Without it, it flows through the point to the next one.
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
- For a [video of someone talking](#talking-videos-and-your-own-voice), the captions are what is heard in it.
- **Change a word without recording again:** pick the word, and write how it should look, such as `$29` for “twenty-nine dollars”. **Add the next word** takes in the word after it. **As it is said** goes back. It counts everywhere in the video.
- Position, size, font and colours work as for other elements.

**Choosing a colour:** use the square and the hue bar, type a code such as `#e4572e`, or take one of the brand's colours, white or black. A brand colour stays linked: when you change the brand, it changes too.

## 9. Objects and looks

### Put something on the picture

Press **Add object** under the picture, or open **Add to this scene** in the **Element** tab. Each object lies on top of the layout and can be dragged, sized and turned like everything else. A scene holds up to 28.

| Object | What you can set |
|---|---|
| **Text** | The words, **Letter size**, **Widest line**, **Kind of letters** (**Headline**, **Other text** or **Other text, bold**) and where the **Lines** start: **Lines start on the left**, **Lines in the middle** or **Lines end on the right** |
| **Shape** | A shape from the list below. **Width**, **Height**, **Round corners**, **Points** of a star or flower, **Sides** of the depth, **Hole in the middle**, and **Turns into** for a shape that changes into another, with **Turns at** and **Turning takes** |
| **Icon** | A drawn sign from the list below. **Line weight** makes them finer or bolder |
| **Line** and **Arrow** | **Line weight**, **Dashes**, **Soft bends**, **Ends** (**Arrow at the end**, **Arrows at both ends** or **Dots at both ends**), and the place of every point. **Add a point** and **Remove the last** change how many there are |
| **Picture** | A picture or video of yours. For an SVG, **Use the sharp drawing** keeps it sharp at any size and lets you give it a colour, an outline and the other looks. An SVG with things a drawing cannot hold, such as photos, stays a picture |
| **Confetti and more** | A shower of small pieces. **How many** and **Size of a piece** |

A picture or shape can be larger than the picture area and come in from outside, so a cup can rise into view or a colour can fill the whole frame.

<!-- auto:things -->
| Object | How many | Which, with their name in `project.json` |
|---|---|---|
| Shape | 27 | Box `box`, Circle `circle`, Pill `pill`, Triangle `triangle`, Diamond `diamond`, Pentagon `pentagon`, Hexagon `hexagon`, Octagon `octagon`, Star `star`, Burst `burst`, Sparkle `sparkle`, Flower `flower`, Blob `blob`, Heart `heart`, Drop `drop`, Arch `half`, Plus `plus`, Arrow `arrow`, Bolt `bolt`, Speech bubble `bubble`, Shield `shield`, Ticket `ticket`, Ribbon `ribbon`, Tag `tag`, Slanted box `slant`, Cloud `cloud`, Any number of sides `polygon` |
| Icon | 30 | Check mark `check`, Cross `cross`, Plus `plus`, Arrow `arrow`, Going up `up`, Clock `clock`, Map pin `pin`, Phone `phone`, Star `star`, Bolt `bolt`, Calendar `calendar`, Chat `chat`, Cart `cart`, Heart `heart`, Person `user`, House `home`, Chart `chart`, Search `search`, Play `play`, Lock `lock`, Tag `tag`, Gift `gift`, Globe `globe`, Cup `cup`, Mail `mail`, Photo `photo`, Light bulb `bulb`, Team `team`, Bell `bell`, Card `wallet` |
| Confetti and more | 7 | Confetti `confetti`, Confetti burst `burst`, Sparkles `sparkles`, Snow `snow`, Rain `rain`, Bubbles `bubbles`, Hearts `hearts` |
<!-- /auto -->

- **Duplicate** or Command D makes a copy, **Add to every scene** puts it in all scenes, **Delete** takes it out.
- **Layer:** **Send to the back**, **One layer down**, **One layer up** and **Bring to the front**. **Behind the scene's words** puts it under the words of the layout.
- **Shows from** and **Shows until** choose when it is there.
- **Line up** in **Position:** **Line up on the left**, **Line up in the middle**, **Line up on the right**, **Line up at the top**, **Line up at half height** and **Line up at the bottom**. One element lines up with the frame, several with each other. With three or more, **Even gaps from left to right** and **Even gaps from top to bottom** space them out.
- **Group** joins the picked objects, so they move, turn and arrive together. **Ungroup** lets them go.

### Ready looks

**Ready looks** dress words, shapes, icons and lines with one click: **All looks** opens the whole list and **Fewer** closes it.

<!-- auto:looks -->
Neon `neon`, Neon pink `neon-pink`, Chrome `chrome`, Gold `gold`, Sticker `sticker`, Comic `comic`, Retro `retro`, Sunset `sunset`, Candy `candy`, Paper cut `paper`, Long shadow `long-shadow`, Block `block`, Outline `outline`, Brand blend `brand-gradient`, Pop dots `pop-dots`, Glitch `glitch`, Hand-drawn `ink`, Speed `speed`.
<!-- /auto -->

- A look changes colours, outlines, shadows and effects. Words, size and place stay as they are.
- **As designed** takes the look off.
- **Keep this look** saves what you made, under the name you give it, for all your videos. The bin moves it to the Trash.

### What to fill with

**Filled with** is there for words, shapes, lines, outlines, the sides of a depth, shadows and glows.

| Fill | What you set |
|---|---|
| **One colour** | The colour, or one of the brand's |
| **Gradient**, from one colour to the next | Two or more colours and the **Direction**. **Add a colour**, **Take out the last** and **Swap round** |
| **Round gradient**, from the middle outwards | Two or more colours |
| **Four corners**, a colour in each corner, mixed between | **Top left**, **Top right**, **Bottom left** and **Bottom right** |
| **Stripes** | Two colours, **Stripe width** and **Direction** |
| **Dots** | The **Ground**, the dots and the **Dot size** |
| **Picture or video** | One of your files, **shown inside the letters** or **shown inside the shape** |
| **Empty** | Nothing inside. **Only its outline shows** |

### Outline, depth and shadow

- **Add an outline**, with its **Outline width** and colour. **Add another outline** puts one round the one before, up to six, as on a sticker. **Remove the last** takes one away.
- **Depth** pushes letters and shapes back into solid blocks. **Depth goes towards** sets the direction, **Sides** the colour. A large depth is a long shadow.
- **Shadow** has a **Shadow colour**, and moves with **Shadow left or right** and **Shadow up or down**. **Glow** has a **Glow colour**; without one it takes the colour of the element.
- For pictures this part is called **Shadow and light**.

### Lettering

**Space between letters**, **Space between lines**, **Width of the letters**, **Slant**, **Curve**, which bends the line into an arc or a circle, and **Capitals** (**As written**, **ALL CAPITALS** or **all small**).

**Marked words** is a second colour inside one text. Put stars round the words: `a *very* good day`.

### Effects

**Shine passing over**, **Glitch**, **Hand-drawn wobble**, **Light streaks** with **Streaks go towards**, and **Rough grain**. They show at once and need no build.

### Arrive, stay and leave

- **Arrives:** **Rise**, **Fall**, **From the left**, **From the right**, **Pop**, **From close up**, **Bounce**, **Spin in**, **Swing in**, **Out of a blur**, **Fly together**, **Fade**, **Typed** (**Letter by letter**), or **Drawn** for lines and icons: **the line draws itself**. **As designed** keeps what the layout does.
- **One after another** chooses **Words**, **Letters** or **All at once**. **Arrives at**, **Arriving takes** and **Wait between two** set the time. **When the voice says this word** lets it arrive at that word.
- **While it is there:** **Stands still**, **Floats**, **Pulses**, **Beats**, **Waves**, **Swings**, **Wiggles**, **Keeps turning** or **Blinks**, with **How strongly** and **One round takes**. **Beats** goes with the music when the video has some.
- **Leaves** has the same ways, and **Leaves at** the moment. **Stays to the end** is usual.

For a path of your own, use [Movement](#movement).

## 10. Brand

These settings are for the whole video.

- **Fonts:** one for **Headlines**, one for **Other text** and one for **Captions**. The ones that come with the app are [below](#fonts-in-the-app).
- **Add font** brings in your own `.ttf` or `.otf` file, and **Use in titles** applies it. In lists it is marked **Your font**. The app tells you when a font has no shape for a letter your video uses.
- **Colours:** **Background**, **Text** and **Accent**.
- **Behind scenes without a picture:** **Plain colour**, or a pattern in the brand's colours that moves slowly: **Rays**, **Dots**, **Grid**, **Rings**, **Blobs** or **Stripes**.
- **Colour look of all pictures:** one look for every picture and video, with **How much of it**. One picture can have another, in **Element**.
- **Logo:** pick a picture, **Add files**, or **Take out** the one that is there.
- **Saved brands:** give this video's brand a name and press **Save**. It keeps the colours, fonts, logo and caption style, with their files. In any other video press **Use** to put it on. **Undo** brings the old one back. With the same name the button says **Replace**. The bin moves a saved brand to the Trash. Videos that use it stay as they are.

### Fonts in the app

<!-- auto:fonts -->
Bricolage Grotesque, DM Sans, Hind Siliguri, Gloock, Anton, Archivo Black, Abril Fatface, Bangers, Caveat Brush, Instrument Serif, Monoton, Pacifico, Permanent Marker, Poppins, Righteous, Space Mono, Titan One.
<!-- /auto -->

Hind Siliguri has Bangla and Hindi letters. Loud ones such as Monoton, Bangers and Pacifico are for headlines, not for captions or long texts.

## 11. Sound and voice

Everything is mixed on your Mac. The **Sound** tab starts with the next step: **Go to the brief** when there are **No scenes yet**, **Write the words** when **No scene says anything yet**, and **Record voice** when there are lines to record. Then it shows the finished sound and how loud it is.

- **Tracks:** **Voice**, **Music**, **Video sound** and **Effects**. Each has a volume, a button to mute it (**M**) and one to hear only that track (**S**).
- **Music:**
  - **Play this file** picks the music, or **No music**.
  - **Composed for this video** is the music made here. See [Composing music](#composing-music).
  - **Add a sound file** brings in your own.
  - **Quieter while someone speaks** lowers the music under the voice.
  - **Start at**, **Fade in** and **Fade out**.
- **Voice volume in each scene:** how loud each line is, and which lines are not recorded yet.
- **Effects:** [make a sound](#making-a-sound-effect) or take a file of yours, and put it where the playhead is. Then set its volume, start and fades. **Take out this effect** removes it.
- **Loudness:** **Finished loudness** is -14 LUFS unless you change it, which suits TikTok, Reels and YouTube.

### Composing music

Your Mac composes instrumental music for the video, as long as the video is. It ends when the video ends, and for a [loop](#7-scenes) it runs round without a seam.

1. In **Music**, press a mood, such as **Warm** or **Luxury**. It fills in **What it sounds like**. Change the words as you like, or write your own: the style, the instruments, the feeling and the speed in BPM.
2. Press **Compose three takes**. On an M3 Pro three takes for a 30 second video take about 20 seconds.
3. Press **1**, **2** or **3** beside **Take** to hear the video with each. **Three more takes** makes others from the same words. The last twelve are kept, and **Undo** goes back to the one before.

**Change scenes on the beat** lets each scene change on a beat of the music, on the first of a bar where one is near. A scene never becomes shorter than its voice. **Undo** takes it back.

When there is a voice, the music leaves room for it. When the video becomes longer or shorter, the panel says that the music no longer fits. Compose again then.

The first time, the panel asks for the composer, a download of 5.2 GB that takes 3.3 GB on the disk. It is Stable Audio 3, powered by Stability AI. It is free for people and companies that earn less than 1 million US dollars a year, and companies register once at [stability.ai/community-license](https://stability.ai/community-license). What you make with it is yours. **Read the licence** opens the terms, and **Accept and download** starts.

### Making a sound effect

The same composer makes effects. In **Effects**, go to the moment where you want one, press a ready one such as **Whoosh** or **Impact**, or say what it is: “Coffee pours into a cup”. Choose the **Length in seconds** and press **Make it**. It is put at the playhead, and **Take** lets you hear three of them in the video.

<!-- auto:moods -->
- **Moods:** Warm `warm`, Upbeat `upbeat`, Energetic `energetic`, Luxury `luxury`, Cinematic `cinematic`, Business `corporate`, Tech `tech`, Playful `playful`, Lo-fi `lofi`, Calm `calm`, Trap `trap`, Festive `festive`.
- **Ready effects:** Whoosh `whoosh`, Pop `pop`, Click `click`, Bell `ding`, Sparkle `sparkle`, Impact `impact`, Riser `riser`, Cash register `register`, Camera `camera`, Typing `typing`, Applause `applause`, Rain `rain`.
<!-- /auto -->

### The voice

**Choosing a voice:** the **Voice** part of this tab is for the whole video.

- **How it speaks:** **Fast** is clear and even and takes a second or two. **Expressive** performs each line with feeling, in every language of the list. It is a separate 3.2 GB download, takes about ten seconds a line on an M3 Pro, and longer the first time a voice is used.
- **Tone** is there with **Expressive**: **Calm**, **Natural**, **Lively** or **Dramatic**.
- **Voice:** open the list and press **Hear this voice** beside a name to listen first. That works before anything is installed. The voices that can read your words come first, the others under “Cannot read this video's words”.
- **When the voice cannot read your language,** the tab says so and names one that can, with a button that takes it. **Use Expressive** keeps your voice and lets it speak in the other way, which reads more languages.
- **Speed of speech** is for **Fast** only.

| Language | Voices, with their name in `project.json` |
|---|---|
| English, American | Heart `af_heart`, Bella `af_bella`, Michael `am_michael`, Fenrir `am_fenrir` |
| English, British | Emma `bf_emma`, George `bm_george` |
| Hindi and Bangla | Alpha `hf_alpha`, Beta `hf_beta`, Omega `hm_omega`, Psi `hm_psi` |
| Spanish | Dora `ef_dora`, Alex `em_alex` |
| French, Italian, Portuguese | Siwis `ff_siwis`, Sara `if_sara`, Dora `pf_dora` |

**Recording the voice:** write what each scene says, then press **Record voice**. Only lines that changed are recorded again. Another voice, way of speaking or speed makes every line count as changed. **Undo** takes that back, and the recordings fit again.

**Hindi and Bangla:** write the lines in their own letters. With **Fast**, choose one of the four voices above. With **Expressive**, the English voices speak them too. Numbers, prices, phone numbers and English words in a line are read out in that language.

To use your own voice, [record yourself](#talking-videos-and-your-own-voice) in the scene.

## 12. 3D shots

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

## 13. Layouts made for one video

When the built-in layouts do not fit, Claude Code can write new ones for your video in `scenes.blood`. Ask for the look you want. The app builds them by itself when the file changes, and the preview keeps the last version that worked until then. This needs Bloodshot 3D and Apple's Command Line Tools.

Words in such a layout stay editable in the **Scene** tab, and its elements can be picked, moved and restyled like all others.

## 14. Export

Press **Export**. Finished videos go to the `exports` folder of your video, or to a folder you choose, and are never written over.

**Where does it go?** Press one, and everything is set for it:

| For | What you get | In the terminal |
|---|---|---|
| TikTok, Reels, Shorts | 9:16, 1080p, H.264, high quality | `--for tiktok`, `--for reels`, `--for shorts` |
| YouTube | 16:9, 1080p, H.264, best quality | `--for youtube` |
| Client file | The video's own format, 1080p, H.264, best quality | `--for client` |

YouTube takes a Short of up to 3 minutes. The app says so when yours is longer. **More settings** opens all the choices below, and **Fewer settings** closes them. When you change one, the export has your own settings and none of the five is marked.

| Setting | Choices |
|---|---|
| File name | Your own |
| Save in | **Choose folder** takes any folder on this Mac or on another disk. The app remembers it for this video. **Use its own** goes back to the video's `exports` folder |
| Formats | One or more of 9:16, 4:5, 1:1 and 16:9. Each becomes a video of its own |
| Versions | When a scene has [versions](#versions): which ones to make a video with |
| Size | 720p, 1080p, 1440p or 4K |
| Frames a second | 24, 30 or 60 |
| File type | H.264 plays everywhere. HEVC makes smaller files. ProRes 422 HQ is for more editing and makes very large files |
| Quality | Small file, High or Best. Not for ProRes |
| Motion blur | **None**, **Where it is fast** or **Everywhere**, which takes much longer. Not for ProRes |
| Show in Finder when done | On or off |

- The window shows how many videos it makes, about how big they are together and how much space is free. The files are named after the format and the version, such as `Summer sale 16x9 Hook 2.mp4`.
- **If an export is interrupted,** because the app or the Mac stopped, **Continue export** appears at the bottom of the window. It goes on where it was: finished videos stay, and of a half finished one only the missing parts are made. **Forget it** clears it away.
- What is in the way of a good export is listed in red, each with a button: **Record voice** for lines that are missing or out of date (**Recording voice** while it runs), and **Show it** for a file that is gone, template text that is left or a 3D shot that is only a draft.
- **Worth a look before you export** lists what a viewer would have trouble with: words that are hard to read, run off the picture, lie over each other or under the buttons of phone apps, and more than 2.5 seconds without sound. **Show** takes you there. You can export all the same.
- When the chosen folder is not there, because its disk is not connected, the app says so before it starts. If the disk goes away during the export, the video is saved in its own `exports` folder.
- The button says **Exporting** while it works.
- The app plays every finished file to the end and checks it before you get it. A file that fails is not saved.

## 15. Jobs

Long work runs in the background while you go on editing. The bottom of the window shows how far it is and how long it may still take.

- **Details** shows the running job, and **Last job** the one before. **Close** closes that window.
- **Stop** ends a job and cleans up after it.
- **Try again** starts a failed job again.
- **Open** and **Show in Finder** show what a job made.

Work that needs a lot of memory takes turns. A waiting job says what it waits for.

## 16. System

**System** lists what the app needs, what each part is for, how much space it takes and whether it works. What needs you comes first, under “Needs you”, and then what is ready and the extras. When there is more than fits, the line above the list says so.

<!-- auto:parts -->
| Part | What it is for | Space |
|---|---|---|
| Claude Code | Writes and changes your video. It runs in the terminal with your own Claude account. |  |
| Picture and video engine | Draws every frame, mixes the sound and writes the finished file. It comes inside the app. |  |
| Voice | Speaks your lines on this Mac. Nothing you write is sent to a voice service. | 1.5 GB |
| Expressive voice | Performs each line with feeling, in every language of the voices. Only needed when you choose the Expressive delivery. | 3.2 GB |
| Music and effects | Composes music and makes sound effects on this Mac. Powered by Stability AI. Stable Audio 3 is free for people and companies that earn less than 1 million US dollars a year. Companies register once at stability.ai/community-license. What you make with it is yours. | 5.3 GB |
| Apple Command Line Tools | Bloodshot needs them to build 3D shots and your own scene layouts. Free, from Apple, and shared with other apps. |  |
| Bloodshot 3D | Builds 3D shots such as products, glass and liquid, and scene layouts made for one video. | 1.3 GB |
| 3D shaders | Bloodshot prepares these for this Mac's graphics chip. Without them the first 3D shot takes minutes longer. | 8 MB |
| Free space | Videos, voices and exports are saved on this Mac. |  |
| Older versions of your videos | What the videos were like before, for going back to. They thin out by themselves as they get older. |  |
<!-- /auto -->

- **Install**, **Repair** and **Update** put a part right.
- **Inhouse** with its version says whether there is a newer one. With **Get updates by itself** on, the app looks once a day, while nothing else works, and downloads a new version. It sends nothing about you or your videos. **Look now** looks at once, and **What is new** opens the page with the changes.
- A new version that is downloaded shows **Restart to update** here, and with its number at the top of your videos and at the foot of the window. Press it when it suits you: the app saves your video, closes, and opens again as the new version. It uses only downloads that carry our signature. If the new version does not open, the one you had comes back by itself.
- **Update ready** beside Bloodshot 3D means that a new version of the app needs a newer one. Press **Update** before you make a 3D shot or a layout of your own. It takes a few minutes.
- **Appearance** makes the app light or dark. **Same as this Mac** follows macOS, also when it changes during the day. Your videos look the same in both.
- **Remove** frees the space of the Expressive voice or the composer, and **Keep** changes your mind. Music and effects you made stay. Beside **Older versions of your videos** it clears away what the [history](#the-history) kept, except versions with a name, exported ones and the newest of each video.
- **Sign in** starts Claude Code in the terminal so you can sign in. **How to install** opens its guide.
- **Check again** looks at everything once more (**Checking** while it does).
- **Show folder** opens the folder with the installed parts. Deleting it removes them all.
- **Done** closes the window.

## 17. Keyboard

Press `?`, or the keyboard at the top, to see this list in the app.

<!-- auto:keys -->
| Keys | What they do |
|---|---|
| Space | Play or pause |
| Command Z | Undo. With Shift, redo |
| Command S | Keep the video as it is now in the history. Saving happens by itself |
| Command Y | Open or close the history |
| Command E | Export |
| Command J | Show or hide Claude Code. It goes on working while it is hidden |
| Command B | Split the scene at the playhead |
| Command D | Duplicate the picked object, scene or effect |
| Delete | Delete the picked object, scene or effect. What the layout drew is hidden |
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

## 18. Commands

Claude Code uses these in the terminal, and so can you. Run them in the video's folder.

<!-- auto:commands -->
```text
./studio status                     the video, its scenes, and what is ready on this Mac
./studio check [--quick] [--formats LIST] [--versions LIST]
                                    problems to fix before an export; --quick reads only project.json
./studio voice [SCENE ...] [--again]  record voice lines that changed
./studio voice SCENE --take N       use an earlier take of an Expressive line
./studio talk FILE ...              add a video in which someone talks, or a voice recording, and write down what is said
./studio own-voice SCENE FILE [--clean]   a recording as the scene's voice; --remove goes back to the made one
./studio words SCENE [--listen] [--lang de-DE]   what is said in the scene's recording, each word with its number
./studio words SCENE [--cut 12-18,25] [--keep 12] [--fillers] [--repeats] [--pauses] [--all]
                                    cut words out or put them back, cut um and uh, words said twice, shorten pauses
./studio music MOOD | \"WORDS\" [--takes N]   compose music as long as the video, three takes by default
./studio music --take N             use another take
./studio beats [--cut]              the beat of the music; --cut lets the scenes change on it
./studio pictures [FILE ...]        which pictures and videos look best, and how many faces they show
./studio sound NAME | \"WORDS\" [--seconds N] [--takes N] [--scene SCENE --at SECONDS]
                                    make a sound effect, and put it in a scene
./studio stills [SECONDS ...] [--format 16:9] [--with SCENE]
                                    pictures side by side in .studio/sheet.jpg
./studio layouts                    build the scene layouts in scenes.blood
./studio import FILE ...            copy files into assets/
./studio brand [save|use|remove NAME]  brands kept for every video
./studio object add SCENE text|shape|icon|line|picture|pieces FIELD=VALUE ...
./studio object [list SCENE] [set SCENE ID FIELD=VALUE ...] [remove SCENE ID] [order SCENE ID front|back|up|down]
./studio set SCENE KEY FIELD=VALUE ... [--format 16:9]
                                    the place and look of any element; an empty value takes it out
./studio look [list] [use|save NAME SCENE KEY] [remove NAME]  ready looks, such as neon or chrome
./studio template [list] [show ID]  templates, and the facts each asks for
./studio template use ID [\"Fact=words\" ...] [--replace]   put a template in this video
./studio template new ID NAME [\"Fact=words\" ...]           make another video from it
./studio template save NAME [--ask \"words=Fact\" ...]       keep this video as a template
./studio template [rename|copy|remove|export|import|preview] ...
./studio history [--all]            the kept versions of the video: when, by whom, and what changed
./studio keep \"NAME\"               keep the video as it is now under a name
./studio back N [--scene S] [--only words|look|voice|music]
                                    go back to version N, or bring back a part of it
./studio plan                       show the scenes as a plan that waits for a yes
./studio taste [add TEXT|remove N]  what the person likes, kept for all videos
./studio clip NAME                  build a 3D shot from clips/NAME.blood
./studio clip-check NAME FRAMES     look at frames of a 3D shot
./studio catalog [WORDS]            find things for 3D shots
./studio bloodshot ARGS             run Bloodshot itself
./studio update                     get the newest version of the app
./studio export [--for tiktok|reels|shorts|youtube|client]   ready settings for where the video goes
                [--size 720|1080|1440|4k] [--fps 24|30|60] [--codec h264|hevc|prores]
                [--quality small|high|best] [--name NAME] [--blur | --no-blur]
                [--to FOLDER]           save there and not in the chosen folder
                [--formats 9:16,16:9]   a video in each format, or all
                [--versions hook,hook-2]  a video with each of these scenes, or all
./studio export --continue          go on with an export that was stopped; --forget gives it up
status, check, voice, words, brand, history and export take --json: one JSON object as the answer, with an error's code, scene and fix.
What project.json may hold is in .studio/project.schema.json.
```
<!-- /auto -->

`check` ends with code 1 when there is something to fix. Lines that begin with "Advice" are worth a look and do not count as a fault.

With `--json` the answer is one JSON object, and everything meant for people goes to the error output:

```json
{"ok":false,"problems":1,"issues":[{"code":"off_picture","level":"problem","scene":"hook","key":"text.title","path":"scenes/hook","at":1.9,"message":"hook: Title runs off the picture.","fix":"Make it shorter or smaller."}]}
{"ok":false,"error":{"code":"no_such_scene","scene":"intro","message":"There is no scene called intro. Scenes: hook, offer.","fix":""}}
```

## 19. Files of a video

Every video is a folder in `~/Movies/Inhouse` (`~/Movies/Video Studio` if you had the app before 0.8.2), or wherever you put it. You can copy, move and back it up like any other folder.

| File or folder | What it is |
|---|---|
| `project.json` | The whole video: scenes, words, timing, colours, sound and your changes |
| `scenes.blood` | Layouts made for this video |
| `assets/` | Your pictures, videos, sound and fonts |
| `voice/` | The recorded lines |
| `music/`, `sounds/` | Music and effects made here, with all their takes |
| `clips/` | The scripts of 3D shots |
| `exports/` | Finished videos, unless you chose another folder |
| `brief.md`, `AGENTS.md`, `CLAUDE.md`, `studio` | What Claude Code reads and uses |
| `.studio/history/` | The [older versions](#the-history) of the video |
| `.studio/`, the rest | Working files. The app makes them again when they are gone |

You and Claude Code can change `project.json` at the same time. When both change the same thing, yours is kept.

## 20. Safety and limits

- **Your files stay on your Mac.** Voice, music, effects, pictures and exports are made there. Claude Code sends what it reads to Anthropic, under your own account.
- **Memory:** a job that needs more than 4 GB is stopped with a message, and the app closes itself if it ever grows far beyond its normal size. Saved changes are safe.
- **Disk:** the app refuses downloads and exports that do not fit.
- **Only Claude Code** works with the app for now.

## 21. Not described yet

Controls that are in the app's source but not in this file:

<!-- auto:missing -->
Nothing. Every control in the app is described above.
<!-- /auto -->
