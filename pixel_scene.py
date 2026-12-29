"""Les câbles sous-marins : les Tonga coupées du monde (géopolitique, science). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
from fx import *
lerp = lambda a, b, u: a+(b-a)*u
TON = (-175.2, -21.14); FIJ = (178.44, -18.14); PNG = (147.18, -9.44)

def since(t, p, w, off=0):
    """Secondes écoulées depuis le mot : ce qui s'affiche suit la voix."""
    return t-A(p, w, off)

# ---------- décors propres au sujet ----------
def abyss(img, t, floor=322, glow=.5):
    """Fond de l'océan : eau, faisceau, bulles qui montent, sable."""
    vgrad(img, [(0, (14,34,82)), (.55, (7,17,42)), (1, (3,7,18))])
    spotlight(img, 108, 18, 104, strength=glow)
    d = ImageDraw.Draw(img); r = random.Random(12)
    for i in range(46):
        x = r.randrange(W)+math.sin(t+i)*3; y = (r.random()*H - t*(8+r.random()*14)) % H
        d.point((x, y), fill=(90,140,220) if i % 3 else (44,80,150))
    if floor:
        d.polygon([(0,H),(0,floor+6),(40,floor-4),(96,floor+8),(150,floor-2),(216,floor+5),(216,H)], fill=(8,15,32), outline=(40,74,140))
    return d

def tube(img, a, b, r, ramp=RAMP_BLUE):
    shaded(img, lambda d: capsule(d, a, b, r), ramp, bevel=max(2, r*.7))

def bits(d, a, b, t, n=6, col=WHITE):
    for i in range(n):
        u = (t*.9+i/n) % 1; x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u); d.rectangle([x-1, y-1, x+1, y+1], fill=col)

def section(img, cx, cy, r, open_=1.0, t=0):
    """Coupe d'un câble : gaine, acier, cuivre, fils de verre."""
    sphere(img, cx, cy, r, RAMP_DARK)
    d = ImageDraw.Draw(img)
    d.ellipse([cx-r*.82, cy-r*.82, cx+r*.82, cy+r*.82], fill=(14,28,60), outline=(120,170,236))
    for k in range(16):
        an = k/16*6.283; sphere(img, cx+math.cos(an)*r*.62, cy+math.sin(an)*r*.62, r*.11, RAMP_ICE)
    d = ImageDraw.Draw(img); d.ellipse([cx-r*.45, cy-r*.45, cx+r*.45, cy+r*.45], fill=(40,86,170), outline=WHITE)
    d.ellipse([cx-r*.34, cy-r*.34, cx+r*.34, cy+r*.34], fill=(6,11,28))
    for k in range(int(8*clamp(open_))):
        an = k/8*6.283+t*.3; x, y = cx+math.cos(an)*r*.2, cy+math.sin(an)*r*.2
        g = 3+(math.sin(t*5+k*2)+1); d.ellipse([x-g, y-g, x+g, y+g], fill=(58,122,222)); d.ellipse([x-2, y-2, x+2, y+2], fill=WHITE)

def volcano(img, t, a, blast):
    abyss(img, t, floor=0, glow=.35); d = ImageDraw.Draw(img)
    d.rectangle([0, 176, W, 178], fill=(70,120,210))
    u = ease(a/1.2) if blast else 0
    if u > 0:
        r = random.Random(3)
        for i in range(52):
            x = 108+(r.random()-.5)*(30+120*u*r.random()+40*(i % 3)); y = 262-u*r.random()*120-((t*30+i*7) % 26)
            sphere(img, x, y, 4+r.random()*9*u, RAMP_DARK if i % 3 else RAMP_BLUE)
    shaded(img, lambda d: d.polygon([(6,384),(66,286),(92,262),(100,272),(116,272),(124,262),(152,288),(212,384)], fill=255), RAMP_DARK, bevel=10)
    if blast:
        d = ImageDraw.Draw(img); d.ellipse([92, 258, 124, 274], fill=(226,240,255))

def repair_ship(img, x, y, s=1.0):
    """Navire câblier ; y = ligne de flottaison."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(img, lambda d: d.polygon([P(-72,-24), P(58,-24), P(80,-36), P(62,10), P(-60,10)], fill=255), RAMP_BLUE, bevel=7)
    shaded(img, lambda d: d.rectangle([*P(14,-58), *P(46,-24)], fill=255), RAMP_ICE, bevel=4)
    shaded(img, lambda d: d.rectangle([*P(22,-72), *P(34,-58)], fill=255), RAMP_DARK, bevel=2)
    shaded(img, lambda d: d.ellipse([*P(-52,-48), *P(-14,-20)], fill=255), RAMP_DARK, bevel=6)
    d = ImageDraw.Draw(img)
    for i in range(4): d.rectangle([*P(17+i*8,-50), *P(20+i*8,-44)], fill=(10,20,44))
    d.line([P(-70,-24), P(-86,-48), P(-92,-22)], fill=ICE, width=2)
    d.line([P(-4,-24), P(-4,-70), P(10,-58)], fill=ICE, width=1)

def sea(img, t, y0=252):
    night(img, t, bottom=(36,76,154), ymax=200); return ocean(img, t, y0)

def grapnel(img, x, y):
    tube(img, (x, y-30), (x, y), 3, RAMP_ICE); d = ImageDraw.Draw(img)
    for s in (-1, 1): d.line([(x, y), (x+s*14, y+5), (x+s*16, y-8)], fill=ICE, width=3)
    d.ellipse([x-4, y-36, x+4, y-28], outline=WHITE, width=2)

def phone(img, cx, cy, s, t, bars=0, cross=True):
    shaded(img, lambda d: d.rounded_rectangle([cx-42*s, cy-74*s, cx+42*s, cy+74*s], 12*s, fill=255), RAMP_BLUE, bevel=8)
    d = ImageDraw.Draw(img); d.rectangle([cx-34*s, cy-60*s, cx+34*s, cy+58*s], fill=(6,11,28))
    for i in range(4):
        h = (i+1)*9*s; x = cx-24*s+i*14*s
        d.rectangle([x, cy+4*s-h, x+8*s, cy+4*s], fill=WHITE if i < bars else (24,44,88))
    if cross and int(t*2.5) % 2 == 0:
        d.line([cx-16*s, cy+18*s, cx+16*s, cy+44*s], fill=WHITE, width=3); d.line([cx+16*s, cy+18*s, cx-16*s, cy+44*s], fill=WHITE, width=3)

def house(img, x, y, lit):
    shaded(img, lambda d: d.polygon([(x-15,y),(x-15,y-22),(x,y-36),(x+15,y-22),(x+15,y)], fill=255), RAMP_BLUE if lit else RAMP_DARK, bevel=4)
    ImageDraw.Draw(img).rectangle([x-5, y-14, x+5, y], fill=(226,240,255) if lit else (6,11,28))

def pacific(img, t, a, dur, start, end, cable=0.0, broken=False):
    cam = camlerp(start, end, a/dur); d = draw_map(img, cam, fills={'Tonga': (120,190,255), 'Fiji': (58,122,222)})
    pt, pf = cam(*TON), cam(*FIJ)
    if cable > 0:
        u = clamp(cable); mid = ((pt[0]+pf[0])/2, max(pt[1], pf[1])+10)
        pts = [pf, mid, pt]; dashed(d, pts, WHITE, u, on=6, off=2, width=3, phase=-t*20)
        if broken:
            x, y = mid
            for k in range(6):
                an = k/6*6.283+t*3; d.line([x, y, x+math.cos(an)*9, y+math.sin(an)*9], fill=ICE, width=2)
    return d, cam, pt, pf

def lines_world(img, t, a, dur, u):
    cam = camlerp((-20, 22, .78), (-30, 24, 1.0), a/dur); d = draw_map(img, cam, atlas=C50)
    routes = [((-74,40),(-5,50)), ((-80,26),(-38,-4)), ((-9,39),(-17,15)), ((-5,36),(32,31)), ((33,28),(72,19)), ((-118,34),(-158,21)), ((104,1),(140,35)), ((-74,40),(-9,39))]
    for k, (p, q) in enumerate(routes):
        v = clamp(u*1.5-k*.07)
        if v <= 0: continue
        pts = [cam(lerp(p[0], q[0], i/8), lerp(p[1], q[1], i/8)+math.sin(i/8*math.pi)*6) for i in range(9)]
        if abs(pts[0][0]-pts[-1][0]) > 180: continue
        dashed(d, pts, WHITE if k % 2 else ICE, v, on=5, off=2, width=2, phase=-t*24)
    return d

# ---------- plans ----------
@shot(0)
def hook(img, t, a, dur):
    abyss(img, t, glow=.65); streaks(img, t, 4, 12); gap = 10+18*ease((a-.5)/.6)
    tube(img, (-20, 300), (108-gap, 262), 13); tube(img, (108+gap, 268), (236, 232), 13)
    d = ImageDraw.Draw(img)
    for k in range(14):
        an = k/14*6.283+t*4; q = 6+((t*30+k*5) % 20); d.line([108+math.cos(an)*q*.5, 265+math.sin(an)*q*.5, 108+math.cos(an)*q, 265+math.sin(an)*q], fill=WHITE if k % 2 else ICE)
    def ov(o):
        o.punch([('UN PAYS', 150, False), ('SANS', 190, True), ('INTERNET', 150, False)], a+.5, y=170)
    return ov

@shot(A('p0', 'et', -.2))
def vanish(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (180, -19, 7), (182, -20, 11))
    off = since(t, 'p0', 'suffi') > 0
    pin(d, pt[0], pt[1], t, (90,110,150) if off else WHITE)
    def ov(o):
        title(o, a, "Une *seule chose*", size=80)
        o.tag('HORS LIGNE', full(pt), (700, 1500), since(t, 'p0', 'suffi'))
    return ov

@shot(A('p0', 'cable', -.5))
def broke(img, t, a, dur):
    d = abyss(img, t, glow=.5); u = ease((a-max(.2, A('p0', 'casse')-(t-a)))/.5)
    tube(img, (-20, 250), (108-22*u, 250+26*u), 17); tube(img, (108+22*u, 250+26*u), (236, 250), 17)
    bits(ImageDraw.Draw(img), (-10, 250), (100, 250), t, 7)
    def ov(o):
        title(o, a, "Un *câble*", "cassé", size=96)
        o.card('AU FOND DE', "L'OCÉAN", 540, 540, since(t, 'p0', 'fond'))
    return ov

@shot(A('p1'))
def satellites(img, t, a, dur):
    night(img, t, ymax=384); d = ImageDraw.Draw(img); globe(img, 10+t*6, 20, 108, 262, 66)
    d = ImageDraw.Draw(img)
    for k in range(3):
        an = t*.8+k*2.1; station(d, 108+math.cos(an)*92, 262+math.sin(an)*44, .7)
    def ov(o):
        title(o, a, "Internet par", "*satellite* ?", size=80)
        o.pix('ON LE CROIT SOUVENT', 540, 520, 5, ICE, since(t, 'p1', 'souvent'))
    return ov

@shot(A('p1', 'en', -.1))
def routes(img, t, a, dur):
    lines_world(img, t, a, dur, a/2.2)
    def ov(o):
        title(o, a, "En réalité,", "des *câbles*", size=80)
        o.card('ENTRE LES', 'CONTINENTS', 540, 1480, since(t, 'p1', 'continents'))
    return ov

@shot(A('p1', '99', -.1))
def ninetynine(img, t, a, dur):
    abyss(img, t, glow=.7); streaks(img, t, 8, 14)
    for k in range(5): tube(img, (-20, 290+k*20), (236, 262+k*20), 5, RAMP_BLUE if k % 2 else RAMP_ICE)
    d = ImageDraw.Draw(img)
    for k in range(5): bits(d, (-20, 290+k*20), (236, 262+k*20), t+k*.13, 5)
    def ov(o):
        o.punch([('99 %', 270, True), ('DES DONNÉES', 100, False)], a, y=300)
        o.pix('ENTRE CONTINENTS, ENVIRON', 540, 1010, 5, ICE, a-.4)
    return ov

@shot(A('p2'))
def hose(img, t, a, dur):
    abyss(img, t, floor=330); spotlight(img, 108, 20, 100)
    z = ease(a/1.0); tube(img, (-30, 330-60*z), (246, 262-60*z), 16+8*z)
    d = ImageDraw.Draw(img)
    for x in (70, 150):
        y = lerp(330-60*z, 262-60*z, (x+30)/276); r = 16+8*z; d.line([x, y-r, x+4, y+r], fill=(6,11,28), width=2)
    def ov(o):
        title(o, a, "Comme un tuyau", "*d'arrosage*", size=68)
        o.card('AU LARGE, LARGEUR', 'QUELQUES CM', 540, 1500, since(t, 'p2', 'larges'))
    return ov

@shot(A('p2', 'et', -.2))
def inside(img, t, a, dur):
    abyss(img, t, floor=0, glow=.65)
    section(img, 108, 250, 56+22*ease(a/.8), clamp(since(t, 'p2', 'fils')/.8), t)
    def ov(o):
        title(o, a, "À l'intérieur,", "du *verre*", size=80)
        o.pix('FINS COMME DES CHEVEUX', 540, 620, 5, ICE, since(t, 'p2', 'fins'))
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p2', 'transportent', -.1))
def light(img, t, a, dur):
    d = abyss(img, t, floor=0, glow=.4)
    for k in range(6):
        y = 180+k*30; pts = [(x, y+math.sin(x/34+k)*8) for x in range(-4, 222, 6)]; d.line(pts, fill=(44,86,170), width=5); d.line(pts, fill=(128,190,255), width=1)
        for i in range(3):
            x = ((t*170+i*80+k*37) % 260)-20; yy = y+math.sin(x/34+k)*8
            d.line([x-14, yy, x, yy], fill=ICE, width=2); sphere(img, x, yy, 4, RAMP_ICE); d = ImageDraw.Draw(img)
    def ov(o):
        title(o, a, "Tes messages", "en *lumière*", size=80)
    return ov

@shot(A('p3'))
def tonga(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (-170, -15, 2.2), (-176, -20, 9))
    if a > 1.0: pin(d, pt[0], pt[1], t, WHITE)
    def ov(o):
        title(o, a, "Les *Tonga*", size=110)
        o.tag('LES TONGA', full(pt), (700, 1450), since(t, 'p3', 'tonga'))
    return ov

@shot(A('p3', 'environ', -.2))
def people(img, t, a, dur):
    night(img, t, bottom=(36,76,154), ymax=170); d = ocean(img, t, 300)
    shaded(img, lambda d: d.ellipse([10, 286, 206, 356], fill=255), RAMP_DARK, bevel=12)
    d = ImageDraw.Draw(img)
    for i in range(int(clamp(a/1.6)*14)):
        x = 34+(i % 7)*24+(i//7)*10; person(d, x, 306+(i//7)*22, .9, rim=ICE)
    def ov(o):
        title(o, a, "Des îles dans", "le *Pacifique*", size=72)
        o.card('ENVIRON', '100 000 HABITANTS', 540, 520, since(t, 'p3', 'cent', -.2))
    return ov

@shot(A('p3', 'et', -.2))
def onecable(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (-178.6, -20.5, 17), (-178.4, -20.3, 20), cable=a/1.8)
    pin(d, pt[0], pt[1], t, WHITE)
    def ov(o):
        title(o, a, "*Un seul* câble", size=88)
        o.tag('TONGA', full(pt), (800, 1450), since(t, 'p3', 'seul'))
        pass
    return ov

@shot(A('p4'))
def date(img, t, a, dur):
    d = gridbg(img); spotlight(img, 108, 24, 100)
    shaded(img, lambda d: d.rounded_rectangle([46, 190, 170, 330], 8, fill=255), RAMP_ICE, bevel=6)
    d = ImageDraw.Draw(img); d.rectangle([46, 190, 170, 222], fill=(36,90,190))
    for x in (68, 108, 148): tube(img, (x, 180), (x, 200), 4, RAMP_DARK)
    def ov(o):
        title(o, a, "Le jour où", "tout *bascule*", size=72)
        o.pix('15', 540, 1360, 30, INK, a-.2, shadow=False)
        o.pix('JANVIER 2022', 540, 1710-110, 7, WHITE, since(t, 'p4', 'janvier', -.2))
    return ov

@shot(A('p4', 'un', -.2))
def before(img, t, a, dur):
    volcano(img, t, a, False); d = ImageDraw.Draw(img)
    for i in range(5):
        u = (t*.6+i/5) % 1; d.ellipse([105-u*10, 254-u*60, 111-u*10, 260-u*60], outline=ICE)
    def ov(o):
        title(o, a, "Un volcan", "*sous la mer*", size=80)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 620, 4, GREY, a-.3)
    return ov

@shot(A('p4', 'explose', -.1))
def blast(img, t, a, dur):
    volcano(img, t, a, True)
    def ov(o):
        o.punch([('IL EXPLOSE', 150, True)], a, y=260)
        o.card('UNE VIOLENCE', 'RARE', 540, 620, since(t, 'p4', 'violence'))
    return ov

@shot(A('p4', 'et', -.2))
def silence(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (-178.4, -20.3, 18), (-177.6, -20.6, 24), cable=1, broken=since(t, 'p4', 'vite') > 0)
    pin(d, pt[0], pt[1], t, (90,110,150))
    def ov(o):
        title(o, a, "Et très vite...", size=80)
        o.pix('PLUS RIEN', 540, 560, 14, WHITE, since(t, 'p4', 'plus', -.25))
    return ov

@shot(A('p4', 'plus', .7))
def nosignal(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 108); phone(img, 108, 262, .7+.3*ease(a/.5), t)
    def ov(o):
        title(o, a, "Plus", "*d'internet*", size=100)
    return ov

@shot(A('p5'))
def families(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=200); d = ocean(img, t, 318)
    shaded(img, lambda d: d.ellipse([-50, 302, 74, 360], fill=255), RAMP_DARK, bevel=10)
    shaded(img, lambda d: d.ellipse([142, 302, 266, 360], fill=255), RAMP_DARK, bevel=10)
    d = ImageDraw.Draw(img); person(d, 34, 310, 2.2, rim=ICE); person(d, 182, 310, 2.2, rim=ICE)
    pts = [(46, 260), (108, 210), (170, 260)]; dashed(d, pts, WHITE, a/1.2, on=4, off=4, width=2)
    if since(t, 'p5', 'savent') > 0:
        d.line([98, 200, 118, 220], fill=ICE, width=5); d.line([118, 200, 98, 220], fill=ICE, width=5)
    def ov(o):
        title(o, a, "Des familles", "*sans nouvelles*", size=72)
        o.card('SONT-ILS', 'VIVANTS ?', 540, 540, since(t, 'p5', 'vivants', -.3))
    return ov

@shot(A('p5', 'et', -.2))
def money(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 118); streaks(img, t, 9, 10)
    for i in range(5):
        for k in range(3+i % 3*2):
            x = 36+i*36; y = 330-k*9; shaded(img, lambda d: d.ellipse([x-16, y-7, x+16, y+6], fill=255), RAMP_BLUE, bevel=3)
    stop = since(t, 'p5', 'narrive', -.3)
    if stop > 0:
        d = ImageDraw.Draw(img); d.ellipse([74, 194, 142, 262], outline=WHITE, width=7); d.line([86, 206, 130, 250], fill=WHITE, width=7)
    def ov(o):
        title(o, a, "L'argent des", "*proches*", size=80)
        o.pix('BLOQUÉ', 540, 1490, 12, WHITE, stop)
    return ov

@shot(A('p5', 'que', -.1))
def homes(img, t, a, dur):
    night(img, t, ymax=200); spotlight(img, 108, 20, 112, y0=60); d = ImageDraw.Draw(img); d.rectangle([0, 300, W, H], fill=(6,11,28))
    for i in range(5):
        if a > i*.12: house(img, 26+i*41, 300, i < 4 and since(t, 'p5', 'quatre')-i*.18 > 0)
    def ov(o):
        title(o, a, "Qui le reçoit ?", size=80)
        o.pix('4 SUR 5', 540, 620, 16, ICE, since(t, 'p5', 'quatre'))
        o.pix('FOYERS', 540, 760, 7, WHITE, since(t, 'p5', 'foyers'))
    return ov

@shot(A('p6'))
def question(img, t, a, dur):
    d = abyss(img, t, floor=336, glow=.55); tube(img, (-20, 326), (236, 318), 8)
    def ov(o):
        title(o, a, "Qu'est-ce qui", "l'a *cassé* ?", size=80)
        o.punch([('?', 420, True)], since(t, 'p6', 'casser', -.2), y=420)
    return ov

@shot(A('p6', 'des', -.1))
def research(img, t, a, dur):
    sea(img, t, 236); repair_ship(img, 108+math.sin(t*.7)*4, 238+math.sin(t*1.6)*2, .62)
    spotlight(img, 108, 8, 80, color=(90,150,240), strength=.6, y0=246, y1=370)
    d = ImageDraw.Draw(img)
    for k in range(4):
        u = (a*.8+k/4) % 1; r = 10+u*90; d.arc([108-r, 246-r*.9, 108+r, 246+r*.9], 45, 135, fill=ICE, width=2)
    def ov(o):
        title(o, a, "Des scientifiques", "*enquêtent*", size=68)
        o.card('AU FOND', 'DE LA MER', 540, 520, since(t, 'p6', 'enqueter', -.4))
    return ov

def slope(img, t, u):
    """Flanc du volcan et avalanche qui le dévale jusqu'au câble."""
    abyss(img, t, floor=0, glow=.4)
    shaded(img, lambda d: d.polygon([(0,180),(34,190),(120,300),(216,334),(216,384),(0,384)], fill=255), RAMP_DARK, bevel=11)
    tube(img, (132, 326), (236, 344), 4, RAMP_ICE)
    r = random.Random(5); path = [(20,178), (70,228), (120,292), (180,316), (230,330)]
    for i in range(70):
        q = clamp(u*1.25-r.random()*.45)*(len(path)-1); k = min(int(q), len(path)-2); f = q-k
        if q <= 0: continue
        x = lerp(path[k][0], path[k+1][0], f)+(r.random()-.5)*26; y = lerp(path[k][1], path[k+1][1], f)-r.random()*22+math.sin(t*9+i)*2
        sphere(img, x, y, 3+r.random()*8, RAMP_BLUE if i % 3 else RAMP_ICE)

@shot(A('p7'))
def avalanche(img, t, a, dur):
    slope(img, t, a/(dur*1.3))
    def ov(o):
        title(o, a, "Une *avalanche*", "sous la mer", size=76)
        o.pix('ROCHES ET CENDRES', 540, 520, 5, ICE, since(t, 'p7', 'roches'))
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p7', 'comme', -.2))
def impact(img, t, a, dur):
    slope(img, t, .55+.45*ease(a/1.4)); streaks(img, t, 2, 10, 140)
    def ov(o):
        title(o, a, "Elle dévale", "les *pentes*", size=76)
    return ov

@shot(A('p7', 'grace', -.2))
def clocks(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 110)
    shaded(img, lambda d: d.ellipse([48, 190, 168, 310], fill=255), RAMP_BLUE, bevel=10)
    d = ImageDraw.Draw(img); clock(d, 108, 250, 50, 5, int(a*40) % 60)
    def ov(o):
        title(o, a, "L'*heure* de", "chaque coupure", size=72)
        o.card('UN INDICE', 'PRÉCIEUX', 540, 1500, since(t, 'p7', 'lache', -.3))
    return ov

@shot(A('p7', 'chercheurs', -.3))
def compute(img, t, a, dur):
    d = abyss(img, t, floor=0, glow=.3)
    for y, lab in ((200, 0), (262, 1), (324, 2)):
        tube(img, (26, y), (190, y), 4, RAMP_DARK); d = ImageDraw.Draw(img)
        x = lerp(26, 62+lab*54, ease(a/1.6)); d.line([26, y, x, y], fill=ICE, width=3); sphere(img, x, y, 8, RAMP_ICE)
    def ov(o):
        title(o, a, "Les chercheurs", "*calculent*", size=76)
        o.pix('DISTANCE ET TEMPS', 540, 640, 5, ICE, a-.6)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1780-180, 4, GREY, a-.3)
    return ov

@shot(A('p7', 'jusqua', -.2))
def speed(img, t, a, dur):
    abyss(img, t, floor=0, glow=.7); streaks(img, t, 6, 34, 220)
    for i in range(14):
        r = random.Random(i); x = (t*220+i*31) % 260-20; sphere(img, x, 318+r.random()*44, 4+r.random()*9, RAMP_BLUE)
    def ov(o):
        o.punch([('122', 330, True), ('KM/H', 150, False)], a, y=300)
        o.pix('AU MAXIMUM', 540, 1010, 6, ICE, a-.5)
    return ov

@shot(A('p8'))
def torn(img, t, a, dur):
    d = abyss(img, t, glow=.5); u = ease(a/.8)
    pieces = [((-10,290),(56,268)), ((74,292),(118,318)), ((136,262),(176,272)), ((180,304),(230,284))]
    for k, (p, q) in enumerate(pieces): tube(img, (p[0], lerp(290, p[1], u)), (q[0], lerp(290, q[1], u)), 8)
    def ov(o):
        title(o, a, "Des *dizaines*", "de kilomètres", size=76)
        o.card('CÂBLE', 'ARRACHÉ', 540, 540, since(t, 'p8', 'arraches', -.2))
    return ov

@shot(A('p8', 'parfois', -.2))
def buried(img, t, a, dur):
    d = abyss(img, t, floor=0, glow=.45); top = 330-130*ease(a/1.2)
    shaded(img, lambda d: d.polygon([(0,384),(0,top+14),(60,top-8),(130,top+10),(216,top-4),(216,384)], fill=255), RAMP_DARK, bevel=8)
    r = random.Random(14)
    for i in range(34):
        x, y = r.randrange(216), r.randrange(int(top)+8, 380) if top < 370 else 376
        if abs(y-340) > 16: sphere(img, x, y, 3+r.random()*6, RAMP_DARK)
    tube(img, (-20, 340), (236, 340), 8, RAMP_ICE); d = ImageDraw.Draw(img)
    d.line([184, top, 184, 330], fill=WHITE, width=2)
    for y in (top, 330): d.line([178, y, 190, y], fill=WHITE, width=2)
    def ov(o):
        title(o, a, "Parfois", "*enseveli*", size=90)
        o.card('SOUS', '20 MÈTRES', 540, 540, since(t, 'p8', 'vingt', -.2))
    return ov

@shot(A('p9'))
def needship(img, t, a, dur):
    sea(img, t, 286); spotlight(img, 108, 20, 110, y0=90, y1=300)
    repair_ship(img, lerp(250, 108, ease(a/1.0)), 290+math.sin(t*1.6)*2, 1.15)
    def ov(o):
        title(o, a, "Il faut un", "*navire spécial*", size=72)
    return ov

@shot(A('p9', 'en', -.2))
def farmap(img, t, a, dur):
    cam = camlerp((160, -12, 4.2), (172, -16, 3.6), a/dur); d = draw_map(img, cam, fills={'Papua New Guinea': (58,122,222), 'Tonga': (120,190,255)})
    p, q = cam(*PNG), cam(*TON); pin(d, p[0], p[1], t, WHITE); pin(d, q[0], q[1], t, ICE)
    v = clamp(since(t, 'p9', 'papouasie')/2.0); m = ((p[0]+q[0])/2, (p[1]+q[1])/2+18)
    pts = [p, m, q]; dashed(d, pts, WHITE, v, on=5, off=3, width=2)
    def ov(o):
        title(o, a, "Le plus proche", "est *très loin*", size=68)
        o.tag('PAPOUASIE', full(p), (300, 700), since(t, 'p9', 'papouasie'))
        o.tag('TONGA', full(q), (840, 1420), since(t, 'p9', 'papouasie', .5))
        o.card('DES MILLIERS', 'DE KILOMÈTRES', 540, 1600, since(t, 'p9', 'milliers', -.2))
    return ov

def operation(img, t, ship_y=176):
    sea(img, t, ship_y); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,350),(70,338),(150,354),(216,342),(216,H)], fill=(8,15,32), outline=(40,74,140))
    repair_ship(img, 70, ship_y+math.sin(t*1.6)*2, .55); return ImageDraw.Draw(img)

@shot(A('p10'))
def drag(img, t, a, dur):
    d = operation(img, t); x = lerp(50, 150, ease(a/dur))
    tube(img, (-20, 346), (236, 342), 6); d = ImageDraw.Draw(img)
    d.line([(22, 156), (x, 306)], fill=WHITE, width=1); grapnel(img, x, 338)
    def ov(o):
        title(o, a, "Un *grappin*", "au fond de l'eau", size=72)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p10', 'et', -.1))
def lift(img, t, a, dur):
    d = operation(img, t); y = lerp(338, 214, ease((a-.4)/(dur-.4)))
    pts = [(-20, 346), (60, 344), (140, y), (190, 344), (236, 342)]
    for p, q in zip(pts, pts[1:]): tube(img, p, q, 5)
    d = ImageDraw.Draw(img); d.line([(22, 156), (140, y-34)], fill=WHITE, width=1); grapnel(img, 140, y-2)
    def ov(o):
        title(o, a, "Il le *remonte*", size=84)
    return ov

@shot(A('p10', 'puis', -.2))
def splice(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 26, 112); u = ease(a/1.4)
    tube(img, (-30, 262), (66+14*u, 262), 22); tube(img, (150-14*u, 262), (246, 262), 22)
    d = ImageDraw.Draw(img)
    for k in range(5):
        y = 248+k*7; d.line([66+14*u, y, 92+14*u, 262+(k-2)*3], fill=ICE, width=2); d.line([150-14*u, y, 124-14*u, 262+(k-2)*3], fill=ICE, width=2)
    if u >= 1:
        for k in range(12):
            an = k/12*6.283+t*5; q = 5+((t*40+k*7) % 18); d.line([108, 262, 108+math.cos(an)*q, 262+math.sin(an)*q], fill=WHITE)
    def ov(o):
        title(o, a, "*Ressouder*", "le verre", size=90)
        o.card('FIL PAR FIL', 'UN PAR UN', 540, 1500, since(t, 'p10', 'puis', -.3))
    return ov


def globe_tonga(img, t, a, dark):
    night(img, t, ymax=384); globe(img, -172-12*(1-ease(a/1.4)), -18, 108, 258, 62+22*ease(a/1.6))
    d = ImageDraw.Draw(img); p = globe_xy(*TON, -172-12*(1-ease(a/1.4)), -18, 108, 258, 62+22*ease(a/1.6))
    if p: pin(d, p[0], p[1], t, (90,110,150) if dark else WHITE)
    return p

@shot(A('p0', 'pays', -.2))
def onemap(img, t, a, dur):
    globe_tonga(img, t, a, since(t, 'p0', 'disparu') > 0)
    def ov(o):
        title(o, a, "Un pays", "*entier*", size=92)
        o.card('PLUS', "D'INTERNET", 540, 1500, since(t, 'p0', 'disparu'))
    return ov

@shot(A('p1', 'passent', -.3))
def floor_(img, t, a, dur):
    d = abyss(img, t, glow=.5); tube(img, (-20, 322), (236, 306), 9); d = ImageDraw.Draw(img); bits(d, (-20, 322), (236, 306), t, 7)
    def ov(o):
        title(o, a, "Au *fond*", "des mers", size=96)
        o.card('PAR DES', 'CÂBLES', 540, 540, since(t, 'p1', 'cables', -.2))
    return ov

@shot(A('p3', 'jusquaux', -.3))
def fiji(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (181.6, -20.0, 20), (179.6, -19.0, 24), cable=1)
    pin(d, pf[0], pf[1], t, WHITE)
    def ov(o):
        title(o, a, "Jusqu'aux", "*Fidji*", size=92)
        o.tag('FIDJI', full(pf), (300, 1450), a)
        o.card('LONGUEUR', '827 KM', 540, 520, a-.3)
    return ov

@shot(A('p5', 'vivants', -.5))
def noanswer(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 108); phone(img, 108+math.sin(a*26)*2*(1-clamp(a)), 268, .85, t, cross=False)
    d = ImageDraw.Draw(img)
    for k in range(3):
        u = (t*.9+k/3) % 1; r = 14+u*30; d.arc([108-r, 262-r, 108+r, 262+r], -60, 60, fill=mix((226,236,255), (20,40,90), u), width=2); d.arc([108-r, 262-r, 108+r, 262+r], 120, 240, fill=mix((226,236,255), (20,40,90), u), width=2)
    def ov(o):
        title(o, a, "Sont-ils", "*vivants* ?", size=96)
        o.pix('SANS RÉPONSE', 540, 1620, 8, WHITE, a-.3)
    return ov

@shot(A('p6', 'si', -.2))
def deep(img, t, a, dur):
    sea(img, t, 180); repair_ship(img, 70, 180+math.sin(t*1.6)*2, .45)
    tube(img, (-20, 344), (236, 340), 6); d = ImageDraw.Draw(img); u = ease(a/.9)
    d.line([160, 184, 160, lerp(184, 334, u)], fill=WHITE, width=2)
    for y in range(184, int(lerp(184, 334, u)), 15): d.line([156, y, 164, y], fill=ICE)
    def ov(o):
        title(o, a, "Posé très", "*profond*", size=84)
        o.card('PLUS DE', '1 KM SOUS LA MER', 540, 540, a-.4)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p9', 'et', -.2))
def far(img, t, a, dur):
    night(img, t, ymax=384); lon = lerp(150, 172, ease(a/dur)); globe(img, lon, -14, 108, 260, 84); d = ImageDraw.Draw(img)
    for ll, c in ((PNG, ICE), (TON, WHITE)):
        p = globe_xy(*ll, lon, -14, 108, 260, 84)
        if p: pin(d, p[0], p[1], t, c)
    def ov(o):
        title(o, a, "Le plus proche", "est *très loin*", size=68)
        o.card('DES MILLIERS', 'DE KILOMÈTRES', 540, 1540, since(t, 'p9', 'milliers', -.2))
    return ov

@shot(A('p10', 'verre', -.5))
def fibres(img, t, a, dur):
    abyss(img, t, floor=0, glow=.65); section(img, 108, 256, 74, clamp(a/1.1), t)
    def ov(o):
        title(o, a, "Fil par *fil*", size=96)
        o.pix('UN PAR UN', 540, 620, 8, ICE, a-.3)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p11', 'prives', -.2))
def weeks(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 112)
    shaded(img, lambda d: d.rounded_rectangle([30, 184, 186, 340], 8, fill=255), RAMP_DARK, bevel=6)
    n = int(clamp((a-.3)/max(1.0, dur*.7))*38)
    for k in range(42):
        x = 40+(k % 7)*20; y = 198+(k//7)*23
        shaded(img, lambda d: d.rectangle([x, y, x+15, y+17], fill=255), RAMP_ICE if k < n else RAMP_BLUE, bevel=2)
    d = ImageDraw.Draw(img)
    for k in range(n):
        x = 40+(k % 7)*20; y = 198+(k//7)*23; d.line([x+3, y+3, x+12, y+14], fill=INK, width=2); d.line([x+12, y+3, x+3, y+14], fill=INK, width=2)
    def ov(o):
        title(o, a, "Privés de", "*leur câble*", size=80)
        o.card('PLUS DE', '5 SEMAINES', 540, 520, since(t, 'p11', 'cinq', -.3))
    return ov

@shot(A('p11'))
def total(img, t, a, dur):
    d, cam, pt, pf = pacific(img, t, a, dur, (-174, -20, 8), (-175.4, -21, 16), cable=1, broken=True)
    pin(d, pt[0], pt[1], t, (90,110,150))
    def ov(o):
        title(o, a, "Au *total*...", size=96)
        o.tag('TONGA', full(pt), (700, 1450), a)
    return ov

@shot(A('p12'))
def again(img, t, a, dur):
    d = abyss(img, t, glow=.45); u = ease(a/.7)
    tube(img, (-20, 286), (106-20*u, 286+18*u), 12); tube(img, (110+20*u, 286+18*u), (236, 286), 12); d = ImageDraw.Draw(img)
    for k in range(10):
        an = k/10*6.283+t*4; d.line([108, 290, 108+math.cos(an)*(8+(t*30+k*4) % 14), 290+math.sin(an)*(8+(t*30+k*4) % 14)], fill=WHITE)
    def ov(o):
        title(o, a, "Et ça", "*recommence*", size=88)
    return ov

@shot(A('p12', 'dans', -.2))
def breaks(img, t, a, dur):
    lines_world(img, t, a, dur, 1); d = ImageDraw.Draw(img); cam = camlerp((-20, 22, .78), (-30, 24, 1.0), a/dur)
    for k, ll in enumerate(((-40,45), (52,22), (-138,30), (-24,8))):
        if since(t, 'p12', 'quatre')-k*.22 > 0:
            x, y = cam(*ll); r = 6+(t*16+k*3) % 8; d.ellipse([x-r, y-r, x+r, y+r], outline=WHITE); d.line([x-4, y-4, x+4, y+4], fill=WHITE, width=2); d.line([x+4, y-4, x-4, y+4], fill=WHITE, width=2)
    def ov(o):
        title(o, a, "Pas si *rare*", size=92)
        o.card('ENVIRON', '4 PAR SEMAINE', 540, 1480, since(t, 'p12', 'quatre', -.1))
        o.pix("POINTS D'EXEMPLE", 540, 1610, 4, GREY, since(t, 'p12', 'quatre'))
    return ov

@shot(A('p12', 'souvent', -.2))
def fishing(img, t, a, dur):
    sea(img, t, 180); d = ImageDraw.Draw(img); d.polygon([(0,H),(0,346),(80,336),(160,350),(216,340),(216,H)], fill=(8,15,32), outline=(40,74,140))
    tube(img, (-20, 344), (236, 340), 6); d = ImageDraw.Draw(img); x = lerp(60, 130, ease(a/dur))
    shaded(img, lambda d: d.polygon([(x-30,180),(x+34,180),(x+24,196),(x-22,196)], fill=255), RAMP_BLUE, bevel=4)
    d = ImageDraw.Draw(img); d.line([x, 180, x, 156], fill=ICE, width=2); d.line([x-20, 196, x-66, 330], fill=WHITE)
    for i in range(7):
        d.line([x-66, 290+i*7, x-20-i*6, 338], fill=(150,200,255)); d.line([x-66+i*7, 290, x-20, 338-i*7], fill=(90,150,240))
    q = since(t, 'p12', 'ancre', -.2)
    if q > 0:
        ay = lerp(200, 320, ease(q/.6)); d.line([x+18, 196, x+40, ay-28], fill=WHITE); tube(img, (x+40, ay-28), (x+40, ay), 4, RAMP_ICE); d = ImageDraw.Draw(img)
        d.arc([x+22, ay-18, x+58, ay+12], 0, 180, fill=ICE, width=5)
    def ov(o):
        title(o, a, "Souvent : *pêche*", "ou *ancre*", size=68)
    return ov

@shot(A('p12', 'toi', -.2))
def reroute(img, t, a, dur):
    d = gridbg(img); spotlight(img, 108, 24, 110); d = ImageDraw.Draw(img)
    L_, R_ = (30, 262), (186, 262)
    routes_ = [[L_, (70,190), (146,190), R_], [L_, (108,262), R_], [L_, (70,330), (146,330), R_]]
    cut = since(t, 'p12', 'vois', -.2) > 0
    for k, pts in enumerate(routes_):
        d.line(pts, fill=(44,86,170), width=4)
        if k == 1 and cut:
            d.line([100, 254, 116, 270], fill=WHITE, width=3); d.line([116, 254, 100, 270], fill=WHITE, width=3); continue
        if k == 1 or since(t, 'p12', 'donnees', -.3) > 0 or not cut:
            for p, q in zip(pts, pts[1:]): bits(d, p, q, t*1.4, 3)
    for p in (L_, R_): sphere(img, p[0], p[1], 16, RAMP_ICE)
    def ov(o):
        title(o, a, "Un *autre chemin*", size=76)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1780-180, 4, GREY, a-.3)
        o.card('TOI, TU NE VOIS', 'RIEN', 540, 520, since(t, 'p12', 'vois', -.1))
    return ov

@shot(A('p12', 'donnees', -.2))
def normal(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 108); phone(img, 108, 268, .8+.1*ease(a/1.0), t, bars=4, cross=False)
    def ov(o):
        title(o, a, "Tout semble", "*normal*", size=92)
        o.card('TES DONNÉES', 'PASSENT AILLEURS', 540, 540, a-.3)
    return ov

@shot(A('p12', 'mais', -.2))
def only(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=200); d = ocean(img, t, 300)
    shaded(img, lambda d: d.ellipse([112, 272, 204, 318], fill=255), RAMP_DARK, bevel=9)
    d = ImageDraw.Draw(img); d.line([158, 272, 158, 250], fill=ICE, width=2); d.polygon([(158,250),(176,256),(158,262)], fill=WHITE)
    tube(img, (-20, 356), (148, 312), 5); d = ImageDraw.Draw(img); bits(d, (-20, 356), (148, 312), t, 5)
    def ov(o):
        title(o, a, "Mais certains", "n'en ont *qu'un*", size=72)
        o.punch([('UN SEUL', 170, True)], since(t, 'p12', 'quun', -.2), y=520)
    return ov

@shot(A('p13'))
def andyou(img, t, a, dur):
    globe_tonga(img, t, a, False)
    def ov(o):
        title(o, a, "Et *toi*...", size=110)
    return ov

@shot(A('p13', 'combien', -.2))
def you(img, t, a, dur):
    night(img, t, ymax=240); spotlight(img, 108, 12, 92, y0=60); streaks(img, t, 3, 14); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,330),(216,316),(216,H)], fill=(4,8,20))
    phone(img, 108, 272, .66+.1*ease(a/dur), t)
    def ov(o):
        title(o, a, "Sans *internet*", size=88)
        o.card('TU TIENDRAIS', 'COMBIEN DE TEMPS ?', 540, 520, since(t, 'p13', 'combien', -.1))
    return ov

@cover
def couverture(img):
    d = abyss(img, 1, glow=.7); tube(img, (-20, 312), (84, 280), 15); tube(img, (132, 284), (236, 250), 15); d = ImageDraw.Draw(img)
    for k in range(12):
        an = k/12*6.283; d.line([108+math.cos(an)*10, 282+math.sin(an)*10, 108+math.cos(an)*22, 282+math.sin(an)*22], fill=WHITE, width=2)
    return lambda o: title(o, 9, "Les câbles", "*sous la mer*", size=120, y=560)

SFX += [('hook', .5, 'Impact, heavy, on a hard surface', .8), ('ninetynine', .05, 'Number landing', .7), ('light', .1, 'Shimmer, medium, sparkle', .5),
        ('blast', .1, 'Rumble, long', .9), ('silence', .5, 'Signal drop', .7), ('avalanche', .2, 'Faller, 2 s, strong', .5),
        ('speed', .05, 'Boom hit, medium', .7), ('needship', .1, 'Splash', .5), ('splice', 1.4, 'Latch, light', .7), ('breaks', .3, 'Alert, soft', .5)]

if __name__ == '__main__': main()
