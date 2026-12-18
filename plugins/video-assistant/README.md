# Video Assistant

Turns an agent into an assistant for short vertical videos (Reels, TikTok, Shorts, LinkedIn), from research and script to the edited MP4, its cover, its caption and its schedule.

The agent can't watch a video or hear a sound. These skills give it eyes and ears with local tools (a transcript with word timings, contact sheets of frames, measured audio levels), let scripts do the heavy lifting, and stop at every decision that needs taste so a human approves it.

Install it from the [`euryperez-io` marketplace](../../README.md#install), then run the `check-setup` skill to see what your computer still needs.

| Stage | Skill | What it does |
|---|---|---|
| Setup | [`check-setup`](skills/check-setup) | Checks the tools, encoders and keys the skills need and says, per skill, what is ready and how to install the rest |
| Research | [`research-content-topic`](skills/research-content-topic) | Turns an idea into a thesis, an angle and verified claims |
| Script | [`recommend-video-hook`](skills/recommend-video-hook) | Writes 10 hooks with proven templates in a table, scores them, recommends one |
| Script | [`write-short-video-script`](skills/write-short-video-script) | Plan approved first, then the script and its beat map, for a talking head or a visual video, with pages to compare the hook against the whole script and to record it clip by clip |
| Footage | [`analyze-video`](skills/analyze-video) | Local transcription, cut detection, contact sheets, exact audited cuts and a page to choose the best take of each sentence |
| Edit | [`edit-short-video`](skills/edit-short-video) | Edits a talking-head recording or builds a visual video with no camera take: proposal in text, HyperFrames composition, render and quality control |
| B-roll | [`generate-ai-images`](skills/generate-ai-images) | Generates the images the footage does not have, with Codex |
| Sound | [`find-video-audio`](skills/find-video-audio) | Music and SFX with known licenses (CC0, CC BY, Pixabay's), interface sounds, seamless beds on whole bars and a page to choose them by ear |
| Cover | [`design-reel-cover`](skills/design-reel-cover) | Reel cover from the recorded material, checked in the profile grid |
| Caption | [`write-caption`](skills/write-caption) | Caption per platform: first line that hooks and is searchable |
| Schedule | [`schedule-social-piece`](skills/schedule-social-piece) | Schedules the approved piece in Buffer |
| Schedule | [`buffer-api`](skills/buffer-api) | CLI over Buffer's GraphQL API |

The skills ship together because they call each other: `schedule-social-piece` runs `buffer-api`'s CLI and `edit-short-video`'s compressed-audio test, and the others hand steps off to the skill of the next stage when it is there.

## Your workspace

Keep your existing layout with one optional file, `video-assistant.json`, at the workspace root. Start with `{"names":{"piece.md":"ficha.md","edit":"edicion"},"paths":{"voice":"marca/voz.md"}}`. See [workspace overrides](CONVENTIONS.md#workspace-overrides) for the brand kit, editorial rules, record fields and commands.

The skills work inside a **workspace**, the folder your agent works in, with your brand and your pieces. [`CONVENTIONS.md`](CONVENTIONS.md) describes its layout, and [`examples/crumb-theory/`](examples/crumb-theory) is a filled-in profile of a fictional brand to copy and rewrite. Both live at the root of this plugin; each skill finds them there, two folders above its own, and reads them on GitHub when it was installed without the plugin.

When a skill is invoked, its "Prerequisites" section checks what it needs from the workspace (brand files, tools, keys), tells you what is missing and how to set it up, and does nothing else until it is there.

## Outside accounts

Some skills work through services you sign up for yourself. Each has its own terms and pricing; this plugin creates no account, pays for nothing and never prints your keys, which stay in environment variables.

| Service | Skills | What for |
|---|---|---|
| [OpenAI](https://openai.com), signed in to the [Codex CLI](https://github.com/openai/codex) | generate-ai-images | Generating and editing images |
| [Buffer](https://buffer.com) | buffer-api, schedule-social-piece | Scheduling and publishing on Instagram, TikTok and YouTube |
| [Cloudflare R2](https://developers.cloudflare.com/r2/) or [Vercel Blob](https://vercel.com/docs/vercel-blob) | buffer-api, schedule-social-piece | Hosting the media Buffer downloads, since Buffer only takes public URLs |
| [Freesound](https://freesound.org) (optional) | find-video-audio | Searching sound effects; its API terms cover non-commercial use only |

Everything else runs on your computer: transcription, cutouts, rendering and the choice pages are local.

## Requirements

macOS or Linux. `check-setup` checks all of this for you.

| Tool | Used by |
|---|---|
| ffmpeg and ffprobe | analyze-video, edit-short-video (with `libvpx-vp9`), find-video-audio, design-reel-cover, schedule-social-piece |
| An HE-AAC encoder: ffmpeg's `aac_at` on macOS, `libfdk_aac` or the `fdkaac` command | edit-short-video (compressed-audio listening test) |
| curl and Python 3 with numpy | find-video-audio |
| Python 3 with Pillow | generate-ai-images |
| cwebp (optional) | design-reel-cover, edit-short-video |
| Google Chrome or Chromium (found at the macOS path or in the `PATH`, or `CHROME_BIN`) | analyze-video, design-reel-cover (rendering pages to images) |
| Python 3.11+ and [uv](https://docs.astral.sh/uv/) | video scripts with dependencies: transcription (mlx-whisper on Apple Silicon, faster-whisper elsewhere), Silero VAD, OpenCV, rembg, Pillow, librosa and soundfile (find-video-audio, optional); schedule-social-piece (carousel slides to JPEG outside macOS) |
| Node.js 18+ (22+ for HyperFrames) | buffer-api, schedule-social-piece, HyperFrames |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | edit-short-video (composition and rendering, through `npx` at the version in `skills/edit-short-video/assets/hyperframes-verified.txt`) |
| [Codex CLI](https://github.com/openai/codex) | generate-ai-images |
| `wrangler` (Cloudflare) or the [Vercel CLI](https://vercel.com/docs/cli) | buffer-api, schedule-social-piece (uploading local media to Cloudflare R2, or to Vercel Blob when R2 is not configured) |

A remote engine is only ever an optional override through an environment variable.

### Environment variables

| Variable | Skill | Required |
|---|---|---|
| `BUFFER_API_KEY` | buffer-api, schedule-social-piece | Yes, to talk to Buffer |
| `BUFFER_TIMEZONE` | buffer-api, schedule-social-piece | To schedule (or `- Time zone:` in `piece.md`) |
| `BUFFER_R2_BUCKET`, `BUFFER_R2_PUBLIC_URL` | buffer-api, schedule-social-piece | To upload local media to Cloudflare R2 (or `BLOB_READ_WRITE_TOKEN`) |
| `BLOB_READ_WRITE_TOKEN` | buffer-api, schedule-social-piece | To upload local media to Vercel Blob when R2 is not configured |
| `BUFFER_YOUTUBE_CATEGORY` | buffer-api, schedule-social-piece | For YouTube, unless the piece has `- Category:` |
| `BUFFER_ORGANIZATION`, `BUFFER_QUEUE_LIMIT`, `WORKSPACE_ROOT`, `BUFFER_STATE_DIR`, `BUFFER_SECONDARY_TIMEZONE`, `BUFFER_API_URL`, `BUFFER_MEDIA`, `BUFFER_R2_PREFIX`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | buffer-api, schedule-social-piece | No |
| `FREESOUND_API_KEY` | find-video-audio | To search Freesound (its API terms cover non-commercial use) |
| `MUSIC_GEN_COMMAND` | find-video-audio | No: a command that generates a song locally (flags in `references/music-brief.md`) |
| `WHISPER_MODEL`, `WHISPER_DEVICE` | analyze-video | No: faster-whisper model (default `large-v3-turbo`; `small` or `medium` on a slow CPU) and device (`cpu` or `cuda`) on computers other than an Apple Silicon Mac |
| `TRANSCRIBE_COMMAND` | analyze-video | No: another transcription engine instead of the local one; it prints Whisper-style JSON with word times |
| `WHISPER_VOCABULARY`, `WHISPER_LANGUAGE`, `VOICE_PITCH_RANGE` | analyze-video | No: names and terms for the transcription, default language, pitch range of the voice |
| `CHOICE_PAGE_HOST` | analyze-video, find-video-audio, edit-short-video | No: address the server of the takes, sounds and b-roll pages listens on (default `127.0.0.1`) |
| `CHROME_BIN` | analyze-video, design-reel-cover | No: browser binary if it is not found at the macOS path or in the `PATH` |
| `HYPERFRAMES_CLI`, `PORTRAIT_MATTE_CMD`, `HYPERFRAMES_EXTRACT_CACHE_DIR` | edit-short-video | No: another HyperFrames version (checked with `verify-hyperframes.sh`), another portrait-matte command, the extraction cache folder |
| `BRAND_DIR`, `CONTACT_SHEET_*`, `COMPARE_*` | analyze-video, design-reel-cover | No: brand overrides |

Each skill's `SKILL.md` lists its variables in its "Prerequisites" section.

## Principles

- **The human approves.** Plans, takes, sounds, edits, covers, captions and changes to the project's rules are proposed and approved before anything is rendered, scheduled or written. Nothing is published without explicit approval.
- **Scripts for the exact work, the model for judgment.** Transcription, measurement, rendering and checks run locally and deterministically; the model reads their output and proposes.
- **No invented facts.** No anecdotes, figures or results the user did not provide or a source does not support.

## Changes and license

[`CHANGELOG.md`](CHANGELOG.md) lists what changed in each version. Licensed under the [Apache License 2.0](LICENSE).
