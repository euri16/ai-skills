"""Speech to text with word times for transcribe.sh, takes.sh and audit-cuts.py, with no paid API.

The backend is chosen by the environment:
- TRANSCRIBE_COMMAND set: that command transcribes, on any system. It is split like a shell command line (no shell runs
  it, so nothing needs escaping) and its arguments may hold these placeholders: {audio} (path of a 16 kHz mono WAV;
  appended as the last argument when no argument has it), {language} (a Whisper language code, or "auto" to detect it)
  and {prompt} (names and terms to spell right; may be empty). It must print JSON on stdout in the shape of Whisper's
  verbose output, times in seconds of that audio:
    {"text": "...", "language": "en", "segments": [{"start": 0.0, "end": 2.1, "text": "...",
      "words": [{"word": "...", "start": 0.0, "end": 0.4, "probability": 0.98}],
      "avg_logprob": -0.2, "no_speech_prob": 0.01, "compression_ratio": 1.3}]}
  "language", "probability", "avg_logprob", "no_speech_prob" and "compression_ratio" are optional (without the last
  three, takes.sh cannot tell invented text by confidence). The words may also come as a top-level "words" list, the
  shape of an OpenAI-compatible /audio/transcriptions endpoint asked for verbose_json with word timestamps: each word
  is then placed in the segment it falls in. Use it to plug in another engine (whisper.cpp, a transcription server).
- Otherwise, on an Apple Silicon Mac: mlx-whisper locally (whisper-large-v3-turbo; the first run downloads about 1.6 GB).
- Otherwise, on any other computer (Linux, Windows, an Intel Mac): faster-whisper locally, on the NVIDIA GPU when there
  is one and on the CPU otherwise (WHISPER_DEVICE=cpu|cuda forces it). The model is WHISPER_MODEL, large-v3-turbo by
  default (about 1.6 GB on the first run); on a slow CPU, small or medium trade some accuracy for speed.

transcribe(audio, language=None, prompt="") takes a file path or a 16 kHz mono float32 array (language None or "auto"
detects it) and returns what mlx-whisper returns: {"text", "language", "segments": [{"start", "end", "text",
"words": [{"word", "start", "end", "probability"}], "avg_logprob", "no_speech_prob", "compression_ratio"}]}.

As a script, `python3 whisper.py --uv-args` prints the `uv run` dependencies the backend needs (numpy, plus mlx-whisper
or faster-whisper for the local ones):
  uv run -q --python 3.11 $(python3 scripts/whisper.py --uv-args) python ...
"""
import json
import os
import platform
import shlex
import subprocess
import sys
import tempfile
import wave
import video_context as workspace


def transcriber():
    return os.getenv("TRANSCRIBE_COMMAND") or workspace.command("transcribe")

SR = 16000
MLX_MODEL = "mlx-community/whisper-large-v3-turbo"


def backend():
    """"command" (TRANSCRIBE_COMMAND), "mlx" (Apple Silicon Mac) or "faster" (faster-whisper, any other computer)."""
    if transcriber().strip():
        return "command"
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return "mlx"
    return "faster"


def _faster(audio, language, prompt):
    """Local faster-whisper, converted to the shape mlx-whisper returns."""
    import ctranslate2
    from faster_whisper import WhisperModel
    device = os.environ.get("WHISPER_DEVICE", "").strip() or ("cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu")
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "").strip() or "large-v3-turbo", device=device,
                         compute_type="float16" if device == "cuda" else "int8")
    segments, info = model.transcribe(audio, language=language, initial_prompt=prompt or None,
                                      condition_on_previous_text=False, word_timestamps=True)
    out = []
    for s in segments:
        out.append({"start": float(s.start), "end": float(s.end), "text": s.text,
                    "words": [{"word": w.word, "start": float(w.start), "end": float(w.end), "probability": float(w.probability)}
                              for w in (s.words or [])],
                    "avg_logprob": s.avg_logprob, "no_speech_prob": s.no_speech_prob, "compression_ratio": s.compression_ratio})
    return {"text": "".join(s["text"] for s in out).strip(), "language": info.language, "segments": out}


def _write_wav(samples, path):
    import numpy as np
    pcm = (np.clip(np.asarray(samples, dtype=np.float32), -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _word(w):
    return {"word": w.get("word", w.get("text", "")), "start": float(w["start"]), "end": float(w["end"]),
            "probability": w.get("probability", 1.0)}


def _normalize(result):
    """The command's JSON in the shape mlx-whisper returns, with each word inside its segment."""
    segments = []
    for s in result.get("segments") or []:
        seg = {"start": float(s["start"]), "end": float(s["end"]), "text": s.get("text", ""),
               "words": [_word(w) for w in s.get("words") or []]}
        for key in ("avg_logprob", "no_speech_prob", "compression_ratio"):
            if key in s:
                seg[key] = s[key]
        segments.append(seg)
    loose = [_word(w) for w in result.get("words") or []]
    if loose and not any(s["words"] for s in segments):
        if not segments:
            segments = [{"start": loose[0]["start"], "end": loose[-1]["end"], "text": result.get("text", ""), "words": []}]
        for w in loose:
            mid = (w["start"] + w["end"]) / 2
            inside = [s for s in segments if s["start"] <= mid <= s["end"]]
            seg = inside[0] if inside else min(segments, key=lambda s: abs((s["start"] + s["end"]) / 2 - mid))
            seg["words"].append(w)
    out = {"text": result.get("text") or " ".join(s["text"].strip() for s in segments), "segments": segments}
    if result.get("language"):
        out["language"] = result["language"]
    return out


def _command(path, language, prompt):
    args = shlex.split(transcriber())
    if not any("{audio}" in a for a in args):
        args.append("{audio}")
    values = {"{audio}": path, "{language}": language or "auto", "{prompt}": prompt}
    for k, v in values.items():
        args = [a.replace(k, v) for a in args]
    done = subprocess.run(args, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"TRANSCRIBE_COMMAND failed ({done.returncode}): {done.stderr.strip()[-500:]}")
    try:
        return _normalize(json.loads(done.stdout))
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
        raise RuntimeError(f"TRANSCRIBE_COMMAND did not print Whisper-style JSON ({e}): {done.stdout.strip()[:300]}")


def transcribe(audio, language=None, prompt=""):
    language = None if language in (None, "", "auto") else language
    b = backend()
    if b == "faster":
        return _faster(audio, language, prompt)
    if b == "mlx":
        import mlx_whisper
        return mlx_whisper.transcribe(audio, path_or_hf_repo=MLX_MODEL, language=language, condition_on_previous_text=False,
                                      word_timestamps=True, initial_prompt=prompt or None)
    if isinstance(audio, str):
        return _command(audio, language, prompt)
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        _write_wav(audio, path)
        return _command(path, language, prompt)
    finally:
        os.unlink(path)


if __name__ == "__main__":
    if sys.argv[1:] != ["--uv-args"]:
        sys.exit(__doc__)
    b = backend()
    print("--with numpy" + {"mlx": " --with mlx-whisper", "faster": " --with faster-whisper"}.get(b, ""))
