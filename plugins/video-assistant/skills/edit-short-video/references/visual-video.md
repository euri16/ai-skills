# Visual video

A visual video is a short vertical piece with no camera take: full-frame scenes of motion graphics, plus screenshots, b-roll or generated images when the piece has them. The creator is heard in a voice-over or not present at all. It suits news, an announcement, a figure, a comparison, a set of steps or a product scene, and it usually runs 15 to 45 s: without a face, each extra second has to be earned by a new screen.

It comes in two variants, chosen with the script:

- **With voice-over.** The creator's voice tells the piece and sets the timing; the screen shows what the voice names and carries the subtitles.
- **Without voice.** What appears written on screen is the whole script, each screen lasts what it takes to read, and music and effects carry the sound.

This file holds what is specific to the format. Everything it does not mention is the same as in a talking-head piece and lives in the other references: brand tokens, canvas and zones, type scale, motion and sound numbers in `visual-system.md`; the project, the recipes, the render and the final encode in `hyperframes-recipes.md`; the review and the export preset in `quality-control.md`.

## Generate the project from JSON

Run `python3 scripts/build-visual.py scenes.json <project>` from the workspace with the script's full path. It rewrites the composition and copies assets. Paths in the spec start at the workspace root.

```json
{"music":"media/audio/music/bed.wav",
 "scenes":[{"text":"A cup of flour","image":"media/broll/cup.jpg","visual":0.6},
           {"text":"How much does it weigh?","transition":"side"}],
 "sounds":[{"scene":2,"file":"media/audio/sfx/hit.wav","duration":0.4}]}
```

The builder times reading at 30 fps. Override a scene with `seconds`. Use `emphasis` for a literal phrase in the headline. Image IDs follow `s1-lead`, `s2-lead`, etc. Sound cues use one-based scenes and optional `offset` and `volume`. Supply a leveled bed long enough for the piece. For narration, build the voice master first, set `"voice":true`, give each scene its zero-based `word` index, add `times` for the hook words and supply `captions` with `start`, `duration` and `text`. Review the kit (the fallback palette is fictional), framing and levels, then run `verify-scenes.py` and the usual HyperFrames checks.

Add optional `kicker`, `pill`, `support`, `note` and `payoff` strings. Mark caption emphasis with `*word*`. Choose a scene `kind` of `window` (image and label), `video` (silent video path in `video`), `icon` (mask path in `icon`), `lock`, `calendar` (month and day) or `count` (from and to). Set `act` in seconds from scene start. Supply footage long enough for the overlap.

Music repeats to length at -17 LUFS (-34 under narration). Override `lufs` or set `loop: true` for a longer fade. Sound cues at scene boundaries default to cut hits (`s-cut-*`). Set `cut` explicitly for early hits or unrelated effects.

## What changes from a talking-head piece

| Step | Talking head | Visual video with voice-over | Visual video without voice |
|---|---|---|---|
| Source | Camera recording in `source/recording/` | Voice recording in `source/recording/` and `script.md` | `script.md` |
| Analysis | A word-level transcript of every recorded clip (`words.json`) | A word-level transcript of the voice recording (`words.json`) | None |
| Cut master | `clip.mp4` and `cut.json` | `voice.wav` and `cut.json` (`build-cut.py single --voice-only`) | None |
| Timing comes from | The words of `cut.json` | The words of `cut.json` | The reading time of each screen |
| Screen layout | Around the creator, or split view | Full-frame scenes | Full-frame scenes |
| Subtitles | Below the face | In the standard position, no face to avoid | None |
| Space map | Before the proposal is presented, on frames of the recording | At the visual test, on frames of the composition | At the visual test, on frames of the composition |
| Sound | Voice, cut hits, featured sounds, optional music | Voice, a whoosh per scene change, featured sounds, optional music | Music (required), a whoosh per scene change, featured sounds |
| Speed | The speed rule of `SKILL.md` | The speed rule of `SKILL.md` | Built at its final pace, never sped up |

"What applies to each format" in `quality-control.md` lists every check and criterion per variant.

## Scenes

The layout is full-frame scenes: one scene on screen at a time over a backdrop that lasts the whole piece, so the frame is never empty and never jumps to black. Two scenes share the screen only while a transition runs.

- **One lead per scene.** Each scene has one lead visual and the text that goes with it; the rest is at rest or out. If a scene has two ideas, it is two scenes.
- **A visual in every scene, not only text.** The lead visual shows the thing the scene is about and acts once: a number climbing to its final value, a tag crossed out with one stroke, one line of a document getting highlighted, steps ticked off in turn, a bar filling up, a real screenshot zooming into its key sentence, a product image with a slow push-in, a muted b-roll clip in a card. After it acts it stays still. The closing scene is the one scene that may be text only.
- **The thing itself before a metaphor.** A scene about a price shows the price; a scene about a document shows the document. In a news piece the visuals are the news itself: the companies' logos in their own colors, the figures in cards or bars, the source; never a metaphor world that makes every fact be translated. Built screens, documents and data follow "Generated scenes" in `visual-system.md`: literally true, fictional demo data, recreated instead of pasted.
- **A fact shows where it comes from.** A claim that rests on a source (a news item, a release note, a study, a measurement, a product page) gets a scene where that source sits in a window styled with the brand, its key sentence marked, and its origin and date in a line the viewer can read on the phone, on screen long enough to read.
- **The piece evolves.** From scene to scene something carries over (the same object in a new state, the same window with another line marked, the figure that becomes the label of the next scene) so the piece reads as one thing and not as unrelated slides.
- **Every screen reveals in a chain, and nothing floats after it lands.** The big words focus in one by one, from blurred to sharp; then each block; then the lead visual, which acts once; and last the accent word lights up in the accent color. The movement passes from one element to the next, so a screen never looks still while it is read and never wobbles once it is.
- **Scene changes are camera or depth moves, never a fade**, chosen by what the change means, and each carries the entrance whoosh:
  - **From behind** (the default, when the piece goes deeper: from the news to its proof, from the fact to the opinion): the scene on screen flies toward the viewer and blurs away while the next one comes into focus from the back.
  - **To the side** (a sideways camera move between things at the same level: steps, the items of a list, a before and after): the camera moves to the next table, where the content is already set, and then its lead visual acts.
  - **One object becomes the next** (the lead visual of a scene grows into the lead visual of the next one): at most once per piece, at the key moment, and only when that object really turns into the next.
- **The hook assembles itself in view, starting on frame 0.** It builds faster than the other screens, a word every 40 ms and a block every 150 ms: the first block and the first word are already there on frame 0, the rest of the headline follows word by word, the lead visual enters and acts and the accent lands with a scale hit, all within about 2 s. No logo, title card or empty backdrop first. Frame 0 shows what the hook card of the script describes. The cover of the piece is designed apart.
- **The close.** The payoff as a headline and the call to action in one line below it, held for its reading time, then the hard cut. The defaults of "Opening and closing" in `visual-system.md` apply: no outro and no logo, unless the brand guide defines a closing screen. When it does (for example the last slide of the brand's carousels: the call to action, a mascot or illustrated character, the platform's actions, the logo), the close is that screen, rebuilt in the scene with the brand's own files: the character enters with a short scale and then stays still, never talks and appears nowhere else in the piece; the actions pop in one after the other and stay left of the button column (x 945); the logo is part of that screen, not a signature after it.

Text on a scene:

- With voice-over, the rule of the talking-head piece holds: the subtitles carry what is said, and a scene adds only what is not spoken (a figure, a date, a label), 6 words at most.
- Without voice, the text of the scenes is all the script there is. A screen reads as one headline of up to 8 words and at most one supporting line of up to 10; a short tag above the headline, a pill and the labels printed on the visual get a glance and are not counted. Sizes come from "Typography and scale" in `visual-system.md`.

## The base template

`assets/visual-video/` is a complete HyperFrames project that follows the contract of the recipes: the same root, `class="clip"` with `data-start`, `data-duration` and `data-track-index` on everything timed, one paused GSAP timeline, colors and fonts only through the tokens of `assets/brand.css`, and fonts loaded by the project's `assets/fonts/fonts.css`.

```
assets/visual-video/
  index.html            five example scenes: hook, source (arriving as an object), figure, steps (arriving from the side) and close
  hyperframes.json
  assets/brand.css      the brand tokens, filled with the values of the fictional example brand Crumb Theory
```

To start a piece, copy the folder to `social/<piece>/edit/project/`, replace the values of `assets/brand.css` with those of the workspace's `brand-guide/visual-identity.md`, copy `brand-guide/assets/fonts/fonts.css` (and the font files it points at) to `assets/fonts/`, and replace the example scenes with the scenes of the piece. The example text, figures and file names are invented; none of them stays in a real piece. The template carries no audio files: as copied, `verify-scenes.py` fails on it for lack of music, and passes once the bed of the piece is in place.

What the template's script reads from the markup, so the timing lives in one place:

| Attribute or class | On | Meaning |
|---|---|---|
| `class="scene clip"`, `data-start` | Each scene | When the scene starts. The first starts at 0; its own time runs to the start of the next one |
| `data-duration` | Each scene | Its own time plus the overlap of the next scene's transition (0.5 s from behind, 0.7 s to the side or as an object), during which both are on screen; the last scene ends with the composition |
| `data-track-index` | Each scene | 3 and 2, alternating, so two scenes that overlap never share a track |
| `data-visual-seconds` | Each scene | Seconds its lead visual needs to act (0 when the scene has none). Required: `verify-scenes.py` adds it to the scene's reading time |
| `data-transition` | A scene after the first | How it arrives: absent (from behind), `"side"` or `"object"` |
| `class="lead"` | The lead visual of a scene | The box an `"object"` transition lands on; without it, the element with `data-kind`. The previous scene's lead visual is where the morph starts, with its box and color |
| `data-word` | Each scene, with voice-over | Index, from 0 and counted across all segments of `cut.json`, of the first word of the scene's beat |
| `class="stage"` | The one child of a scene | The area a scene may fill: x 108 to 930 and y 210 to 1680, inside the safe zone and left of the button column. Its children are the scene's blocks and enter in order |
| `class="voiced"` | The root, with voice-over | Ends the stage at y 1240, above the subtitle |
| `class="read"` | A block | Text the viewer has to read; it counts toward the reading time. Blocks without it are glanced at |
| `class="words"` | A text block | Reveals word by word, and its `<em>` is the accent that lights up at the end of the chain. With `data-times="t t t"`, one composition time per word, each word appears at its time |
| `data-at` | A block, with voice-over | Composition time at which the block enters, when it waits for a word |
| `data-act`, `data-kind` | The lead visual | Seconds after the scene starts at which it acts, and what it does: `count` (with `data-from` and `data-to`; it counts for 1.2 s and lands with a small scale hit), `strike`, `mark`, `check`, `fill` (a `.meter` with `data-value` from 0 to 1; it fills in 1.4 s) or `zoom` (a `.shot`, below) |
| `class="push"` | An image | A slow linear push to 105 % for the whole scene: a photo, a product or a screenshot in a `.card-img` never sits still |

A real source, such as a news headline or a page, goes in a `.win` as a `.shot`: `<div class="win shot" data-kind="zoom" data-act="0.8" data-box="10 40 50 12"><div class="shot-in"><img src="assets/source.png"></div></div>`. The image is the page already cropped to the part that matters; `data-box` is the key sentence as x, y, width and height in percent of that image. At `data-act` a frame in the accent color marks the sentence and the rest of the page darkens; 0.3 s later the window zooms in until the sentence fills 90 % of its width (4 times at most) and reads at full size. Capture the page with headless Chrome at device scale 2 (`--headless=new --window-size=1200,1500 --force-device-scale-factor=2 --virtual-time-budget=8000 --screenshot=<png> <url>`), save it in the piece's `source/broll/`, and give the date of the source in a line of its own under the window.

The chain inside a scene: blocks enter one after the other, 0.28 s apart, and a `words` block reveals a word every 0.11 s; the hook goes faster (0.15 s and 0.04 s). A scene that arrives from behind starts its chain 0.2 s in, one that arrives as an object 0.1 s in, and one that arrives from the side has its content already set. These are the template's defaults; `brand-guide/motion.md` can set others. A lead visual the template does not have (another object, a chart, a calendar whose days run and brake on a date, a lock that closes) is drawn in the same flat style (brand palette, rounded shapes, soft shadow), given a `data-kind` of its own and its action added to the `act` function, with class names the template does not already use: the template styles and animates its own classes (`.w`, `.lead`, `.mark`, `.frame`, `.shot`, `.meter`, `.push` and the rest), so a reused name picks up their look and their motion.

Tracks, the same convention as the recipes with three differences: there is no camera, so track 1 holds the voice-over (`#voice`), and the scenes alternate between tracks 3 and 2.

| Track | Content |
|---|---|
| 0 | Backdrop (`#backdrop`), the whole piece |
| 1 | Voice-over (`#voice`), when there is one |
| 2 and 3 | Scenes, alternating |
| 4 | Subtitles, with voice-over |
| 5 to 9 | Graphics that live outside a scene |
| 10 and 11 | SFX |
| 12 | Music |

`check` reports warnings that come with building the piece as one file: `nested_structure_needs_subcomposition` (a scene is a timed element with children), `timeline_track_too_dense` and, with voice-over, `line_unread` on subtitles, which follow speech and not reading time. Its layout samples can fall inside a transition, where two scenes overlap and one is halfway off the canvas: an overlap, occlusion or overflow note at such an instant is the transition, and is checked on a `snapshot` of that instant. Its `outside_safe_zone` warnings that name only TikTok or YouTube Shorts come from their narrower side margins: the stage follows the Instagram zone of `visual-system.md`, and a piece made for those platforms narrows it. Anything else is reviewed.

## Without voice

1. **Scenes from the script.** One scene per row of the script's screen table, with its exact text and its lead visual.
2. **Timing by reading.** A scene's own time (from its start to the next scene's start) is at least: 0.45 s of entry (not the first scene), plus its reading time, plus the seconds its lead visual needs (`data-visual-seconds`), plus 0.8 s of hold on the closing scene. The reading time follows "Subtitles" in `visual-system.md`: 0.5 s plus 0.25 s per word of its read text, and never above 22 characters per second (configurable per language). A scene does not last over 1.5 s more than that: a screen that stays after it has been read drags. Every start and duration falls on a whole frame at 30 fps.
3. **Check it.** `python3 <skill-dir>/scripts/verify-scenes.py social/<piece>/edit/project` (with `--cps N` when the piece's language uses another figure) prints, per scene, its words, its characters, the time it needs and the time it has, and fails on a scene that is too short or drags, on a scene that does not stay on screen for the overlap of the next transition, on two consecutive scenes on the same track, on more than one `"object"` transition, on a missing `data-visual-seconds`, on subtitles, and when there is no music. Write the text first, run it, and set each `data-start` and `data-duration` from what it prints.
4. **Music is required.** It carries the piece, without lyrics, about 6 to 10 dB more present than it would sit under a voice. Build the bed into one file ("Music bed" in the recipes), level it with `<skill-dir>/scripts/loudness.sh assets/music/bed.wav --fix --target -16` and place it at `data-volume="1"` for the whole piece; the final encode brings the mix to the delivery level. If the piece will play in a loop or be forwarded on its own, end the bed with a 3 s fade (`afade=t=out`) instead of the hard cut.
5. **Sounds.** The entrance whoosh on every scene change, at the scene's `data-start`, and a featured sound on the instant a lead visual lands its action: at `data-start` plus `data-act` for a mark or a check, plus 0.3 s more when a strike completes, plus 1.2 s when a count stops; on the hook, a hit on the accent word. The budget of "Punch-ins, zooms and sounds" in `visual-system.md` holds: the scene whooshes play the part of the cut hits and stay outside the budget of featured sounds, which is unchanged.
6. **Speed.** The piece is built at its final pace: `final-encode.sh` runs without `--speed`.

## With voice-over

1. **Recording.** One audio file (or a video whose image is ignored) in `source/recording/`, read in one go from the script. When a sentence goes wrong the creator repeats it and keeps going; a second of silence before each repetition makes the cut easy to find. A takes flow that measures the face does not apply to a voice recording.
2. **Analysis.** A word-level transcript of the recording, `words.json` (the time of every word; `SKILL.md`, "Prerequisites", gives its format). The `analyze-video` skill writes it when it is installed.
3. **Cut.** Write the cut list as for a single take ("Cut" in `SKILL.md`): the best reading of each sentence, without long silences, filler or false starts, the first word at least 0.4 s in, and the last segment ending 0.5 s after the last word. Then:

   ```bash
   python3 <skill-dir>/scripts/build-cut.py single social/<piece> social/<piece>/edit/cuts.json \
     --voice-only --words social/<piece>/edit/analysis/<recording>/words.json
   uv run -q --python 3.11 --with numpy --with silero-vad --with onnxruntime python <skill-dir>/scripts/verify-cut.py social/<piece>/edit/project
   <skill-dir>/scripts/loudness.sh social/<piece>/edit/project/voice.wav --fix      # then rename voice-norm.wav to voice.wav
   ```

   `build-cut.py` writes `voice.wav` and `cut.json` (whose `master` is `voice.wav`) with the same rules as a camera cut: whole frames, an 8 ms fade in and a 12 ms fade out per segment, the time of every word on the master. `verify-cut.py` runs its click, pause and length checks; it has no image to check and says so. After leveling, run it again.
4. **Scenes on the words.** Each scene belongs to a beat of the script and declares in `data-word` the first word of that beat. The first scene starts at 0; every other scene starts 0.3 s before its word, so it has settled when the word is heard, and stays on screen up to the start of the scene after it plus that scene's transition overlap. The composition lasts as long as `voice.wav`. A lead visual acts on the word that names it (`data-act` = the word's time minus the scene's start), and a block that has to wait for a word carries `data-at`.
5. **The hook.** Its headline is the hook line as animated typography, each word appearing as it is spoken: `data-times` with the `t0` of each word. The hook has no subtitle, as in a talking-head piece.
6. **Subtitles.** From the second sentence on, built from the `words` of `cut.json` with the recipe "Subtitles" and the rules of "Subtitles" in `visual-system.md`, in the default position: there is no face to stay below, and the `voiced` class keeps the scenes above them. While a scene shows a key phrase as typography, that line has no subtitle.
7. **Music and sounds.** Music is optional and sits about 20 dB below the voice ("Sound" in `visual-system.md`). The whoosh of a scene change carries an `id` that starts with `s-cut-`, so `verify-sfx.py` holds it 10 dB under any word it overlaps; featured sounds stay 6 dB under.
8. **Check it.** `verify-scenes.py` on the project fails when a scene does not start on its word, when `data-word` is missing or out of order, when the composition and the voice differ in length, and when there are no subtitles or one falls outside the voice, besides the track, overlap and transition checks of "Without voice". Then `verify-sfx.py`, as in any piece with a voice.

The elements a voiced piece adds to the template, inside the root:

```html
<div id="root" class="voiced" data-composition-id="main" data-start="0" data-duration="24.4" data-width="1080" data-height="1920" data-fps="30">
  <audio id="voice" src="voice.wav" data-start="0" data-duration="24.4" data-track-index="1" data-volume="1"></audio>
  <div id="s2" class="scene clip" data-start="3.1" data-duration="5.9" data-track-index="2" data-visual-seconds="1" data-word="9">...</div>
  <div id="cap-1" class="cap clip" data-start="3.4" data-duration="1.1" data-track-index="4">straight from <span class="k">the bag</span></div>
  <audio id="s-cut-2" src="assets/sfx/whoosh.wav" data-start="3.1" data-duration="0.3" data-track-index="10" data-volume="0.5"></audio>
  <audio id="sfx-figure" src="assets/sfx/hit.wav" data-start="5.2" data-duration="0.4" data-track-index="11" data-volume="0.6"></audio>
  <audio id="music" src="assets/music/bed.wav" data-start="0" data-duration="24.4" data-track-index="12" data-volume="1"></audio>
</div>
```

A piece without voice has the same `<audio>` elements except `#voice`, no `voiced` class, no `data-word` and no subtitles, and its whooshes can take any `id`.

## Proposal, visual test and review

- **Proposal.** The cut section is the voice-over cut list, or the screen table when there is no voice; the layer map has one row per scene, with how it arrives ("Edit proposal" template). There is no framing to measure, so the space map is not part of the proposal.
- **Visual test.** After `check`, take one `snapshot` per scene at the instant it is complete (its start plus about a second, later if its lead visual acts later), and run the space map on those frames: each beat of `edit/space.json` gives `"image"` (the frame), `"face": false`, the subtitle box if the piece has subtitles, and one graphic per block of the scene with its box as seen in the frame and its smallest text. It fails on anything outside the safe zone, in the button column, under 36 px or touching the subtitle. Review the frames at full size, check that the brand fonts loaded, and look at one frame inside each transition.
- **Review render and final render.** As in any piece, with the checks "What applies to each format" lists for the variant. A visual video renders fast: about 12 s for 30 s of video.
