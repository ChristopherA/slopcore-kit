"""Measure a lyric sheet against the line rules in references/lyric.md.

Prints the lyrics-field size in characters, the syllables in each line of each
section, how each pair of lines ends (RHYME, a shared last vowel, or none), any
word the dictionary does not know, and any word on a list of homographs that a
singing model may pronounce the wrong way.

Usage:

    uv run --no-project --with pronouncing python scripts/measure-lyric.py <file>

<file> is a Markdown file whose first fenced block opened with ```text holds
the sheet as sung (section cues in square brackets, each on its own line), or a
plain text file holding only that sheet.

Syllables and rhymes come from the CMU Pronouncing Dictionary, first listed
pronunciation of each word. Two limits follow. A pair such as cost / lost is
reported as "none" when only a later pronunciation rhymes, so read a "none"
before believing it. And this counts syllables; it does not place words on a
beat, which is what the scansion score described in references/lyric.md
measures.
"""
import re
import sys

import pronouncing

HOMOGRAPHS = {
    "live", "lives", "read", "lead", "wind", "winds", "close", "tear", "tears",
    "present", "minute", "record", "content", "object", "project", "projects",
    "bow", "row", "wound", "bass", "desert", "dove", "sow", "refuse", "produce",
    "resume", "invalid", "polish", "does", "use",
}
LETTER_NAMES = {"M": "em", "K": "kay", "A": "a", "S": "s", "T": "t", "L": "l"}


def phones(word):
    w = re.sub(r"[^a-z']", "", word.lower())
    if not w:
        return None
    found = pronouncing.phones_for_word(w)
    if not found and w.endswith("'s"):
        found = pronouncing.phones_for_word(w[:-2])
    return found[0] if found else None


def is_letter(word):
    return len(word) == 1 and word.isupper()


def syllables(word):
    if is_letter(word):
        return 3 if word == "W" else 1
    p = phones(word)
    return None if p is None else pronouncing.syllable_count(p)


def rhyming_part(word):
    p = phones(LETTER_NAMES.get(word, word) if is_letter(word) else word)
    return pronouncing.rhyming_part(p) if p else None


def last_vowel(word):
    p = phones(LETTER_NAMES.get(word, word) if is_letter(word) else word)
    if not p:
        return None
    vowels = [x for x in p.split() if x[-1].isdigit()]
    return vowels[-1][:-1] if vowels else None


def main(path):
    text = open(path).read()
    fenced = re.search(r"```text\n(.*?)```", text, re.S)
    field = (fenced.group(1) if fenced else text).strip("\n")
    print("field characters:", len(field))

    sections, unknown, flagged = [], set(), set()
    for raw in field.split("\n"):
        if raw.startswith("["):
            sections.append((raw, []))
            continue
        if not raw.strip():
            continue
        if not sections:
            sections.append(("(no section cue)", []))
        words = re.findall(r"[A-Za-z']+", raw)
        count = 0
        for w in words:
            n = syllables(w)
            if n is None:
                unknown.add(w)
                n = 0
            count += n
            if w.lower() in HOMOGRAPHS:
                flagged.add(w.lower())
        sections[-1][1].append((count, words[-1]))

    for cue, lines in sections:
        if not lines:
            continue
        print("\n" + cue)
        print("  syllables:", [n for n, _ in lines])
        for i in range(0, len(lines) - 1, 2):
            a, b = lines[i][1], lines[i + 1][1]
            ra, rb = rhyming_part(a), rhyming_part(b)
            if ra and ra == rb:
                kind = "RHYME"
            elif last_vowel(a) and last_vowel(a) == last_vowel(b):
                kind = "vowel"
            else:
                kind = "none"
            print(f"  {a:>10} / {b:<10} {kind}")

    print("\nunknown words (counted 0):", sorted(unknown))
    print("homograph hits:", sorted(flagged))


if __name__ == "__main__":
    main(sys.argv[1])
