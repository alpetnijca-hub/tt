#!/bin/bash
# Eine animierte Szene: Parallax (Hintergrund zoomt, Vordergrund driftet
# gegenlaeufig), optional Staubpartikel, dazu Korn und Vignette.
# $1=out $2=dauer $3=szene $4=staub(0|1) $5=arbeitsordner [$6=farbkorrektur]
set -e
OUT=$1; D=$2; S=$3; DUST=$4; WORK=$5; GRADE=${6:-null}
CHAIN="[pz]copy[out]"
if [ "$DUST" = "1" ]; then
  CHAIN="[2:v]format=rgba,colorchannelmixer=aa=0.55[d];[pz][d]overlay=x='18*sin(2*PI*t/7)':y='-1920+mod(t*34\,1920)':format=auto[out]"
fi
ffmpeg -hide_banner -loglevel error \
 -loop 1 -t "$D" -i "$WORK/${S}_bg.png" \
 -loop 1 -t "$D" -i "$WORK/${S}_fg.png" \
 -loop 1 -t "$D" -i "$WORK/dust2.png" \
 -filter_complex "
  [0:v]zoompan=z='min(1.0+0.00075*on,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30[bg];
  [1:v]format=rgba,scale=1274:2264[fgs];
  [bg][fgs]overlay=x='-97+26*sin(2*PI*t/($D*1.6))':y='-172-52*t/$D':format=auto[pz];
  $CHAIN;
  [out]$GRADE,eq=saturation=1.14,noise=alls=7:allf=t+u,vignette=PI/5.6,format=yuv420p[v]" \
 -map "[v]" -r 30 -y "$OUT"
