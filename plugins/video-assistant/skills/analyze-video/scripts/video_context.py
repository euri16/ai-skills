"""Workspace overrides. Run from the workspace root or set WORKSPACE_ROOT."""
import json
import os
import re
import shlex
from pathlib import Path
import sys

ROOT = Path(os.environ.get("WORKSPACE_ROOT") or ".").resolve()
FILE = ROOT / "video-assistant.json"
CONFIG = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}


def field(default):
    return CONFIG.get("fields", {}).get(default, default)


def name(default):
    value = CONFIG.get("names", {}).get(default, default)
    if not isinstance(value, str) or value in ("", ".", "..") or Path(value).name != value or any(ord(c) < 32 for c in value):
        raise ValueError(f"{FILE}: invalid name for {default}")
    return value


def check_choices(rows):
    """Never mix two selection formats in a running project."""
    if any({"elegida", "favorita", "cortes", "tomas", "opciones"}.intersection(row) for row in rows):
        raise ValueError("Legacy choices: convert a copy to the plugin schema before editing")


def resource(key, default):
    return ROOT / CONFIG.get("paths", {}).get(key, default)


def fonts():
    if os.getenv("BRAND_DIR"):
        return Path(os.environ["BRAND_DIR"]).resolve() / "assets/fonts/fonts.css"
    return resource("fonts", resource("brand", "brand-guide") / "assets/fonts/fonts.css")


def command(key):
    value = CONFIG.get("commands", {}).get(key, "")
    if value.startswith(("./", "scripts/")):
        return str(ROOT / value)
    return value


def matte_args(video, masks):
    cmd = os.getenv("PORTRAIT_MATTE_CMD") or command("matte")
    if not cmd:
        return []
    args = shlex.split(cmd)
    if "{video}" not in args and "{masks}" not in args:
        return args + [video, masks]
    if "{video}" not in args or "{masks}" not in args:
        raise ValueError("matte needs both {video} and {masks}")
    return [{"{video}": video, "{masks}": masks}.get(arg, arg) for arg in args]


def aliases():
    rules = []
    for role, token in CONFIG.get("tokens", {}).items():
        if not all(re.fullmatch(r"--[a-zA-Z0-9_-]+", t) for t in (role, token)):
            raise ValueError("Expected CSS custom property names")
        if role != token:
            rules.append(f"{role}:var({token});")
    return "\n:root{" + "".join(rules) + "}" if rules else ""


if __name__ == "__main__":
    key = sys.argv[1]
    print(name(sys.argv[2]) if key == "name" else fonts() if key == "fonts" else command(key))
