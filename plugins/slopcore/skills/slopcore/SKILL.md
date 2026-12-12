---
name: slopcore
description: >-
  Make one slopcore music video with a person, from their own life: a
  treatment and lyric built on facts only they have, a cast stand-in or
  Claudia used as herself, scenes planned against the song's vocal stem,
  takes reviewed with the person, captions timed by forced alignment, and a
  release that says what is AI-made and what the person did. Claude Code
  works as cinematographer and editor; the person decides at every
  checkpoint and approves every purchase. WHEN: the user wants to make a
  slopcore or AI music video, write a song about their own life for one,
  plan scenes for an AI video tool, time karaoke captions to a sung vocal,
  or release such a video. WHEN NOT: a hit song with no video (BANGER
  covers the song alone); batch content for a feed or streaming royalties.
---

# Slopcore

Slopcore is the scene of short music videos made with AI and made openly as AI work: a song from Suno or a similar model, pictures from video models, an AI character or two, and the seams left showing. This skill is for making ONE such video with a person, about something from their own life, with you as cinematographer and editor. It was drawn from making "Four-Thirty AM" (2026), whose making-of is the README of the repository this skill ships in.

## What the person brings, and what makes it work

The person brings what no model has. Hold the whole production to four things, because together they answer most of what critics say about slopcore (see `references/criticism.md`):

1. **Specificity from their own life.** The lyric is built from facts only they can give: the first computer, the crush, the year, the number. Interview for them before drafting a word. `references/lyric.md`.
2. **A cast, not a likeness.** If the story is about the person, cast a stand-in "just different enough": an invented face of their type, approved still by still, and disclosed. `references/casting.md`.
3. **Claudia as herself, if she appears.** She is an open character with a voice of her own, the personality on the other side of the machine, not a stock singer for any story. `references/casting.md`.
4. **The human decisions are the work.** Every checkpoint below is the person's, and the release says which decisions they took. Never pick for them by ear or by eye.

## The stages and their checkpoints

Each stage ends at a checkpoint the person decides. Do the free work before every paid step, and ask for money only with the amount, what it buys, and what that step rests on that no take has shown yet.

| Stage | What you do | Checkpoint (the person's) |
|---|---|---|
| Treatment | Interview for the story and its specifics; draft one idea, its arc, who sings to whom, one sincere line | Approves the treatment |
| Lyric | Several drafts to the rules in `references/lyric.md`; measure and score each; the person rewrites and locks lines | Approves the lyric before any song credits are spent |
| Song | Write the style and exclude fields; log each round | Picks the take by ear |
| Cast | Pictures of the stand-in, the sets, and the star checked against her canon | Approves every picture a model will be given |
| Scene plan | Map the song from the vocal stem; one scene per line pair; measure every cut | Approves the plan and a spend ceiling |
| First scene | Buy the cheapest scene that shows the star whole; review it in motion | Watches it with sound and says what is wrong |
| Scenes | Buy in batches under an approved cap; review each take | Passes or fails each take |
| Cut | Join takes over the song, captions, closing card | Watches the first cut; names what to change |
| Release | Disclosure, credits from the record, order of exposure | Decides whether and where it is published |

Details by stage: `references/lyric.md` (treatment, lyric, song), `references/casting.md` (the stand-in, Claudia, pictures), `references/scenes.md` (scene plan, takes, review), `references/edit.md` (cuts, captions, finishing), `references/release.md` (disclosure, credits, publishing, cost).

## Standing rules

- **Nothing is bought without a yes for that amount.** Silence is not a yes, and a quote that has lapsed is quoted again. A spending cap covers its batch and nothing after it. Read the balance on the account before asking for a cap: a tally kept by arithmetic was a hundred credits off.
- **The person judges at full size and with sound.** Put the take where they can play it, confirm they can hear it, and ask what they see and hear in their own words before offering a menu.
- **Check before they look.** Hold each picture and take against the written canon and the scene's text item by item, and report every departure as a fault, whatever caused it. A tool's own check and a contact sheet are notes, never a pass.
- **Edit before re-roll when the fix is a place; re-roll when it is a performance.** Offer the free local fix beside any paid re-roll.
- **Keep every take locally.** Hosted services delete takes on a schedule; the copy on disk, with its size and checksum logged, is the one that lasts.
- **Say what you did not check.** A review names what passed, what failed, and what was not looked at.
- **One film, not a feed.** This skill makes a single film for a person who wants to make it. It does not batch-produce or distribute for streaming royalties.

## Scripts

In `scripts/` beside this file. Python 3.9 or later and ffmpeg on the PATH; the two model scripts run under `uv`, which fetches their packages. Each script's own header gives its usage.

| Script | What it does |
|---|---|
| `measure-lyric.py` | Syllables per line, rhyme or shared vowel per pair, unknown words, homographs a singer may misread |
| `stem-level.py` | The vocal stem's level in short steps, to place where a voice starts |
| `cut-gaps.py` | Quiet runs in the vocal stem near planned cuts, and what a second of leader would carry |
| `take-frames.sh` | A labelled sheet of frames across a take, or a dense strip of one action, cropped |
| `song-words.py` | A speech model's independent hearing of the vocal, with word times, for planning only |
| `captions.py` | Word times from the sheet and the stem; karaoke captions (ASS), and SRT/VTT tracks |
| `align-words.py` | Forced alignment of the lyric sheet to the vocal stem, the times captions are cut on |
| `claude-usage.py` | Hours Claude Code worked on the project, prompts typed, and tokens, from its session logs |

## Where else to look

Read these rather than re-deriving what they cover:

- **claudia.gallery**, for Claudia's canon, her use terms, and the production record of the films that started the scene. Every page has a plain-text twin ending `.md`, indexed by `https://claudia.gallery/llms.txt`.
- **The video tool's own agent skill**, for its current API, prices and rules. Read it again on the day you plan, since hosted tools change.
- `references/other-makers.md`, for the other public skills and making-ofs, what each does well, and where they disagree with this one.
