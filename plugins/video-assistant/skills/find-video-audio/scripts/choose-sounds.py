#!/usr/bin/env python3
"""Page for the user to listen to and approve a piece's sounds and music before the visual test.

Usage: python3 choose-sounds.py <candidates_dir> ["<title>"]
Reads <candidates_dir>/sounds.json: a list with one row per moment of the layer map, like this:
  {"clip": "03", "time": "1.9 s", "moment": "Price appears", "on_screen": "what happens on screen at that instant",
   "spoken": "the sentence or word the creator says at that instant", "purpose": "what the sound has to convey",
   "favorite": "sfx/till-drawer.wav", "reason": "why it is the pick", "signature": false,
   "options": [{"file": "sfx/till-drawer.wav", "note": "Till drawer with bell, from the library, CC0"}]}
"clip" is a string and unique (the page and the server match rows by it). "on_screen", "spoken" and "purpose" are
required: with them the user judges whether the sound fits. "file" and "favorite" are paths relative to
<candidates_dir>: effects in sfx/, music beds in music/ (a row for the music has "music/<file>" options). Rows with
"signature": true are fixed brand sounds: they are shown to be heard in context, with a single option, and the page
filters the moments into all, to choose and signature.

The page's own texts are the LABELS below, in English. To show the page in the user's language, write
<candidates_dir>/labels.json with the keys to replace (any subset of LABELS, plus "lang" for the page language).
Placeholders in braces ({clip}, {count}...) are filled in by the page.

Writes <candidates_dir>/choose-sounds.html, which inlines analyze-video's assets/preview-base.css (the styles it shares
with the takes and b-roll pages), so the analyze-video skill must be installed next to this one. Serve it with
  python3 <skills>/analyze-video/scripts/serve-choice-page.py <candidates_dir> 8767 sounds.json choose-sounds.html
and every choice is saved automatically as "chosen" in sounds.json. Opened as a file, the page shows the choice in a
box with a "Copy choice" button, for the user to paste in the chat.
The default title is the name of the piece folder (two levels above <candidates_dir>).
"""
import html, json, os, re, sys
from urllib.parse import quote
from pathlib import Path



LABELS = {
    "lang": "en",
    "heading": "Choose sounds",
    "summary": "{moments} moments · {choose} to choose · {signature} signature",
    "intro_title": "How to approve the sounds",
    "intro": "Each moment says what is on screen, what is said and what the sound is for, so you can judge whether it "
             "fits. My pick comes preselected. Listen and change any you are not convinced by; from the local link "
             "every selection saves itself, and the page says \"Saved\" only once the server confirms it is on disk. "
             "The ones marked as signature are the brand's fixed sounds: they are here for you to hear, there is no "
             "need to choose them. The final level relative to the voice is set in the mix and you will hear it in "
             "the review render.",
    "moments": "Moments",
    "jump": "Jump to a moment",
    "filter": "Filter moments",
    "filter_all": "All",
    "filter_choose": "To choose",
    "filter_signature": "Signature",
    "pick": "My pick",
    "signature": "Brand signature",
    "on_screen": "On screen",
    "spoken": "Spoken",
    "purpose": "Purpose",
    "play": "Play {file}",
    "pause": "Pause",
    "replay": "Play {file} again",
    "tap_to_hear": "Tap to hear",
    "play_error": "Could not play",
    "load_error": "Could not load",
    "copy": "Copy choice",
    "copied": "Copied ✓",
    "summary_toggle": "Summary",
    "hide": "Hide",
    "your_choice": "Your choice",
    "connecting": "Connecting…",
    "autosave": "Your choice saves itself when you select",
    "restored": "Autosave on ({count} restored)",
    "saving": "Saving…",
    "saving_clip": "Saving {clip}…",
    "saved": "Saved",
    "saved_clip": "Saved · {clip}: {choice}",
    "not_saved": "Could not save",
    "error_clip": "Could not save {clip}: {reason}",
    "error_pending": "Could not save {clip} ({reason})",
    "network_error": "Network error",
    "no_server": "no connection with the server",
    "retry": "Retry",
    "retry_saving": "Retry saving",
    "banner": "A selection could not be saved on the server.",
    "not_saved_copy": "Could not read the saved choices · use the copy button",
    "offline": "Local file · use \"Copy choice\"",
}

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"): print(__doc__.strip()); sys.exit(0)
if len(sys.argv) < 2: print(__doc__.strip(), file=sys.stderr); sys.exit(2)
HERE = os.path.dirname(os.path.abspath(__file__))
cdir = sys.argv[1]
title = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(os.path.abspath(os.path.join(cdir, "../..")))
STYLES = os.path.join(HERE, "../../analyze-video/assets/preview-base.css")
if not os.path.isfile(STYLES):
    sys.exit("The page's styles are analyze-video's assets/preview-base.css: install the analyze-video skill of the "
             "video-assistant plugin next to this one")

shared = Path(__file__).resolve().parents[2] / "analyze-video/scripts"
if not (shared / "video_context.py").is_file():
    sys.exit("Missing video_context.py: install the analyze-video skill next to this one")
sys.path.insert(0, str(shared))
import video_context as workspace

def load(name, required):
    path = os.path.join(cdir, name)
    if not os.path.exists(path):
        if required: sys.exit(f"Missing {path}")
        return None
    try: return json.load(open(path, encoding="utf-8"))
    except ValueError as e: sys.exit(f"{path} is not valid JSON: {e}")

rows = load(workspace.name("sounds.json"), True)
if not isinstance(rows, list) or not rows: sys.exit("sounds.json has no rows: it must be a list with one row per moment")
workspace.check_choices(rows, "sounds")
labels = dict(LABELS)
custom = load(workspace.name("labels.json"), False)
if custom is not None:
    unknown = sorted(set(custom) - set(LABELS)) if isinstance(custom, dict) else ["(not an object)"]
    if unknown: sys.exit(f"labels.json: unknown keys {', '.join(unknown)}. Valid keys: {', '.join(LABELS)}")
    labels.update({k: str(v) for k, v in custom.items()})
esc = {k: html.escape(v) for k, v in labels.items()}
def fill(key, **values):
    text = labels[key]
    for k, v in values.items(): text = text.replace("{" + k + "}", str(v))
    return html.escape(text)

PLAY = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>'
REPLAY = ('<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>')
sections, nav, seen, n_signature = [], [], set(), 0
for n, f in enumerate(rows, 1):
    clip = f.get("clip") if isinstance(f, dict) else None
    if not isinstance(clip, str) or not clip:
        sys.exit(f"Row {n}: \"clip\" must be a non-empty string (write \"03\", not 3): the server matches rows by it")
    if clip in seen: sys.exit(f"Row {clip}: \"clip\" is repeated")
    seen.add(clip)
    for k in ("time", "moment", "on_screen", "spoken", "purpose"):
        if not f.get(k): sys.exit(f"Row {clip}: missing \"{k}\" (when it plays, what is on screen, what is said and what the sound is for)")
    options = f.get("options") or []
    if not options: sys.exit(f"Row {clip}: no \"options\"")
    files = [o.get("file") for o in options]
    selected = f.get("chosen") or f.get("favorite")
    if f.get("favorite") and f["favorite"] not in files: sys.exit(f"Row {clip}: the favorite {f['favorite']} is not among its options")
    signature = bool(f.get("signature"))
    n_signature += signature
    c = html.escape(clip)
    cards = []
    for o in options:
        a = o.get("file")
        if not a: sys.exit(f"Row {clip}: an option has no \"file\"")
        if os.path.isabs(a) or ".." in a.split("/") or not os.path.isfile(os.path.join(cdir, a)):
            sys.exit(f"Row {clip}: missing {a} (paths are relative to {cdir}: sfx/<file> or music/<file>)")
        checked = a == selected
        note = o.get("note", "")
        cards.append(
            f'<article class="pv-card sound-card{" is-selected" if checked else ""}"><div class="pv-radio-row">'
            f'<label class="pv-radio-label"><input type="radio" name="c{c}" value="{html.escape(a)}"{" checked" if checked else ""}>'
            f'<span class="sound-card__name">{html.escape(a)}</span></label>'
            + (f'<span class="pv-badge pv-badge--fav">{esc["pick"]}</span>' if a == f.get("favorite") and not signature else "")
            + f'</div><div class="sfx-player"><audio src="{html.escape(quote(a, safe="/-_.~"))}" preload="none"></audio>'
            f'<button type="button" class="sfx-btn sfx-btn--play" aria-label="{fill("play", file=a)}">{PLAY}</button>'
            f'<div class="sfx-track"><div class="sfx-bar" role="presentation"><div class="sfx-fill"></div></div>'
            f'<div class="sfx-meta"><span class="sfx-cur">0.0 s</span><span class="sfx-dur">{esc["tap_to_hear"]}</span></div></div>'
            f'<button type="button" class="sfx-btn sfx-btn--replay" aria-label="{fill("replay", file=a)}" title="{fill("replay", file=a)}">{REPLAY}</button>'
            f'</div>' + (f'<p class="sound-card__note">{html.escape(note)}</p>' if note else "") + '</article>')
    use = ('<dl class="sound-ctx">'
           + "".join(f'<div class="sound-ctx__item"><dt class="sound-ctx__k">{esc[k]}</dt><dd class="sound-ctx__v">{html.escape(f[k])}</dd></div>'
                     for k in ("on_screen", "spoken", "purpose"))
           + '</dl>')
    reason = (f'<div class="pv-callout"><div><strong>{esc["pick"]}:</strong> {html.escape(f["reason"])}</div></div>'
              if f.get("reason") else "")
    nav.append(f'<a class="pv-jump__item" href="#clip-{c}" data-jump="{c}"><span class="pv-jump__code">{html.escape(f["time"])}</span>'
               f'<span class="pv-jump__label">{html.escape(f["moment"])}</span><span class="pv-jump__dot" aria-hidden="true"></span></a>')
    sections.append(
        f'<section class="pv-section{" pv-section--signature" if signature else ""}" id="clip-{c}" data-clip="{c}" '
        f'data-signature="{"true" if signature else "false"}"><div class="pv-section__head"><div class="pv-section__title-wrap">'
        f'<div class="pv-section__meta"><span class="pv-badge--clip">{html.escape(f["time"])}</span>'
        + (f'<span class="pv-badge pv-badge--info">{esc["signature"]}</span>' if signature else "")
        + f'</div><h2 class="pv-section__h2">{html.escape(f["moment"])}</h2></div><span class="sec-save" aria-live="polite"></span></div>'
        f'{use}{reason}<div class="sound-grid">{"".join(cards)}</div></section>')

page = open(os.path.join(HERE, "../assets/choose-sounds.html"), encoding="utf-8").read()
values = {"BASE_STYLES": open(STYLES, encoding="utf-8").read(), "TITLE": html.escape(title),
          "SUMMARY": fill("summary", moments=len(rows), choose=len(rows) - n_signature, signature=n_signature),
          "TOTAL": str(len(rows)), "TOTAL_CHOOSE": str(len(rows) - n_signature), "TOTAL_SIGNATURE": str(n_signature),
          "NAVIGATION": "\n".join(nav), "SECTIONS": "\n".join(sections),
          "LABELS_JSON": json.dumps(labels, ensure_ascii=False).replace("</", "<\\/")}
values.update({"L." + k: v for k, v in esc.items()})
PLACEHOLDER = re.compile(r"\{\{([A-Za-z_.]+)\}\}")
missing = sorted(set(PLACEHOLDER.findall(page)) - set(values))
if missing: sys.exit(f"assets/choose-sounds.html has placeholders with no value: {', '.join(missing)}")
page = PLACEHOLDER.sub(lambda m: values[m.group(1)], page)      # one pass: text inside a value is never replaced
out = os.path.join(cdir, workspace.name("choose-sounds.html"))
open(out, "w", encoding="utf-8").write(page)
print(out)
