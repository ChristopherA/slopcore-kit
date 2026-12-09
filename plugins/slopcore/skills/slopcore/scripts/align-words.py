"""Time every sung word by forced alignment of the lyric sheet to the vocal stem.

Reads a word table written by `scripts/captions.py times` for the words and
their order, and for a first time of each lyric line; cuts the stem to a
window round each line, and aligns the line's letters to the audio with the
MMS forced-alignment model (torchaudio's MMS_FA), a wildcard token at each
end of the window to take up the neighbouring lines. Unlike a speech model's
transcript, the aligner is told the words, so a word sung on from the one
before with no rise in level still gets a start of its own. Writes a table,
one word a row: line, word, start and end seconds, and the aligner's
confidence, 0 to 1.

Usage:

    uv run --no-project --python 3.12 --with torch==2.5.1 --with torchaudio==2.5.1 --with numpy python scripts/align-words.py <times.tsv> <vocal stem> <out.tsv>

The model, about 1.2 GB, is downloaded to ~/.cache/torch/hub on first use.
ffmpeg must be on the PATH.
"""
import re
import subprocess
import sys

import numpy as np
import torch
import torchaudio
from torchaudio.pipelines import MMS_FA as BUNDLE

SR = BUNDLE.sample_rate
BEFORE = 1.0        # a window opens this long before the line's first time
AFTER = 0.6         # and closes this long after the next line's first time
GAP = 0.25          # but never before the previous line's last word plus this


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return torch.from_numpy(np.frombuffer(raw, dtype=np.float32).copy())


def letters(word):
    return re.sub(r"[^a-z']", "", word.lower().replace("-", ""))


def main(tsv_path, stem_path, out_path):
    rows = []
    for raw in open(tsv_path).read().splitlines()[1:]:
        f = raw.split("\t")
        rows.append({"line": int(f[0]), "word": f[1], "start": float(f[2])})
    lines = {}
    for i, r in enumerate(rows):
        lines.setdefault(r["line"], []).append(i)
    order = sorted(lines, key=lambda li: rows[lines[li][0]]["start"])

    audio = load(stem_path)
    total = audio.shape[0] / SR
    model = BUNDLE.get_model(with_star=True)
    model.eval()
    labels = BUNDLE.get_dict(star="*")

    out = [None] * len(rows)
    for k, li in enumerate(order):
        idx = lines[li]
        lo = rows[idx[0]]["start"] - BEFORE
        if k:
            lo = max(lo, rows[lines[order[k - 1]][-1]]["start"] + GAP)
        lo = max(0.0, lo)
        nxt = rows[lines[order[k + 1]][0]]["start"] if k + 1 < len(order) else total
        hi = min(total, max(nxt + AFTER, rows[idx[-1]]["start"] + 1.5))
        wave = audio[int(lo * SR):int(hi * SR)].unsqueeze(0)
        words = [letters(rows[i]["word"]) for i in idx]
        tokens = [labels["*"]] + [labels[c] for w in words for c in w] + [labels["*"]]
        with torch.inference_mode():
            emission, _ = model(wave)
            path, scores = torchaudio.functional.forced_align(
                emission, torch.tensor([tokens], dtype=torch.int32), blank=0)
        spans = torchaudio.functional.merge_tokens(path[0], scores[0].exp())
        spans = spans[1:-1]                     # the two wildcards
        per_frame = wave.shape[1] / emission.shape[1] / SR
        pos = 0
        for i, w in zip(idx, words):
            ws = spans[pos:pos + len(w)]
            pos += len(w)
            conf = sum(s.score * (s.end - s.start) for s in ws) / sum(s.end - s.start for s in ws)
            out[i] = (lo + ws[0].start * per_frame, lo + ws[-1].end * per_frame, conf)
    with open(out_path, "w") as f:
        f.write("line\tword\tstart\tend\tconf\n")
        for r, (s, e, c) in zip(rows, out):
            f.write("%d\t%s\t%.2f\t%.2f\t%.2f\n" % (r["line"], r["word"], s, e, c))
    print("%d lines, %d words aligned -> %s" % (len(order), len(rows), out_path))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
