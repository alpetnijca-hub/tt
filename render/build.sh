#!/bin/bash
# Baut das komplette Video: Stimme, Bild, Untertitel, Ton.
#
#   ./build.sh ../script/adam.json ../prophet_adam_tiktok.mp4
#
# Stimme: Fish Audio, wenn FISH_API_KEY gesetzt ist UND in der
# Skriptdatei eine reference_id steht - sonst das lokale piper-Modell.
# Die Laenge des Videos ergibt sich aus der tatsaechlichen Sprechdauer,
# nicht aus einer Schaetzung.
set -e
cd "$(dirname "$0")"
SCRIPT="${1:-../script/adam.json}"
OUT="${2:-../prophet_adam_tiktok.mp4}"

CH="${CHROME:-}"
for c in /opt/pw-browsers/chromium-*/chrome-linux64/chrome \
         "$(command -v chromium 2>/dev/null)" "$(command -v chromium-browser 2>/dev/null)" \
         "$(command -v google-chrome 2>/dev/null)"; do
  [ -z "$CH" ] && [ -x "$c" ] && CH="$c"
done
[ -n "$CH" ] || { echo "Kein Chromium gefunden. CHROME=/pfad setzen." >&2; exit 1; }

W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
ART="$W/art"; VO="$W/vo"; SFX="$W/sfx"

echo "[1/6] Bildebenen zeichnen"
python3 -I scenes.py "$ART" >/dev/null
for f in "$ART"/*.svg; do
  b=$(basename "$f" .svg)
  case "$b" in rays) SZ="2600,2600";; pattern) SZ="1350,2160";; *) SZ="1080,1920";; esac
  "$CH" --headless --disable-gpu --no-sandbox --hide-scrollbars \
    --default-background-color=00000000 --screenshot="$ART/$b.png" --window-size=$SZ "$f" >/dev/null 2>&1
done

echo "[2/6] Stimme synthetisieren"
python3 -I tts.py "$SCRIPT" "$VO"

echo "[3/6] Untertitel bauen"
python3 -I subs.py "$VO/manifest.json" "$W/subs.ass"

echo "[4/6] Tonspur mischen"
python3 -I sound.py "$VO/manifest.json" "$SFX" "$W/mix.wav"

echo "[5/6] Szenen animieren"
i=0
: > "$W/list.txt"
while read -r name dur; do
  i=$((i+1))
  printf "      %-8s %5.2fs\n" "$name" "$dur"
  python3 -I anim.py "$name" "$dur" "$ART" "$W/s$(printf %02d $i).mp4"
  echo "file '$W/s$(printf %02d $i).mp4'" >> "$W/list.txt"
done < <(python3 -I anim.py plan "$VO/manifest.json")
ffmpeg -nostdin -hide_banner -loglevel error -f concat -safe 0 -i "$W/list.txt" -c copy -y "$W/video.mp4"

echo "[6/6] Endmontage"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/mix.wav")
OUTF=$(echo "$DUR - 0.9" | bc)
ffmpeg -nostdin -hide_banner -loglevel error -i "$W/video.mp4" -i "$W/mix.wav" \
  -loop 1 -t "$DUR" -i "$ART/scrim.png" \
  -filter_complex "[2:v]format=rgba[sc];[0:v][sc]overlay=0:0:format=auto[sv];
                   [sv]ass=$W/subs.ass,fade=t=in:st=0:d=0.7,fade=t=out:st=$OUTF:d=0.9,format=yuv420p[v];
                   [1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -profile:v high -level 4.0 \
  -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart -r 30 -y "$OUT"
# Pruefen, dass das Ergebnis wirklich die volle Laenge hat - ein frueher
# Fehler liess ffmpeg die Szenenliste von stdin schlucken, sodass nur die
# erste Szene im Video landete und die Meldung trotzdem Erfolg behauptete.
VDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
NSC=$(wc -l < "$W/list.txt")
OK=$(echo "define abs(x){if(x<0)return -x;return x} abs($VDUR - $DUR) < 0.5" | bc)
if [ "$OK" != "1" ]; then
  echo "FEHLER: Video $VDUR s, Ton $DUR s - das passt nicht zusammen." >&2
  exit 1
fi
echo "fertig: $OUT"
echo "  Laenge   $VDUR s (Ton $DUR s)"
echo "  Szenen   $NSC"
