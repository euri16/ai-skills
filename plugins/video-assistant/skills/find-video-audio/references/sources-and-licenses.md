# Sources and licenses

## Local effects

In `paths.sfxPool/index.json`, store an array of entries like
`{"file":"pack/slide.wav","name":"Slide","tags":["paper","card"],"license":"CC0 1.0","source":"pack page URL"}`.
Search terms match names, tags and license. Keep packs and license evidence outside the repository. Check each pack's terms. Kenney CC0 assets need no credit. The [Sonniss GDC license](https://sonniss.com/gdc-bundle-license/) allows commercial productions without attribution but prohibits redistribution of the sounds and AI training.

## Openverse

Use the [official API](https://api.openverse.org/v1/) with optional client credentials (see CONVENTIONS.md). Budget anonymous requests at 20 per minute and 200 per day, including detail lookups. Respect HTTP 429.

Check the creator, license and version on the returned source page. Skip unverifiable results. Run `python3 scripts/audio-search.py music <uuid> --download <candidates>` (or `sfx`). Keep the adjacent `.license.json` metadata and save the source evidence with it. Copy CC BY credits to the caption and record modifications.

## Register

Two files in `media/audio/`, as the video-assistant plugin's `CONVENTIONS.md` defines them, plus the piece record. Column names are written in the user's language.

`inventory.md` describes the library: one row per file, grouped under a heading per folder. A file enters with its row and leaves with it.

```markdown
## sfx/hits-and-impacts

| File | Duration s | Origin (source, URL, author) | License | Required attribution | Notes |
|---|---|---|---|---|---|
| <file> | 0.24 | Freesound, https://freesound.org/s/<id>/, <author> | CC0 | None | System sound: cut hit A |
```

- Origin: source, page link and author, or synthesis settings.
- License: include the version and restrictions.
- Required attribution: a CC BY file always carries "edited" in it, because preparing a file (trimming, normalizing, looping) modifies it and CC BY requires saying so.
- Notes: what the next piece needs to know about the file: the system role it holds, where the hit or the landing falls inside the file, limits such as "sketch only".

Keep the original receipt beside each candidate.

`log.md` records use: one row each time a piece prepares or uses a file, newest first.

```markdown
| Date | Piece | File | Prepared | Used for | License and credit |
|---|---|---|---|---|---|
| 2026-11-19 | 2026-11-16-<slug> | sfx/hits-and-impacts/<file> | Trimmed, sample peak -3 dBFS | Cut hit at 0.9 s and 12.4 s | CC0, no credit |
```

Each piece's `piece.md` has an Audio section with the files used and the attribution text that must go in the caption.
