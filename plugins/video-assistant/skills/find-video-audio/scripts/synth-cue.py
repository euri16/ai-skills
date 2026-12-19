"""Render a dry cut hit or a rising card cue without samples."""
import argparse
import math
import random
import struct
import wave

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("kind", choices=["cut", "card"])
parser.add_argument("output")
parser.add_argument("--hz", type=float, help="Base pitch in Hz")
args = parser.parse_args()
card = args.kind == "card"
hz = args.hz or (420 if card else 95)
duration = .26 if card else .11
noise = random.Random(0)
samples = bytearray()
for i in range(round(48000 * duration)):
    t = i / 48000
    x = t / duration
    phase = hz * (t + .45 * t * x if card else t + .012 * (1 - math.exp(-100 * t)))
    signal = .65 * math.sin(math.tau * phase) + .25 * noise.uniform(-1, 1) * math.exp(-80 * t)
    envelope = min(1, t * 1000) * (1 - x) ** (2 if card else 4)
    samples.extend(struct.pack("<h", round(32767 * signal * envelope)))
with wave.open(args.output, "wb") as stream:
    stream.setparams((1, 2, 48000, 0, "NONE", "NONE"))
    stream.writeframes(samples)
