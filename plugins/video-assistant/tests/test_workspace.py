"""Offline smoke tests. Run python3 -m unittest discover -s tests from the plugin."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[1]
SKILLS = PLUGIN / "skills"
EDIT = SKILLS / "edit-short-video/scripts"


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(os.environ, WORKSPACE_ROOT=temp.name, BUFFER_API_KEY="test",
                        BUFFER_STATE_DIR=str(self.root / ".state"), BUFFER_API_URL="http://127.0.0.1:1")

    def config(self, **groups):
        (self.root / "video-assistant.json").write_text(json.dumps(groups))

    def command(self, *args):
        result = subprocess.run(args, cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_examples(self):
        for doc in ["CONVENTIONS.md", "skills/edit-short-video/references/visual-video.md"]:
            text = (PLUGIN / doc).read_text()
            json.loads(text.split("```json\n", 1)[1].split("```")[0])

    def test_pages(self):
        for custom in (False, True):
            if custom:
                self.config(names={"script.md": "guion.md", "edit": "edicion", "script": "guion",
                                   "script-state.json": "estado.json"})
            script = self.root / ("guion.md" if custom else "script.md")
            script.write_text("# Test\n## Para grabar\n| Clip | Parte | Quién | Frase | Cómo |\n"
                              "|---|---|---|---|---|\n| 01 | Hook | Ana | Hola | Alto |\n"
                              "| 02 | B1 | Tom | Hola Ana | Bajo |\n")
            folder = self.root / ("edicion/guion" if custom else "edit/script")
            for page in ("review-script", "record-script"):
                self.command(sys.executable, SKILLS / f"write-short-video-script/scripts/{page}.py", self.root)
                html = (folder / f"{page}.html").read_text()
                self.assertIn("Hola Ana", html)
                self.assertIn("Tom", html)
                for js in re.findall(r"<script>(.*?)</script>", html, re.S):
                    (self.root / "page.js").write_text(js)
                    self.command("node", "--check", "page.js")
            self.assertIn("estado.json" if custom else "script-state.json", html)
            script.unlink()

    def test_analysis_and_launchers(self):
        self.config(names={"takes.json": "tomas.json", "sentences.json": "frases.json",
                           "choose-takes.html": "elegir.html", "sounds.json": "sonidos.json",
                           "choose-sounds.html": "oir.html"},
                    commands={"chrome": "scripts/chrome", "matte": "tool {video} --out {masks}",
                              "transcribe": "tool {audio}"})
        scripts = SKILLS / "analyze-video/scripts"
        (self.root / "tomas.json").write_text("[]")
        self.command(sys.executable, scripts / "choose-takes.py", ".", ".", ".")
        self.assertTrue((self.root / "elegir.html").exists())
        self.assertEqual((self.root / "frases.json").read_text(), "[]")
        row = dict(clip="01", time="0", moment="One", on_screen="A", spoken="B",
                   purpose="C", options=[dict(file="cue.wav", note="D")])
        (self.root / "cue.wav").touch()
        (self.root / "sonidos.json").write_text(json.dumps([row]))
        self.command(sys.executable, SKILLS / "find-video-audio/scripts/choose-sounds.py", ".")
        self.assertTrue((self.root / "oir.html").exists())
        self.assertEqual(self.command(sys.executable, scripts / "video_context.py", "chrome").strip(),
                         str(self.root / "scripts/chrome"))
        self.env.pop("PORTRAIT_MATTE_CMD", None)
        self.command(sys.executable, "-c", """
import sys
sys.path.insert(0, sys.argv[1])
import video_context as w
assert w.matte_args('a b', 'c') == ['tool', 'a b', '--out', 'c']
assert w.command('transcribe') == 'tool {audio}'
""", scripts)

    def test_brand(self):
        self.config(paths={"fonts": "kit/type.css"}, tokens={"--font-text": "--font-body"})
        (self.root / "kit").mkdir()
        (self.root / "kit/type.css").write_text(":root{--font-body:serif}")
        self.env.pop("BRAND_DIR", None)
        self.command(sys.executable, "-c", """
import http.client, json, runpy, sys, threading
from functools import partial
from pathlib import Path
sys.path.insert(0, sys.argv[1])
page = runpy.run_path(sys.argv[1] + '/serve-choice-page.py')
state = Path('rows.json')
state.write_text('[{"clip":"01","takes":[1],"chosen":"Take 1"}]')
handler = partial(page['Handler'], directory='.', state_file=str(state),
                  fonts_dir=page['find_brand_fonts']('.'))
with page['ThreadingHTTPServer'](('127.0.0.1', 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    client = http.client.HTTPConnection(*server.server_address, timeout=3)
    client.request('GET', '/_brand/fonts/fonts.css')
    css = client.getresponse().read()
    assert b'serif' in css and b'--font-text:var(--font-body)' in css
    client.request('GET', '/state')
    assert json.load(client.getresponse()) == {'01':'Take 1'}
    old = '[{"clip":"01","elegida":"Toma 1"}]'
    state.write_text(old)
    client.request('POST', '/choose', '{"clip":"01","choice":"Take 2"}')
    assert client.getresponse().status >= 400 and state.read_text() == old
    server.shutdown()
""", SKILLS / "analyze-video/scripts")

    def test_visual(self):
        self.config(names={"cut.json": "corte.json"}, paths={"tokens": "kit.css"},
                    tokens={"--font-text": "--font-body"})
        (self.root / "kit.css").write_text(":root{--font-body:serif}")
        (self.root / "music.wav").touch()
        out = self.root / "project"
        spec = {"music": "music.wav", "scenes": [{"text": "A < B"}, {"text": "C", "transition": "side"}]}
        for voiced in (False, True):
            if voiced:
                (out / "voice.wav").touch()
                (out / "corte.json").write_text(json.dumps({"master": "voice.wav", "duration": 5,
                    "segments": [{"words": [{"w": "A", "t0": 0}, {"w": "C", "t0": 3}]}]}))
                spec.update(voice=True, captions=[{"text": "C", "start": 3, "duration": 1}])
                for i, scene in enumerate(spec["scenes"]):
                    scene["word"] = i
            (self.root / "spec.json").write_text(json.dumps(spec))
            self.command(sys.executable, EDIT / "build-visual.py", "spec.json", out)
            self.command(sys.executable, EDIT / "verify-scenes.py", out)
            self.assertIn("A &lt; B", (out / "index.html").read_text())
            self.assertIn("var(--font-body)", (out / "assets/brand.css").read_text())

    def test_schedule(self):
        # Simulate a failed publication so sync writes the record without triggering media cleanup.
        mock = self.root / "mock.mjs"
        mock.write_text("""globalThis.fetch = async () => Response.json({data:{post:{
          id:"abc",status:"error",dueAt:"2026-01-02T12:00:00Z",error:{message:"$& offline"}
        }}});""")
        for custom in (False, True):
            if custom:
                self.config(names={"social": "piezas", "piece.md": "ficha.md"},
                            fields={"Status": "Estado (canal)", "Buffer": "Id", "scheduled": "programado",
                                    "error in Buffer": "fallo"})
            record = self.root / ("piezas/x/ficha.md" if custom else "social/x/piece.md")
            record.parent.mkdir(parents=True)
            status = "Estado (canal): programado" if custom else "Status: scheduled"
            key = "Id" if custom else "Buffer"
            record.write_text(f"# Example\n## Instagram\n- {status} (2026-01-02 12:00, UTC).\n- {key}: abc\n")
            self.command("node", "--import", mock, SKILLS / "schedule-social-piece/scripts/schedule.mjs",
                         "sync", "x", "--write")
            text = record.read_text()
            self.assertIn("Estado (canal): fallo" if custom else "Status: error in Buffer", text)
            self.assertIn("$& offline", text)
