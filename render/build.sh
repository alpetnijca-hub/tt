#!/bin/bash
# Rendert ein Video der Serie: prozedurale Hintergruende + Typografie via libass.
# Keine Footage, keine Personendarstellung - nur Licht, Farbe, Korn und Schrift.
#
#   ./build.sh 01-adam-as
#
# Voraussetzung: ffmpeg mit libass, libharfbuzz, libfribidi (fuer arabische Schrift).
set -e
cd "$(dirname "$0")"
NAME="${1:?Name des Skripts angeben, z.B. 01-adam-as}"
ASS="$NAME.ass"
OUT="../export/$NAME.mp4"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Sternenfeld (einmal, dann als Standbild mit Zoom)
ffmpeg -hide_banner -loglevel error -f lavfi \
  -i "color=c=black:s=1296x2304,format=gray,geq=lum='if(gt(random(1),0.99915),255,0)'" \
  -vf "gblur=sigma=0.8" -frames:v 1 -y "$TMP/stars.png"

star_seg () { # $1=out $2=dauer
  ffmpeg -hide_banner -loglevel error \
    -f lavfi -i "gradients=s=1296x2304:c0=0x02030a:c1=0x0b1020:type=radial:x0=648:y0=800:x1=648:y1=2304:speed=0.006:d=$2:r=30" \
    -loop 1 -i "$TMP/stars.png" -t "$2" -filter_complex \
    "[1:v]format=gbrp[st];[0:v][st]blend=all_mode=screen:shortest=1,
     zoompan=z='min(1.0+0.0005*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,
     noise=alls=5:allf=t+u,vignette=PI/4.5,format=yuv420p[v]" -map "[v]" -r 30 -y "$1"
}

# Szenen. Reihenfolge und Dauer muessen zur .ass-Datei passen (Summe = Videolaenge).
#         out            dauer  c0(dunkel) c1(hell)  typ     y0    speed korn
star_seg "$TMP/s1.mp4"   5.0                                                      # Hook
./bg.sh  "$TMP/s2.mp4"  10.0  0x0d0804 0x3d2611 linear 0    0.010 7              # Erschaffung
./bg.sh  "$TMP/s3.mp4"   9.7  0x04070f 0x2a3c5a linear 0    0.009 6              # Wissen
./bg.sh  "$TMP/s4.mp4"   1.3  0x000000 0x0a0810 radial 1100 0.030 9              # harter Bruch
./bg.sh  "$TMP/s5.mp4"  11.0  0x000000 0x141017 radial 1200 0.022 11             # Iblis
./bg.sh  "$TMP/s6.mp4"  11.0  0x03110b 0x16331e radial 648  0.008 6              # Garten
./bg.sh  "$TMP/s7.mp4"  10.0  0x090502 0x7a5318 linear 0    0.006 6  dawn        # Umkehr
star_seg "$TMP/s8.mp4"   7.0                                                      # Punchline

printf "file '%s'\n" "$TMP"/s{1,2,3,4,5,6,7,8}.mp4 > "$TMP/list.txt"
ffmpeg -hide_banner -loglevel error -f concat -safe 0 -i "$TMP/list.txt" -c copy -y "$TMP/bg.mp4"

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/bg.mp4")
OUTF=$(echo "$DUR - 0.8" | bc)

mkdir -p ../export
ffmpeg -hide_banner -loglevel error -i "$TMP/bg.mp4" \
  -f lavfi -t "$DUR" -i anullsrc=channel_layout=stereo:sample_rate=44100 \
  -filter_complex "[0:v]ass=$ASS,fade=t=in:st=0:d=0.8,fade=t=out:st=$OUTF:d=0.8,format=yuv420p[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 20 -profile:v high -level 4.0 \
  -c:a aac -b:a 128k -shortest -movflags +faststart -r 30 -y "$OUT"

echo "fertig: $OUT  ($DUR s)"
