#!/usr/bin/env python3
"""Synthetisiert jede Skriptzeile einzeln und schreibt ein Timing-Manifest.

Zeilenweise Synthese heisst: die Dauer jeder Untertitelzeile ist exakt
bekannt, der Text sitzt also ohne Nachjustieren auf der Stimme.

Stimme: Fish Audio, wenn ein Key UND eine reference_id vorliegen -
sonst das lokale piper-Modell. Emotions-Tags in eckigen Klammern gehen
an Fish; fuer piper werden sie entfernt und als Sprechtempo abgebildet.
"""
import json, os, re, subprocess, sys, wave

TAG = re.compile(r"\[[^\]]*\]")

def clean(t):
    return re.sub(r"\s+", " ", TAG.sub("", t)).strip()

def dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()

def fish(text, out, key, model, ref, vol):
    import urllib.request
    body = {"text": text, "format": "wav", "normalize": True, "latency": "normal"}
    if ref: body["reference_id"] = ref
    req = urllib.request.Request("https://api.fish.audio/v1/tts",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "model": model})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
        f.write(r.read())

def piper(text, out, model, ls, vol):
    subprocess.run(["piper", "--model", model, "--output-file", out,
                    "--length-scale", str(ls), "--volume", str(vol)],
                   input=text.encode(), check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    script, outdir = sys.argv[1], sys.argv[2]
    d = json.load(open(script))
    os.makedirs(outdir, exist_ok=True)

    key = os.environ.get("FISH_API_KEY", "").strip()
    ref = d["voice"]["fish"].get("reference_id")
    use_fish = bool(key and ref)
    print(f"Stimme: {'Fish Audio ' + d['voice']['fish']['model'] if use_fish else 'piper (lokal)'}",
          file=sys.stderr)

    man, t = [], 0.0
    for i, ln in enumerate(d["lines"]):
        txt_sub = clean(ln["t"])                 # fuer Untertitel: ohne Tags
        emo = d["emotions"][ln["e"]]
        wav = os.path.join(outdir, f"l{i:02d}.wav")
        if use_fish:
            fish(ln["t"], wav, key, d["voice"]["fish"]["model"], ref, emo["volume"])
        else:
            piper(txt_sub, wav, d["voice"]["piper"]["model"], emo["length_scale"], emo["volume"])
        sec = dur(wav)
        man.append({"i": i, "scene": ln["s"], "text": txt_sub, "gold": ln["gold"],
                    "start": round(t, 3), "end": round(t + sec, 3),
                    "gap": ln["gap"], "wav": wav})
        t += sec + ln["gap"]
    json.dump({"total": round(t, 3), "lines": man}, open(os.path.join(outdir, "manifest.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"{len(man)} Zeilen, Gesamtlaenge {t:.2f} s")

if __name__ == "__main__":
    main()
