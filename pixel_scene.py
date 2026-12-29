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

def operation(img, t, ship_y=176):
    sea(img, t, ship_y); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,350),(70,338),(150,354),(216,342),(216,H)], fill=(8,15,32), outline=(40,74,140))
    repair_ship(img, 70, ship_y+math.sin(t*1.6)*2, .55); return ImageDraw.Draw(img)

# ---------- scènes longues : une image reste, les choses arrivent dedans (comme les vidéos du propriétaire) ----------
def titles(o, t, *seq):
    """(instant, lignes...) : le titre change avec la phrase, l'image reste."""
    cur = [s for s in seq if t >= s[0]] or [seq[0]]
    s = cur[-1]; title(o, max(0, t-s[0])+.01, *s[1:], size=72)

def fade(a, d=.5): return clamp(a/d)

def palm(img, x, y, t, s=1.0):
    d = ImageDraw.Draw(img); top = (x+5*s+math.sin(t*1.3+x)*1.2, y-26*s)
    d.line([x, y, x+2*s, y-13*s, *top], fill=(10,20,44), width=max(2, int(2.5*s)))
    for dx, dy in ((-13,3),(-9,-6),(1,-9),(10,-5),(13,4)):
        d.line([top, (top[0]+dx*s*.6, top[1]+dy*s*.6-2), (top[0]+dx*s, top[1]+dy*s+2)], fill=(58,122,222), width=2)

SEAY = 232
def island(img, t, lit=1.0, cable=True, gap=0.0, blast=0.0, ash=0.0):
    """Coupe : ciel, île habitée, mer, fond, câble qui part de l'île vers la gauche."""
    night(img, t, bottom=mix((34,72,150), (110,160,240), blast), ymax=SEAY-20)
    vgrad(img, [(0, (26,58,126)), (1, (4,9,24))], SEAY, H); d = ImageDraw.Draw(img); r = random.Random(31)
    for i in range(60):
        x = (r.random()*W+t*4+math.sin(t+i)*3) % W; y = SEAY+4+r.random()*30; d.line([x, y, x+4, y], fill=(70,120,210))
    for i in range(30):
        x = r.randrange(W); y = (r.random()*(H-SEAY)-t*7) % (H-SEAY-10)+SEAY+6; d.point((x, y), fill=(90,140,220))
    d.polygon([(0,H),(0,356),(30,350),(70,362),(120,354),(160,340),(216,300),(216,H)], fill=(8,15,32), outline=(40,74,140))
    for x in (18, 52, 97, 134):
        for k in range(3): d.line([x+k*3, 366, x+k*3+math.sin(t*1.5+k+x)*3, 352-k*3], fill=(30,66,130))
    shaded(img, lambda d: d.polygon([(98,SEAY+2),(122,SEAY-12),(160,SEAY-20),(196,SEAY-14),(216,SEAY-18),(216,H),(196,H),(176,300),(140,262)], fill=255), RAMP_DARK, bevel=9)
    for x, y, s in ((118, SEAY-11, .8), (204, SEAY-15, 1.0), (170, SEAY-18, .7)): palm(img, x, y, t, s)
    d = ImageDraw.Draw(img)
    for i, x in enumerate((134, 150, 186)):
        y = SEAY-15-(i == 1)*4
        d.polygon([(x-7,y),(x-7,y-9),(x,y-15),(x+7,y-9),(x+7,y)], fill=(22,44,92), outline=ICE)
        d.rectangle([x-2, y-6, x+2, y-1], fill=(226,240,255) if lit > (i+1)/4 else (6,11,28))
    if cable:
        g = 16*ease(gap)
        a = [(-12,352),(46,347),(78-g,350)]; b = [(84+g,350+g*.4),(124,336),(146,300),(140,SEAY)]
        for p, q in zip(a, a[1:]): tube(img, p, q, 4, RAMP_ICE)
        if gap <= 0: tube(img, a[-1], b[0], 4, RAMP_ICE)
        for p, q in zip(b, b[1:]): tube(img, p, q, 3 if q[1] < 300 else 4, RAMP_ICE)
        d = ImageDraw.Draw(img)
        if lit > .5:
            path = a+b
            for p, q in zip(path, path[1:]): bits(d, q, p, t*.8, 2, BLUE)
        if 0 < gap:
            for k in range(12):
                an = k/12*6.283+t*4; q = 4+((t*24+k*5) % 13); d.line([81, 349, 81+math.cos(an)*q, 349+math.sin(an)*q], fill=WHITE if k % 2 else ICE)
    if ash > 0:
        r = random.Random(3)
        for i in range(int(44*ash)):
            x = 34+(r.random()-.5)*(20+70*ash)+math.sin(t+i)*3; y = SEAY+20-r.random()*150*ease(ash)-((t*14+i*5) % 16)
            sphere(img, x, y, 3+r.random()*9*ash, RAMP_DARK if i % 3 else RAMP_BLUE)

def volcano_under(img, t, hot):
    shaded(img, lambda d: d.polygon([(-6,372),(22,316),(30,306),(44,306),(52,316),(74,366)], fill=255), RAMP_DARK, bevel=7)
    d = ImageDraw.Draw(img)
    if hot: d.ellipse([27, 301, 47, 311], fill=(226,240,255))
    for i in range(4):
        u = (t*.6+i/4) % 1; d.ellipse([34-u*8, 300-u*46, 40-u*8, 306-u*46], outline=ICE)

# --- 1. L'île s'éteint, le câble casse ---
@shot(0)
def ileouverture(img, t, a, dur):
    off = since(t, 'p0', 'disparu', .1); cut = since(t, 'p0', 'casse', -.1)
    island(img, t, lit=1-clamp(off/.8), gap=clamp(cut/.5))
    def ov(o):
        if t < A('p0', 'et', -.2):
            o.punch([('UN PAYS', 130, False), ('SANS', 170, True), ('INTERNET', 130, False)], a+.5, y=170)
        else:
            titles(o, t, (A('p0', 'et', -.2), "Une seule *chose*..."), (A('p0', 'cable', -.2), "Un *câble* cassé"))
            o.card('AU FOND DE', "L'OCÉAN", 540, 440, since(t, 'p0', 'fond'))
        o.card('', 'HORS LIGNE', 800, 760, off-.2, size=44)
    return ov

# --- 2. Le monde : satellite barré, les câbles se tracent ---
@shot(A('p1'))
def monde(img, t, a, dur):
    real = since(t, 'p1', 'realite')
    cam = camlerp((-20, 18, .95), (-28, 22, 1.12), a/dur); d = draw_map(img, cam, atlas=C50)
    routes = [((-74,40),(-5,50)), ((-80,26),(-38,-4)), ((-9,39),(-17,15)), ((-5,36),(20,34)), ((-17,15),(8,4)), ((-118,34),(-158,21)), ((-38,-4),(-9,39)), ((-74,40),(-9,39))]
    for k, (p, q) in enumerate(routes):
        v = clamp((real-.4-k*.45)/.8)
        if v <= 0: continue
        pts = [cam(lerp(p[0], q[0], i/8), lerp(p[1], q[1], i/8)+math.sin(i/8*math.pi)*6) for i in range(9)]
        dashed(d, pts, WHITE if k % 2 else ICE, v, on=6, off=2, width=2, phase=-t*24)
    sx, sy = 40+a*13, 150
    station(d, sx, sy, 1.0)
    if real < 0:
        for k in range(3):
            u = (t*.9+k/3) % 1; d.arc([sx-u*44, sy-u*44, sx+u*44, sy+u*44], 60, 120, fill=ICE, width=2)
    else:
        d.line([sx-20, sy-14, sx+20, sy+14], fill=WHITE, width=4); d.line([sx+20, sy-14, sx-20, sy+14], fill=WHITE, width=4)
    def ov(o):
        titles(o, t, (A('p1'), "Internet par *satellite* ?"), (A('p1', 'realite', -.3), "En réalité..."), (A('p1', 'au', -.2), "Au *fond* des mers"))
        q = since(t, 'p1', '99', -.1)
        if q > 0:
            o.punch([('99 %', 230, True)], q, y=1280)
            o.pix('DES DONNÉES ENTRE CONTINENTS', 540, 1590, 4, ICE, q-.4)
    return ov

# --- 3. Le câble s'ouvre ---
@shot(A('p2'))
def cable(img, t, a, dur):
    d = abyss(img, t, floor=334, glow=.6)
    open_ = ease(since(t, 'p2', 'dedans', -.2)/.9); light_ = since(t, 'p2', 'transportent', -.3)
    end = 236-112*open_
    tube(img, (-30, 306), (end, 268), 20)
    d = ImageDraw.Draw(img); d.line([40, 268, 46, 310], fill=(6,11,28), width=2)
    if open_ > 0:
        section(img, end+4+30*open_, 262, 20+34*open_, clamp(since(t, 'p2', 'fils', -.2)/.8), t)
    d = ImageDraw.Draw(img)
    if light_ > 0:
        for k in range(5):
            y0 = 340+k*7; pts = [(x, y0+math.sin(x/30+k)*3) for x in range(-4, 222, 6)]; d.line(pts, fill=(44,86,170), width=2)
            for i in range(3):
                x = ((t*150+i*80+k*37) % 250)-15
                if x < light_*260: d.line([x-10, y0+math.sin(x/30+k)*3, x, y0+math.sin(x/30+k)*3], fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p2'), "Au *large*..."), (A('p2', 'et', -.2), "Et *dedans* ?"), (A('p2', 'transportent', -.3), "Tes messages en *lumière*"))
        if open_ <= 0: o.card('PAS BEAUCOUP PLUS QUE', "UN TUYAU D'ARROSAGE", 540, 460, since(t, 'p2', 'larges', -.2), size=54)
        o.pix('FILS DE VERRE', 540, 440, 7, ICE, since(t, 'p2', 'fils', -.1))
        o.pix('FINS COMME DES CHEVEUX', 540, 540, 5, WHITE, since(t, 'p2', 'fins', -.1))
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1640, 4, GREY, since(t, 'p2', 'dedans'))
    return ov

# --- 4. La carte : les Tonga et leur unique câble ---
@shot(A('p3'))
def carte(img, t, a, dur):
    zoom = since(t, 'p3', 'et', -.2)
    if zoom < 0:
        cam = camlerp((-172, -16, 2.6), (-175, -20, 8), a/max(1, A('p3', 'et', -.2)-A('p3')))
    else:
        cam = camlerp((-175, -20, 8), (-178.4, -20.4, 17), zoom/1.4)
    d = draw_map(img, cam, fills={'Tonga': (120,190,255), 'Fiji': (58,122,222)}); pt, pf = cam(*TON), cam(*FIJ)
    u = clamp(since(t, 'p3', 'seul')/2.0)
    if u > 0: dashed(d, [pt, ((pt[0]+pf[0])/2, max(pt[1], pf[1])+12), pf], WHITE, u, on=6, off=2, width=3, phase=-t*20)
    pin(d, pt[0], pt[1], t, WHITE)
    def ov(o):
        titles(o, t, (A('p3'), "Les *Tonga*"), (A('p3', 'et', -.2), "*Un seul* câble"))
        if t < A('p3', 'et', -.2):
            o.card('ENVIRON', '100 000 HABITANTS', 540, 440, since(t, 'p3', 'cent', -.2))
        o.tag('LES TONGA', full(pt), (760, 1500), since(t, 'p3', 'des'))
        if u >= 1: o.tag('FIDJI', full(pf), (270, 640), since(t, 'p3', 'fidji', -.2))
        o.card('UN CÂBLE DE', '827 KM', 540, 440, since(t, 'p3', 'fidji', .2))
    return ov

# --- 5. Retour sur l'île : le volcan ---
@shot(A('p4'))
def eruption(img, t, a, dur):
    boom = since(t, 'p4', 'explose', -.1); rien = since(t, 'p4', 'plus', -.2)
    b = clamp(1-abs(boom-.3)/1.0) if boom > 0 else 0
    island(img, t, lit=1-clamp(rien/.6), gap=clamp(since(t, 'p4', 'vite')/.4), blast=b*.7, ash=clamp(boom/2.2))
    volcano_under(img, t, boom > 0)
    if 0 < boom < 1.4:
        d = ImageDraw.Draw(img); r = 8+boom*90; d.arc([37-r, 306-r, 37+r, 306+r], 180, 360, fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p4'), "*15 janvier* 2022"), (A('p4', 'un', -.2), "Un volcan *sous la mer*"), (A('p4', 'et', -.2), "Et très vite..."))
        if 0 < since(t, 'p4', 'violence', -.3) < A('p4', 'et')-A('p4', 'violence')+.3: o.card('UNE VIOLENCE', 'RARE', 540, 460, since(t, 'p4', 'violence', -.3))
        o.pix('PLUS RIEN', 540, 470, 13, WHITE, rien)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1660, 4, GREY, a-.3)
    return ov

# --- 6. Deux rives : les familles ---
@shot(A('p5'))
def rives(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=200); d = ocean(img, t, 300)
    shaded(img, lambda d: d.ellipse([-60, 276, 92, 372], fill=255), RAMP_DARK, bevel=12)
    shaded(img, lambda d: d.ellipse([124, 276, 276, 372], fill=255), RAMP_DARK, bevel=12)
    for x, y, s in ((8, 286, 1.3), (208, 286, 1.2)): palm(img, x, y, t, s)
    n4 = since(t, 'p5', 'quatre', -.2)
    for i, x in enumerate((24, 40, 56, 72, 88)):
        if since(t, 'p5', 'que', -.2)-i*.15 > 0: house(img, x-4, 338+(i % 2)*16, i < 4 and n4-i*.2 > 0)
    d = ImageDraw.Draw(img); person(d, 58, 281, 1.7, rim=ICE); person(d, 172, 281, 2.0, rim=ICE)
    ask = since(t, 'p5', 'vivants', -.6)
    pts = [(166, 236), (112, 188), (60, 240)]
    dashed(d, pts, WHITE, clamp(a/2.0), on=4, off=4, width=2, phase=-t*10)
    if a > 2.0: d.line([102, 180, 122, 198], fill=ICE, width=5); d.line([122, 180, 102, 198], fill=ICE, width=5)
    money_ = since(t, 'p5', 'largent', -.2)
    if money_ > 0:
        d.rectangle([106, 208, 112, 300], fill=(58,122,222), outline=WHITE)
        for k in range(4):
            u = min((money_*.6+k*.22) % 1.1, 1.0); x = lerp(170, 120, u); y = 262+math.sin(u*math.pi)*-16+k*4
            shaded(img, lambda d: d.ellipse([x-7, y-7, x+7, y+7], fill=255), RAMP_ICE, bevel=3)
    def ov(o):
        titles(o, t, (A('p5'), "À *l'étranger*..."), (A('p5', 'et', -.2), "L'argent *n'arrive plus*"))
        if t < A('p5', 'et', -.2): o.card('MES PROCHES SONT-ILS', 'VIVANTS ?', 540, 470, ask)
        else:
            o.pix('4 SUR 5', 540, 450, 13, ICE, n4)
            o.pix('FOYERS LE REÇOIVENT', 540, 560, 5, WHITE, since(t, 'p5', 'foyers', -.1))
    return ov

# --- 7. L'enquête : navire, sonar, puis l'avalanche dans la même image ---
def seabed(img, t, flow, broke, bury=0.0):
    night(img, t, bottom=(36,76,154), ymax=150); vgrad(img, [(0, (30,66,140)), (1, (4,9,24))], 180, H); d = ImageDraw.Draw(img); r = random.Random(9)
    for i in range(50):
        x = (r.random()*W+t*4) % W; y = 182+r.random()*26; d.line([x, y, x+4, y], fill=(70,120,210))
    shaded(img, lambda d: d.polygon([(0,238),(20,238),(36,250),(96,330),(216,346),(216,H),(0,H)], fill=255), RAMP_DARK, bevel=11)
    xs = [(112,336),(148,340),(184,343),(224,346)]
    for i, (p, q) in enumerate(zip(xs, xs[1:])):
        g = 7*clamp((broke-i*.5)/.3)
        tube(img, (p[0]+g, p[1]-g*.4), (q[0]-g, q[1]+g*.4), 4, RAMP_ICE)
    d = ImageDraw.Draw(img)
    r = random.Random(5); path = [(26,236), (58,268), (96,322), (160,338), (230,344)]
    for i in range(80):
        q = clamp(flow*1.3-r.random()*.5)*(len(path)-1)
        ox, oy = (r.random()-.5)*26, r.random()*22; rad = 3+r.random()*8
        if q <= 0: continue
        k = min(int(q), len(path)-2); f = q-k
        sphere(img, lerp(path[k][0], path[k+1][0], f)+ox, lerp(path[k][1], path[k+1][1], f)-oy+(math.sin(t*9+i)*2 if flow < 1 else 0), rad, RAMP_BLUE if i % 3 else RAMP_ICE)
    if bury > 0:
        top = 362-54*ease(bury)
        shaded(img, lambda d: d.polygon([(70,H),(96,top+22),(130,top+4),(176,top+10),(216,top-2),(216,H)], fill=255), RAMP_DARK, bevel=8)
        d = ImageDraw.Draw(img); d.line([118, 340, 224, 346], fill=(90,150,240), width=1)

@shot(A('p6'))
def enquete(img, t, a, dur):
    go = since(t, 'p7', 'en', -.2); flow = clamp(go/(A('p7', 'grace')-A('p7')+1.5)); broke = since(t, 'p7', 'lache', -.4)
    seabed(img, t, flow, broke)
    repair_ship(img, 112+math.sin(t*.7)*3, 182+math.sin(t*1.6)*1.5, .48)
    d = ImageDraw.Draw(img)
    if go < 0:
        for k in range(4):
            u = (a*.6+k/4) % 1; r = 10+u*130; d.arc([112-r, 188-r, 112+r, 188+r], 55, 125, fill=mix((226,236,255), (40,86,170), u), width=2)
    def ov(o):
        titles(o, t, (A('p6'), "Qu'est-ce qui l'a *cassé* ?"), (A('p6', 'des', -.2), "Des scientifiques *enquêtent*"),
               (A('p7'), "Une *avalanche* sous la mer"), (A('p7', 'grace', -.2), "Le secret : *l'heure*"))
        if go < 0: o.punch([('?', 300, True)], since(t, 'p6', 'casser', -.2), y=380) if since(t, 'p6', 'des') < 0 else None
        o.pix('ROCHES ET CENDRES', 540, 470, 6, ICE, go if t < A('p7', 'grace', -.2) else 0)
        for i, x in enumerate((600, 880)):
            o.card('', 'COUPÉ', x, 1490+i*90, broke-i*.5, size=34)
        if since(t, 'p7', 'jusqua', -.3) <= 0: o.card('LES CHERCHEURS CALCULENT', 'SA VITESSE', 540, 470, since(t, 'p7', 'calcule', -.2))
        o.punch([('122 KM/H', 190, True)], since(t, 'p7', 'jusqua', -.2), y=390)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1650, 4, GREY, a-.3)
    return ov

# --- 8. Même fond : tout est enseveli ---
@shot(A('p8'))
def enseveli(img, t, a, dur):
    deep_ = since(t, 'p8', 'vingt', -.3)
    seabed(img, t, 1.0, 9, clamp(since(t, 'p8', 'ensevelis', -.4)/1.4))
    repair_ship(img, 112+math.sin(t*.7)*3, 182+math.sin(t*1.6)*1.5, .48)
    if deep_ > 0:
        d = ImageDraw.Draw(img); y = lerp(312, 342, ease(deep_/.5)); d.line([190, 312, 190, y], fill=WHITE, width=2)
        for yy in (312, y): d.line([184, yy, 196, yy], fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p8'), "Des *dizaines* de km"), (A('p8', 'parfois', -.2), "Parfois *enseveli*"))
        if deep_ <= 0: o.card('CÂBLE', 'ARRACHÉ', 540, 470, since(t, 'p8', 'arraches', -.2))
        o.card('SOUS', '20 MÈTRES', 540, 470, deep_)
    return ov

# --- 9. Le navire traverse le Pacifique sur la carte ---
@shot(A('p9'))
def voyage(img, t, a, dur):
    cam = camlerp((158, -12, 4.0), (172, -16, 3.6), a/dur); d = draw_map(img, cam, fills={'Papua New Guinea': (58,122,222), 'Tonga': (120,190,255)})
    p, q = cam(*PNG), cam(*TON); m = ((p[0]+q[0])/2, (p[1]+q[1])/2+22); pin(d, q[0], q[1], t, ICE)
    u = clamp(since(t, 'p9', 'papouasie', -.6)/max(1.5, A('p10')-A('p9', 'papouasie')+.3))
    dashed(d, [p, m, q], WHITE, u, on=5, off=3, width=2)
    if u < .5: x, y = lerp(p[0], m[0], u*2), lerp(p[1], m[1], u*2)
    else: x, y = lerp(m[0], q[0], u*2-1), lerp(m[1], q[1], u*2-1)
    repair_ship(img, x, y, .34)
    def ov(o):
        titles(o, t, (A('p9'), "Un *navire spécial*"), (A('p9', 'et', -.2), "Il est *très loin*"))
        o.tag('PAPOUASIE', full(p), (300, 700), since(t, 'p9', 'papouasie', -.2))
        o.tag('TONGA', full(q), (850, 1500), a-.5)
        o.card('DES MILLIERS', 'DE KILOMÈTRES', 540, 440, since(t, 'p9', 'milliers', -.2))
    return ov

# --- 10. La réparation, dans une seule image ---
@shot(A('p10'))
def reparation(img, t, a, dur):
    d = operation(img, t)
    hook_ = since(t, 'p10', 'et', -.3); solder = since(t, 'p10', 'puis', -.2); down = since(t, 'p10', 'un', 1.0) if False else 0
    drop = ease(a/max(1.0, A('p10', 'et')-A('p10')))
    lift_ = ease(hook_/1.6)
    y = lerp(346, 250, lift_)
    pts = [(-20, 346), (60, 345), (140, y), (190, 344), (236, 342)]
    for p, q in zip(pts, pts[1:]): tube(img, p, q, 5)
    d = ImageDraw.Draw(img)
    gx, gy = lerp(46, 140, drop), lerp(180, y-4, drop)
    d.line([(22, 156), (gx, gy-30)], fill=WHITE, width=1); grapnel(img, gx, gy)
    z = ease(solder/.6)
    if z > 0:
        R = 58*z; cx, cy = 140, 268
        sphere(img, cx, cy, R, RAMP_DARK); d = ImageDraw.Draw(img); d.ellipse([cx-R, cy-R, cx+R, cy+R], outline=ICE, width=2)
        for k in range(5):
            yy = cy+(k-2)*11*z; done = since(t, 'p10', 'fils', -.3)-k*.45
            g = 14*(1-clamp(done/.4))
            d.line([cx-R*.8, yy, cx-g, yy], fill=WHITE, width=2); d.line([cx+g, yy, cx+R*.8, yy], fill=WHITE, width=2)
            if 0 < done < .9:
                for j in range(8):
                    an = j/8*6.283+t*6; d.line([cx, yy, cx+math.cos(an)*8, yy+math.sin(an)*8], fill=ICE)
            elif done >= .9: d.ellipse([cx-3, yy-3, cx+3, yy+3], fill=ICE)
    def ov(o):
        titles(o, t, (A('p10'), "Un *grappin*"), (A('p10', 'et', -.2), "Il le *remonte*"), (A('p10', 'puis', -.2), "*Ressouder* le verre"))
        o.pix('UN PAR UN', 540, 450, 9, ICE, since(t, 'p10', 'un', -.1) if solder > 1.0 else solder-1.4)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1660, 4, GREY, a-.3)
    return ov

# --- 11. L'île se rallume ---
@shot(A('p11'))
def retour(img, t, a, dur):
    on = since(t, 'p11', 'semaines', .2)
    island(img, t, lit=clamp(on/.6), gap=1-clamp(on/.4))
    def ov(o):
        titles(o, t, (A('p11'), "Au *total*..."))
        n = int(38*clamp((t-A('p11'))/max(1.0, A('p11', 'semaines')-A('p11'))))
        o.pix(f'JOUR {n}', 540, 390, 10, WHITE, 1)
        o.card('COUPÉS DU CÂBLE PLUS DE', '5 SEMAINES', 540, 560, since(t, 'p11', 'cinq', -.3))
    return ov

# --- 12. Le monde : pannes, causes, détour, puis un seul câble ---
@shot(A('p12'))
def pannes(img, t, a, dur):
    cam = camlerp((-20, 26, 1.0), (-34, 30, 1.25), a/dur); d = draw_map(img, cam, atlas=C50)
    routes = [((-74,40),(-5,50)), ((-74,40),(-9,39)), ((-80,26),(-38,-4)), ((-38,-4),(-9,39)), ((-9,39),(-17,15))]
    alt = since(t, 'p12', 'vois', -.3)
    for k, (p, q) in enumerate(routes):
        pts = [cam(lerp(p[0], q[0], i/8), lerp(p[1], q[1], i/8)+math.sin(i/8*math.pi)*6) for i in range(9)]
        if k == 0 and alt > -.3: dashed(d, pts, (40,70,130), 1, on=4, off=4, width=2)
        else: dashed(d, pts, ICE if k == 1 and alt > 0 else WHITE, 1, on=6, off=2, width=3 if k == 1 and alt > 0 else 2, phase=-t*(60 if k == 1 and alt > 0 else 20))
    for k, ll in enumerate(((-40,50), (-60,8), (-22,30), (12,36))):
        if since(t, 'p12', 'quatre', -.2)-k*.35 > 0:
            x, y = cam(*ll); r = 6+(t*16+k*3) % 8; d.ellipse([x-r, y-r, x+r, y+r], outline=WHITE); d.line([x-4, y-4, x+4, y+4], fill=WHITE, width=2); d.line([x+4, y-4, x-4, y+4], fill=WHITE, width=2)
    cause = since(t, 'p12', 'peche', -.4)
    if cause > 0 and alt <= 0:
        ox = lerp(-100, 0, ease(cause/.5))
        shaded(img, lambda d: d.rounded_rectangle([30+ox, 270, 186+ox, 368], 8, fill=255), RAMP_DARK, bevel=5)
        d = ImageDraw.Draw(img); d.line([36+ox, 300, 180+ox, 300], fill=ICE)
        shaded(img, lambda d: d.polygon([(52+ox,290),(104+ox,290),(96+ox,304),(60+ox,304)], fill=255), RAMP_BLUE, bevel=3)
        d = ImageDraw.Draw(img)
        for i in range(6): d.line([48+ox, 326+i*5, 84+ox-i*5, 356], fill=(150,200,255)); d.line([48+ox+i*6, 326, 84+ox, 356-i*6], fill=(90,150,240))
        d.line([70+ox, 304, 48+ox, 326], fill=WHITE); tube(img, (36+ox, 360), (180+ox, 360), 4, RAMP_ICE)
        if since(t, 'p12', 'ancre', -.3) > 0:
            ay = lerp(306, 354, ease(since(t, 'p12', 'ancre', -.3)/.5)); d = ImageDraw.Draw(img)
            tube(img, (148+ox, ay-28), (148+ox, ay), 3, RAMP_ICE); d = ImageDraw.Draw(img); d.arc([132+ox, ay-16, 164+ox, ay+8], 0, 180, fill=ICE, width=4)
    one = since(t, 'p12', 'mais', -.2)
    if one > 0:
        u = ease(one/.6); yy = lerp(420, 300, u)
        shaded(img, lambda d: d.rounded_rectangle([30, yy-30, 186, yy+68], 8, fill=255), RAMP_DARK, bevel=5)
        shaded(img, lambda d: d.ellipse([120, yy+8, 176, yy+38], fill=255), RAMP_BLUE, bevel=6)
        palm(img, 150, yy+14, t, .9); tube(img, (34, yy+52), (126, yy+26), 4, RAMP_ICE); d = ImageDraw.Draw(img); bits(d, (34, yy+52), (126, yy+26), t, 4)
    def ov(o):
        titles(o, t, (A('p12'), "Et ça *recommence*"), (A('p12', 'toi', -.2), "Un *autre chemin*"), (A('p12', 'mais', -.2), "Certains n'en ont *qu'un*"))
        if alt <= -.3: o.card('ENVIRON', '4 PANNES PAR SEMAINE', 540, 440, since(t, 'p12', 'quatre', -.1), size=58)
        elif one <= 0: o.card('TOI, TU NE VOIS', 'RIEN', 540, 440, alt)
        if cause > .5 and since(t, 'p12', 'toi') < 0: o.pix('PÊCHE OU ANCRE', 540, 1330, 6, WHITE, cause-.5)
        o.pix('POINTS D\'EXEMPLE', 540, 1650, 4, GREY, since(t, 'p12', 'quatre') if one <= 0 else 0)
    return ov

# --- 13. La question ---
@shot(A('p13'))
def fin(img, t, a, dur):
    island(img, t, lit=0, cable=True, gap=1)
    d = ImageDraw.Draw(img); person(d, 168, SEAY-19, 1.6+.3*ease(a/dur), rim=WHITE)
    def ov(o):
        titles(o, t, (A('p13'), "Et *toi*..."))
        o.card('SANS INTERNET, TU TIENDRAIS', 'COMBIEN DE TEMPS ?', 540, 480, since(t, 'p13', 'combien', -.2), size=58)
    return ov

@cover
def couverture(img):
    d = abyss(img, 1, glow=.7); tube(img, (-20, 312), (84, 280), 15); tube(img, (132, 284), (236, 250), 15); d = ImageDraw.Draw(img)
    for k in range(12):
        an = k/12*6.283; d.line([108+math.cos(an)*10, 282+math.sin(an)*10, 108+math.cos(an)*22, 282+math.sin(an)*22], fill=WHITE, width=2)
    return lambda o: title(o, 9, "Les câbles", "*sous la mer*", size=120, y=560)

SFX += [('ileouverture', 3.2, 'Power down', .6), ('monde', .2, 'Whoosh, slow and soft', .6), ('cable', .1, 'Shimmer, medium, soft', .4),
        ('eruption', 3.0, 'Rumble, long', .9), ('enquete', 1.6, 'Blip, subtle', .5), ('enseveli', .4, 'Impact, deep, on a soft surface', .7),
        ('voyage', .2, 'Splash', .5), ('reparation', 3.0, 'Latch, light', .7), ('retour', 3.0, 'Power up', .6), ('pannes', 1.0, 'Alert, soft', .4)]

if __name__ == '__main__': main()
