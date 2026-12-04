#!/usr/bin/env python3
"""Baut die Tonspur: Sprecher, Ambient-Flaeche und Effekte.

Alle Effekte werden synthetisiert, es wird also kein fremdes Material
benutzt. Die Effekte sitzen auf den Szenengrenzen aus dem Manifest.
"""
import json, os, subprocess, sys

SR = 44100

def run(args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y"] + args, check=True)

def sfx(outdir):
    """Einzelne Effekte erzeugen."""
    o = lambda n: os.path.join(outdir, n + ".wav")

    # Tiefer Einschlag: Sinus faellt ab, dazu ein gefilterter Rauschimpuls
    run(["-f", "lavfi", "-i", f"sine=frequency=52:duration=2.4:sample_rate={SR}",
         "-f", "lavfi", "-i", f"anoisesrc=color=brown:duration=2.4:sample_rate={SR}",
         "-filter_complex",
         "[0]volume='exp(-3.2*t)':eval=frame[a];"
         "[1]lowpass=f=220,volume='exp(-7*t)':eval=frame,volume=0.7[b];"
         "[a][b]amix=inputs=2:normalize=0,volume=1.6,alimiter=limit=0.9", o("impact")])

    # Luftzug fuer Szenenwechsel
    run(["-f", "lavfi", "-i", f"anoisesrc=color=white:duration=1.5:sample_rate={SR}",
         "-af", "bandpass=f=1100:width_type=o:w=2.2,volume='min(t*3\\,1)*exp(-2.6*t)':eval=frame,volume=0.5",
         o("whoosh")])

    # Glockenklang fuer den Moment der Umkehr
    run(["-f", "lavfi", "-i", f"sine=frequency=880:duration=3.5:sample_rate={SR}",
         "-f", "lavfi", "-i", f"sine=frequency=1320:duration=3.5:sample_rate={SR}",
         "-f", "lavfi", "-i", f"sine=frequency=1760:duration=3.5:sample_rate={SR}",
         "-filter_complex",
         "[0]volume='exp(-1.1*t)':eval=frame[a];[1]volume='exp(-1.7*t)*0.55':eval=frame[b];"
         "[2]volume='exp(-2.4*t)*0.3':eval=frame[c];"
         "[a][b][c]amix=inputs=3:normalize=0,volume=0.5", o("chime")])

    # Schimmern fuer Licht- und Sternszenen
    run(["-f", "lavfi", "-i", f"anoisesrc=color=white:duration=4:sample_rate={SR}",
         "-af", "highpass=f=4200,volume='sin(PI*t/4)*0.16':eval=frame", o("shimmer")])

    # Warme Flaeche
    run(["-f", "lavfi", "-i", f"sine=frequency=55:duration=70:sample_rate={SR}",
         "-f", "lavfi", "-i", f"sine=frequency=82.5:duration=70:sample_rate={SR}",
         "-f", "lavfi", "-i", f"anoisesrc=color=brown:duration=70:sample_rate={SR}",
         "-filter_complex",
         "[0]volume=0.11[a];[1]volume=0.055[b];[2]lowpass=f=400,volume=0.045[c];"
         "[a][b][c]amix=inputs=3:normalize=0", o("drone_warm")])

    # Dunkle Flaeche fuer die Iblis-Szene
    run(["-f", "lavfi", "-i", f"sine=frequency=43:duration=14:sample_rate={SR}",
         "-f", "lavfi", "-i", f"sine=frequency=64.7:duration=14:sample_rate={SR}",
         "-filter_complex", "[0]volume=0.13[a];[1]volume=0.07[b];[a][b]amix=inputs=2:normalize=0",
         o("drone_dark")])

def main():
    manifest, outdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    man = json.load(open(manifest))
    os.makedirs(outdir, exist_ok=True)
    sfx(outdir)
    total = man["total"]

    # Sprecher: jede Zeile an ihre Startzeit
    ins, fc, mix = [], [], []
    for k, ln in enumerate(man["lines"]):
        ins += ["-i", ln["wav"]]
        fc.append(f"[{k}:a]aresample={SR},adelay={int(ln['start']*1000)}|{int(ln['start']*1000)}[v{k}]")
        mix.append(f"[v{k}]")
    n = len(man["lines"])
    fc.append("".join(mix) + f"amix=inputs={n}:normalize=0,volume=2.2,"
              f"acompressor=threshold=0.15:ratio=3:attack=12:release=240,"
              f"highpass=f=85,alimiter=limit=0.92[voice]")

    # Szenengrenzen -> Effektpunkte
    bounds, cur = [], None
    for ln in man["lines"]:
        if ln["scene"] != cur:
            bounds.append((ln["scene"], ln["start"])); cur = ln["scene"]
    scene_at = dict(bounds)

    beds = [("drone_warm", 0.0, 1.0)]
    if "iblis" in scene_at: beds.append(("drone_dark", scene_at["iblis"], 1.0))
    hits = [("whoosh", t - 0.15, 0.8) for _, t in bounds[1:]]
    if "break"  in scene_at: hits.append(("impact",  scene_at["break"] - 0.05, 1.0))
    if "iblis"  in scene_at: hits.append(("impact",  scene_at["iblis"] - 0.05, 1.2))
    if "light"  in scene_at: hits.append(("shimmer", scene_at["light"], 1.0))
    if "stars"  in scene_at: hits.append(("shimmer", 0.0, 0.9))
    if "dawn"   in scene_at: hits.append(("chime",   scene_at["dawn"] + 0.1, 1.0))
    if "stars2" in scene_at: hits.append(("chime",   scene_at["stars2"] - 0.1, 0.7))

    k = n
    layer = []
    for name, t, g in beds + hits:
        ins += ["-i", os.path.join(outdir, name + ".wav")]
        d = max(0, int(t * 1000))
        fc.append(f"[{k}:a]aresample={SR},volume={g},adelay={d}|{d}[s{k}]")
        layer.append(f"[s{k}]"); k += 1
    fc.append("".join(layer) + f"amix=inputs={len(layer)}:normalize=0,volume=0.85[bed]")
    fc.append(f"[voice][bed]amix=inputs=2:normalize=0:duration=longest,"
              f"afade=t=in:st=0:d=0.6,afade=t=out:st={total-1.0:.2f}:d=1.0,"
              f"alimiter=limit=0.95,atrim=0:{total:.3f}[out]")

    run(ins + ["-filter_complex", ";".join(fc), "-map", "[out]",
               "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", out])
    print(f"Tonspur: {out}")

if __name__ == "__main__":
    main()
