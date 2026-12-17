"""Speech detection with Silero VAD (local, ONNX), shared by takes.sh, cuts.py and audit-cuts.py.

Silero tells speech from noise (breaths, mouth clicks, knocks, room noise) and does not depend on the recording
level. Its edges are not usable for cutting: it marks the in point with about 30 ms of error, the out point about 300 ms late and
sometimes misses a soft consonant at the start. That is why here it decides what has to be cut and the energy sets the edge.
Requires: uv run --with silero-vad --with onnxruntime --with numpy
"""
import numpy as np

SR = 16000
_model = None

def _m():
    global _model
    if _model is None:
        from silero_vad import load_silero_vad
        _model = load_silero_vad(onnx=True)
    return _model

def speech_segments(y, min_silence=0.6, min_speech=0.25):
    """Stretches (start, end) in seconds with speech, separated by at least min_silence without speech. y: float32 mono at 16 kHz."""
    from silero_vad import get_speech_timestamps
    ts = get_speech_timestamps(y, _m(), sampling_rate=SR, threshold=0.5, min_silence_duration_ms=int(min_silence * 1000),
                               min_speech_duration_ms=int(min_speech * 1000), speech_pad_ms=0)
    return [(s["start"] / SR, s["end"] / SR) for s in ts]

def speech_prob(y, t):
    """Silero speech probability (32 ms blocks) mapped to the instants t (seconds from the start of y)."""
    import torch
    m = _m(); m.reset_states()
    x = torch.from_numpy(np.pad(y.astype(np.float32), (0, (-len(y)) % 512)))
    p = np.array([float(m(x[k:k + 512], SR)) for k in range(0, len(x), 512)])
    return np.interp(t, (np.arange(len(p)) * 512 + 256) / SR, p)

def voice_edges(y, a, w0, w1, w0e, glued=(False, False), plosive=False, floor=None):
    """Start and end of a take's voice, near Whisper's first (w0, ends at w0e) and last (w1) word.

    Energy in 10 ms windows marks the sound stretches (threshold: 32 dB under the peak and at least 6 dB above the background
    noise). A stretch counts as voice only if Silero hears speech somewhere in it: the consonant attached to the vowel
    comes in whole, and a click or a breath separated by silence stay out. From there each edge follows the sound outward
    until it dies out into the room noise (extend). a: second of the clip where y starts.
    glued: (start, end), true when the take was cut out of continuous speech at that edge ("glued_start" and "glued_end"
    in takes.json). plosive: the last word ends in a plosive consonant. floor: room noise of the whole clip in dB
    (room_noise); without it, the quietest 3 % of y, which is too high when y has almost no silence.
    """
    n = len(y) // 160
    rms = np.sqrt(np.mean(y[: n * 160].reshape(n, 160) ** 2, axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    t = a + np.arange(n) * 0.01
    speech = speech_prob(y, t - a) >= 0.5
    threshold = max(np.percentile(rms, 10) * 10 ** (6 / 20), rms.max() * 10 ** (-32 / 20))
    sound = rms > threshold
    # stretches: 30 ms of continuous sound, and gaps of up to 40 ms do not split them (the consonant stays joined to its vowel)
    on = np.convolve(np.convolve(sound, np.ones(3), "same") >= 3, np.ones(5), "same") > 0
    steps = np.diff(np.r_[0, on.astype(int), 0])
    voice = []
    for i, j in zip(np.flatnonzero(steps == 1), np.flatnonzero(steps == -1) - 1):
        k = i + np.flatnonzero(sound[i:j + 1])                         # the edge is the first and the last block with sound
        if len(k) and speech[i:j + 1].any(): voice.append((k[0], k[-1]))
    # Whisper tends to put the first word at 0.0 when the recording starts while speaking even if the voice arrives later:
    # the in-point window reaches the end of that first word. The first stretch has to reach past the start of the first
    # word and the last one has to start before the end of the last word: the tail of the previous repetition or the
    # start of the next one, said a few tenths away, stay out (and so does a laugh or a comment afterwards)
    ins = [k for k, (i, j) in enumerate(voice) if t[j] >= w0 + 0.05 and t[i] <= max(w0 + 0.2, w0e + 0.3)]
    outs = [k for k, (i, j) in enumerate(voice) if t[i] <= w1 + 0.1 and t[j] >= w1 - 0.3]
    if not ins or not outs: return w0, w1
    k0, k1 = min(ins), max(outs)
    # An edge stretch separated from the sentence by 150 ms of silence and 12 dB quieter than it is a sound before or
    # after (breath, murmur), not part of the sentence: the real start of a word does not sound that quiet or detached
    level = lambda k: np.percentile(db[voice[k][0]:voice[k][1] + 1], 95)
    sentence = max(level(k) for k in range(k0, k1 + 1))
    while k0 < k1 and t[voice[k0 + 1][0]] - t[voice[k0][1]] >= 0.15 and level(k0) < sentence - 12: k0 += 1
    while k1 > k0 and t[voice[k1][0]] - t[voice[k1 - 1][1]] >= 0.15 and level(k1) < sentence - 12: k1 -= 1
    # The threshold above finds the voice reliably but sits 25 to 30 dB over the room noise, while a syllable's attack and
    # its decay (the vowel dying out, a final "s", the release of a final "k") stay audible below it. Follow the energy
    # outward from each edge until it reaches the room noise, so nothing audible is left out.
    if floor is None: floor = np.percentile(db, 3)
    smooth = np.convolve(db, np.ones(3) / 3, "same")
    i0 = extend(db, voice[k0][0], -1, int(0.08 / 0.01), floor)      # an attack is short: a longer rise before it is a breath
    i1 = extend(db, min(voice[k1][1], int(round((w1 + 0.6 - a) / 0.01))), 1, int(0.35 / 0.01), floor)

    # The closure of a plosive is real silence, and what follows it still belongs to the word: a weak last syllable said
    # under the breath, or the release of a final plosive ("pack", "chat"). The level has already reached the room noise
    # at the closure, so a sound that starts within 100 ms past it is looked for: a syllable lasts 60 to 250 ms and Silero
    # hears speech in it (an object being handled or a breath sound alike in level, and Silero does not hear speech
    # there); with a last word that ends in a plosive, a burst of 20 to 80 ms is enough.
    rise = [j for j in range(i1 + 1, min(len(smooth), i1 + 11)) if smooth[j] > max(floor + 12, smooth[i1] + 6)]
    if rise and not glued[1]:
        j0 = rise[0]
        falls = [m for m in range(j0, min(len(smooth), j0 + 30)) if smooth[m] <= floor + 10]
        length = (falls[0] - j0) if falls else 99
        if (plosive and 2 <= length <= 8) or (6 <= length <= 25 and speech[j0:j0 + length].mean() >= 0.5):
            i1 = extend(db, j0 + int(np.argmax(smooth[j0:j0 + length])), 1, 30, floor)

    # A take cut out of continuous speech (the next word follows with no pause, or the previous one leads into it) may have
    # no silence at that edge. If the level does reach the room noise next to Whisper's word boundary, the edge is the silent
    # block closest to that boundary. If it does not, the edge is the joint between the two words: the dip (3 dB or more
    # under its surroundings) closest to the boundary, within 100 ms; a deeper dip further away is the closure of a plosive
    # inside the neighbouring word.
    def joint(w, x0, x1):
        quiet = np.flatnonzero((t >= x0) & (t <= x1) & (smooth <= floor + 10))
        if len(quiet): return int(quiet[np.argmin(np.abs(t[quiet] - w))])
        near = [k for k in np.flatnonzero((t >= w - 0.1) & (t <= w + 0.1)) if 4 <= k < len(smooth) - 5]
        dips = [k for k in near if smooth[k] == smooth[k - 2:k + 3].min() and smooth[k] <= smooth[k - 4:k + 5].max() - 3]
        if dips: return min(dips, key=lambda k: abs(t[k] - w))
        return min(near, key=lambda k: smooth[k]) if near else None
    if glued[1] and (k := joint(w1, w1 - 0.12, w1 + 0.25)) is not None: i1 = k
    if glued[0] and (k := joint(w0, w0 - 0.25, w0 + 0.12)) is not None: i0 = k
    return t[i0], t[i1] + 0.01

def extend(db, i, step, limit, floor):
    """Block where the sound that starts at the edge block i dies out, walking outward (step -1 or 1) up to limit blocks.

    The sound has died out when its level, smoothed over 30 ms, falls to 10 dB over the room noise (floor), or when it
    flattens into steady room tone (less than 2 dB of drop over 80 ms, under 18 dB over the noise: a held vowel or a final
    "s" stays above that). If the level rises 6 dB again before that:
    - after the voice, a rise that falls back within 120 ms is the release of a plosive after its closure, and it belongs
      to the word: the walk goes on;
    - any other rise is another sound (a breath, the next word): the edge is the quietest block before it."""
    smooth = np.convolve(db, np.ones(3) / 3, "same")
    k, low, klow, steps = i, smooth[i], i, 0
    while steps < limit and 0 <= k + step < len(smooth):
        if smooth[k] <= floor + 10: return k
        if steps >= 8 and smooth[k] <= floor + 18 and smooth[k - 8 * step] - smooth[k] < 2: return k - 8 * step
        nxt = k + step
        if smooth[nxt] > low + 6:
            back = [j for j in range(1, 13) if 0 <= nxt + j * step < len(smooth) and smooth[nxt + j * step] <= max(low + 2, floor + 10)]
            if step == 1 and back:
                k, steps = nxt + back[0], steps + 1 + back[0]; low, klow = min(low, smooth[k]), k
                continue
            return klow
        k, steps = nxt, steps + 1
        if smooth[k] < low: low, klow = smooth[k], k
    return k

def room_noise(f):
    """Room noise of a whole clip, in dB: the quietest 3 % of its 10 ms blocks, leaving out digital silence."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = len(y) // 160
    db = 20 * np.log10(np.sqrt(np.mean(y[: n * 160].reshape(n, 160) ** 2, axis=1)) + 1e-9)
    return float(np.percentile(db[db > -100], 3))
