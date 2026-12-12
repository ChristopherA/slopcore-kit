# Scene plan, takes and review

Four-Thirty AM was made with SLOPCANNON (slop.cc), a hosted service that lip-syncs a character to the song and assembles scenes, on the MiniMax Hailuo 3 video model. The rules below are written for any tool that takes a picture, a prompt and the song's audio for each scene; where one is that tool's, it says so. Read the tool's own agent skill and price page on the day you plan. When the tool's limit shapes the design, read the model's own pages on other hosts before designing around it: in November 2026 SLOPCANNON offered Hailuo 3 with no first frame and no way to continue a take, while the same model on another host did both.

## Map the song from the vocal stem

Take every time from the vocal stem's own level, never from a transcript. On Four-Thirty AM a speech model started sung lines up to 1.4 seconds early, and the video tool moves the singer's mouth from the times it is given. `scripts/song-words.py` gives a first hearing for planning; `scripts/stem-level.py` gives the level in hundredths of a second, which is where a line actually starts. Put no scene boundary inside a word.

One scene per couplet or line pair, 5 to 15 seconds each. For each, write what is seen, literally illustrating the line, and where the singer is. Put the singer's face and the premise on screen in the first seconds, with no slow title card.

**Measure every planned cut** before the layout goes to the person: `scripts/cut-gaps.py <stem> cuts <t1,t2,...>` prints the quiet run nearest each cut and how loud the second before it is. A cut wants a quiet moment, and a dissolve a quiet second before it. On Four-Thirty AM's song the verses ran line into line, and only the intro and a few section ends had a quiet second; a rule drawn from the one stretch with quiet at every cut did not fit the rest. An action the plan places before or after a word is checked against the measured cut as the plan is written.

## Write each scene for the model

- **The performance window.** From a sung line's first word to its last, the singer faces the camera in a medium close-up or closer with the mouth clear. Entrances, reveals, turns and camera moves go before the first word or after the last, and the prompt says so in that order, because the model follows the order of the prose more than the times written.
- **Name a facing and a pace** for every subject, in brackets after the name: `CLAUDIA (toward camera, seated; static)`. Someone moving away is "seen from behind".
- **One readable action per scene**, and two or three camera setups at most.
- **Hold the camera.** A push or zoom the film needs is made in the edit; the one push asked of the tool came hard and cropped her head.
- **No unsung action that has to land on a word.** An action written for a moment landed one to three seconds from it, and a "small" gesture came large and early.
- **No smile while singing.** "Smile" in a sung take drew a toothy grin before she sang; put the joy in her eyes, lips closed until the voice begins.
- **Loud action makes sound,** and the mouth follows that sound; keep it out of a sung line.
- **A voice heard off screen** gets no timed span, and every visible mouth is named closed. A person who must talk while another's voice plays can be framed with the face turned away.
- **A breath belongs to the take that sings the line it leads into.** A cut placed between two words still split her breath from her line, and the take asked to breathe showed her mouth open for two seconds before the cut.
- **An action that crosses a cut is written as one beat**, both scenes' texts side by side, the cut inside the action and the person placed the same either side. A palm raised at the end of one scene and flat on the glass at the start of the next met only after a re-roll and four re-edits.
- **A hand held toward the lens comes out two to three times the size of the face behind it.** A palm pressed to the glass could not be laid into a window whose frame was in shot; keep the frame out, or write the hand beside the face.
- **Two takes of one person in one place do not cut together.** Every same-room join tried on Four-Thirty AM failed on sight: a cut in, a cutaway cropped from a take, one framing. Design the cuts so another place or another person comes between them, as "Working as Intended" does at almost every cut. Two refrains laid out that way passed: four scenes alternating her desk and his bedroom with dissolves of 0.29 to 0.5 seconds, and her desk against his 1983 room with a hard cut.

Before the plan's cost goes to the person, read the tool's rules again that day and take one scene as far as a quote. Four-Thirty AM's plan was approved on claims about the tool that its own pages no longer supported in five places. On SLOPCANNON, run the tool's free `validate-timed-plan.mjs --require-h3-vocals` over each scene's timed plan before quoting it. It reads words, not intent: "nobody sings" fails it as a direction to sing, while "A woman's voice is heard off screen from <time> to the last frame" passed in every off-screen scene it was tried in, and a scene that casts one person by view (close-up, full body) needs a sentence naming who sings.

Read each scene's text against the film as well as its own line: one written from its row unchecked repeated the film's opening room, framing and waking, and another's palm came out far larger than the window earlier scenes had set.

**Checkpoint: the person approves the scene plan and a spend ceiling,** stated as scenes times seconds times the current price.

## The first scene, then the rest

Buy the first scene alone: the cheapest one that shows the star whole. Before the person sees it, check it against every item of the written canon and report each departure. On Four-Thirty AM the tool's own check and a twelve-frame sheet both passed a take in which the person saw three canon faults at once; one had been noticed and explained away as faithful to the picture.

**Checkpoint: the person reviews the first scene.** Put it where they can play it with sound, and confirm they can hear it, before asking anything. Ask what they see and hear, in their own words. If it is wrong, fix the prompt or the pictures, or change route, before paying for the rest.

Then the rest, in batches under a cap the person has approved. Do the free work for all of them first: the times, the pictures, the text and the quotes. A quote can lapse while the person decides; quote again and buy only at the approved amount or less.

## Reviewing a take

In this order, each as a note to the person rather than a verdict:

1. Its checksum against the service's, so you know you have the file they made.
2. `scripts/take-frames.sh sheet <take> <out.jpg>`: a sheet of frames across the take, for where each action ended.
3. `scripts/take-frames.sh strip <take> <out.jpg> <from> <to> [step] [crop]`: a dense strip of every action the scene's text describes, cropped to whoever does it, for how it got there. On Four-Thirty AM a sheet passed a take in which a man's feet came out through his blanket between two frames.
4. The tool's own check, given the scene's text as well as the pictures.
5. The person watches it with sound, joined to its neighbours over the song.

Review in this order of concern: singer and timing, identity and anatomy, the story, continuity into the next scene, camera and background. Keep a known-flaws list for every passed take, each flaw with its fix and its cost, so the person decides which to fix. Update it at every pass, fix and replacement: rows outlived their fixes, and a replacement take was passed without its flaws added.

Keep every take on disk outside git with its size and checksum in a takes log. Hosted services delete takes by rule after a dated notice.
