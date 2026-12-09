#!/bin/sh
# Pull labelled frames from a take into one picture, for checking the take
# against the scene's text and the character's canon.
#
# Usage:
#
#   sh scripts/take-frames.sh sheet <take.mp4> <out.jpg> [count]
#   sh scripts/take-frames.sh strip <take.mp4> <out.jpg> <from> <to> [step] [crop]
#
# sheet  <count> frames, 12 unless given, spread evenly over the take.
# strip  one frame every <step> seconds, 0.25 unless given, from <from> to
#        <to>, each cropped first when <crop> is given as w:h:x:y in the
#        take's own pixels.
#
# Both lay the frames out four to a row, each labelled with its time in the
# take. A sheet shows where an action ended; a strip shows how it got there.
# Make a strip of every action the scene's text describes, cropped to whoever
# does it: a man's feet came through his blanket between two frames of a sheet.
#
# Stills cannot show how a take moves or how two takes cut together. Those are
# judged by watching.
set -eu

usage() {
    sed -n '2,20p' "$0" >&2
    exit 2
}

mode="${1:-}"
take="${2:-}"
out="${3:-}"
[ -n "$mode" ] && [ -n "$out" ] || usage
[ -f "$take" ] || { echo "no such take: $take" >&2; exit 2; }

duration=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$take")
crop=""

case "$mode" in
    sheet)
        count="${4:-12}"
        [ "$count" -ge 2 ] || { echo "count must be 2 or more" >&2; exit 2; }
        times=$(awk -v d="$duration" -v n="$count" \
            'BEGIN { for (i = 0; i < n; i++) printf "%.2f\n", 0.1 + (d - 0.2) * i / (n - 1) }')
        ;;
    strip)
        [ $# -ge 5 ] || usage
        from="$4"
        to="$5"
        step="${6:-0.25}"
        crop="${7:-}"
        if ! times=$(awk -v a="$from" -v b="$to" -v s="$step" \
            'BEGIN { if (s <= 0) exit 1; for (t = a; t <= b + 0.0001; t += s) printf "%.2f\n", t }'); then
            echo "step must be greater than 0" >&2
            exit 2
        fi
        ;;
    *)
        usage
        ;;
esac

work=$(mktemp -d "${TMPDIR:-/tmp}/take-frames.XXXXXX")
trap 'rm -rf "$work"' EXIT

n=0
for t in $times; do
    n=$((n + 1))
    filter="scale=640:-2,drawtext=text='$t s':fontsize=26:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=5:x=8:y=8"
    if [ -n "$crop" ]; then
        filter="crop=$crop,$filter"
    fi
    ffmpeg -v error -y -ss "$t" -i "$take" -frames:v 1 -vf "$filter" "$work/f-$(printf '%03d' "$n").png"
done

[ "$n" -ge 1 ] || { echo "no frames in that range" >&2; exit 1; }
rows=$(( (n + 3) / 4 ))
ffmpeg -v error -y -framerate 1 -i "$work/f-%03d.png" -vf "tile=4x$rows" -frames:v 1 -q:v 3 "$out"
echo "$out: $n frames from a take of $duration seconds"
