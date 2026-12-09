"""Time every sung word from the vocal stem, and draw karaoke captions from the times.

Two steps, so the times can be corrected by hand between them:

  times  aligns the words of the lyric sheet with a speech model's word times
         (scripts/song-words.py) for their order, then moves each word's start
         onto a rise in the vocal stem's level, since the model starts sung
         words early or smears them. Writes a table, one word a row:
         line number, word, start seconds, key (1 for a key phrase), a mark,
         the line's text on its first word, and the sheet section it sits
         in. With --aligned, a word's start comes from forced alignment
         instead (scripts/align-words.py) wherever the aligner is sure of it,
         and from the stem's rise only where it is not; the aligner is told
         the words, so it places the words sung on from the one before that
         the stem shows no rise for.
  ass    writes an Advanced SubStation file from that table: pages of at
         most twelve words on two lines at the bottom of the frame, a long
         lyric line alone on its page and split at its most even break,
         two short lines of one section sharing one, every word in one of three
         states, still to come grey, being sung yellow, sung white; a key
         word is dim orange still to come and clay orange once reached.
  lines  writes one cue per sung line instead, for a caption track.

Usage:

    python3 scripts/captions.py times <lyrics.md> <words.json> <vocal stem> <out.tsv> [--keys "phrase|phrase"] [--extra "line@seconds"]... [--fixes <fixes.tsv>] [--aligned <aligned.tsv>] [--heard <heard.tsv>]
    python3 scripts/captions.py ass <times.tsv> <out.ass> [--until seconds] [--srt <out.srt>] [--vtt <out.vtt>] [--shown <shown.tsv>]
    python3 scripts/captions.py lines <times.tsv> [--until seconds] [--srt <out.srt>] [--vtt <out.vtt>] [--tags <tags.tsv>] [--cards <closing-card.md> --cards-at seconds --cards-end seconds] [--shown <shown.tsv>]

Burn the file in with ffmpeg: -vf "ass=<out.ass>". --srt and --vtt write the
same pages as plain subtitle cues, each shown and hidden when its page is,
for a track a player turns on. `lines` writes one cue per sung line
instead, each with its own time, for a transcript or a translator; --tags adds
sound cues from a table (start, end, text, why) and --cards the closing cards'
text over the time they are up. <lyrics.md> holds the
sheet as sung in its first fenced block opened with ```text, as
scripts/measure-lyric.py reads it. A word the stem shows no rise for keeps a time
spread between its neighbours, marked "~" in the table's fifth column. A line
sung but not on the sheet is added with --extra and the time the voice starts
it, and is timed from the stem alone.

The aligned table is written by scripts/align-words.py from a first table of
this script's, which gives it each line's rough time: run times once without
--aligned, align, then run times again with it. In the table a start from
the aligner is marked "fa", one it is unsure of and the stem has no rise for
"fa?"; hand fixes are applied last and win over both.

Numbers. A sheet sings numbers spelled out ("three hundred baud") and a
speech model writes them as digits ("300"). Whole numbers written as digits
are matched to their spoken words by this script. Anything else the model
writes differently from the sheet goes in --heard, a table with a header row
and two columns, what the model wrote and the words sung, e.g.
"4.30am<TAB>four thirty a m". --shown puts sung words back the way the
caption should show them: two columns, the words as sung and one shown token
for each, "-" for a word to hide, e.g. "three hundred baud<TAB>300 - baud".

The pages sit in a fixed block at the bottom of the frame, in Avenir Next
with the colours set below. A fixed block can sit over a performer's body or
hands; check the burned-in cut for that before release.
"""
import difflib
import json
import math
import re
import struct
import subprocess
import sys

RATE = 8000
STEP = 0.01                 # seconds per level reading
RISE_DB = 9.0               # a rise of this much over the last 0.15 s is a word starting
VOICED_DB = -32.0           # and the level it must reach
MERGE = 0.12                # rises closer than this are one onset
EARLY = 0.15                # a word may start this much before the model says
LATE = 1.5                  # and this much after
SKIP_ONSET, SKIP_WORD = 0.12, 0.35
EARLY_WEIGHT, LATE_WEIGHT = 1.0, 0.5   # the model starts words early, so lateness costs less
SMEAR = 1.2                 # a word the model glues to the one before and holds this long
SMEAR_LEAD = 0.4            # is expected this long before the model's end for it
SURE = 0.3                  # forced-alignment confidence at which its start is taken over a rise

# What a speech model writes for a word, mapped to the words the sheet sings;
# filled from --heard. Whole numbers in digits are spelled out by spoken().
SUBS = {"am": "a m", "pm": "p m"}

# Sung words shown as written: each sung word's display, "" to hide it; a
# hidden word's time is not used, and the last sung word's punctuation moves
# to the last shown one. Filled from --shown.
DISPLAY = []

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()

PAGE_WORDS = 12             # most words a caption page holds
WRAP_CHARS = 32             # a lyric line longer than this is split over two display lines
PUNCT_BONUS = 12            # characters of imbalance a break after punctuation may cost
LINE_CHARS = 42             # a line-per-cue caption longer than this is shown on two lines
LINE_LEAD = 0.2             # a line-per-cue caption appears this long before its first word
HOLD = 2.5                  # and, with nothing sung soon after, stays this long past its last word

GREY, YELLOW, WHITE = "&H00A0A0A0&", "&H0000E6FF&", "&H00FFFFFF&"
ORANGE_DIM, ORANGE = "&H00406A9A&", "&H00287DE8&"   # BGR: clay orange #E87D28


def norm(word):
    return re.sub(r"[^a-z0-9.']", "", word.lower()).strip(".")


def number_words(n):
    """A whole number under ten thousand as it is said: 65 as sixty five, and
    four digits as a year is, 1983 as nineteen eighty three and 2005 as two
    thousand five. A number sung another way goes in --heard."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10 - 2] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + number_words(n % 100))
    if n % 1000 < 10 and (n % 1000 == 0 or n // 1000 == 2):
        return number_words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + ONES[n % 1000])
    high, low = divmod(n, 100)
    if low == 0:
        return number_words(high) + " hundred"
    return number_words(high) + " " + ("oh " + ONES[low] if low < 10 else number_words(low))


def spoken(word):
    """The sung words for a normalised word: a --heard row first, then a whole number."""
    if word in SUBS:
        return SUBS[word]
    if word.isdigit() and int(word) < 10000:
        return number_words(int(word))
    return word


def read_table(path):
    """Rows of a tab-separated table after its header row, blank rows left out."""
    return [r.split("\t") for r in open(path).read().splitlines()[1:] if r.strip()]


def load_heard(path):
    for row in read_table(path):
        SUBS[norm(row[0])] = row[1].strip().lower()


def load_shown(path):
    for row in read_table(path):
        sung = row[0].strip().lower().split()
        shown = ["" if s == "-" else s for s in row[1].split()]
        if len(sung) != len(shown):
            sys.exit("%s: %r has %d sung words and %d shown" % (path, row[0], len(sung), len(shown)))
        DISPLAY.append((" ".join(sung), shown))


def sheet_lines(lyrics_path):
    """The sheet's sung lines, each with the number of the section it sits in."""
    text = open(lyrics_path).read()
    sheet = re.search(r"```text\n(.*?)```", text, re.S).group(1).strip("\n").split("\n")
    out, part = [], 0
    for raw in sheet:
        if raw.startswith("["):
            part += 1
        elif raw.strip():
            out.append((raw, part))
    return out


def levels(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE),
                          "-f", "s16le", "-"], check=True, capture_output=True).stdout
    count = len(raw) // 2
    samples = struct.unpack("<%dh" % count, raw[:count * 2])
    win = round(STEP * RATE)
    out = []
    for i in range(0, count - win, win):
        chunk = samples[i:i + win]
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk)) / 32768.0
        out.append(20 * math.log10(rms) if rms > 0 else -120.0)
    return out


def onsets(db):
    back = round(0.15 / STEP)
    found = []
    for i in range(back, len(db) - 3):
        if db[i] - min(db[i - back:i]) >= RISE_DB and max(db[i:i + 3]) >= VOICED_DB:
            t = i * STEP
            if found and t - found[-1] < MERGE:
                continue
            found.append(t)
    return found


def assign(expected, cands):
    """Match words to onsets in order, each word near where it is expected."""
    n, m = len(expected), len(cands)
    inf = float("inf")
    cost = [[inf] * (m + 1) for _ in range(n + 1)]
    move = [[None] * (m + 1) for _ in range(n + 1)]
    cost[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            c = cost[i][j]
            if c == inf:
                continue
            if j < m and c + SKIP_ONSET < cost[i][j + 1]:
                cost[i][j + 1], move[i][j + 1] = c + SKIP_ONSET, "o"
            if i < n and c + SKIP_WORD < cost[i + 1][j]:
                cost[i + 1][j], move[i + 1][j] = c + SKIP_WORD, "w"
            if i < n and j < m:
                d = cands[j] - expected[i]
                before_next = i + 1 == n or cands[j] <= expected[i + 1] - 0.05
                if -EARLY <= d <= LATE and before_next:
                    k = c + (d * LATE_WEIGHT if d > 0 else -d * EARLY_WEIGHT)
                    if k < cost[i + 1][j + 1]:
                        cost[i + 1][j + 1], move[i + 1][j + 1] = k, "m"
    got = [None] * n
    i, j = n, m
    while i or j:
        mv = move[i][j]
        if mv == "m":
            got[i - 1] = cands[j - 1]
            i, j = i - 1, j - 1
        elif mv == "w":
            i -= 1
        else:
            j -= 1
    return got


def times(lyrics_path, words_path, stem_path, out_path, keys, extras=(), fixes_path=None, aligned_path=None):
    sheet = sheet_lines(lyrics_path)
    lines = [t for t, _ in sheet]
    section_of = [p for _, p in sheet]
    extra_at = {}
    for text, at in extras:
        extra_at[len(lines)] = at
        lines.append(text)
        section_of.append(max(section_of) + 1)
    lyric = []
    for li, raw in enumerate(lines):
        for w in raw.split():
            if re.search(r"[A-Za-z0-9]", w):
                lyric.append([li, w, None])
    heard = []
    prev_end = None
    for seg in json.load(open(words_path))["segments"]:
        for w in seg.get("words", []):
            n = norm(w["word"])
            parts = spoken(n).split()
            start = w["start"]
            # The model fills a silence by starting a word where the last one
            # ended; such a word is sung near its own end.
            if prev_end is not None and abs(start - prev_end) < 0.005 and w["end"] - start > SMEAR:
                start = w["end"] - SMEAR_LEAD
            span = (w["end"] - start) / max(1, len(parts))
            for k, part in enumerate(parts):
                heard.append((part, start + k * span))
            prev_end = w["end"]
    a = []
    owner = []
    for idx, (li, w, _) in enumerate(lyric):
        for part in spoken(norm(w)).split():
            a.append(part)
            owner.append(idx)
    b = [h[0] for h in heard]
    guess = [None] * len(lyric)
    n_sheet = sum(1 for o in owner if lyric[o][0] not in extra_at)   # extra lines come last
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a[:n_sheet], b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                if guess[owner[i1 + k]] is None:
                    guess[owner[i1 + k]] = heard[j1 + k][1]
        elif tag == "replace":
            # Misheard ("Pushing" for "push it"): the sheet's words share the
            # time the heard words took.
            t0 = heard[j1][1]
            t1 = heard[j2][1] if j2 < len(heard) else heard[j2 - 1][1] + 0.5
            for k in range(i2 - i1):
                if guess[owner[i1 + k]] is None:
                    guess[owner[i1 + k]] = t0 + (t1 - t0) * k / (i2 - i1)
    for i, (li, _, _) in enumerate(lyric):
        if li in extra_at:
            first = min(k for k, row in enumerate(lyric) if row[0] == li)
            guess[i] = extra_at[li] + 0.4 * (i - first)
    known = [i for i, g in enumerate(guess) if g is not None]
    for i in range(len(guess)):
        if guess[i] is None:
            before = [k for k in known if k < i]
            after = [k for k in known if k > i]
            if before and after:
                p, q = before[-1], after[0]
                guess[i] = guess[p] + (guess[q] - guess[p]) * (i - p) / (q - p)
            else:
                guess[i] = guess[before[-1]] if before else guess[after[0]]

    cands = onsets(levels(stem_path))
    starts = [None] * len(lyric)
    used = -1.0                 # a line may only use rises after the last one taken
    for li in range(len(lines)):
        idx = [i for i, row in enumerate(lyric) if row[0] == li]
        if not idx:
            continue
        lo, hi = max(guess[idx[0]] - EARLY, used + MERGE), guess[idx[-1]] + LATE
        local = [c for c in cands if lo <= c <= hi]
        got = assign([guess[i] for i in idx], local)
        for i, g in zip(idx, got):
            starts[i] = g
        taken = [g for g in got if g is not None]
        if taken:
            used = max(taken)
    marks = ["" if s is not None else "~" for s in starts]
    for i in range(len(starts)):
        if starts[i] is None:
            prev = next((starts[k] for k in range(i - 1, -1, -1) if starts[k] is not None), None)
            nxt = next(((k, starts[k]) for k in range(i + 1, len(starts)) if starts[k] is not None), None)
            if prev is not None and nxt is not None and nxt[0] - i <= 3:
                starts[i] = prev + (nxt[1] - prev) / (nxt[0] - i + 1)
            else:
                starts[i] = guess[i]
    if aligned_path:
        aligned = [r.split("\t") for r in open(aligned_path).read().splitlines()[1:]]
        if [(int(a[0]), a[1]) for a in aligned] != [(row[0], row[1]) for row in lyric]:
            sys.exit("%s does not hold the sheet's words in order" % aligned_path)
        for i, a in enumerate(aligned):
            sure = float(a[4]) >= SURE
            if sure or marks[i] == "~":
                starts[i] = float(a[2])
                marks[i] = "fa" if sure else "fa?"
    if fixes_path:
        # Hand readings of the stem, one per row: line, word as on the sheet, start.
        for raw in open(fixes_path).read().splitlines()[1:]:
            f = raw.split("\t")
            hits = [i for i, row in enumerate(lyric) if row[0] == int(f[0]) and row[1] == f[1]]
            if len(hits) != 1:
                sys.exit("fix %r matches %d words" % (raw, len(hits)))
            starts[hits[0]] = float(f[2])
            marks[hits[0]] = "fix"
    for i in range(1, len(starts)):
        if starts[i] <= starts[i - 1]:
            starts[i] = starts[i - 1] + 0.05
            marks[i] = "~"

    key_words = set()
    plain = [re.sub(r"[^a-z0-9']", "", row[1].lower()) for row in lyric]
    for phrase in keys:
        want = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in phrase.split()]
        for i in range(len(plain) - len(want) + 1):
            if plain[i:i + len(want)] == want and len({lyric[i + k][0] for k in range(len(want))}) == 1:
                key_words.update(range(i, i + len(want)))
    with open(out_path, "w") as f:
        f.write("line\tword\tstart\tkey\tmark\ttext\tpart\n")
        seen = set()
        for i, (li, w, _) in enumerate(lyric):
            text = lines[li] if li not in seen else ""
            seen.add(li)
            f.write("%d\t%s\t%.2f\t%d\t%s\t%s\t%d\n" % (li, w, starts[i], 1 if i in key_words else 0, marks[i], text, section_of[li]))
    print("%d lines, %d words, %d from forced alignment, %d of them unsure, %d placed on a rise in the stem, %d spread between neighbours, %d fixed by hand"
          % (len(lines), len(lyric), marks.count("fa") + marks.count("fa?"), marks.count("fa?"), marks.count(""), marks.count("~"), marks.count("fix")))


def clock(t):
    cs = int(round(t * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def esc(word):
    return word.replace("{", "(").replace("}", ")").replace("\\", "/")


def vtt_text(text):
    """WebVTT cue text escapes &, < and >."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stamp(t, mark):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d%s%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, mark, ms % 1000)


def display_lines(tsv_path):
    """Each lyric line's words as shown on screen, numbers written as in DISPLAY."""
    rows = []
    for raw in open(tsv_path).read().splitlines()[1:]:
        f = raw.split("\t")
        rows.append({"line": int(f[0]), "word": f[1], "start": float(f[2]), "key": f[3] == "1", "part": int(f[6])})
    lines = {}
    for r in rows:
        lines.setdefault(r["line"], []).append(r)
    for li, ws in lines.items():
        out, i = [], 0
        while i < len(ws):
            for sung, shown in DISPLAY:
                want = sung.split()
                got = [re.sub(r"[^a-z0-9'-]", "", w["word"].lower()) for w in ws[i:i + len(want)]]
                if got == want:
                    tail = re.sub(r"^.*?([^A-Za-z0-9']*)$", r"\1", ws[i + len(want) - 1]["word"])
                    kept = [dict(w, word=d) for w, d in zip(ws[i:i + len(want)], shown) if d]
                    kept[-1]["word"] += tail
                    out.extend(kept)
                    i += len(want)
                    break
            else:
                out.append(ws[i])
                i += 1
        lines[li] = out
    return lines


def wrap_even(ws, limit):
    """Split a line of words in two at its most even break when it is longer than limit."""
    width = lambda part: sum(len(w["word"]) for w in part) + len(part) - 1
    if width(ws) <= limit or len(ws) < 2:
        return [ws]
    def score(k):
        a, b = width(ws[:k]), width(ws[k:])
        after_mark = ws[k - 1]["word"][-1] in ",;:."
        bonus = PUNCT_BONUS if after_mark and max(a, b) <= limit and min(a, b) >= 8 else 0
        return max(a, b) - bonus
    k = min(range(1, len(ws)), key=score)
    return [ws[:k], ws[k:]]


def card_entries(card_path):
    """The two closing cards' text, each as a list of entries: a role and its
    name joined ("Lyrics: <name>, ..."), a line ending in a comma
    joined to the next, every other line alone."""
    text = open(card_path).read()
    cards = []
    for block in re.findall(r"```text\n(.*?)```", text, re.S)[:2]:
        entries = []
        for group in [g.split("\n") for g in block.strip("\n").split("\n\n")]:
            group = [g for g in group if g.strip()]
            if len(group) == 2 and ":" not in group[0] and not group[0].rstrip().endswith((",", ".", "!", "?")):
                sep = " " if group[1].startswith("by ") else ": "
                entries.append(group[0] + sep + group[1])
                continue
            i = 0
            while i < len(group):
                line = group[i]
                while line.endswith(",") and i + 1 < len(group):
                    i += 1
                    line += " " + group[i]
                entries.append(line)
                i += 1
        cards.append(entries)
    return cards


def line_track(tsv_path, srt_path=None, vtt_path=None, until=None, tags_path=None, card_path=None, cards_at=None, cards_end=None):
    """One cue per sung line, for a transcript or a translation: each cue starts
    LINE_LEAD before the line's first word and lasts until the next line starts,
    or HOLD past its last word when the next is far off; a line longer than
    LINE_CHARS is shown on two lines."""
    lines = display_lines(tsv_path)
    order = sorted(lines, key=lambda li: lines[li][0]["start"])
    cues = []
    for n, li in enumerate(order):
        ws = lines[li]
        start = max(0.0, ws[0]["start"] - LINE_LEAD)
        if cues and start < cues[-1][1]:
            start = cues[-1][1]
        end = ws[-1]["start"] + HOLD
        if n + 1 < len(order):
            nxt = lines[order[n + 1]][0]["start"] - LINE_LEAD
            end = nxt if nxt - ws[-1]["start"] < HOLD + 1.0 else end
        if until is not None:
            end = min(end, until)
        text = "\n".join(" ".join(w["word"] for w in part) for part in wrap_even(ws, LINE_CHARS))
        cues.append((start, end, text))
    if tags_path:
        # Sound cues for the stretches with no sung words, one per row of the
        # tags table: start, end, the text, and why.
        for raw in open(tags_path).read().splitlines()[1:]:
            f = raw.split("\t")
            cues.append((float(f[0]), float(f[1]), f[2]))
    if card_path and cards_at is not None and cards_end is not None:
        # The cards' text, two entries a cue, spread over the time each card is
        # up (half the stretch each), after any sound cue that opens the
        # stretch.
        half = cards_at + (cards_end - cards_at) / 2
        opened = max([c[1] for c in cues if cards_at <= c[0] < half] + [cards_at])
        for entries, (t0, t1) in zip(card_entries(card_path), [(opened, half), (half, cards_end)]):
            pairs = [entries[k:k + 2] for k in range(0, len(entries), 2)]
            step = (t1 - t0) / len(pairs)
            for k, pair in enumerate(pairs):
                cues.append((t0 + k * step, t0 + (k + 1) * step, "\n".join(pair)))
    cues.sort(key=lambda c: c[0])
    if srt_path:
        with open(srt_path, "w") as f:
            for n, (t0, t1, text) in enumerate(cues, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (n, stamp(t0, ","), stamp(t1, ","), text))
        print("%d cues -> %s" % (len(cues), srt_path))
    if vtt_path:
        with open(vtt_path, "w") as f:
            f.write("WEBVTT\n\n")
            for t0, t1, text in cues:
                f.write("%s --> %s\n%s\n\n" % (stamp(t0, "."), stamp(t1, "."), vtt_text(text)))
        print("%d cues -> %s" % (len(cues), vtt_path))


def ass(tsv_path, out_path, until=None, srt_path=None, vtt_path=None):
    lines = display_lines(tsv_path)
    order = sorted(lines)
    # A page holds at most PAGE_WORDS words on two display lines: two short
    # lyric lines of one section share a page, one to a display line; a
    # longer lyric line has a page to itself, wrapped at its most even break.
    def width(ws):
        return sum(len(w["word"]) for w in ws) + len(ws) - 1
    def wrap(ws):
        if width(ws) <= WRAP_CHARS or len(ws) < 2:
            return [ws]
        def score(k):
            a, b = width(ws[:k]), width(ws[k:])
            # A break after punctuation wins unless it leaves a line too
            # long or one too short.
            after_mark = ws[k - 1]["word"][-1] in ",;:."
            bonus = PUNCT_BONUS if after_mark and max(a, b) <= WRAP_CHARS and min(a, b) >= 8 else 0
            return max(a, b) - bonus
        k = min(range(1, len(ws)), key=score)
        return [ws[:k], ws[k:]]
    pages = []
    open_pair = False
    for li in order:
        ws = lines[li]
        if (open_pair and pages[-1][0][0]["part"] == ws[0]["part"]
                and len(pages[-1][0]) + len(ws) <= PAGE_WORDS and width(ws) <= WRAP_CHARS):
            pages[-1].append(ws)
            open_pair = False
            continue
        disp = wrap(ws)
        pages.append(disp)
        open_pair = len(disp) == 1 and width(ws) <= WRAP_CHARS
    events = []
    spans = []
    for pi, page in enumerate(pages):
        words = [w for dl in page for w in dl]
        first = words[0]["start"]
        nxt = pages[pi + 1] if pi + 1 < len(pages) else None
        next_start = nxt[0][0]["start"] if nxt else None
        show = max(0.0, first - 0.35)
        if events and show < events[-1][1]:
            show = events[-1][1]
        last_word = words[-1]["start"]
        hide = last_word + 1.6
        if next_start is not None:
            hide = min(max(hide, last_word + 0.6), next_start - 0.35) if next_start - last_word < 3.0 else hide
        if until is not None:
            hide = min(hide, until)
        spans.append((show, hide, "\n".join(" ".join(w["word"] for w in dl) for dl in page)))
        bounds = [show] + [w["start"] for w in words] + [hide]
        for k in range(len(bounds) - 1):
            t0, t1 = bounds[k], bounds[k + 1]
            if t1 - t0 < 0.01:
                continue
            current = k - 1                     # -1 before the first word
            parts = []
            for dl in page:
                seg = []
                for w in dl:
                    wi = words.index(w)
                    if wi < current:
                        colour = ORANGE if w["key"] else WHITE
                    elif wi == current:
                        colour = ORANGE if w["key"] else YELLOW
                    else:
                        colour = ORANGE_DIM if w["key"] else GREY
                    seg.append("{\\1c%s}%s" % (colour, esc(w["word"])))
                parts.append(" ".join(seg))
            events.append((t0, t1, "\\N".join(parts)))
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 2560
PlayResY: 1440
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lyric,Avenir Next,100,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,-1,0,0,0,100,100,0,0,1,5,3,2,160,160,110,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(out_path, "w") as f:
        f.write(head)
        for t0, t1, text in events:
            f.write("Dialogue: 0,%s,%s,Lyric,,0,0,0,,%s\n" % (clock(t0), clock(t1), text))
    print("%d pages, %d events -> %s" % (len(pages), len(events), out_path))
    if srt_path:
        with open(srt_path, "w") as f:
            for n, (t0, t1, text) in enumerate(spans, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (n, stamp(t0, ","), stamp(t1, ","), text))
        print("%d cues -> %s" % (len(spans), srt_path))
    if vtt_path:
        with open(vtt_path, "w") as f:
            f.write("WEBVTT\n\n")
            for t0, t1, text in spans:
                f.write("%s --> %s\n%s\n\n" % (stamp(t0, "."), stamp(t1, "."), vtt_text(text)))
        print("%d cues -> %s" % (len(spans), vtt_path))


if __name__ == "__main__":
    args = sys.argv[1:]
    for flag, load in (("--heard", load_heard), ("--shown", load_shown)):
        if flag in args:
            k = args.index(flag)
            load(args[k + 1])
            args = args[:k] + args[k + 2:]
    if len(args) >= 5 and args[0] == "times":
        keys, extras = [], []
        fixes = aligned = None
        if "--aligned" in args:
            k = args.index("--aligned")
            aligned = args[k + 1]
            args = args[:k] + args[k + 2:]
        if "--fixes" in args:
            k = args.index("--fixes")
            fixes = args[k + 1]
            args = args[:k] + args[k + 2:]
        while "--extra" in args:
            k = args.index("--extra")
            text, at = args[k + 1].rsplit("@", 1)
            extras.append((text, float(at)))
            args = args[:k] + args[k + 2:]
        if "--keys" in args:
            k = args.index("--keys")
            keys = [p for p in args[k + 1].split("|") if p.strip()]
            args = args[:k] + args[k + 2:]
        times(args[1], args[2], args[3], args[4], keys, extras, fixes, aligned)
    elif len(args) >= 2 and args[0] == "lines":
        opts = {}
        for flag in ("--srt", "--vtt", "--until", "--tags", "--cards", "--cards-at", "--cards-end"):
            if flag in args:
                k = args.index(flag)
                opts[flag] = args[k + 1]
                args = args[:k] + args[k + 2:]
        num = lambda k: float(opts[k]) if k in opts else None
        line_track(args[1], opts.get("--srt"), opts.get("--vtt"), num("--until"), opts.get("--tags"),
                   opts.get("--cards"), num("--cards-at"), num("--cards-end"))
    elif len(args) >= 3 and args[0] == "ass":
        until = srt = vtt = None
        for flag in ("--srt", "--vtt"):
            if flag in args:
                k = args.index(flag)
                if flag == "--srt":
                    srt = args[k + 1]
                else:
                    vtt = args[k + 1]
                args = args[:k] + args[k + 2:]
        if "--until" in args:
            k = args.index("--until")
            until = float(args[k + 1])
            args = args[:k] + args[k + 2:]
        ass(args[1], args[2], until, srt, vtt)
    else:
        sys.exit(__doc__)
