"""Print the level of an audio file in short steps, to place where a voice starts.

Decodes the stretch between two times with ffmpeg and prints the RMS level in
dB for each step, ten steps to a row, each as time:level. A speech model's
word times start some sung words early, by more than a second in places; a
vocal stem's own level shows where the voice comes in. Reverb tails on the
stem of a mixed song sit near -40 dB, so read the rise and not a threshold.

Usage:

    python3 scripts/stem-level.py <audio file> <start seconds> <end seconds> [step seconds]

The step defaults to 0.01 seconds.
"""
import math
import struct
import subprocess
import sys

RATE = 8000


def main(path, start, end, step=0.01):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(end - start), "-i", path,
         "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
        check=True, capture_output=True).stdout
    count = len(raw) // 2
    samples = struct.unpack("<%dh" % count, raw[:count * 2])
    window = max(1, round(step * RATE))
    cells = []
    for i in range(0, count - window + 1, window):
        chunk = samples[i:i + window]
        rms = math.sqrt(sum(v * v for v in chunk) / len(chunk))
        level = round(20 * math.log10(rms / 32768)) if rms else -120
        cells.append("%.2f:%d" % (start + i / RATE, level))
    for i in range(0, len(cells), 10):
        print("  ".join(cells[i:i + 10]))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]),
         float(sys.argv[4]) if len(sys.argv) > 4 else 0.01)
