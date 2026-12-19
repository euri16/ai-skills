# Sources and licenses

## Local effects

In `paths.sfxPool/index.json`, store an array of entries like
`{"file":"pack/slide.wav","name":"Slide","tags":["paper","card"],"license":"CC0 1.0","source":"pack page URL"}`.
Search terms match names, tags and license. Keep packs and license evidence outside the repository. Check each pack's terms. Kenney CC0 assets need no credit. The [Sonniss GDC license](https://sonniss.com/gdc-bundle-license/) allows commercial productions without attribution but prohibits redistribution of the sounds and AI training.

## Openverse

Use the [official API](https://api.openverse.org/v1/) with optional client credentials (see Credentials below). Budget anonymous requests at 20 per minute and 200 per day, including detail lookups. Respect HTTP 429: `audio-search.py` says when the quota is exhausted and when Openverse rejects the credentials, which need different fixes.

Check the creator, license and version on the returned source page. Skip unverifiable results. Run `python3 scripts/audio-search.py music <uuid> --download <candidates>` (or `sfx`). Keep the adjacent `.license.json` metadata and save the source evidence with it. Copy CC BY credits to the caption and record modifications.

### Credentials

A registered application whose email is verified gets a higher quota than anonymous use. Registering is the user's action, never the agent's: it sends the user's email and a description of their project to Openverse and accepts its terms on their behalf. The agent may prepare the command below; the user runs it, or asks the agent to run it with the name, description and address they give.

1. Register with a name no other Openverse application uses (up to 150 characters), a description of what the project uses Openverse for and a contact email. Save the response straight to a new file outside the workspace, so the secret never shows in the terminal or the chat:

   ```bash
   (umask 077; mkdir -p ~/.local/share/openverse
    curl -sS -X POST -H "Content-Type: application/json" \
      -d '{"name":"<unique name>","description":"<what the project uses Openverse for>","email":"<address>"}' \
      -o ~/.local/share/openverse/credentials.json \
      https://api.openverse.org/v1/auth_tokens/register/)
   ```

   The response holds `client_id` and `client_secret`, and Openverse never shows the secret again. Never write over an existing credentials file: it may hold the only copy of an earlier secret. A failed registration (a name already taken, for example) saves the error instead, so check that the file has both keys without printing it: `python3 -c 'import json, os; print(sorted(json.load(open(os.path.expanduser("~/.local/share/openverse/credentials.json")))))'`.
2. Point the workspace to it: `audio.openverseFile` with the file's path, or `audio.openverseEnv` with the name of a variable that holds the same JSON (see [workspace overrides](../../../CONVENTIONS.md#workspace-overrides)). `audio-search.py` refuses a credentials file inside the workspace.
3. Open the link in the email Openverse sends to that address. It cannot be resent: if it is lost, register another application with another name. Until the email is verified, the application gets the anonymous quota with no error or warning.
4. Check the state with `python3 scripts/audio-search.py credentials` or the `check-setup` skill: both ask for a token and print `anonymous`, `unverified` or `verified`. Openverse answers HTTP 401 `invalid_client` to a wrong id or secret. To read the application's state by hand, call key_info as `https://api.openverse.org/v1/rate_limit/?nocache=<timestamp>` with the bearer token: Cloudflare caches `/v1/rate_limit/` regardless of the token, and without a unique query string it returns an answer stored for another client.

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
