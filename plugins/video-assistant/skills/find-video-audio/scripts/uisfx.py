#!/usr/bin/env python3
"""Browse and copy uisfx interface sounds (synthesized, not recorded; audio under CC0 1.0, code under MIT).

The npm tarball of the pinned version is downloaded once with curl, checked against the registry's integrity hash
and unpacked (manifest, audio license and sounds only) into $XDG_CACHE_HOME/uisfx/<version>/ (by default
~/.cache/uisfx/<version>/), outside the workspace.

Usage:
  uisfx.py styles
  uisfx.py list [--category <id>] [--style <style>] [--cue <cue>] [--max-sec 1.0]
  uisfx.py copy <style>/<cue> [<style>/<cue> ...] --dir social/<piece>/edit/candidates/sfx

`styles` prints the styles (packs) and the categories. `list` prints the matching sounds with their category,
duration, whether they loop and what each cue is. `copy` copies each MP3 into --dir as uisfx-<style>-<cue>.mp3
and writes uisfx-<style>-<cue>.license.json next to it, the license receipt. Exits 1 if a sound does not exist.
Standard library plus curl (python3 -I, 3.7 or newer).
"""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from datetime import date

VERSION = "0.4.0"
TARBALL = "https://registry.npmjs.org/uisfx/-/uisfx-%s.tgz" % VERSION
INTEGRITY = "sha512-W891N75C09cvpaNeChP+7BiP0Yp5VSbrIcRgZvzpFUT3o/2DxZqROmUcX50oxeyMnY4Hqxu4jEfjndVUpmheEQ=="
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "uisfx", VERSION)
KEEP = ("package/manifest.json", "package/LICENSE-AUDIO", "package/sounds/")
OPTIONS = {"list": ("category", "style", "cue", "max-sec"), "copy": ("dir",), "styles": ()}


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def ensure_cache():
    """Download, verify and unpack the pinned tarball the first time."""
    if os.path.exists(os.path.join(CACHE, "manifest.json")):
        return
    if not shutil.which("curl"):
        die("curl is not installed: this script needs it to download uisfx the first time.")
    os.makedirs(CACHE, exist_ok=True)
    tgz = os.path.join(CACHE, "uisfx.tgz")
    if subprocess.run(["curl", "-sfL", "--max-time", "120", "-o", tgz, TARBALL]).returncode != 0:
        die("Could not download %s (network or registry unavailable)." % TARBALL, 1)
    with open(tgz, "rb") as f:
        digest = "sha512-" + base64.b64encode(hashlib.sha512(f.read()).digest()).decode()
    if digest != INTEGRITY:
        os.remove(tgz)
        die("uisfx %s: the package hash does not match the registry's; it is not used." % VERSION, 1)
    with tarfile.open(tgz, "r:gz") as tar:
        for m in tar.getmembers():
            name = m.name
            if not m.isfile() or ".." in name.split("/") or not name.startswith(KEEP):
                continue
            dest = os.path.join(CACHE, name[len("package/"):])
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with tar.extractfile(m) as src, open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst)
    os.remove(tgz)


def manifest():
    ensure_cache()
    with open(os.path.join(CACHE, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def parse(argv):
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in OPTIONS:
        die(__doc__.strip(), 0 if argv and argv[0] in ("-h", "--help") else 2)
    cmd, rest = argv[0], argv[1:]
    opts, args, i = {}, [], 0
    while i < len(rest):
        if rest[i].startswith("--"):
            key = rest[i][2:]
            if key not in OPTIONS[cmd]:
                die("Unknown option for %s: %s" % (cmd, rest[i]))
            if i + 1 >= len(rest):
                die("%s needs a value." % rest[i])
            opts[key] = rest[i + 1]
            i += 2
        else:
            args.append(rest[i])
            i += 1
    return cmd, opts, args


def main(argv):
    cmd, opts, args = parse(argv)
    if cmd == "copy" and (not opts.get("dir") or not args):
        die("copy needs one or more <style>/<cue> and --dir <folder> (inside the piece, never a temporary folder).")
    max_sec = None
    if opts.get("max-sec"):
        try:
            max_sec = float(opts["max-sec"])
        except ValueError:
            die("--max-sec takes seconds, not \"%s\"." % opts["max-sec"])
    m = manifest()
    cues = {c["name"]: c for c in m["cues"]}
    if cmd == "styles":
        print("| Style | Description | Best for |")
        print("|---|---|---|")
        for p in m["packs"]:
            print("| %s | %s | %s |" % (p["name"], p["description"], p.get("bestFor", "")))
        print("Categories: " + ", ".join(c["id"] for c in m["categories"]))
        return 0
    if cmd == "list":
        rows = [a for a in m["assets"]
                if (not opts.get("category") or a["category"] == opts["category"])
                and (not opts.get("style") or a["pack"] == opts["style"])
                and (not opts.get("cue") or a["cue"] == opts["cue"])
                and (max_sec is None or a["duration"] <= max_sec)]
        print("%d uisfx %s sounds (audio CC0)" % (len(rows), VERSION))
        print("| Sound | Category | Dur. s | Loop | What it is |")
        print("|---|---|---|---|---|")
        for a in rows:
            print("| %s/%s | %s | %.2f | %s | %s |" % (a["pack"], a["cue"], a["category"], a["duration"],
                  "yes" if a.get("loop") else "no", cues.get(a["cue"], {}).get("description", "")))
        return 0
    os.makedirs(opts["dir"], exist_ok=True)
    assets = {"%s/%s" % (a["pack"], a["cue"]): a for a in m["assets"]}
    missing = 0
    for key in args:
        a = assets.get(key)
        if not a:
            print("not found: %s (see the list with 'list')" % key, file=sys.stderr)
            missing = 1
            continue
        base = os.path.join(opts["dir"], "uisfx-%s-%s" % (a["pack"], a["cue"]))
        shutil.copyfile(os.path.join(CACHE, a["files"]["mp3"]["path"]), base + ".mp3")
        receipt = {
            "source": "uisfx %s (npm), %s" % (VERSION, key),
            "page": "https://uisfx.com",
            "repository": "https://github.com/romainsimon/uisfx",
            "package": TARBALL,
            "author": "Yuki Capital (uisfx package)",
            "license": "CC0 1.0 (audio); MIT (code)",
            "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "credit": "None required (CC0)",
            "origin": "synthesized by a deterministic recipe, not recorded",
            "category": a["category"],
            "duration_s": a["duration"],
            "retrieved": date.today().isoformat(),
        }
        with open(base + ".license.json", "w", encoding="utf-8") as f:
            json.dump(receipt, f, ensure_ascii=False, indent=2)
        print("copied: %s.mp3 | %s | %.2f s | CC0" % (base, a["category"], a["duration"]))
    return missing


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
