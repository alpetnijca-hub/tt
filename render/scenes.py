import random, math, sys, os
random.seed(11)
W, H = 1080, 1920
INK = "#241F1A"

P = dict(sky="#7FC4D6", sky2="#8ACBDB", night="#141C32", night2="#090E1E",
  cream="#F2EAD0", sun="#F6E7B4", g_l="#9CB87A", g_m="#6E8F4E", g_d="#445C34",
  g_xd="#2A3820", ochre="#E0A94F", tan="#CE9A52", brown="#96663A", brown_d="#6B4526",
  brown_xd="#48301C", teal="#4E8C94")

def head(bg=None):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    return s+(f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else "")

def band(y, fill, amp=16, seg=5, ink=0, inkw=5):
    """Farbflaeche mit handgezeichnet welliger Oberkante, optional mit Tuschelinie."""
    x0,x1=-60,W+60; step=(x1-x0)/seg
    pts=[(x0, y+random.uniform(-amp,amp))]
    d=f"M{pts[0][0]} {pts[0][1]:.0f}"
    for i in range(1,seg+1):
        x=x0+step*i; cy=y+random.uniform(-amp*1.7,amp*1.7); ny=y+random.uniform(-amp,amp)
        d+=f" Q{x-step/2:.0f} {cy:.0f} {x:.0f} {ny:.0f}"
    top=d
    o=f'<path d="{d} L{x1} {H+60} L{x0} {H+60} Z" fill="{fill}"/>'
    if ink: o+=f'<path d="{top}" fill="none" stroke="{INK}" stroke-width="{inkw}" opacity="{ink}" stroke-linecap="round"/>'
    return o

def stars(n, ymax):
    o=""
    for _ in range(n):
        x,y=random.uniform(0,W),random.uniform(0,ymax)
        r=random.uniform(1.4,3.0) if random.random()>0.12 else random.uniform(3.4,5.4)
        o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFFFFF" opacity="{random.uniform(.35,1):.2f}"/>'
    return o

def rays(cx,cy,r,n,col,ln,w,op):
    o=""
    for i in range(n):
        a=2*math.pi*i/n+0.15
        o+=(f'<line x1="{cx+math.cos(a)*r:.0f}" y1="{cy+math.sin(a)*r:.0f}"'
            f' x2="{cx+math.cos(a)*(r+ln*random.uniform(.7,1.15)):.0f}" y2="{cy+math.sin(a)*(r+ln*random.uniform(.7,1.15)):.0f}"'
            f' stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linecap="round"/>')
    return o

def sun(cx,cy,r,col="#F6E7B4"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="6" opacity="0.35"/>')

def cloud(x,y,s,col,op=1.0,ink=0.3):
    return (f'<g transform="translate({x},{y}) scale({s})" opacity="{op}">'
      f'<path d="M-150 30 Q-168 -14 -118 -22 Q-110 -70 -52 -60 Q-30 -104 30 -86 Q92 -96 104 -46'
      f' Q156 -40 150 10 Q156 34 118 34 L-118 34 Q-150 34 -150 30 Z" fill="{col}"'
      f' stroke="{INK}" stroke-width="5" stroke-opacity="{ink}"/></g>')

def tree(x,y,s,dark,mid,light,trunk,ink=0.45):
    return (f'<g transform="translate({x},{y}) scale({s})">'
      f'<path d="M-15 -60 L-88 -140 M15 -92 L84 -170" stroke="{trunk}" stroke-width="20" fill="none" stroke-linecap="round"/>'
      f'<rect x="-17" y="-130" width="34" height="310" fill="{trunk}"/>'
      f'<rect x="-17" y="-130" width="34" height="310" fill="none" stroke="{INK}" stroke-width="5" stroke-opacity="{ink}"/>'
      f'<ellipse cx="0" cy="-212" rx="182" ry="132" fill="{dark}"/>'
      f'<ellipse cx="-74" cy="-168" rx="114" ry="86" fill="{mid}"/>'
      f'<ellipse cx="76" cy="-196" rx="98" ry="74" fill="{mid}"/>'
      f'<ellipse cx="-18" cy="-262" rx="96" ry="66" fill="{light}"/>'
      f'<ellipse cx="0" cy="-212" rx="182" ry="132" fill="none" stroke="{INK}" stroke-width="6" stroke-opacity="{ink}"/></g>')

S={}
# 1 NACHT
S["01_night_bg"]=(head(P["night2"])+f'<ellipse cx="540" cy="1500" rx="920" ry="720" fill="{P["night"]}" opacity="0.9"/>'+stars(200,1520)+"</svg>")
S["01_night_fg"]=(head()+band(1660,"#060A16",18,5)+band(1815,"#02040A",12,4)+"</svg>")

# 2 ERSCHAFFUNG
S["02_earth_bg"]=(head(P["ochre"])+rays(540,470,215,20,P["sun"],560,28,0.38)+sun(540,470,215)
  +cloud(200,780,0.8,P["cream"],0.45,0.15)+cloud(900,700,0.65,P["cream"],0.35,0.15)+"</svg>")
S["02_earth_fg"]=(head()+band(1010,P["tan"],18,5,ink=0.3)+band(1180,P["brown"],16,5,ink=0.3)
  +band(1400,P["brown_d"],14,4,ink=0.25)+band(1660,P["brown_xd"],12,4,ink=0.2)
  +"".join(f'<path d="M{random.uniform(40,1040):.0f} {random.uniform(1260,1880):.0f} l{random.uniform(-80,80):.0f} {random.uniform(50,130):.0f} l{random.uniform(-60,60):.0f} {random.uniform(40,100):.0f}" stroke="#2A1A0E" stroke-width="{random.uniform(5,10):.1f}" fill="none" opacity="0.45" stroke-linecap="round"/>' for _ in range(22))
  +"</svg>")

# 3 WISSEN
S["03_sky_bg"]=(head(P["sky"])+band(1080,P["sky2"],26,4)+rays(300,330,180,18,P["cream"],700,30,0.34)+sun(300,330,180,P["cream"])+"</svg>")
S["03_sky_fg"]=(head()+cloud(830,570,1.0,"#FFFFFF",0.9)+cloud(250,890,0.78,"#FFFFFF",0.75)
  +cloud(760,1150,1.1,"#FFFFFF",0.62)+band(1640,P["g_m"],16,5,ink=0.35)+band(1800,P["g_d"],12,4,ink=0.3)+"</svg>")

# 4 IBLIS
S["04_dark_bg"]=(head("#06060B")+f'<ellipse cx="540" cy="940" rx="780" ry="640" fill="#10101A" opacity="0.8"/>'+"</svg>")
sh=""
x=-120
while x<W+120:
    w=random.uniform(70,210); h=random.uniform(560,1120); lean=random.uniform(-60,60)
    sh+=(f'<path d="M{x:.0f} 1960 L{x+lean*0.3:.0f} {1960-h:.0f} Q{x+w/2:.0f} {1960-h-random.uniform(40,160):.0f}'
         f' {x+w+lean:.0f} {1960-h*random.uniform(.6,1.0):.0f} L{x+w*1.3:.0f} 1960 Z" fill="#000000" opacity="{random.uniform(.6,1):.2f}"/>')
    x+=random.uniform(55,130)
S["04_dark_fg"]=(head()+sh+band(1740,"#000000",22,5)+"</svg>")

# 5 GARTEN
S["05_garden_bg"]=(head(P["sky"])+sun(820,300,150,P["cream"])+cloud(265,430,0.85,"#FFFFFF",0.85)
  +cloud(880,670,0.7,"#FFFFFF",0.6)+band(1120,P["g_l"],20,5,ink=0.3)+band(1320,P["g_m"],16,5,ink=0.3)+"</svg>")
S["05_garden_fg"]=(head()
  +f'<path d="M-40 1520 Q 300 1430 540 1545 Q 800 1655 1120 1560 L1120 1920 L-40 1920 Z" fill="{P["teal"]}"/>'
  +band(1620,P["g_d"],12,4,ink=0.3)+tree(250,1570,1.0,P["g_xd"],P["g_d"],P["g_m"],P["brown_d"])
  +tree(890,1630,0.78,P["g_xd"],P["g_d"],P["g_m"],P["brown_d"])+band(1850,P["g_xd"],10,4,ink=0.25)+"</svg>")

# 6 DER BAUM
S["06_tree_bg"]=(head(P["sky"])+band(980,P["sky2"],28,4)+cloud(235,570,0.82,"#FFFFFF",0.7)
  +cloud(900,780,0.68,"#FFFFFF",0.55)+band(1360,P["g_l"],18,5,ink=0.3)+"</svg>")
S["06_tree_fg"]=(head()+tree(540,1570,1.45,P["g_xd"],P["g_d"],P["g_m"],P["brown_d"])
  +band(1680,P["g_d"],12,4,ink=0.3)+band(1850,P["g_xd"],10,4,ink=0.25)+"</svg>")

# 7 MORGEN - weiche Baender mit welligen Kanten
dawn=[("#1B1026",0),("#2E1830",190),("#4C2230",380),("#75332C",560),("#A24C2A",730),
      ("#C96A28",890),("#E08F2E",1040),("#EFB445",1180)]
sky="".join(f'<rect width="{W}" height="{H}" fill="{dawn[0][0]}"/>')
for c,y in dawn[1:]:
    sky+=band(y,c,22,4)
S["07_dawn_bg"]=(head("#1B1026")+sky+rays(540,1310,190,22,"#F8EFC4",620,26,0.26)+sun(540,1310,190,"#F8EFC4")+"</svg>")
S["07_dawn_fg"]=(head()+band(1380,"#6B3A2A",16,5,ink=0.3)+band(1580,"#40221A",14,5,ink=0.25)
  +band(1800,"#1C0F0E",10,4,ink=0.2)+"</svg>")


# Staub- / Lichtpartikel als eigene Ebene (wird im Video langsam gescrollt)
_d=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
for _ in range(90):
    _d+=(f'<circle cx="{random.uniform(0,W):.0f}" cy="{random.uniform(0,H):.0f}"'
         f' r="{random.uniform(2,6.5):.1f}" fill="#FFF3D0" opacity="{random.uniform(.15,.65):.2f}"/>')
S["dust"]=_d+"</svg>"

OUT = sys.argv[1] if len(sys.argv)>1 else "."
os.makedirs(OUT, exist_ok=True)
for k,v in S.items(): open(os.path.join(OUT,f"{k}.svg"),"w").write(v)
print(len(S),"Dateien")
