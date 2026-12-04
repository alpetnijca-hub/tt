#!/usr/bin/env python3
"""Zeichnet alle Bildebenen als SVG.

Gestaltung: tiefdunkler Grund, goldene Geometrie und Licht. Es kommt
bewusst keine Figur vor - keine Propheten, keine Engel, kein Iblis.
Stattdessen Muster, Licht, Erde und Sterne. Die Regel ist damit durch
die Pipeline erzwungen und nicht nur eine Absicht.
"""
import math, os, random, sys

W, H = 1080, 1920
GOLD, GOLD_HI, GOLD_DIM = "#D4AF37", "#F3DE9B", "#8A6F22"
TILE = 270                      # Kachelmass des Musters (nahtloser Drift)
random.seed(19)

def svg(w, h, body, bg=None):
    r = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{r}{body}</svg>')

# ---------- islamische Geometrie ----------
def star8(cx, cy, R, ri):
    """Achtzackiger Stern (Khatim) als Polygon mit wechselndem Radius."""
    pts = []
    for k in range(16):
        a = math.pi * k / 8 - math.pi / 2
        r = R if k % 2 == 0 else ri
        pts.append(f"{cx+math.cos(a)*r:.1f},{cy+math.sin(a)*r:.1f}")
    return " ".join(pts)

def octagon(cx, cy, r):
    return " ".join(f"{cx+math.cos(math.pi*k/4+math.pi/8)*r:.1f},"
                    f"{cy+math.sin(math.pi*k/4+math.pi/8)*r:.1f}" for k in range(8))

def pattern_tile():
    """Ein Kachelmotiv: Stern, Achteck und verbindende Linien."""
    c = TILE / 2
    b = (f'<polygon points="{star8(c,c,TILE*0.34,TILE*0.145)}" fill="none" '
         f'stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="round"/>'
         f'<polygon points="{octagon(c,c,TILE*0.185)}" fill="none" '
         f'stroke="{GOLD}" stroke-width="1.8"/>')
    # Sterne auf den Kachelecken, damit das Motiv ueber die Kante weiterlaeuft
    for ox, oy in ((0,0),(TILE,0),(0,TILE),(TILE,TILE)):
        b += (f'<polygon points="{star8(ox,oy,TILE*0.2,TILE*0.085)}" fill="none" '
              f'stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"/>')
    for x1,y1,x2,y2 in ((c,0,c,TILE*0.16),(c,TILE,c,TILE*0.84),
                        (0,c,TILE*0.16,c),(TILE,c,TILE*0.84,c)):
        b += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GOLD}" stroke-width="1.6"/>'
    return b

def pattern_sheet():
    """Musterflaeche, groesser als das Bild - driftet nahtlos."""
    cols = W // TILE + 2
    rows = H // TILE + 2
    body = f'<defs><g id="t">{pattern_tile()}</g></defs>'
    for r in range(rows):
        for c in range(cols):
            body += f'<use href="#t" x="{c*TILE}" y="{r*TILE}"/>'
    return svg(cols*TILE, rows*TILE, body)

# ---------- Licht, Partikel ----------
def rays():
    """Lichtstrahlen-Faecher auf quadratischer Flaeche (wird langsam gedreht)."""
    S = 2600; c = S/2; b = ""
    for i in range(26):
        a = 2*math.pi*i/26
        w = random.uniform(16, 54)
        b += (f'<path d="M{c} {c} L{c+math.cos(a-0.012)*c*1.4:.0f} {c+math.sin(a-0.012)*c*1.4:.0f} '
              f'L{c+math.cos(a+0.012)*c*1.4:.0f} {c+math.sin(a+0.012)*c*1.4:.0f} Z" '
              f'fill="{GOLD_HI}" opacity="{random.uniform(.05,.16):.3f}" '
              f'stroke="{GOLD_HI}" stroke-width="{w:.0f}" stroke-opacity="{random.uniform(.03,.09):.3f}"/>')
    return svg(S, S, b)

def motes(n, rmin, rmax, h=H):
    b = ""
    for _ in range(n):
        x, y = random.uniform(0, W), random.uniform(0, h)
        r = random.uniform(rmin, rmax)
        col = GOLD_HI if random.random() > .35 else GOLD
        b += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" '
              f'opacity="{random.uniform(.25,.95):.2f}"/>')
    return svg(W, h, b)

def starfield():
    b = ""
    for _ in range(230):
        x, y = random.uniform(0, W), random.uniform(0, H)
        r = random.uniform(1.2, 2.8) if random.random() > .13 else random.uniform(3.2, 5.0)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFF8E0" opacity="{random.uniform(.3,1):.2f}"/>'
    return svg(W, H, b)

# ---------- Grundflaechen je Szene ----------
def base(c0, c1, gx=540, gy=760, gr=1150):
    b = (f'<defs><radialGradient id="g" cx="{gx/W:.3f}" cy="{gy/H:.3f}" r="{gr/H:.3f}">'
         f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c0}"/>'
         f'</radialGradient></defs><rect width="{W}" height="{H}" fill="url(#g)"/>')
    return svg(W, H, b, c0)

BASES = dict(
  stars =("#05070F","#141E3C"), clay  =("#0B0703","#3A2008"),
  light =("#04070F","#16284C"), brk   =("#020204","#0A0A12"),
  iblis =("#010103","#0B0A12"), garden=("#03090A","#0E2A22"),
  lost  =("#060403","#1A120A"), dawn  =("#0C0603","#5E3208"),
  stars2=("#04060D","#101936"),
)

# ---------- Szenensymbole (geometrisch, gold) ----------
def sym_clay():
    b = f'<path d="M-40 1500 Q 300 1420 560 1505 Q 820 1590 1120 1500 L1120 1960 L-40 1960 Z" fill="#180E05"/>'
    for _ in range(26):
        x, y = random.uniform(20, 1060), random.uniform(1530, 1900)
        b += (f'<path d="M{x:.0f} {y:.0f} l{random.uniform(-60,60):.0f} {random.uniform(40,110):.0f} '
              f'l{random.uniform(-45,45):.0f} {random.uniform(30,80):.0f}" stroke="{GOLD_DIM}" '
              f'stroke-width="{random.uniform(2,5):.1f}" fill="none" opacity="{random.uniform(.2,.55):.2f}" '
              f'stroke-linecap="round"/>')
    return svg(W, H, b)

def sym_rosette():
    c = 540; b = ""
    for i, (R, ri, sw, op) in enumerate([(400,170,3.4,.75),(300,128,2.8,.6),(205,88,2.2,.45),(120,52,1.8,.3)]):
        b += (f'<polygon points="{star8(c,900,R,ri)}" fill="none" stroke="{GOLD_HI}" '
              f'stroke-width="{sw}" opacity="{op}" stroke-linejoin="round"/>')
    b += f'<polygon points="{octagon(c,900,250)}" fill="none" stroke="{GOLD}" stroke-width="2" opacity="0.4"/>'
    b += (f'<circle cx="{c}" cy="900" r="70" fill="#FFF3C8" opacity="0.35"/>'
          f'<circle cx="{c}" cy="900" r="40" fill="#FFF9E6" opacity="0.92"/>')
    return svg(W, H, b)

def sym_shards():
    b = ""; x = -120
    while x < W + 120:
        w = random.uniform(60, 190); h = random.uniform(520, 1080)
        b += (f'<path d="M{x:.0f} 1960 L{x+random.uniform(-30,30):.0f} {1960-h:.0f} '
              f'L{x+w:.0f} {1960-h*random.uniform(.55,.95):.0f} L{x+w*1.25:.0f} 1960 Z" '
              f'fill="#000000" opacity="{random.uniform(.65,1):.2f}"/>')
        x += random.uniform(50, 120)
    return svg(W, H, b)

def sym_vine():
    """Symmetrische Arabeske statt Baum - gespiegelte Ranken mit Sternblueten."""
    def half(sign):
        b = (f'<path d="M540 1880 C {540+sign*10} 1700, {540+sign*120} 1620, {540+sign*150} 1480 '
             f'C {540+sign*176} 1356, {540+sign*96} 1286, {540+sign*110} 1170 '
             f'C {540+sign*122} 1070, {540+sign*210} 1030, {540+sign*205} 930" '
             f'stroke="{GOLD}" stroke-width="6" fill="none" opacity="0.7" stroke-linecap="round"/>')
        for cx, cy, r in ((540+sign*150, 1480, 40), (540+sign*110, 1170, 32), (540+sign*205, 930, 50)):
            b += (f'<polygon points="{star8(cx,cy,r,r*0.42)}" fill="none" stroke="{GOLD_HI}" '
                  f'stroke-width="2.6" opacity="0.85" stroke-linejoin="round"/>')
        for x1, y1, cx, cy, x2, y2 in ((540+sign*60, 1700, 540+sign*210, 1660, 540+sign*250, 1540),
                                       (540+sign*132, 1330, 540+sign*280, 1300, 540+sign*300, 1190)):
            b += (f'<path d="M{x1} {y1} Q{cx} {cy} {x2} {y2}" stroke="{GOLD_DIM}" '
                  f'stroke-width="4" fill="none" opacity="0.55"/>')
        return b
    b = (f'<path d="M540 1920 L540 1500" stroke="{GOLD_DIM}" stroke-width="7" opacity="0.5"/>'
         + half(1) + half(-1)
         + f'<polygon points="{star8(540,1230,86,36)}" fill="none" stroke="#FFF3C8" '
           f'stroke-width="3.2" opacity="0.9" stroke-linejoin="round"/>'
         + f'<circle cx="540" cy="1230" r="20" fill="#FFF3C8" opacity="0.85"/>')
    return svg(W, H, b)

def sym_arc():
    """Aufgehender Lichtbogen fuer die Umkehr."""
    b = (f'<circle cx="540" cy="1560" r="300" fill="{GOLD_HI}" opacity="0.28"/>'
         f'<circle cx="540" cy="1560" r="250" fill="{GOLD_HI}" opacity="0.30"/>'
         f'<circle cx="540" cy="1560" r="205" fill="#FFE9A8" opacity="0.72"/>'
         f'<circle cx="540" cy="1560" r="205" fill="none" stroke="{GOLD_HI}" stroke-width="3" opacity="0.8"/>'
         f'<polygon points="{star8(540,1560,150,64)}" fill="none" stroke="#FFF9DF" stroke-width="2.6" opacity="0.55" stroke-linejoin="round"/>')
    return svg(W, H, b)

def scrim():
    """Weicher Abdunkler im Textband - haelt die Untertitel auch auf
    hellen Szenen lesbar, ohne die Illustration zuzudecken."""
    b = ('<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0%" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="30%" stop-color="#000" stop-opacity="0.26"/>'
         '<stop offset="50%" stop-color="#000" stop-opacity="0.38"/>'
         '<stop offset="70%" stop-color="#000" stop-opacity="0.26"/>'
         '<stop offset="100%" stop-color="#000" stop-opacity="0"/>'
         '</linearGradient></defs>'
         f'<rect y="690" width="{W}" height="620" fill="url(#s)"/>')
    return svg(W, H, b)

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    files = {"pattern": pattern_sheet(), "rays": rays(),
             "motes_a": motes(110, 2.0, 5.0), "motes_b": motes(60, 4.0, 9.0),
             "stars": starfield(),
             "sym_clay": sym_clay(), "sym_rosette": sym_rosette(),
             "sym_shards": sym_shards(), "sym_vine": sym_vine(), "sym_arc": sym_arc(),
             "scrim": scrim()}
    for k, (c0, c1) in BASES.items():
        files[f"base_{k}"] = base(c0, c1)
    for k, v in files.items():
        open(os.path.join(out, k + ".svg"), "w").write(v)
    print(len(files), "SVG-Ebenen")

if __name__ == "__main__":
    main()
