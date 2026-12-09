# Treatment, lyric and song

## The treatment starts from the person

Before drafting anything, interview the person for the material only they have. Ask for the night or the moment that started the idea, in their own words, and keep that capture verbatim and unedited beside the treatment. Then ask for specifics: the first machine they touched, the year, the number on the modem, the person they never asked out, the thing their name is on, what changed in their body or work since. Four-Thirty AM's lyric came from a raw capture of this kind written at 5 AM, and each of its verses is built on facts from it: code on paper tape, a French translation program written for a crush, a 300-baud modem, a name on the TLS 1.0 specification, a beard gone from brown to grey.

Slopcore songs are usually about AI, sung by an AI. A song about a person's life, where the AI is the occasion and not the topic, answers the scene's "inside-baseball" critique and gives the film something no default would produce.

A treatment holds: one idea, one device that carries it through every shot, the arc, who sings to whom, and the one sincere line. The person approves it before a lyric is drafted.

## Rules for the lyric

From the Claudia films' production record at claudia.gallery, where each rule is traced to a rejected draft:

- The topic is plain in the first two lines, and the hook arrives inside ten seconds.
- Spoken or half-sung verse lines run 10 to 13 syllables; sung hook lines 6 to 7. Suno gives each line a slot and stretches or crushes a line that does not fit it.
- Every sung couplet rhymes or shares a vowel on its last word.
- A reference a listener can place in one hearing is sung; the rest go on screen.
- Real numbers, exactly. A specific number makes a line real; put it on screen as well.
- Wry, not cruel, with one sincere turn.
- Ease what the takes stumble on and nothing else: after a round, change only the lines every take tripped over or the sections the person named.
- The whole lyrics field stays under about 3,000 characters.

Keep two sheets: the lyric as sung, with numbers and acronyms spelled out ("three hundred baud", "T L S one point oh") and section cues in square brackets, and the lyric as shown, the way captions will display it. Rewrite around homographs (live, read, lead) rather than respelling them.

## Draft several, measure and score each

Write several drafts and score each before the person chooses. `scripts/measure-lyric.py` counts syllables per line, marks each couplet as a rhyme, a shared vowel or neither, and flags unknown words and homographs. It counts; it does not place stresses on a beat. For that, claudia.gallery's `wiki/toolkit.md`, section 2, describes a scansion score, how well stressed syllables land on the beat; finished Claudia songs score 75 to 84 on it. anabology's "Bliss" was three drafts written in about eight minutes and scored this way, draft 2 kept at 75. The score ranks drafts and is not a target: forcing every stress onto the beat made one draft worse.

**The mistake made on Four-Thirty AM:** its lyric was counted only for syllables. After release, a listener heard the refrain's stresses set up no steady beat, against "Working as Intended" and "Bliss", while crediting Suno's melody. Its refrain lines ran 5, 7, 5, 5, 5 and 4 syllables against the 6 to 7 a hook wants. **How to avoid it:** score drafts for stress on the beat before the lyric checkpoint, and read the hook aloud over a beat. Not every stress belongs on the beat: the Claudia director's note on a lyric forced onto it was "let there be a creative groove". Score to rank drafts, not to straighten every line.

**Checkpoint: the person approves the lyric** before any song credits are spent. The person rewrites and locks lines; you propose.

## The song

Four-Thirty AM used Suno v6 in Custom Mode on the Pro plan, whose terms grant commercial use for songs made while subscribed.

- First round: the chorus or a short test lyric on two or three different styles, so the person chooses a sound before the words are polished.
- The style field names a concrete, odd pairing and the voice for each section, not a list of adjectives. No artist names. The exclude field names the sounds to stay away from.
- Two or three rounds. Keep a takes log: each round's lyric, style, exclusions and verdict.

**Checkpoint: the person picks the take by ear.** A transcript or a description of a take is a note, never the pick: one of the Claudia films was shot twice because a take was chosen from a description. Four-Thirty AM's maker heard about eight versions and chose the one with an '80s feel.

Download the chosen take and its stems. Record the plan in force and the model that made it: the downloaded file names neither, and the release credits need both.
