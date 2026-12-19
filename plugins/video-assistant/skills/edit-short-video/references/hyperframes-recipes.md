# HyperFrames recipes for the edit

Resolve `commands.hyperframes` at the workspace root before changing directories. A configured launcher (including an installed plugin CLI) replaces the npx default unless `HYPERFRAMES_CLI` is set.

The HyperFrames CLI runs from the project folder as `$HF <command>`, with `HF="${HYPERFRAMES_CLI:-npx --yes hyperframes@<version>}"`: by default the version these recipes were verified with, recorded in `assets/hyperframes-verified.txt` (0.10.10). To run another CLI (a global install, a plugin that updates itself), set `HYPERFRAMES_CLI` and run `<skill-dir>/scripts/verify-hyperframes.sh` before the first composition of a session (`SKILL.md`, "Dependencies"). Verified on macOS with Apple Silicon and on Linux, with ffmpeg builds without libass, drawtext or zscale. Local render of a talking-head piece: about 4 s of processing per second of video at 30 fps. `<skill-dir>` in a command stands for the path of this skill's folder; replace it with the real path. Piece paths (`social/<piece>/...`) are relative to the workspace root (layout in the plugin's `CONVENTIONS.md`); the `$HF` commands and the paths that start with `assets/`, `renders/` or `clip.mp4` run from the project folder, `social/<piece>/edit/project/`.

If the HyperFrames skills are installed (its `hyperframes` skill), read its contract before the first composition of the session; its work loop and its desktop app steps do not apply, since the proposal, approval and render flow of this skill replaces them. Summary of the contract these recipes use: root `<div data-composition-id="main" data-start data-duration data-width data-height data-fps>`; every element visible over time carries `class="clip"`, `data-start`, `data-duration` and `data-track-index`, and a stable `id`; a `<video>` carries `data-has-audio`, and `<video>` and `<audio>` carry `data-volume`; a single paused GSAP timeline in `window.__timelines["main"]`; HyperFrames finds it and plays it deterministically.

## 1. Project

```
social/<piece>/edit/project/
  hyperframes.json      {"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"},"media":{"autoProxy":true}}
  index.html            the main composition
  clip.mp4, cut.json    the cut master and its times (see 2); voice.wav instead of clip.mp4 in a visual video with
                        voice-over, and neither in one without voice
  assets/brand.css      the brand tokens (see below)
  assets/fonts/         fonts.css, the stylesheet that loads the brand's display and text fonts, and the font files it
                        points at when it loads them from local files
  assets/logo.png       only if the piece uses the brand background with the faint logo behind: the logo from
                        brand-guide/assets/logo/ reduced to about 3 times its on-screen size with `sips -Z` (or its SVG)
  assets/icons/         only the SVGs from brand-guide/assets/icons/ the piece uses
  assets/textures/      the brand texture from brand-guide/assets/textures/, if the brand has one and the piece uses a brand background
  assets/broll/         prepared b-roll
  assets/sfx/, assets/music/   the approved sounds and music bed
  renders/
```

`assets/brand.css` holds the tokens of `visual-system.md` ("Brand tokens") with the values of the workspace's `brand-guide/visual-identity.md`; every recipe below reads them through `var(...)`. The values shown belong to Crumb Theory, the fictional example brand of the video-assistant plugin (its palette: Rye, Crust, Flour, Berry, Sage):

```css
:root{
  --bg:#2A211B;          /* dark background (Rye) */
  --bg-rgb:42,33,27;
  --ink:#2A211B;         /* deep ink: window bars, depth layers (Rye) */
  --on-accent:#F7F1E6;   /* text on the accent (Flour) */
  --mid:#7A8F5C;         /* mid tone (Sage) */
  --accent:#C23B5A;      /* accent (Berry) */
  --accent-rgb:194,59,90;
  --light:#F7F1E6;       /* light neutral (Flour) */
  --text:#F7F1E6;        /* subtitles and headlines on dark (Flour) */
  --font-display:"Fraunces";
  --font-text:"Work Sans";
  /* optional, only for pieces that show windows with code or data */
  --code-bg:#6B4A33;     /* window background (Crust) */
  --font-mono:ui-monospace,"SF Mono",Menlo,monospace;   /* the brand's monospace; Crumb Theory uses the system stack */
}
```

`fonts.css` is a copy of `brand-guide/assets/fonts/fonts.css`, which loads the families named in `--font-display` and `--font-text`. It works in either of two ways:

- **Web fonts.** The file loads the families with `@import` from a font service, as the Crumb Theory example does with Google Fonts. Copy it as it is; every render then needs network access.
- **Local files.** The file has one `@font-face` per font and the font files sit next to it. Copy the file and the fonts it points at (renamed without spaces) and keep only the faces the piece uses. Example with a static display font and a variable text font:

```css
@font-face{font-family:"Fraunces";font-weight:700;src:url("Fraunces-Bold.woff2") format("woff2")}
@font-face{font-family:"Work Sans";font-weight:100 900;src:url("WorkSansVariable.woff2") format("woff2-variations"),url("WorkSansVariable.woff2") format("woff2")}
```

Either way, check in the first `snapshot` that the brand fonts loaded: a missing font is replaced by a wider one and the text overflows its box. A monospace given as a system stack renders with whatever monospace the render machine has; check it in the same snapshot.

Fonts and logos are not bundled with this skill; they come from the workspace.

## 2. Preparing the clips

`<skill-dir>/scripts/probe-media.sh <file>` prints codec, size, fps, color space and whether it is HDR. Every video that enters the composition is prepared the same way: 30 fps, Rec. 709, clean H.264 at CRF 10 with a keyframe every 15 frames. The recording goes through `build-cut.py` ("Cut master" below), which applies those settings and the framing given in `--vf`; a clip that enters whole, without cuts, is prepared with the same settings:

```bash
# optional crop (crop=width:height:x:y) before the scale, to reframe
ffmpeg -y -ss <start> -t <dur> -i source/recording/<file>.mov \
  -vf "scale=1296:2304:flags=lanczos,fps=30" \
  -c:v libx264 -crf 10 -g 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k <output>.mp4
```

HyperFrames accepts the original 60 fps HEVC without converting, but preparing the clip at 30 fps and H.264 speeds up the render and fixes the color; a 25 fps source is converted the same way (ffmpeg duplicates frames). If `probe-media.sh` flags HDR, render with `--sdr`. A clip that is cut, cropped or scaled with ffmpeg before it enters the composition (phone b-roll in HLG) is converted to SDR first: a plain re-encode keeps the HLG picture under a Rec. 709 tag and it looks washed out. With an ffmpeg that has `zscale`, tone-map in the same command (`zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`); on macOS without it, `avconvert --preset Preset1920x1080 --source <clip>.MOV --output <clip>-h264.mov --replace` tone-maps it to Rec. 709 H.264 at 1080x1920 and 30 fps, about 10 Mbps (its HEVC presets keep the HLG; verified on 2026-11-22), and the clip is prepared from that file.

B-roll from recaps or long clips, at CRF 10 and at the size it is shown at its largest (1080x1920 at full screen; canvas size times its largest scale if it is zoomed, never above the source):

```bash
# n: final duration in frames = round(output * 30); d: source seconds; f = output/d
ffmpeg -y -ss <start> -t <d - 0.1> -i recap.mp4 \
  -vf "scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,setpts=<f>*PTS,fps=30,tpad=stop_mode=clone:stop_duration=0.4,setpts=N/30/TB" \
  -an -r 30 -frames:v <n> -c:v libx264 -crf 10 -g 15 -pix_fmt yuv420p assets/broll/<name>.mp4
```

Photos and images (b-roll photos, straightened or cleaned objects, screenshots) enter the composition as lossless WebP (`cwebp -lossless -z 9 -metadata none`, checking that the pixels match the original) or PNG, at the resolution of the original; the size on screen is set in the composition. A photo that is shown larger than its pixels allow is replaced by a better source (a dedicated photo or a sharper frame), never upscaled.

- `-ss` and `-t` go before `-i`: with `-t` after it, ffmpeg cuts the output to the source duration and the slowed-down clip stays frozen for the rest of its time on screen.
- The final duration is set with `-frames:v`, not with `-t` (which loses frames); `setpts=N/30/TB` regularizes the timestamps and `tpad` ensures there are enough frames.
- Subtract 0.1 s from the source range of an already edited recap: its last frame usually belongs to the next shot.
- If the clip is stretched more than 130 %, replace `fps=30` with `minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1` (interpolated slow motion) and check frame by frame that there are no artifacts.
- Check all prepared clips with `<skill-dir>/scripts/check-clips.sh assets/broll`: it lists those that have a shot cut inside, and fails if the folder has no clips or one cannot be read.

Punch-ins: do not crop the clip; they are done in the composition with `scale` on `#cam` (origin 50 % 40 %) so sizes can alternate. For that scale not to enlarge pixels, the master has the canvas size times the largest scale used on `#cam`, taken from the original and never above it, and the `<video>` shows it at 1080x1920 with `object-fit: cover`:

| Original | `--vf` of the master | Largest scale on `#cam` |
|---|---|---|
| 4K vertical (2160x3840) | `scale=1296:2304:flags=lanczos` | 1.2 (a larger master allows more, up to 2.0 with `scale=2160:3840`) |
| 1080x1920 | `scale=1080:1920:flags=lanczos` | 1.15: there are no spare pixels, so this is the one enlargement accepted |

Check it once per piece: the crop of the face in a punch-in frame from `snapshot` looks as sharp as the same crop at 100 %.

### Clearer voice in a b-roll

A voice recorded from the audience (someone thanking on stage without a microphone, a sentence in a hug) arrives a few dB over the room murmur. A speech-enhancement model treats such a distant voice as noise and erases it with the murmur. DeepFilterNet 3 (`uv run --python 3.11 --with "torch==2.0.1" --with "torchaudio==2.0.2" --with deepfilternet --with "numpy<2"`; a newer torchaudio breaks its import) is for a voice close to the microphone with background noise, and runs on a laptop CPU about 27 times faster than real time. On Linux, add `--index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match`: the first takes the CPU build of torch instead of the one with CUDA, and the second keeps uv from taking the other packages from that index too, which would drag deepfilternet back to a version without wheels. For the distant voice, only the sentence is treated and the rest of the clip (applause, ambience) stays as recorded: `noisereduce` in stationary mode with the noise profile of half a second without voice right before it, a band-pass of 170 to 5500 Hz plus a presence lift at 1.8 to 4.2 kHz, 8 to 11 dB of gain, 60 ms crossfades into the original at both ends and a limiter afterwards (not a global normalization, which lowers everything else). The result is measured (voice over murmur in the 300 to 3400 Hz band, before and after) and heard: the user compares the original and the treated sentence in one file, with a pause between them, before it enters the edit.

### Cut master

HyperFrames receives the recording already cut: `clip.mp4`, with `cut.json` next to it. The layer map timings are expressed on that cut clip. `build-cut.py` writes both, from the takes flow of a recording by sentences or from a cut list, and `verify-cut.py` measures them:

```bash
# recording by sentences chosen with analyze-video's takes flow: the chosen take of each row of edit/takes/sentences.json
python3 <skill-dir>/scripts/build-cut.py master social/<piece> --vf "scale=1296:2304:flags=lanczos"
# a cut list (a single take, or sentences from several clips) and the words.json of each file
python3 <skill-dir>/scripts/build-cut.py single social/<piece> social/<piece>/edit/cuts.json \
  --vf "scale=1296:2304:flags=lanczos" --words social/<piece>/edit/analysis/<take>/words.json
python3 <skill-dir>/scripts/build-cut.py single social/<piece> social/<piece>/edit/cuts.json \
  --vf "scale=1296:2304:flags=lanczos" --analysis-dir social/<piece>/edit/analysis     # several files
uv run -q --python 3.11 --with numpy --with silero-vad --with onnxruntime python <skill-dir>/scripts/verify-cut.py social/<piece>/edit/project
```

A cut list is a JSON with the file name in `source/recording/` and the segments in order, in seconds of the original; a segment that comes from another file names it, and then `--analysis-dir` finds the `words.json` of each file in `<dir>/<file name without extension>/`:

```json
{"file": "<take>.mov",
 "segments": [{"start": 0.42, "end": 3.10, "sentence": "..."},
              {"file": "<other clip>.mov", "start": 3.62, "end": 7.90, "sentence": "..."}]}
```

The first segment starts 0.4 s before its first word, on the take's own image while the face is still, so the first syllable lands at least 0.4 s after frame 0 ("Cut" in `SKILL.md`). When the take has no still image that long, `--hold-start <seconds>` holds the first frame in silence for the time missing; `cut.json` records it as `hold`, the one still image `verify-cut.py` accepts. `build-cut.py` warns when the first word lands under 0.4 s.

`cut.json` names its master (`"master": "clip.mp4"`) and holds, for each segment: the instant of the image change (`cut`), the cut of the take (`start`, `end`), the voice (`voice_start`, `voice_end`), the pause after it, the source range (`source`) and the time of every word on the master. Subtitles, animations, sounds and every other video of the piece are computed from `cut.json`, never from measurements of an encoded file. The rules `build-cut.py` applies:

- **Between sentences, only the gap of the exact cut.** The out point of one take plus the in point of the next is the breath between sentences. No gap is added and no frame is frozen: a still image between two sentences looks like a stuck video. In a single take, the cut list removes silences on the same continuous take, so the image between sentences is always real.
- **Pauses with real image.** In a recording by sentences built from the takes flow, the silence the script asks for after a sentence is written as `"pause": s` in its row. It runs on the same take after its out point, only while the creator stays still and looking at the camera (`still_pause`, which analyze-video's `cuts.py` measures) and up to the start of the next attempt of the same clip minus 0.05 s (the attempts come from Silero VAD in `takes.json`). If that leaves less than 80 % of the pause, there is no pause: the take is cut when the voice ends and the script says so. Never frames from another take. In a single take, a pause is simply part of a segment.
- **Whole frames, computed.** Each segment lasts `round((out - in) * 30)` frames plus its pause, cut with `trim=end_frame` and the audio with `atrim` to the same duration. The duration that `ffprobe` gives for an encoded file includes AAC padding, and adding it up sentence by sentence shifts the times.
- **Fades of 8 ms in and 12 ms out** on the audio of every segment: without them, every join clicks when the wave is not at zero, and they are too short to eat a syllable.
- **No frame through an image.** Repeating or freezing a frame via PNG or JPG changes its color (YUV to RGB and back); if a frame has to be held, it is done inside the video with `tpad=stop_mode=clone`.
- **Takes from several clips.** The candidates of one sentence can come from several clips (the same sentence recorded twice, a retake in a new clip): the row keeps its `file`, and `"take_file": {"5": "<file>"}` gives the file of each take that comes from another one.
- **A segment with no words stops the build.** If the cut of a take holds no word of its transcript, the cut is wrong or the segment is silent on purpose; in the second case, give its `"voice": [start, end]`.

The framing goes in `--vf`, or per row or segment with `"vf"`. Sections that need another framing of the same takes (split view sections, the intro) are rebuilt with `build-cut.py video <project>/cut.json <dir> --vf "<framing>" [--clips 05,06]`, which cuts each segment with exactly the frames of the master and leaves it frame-aligned with its audio.

The voice-over of a visual video goes through the same script with `single --voice-only` in place of `--vf`: it takes only the audio of the recording and writes `voice.wav` and a `cut.json` whose master is `voice.wav`, with the same rules for frames, fades and words (`visual-video.md`, "With voice-over"). `build-cut.py video` refuses that `cut.json`: it has no image.

`verify-cut.py` reads the master `cut.json` names. On `voice.wav` the frozen image check does not apply and its output says so; the clicks, the pauses and the length are measured the same. It measures what the eye misses and fails with exit code 1: three identical consecutive frames (a frozen image, also after another encode), a click at a join (largest sample jump over 2 times the normal one) and speech inside a pause (Silero VAD; a breath is not speech), plus frames and audio matching `cut.json`.

### Voice level

The voice is leveled on the master (`clip.mp4`, or `voice.wav` in a visual video with voice-over, with the same commands), before composing, so every sound is mixed against a known level:

```bash
<skill-dir>/scripts/loudness.sh clip.mp4            # in range: -16 to -14 LUFS integrated, true peak -1 dBTP or lower
<skill-dir>/scripts/loudness.sh clip.mp4 --fix      # writes clip-norm.mp4 (video copied) at -14 LUFS, true peak target -1.5 dBTP
mv clip-norm.mp4 clip.mp4
```

Cleanup is moderate and only when the recording needs it (a hum, a constant hiss); listen before and after, and skip it if the voice loses body. It goes before the normalization:

```bash
ffmpeg -i clip.mp4 -c:v copy -af "highpass=f=80,afftdn=nr=10:nf=-40" -c:a aac -b:a 256k -ar 48000 clip-clean.mp4
```

After either step, run `verify-cut.py` again: the audio still has to match `cut.json`.

## 3. Composition skeleton

```html
<!doctype html><html lang="en" data-resolution="portrait"><head><meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/brand.css">
<style>
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:var(--bg)}
body{font-family:var(--font-text),Helvetica,Arial,sans-serif}
#cam{position:absolute;inset:0;transform-origin:50% 40%}
#cam video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="45" data-width="1080" data-height="1920" data-fps="30">
  <div id="cam"><video id="a-roll" class="clip" src="clip.mp4" playsinline data-start="0" data-duration="45" data-track-index="1" data-has-audio="true" data-volume="1"></video></div>
  <!-- layers -->
</div>
<script>
var tl = gsap.timeline({paused:true});
/* animations */
window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;
</script></body></html>
```

Set `lang` to the language of the piece. Every visible layer is a `.clip` with its time window; GSAP animates within that window. Two clips on the same track never overlap in time. A visual video does not start from this skeleton but from the base template in `assets/visual-video/`, which has no `#cam` and no `#a-roll` (`visual-video.md`). Track convention, the same in every recipe:

| Track | Content |
|---|---|
| 0 | Background behind the creator (brand background or context b-roll) |
| 1 | Camera (`#a-roll`); in a visual video, the voice-over (`#voice`) |
| 2 | The creator's cutout; in a visual video, the second, fourth and every even scene |
| 3 | B-roll (full screen, picture in picture); in a visual video, the first, third and every odd scene |
| 4 | Subtitles |
| 5 to 9 | Headlines, pills, windows and other graphics |
| 10 and 11 | SFX (11 for a sound that overlaps another) |
| 12 | Music |

## 4. Recipes

### Subtitles

```html
<div id="cap-3" class="cap clip" data-start="6.2" data-duration="1.9" data-track-index="4">the <span class="k">biggest hit</span> of the day</div>
```
```css
.cap{position:absolute;left:50%;transform:translateX(-50%);bottom:530px;max-width:880px;background:rgba(var(--bg-rgb),.80);color:var(--text);border-radius:24px;padding:18px 38px;font:700 64px/1.1 var(--font-text);text-align:center;white-space:nowrap;opacity:0}
.k{color:var(--accent)}
```
```js
document.querySelectorAll('.cap').forEach(function(el){var s=+el.dataset.start,d=+el.dataset.duration;
  tl.fromTo(el,{opacity:0,y:8},{opacity:1,y:0,duration:0.12,ease:'power2.out'},s);
  tl.to(el,{opacity:0,duration:0.1,ease:'power2.in'},s+d-0.1);});
```
`bottom:530px` puts the bottom edge of the box at y 1390, the default position of "Subtitles" in `visual-system.md` (a one-line box at 64 px is about 106 px tall, so it runs from about y 1284 to 1390). Generate the blocks from the `words` of `cut.json`: group 2 to 4 words, breaking at pauses longer than 250 ms and at punctuation, without one-word blocks; each block starts at the first word (never before the `start` of its segment) and ends at the end of the last one; mark the key word with `<span class="k">`. A block that does not fit on one line is split into two blocks, never into two lines.

### Beat headline

```html
<div id="headline-1" class="headline clip" data-start="0" data-duration="4.5" data-track-index="5">Only <span>3</span><br>ingredients</div>
```
```css
.headline{position:absolute;left:108px;top:300px;font:700 118px/1.02 var(--font-display);color:var(--text);text-shadow:0 6px 0 rgba(var(--bg-rgb),.6);opacity:0}.headline span{color:var(--accent)}
```
```js
tl.fromTo('#headline-1',{opacity:0,y:30},{opacity:1,y:0,duration:0.4,ease:'power3.out'},0.1);
tl.to('#headline-1',{opacity:0,y:-16,duration:0.2,ease:'power2.in'},4.3);
```

### Pill

```css
.pill{position:absolute;background:var(--accent);color:var(--on-accent);font:700 36px var(--font-text);padding:12px 26px;border-radius:40px;opacity:0}
.pill.ghost{background:transparent;color:var(--text);border:3px solid var(--text)}
```
Entry `fromTo {opacity:0,scale:.9,y:10} {opacity:1,scale:1,y:0,duration:.3,ease:'back.out(1.4)'}` only if the pill is the main element of the moment; otherwise, `power3.out` without bounce. Exit 180 ms `power2.in`.

### Punch-ins and emphasis zoom (with sound)

```js
tl.set('#cam',{scale:1.12},0.9);    // cut to close shot on a change of idea
tl.set('#cam',{scale:1.0},1.9);     // back to medium shot at the next change
tl.to('#cam',{scale:1.18,duration:0.12,ease:'power3.out'},2.6);   // emphasis
tl.to('#cam',{scale:1.0,duration:0.4,ease:'power3.inOut'},3.4);
```
```html
<audio id="s-cut-1" src="assets/sfx/cut.wav" data-start="0.9" data-duration="0.25" data-track-index="10" data-volume="0.7"></audio>
<audio id="sfx-1" src="assets/sfx/hit.wav" data-start="2.6" data-duration="0.4" data-track-index="10" data-volume="0.6"></audio>
```
Rule: every `set` or `to` on `#cam` has an `<audio>` at the same instant. The scales shown assume a 1296x2304 master; with a 1080x1920 original they stay at 1.15 or below. SFX share track 10 while they do not overlap; one that overlaps another goes on track 11.

Cut hits (the sound of a punch-in or of a cut between takes): the `id` starts with `s-cut-`, which is how `verify-sfx.py` knows to hold them to the stricter margin; every other effect has any other `id`. The attack falls on the frame of the cut (`data-start` = `cut` of `cut.json` minus 0.01 s). The tail is trimmed with a 30 ms fade so it ends right before `voice_start` of the new sentence; if the voice starts almost at the cut, only the hit remains (40 ms minimum). The fade goes in the file (`afade=t=out` with the length already trimmed in `assets/sfx/`). Then, with the composition finished:

```bash
uv run -q --python 3.11 --with numpy python <skill-dir>/scripts/verify-sfx.py social/<piece>/edit/project
```

It reads every `<audio>` of `index.html` except the voice and the music in `assets/music/`, and fails if an effect is less than 6 dB under the voice in a word it overlaps, or less than 10 dB for a cut hit, counting only the instants with real voice (Whisper's word times also cover the silence around each word). The voice is the master `cut.json` names: `clip.mp4` in `<video id="a-roll">`, or `voice.wav` in `<audio id="voice">`. It also fails if it finds no effect, no `cut.json`, no element carrying the voice, or an `<audio>` without its file or its timing; a visual video without voice has no word to mask and does not run it. It reads the times of `cut.json`, so a composition that inserts b-roll with its own sound between sentences (every later sentence shifts by the inserts) gets false failures: there, check each hit by measuring the render around it (the tail ends before the first syllable of the new sentence and the effect stays the required dB under the voice) instead of trusting the script.

### Floating screenshot and window

```css
.win{position:absolute;left:100px;top:980px;width:880px;background:var(--code-bg,var(--ink));border:3px solid rgba(255,255,255,.14);border-radius:22px;box-shadow:0 30px 60px rgba(0,0,0,.35);overflow:hidden;opacity:0}
.bar{height:46px;background:var(--ink);display:flex;align-items:center;gap:10px;padding-left:20px}.bar i{width:16px;height:16px;border-radius:50%;background:var(--light);opacity:.5;display:block}
.code{padding:18px 26px;font:500 38px/1.5 var(--font-mono,monospace);color:var(--light)}.code div{white-space:pre}
.code .hl{background:rgba(var(--accent-rgb),.18);box-shadow:inset 8px 0 0 var(--accent);margin:0 -26px;padding:0 26px 0 18px}.code .faded{opacity:.45}
```
Entry `fromTo {opacity:0,y:30,scale:.96} {opacity:1,y:0,scale:1,duration:.4,ease:'power3.out'}` with whoosh; exit 200 ms. For a real screenshot, `<img>` inside `.win` without `.bar`, cropped to the relevant region and exported at 2x. The `.code` rules are for pieces that show code, a command or data in lines (one `<div>` per line, `.hl` on the line being discussed, `.faded` on the rest); they use the optional tokens `--code-bg` and `--font-mono`.

### Dynamic zoom into the screen

Wrap camera and window in `#scene` with `transform-origin` at the center of the window (x = left + width/2, y = top + height/2).

```js
var k = (1080 - 24) / 880;   // the window fills the width; never cuts text
tl.to('#scene',{scale:k,duration:0.7,ease:'power3.inOut'},1.2);      // whoosh at 1.15
// tick on the highlighted line: the accent at 18 % and 45 % (GSAP interpolates literal colors, so write the brand accent's RGB)
tl.fromTo('#hl',{backgroundColor:'rgba(194,59,90,0.18)'},{backgroundColor:'rgba(194,59,90,0.45)',duration:0.15,yoyo:true,repeat:1},1.95);
tl.to('#scene',{scale:1,duration:0.6,ease:'power3.inOut'},3.0);      // lower whoosh at 2.95
```

### Split view with the b-roll filling the top

The b-roll (video or photo, prepared at 1080x1260) fills the whole top of the frame, from y 0 to behind the card edge, with no brand background around it; the card and the cut-out head go over it and the subtitle sits at the seam in its dark box. Each layer is one timed `<video>` or `<img>`: the camera card and the head are untimed wrappers with `overflow: hidden` (`.card-cam` from the card edge down, with radius 140; `.head` from y 0 to 3 px below the edge) around a timed `<video>` of the master and of the cutout, both with `top` set so the eyebrows land on the edge. A timed `<video>` inside a timed wrapper is a lint error (the renderer resolves the two windows differently). Paint order is set with `z-index` per class (b-roll 1, card shadow 2, card 3, head 5, texts 20, subtitles 25): without it, DOM order decides and a b-roll written later covers the card.

### Brand background behind the creator cut out

```bash
python3 <skill-dir>/scripts/build-cut.py video cut.json assets/sections --vf "scale=1296:2304:flags=lanczos" --clips 01,04
python3 <skill-dir>/scripts/cutout.py assets/sections/seg-01.mp4 assets/cutout-01.webm [--engine auto|portrait|fast|command]
```
The cutout is made per section (the segments `build-cut.py video` extracts from the master, frame-aligned with it), never on the whole clip. Output: WebM VP9 with alpha, with exactly the frames of the source; each section's cutout enters the composition at its `cut` time. It runs on this computer. Engines (`--help` has the detail):

- `fast`: `$HF remove-background --quality best`, about 22 s per 120 frames on Apple Silicon (on the CPU elsewhere); it downloads a 168 MB model the first time. A soft edge with a faint light rim; it keeps what touches the silhouette.
- `portrait`: the portrait model (BiRefNet-portrait) on the CPU, about 4 s per frame. It separates the person from whatever touches the silhouette (a chair next to the arms, a shelf behind the head); its binary mask is softened by about 1 px so the edge shows no stair steps. Never with onnxruntime's CoreML provider: compiling this model writes temporary files of several GB and can fill the disk.
- `command`: an optional override for the portrait masks, the command in `PORTRAIT_MATTE_CMD` (for example the same model on a GPU).
- `auto` (default): `fast` on macOS and `portrait` elsewhere, or `command` when `PORTRAIT_MATTE_CMD` is set, falling back to the local engine. When the take has a chair or furniture touching the creator, use `portrait` instead of accepting `fast`.

```html
<div id="brand" class="clip" data-start="0" data-duration="45" data-track-index="0">
  <div id="texture" style="position:absolute;left:-200px;top:0;width:1480px;height:1920px;background:url(assets/textures/<texture>.png) center/cover;opacity:.5;filter:blur(3px)"></div>
  <img id="logobig" src="assets/logo.png" style="position:absolute;left:50%;top:46%;width:980px;transform:translate(-50%,-50%);opacity:.07">
</div>
<div id="cam"><video id="a-roll" class="clip" src="clip.mp4" playsinline data-start="0" data-duration="45" data-track-index="1" data-has-audio="true" data-volume="1"></video></div>
<video id="cutout" class="clip" src="assets/cut.webm" playsinline data-start="0" data-duration="45" data-track-index="2" data-has-audio="false" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>
```
```js
tl.fromTo('#texture',{x:-80},{x:0,duration:4,ease:'none'},0);        // slow drift
tl.to('#cam',{opacity:0,duration:0.4,ease:'power2.inOut'},0.8);      // the real background goes away, the cut-out creator remains
tl.to('#cam',{opacity:1,duration:0.4,ease:'power2.inOut'},3.4);      // the real background returns
```
The cutout always goes above the camera and in sync with it (the example shows one cutout for the whole master; with one per section, each `<video>` starts at its section's `cut`). To put context b-roll behind, replace `#brand` with the b-roll `<video>` on track 0. `#logobig` is optional: the brand's logo, large and at 7 % opacity, the only logo a video carries; leave it out if the brand has none or its guide keeps the logo out of video. `#texture` is the brand texture copied from `brand-guide/assets/textures/` (the soft blur hides the pixels of a small raster; a sharp vector texture goes without it); if the brand has no texture, leave `#texture` out and the dark background stays alone.

### Graphics behind the creator in their own room

For close, natural pieces where the room stays the background and a graphic has to pass behind the creator (posters crossing behind the head in a hook). The background is the camera frame itself, and the creator's cutout goes on top only during the sections where something passes behind: the cutout's edge then only shows against the graphic, and everywhere else the frame is the plain take. Both layers live in the same wrapper, so a push-in or a punch-in moves them together. Do not blur the room behind a cutout, not even by 4 or 5 px: the matte's edge changes slightly from frame to frame, and against a different background it trembles visibly (light stripes on clothes, chair arms the matte catches in some frames and not in others).

`remove-background` leaves objects held in front of the body half transparent (a passport, a phone). Rebuild the cutout with the colors of `clip.mp4` and a matte without holes: decode the alpha with `-c:v libvpx-vp9` (the default decoder drops it), close the mask, fill every hole the silhouette encloses (flood from the top and side borders), soften the edge by about 1 px and encode again as VP9 `yuva420p`.

`remove-background` also keeps what touches the silhouette: figures on a shelf right next to the head, the back of the chair. Either cut out with `--engine portrait`, or multiply its alpha by the person mask of MediaPipe's selfie segmentation (`mediapipe==0.10.14`, `selfie_segmentation`, mask over 0.5, dilated about 25 px and blurred about 6 px): the hair edge of the first cutout stays and everything that is not the person goes. Run it only on the region that will be seen (the head above a split view card is a crop of about 620 x 500 of the master, placed back at its spot in the composition); about 40 s for 2,000 frames.

### Freeze with depth (hook)

A moment of the b-roll (a hug, a handshake, an applause) stops when the action is complete and gains depth: the clip runs with a slow push-in until that instant; there a still of the same frame enters blurred and darkened as the background, the people in it, cut out from that frame (`cutout.py`, at the same position and scale as the clip so they do not jump), pop forward with a short `back.out` scale, and the giant word enters between them and the background, never over their faces. The exit goes into the word: the word comes to the front and scales until its color fills the frame while the people and the background fly past, and a circle opening in that color reveals the next shot. The frozen frame is the one where the action is complete (the hug closed, not the arms still open), chosen at full size frame by frame.

### Magnifier on a sentence of a document

To highlight a sentence of a letter, a screen or a page that is seen in a shot, only that sentence grows in place: a window the size of its line or band, with its tilt and a soft shadow, shows the same video enlarged up to the native resolution of the camera (never more), and the rest of the shot darkens slightly. No drawn lens, ring or handle and no round area that also enlarges the surrounding text. When the document moves in the hand, the sentence is tracked frame by frame with template matching (OpenCV `matchTemplate` on two pieces of the sentence, its start and its end, taken from one reference frame), which gives its center, its angle and its scale; smoothed with a 7-frame average, they drive the window (position, rotation and scale) and the enlarged video inside it (inverse rotation and the magnification around the window center) in steps of 1/15 s. What must be hidden in the same document (a sponsor, personal data) is covered with the same video blurred, tracked with the same data, so it stays hidden from the first frame of the shot.

### Closing gesture that covers the lens

When the brand guide defines a close where the creator covers the lens with a hand or an object, the frame fades to black with the gesture: a black layer over everything that goes from 0 to 1 in about 0.14 s, starting when the object already covers most of the frame (find the instant frame by frame at 30 fps), and black until the end, about 0.3 s. A cutout cannot follow an object pressed against the lens, so in those frames the plain take is what shows. In a split view section the card grows to full screen in about 0.3 s while the hand approaches, so the hand covers the whole frame before the cut to black.

### Visuals before the recording

When the user wants the visuals advanced before recording (the script is approved and the take does not exist yet), first decide the screen layout and the mode of each section with the criteria of "Screen layouts" in `visual-system.md` (a graphic every 3 to 5 s calls for split view with the brand background on top, even without b-roll), then build them on a stand-in: a frame of the creator from an earlier piece, cut out and scaled from the bottom so the head lands where the framing the script asks for puts it, over a clean plate of that room. Each element is a sub-composition in `edit/project/compositions/`, with its provisional times as constants at the top of its script, and a preview `index.html` places them in sequence over those frames (a label per element), with a review render. They are sized for the layout the piece will use; once the take exists, positions and times are redone with the space map and the word times of `cut.json` before the proposal. Write the frames from one script, with one module per element, so a change reaches every frame.

The renders of the beats, clean and with the camera guide (the stand-in), are shown on the b-roll page, never as a folder listing: `python3 <skill-dir>/scripts/preview-broll.py <dir> "<title>"` pairs the two versions of each beat by the name's last word (`-clean`, `-guide`) or by subfolder (`clean/`, `guide/`), one piece per subfolder otherwise, and writes `<dir>/preview-broll.html`, where the user watches either version, both side by side (the guide muted) or one enlarged. An optional `<dir>/broll.json` sets the order and the context of each beat: `{"title", "subtitle", "beats": [{"id", "part", "title", "time", "sentence", "note", "renders": {"clean": "<file>", "guide": "<file>"}}]}`, or `{"title", "pieces": [{"id", "title", "subtitle", "beats"}]}` for several pieces, with paths inside `<dir>`; the script's docstring has the rest, and a `<dir>/labels.json` translates the page as in `find-video-audio`. Serve it read only with `python3 <skills>/analyze-video/scripts/serve-choice-page.py <dir> 8768 - preview-broll.html` and give the user `http://localhost:8768/`, or give them the HTML file to open.

### Giant typography

```css
#dim{position:absolute;inset:0;background:rgba(var(--bg-rgb),.78);opacity:0}
#giant{position:absolute;left:0;right:0;top:560px;text-align:center;font:700 440px/1 var(--font-display);color:var(--accent);letter-spacing:-12px;opacity:0}
#giant2{position:absolute;left:0;right:0;top:1010px;text-align:center;font:700 120px/1 var(--font-display);color:var(--text);opacity:0}
```
```js
tl.to('#dim',{opacity:1,duration:0.3,ease:'power2.out'},1.0);
tl.fromTo('#giant',{opacity:0,scale:0.96},{opacity:1,scale:1,duration:0.4,ease:'power3.out'},1.0);   // low hit at 1.0
tl.fromTo('#giant2',{opacity:0,y:20},{opacity:1,y:0,duration:0.35,ease:'power3.out'},1.1);
tl.to(['#giant','#giant2'],{opacity:0,scale:1.02,duration:0.2,ease:'power2.in'},2.9);
tl.to('#dim',{opacity:0,duration:0.25,ease:'power2.in'},2.95);
```

### A real object in 3D

Use Three.js when a turn exposes another side, the camera moves around an object or reflections must change with the view. Start from a licensed GLB or build the parts to scale. Check the pivot and silhouette from the front and side. Give the object thickness, bevels, materials, soft directional light and a contact shadow. Match the camera perspective to the take. Load meshes and textures before capture. Drive the camera, transforms and shader time from the composition timeline, with a render on seek. Avoid an independent animation loop. Compare snapshots of the same frame reached from both directions, including at the widest turn.

### Parallax (continuous, no jump)

```css
#persp{position:absolute;inset:0;perspective:1800px}
#card{position:absolute;left:110px;top:1010px;width:860px;transform-style:preserve-3d;opacity:0}
#layerb{position:absolute;left:-40px;top:-60px;width:860px;height:560px;border-radius:26px;background:var(--ink);opacity:.9;transform:translateZ(-140px)}
```
```js
tl.set('#layerb',{x:-70},0); tl.set('#pill',{x:0},0);               // initial positions set at 0
tl.fromTo('#card',{opacity:0,y:40},{opacity:1,y:0,duration:0.5,ease:'power3.out'},0.4);
tl.fromTo('#card',{rotateY:-18,rotateX:7},{rotateY:-5,rotateX:3,duration:3.5,ease:'none'},0.4);  // a single linear drift
tl.to('#layerb',{x:-10,duration:3.5,ease:'none'},0.4); tl.to('#pill',{x:22,duration:3.5,ease:'none'},0.4);
```
The initial positions of the layers are set at second 0 and the drift is a single curve: setting them at the moment the drift starts makes the layers jump.

### Picture in picture

`#cam` reduced: `tl.set('#cam',{scale:0.32,x:-300,y:560,transformOrigin:'0% 100%'},t)` with `#cam video{border-radius:20px}` enabled by class, and the screen b-roll on track 3 full screen underneath. Return with a 400 ms `to`.

### Music bed

The music is built with ffmpeg into a single file, with its levels, joins and fades already applied, and enters the composition at a fixed volume: that way it is measured directly and does not depend on how the engine interprets automation.

1. Measure where the track ends musically: many have a fade to silence of several seconds at the end. If the video is longer than that part, the loop comes back from the start of a phrase after the intro, on whole bars, with a 0.5 s crossfade; the whole file is never repeated (it leaves a silent gap and the intro playing in the middle of the video). When the `find-video-audio` skill is installed, it delivers that loop already built (`scripts/music-loop.py`), and step 2 only applies the levels, with its bed as the single input.
2. Chain the sections and apply the levels by time (in seconds from when the music enters). In the command below, `<a>` is where the music starts in the track, `<e>` where it ends musically and `<l>` where the loop comes back; the example levels are 28 % until `<t1>`, 18 % until `<t2>` and 5 % under the voice from then on:

```bash
ffmpeg -ss <a> -to <e> -i track.mp3 -ss <l> -to <e> -i track.mp3 -ss <l> -to <e> -i track.mp3 -filter_complex \
 "[0:a][1:a]acrossfade=d=0.5[x1];[x1][2:a]acrossfade=d=0.5[x2];[x2]atrim=0:<length>,asetpts=PTS-STARTPTS,\
  volume='if(lt(t,<t1>),0.28,if(lt(t,<t2>),0.18,0.05))':eval=frame,aresample=48000[o]" -map "[o]" -ac 2 assets/music/bed.wav
```

3. Place it with `<audio id="music" src="assets/music/bed.wav" data-start="<entry>" data-duration="<length>" data-track-index="12" data-volume="1">`.
4. Check in the render that it plays throughout the video (lows against the clip without music, in `quality-control.md`) and that it sits about 20 dB below the voice.

`data-automation` works for simple ramps, with one condition: its times (`t`) are composition times, not from the start of the `<audio>`. Written as relative on a track that starts late, all the points fall in the past and the last value keeps playing.

### Speed and final encode

The whole composition is built at normal speed (the timings of `cut.json`, subtitles and sounds). Speed, loudness and the export preset are applied to the HyperFrames render in a single encode, so the recording is not encoded one more time, and the final time is the composition time divided by the speed:

```bash
<skill-dir>/scripts/final-encode.sh renders/final.mp4 ../../export/<slug>-<channel>.mp4 --speed 1.1   # pieces over the speed-up threshold
<skill-dir>/scripts/final-encode.sh renders/final.mp4 ../../export/<slug>-<channel>.mp4               # normal speed
<skill-dir>/scripts/check-render.sh ../../export/<slug>-<channel>.mp4
```

`final-encode.sh` measures the loudness of the audio already at its final speed, normalizes it in a second pass to -14 LUFS with a true peak target of -1.5 dBTP, encodes with the export preset of `quality-control.md` and ends by measuring the file with `loudness.sh`; it exits with 1 if the result is out of range. The target is -1.5 and not the -1 dBTP limit because AAC raises the peaks a little after normalizing. Linear `loudnorm` alone does not hold the peak when the gain it needs pushes a transient (a cut hit, a sting) over the target, and the file can come out above 0 dBTP: a limiter at about -3 dBFS, run at 192 kHz so it catches inter-sample peaks, keeps it under -1 at the cost of a few tenths of a LUFS. `atempo` changes the speed without changing the pitch of the voice. A video at or under the speed-up threshold (default 30 s, see "Speed" in `SKILL.md`) is not sped up, and neither is a visual video without voice, which is built at its final pace. The review render goes through the same script, so what the user reviews has the final speed and level.

B-roll that carries its own voice, live music or an action that must look natural (a hug, someone speaking on stage) enters the composition at the inverse of the speed (`setpts=1.1*PTS` and `atempo=0.9090909` when preparing it for 110 %), so the sped-up render leaves it at the speed it was recorded; every time that depends on it (a freeze, a word on screen) is multiplied by the speed in the composition. In a cold hook built on such a clip, it starts before the key sentence (a second or so of the lead-up), so the sentence arrives whole and after the 0.4 s of the opening rule.

When sections go at different speeds (the hook faster than the body, or the body slower than normal), it is done in the master, not in the render: each segment is cut again from the original with `setpts` and `atempo` by the exact factor of whole frames (source frames over output frames), so a slowdown takes real frames from a 50 or 60 fps original instead of repeating frames of the 30 fps master; every time of `cut.json` is remapped, the cutouts are made again from the new master, and the composition keeps its times in the timeline it was designed on and remaps them segment by segment (entries inside a scene scale with its speed), so subtitles, scenes and sounds follow the voice.

### Design variants to decide

When a detail has to be chosen (the style of an edge, a background, the position of a subtitle, an effect), show two or three real variants instead of describing them. All on the same frame and without touching the approved project:

1. Save a copy of `index.html` outside the project (in the session's scratch folder) and note the frame time.
2. For each variant, write only the change into `index.html` (a CSS rule or a new layer inserted in its place), take `snapshot --at <t>` and copy the frame to `edit/tests/<topic>/<variant>.png`.
3. Restore the copy and check with `diff` that `index.html` is identical.
4. Review each variant at full size and crop the area that changes (for example, the edge and the head) for the close-up. Fix whatever fails in all of them before showing (an edge highlight crossing the forehead, a covered text).
5. Compose a single image with each full variant and its close-up below, with a label (letter and name), open it for the user, explain in one line what each one does, recommend one and ask with the structured question tool.
6. Write the chosen variant into `index.html`. If it sets a criterion for future pieces, propose to the user that it be added to the brand guide.

To explain a rule with an example (why an edge goes in one place and not another), do the same: the same frame with each option side by side and a "right" and "wrong" label or one per height.

## 5. Review and render

```bash
$HF check                                                  # lint, runtime, layout, motion, contrast, craft, audio
$HF snapshot --at 0.5,6,18,44 --no-end -o ../tests/<folder>   # exact frames and contact sheet
$HF render --quiet --fps 30 -q looks --output renders/review.mp4     # review
$HF render --quiet --fps 30 -q delivery --output renders/final.mp4   # final
<skill-dir>/scripts/review-frames.sh renders/final.mp4 ../tests/<folder> 0.5 3 8 15 25 40      # full-size frames and a sheet, to review like a designer
<skill-dir>/scripts/check-render.sh renders/final.mp4                                          # white strip, every frame
```

The deliverable is written from the render with `final-encode.sh` ("Speed and final encode").

Known render problems:

- Huge images (several thousand pixels per side, for example a full-resolution logo used large and faint behind the brand background) sometimes are not painted in the render and leave a stretched vertical white strip in their column; `snapshot` does not show it. Always use a copy reduced to about 3 times its on-screen size inside a container with fixed width and height, render with `--workers 1` and run `<skill-dir>/scripts/check-render.sh` on the render: it looks for the strip in every column of every frame and prints the time and x of each hit, to be looked at (a plain light vertical bar that belongs to the design reads the same).
- With several workers the render stores every frame on disk (about 1.5 GB for 80 s at `delivery`) and stops if it does not fit. With little free disk, render with `--workers 1`, which streams the frames to the encoder: slower, same result.
- A render that stops with "Low disk space" needs a few GB free in the temporary folder: HyperFrames keeps one frame-extraction cache per source in `$TMPDIR/hyperframes-extract-cache-<uid>/hfcache-*` (or in `HYPERFRAMES_EXTRACT_CACHE_DIR`) and does not delete the old ones; all but the newest can go, they are rebuilt on the next render. Where the temporary folder lives in memory, point `TMPDIR` and `HYPERFRAMES_EXTRACT_CACHE_DIR` at a folder on disk, or a long piece's frames can exhaust the memory.
- Every video that enters the composition (cut recording and b-roll) is encoded with dense keyframes (`-g 15`); the compiler warns about "sparse keyframes" when not, and that causes jumps and freezes.
- When trimming a section of an already edited recap, leave a margin of a couple of frames before the recap's next cut: the last frame may belong to the next shot.

Composition traps:

- What is placed as a sub-composition (`data-composition-src`) is painted above the elements of the root composition, even if they have a higher `z-index`. To make something from a sub-composition pass behind a text in the root (objects falling next to the hook headline), mask the host with a gradient (`mask-image: linear-gradient(...)`) that makes it appear below the text; do not rely on `z-index`.
- Two layers of the same take clipped at the same edge (the camera card and the cut-out head that sticks out of it) leave a light 1 px line across the face when the frame is scaled (a push-in or a zoom hit): clip the head layer 2 or 3 px below the edge so the two overlap; their pixels are the same, so the overlap does not show.
- Text typed letter by letter into a field: letters hidden with `opacity` already take their width, so the text cursor shows in the middle of the empty field. Hide them with `display: none` and show each one with `tl.set(el, { display: "inline" }, t)`; the cursor then starts at the beginning and moves with the text.
- The host of a sub-composition never carries an `id` that also exists inside it (a host `id="chart"` for a composition with its own `#chart`): `getElementById` returns the host, and every position measured against it comes out shifted. Prefix the hosts (`h-<composition>`).
- Sub-compositions inherit the global styles of `index.html` (for example `* { box-sizing: border-box }`): a card with padding ends up narrower than when it was built on its own. Review every element inside the final composition, never alone.
- A graphic's texts use the brand fonts loaded by `assets/fonts/fonts.css`. A system font (`-apple-system`, SF Pro) does not exist in the render engine: it is replaced by a wider one and the text overflows its box.
- A graphic placed with `scale()` shrinks its text: the size that counts is the on-screen one (36 px minimum after scaling).
- A glow placed inside an element that has `filter: drop-shadow(...)` may not be painted: put the glow as a sibling behind it.
- An exit that animates `filter: blur()` on an element with a CSS `drop-shadow` replaces the shadow, which vanishes at once: write both in the exit value (`blur(8px) drop-shadow(...)`) or put shadow and blur on different elements.
- Text stacked on purpose (an extruded letter built from extrusion, face and shine copies) carries `data-layout-allow-overlap` and `data-layout-allow-occlusion`, or `check` reports it as covered text.
- An SVG stroke drawn with `strokeDashoffset` and `stroke-linecap: round` shows a dot at its end before it starts: keep it at opacity 0 until its tween begins. A radial mask driven by a custom property (`--r`) that starts at 0 already paints its soft edge: start it at minus the edge width.
- A subtitle never starts before its take: Whisper often places the first word before the cut. While a key phrase covers a line, that whole line goes without subtitle, so no loose word is left.

GSAP traps in HyperFrames:

- A clip's `data-duration` covers its exit animation; otherwise the exit is cut and the element disappears abruptly.
- A `fromTo` that starts late on an element that already has another tween carries `immediateRender: false`, so it does not overwrite the previous state.
- Shakes with absolute values that return to 0 (`x` from 0 to 8, -6, 3 and 0), never relative ones like `'+=8'`: a relative value accumulates when the render jumps along the timeline.
- Counters with `font-variant-numeric: tabular-nums` and `white-space: nowrap`.
- A full-screen overlay that starts visible triggers a lint error: its initial state goes inside the `fromTo`, not in the CSS.
- Positions are computed once when the composition loads, never with `getBoundingClientRect()` during a tween, and before creating any tween: a `fromTo` paints its start state at once (scale, `y`), so measuring after it gives shifted positions. When they depend on text, build inside `document.fonts.ready` and register the timeline at the end.
- A function-based value that reads the element's current style (`opacity: (i, el) => el.style.opacity`) gets the start state the `fromTo` already applied: keep the target in a `data-` attribute.

Several formats of a piece (vertical and horizontal): one template with the scene, the data and the timeline shared, classes per format (`.fmt-v`, `.fmt-h`) for positions, sizes and scale, and a build script that writes one project per format. The generated projects are not edited by hand and the timings live in a single place (constants or a JSON). Each format is composed separately (vertical: text on top and object below; horizontal: text on one side and object on the other), never cropped from the other. What does not go into the workspace (crops, processed audio, generated projects) is rebuilt with a script, and the result is checked to be identical before deleting anything.

Known non-blocking `check` warnings: `studio_missing_editable_id` (give everything an `id`) and `duplicate_audio_track` when two SFX share a track and overlap (move one to track 11).

### Props that follow a face

For dark props photographed on white, use an inverted luminance matte to preserve fine edges. Use Python 3.11 with `mediapipe<0.10.22` for Face Mesh. Process the matching segments of `clip.mp4` and the head cutout together in one script, applying the same crop and punch-in so landmarks and props share output coordinates. Smooth landmarks over five frames, then scale and rotate with the line between outer eye corners (33 and 263). Choose anchor points near the attachment, such as nose base 2, upper lip 0 or mouth corners 61 and 291. Match focus with a slight blur and soft shadow. Reuse the transform and timing across overlapping layers. Inspect turns and changes of expression at full size. If tracking drops, correct those frames before rendering.
