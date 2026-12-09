"""Find where a vocal stem is quiet, to place cuts and a take's leader.

Two modes:

    python3 scripts/cut-gaps.py <stem> cuts <t1,t2,...> [threshold dB]
    python3 scripts/cut-gaps.py <stem> runs <start> <end> [threshold dB] [shortest run s]

"cuts" prints, for each cut time, the quiet run nearest to it within one
second and the loudest 20 ms step in the second before it, which is what a
second of leader in the incoming take would carry. "runs" lists every quiet
run between two times. A step is quiet when its RMS level is under the
threshold, -35 dB by default; reverb tails on a mixed song's vocal stem sit
near -40 dB, so a run is where the voice has stopped, not true silence.
Read a borderline run with scripts/stem-level.py before relying on it.
"""
import math
import struct
import subprocess
import sys

RATE = 8000
STEP = 160  # 20 ms


def load(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
        check=True, capture_output=True).stdout
    count = len(raw) // 2
    return struct.unpack("<%dh" % count, raw[:count * 2])


def level(samples, i):
    seg = samples[i:i + STEP]
    if not seg:
        return -99.0
    power = sum(x * x for x in seg) / len(seg)
    return -99.0 if power == 0 else 10 * math.log10(power / 32768 ** 2)


def run_around(samples, i, threshold):
    a = i
    while a - STEP >= 0 and level(samples, a - STEP) < threshold:
        a -= STEP
    b = i
    while b + STEP < len(samples) and level(samples, b) < threshold:
        b += STEP
    return a / RATE, b / RATE


def cuts(samples, times, threshold):
    for t in times:
        ci = int(t * RATE) // STEP * STEP
        before = max(level(samples, i) for i in range(max(0, ci - RATE), ci, STEP))
        found = None
        for d in range(0, RATE, STEP):
            for i in (ci - d, ci + d):
                if 0 <= i < len(samples) and level(samples, i) < threshold:
                    found = i
                    break
            if found is not None:
                break
        if found is None:
            print(f"cut {t:7.2f}: no step under {threshold} dB within 1 s; "
                  f"loudest in the second before {before:.1f} dB")
            continue
        a, b = run_around(samples, found, threshold)
        print(f"cut {t:7.2f}: quiet {a:7.2f}-{b:7.2f} ({b - a:.2f} s), "
              f"{abs(found / RATE - t):.2f} s from the cut; "
              f"loudest in the second before {before:.1f} dB")


def runs(samples, start, end, threshold, shortest):
    i = int(start * RATE) // STEP * STEP
    stop = int(end * RATE)
    begin = None
    while i < stop:
        quiet = level(samples, i) < threshold
        if quiet and begin is None:
            begin = i
        elif not quiet and begin is not None:
            if (i - begin) / RATE >= shortest:
                print(f"{begin / RATE:7.2f}-{i / RATE:7.2f} ({(i - begin) / RATE:.2f} s)")
            begin = None
        i += STEP
    if begin is not None and (i - begin) / RATE >= shortest:
        print(f"{begin / RATE:7.2f}-{i / RATE:7.2f} ({(i - begin) / RATE:.2f} s)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 3 or args[1] not in ("cuts", "runs"):
        sys.exit(__doc__)
    samples = load(args[0])
    if args[1] == "cuts":
        threshold = float(args[3]) if len(args) > 3 else -35.0
        cuts(samples, [float(x) for x in args[2].split(",")], threshold)
    else:
        threshold = float(args[4]) if len(args) > 4 else -35.0
        shortest = float(args[5]) if len(args) > 5 else 0.25
        runs(samples, float(args[2]), float(args[3]), threshold, shortest)
