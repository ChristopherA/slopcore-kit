# The cut, captions and finishing

## Joining takes

Lay the takes on the master song with ffmpeg, from a list kept in the project of each scene's take, its in and out points, and any hold or dissolve, so the cut can be rebuilt. Bring every input to one timebase before `xfade`. Check every join by frame number (`select=eq(n,N)`), not by time: a seek by time lands a frame off and shows the wrong scene.

Read the full mix, not only the vocal stem, before placing the film's last cut. On Four-Thirty AM a closing cut placed on the vocal stem alone fell while the band played at full level, and the person heard the song cut short; the end moved to the song's own end, with the credits under the outro.

## Captions timed to the sung word

Time captions from the lyric sheet and the vocal stem, never from a speech model's word times. On Four-Thirty AM the model started sung words up to 1.4 seconds early, held a word across a silence, and misheard whole stretches ("Pushing" for "push it", "bought" for "baud"). Reading rises in the stem's level by hand missed words sung on from the one before. Forced alignment, which is told the words, fixed both. The steps:

```sh
# 1. An independent hearing, for each word's order and rough time.
uv run --no-project --with openai-whisper python scripts/song-words.py vocals.wav words.json
# 2. A first word table from the sheet, the hearing and the stem's rises.
python3 scripts/captions.py times lyrics.md words.json vocals.wav times.tsv --keys "phrase|phrase" [--heard heard.tsv]
# 3. Forced alignment of the sheet's letters to the stem, line by line.
uv run --no-project --python 3.12 --with torch==2.5.1 --with torchaudio==2.5.1 --with numpy \
    python scripts/align-words.py times.tsv vocals.wav aligned.tsv
# 4. The table again, taking the aligner's starts where it is sure; hand fixes last.
python3 scripts/captions.py times lyrics.md words.json vocals.wav times.tsv --keys "..." --aligned aligned.tsv [--fixes fixes.tsv] [--heard heard.tsv]
# 5. Karaoke captions to burn in, and the same pages as SRT and VTT.
python3 scripts/captions.py ass times.tsv captions.ass --srt pages.srt --vtt pages.vtt [--shown shown.tsv]
ffmpeg -i cut.mp4 -vf "ass=captions.ass" -c:a copy captioned.mp4
# 6. One cue per sung line, for a caption track or a translator.
python3 scripts/captions.py lines times.tsv --srt lines.srt --vtt lines.vtt [--shown shown.tsv]
```

`lyrics.md` holds the sheet as sung in its first ```` ```text ```` block. `--heard` maps what the speech model writes to the sung words where they differ ("4.30am" to "four thirty a m"); whole numbers are spelled out without it. `--shown` puts sung words back the way the caption shows them ("t l s one point oh" as "TLS 1.0"). `--fixes` holds hand readings, one per row (line, word, start), applied last and kept for every later run.

**The check:** a refrain sung more than once should put each word at the same offset in every repeat. On Four-Thirty AM the spread across its four refrains was 0.69 seconds (median) before alignment and 0.13 after.

A karaoke caption page holds about one sung line, 8 to 12 words on two short lines, as "Working as Intended" shows it. Measure a precedent's words per caption, not only its number of lines: Four-Thirty AM copied the two lines, doubled the words, and had to split the pages.

`captions.py` draws a fixed block at the bottom of the frame, words grey before they are sung, yellow as sung, white after, and key phrases in orange. A fixed block can sit over the performer's body or hands, and orange key words are part of what one critic called the scene's sameness. Another maker places captions off the performer by her outline in every frame (`other-makers.md`); this film did not try it.

## Finishing lessons from Four-Thirty AM

Each held on the film's own takes.

- **Time a reaction by the face's first movement,** not the action named, and place it after the word's tail, which rings about half a second past the word. A face stirred a quarter of a second before its eyelids parted, and it took three re-timings to find. A frame-difference measure finds it (crop the face, take each frame's grey difference from the last), though a gentle change such as a slow waking defeats it; read that by eye at tenth-second steps.
- **A take made as footage,** with stillness before the action, can be slowed or held to place the action wherever the song wants it, for nothing.
- **A freeze at a scene's end reads as stopped tape.** Slow the last second of the action with motion interpolation (`minterpolate=mi_mode=mci`) and cut while it still moves.
- **A continuity break at a cut is mended free** by slowing the outgoing action until the incoming take reaches the matching pose, and cutting into the incoming take there. It stays in sync, since only its start is skipped. Passed on Four-Thirty AM as "not a precise professional cut" but fine for slopcore, where a re-roll cost 83 credits.
- **Stills that must line up with a take** are made from the take's own last frame. An image edit that removes people lines up closely enough to dissolve to; edits that relight (day to night) moved the camera every time, so relight by grading instead.
- **Pixel effects read as effects only when slow and stepped.** A block size that changes every frame reads as a transition; held sizes stepping over two to four seconds read as the picture breaking up.
- **A background behind a moving person does not swap cleanly.** A difference matte misses pale skin on white and leaves a phantom band at blurred edges. Make the background a picture and re-roll the scene on it.
- **A logo on moving clothing is tracked, not placed:** optical flow on the fabric from one square-on frame, drawing only on shirt-coloured pixels so hands pass in front.
- **Re-roll a performance, edit a place.** Slowing a startled waking softened its speed but not its raised brows; a re-roll asking for eyes that "open slowly, never suddenly" with "eyebrows level" gave a calm waking first time. Name the unwanted expression as well as the wanted one.
- **A scene with nobody in it can be made from two stills.** Two set pictures made as edits of one another at one framing dissolve into each other without ghosting, so an empty place changing, day draining to night, needs no take; on Four-Thirty AM the person chose it over a bought take of the empty desk.
- **A patch over a fixed flaw stays on, masked by colour** to the pixels that look like what it covers; switched off whenever something passed in front, it let the flaw flicker back.
- **Tool facts.** ffmpeg dropped `-vsync` for `-fps_mode`; a 4:2:0 crop needs even dimensions.

**Checkpoint: the person watches the first cut** and names what is wrong. Change only what they flag. Where a choice is open, render the alternatives from takes already bought and show them rather than describing them: of three endings the person took none, and their reaction named the one the next renders were built on. Check the working title against the whole film here too; Four-Thirty AM's had stopped describing it by the first rough cut.
