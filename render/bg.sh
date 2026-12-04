#!/bin/bash
# Ein Hintergrund-Segment: animierter Verlauf + Korn + Vignette + langsamer Zoom.
# $1=out $2=dauer $3=c0 $4=c1 $5=typ(linear|radial) $6=y0 $7=speed $8=korn [$9=dawn]
set -e
EQ="null"
VIG="vignette=PI/4.5"
if [ "$9" = "dawn" ]; then
  # Licht geht ueber die Szene auf - fuer Umkehr-/Auflosungsmomente
  EQ="eq=brightness='-0.07+0.10*t/$2':saturation=0.95:eval=frame"
  VIG="vignette=PI/4.2"
fi
ffmpeg -hide_banner -loglevel error -f lavfi \
  -i "gradients=s=1296x2304:c0=$3:c1=$4:type=$5:x0=648:y0=$6:x1=648:y1=2304:speed=$7:d=$2:r=30" \
  -t "$2" -filter_complex \
  "[0:v]zoompan=z='min(1.0+0.00055*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,
   $EQ,noise=alls=$8:allf=t+u,$VIG,format=yuv420p[v]" \
  -map "[v]" -r 30 -y "$1"
