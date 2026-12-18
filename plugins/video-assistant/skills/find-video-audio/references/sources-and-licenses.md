# Sources and licenses

Sources reviewed on 2026-10-27; the terms of Freesound, myinstants, Pixabay and Mixkit and the pages of Incompetech were read again on 2026-11-20; the licenses of ACE-Step 1.5 were checked on 2026-12-06, the uisfx package on 2026-12-11, and the Mixkit Sound Effects Free License and Mixkit's terms on 2026-12-17. Licenses and terms change, so check them again before relying on a source for something important. Default: free sources with a known license. Record the license and origin of every file.

## With API (the agent can search and download)

| Source | What it has | Access | Licenses | Platforms | Attribution | Risk |
|---|---|---|---|---|---|---|
| uisfx | 78 interface sounds (click, select, toggle, success, error, notification, loading and more) in 12 styles, 936 files in all, synthesized, not recorded | `scripts/uisfx.py`: npm package `uisfx` 0.4.0 pinned and checked against the registry's integrity hash, cached in `~/.cache/uisfx/` (or under `$XDG_CACHE_HOME`); lists by category, style or cue and copies with a `.license.json` receipt | Audio CC0 1.0 (`LICENSE-AUDIO` in the package), code MIT | Any | None (CC0) | Short MP3 files at 64 to 96 kbps, mostly mono: fine for interface moments, not for hero sounds |
| Freesound | SFX, loops, some music | API v2 with token (`FREESOUND_API_KEY`); text search with license, duration and tag filters; the search returns the URL of each high-quality MP3 preview; the original file requires OAuth2. Standard rate: 60 requests per minute and 2,000 per day ([API overview](https://freesound.org/docs/api/overview.html)) | "Creative Commons 0", "Attribution" and "Attribution NonCommercial". `freesound-search.sh` searches CC0 by default, CC BY on request, and never lists or downloads anything else | Any | CC BY: the author in the caption's credit line ("Sounds: <author> on Freesound (CC BY 4.0), edited"); CC0 none | "You can use the Freesound API for free only for non-commercial purposes. To use the Freesound API for commercial purposes, please contact us" ([API terms](https://freesound.org/docs/api/terms_of_use.html)). Whether the user's use is commercial is theirs to judge, and arranging it with Freesound is their responsibility: tell them so the first time the key is used |
| ccMixter | Remix music | Old query API (`lic=by`) | CC BY and CC BY-NC | CC BY only | Credit | Uneven catalog |

## Without API (manual download with receipt, except Incompetech)

| Source | License | Platforms | Attribution | Note |
|---|---|---|---|---|
| Pixabay (music and SFX) | Pixabay Content License: commercial use, no credit | Any | No | Its API covers only images and video, and its [terms](https://pixabay.com/service/terms/) forbid automated collection and bulk copying: the user downloads by hand. The license forbids redistributing the audio on its own (as a pack or library) and using recognizable brands in commercial use. Some authors register their tracks in Content ID: the track page then says "Content ID Registered", and those tracks are discarded because Instagram and YouTube claim them. Uploads by "freesound_community" are Freesound sounds republished under the Pixabay license. Save the page link, the Content ID result with the date it was checked and, for music, the download's license certificate. License reviewed on 2026-10-27 (version of October 20, 2026) |
| Mixkit (SFX) | [Sound Effects Free License](https://mixkit.co/license/#sfxFree): commercial and non-commercial use, including public performance, social media, YouTube, ads, films, TV and radio, video games, CDs and DVDs and presentations; it forbids redistributing a sound on its own (as stock, in a tool or template) and registering it in Content ID or any rights system | Any | No | Good catalog of interface SFX and whooshes. Mixkit's music has a license of its own, not this one: read it before proposing a Mixkit track. Its [terms](https://mixkit.co/terms/) forbid using "scripts or bots to mass download Items": the user downloads by hand |
| Bensound | Free with credit | Any | Yes: "Music: Bensound.com" with the title | Small but clean catalog. Its terms on automated downloading are not verified: the user downloads by hand |
| Incompetech (Kevin MacLeod) | CC BY 4.0 | Any | Yes, at the end of the caption, with the text its [FAQ](https://incompetech.com/music/royalty-free/faq.html) asks for: "<title> Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. https://creativecommons.org/licenses/by/4.0/", saying also that it was edited | Classic stock music, and the one source of this table the agent downloads from: its [page for automated agents](https://incompetech.com/agent-section/) publishes the catalog (`https://incompetech.com/music/royalty-free/pieces.json`, with a `filename` per track) and the folder of the MP3 files, and neither that page nor the FAQ sets a limit on automated downloads. Download one chosen track at a time with `curl -fL "https://incompetech.com/music/royalty-free/mp3-royaltyfree/<filename with spaces as %20>"`, never the catalog in bulk. Useful for energetic beds when there is no Freesound key |
| Uppbeat (free plan) | Free with credit, individuals only, monthly download limit | Social media and YouTube | Yes, text provided by the platform | Manual download by the user |
| YouTube Audio Library | Free for YouTube; outside YouTube it does not say | Shorts safe; the rest, gray area | Per track | Only if the piece is mainly for YouTube |

Attribution texts go in the caption's language, in one line at the end, and say that the files were edited ("Rules" in `SKILL.md`); the formats above show the structure.

## Sources outside the default

**myinstants** (user-uploaded sounds: effects, phrases, clips). Off by default, because this skill promises sounds with a known license and this source has none. Read on 2026-11-20 in its [terms of use](https://www.myinstants.com/en/terms_of_use.html):

- No license is declared for the sounds. The uploader licenses them to the site only, and the site says it is "not responsible for any User Content".
- The site grants "a non-transferable, non-exclusive, revocable, limited license to access the Site solely for your own personal, noncommercial use".
- Users agree not to "generate automated searches, requests, or queries to the Site", so the agent does not query it.
- Much of the catalog is material from films, songs and broadcasts, which can be claimed or muted on the platforms.

Use it only when the user asks for it after being told those four points; the decision and its consequences are theirs, and the user downloads the file by hand. Even then, discard anything that is a fragment of a film, a series, a game or a song, record each file as "origin without declared license" with its link and the author as "unknown (myinstants user)", and prefer an equivalent with a known license when one exists.

**Paid libraries** (Epidemic Sound, Artlist, Soundstripe and similar, and paid generators such as Mubert, Soundraw or ElevenLabs). Outside the default of free sources. Use one only when the user has a license for it and says so; they download the files, and each one is registered with that license.

## What does not work

- In-app libraries (Meta Sound Collection, TikTok Commercial Music Library): they only work with audio added in the app, not with audio burned into the MP4 that is uploaded to every platform the user publishes on. A professional Instagram account also loses commercial music.
- Jamendo: almost all of its music is CC BY-NC or ND, which does not allow sync in a brand video; only a specific CC BY track would.
- Suno and Udio: no public API, ongoing litigation with record labels and changing terms; do not use in production.
- Meta's MusicGen: weights under a non-commercial license.
- BBC Sound Effects: RemArc license, non-commercial and educational use only.

## Local generation

This skill runs a music model only through the command the user sets in `MUSIC_GEN_COMMAND` (contract, prompts and looping in "Local generation" of `music-brief.md`), and runs no SFX model.

- **ACE-Step 1.5** (repository `ace-step/ACE-Step-1.5` on GitHub, weights on Hugging Face): music with control of duration, BPM and key. The official weights are under MIT and the Comfy-Org repackage under Apache 2.0: both allow commercial use and set no conditions on what is generated. Training data provenance is not declared: that is the risk to accept if it is used.
- **Stable Audio Open Small** (Stability Community License, free below 1 M USD in revenue): SFX and loops of up to 11 s from text. Not verified and not operated by this skill; a user who installs it on their own registers its files like any other generated file.

The licenses cover the code and the weights, not the song. Rights over the song itself are a separate question that depends on the country: the US Copyright Office holds that prompts alone do not make a person the author of what a model generates ("Copyright and Artificial Intelligence, Part 2: Copyrightability", January 2025), and in the EU a work is protected only as its author's own intellectual creation (Court of Justice, Infopaq, C-5/08). So no one, the user included, can be assumed to hold rights over a generated song or to have it exclusively. This is not legal advice: a large commercial use (a paid ad, a sponsorship) goes to a lawyer first.

A generated file enters the library like any other: verified, approved by ear and registered with origin "generated locally (<model>)", the prompt and the seed in its inventory row.

## Labeling generated audio

YouTube asks to disclose synthetic content only when it is realistic and prominent; generated background music does not qualify. TikTok and Meta do not require a label for background audio. Recommendation: an optional line in the caption when the music is generated ("Music generated locally with AI").

## Register

Two files in `media/audio/`, as the video-assistant plugin's `CONVENTIONS.md` defines them, plus the piece record. Column names are written in the user's language.

`inventory.md` describes the library: one row per file, grouped under a heading per folder. A file enters with its row and leaves with it.

```markdown
## sfx/hits-and-impacts

| File | Duration s | Origin (source, URL, author) | License | Required attribution | Notes |
|---|---|---|---|---|---|
| <file> | 0.24 | Freesound, https://freesound.org/s/<id>/, <author> | CC0 | None | System sound: cut hit A |
```

- Origin: the source, the page link and the author; "unknown (myinstants user)" when the source does not give one. A Pixabay file adds the Content ID result with its date ("Pixabay, not registered in Content ID according to its page (YYYY-MM-DD)"); a uisfx file is "uisfx 0.4.0 `<style>/<cue>`"; a brand motif sound is "generated with `scripts/<generator>`" with its arguments; a generated song is "generated locally (<model>)" with the prompt and the seed.
- License: with its version (CC0 1.0, CC BY 4.0, CC BY 3.0, Pixabay Content License).
- Required attribution: a CC BY file always carries "edited" in it, because preparing a file (trimming, normalizing, looping) modifies it and CC BY requires saying so.
- Notes: what the next piece needs to know about the file: the system role it holds, where the hit or the landing falls inside the file, limits such as "sketch only".

The receipts stay with the piece as proof of the license: the `.license.json` that `uisfx.py` writes and the page link or license certificate the user saves for a manual download, in `social/<piece>/edit/candidates/`.

`log.md` records use: one row each time a piece prepares or uses a file, newest first.

```markdown
| Date | Piece | File | Prepared | Used for | License and credit |
|---|---|---|---|---|---|
| 2026-11-19 | 2026-11-16-<slug> | sfx/hits-and-impacts/<file> | Trimmed, sample peak -3 dBFS | Cut hit at 0.9 s and 12.4 s | CC0, no credit |
```

Each piece's `piece.md` has an Audio section with the files used and the attribution text that must go in the caption.
