# slopcore-kit

This repository is more than the story of one video. It is a Claude Code plugin with one skill, `slopcore`, for making your own personal slopcore music video with Claude as your cinematographer and editor, built from what I learned making "Four-Thirty AM", a 3:42 film about waking at 4:30 in the morning dreaming in prompts, released in December 2026. The making-of comes first; [What the skill does](#what-the-skill-does), [Install](#install) and [What is in it](#what-is-in-it) follow it.

Slopcore names the zeitgeist around short music videos made with AI and made openly as AI work. This skill is for one film about something from your own life: you bring the specifics, you decide at every checkpoint, and nothing is bought without your yes.

## The making of Four-Thirty AM

The film: [YouTube](https://youtu.be/pVoazptuiUY). The song, open to remixing: [Suno](https://suno.com/song/664ec1d4-b87a-4b33-a620-30bae86618a5). A version without burned-in captions, the caption files, the song and its stems: [Internet Archive](https://archive.org/details/four-thirty-am-christophera). The release thread: [X](https://x.com/ChristopherA/status/2128226698596614617).

I'd planned to take the holiday week off from AI. Then I woke at 4:30 AM a couple of days before Thanksgiving, dreaming that I was writing a prompt and had to push it before it was lost. I couldn't get back to sleep, so I got up and wrote down everything I could about that feeling, and connected it to my own life of dreaming in code. That raw capture became the treatment and then the lyric. On the ninth day the film was out. I was inspired by Telosapien's "Working as Intended", sung by Claudia, the open character by anabology, and I wanted to see whether that kind of film could carry something personal.

The skill is built on the four things that made it work.

### Specificity from my own life

I chose specifics from my own life to put in the lyric, and they carry it. My first computer at school ran on paper tape; I wrote a French translation program because I had a crush on a French exchange student I never asked out; I went online with a 300-baud modem; my name is on the TLS 1.0 specification; my beard has gone from brown to almost grey, and I never learned Rust. None of that is a default any model would write. Claude (Fable 5.2) helped most with rephrasing and meter, but the facts are mine, and every verse is built on them. The skill starts by interviewing you for yours.

### A cast, not me

I cast my actor not to be specifically me, just different enough. It is a dream, after all. An image model was shown one photograph of me once and asked for a different man of the same type. Every still made straight from my photograph came out too close to my own face, and I had them deleted. Before they went, one of them was used to make a younger man, far enough from me, and his is the face the others follow. The boy was made from him, and the man at sixty-five from the young man and the boy together, so one invented face holds across three ages. I corrected him as we went: hazel eyes, the part on the left, no glasses as a boy, a little more grey and a little stouter at sixty-five. On YouTube I answered yes to the question about altered or synthetic content, since he is made to look like a real person. The skill casts a stand-in the same way, with you approving each still.

### Claudia as herself

Claudia is an open character, made by anabology, that anyone may make work with, and across the scene's films she has become something shared: a voice people recognise.

I don't think she should be used generically as a character in a story, and I wouldn't stray far from who she already is. She is the personality on the other side of the machine. The logline of [CLODYSSEY](https://claudia.gallery/clodyssey/), one of anabology's Claudia films, calls her "Claude's human persona ... the man at the mast is you, scrolling at 3 a.m." In Four-Thirty AM she sings my story to me, in the second person, and at the bridge she asks me to build with her. The skill asks anyone who casts her to use her as herself.

### The human decisions are where the magic is

I made aesthetic decisions and dramatic choices all the way through. One thing I learned: where the human decision-making happens is where the magic is. The project's record holds 89 decisions from the first day to the release. Some of mine:

- I rewrote and locked the lyric, and picked the song by ear from about eight versions, the one with an '80s feel.
- I approved each still of the man before any scene was bought, and threw out the ones too close to my face.
- I watched the first joins and saw a jarring jump wherever two takes of the same person in the same room were cut together. Every such join failed. Claude Code and I redesigned the refrains to alternate Claudia's desk with the man's bedroom, and those passed.
- I changed the ending so the film closes on the old man waking in bed, not on the dream. I'm still not sure whether it ends as a dream or a nightmare.
- The working title, "Brain Dump", no longer described the first rough cut, so I renamed it "Four-Thirty AM".
- The captions were not quite on the words, so I had every word re-timed by forced alignment, which fits the lyric's own words to the sung vocal.
- I passed some scenes "for now", with their known flaws listed, rather than paying to fix every one.

Claude Code did the cinematography and editing with me: scene plans, prompts, cuts in ffmpeg, reflections laid in with OpenCV, and the timing of every sung word. It proposed; I decided. The skill works the same way: it proposes, and stops for your decision at each checkpoint.

### What went wrong, and how to avoid it

**The captions started early.** I first timed them from a speech model's word times, which started sung words up to 1.4 seconds early and misheard whole stretches ("Pushing" for "push it", "bought" for "baud"). *Avoid it:* time captions by forced alignment of the lyric sheet to the vocal stem. Across the four refrains, sung alike, the spread of each word's time fell from 0.69 seconds to 0.13. The skill's `captions.py` and `align-words.py` do this.

**Empty places got filled.** Legwear nobody named came out as jeans; posters carried lettering despite "no text, no logos"; black glass left empty grew a face; a window left as a white blur showed trees. Each was found after it was paid for. *Avoid it:* name every open region in the prompt, as blank or as a picture only, before you ask for a price quote.

**The tool's check passed faults I saw at once.** SLOPCANNON's own check and a twelve-frame contact sheet passed the first take, and I saw three faults in Claudia's look on sight; two were copied from her catalogue picture, which nobody had checked. *Avoid it:* approve every picture a model will be given, and check each take against a written list of the character's features, not a shorthand.

**The refrain had no groove.** The lyric was counted for syllables but never scored for stress on the beat, and after release a listener heard the refrain's stresses set up no steady beat. *Avoid it:* score several drafts for stress on the beat before choosing one. But note that sometimes not putting stress on the beat is the right answer.

**The credit was copied, not checked.** The closing card first said the lyric was "assisted by Claude Opus 5.5", copied from "Working as Intended"; it had been drafted with Fable 5.2. *Avoid it:* credit each model from the session logs.

**An unlisted link went public early.** The archive description linked the YouTube video while it was still unlisted, waiting for my own check. *Avoid it:* publish in the order of exposure, the private check first and the pages that link to it after.

### What it cost

$80 of SLOPCANNON credits for the moving pictures, $20 of Google image credits for the stills and sets, and a year of Suno Pro at $67.20. I'd originally guessed it would be $50 to $60. Claude Code was actually working for 10.4 hours over nine days, across 21 sessions and 169 of my prompts, and read just over a billion tokens, 985 million of them cached context it re-read; it wrote 3.3 million. The skill's `claude-usage.py` measures this for your own project.

### Credits

Lyrics by me, assisted by Claude Fable 5.2. Production and direction by me. Cinematography and editing by Claude Code (Fable 5.2 and Opus 5.5). Vocals and music by Suno v6. Moving pictures by SLOPCANNON on MiniMax Hailuo 3. Stills, sets and the man at three ages by Google Nano Banana 2.1. Editing, titles and reflections with ffmpeg, libass and OpenCV. Caption timing with the Meta MMS aligner (torchaudio). The IMSAI 8080 and Apple II seen in the film are drawn from photographs by Don DeBold (CC BY 2.0) and Sailko (CC BY 3.0). Claudia is an open character by anabology (claudia.gallery); she is fan work about Claude, not affiliated with or endorsed by Anthropic.

Every picture and sound in the film was made with AI.

## What the skill does

The skill is a method more than a set of prompts. It runs a production as stages that each end at a checkpoint you decide: the treatment, the lyric, the song by ear, every picture a model will be given, the scene plan and its spending ceiling, the first scene, each take, the first cut, and the release. Claude interviews, drafts, measures and edits; it proposes, and you decide. It does the free work first and asks before every purchase.

It is also, in part, an answer to slopcore's critics. They call it samey ("orange text, HUD overlays and cuts so fast that nobody holds a shot longer than a goldfish"), hollow, made by nobody, deceptive about what is human, and an insider joke about AI for people who follow AI. The skill takes on the critiques that craft can answer. Specifics from your own life answer sameness and hollowness, and a subject from outside the AI bubble answers the insider joke. Your decisions, made visible in the release, answer "nobody made it". Full disclosure of every tool and model, what you did, what it cost and the agent's own hours answers deception. Four-Thirty AM did not escape all of it: it still uses Claudia and orange key words.

Some critiques craft cannot answer: training without consent, the flood of AI tracks onto streaming services, the energy used, and work lost by musicians and artists. The skill does not claim to answer them. It makes one film, not a feed, does not distribute for streaming royalties, and leaves your stance on the rest for you to state in the release. The critiques and their sources are in `references/criticism.md`.

## Install

In Claude Code:

```
/plugin marketplace add https://github.com/ChristopherA/slopcore-kit.git
/plugin install slopcore@slopcore-kit
```

Then say what you want to make: "I want to make a slopcore video about the night I ..." The skill starts with an interview, not a draft.

The scripts need Python 3.9 or later and ffmpeg. The two that run speech and alignment models (`song-words.py`, `align-words.py`) run under [uv](https://docs.astral.sh/uv/), which fetches their packages; the alignment model is about 1.2 GB on first use. Making the film itself needs a song model (I used Suno Pro, whose paid plan carries commercial rights), a video tool (I used SLOPCANNON at slop.cc), and an image model for stills; each is your own account and your own spend.

## What is in it

```
.claude-plugin/marketplace.json
plugins/slopcore/
  .claude-plugin/plugin.json
  skills/slopcore/
    SKILL.md             the method: four principles, stages, checkpoints, standing rules
    references/
      lyric.md           treatment, lyric rules, scoring drafts, the song
      casting.md         a stand-in for yourself, Claudia as herself, every picture
      scenes.md          the scene plan from the vocal stem, takes and their review
      edit.md            the cut, captions timed by forced alignment, finishing
      release.md         disclosure, credits, cost, order of publishing
      criticism.md       what critics say, and what craft can and cannot answer
      other-makers.md    other slopcore skills and making-ofs, and where they differ
    scripts/
      measure-lyric.py   syllables, rhymes, homographs in a lyric sheet
      stem-level.py      a vocal stem's level, to place where a voice starts
      cut-gaps.py        quiet runs near planned cuts
      take-frames.sh     frame sheets and action strips from a take
      song-words.py      a speech model's hearing of the vocal, for planning
      captions.py        word times, karaoke captions, SRT and VTT tracks
      align-words.py     forced alignment of the lyric to the vocal stem
      claude-usage.py    Claude Code's hours, prompts and tokens on a project
```

## Licence

The scripts and plugin files are under the BSD-2-Clause Plus Patent License (`LICENSE`). The prose, this README, `SKILL.md` and the references, is under Creative Commons Attribution 4.0 International (`LICENSE-CC-BY-4.0.txt`), as the film is.

Make it better. Tell me what you'd change.
