"""Point Nemo (géographie). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
lerp = lambda a, b, u: a+(b-a)*u

NEMO = (-123.39, -48.88)
ISLES = [('DUCIE', -124.8, -24.7), ('MOTU NUI', -109.45, -27.2), ('MAHER', -127.0, -73.0)]

def raft(d, t, x, y):
    y += math.sin(t*2)*3
    d.polygon([(x-20,y),(x+20,y),(x+12,y+8),(x-12,y+8)], fill=(3,6,16), outline=ICE)
    person(d, x, y, 1.0, rim=ICE)

def sea(img, t, ymax=200):
    night(img, t, bottom=(30,66,140), ymax=ymax); return ocean(img, t, ymax, 4)

def nemo_globe(img, a, lon=NEMO[0], lat=-40, cy=232, R=84):
    globe(img, lon, lat, 108, cy, R); d = ImageDraw.Draw(img)
    p = globe_xy(*NEMO, lon, lat, 108, cy, R)
    if p:
        r = 3+(a*14) % 12; d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], outline=ICE); d.rectangle([p[0]-2,p[1]-2,p[0]+2,p[1]+2], fill=WHITE)
    return d, p

@shot(0)
def hook(img, t, a, dur):
    d = sea(img, t, 230); raft(d, t, 108, 300)
    x = 30+a*30; y = 130-a*4; station(d, x, y)
    dashed(d, [(x, y+14), (108, 258)], ICE, 1, 4, 3, 1, -t*14)
    def ov(o):
        title(o, a+.5, "Ton plus proche voisin ?", "*Dans l'espace*", size=62)
    return ov

@shot(A('p0', 'sappelle', -.2))
def spin(img, t, a, dur):
    night(img, t, ymax=384)
    u = ease(a/1.8); d, p = nemo_globe(img, a, lerp(20, NEMO[0], u) , lerp(20, -35, u))
    def ov(o):
        title(o, a, "Le point", "*Nemo*", size=100)
        o.pix('OCÉAN PACIFIQUE', 540, 1640, 6, ICE, a-1.6)
    return ov

@shot(A('p1'))
def radius(img, t, a, dur):
    cam = camlerp((-120, -40, 3.2), (-123, -46, 4.2), a/dur)
    d = draw_map(img, cam); x, y = cam(*NEMO); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "Le plus loin", "de *toute terre*", size=76)
        o.tag('POINT NEMO', full((x, y)), (540, 1560), a-.4)
    return ov

@shot(A('p1', 'la'))
def km(img, t, a, dur):
    d = gridbg(img)
    cx, cy = 108, 230
    for r in (30, 56, 82): d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(46,86,170))
    an = t*2.2; d.line([cx, cy, cx+math.cos(an)*82, cy+math.sin(an)*82], fill=ICE, width=2)
    d.rectangle([cx-3, cy-3, cx+3, cy+3], fill=WHITE)
    def ov(o):
        title(o, a, "La côte la plus proche", "*2 688 km*", size=62)
        o.pix('AUCUNE TERRE AVANT', 540, 1640, 5, ICE, a-1)
    return ov

@shot(A('p1', 'que', -.5))
def paris(img, t, a, dur):
    cam = camlerp((16, 52, 9), (20, 53, 10), a/dur)
    d = draw_map(img, cam)
    p0 = cam(2.35, 48.85); p1 = cam(37.6, 55.75); u = ease(a/1.4)
    mid = (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    dashed(d, [p0, mid], WHITE, 1, 5, 3, 2, -t*12)
    pin(d, *p0, t, WHITE); pin(d, *p1, t, ICE)
    def ov(o):
        title(o, a, "Plus loin que", "*Paris - Moscou*", size=64)
        o.tag('PARIS', full(p0), (230, 1400), a-.2); o.tag('MOSCOU', full(p1), (830, 640), a-1.2)
    return ov

@shot(A('p2'))
def three(img, t, a, dur):
    cam = Cam(-120, -48, 2.9)
    d = draw_map(img, cam); c = cam(*NEMO); pin(d, *c, t, WHITE)
    pts = []
    for i, (n, lo, la) in enumerate(ISLES):
        p = cam(lo, la); pts.append(p); u = ease((a-.4-i*1.6)/.8)
        if u > 0:
            dashed(d, [c, (lerp(c[0], p[0], u), lerp(c[1], p[1], u))], ICE, 1, 4, 3, 1, -t*10)
            d.rectangle([p[0]-3, p[1]-3, p[0]+3, p[1]+3], fill=ICE, outline=WHITE)
    def ov(o):
        title(o, a, "Trois bouts", "de *terre*", size=76)
        for i, (n, lo, la) in enumerate(ISLES):
            o.tag(n, full(pts[i]), [(300, 520), (840, 700), (560, 1500)][i], a-1-i*1.6)
    return ov

@shot(A('p2', 'motu', -.3))
def motu(img, t, a, dur):
    d = sea(img, t, 250)
    d.polygon([(52,262),(78,236),(108,224),(136,238),(166,262)], fill=(8,16,34), outline=ICE)
    for i in range(9):
        x = 20+i*24+math.sin(t+i)*7; y = 150+(i % 3)*18+math.sin(t*3+i)*3; w = math.sin(t*9+i)*3
        d.line([x-5, y-w, x, y, x+5, y-w], fill=WHITE)
    def ov(o):
        title(o, a, "*Motu Nui*", "près de l'île de Pâques", size=64)
        o.pix('AU NORD-EST', 540, 1560, 6, ICE, a-.4)
    return ov

@shot(A('p2', 'maher', -.5))
def maher(img, t, a, dur):
    night(img, t, bottom=(40,86,160), ymax=180); d = ocean(img, t, 260, 2)
    d.polygon([(0,268),(30,210),(62,232),(98,186),(134,240),(170,214),(216,252),(216,268)], fill=(190,214,250), outline=WHITE)
    d.polygon([(98,186),(112,268),(134,268),(134,240)], fill=(120,160,220))
    r = random.Random(12)
    for i in range(90):
        x = (r.random()*W+t*14) % W; y = (r.random()*H+t*26) % H; d.point((x, y), fill=WHITE)
    def ov(o):
        title(o, a, "L'île *Maher*", "en Antarctique", size=72)
        o.pix('AU SUD', 540, 1560, 6, ICE, a-.4)
    return ov

@shot(A('p3'))
def iss(img, t, a, dur):
    d = night(img, t, ymax=300)
    d.ellipse([-190, 286, 406, 882], fill=(16,36,80), outline=(120,180,255))
    raft(d, t, 108, 276)
    x = -20+a*42; y = 170+((x-108)/22)**2
    station(d, x, y, 1.2)
    def ov(o):
        title(o, a, "La station", "*spatiale*", size=80)
        o.card('AU-DESSUS DE TOI', 'ENVIRON 400 KM', 540, 440, a-.8)
    return ov

@shot(A('p3', 'les'))
def compare(img, t, a, dur):
    d = gridbg(img); u = ease(a/1.4)
    for y, L_, col in ((190, 25, ICE), (260, 168, BLUE)):
        d.rectangle([24, y, 24+max(4, L_*u), y+22], fill=col, outline=WHITE)
    station(d, 28+25*u+20, 201, .7)
    def ov(o):
        title(o, a, "Les astronautes", "sont *plus près*", size=68)
        o.pix('ASTRONAUTES : 400 KM', 540, 880, 5, ICE, a-.4)
        o.pix('ÎLE LA PLUS PROCHE : 2 688 KM', 540, 1490, 4, WHITE, a-.8)
    return ov

@shot(A('p4'))
def sailor(img, t, a, dur):
    d = sea(img, t, 250); ship(d, -10+a*44, 270+math.sin(t*2)*2, 1.1)
    def ov(o):
        title(o, a, "Aucun marin", "ne l'a *trouvé*", size=76)
    return ov

@shot(A('p4', 'ingenieur', -.6))
def computer(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([34, 160, 182, 280], fill=(8,14,30), outline=ICE, width=3)
    d.rectangle([96, 280, 120, 300], fill=(30,56,110)); d.rectangle([70, 300, 146, 308], fill=(30,56,110))
    r = random.Random(int(t*8))
    for i in range(9):
        y = 172+i*11; d.line([44, y, 44+r.randrange(30, 120)*clamp((a-i*.15)*2), y], fill=(90,170,255), width=3)
    if a > 1.8:
        d.ellipse([86, 196, 130, 240], outline=WHITE, width=2); d.line([108,190,108,246], fill=WHITE); d.line([80,218,136,218], fill=WHITE)
    for x in range(46, 172, 12): d.rectangle([x, 320, x+8, 326], fill=(60,100,180))
    def ov(o):
        title(o, a, "Trouvé par", "*ordinateur*", size=76)
        o.card('UN INGÉNIEUR', 'EN 1992', 540, 430, a-1.2)
    return ov

@shot(A('p5'))
def nautilus(img, t, a, dur):
    vgrad(img, [(0, (26,58,130)), (1, (3,8,22))]); d = ImageDraw.Draw(img); r = random.Random(4)
    for i in range(70):
        x = r.randrange(W); y = (r.randrange(H) - t*14) % H; d.point((x, y), fill=ICE)
    x = -40+a*40; y = 232+math.sin(t*1.5)*4
    d.ellipse([x-58, y-18, x+58, y+18], fill=(5,10,26), outline=ICE)
    d.polygon([(x-10,y-18),(x+14,y-18),(x+8,y-34),(x-6,y-34)], fill=(5,10,26), outline=ICE)
    d.polygon([(x+54,y),(x+78,y-3),(x+56,y+6)], fill=ICE)
    d.polygon([(x-56,y),(x-72,y-14),(x-72,y+14)], fill=(5,10,26), outline=ICE)
    for k in range(-2, 3): d.ellipse([x+k*18-4, y-4, x+k*18+4, y+4], fill=(150,200,255))
    def ov(o):
        title(o, a, "Le capitaine", "*Nemo*", size=80)
        o.pix('JULES VERNE', 540, 500, 6, ICE, a-.3)
        o.card('EN LATIN', 'NEMO = PERSONNE', 540, 1480, a-1.8)
    return ov

def graveyard(img, t, a, falling=True):
    vgrad(img, [(0, (20,46,104)), (1, (2,5,16))]); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,340),(60,326),(140,346),(216,330),(216,H)], fill=(10,18,36))
    r = random.Random(8)
    for i in range(16):
        x = r.randrange(10, 205); y = 328+r.randrange(0, 40); w = r.randrange(8, 20); an = r.random()*2-1
        d.line([x-w/2, y+an*5, x+w/2, y-an*5], fill=(70,104,170), width=r.randrange(3, 7))
        if i % 3 == 0: d.rectangle([x-3, y-9, x+3, y-3], outline=(70,104,170))
    if falling:
        for i in range(3):
            u = (a*.35+i/3) % 1; x = 50+i*55+u*14; y = 140+u*170
            d.rectangle([x-6, y-5, x+6, y+5], fill=(5,10,24), outline=ICE); d.line([x-14, y, x+14, y], fill=(150,200,255))
            for k in range(1, 5): d.point((x-k*2, y-k*7-6), fill=ICE)
    return d

@shot(A('p6'))
def fall(img, t, a, dur):
    d = sea(img, t, 290)
    for i in range(3):
        u = (a*.3+i/3) % 1; x = 30+i*60+u*40; y = 110+u*175
        for k in range(1, 9): d.line([x-k*5, y-k*9, x-k*5-3, y-k*9-5], fill=mix(WHITE, DEEP, k/9), width=2)
        d.rectangle([x-5, y-4, x+5, y+4], fill=WHITE); d.line([x-12, y, x+12, y], fill=ICE)
    def ov(o):
        title(o, a, "Les vieux engins", "*tombent ici*", size=68)
    return ov

@shot(A('p6', 'des', -.2))
def cemetery(img, t, a, dur):
    graveyard(img, t, a)
    def ov(o):
        title(o, a, "Le cimetière", "de *l'espace*", size=76)
        o.card('AU FOND', 'DES CENTAINES D\'ENGINS', 540, 440, a-.5)
    return ov

@shot(A('p7'))
def end_iss(img, t, a, dur):
    d = night(img, t, bottom=(30,66,140), ymax=200); ocean(img, t, 300, 4); d = ImageDraw.Draw(img)
    u = ease(a/max(dur, 2)); x = 40+120*u; y = 150+130*u*u
    for k in range(9):
        d.line([x-k*7, y-k*(4+5*u), x-k*7-5, y-k*(4+5*u)-3], fill=mix(WHITE, DEEP, k/9), width=2)
    station(d, x, y, 1.0)
    def ov(o):
        title(o, a, "La station aussi", "vers *2030*", size=68)
    return ov

@shot(A('p8'))
def outro(img, t, a, dur):
    d = sea(img, t, 250); raft(d, t, 108, 316)
    def ov(o):
        title(o, a, "Et *toi*...", size=92)
        if a > .6: title(o, a-.6, "tu oserais aller", "*jusque-là* ?", size=60, y=330)
    return ov

@cover
def couverture(img):
    night(img, 3, ymax=384); d, p = nemo_globe(img, .4, cy=270, R=78)
    return lambda o: title(o, 9, "Point *Nemo*", "le plus isolé", "du monde", size=110, y=520)

SFX += [('hook', .1, 'Radio tuning', .5), ('spin', 1.6, 'Scan, clear', .7), ('km', .1, 'Sub drop, medium', .8), ('three', .4, 'Zoom out', .6),
        ('computer', .2, 'Typing, quick, medium', .6), ('nautilus', .2, 'Splash', .5), ('cemetery', .2, 'Faller, 2 s, soft', .7), ('end_iss', .2, 'Rumble, short', .7)]

if __name__ == '__main__': main()
