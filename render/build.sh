#!/bin/bash
# Rendert ein Video der Serie im Flat-Vector-Stil.
#
#   ./build.sh 01-adam-as
#
# Pipeline: scenes.py schreibt SVG-Ebenen -> Chromium rastert sie ->
# anim.sh animiert jede Szene (Parallax, Zoom, Staub, Korn) -> Szenen
# aneinander -> Schleier + Text (libass) -> H.264.
#
# Es gibt bewusst kein Bildmaterial von Menschen: alle Szenen sind
# Landschaft, Licht und Form. Damit kann kein Prophet, Engel oder Iblis
# abgebildet werden - die Regel ist durch die Pipeline erzwungen.
#
# Braucht: ffmpeg (libass, libharfbuzz, libfribidi), python3, Chromium.
set -e
cd "$(dirname "$0")"
NAME="${1:?Name angeben, z.B. 01-adam-as}"
ASS="$NAME.ass"
OUT="../export/$NAME.mp4"

CH="${CHROME:-}"
for c in /opt/pw-browsers/chromium-*/chrome-linux64/chrome \
         "$(command -v chromium 2>/dev/null)" "$(command -v chromium-browser 2>/dev/null)" \
         "$(command -v google-chrome 2>/dev/null)"; do
  [ -z "$CH" ] && [ -x "$c" ] && CH="$c"
done
[ -n "$CH" ] || { echo "Kein Chromium gefunden. CHROME=/pfad/zu/chrome setzen." >&2; exit 1; }

WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
python3 -I scenes.py "$WORK"
cp scrim.svg "$WORK/"

for f in "$WORK"/*.svg; do
  "$CH" --headless --disable-gpu --no-sandbox --hide-scrollbars \
    --default-background-color=00000000 --screenshot="${f%.svg}.png" \
    --window-size=1080,1920 "$f" >/dev/null 2>&1
done
ffmpeg -hide_banner -loglevel error -i "$WORK/dust.png" -filter_complex "[0]split[a][b];[a][b]vstack=2" -y "$WORK/dust2.png"

# Szenenfolge: Datei Dauer Szene Staub [Farbkorrektur]
# Die Summe der Dauern muss zur .ass-Datei passen (hier 65,0 s).
A=./anim.sh
$A "$WORK/a01.mp4"  5.0  01_night  0 "$WORK"
$A "$WORK/a02.mp4" 10.0  02_earth  1 "$WORK"
$A "$WORK/a03.mp4"  9.7  03_sky    0 "$WORK"
$A "$WORK/a04.mp4"  1.3  04_dark   0 "$WORK"
$A "$WORK/a05.mp4" 11.0  04_dark   0 "$WORK"
$A "$WORK/a06.mp4"  3.5  05_garden 0 "$WORK"
$A "$WORK/a07.mp4"  3.5  06_tree   0 "$WORK"
$A "$WORK/a08.mp4"  4.0  02_earth  1 "$WORK" "eq=brightness=-0.14:saturation=0.5"
$A "$WORK/a09.mp4" 10.0  07_dawn   1 "$WORK"
$A "$WORK/a10.mp4"  7.0  01_night  0 "$WORK"

printf "file '%s'\n" "$WORK"/a*.mp4 > "$WORK/list.txt"
ffmpeg -hide_banner -loglevel error -f concat -safe 0 -i "$WORK/list.txt" -c copy -y "$WORK/all.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$WORK/all.mp4")
OUTF=$(echo "$DUR - 0.8" | bc)

mkdir -p ../export
ffmpeg -hide_banner -loglevel error -i "$WORK/all.mp4" \
  -loop 1 -t "$DUR" -i "$WORK/scrim.png" \
  -f lavfi -t "$DUR" -i anullsrc=channel_layout=stereo:sample_rate=44100 \
  -filter_complex "[1:v]format=rgba[sc];[0:v][sc]overlay=0:0:format=auto[s];
    [s]ass=$ASS,fade=t=in:st=0:d=0.8,fade=t=out:st=$OUTF:d=0.8,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 20 -profile:v high -level 4.0 \
  -c:a aac -b:a 128k -shortest -movflags +faststart -r 30 -y "$OUT"
echo "fertig: $OUT  ($DUR s)"
