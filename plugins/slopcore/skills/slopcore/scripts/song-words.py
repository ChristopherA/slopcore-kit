"""Transcribe a vocal stem with a time for every word.

Writes the full Whisper result (segments, each with its words and their start
and end times in seconds) as JSON. No prompt is given to the model, so the
transcript is an independent hearing of the take and can be held against the
lyric sheet.

Usage:

    uv run --no-project --with openai-whisper python scripts/song-words.py <audio> <out.json> [model]

<audio> is best a vocal stem; a full mix works less well. [model] defaults to
small.en, read from the Whisper cache in ~/.cache/whisper and downloaded there
if missing. ffmpeg must be on the PATH.

Speech recognition places sung words early, by 0.2 to 1.2 seconds in the
Claudia films' record at claudia.gallery and by up to 1.4 seconds on
Four-Thirty AM, so these times are for planning scenes and are not
tight enough to cut on.
"""
import json
import sys

import whisper


def main(audio, out, model_name="small.en"):
    model = whisper.load_model(model_name)
    result = model.transcribe(
        audio,
        language="en",
        word_timestamps=True,
        condition_on_previous_text=False,
        verbose=False,
    )
    result["audio"] = audio
    result["model"] = model_name
    with open(out, "w") as handle:
        json.dump(result, handle, indent=1)
    words = [w for s in result["segments"] for w in s.get("words", [])]
    print(len(result["segments"]), "segments,", len(words), "words")
    if words:
        print("first word at", round(words[0]["start"], 2), "last word ends", round(words[-1]["end"], 2))


if __name__ == "__main__":
    main(*sys.argv[1:4])
