#!/usr/bin/env python3
"""Baut animierte Untertitel (.ass) aus dem Timing-Manifest.

Jede Zeile steigt beim Einblenden leicht auf und federt kurz nach.
Schluesselwoerter stehen in Gold. Eckige Klammern aus dem Sprechtext
sind schon in tts.py entfernt worden.
"""
import json, re, sys

W, H = 1080, 1920
GOLD = r"&H0037AFD4&"     # #D4AF37 in ASS (BGR)
WHITE = r"&H00FFFFFF&"
MAXCH = 26                 # Zeichen pro Zeile, dann umbrechen

# Vers-Belege, sparsam gesetzt
REFS = {
 "einen Statthalter einsetzen.": "SURE 2:30",
 "sich vor Adam niederzuwerfen.": "SURE 2:34",
 "Iblis sagte: Ich bin besser als er.": "SURE 7:12",
 "Nur ein Baum nicht.": "SURE 7:19",
 "selbst Unrecht getan, vergib uns.": "SURE 7:23",
}

HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,74,{WHITE},{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,1,0,1,6,4,5,70,70,0,1
Style: Ref,DejaVu Sans,34,{GOLD},{GOLD},&H00000000,&H00000000,0,0,0,0,100,100,4,0,1,4,2,5,70,70,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ts(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def wrap(t):
    """Bricht ausgewogen um: der Split, bei dem die laengste Zeile am kuerzesten wird."""
    if len(t) <= MAXCH: return [t]
    words = t.split()
    best, bestcost = None, None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if len(b) > MAXCH * 1.6: continue
        cost = max(len(a), len(b)) + abs(len(a) - len(b)) * 0.5
        if bestcost is None or cost < bestcost:
            best, bestcost = (a, b), cost
    if not best: return [t]
    a, b = best
    return [a] + (wrap(b) if len(b) > MAXCH else [b])

def gold(text, keys):
    """Schluesselwoerter einfaerben - laengste zuerst, damit Teiltreffer nicht stoeren."""
    for k in sorted(keys, key=len, reverse=True):
        if not k: continue
        m = re.search(re.escape(k), text)
        if m:
            text = text[:m.start()] + "\x00" + m.group(0) + "\x01" + text[m.end():]
    return text.replace("\x00", "{\\c" + GOLD + "}").replace("\x01", "{\\c" + WHITE + "}")

def main():
    man = json.load(open(sys.argv[1]))
    ev = []
    for ln in man["lines"]:
        st, en = ln["start"], ln["end"] + min(ln["gap"] * 0.7, 0.35)
        body = "\\N".join(wrap(ln["text"]))
        body = gold(body, ln["gold"])
        anim = (r"{\fad(170,150)\move(%d,%d,%d,%d,0,250)"
                r"\t(0,200,\fscx104\fscy104)\t(200,360,\fscx100\fscy100)}") % (W//2, 1010, W//2, 960)
        ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Sub,,0,0,0,,{anim}{body}")
        ref = REFS.get(ln["text"])
        if ref:
            ev.append(f"Dialogue: 0,{ts(st+0.25)},{ts(en)},Ref,,0,0,0,,"
                      r"{\fad(260,200)\pos(%d,%d)}%s" % (W//2, 1130, ref))
    open(sys.argv[2], "w").write(HEAD + "\n".join(ev) + "\n")
    print(f"{len(ev)} Untertitel-Ereignisse")

if __name__ == "__main__":
    main()
