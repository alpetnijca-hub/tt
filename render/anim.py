#!/usr/bin/env python3
"""Animiert eine Szene: Muster driftet nahtlos, Lichtstrahlen rotieren,
Goldpartikel steigen, Symbole schweben, der Grund zoomt langsam.

Alle Bewegungen laufen ueber ffmpeg-Ausdruecke in t, also ohne
Einzelbild-Rendering - das bleibt schnell und exakt in der Laenge.
"""
import subprocess, sys, os

W, H, TILE, FPS = 1080, 1920, 270, 30

# Szene -> (Grund, Strahlen-Deckkraft, Muster-Deckkraft, Symbol, Partikel, Sterne, Korrektur)
SCENES = {
 "stars":  ("base_stars",  0.22, 0.18, None,          "motes_a", True,  ""),
 "clay":   ("base_clay",   0.0,  0.22, "sym_clay",    "motes_b", False, ""),
 "light":  ("base_light",  0.55, 0.30, "sym_rosette", "motes_a", False, ""),
 "break":  ("base_brk",    0.0,  0.10, None,          None,      False, ""),
 "iblis":  ("base_iblis",  0.0,  0.12, "sym_shards",  "motes_b", False, "eq=saturation=0.6"),
 "garden": ("base_garden", 0.18, 0.26, "sym_vine",    "motes_a", False, ""),
 "lost":   ("base_lost",   0.0,  0.14, "sym_clay",    None,      False, "eq=brightness=-0.10:saturation=0.35"),
 "dawn":   ("base_dawn",   0.50, 0.20, "sym_arc",     "motes_b", False, ""),
 "stars2": ("base_stars2", 0.22, 0.18, None,          "motes_a", True,  ""),
}

def build(scene, dur, art, out):
    base, ray_a, pat_a, sym, mote, starfield, grade = SCENES[scene]
    ins, fc, n = [], [], 0

    def add(path):
        nonlocal n
        ins.extend(["-loop", "1", "-t", str(dur), "-i", os.path.join(art, path)])
        n += 1
        return n - 1

    i_base = add(base + ".png")
    fc.append(f"[{i_base}:v]zoompan=z='min(1.0+0.0006*on,1.09)':x='iw/2-(iw/zoom/2)':"
              f"y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[cur]")

    if ray_a > 0:                      # Lichtstrahlen, langsam drehend
        i = add("rays.png")
        fc.append(f"[{i}:v]rotate=a='t*0.030':c=none:ow=iw:oh=ih,"
                  f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2,colorchannelmixer=aa={ray_a}[ray]")
        fc.append("[cur][ray]overlay=0:0:format=auto[cur]")

    if starfield:
        i = add("stars.png")
        fc.append(f"[{i}:v]colorchannelmixer=aa='0.75'[st]")
        fc.append("[cur][st]overlay=0:0:format=auto[cur]")

    if pat_a > 0:                      # Muster driftet diagonal, kachelt nahtlos
        i = add("pattern.png")
        fc.append(f"[{i}:v]colorchannelmixer=aa={pat_a}[pat]")
        fc.append(f"[cur][pat]overlay=x='-mod(t*6\\,{TILE})':y='-mod(t*4\\,{TILE})':format=auto[cur]")

    if sym:                            # Symbol schwebt sanft
        i = add(sym + ".png")
        fc.append(f"[{i}:v]format=rgba[sy]")
        fc.append(f"[cur][sy]overlay=x='6*sin(2*PI*t/9)':y='-10+12*sin(2*PI*t/6)':format=auto[cur]")

    if mote:                           # Goldpartikel steigen auf
        i = add(mote + ".png")
        fc.append(f"[{i}:v]split[m1][m2];[m1][m2]vstack=2,colorchannelmixer=aa=0.85[mo]")
        fc.append(f"[cur][mo]overlay=x='14*sin(2*PI*t/11)':y='-{H}+mod(t*26\\,{H})':format=auto[cur]")

    tail = (grade + ",") if grade else ""
    fc.append(f"[cur]{tail}noise=alls=6:allf=t+u,vignette=PI/4.4,format=yuv420p[v]")

    cmd = (["ffmpeg", "-hide_banner", "-loglevel", "error"] + ins +
           ["-filter_complex", ";".join(fc), "-map", "[v]", "-r", str(FPS), "-y", out])
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

def plan(manifest):
    """Szenenfolge mit Dauern aus dem Timing-Manifest."""
    import json
    man = json.load(open(manifest))
    out, cur, st = [], None, 0.0
    for ln in man["lines"]:
        if ln["scene"] != cur:
            if cur is not None: out.append((cur, round(ln["start"] - st, 3)))
            cur, st = ln["scene"], ln["start"]
    out.append((cur, round(man["total"] - st, 3)))
    return out

if __name__ == "__main__":
    if sys.argv[1] == "plan":
        for name, d in plan(sys.argv[2]):
            print(name, d)
    else:
        build(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4])
