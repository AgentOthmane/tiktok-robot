"""Vidéo « frontières absurdes » (modèle du format pixel). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *

# ----- repères géographiques -----
BT = [(33.17,22.0),(34.08,22.0),(34.01,21.88),(33.95,21.76),(33.70,21.73),(33.50,21.80),(33.30,21.93)]
HAL = [(34.08,22.0),(36.90,22.0),(36.55,22.35),(36.2,22.65),(35.85,22.95),(35.62,23.14),(34.9,22.62)]
ADMIN = [(31.35,22.0),(31.45,22.19),(31.6,22.23),(31.5,22.0),(33.17,22.0),(33.30,21.93),(33.50,21.80),(33.70,21.73),(33.95,21.76),(34.01,21.88),(34.08,22.0),(34.9,22.62),(35.62,23.14)]
POL = [(24.98,22.0),(36.9,22.0)]
EG = ('Egypt', 'Sudan', 'Bir Tawil')
NOMS = {'Egypt': 'Egypt'}

def nile_map(img, cam, egypt=LAND2, sudan=LAND):
    d = draw_map(img, cam, fills={'Egypt': egypt, 'Sudan': sudan, 'Bir Tawil': sudan}, noedge=EG)
    d.polygon([cam(*p) for p in BT], fill=sudan if sudan != egypt else LAND)
    return d
def poly(d, cam, pts, fill, outline=None):
    d.polygon([cam(*p) for p in pts], fill=fill, outline=outline)
def bt_pulse(d, cam, t):
    u = .5+.5*math.sin(t*6)
    poly(d, cam, BT, mix((140,190,255), WHITE, u), INK)

# =============== 1. accroche : le globe ===============
@shot(0)
def globe_hook(img, t, a, dur):
    d = ImageDraw.Draw(img); vgrad(img, [(0, NIGHT), (1, DEEP)]); stars(ImageDraw.Draw(img), t, 384)
    u = ease(a/2.6); R = 74+22*u
    lon = -55+88*u + a*1.4; globe(img, lon, 18, 108, 214, R)
    d = ImageDraw.Draw(img)
    if a > 1.7:
        dx = (33.7-lon)*.0; la0 = math.radians(18); la = math.radians(21.9); dl = math.radians(33.7-lon)
        x = 108+R*math.cos(la)*math.sin(dl); y = 214-R*(math.cos(la0)*math.sin(la)-math.sin(la0)*math.cos(la)*math.cos(dl))
        pin(d, x, y, t)
    def ov(o):
        o.title([L("Un endroit dont"), L("*personne* ne veut")], a+.5, y=200, size=78)
        if a > 2.2: o.pix('AUCUN PAYS', 540, 1620, 9, ICE, a-2.2)
    return ov

@shot(A('p0', 'et'))
def teaser(img, t, a, dur):
    vgrad(img, [(0, NIGHT), (.6, DEEP), (1, NIGHT)]); d = ImageDraw.Draw(img); stars(d, t, 384)
    r = random.Random(5)
    pieces = [(30,110,88,150),(126,128,186,188),(40,210,96,262),(120,232,190,280),(76,300,142,332),(92,168,120,212)]
    for i, (x0, y0, x1, y1) in enumerate(pieces):
        u = pop((a-i*.12)/.35)
        if a < i*.12: continue
        cx, cy = (x0+x1)/2, (y0+y1)/2 + math.sin(t*2+i)*2
        pts = []
        for k in range(10):
            an = k/10*6.283; rr = r.uniform(.6, 1.15)
            pts.append((cx+math.cos(an)*(x1-x0)/2*rr*u, cy+math.sin(an)*(y1-y0)/2*rr*u))
        d.polygon([(x+3, y+4) for x, y in pts], fill=(0,0,0))
        d.polygon(pts, fill=[BLUE, LAND2, (60,130,230)][i % 3], outline=ICE)
        d.text((cx-3, cy-6), '?', fill=WHITE)
    def ov(o):
        o.title([L("Et ce n'est pas"), L("la *plus bizarre*")], a, y=200, size=78)
    return ov

# =============== 2. Bir Tawil ===============
@shot(A('p1'))
def bt_zoom(img, t, a, dur):
    cam = camlerp((22, 18, 3.6), (33.2, 21.7, 34), a/2.4)
    d = nile_map(img, cam)
    if cam.s > 8: bt_pulse(d, cam, t); x, y = cam(33.65, 21.87); pin(d, x, y-2, t, WHITE)
    def ov(o):
        o.title([L("Son nom : *Bir Tawil*")], a, y=200, size=70)
        if a > 2.0:
            o.tag('ÉGYPTE', full(cam(32.0, 23.3)), (300, 640), a-2.0)
            o.tag('SOUDAN', full(cam(31.8, 20.2)), (320, 1500), a-2.25)
            o.tag('BIR TAWIL', full(cam(33.65, 21.87)), (790, 1300), a-2.6, fill=ICE)
    return ov

def desert(img, t, flag=False, a=9):
    vgrad(img, [(0, NIGHT), (.45, (12,26,64)), (.68, (32,66,140)), (1, (20,40,90))], 0, 260)
    d = ImageDraw.Draw(img); stars(d, t, 190)
    d.ellipse([142,122,184,164], fill=(214,232,255))
    for x, y, r in ((154,134,4),(168,148,6),(160,154,3),(172,132,3)): d.ellipse([x-r,y-r,x+r,y+r], fill=(170,196,238))
    def dune(base, amp, col, sp, ph, edge):
        pts = [(x, base+amp*math.sin(x*sp+ph)+amp*.4*math.sin(x*sp*2.7+ph*2)) for x in range(0, W+4, 3)]
        d.polygon(pts+[(W, H), (0, H)], fill=col); d.line(pts, fill=edge)
    dune(236, 12, (24,48,102), .033, 1.0, (70,120,210))
    dune(264, 16, (17,36,80), .024, 3.6, (58,104,190))
    dune(318, 14, (11,24,56), .030, 5.2, (44,80,154))
    dune(362, 8, (7,14,34), .045, 2.0, (30,56,110))
    r = random.Random(11)
    for i in range(70):                          # sable qui file au vent
        x = (r.random()*260 - t*(20+30*r.random())) % 240 - 12; y = 250+r.random()*120
        d.line([x, y, x+2+r.random()*4, y], fill=(90,130,200))
    return d

@shot(A('p1', 'environ'))
def desert_night(img, t, a, dur):
    d = desert(img, t)
    x = -30+a*11                                  # chameau et guide qui avancent
    y = 252; s = (4,8,20)
    step = int(a*6) % 2
    d.ellipse([x, y-14, x+26, y], fill=s); d.ellipse([x+7, y-20, x+18, y-8], fill=s)
    d.line([x+24, y-8, x+32, y-20], fill=s, width=4); d.rectangle([x+30, y-24, x+38, y-19], fill=s)
    for i, lx in enumerate((3, 8, 18, 23)):
        o = 2 if (i+step) % 2 else -2
        d.line([x+lx, y-4, x+lx+o, y+10], fill=s, width=2)
    gx = x+50; d.rectangle([gx-2, y-8, gx+2, y+3], fill=s); d.ellipse([gx-3, y-15, gx+3, y-8], fill=s)
    d.line([gx-1, y+3, gx-1+(2 if step else -2), y+10], fill=s, width=2); d.line([gx+1, y+3, gx+1-(2 if step else -2), y+10], fill=s, width=2)
    d.line([gx-2, y-5, x+38, y-20], fill=s)
    def ov(o):
        o.title([L("Que du *désert*")], a, y=200, size=72)
        v = int(2060*ease((a-.3)/1.1) // 10 * 10)
        o.card('SUPERFICIE', f'{v:,} KM²'.replace(',', ' '), 540, 420, a-.3)
        if a > 1.8: o.pix("PERSONNE N'Y HABITE", 540, 1600, 7, ICE, a-1.8)
    return ov

@shot(A('p2'))
def lines(img, t, a, dur):
    cam = camlerp((31.2, 21.9, 24), (33.6, 22.1, 33), a/dur)
    d = nile_map(img, cam, egypt=LAND2, sudan=LAND)
    dashed(d, [cam(*p) for p in POL], WHITE, (a-.5)/.9, 5, 3, 2, t*8)
    dashed(d, [cam(*p) for p in ADMIN], ICE, (a-1.4)/1.0, 3, 2, 2, t*8)
    def ov(o):
        o.title([L("Pourquoi ?"), L("*Deux* frontières")], a, y=200, size=72)
        if a > 1.3: o.tag('TRACÉ DE 1899', full(cam(32.2, 22.0)), (330, 640), a-1.3)
        if a > 2.2: o.tag('TRACÉ DE 1902', full(cam(34.9, 22.62)), (760, 1420), a-2.2, fill=ICE)
    return ov

def claim(img, t, a, line, owner):
    cam = camlerp((34.4, 22.0, 34), (34.6, 22.1, 41), a/3.5)
    eg, sd = (BLUE, LAND) if owner == 'eg' else (LAND, BLUE)
    d = nile_map(img, cam, egypt=LAND2 if owner == 'eg' else LAND, sudan=LAND if owner == 'eg' else LAND2)
    u = ease((a-.5)/.5)
    poly(d, cam, HAL, mix(LAND, (90,170,255), u*(.8+.2*math.sin(t*7))), WHITE)
    poly(d, cam, BT, (60,74,108) , ICE)
    dashed(d, [cam(*p) for p in (POL if line == 1899 else ADMIN)], WHITE, 1, 5, 3, 2, t*8)
    return cam

@shot(A('p2', 'avec'))
def claim_egypt(img, t, a, dur):
    cam = claim(img, t, a, 1899, 'eg')
    def ov(o):
        o.title([L("Avec l'un : *l'Égypte*")], a, y=200, size=66)
        o.card('LE GROS MORCEAU', '20 580 KM²', 540, 420, a-.8)
        if a > 1.3:
            o.tag('HALAÏB', full(cam(35.4, 22.45)), (800, 640), a-1.3, fill=ICE)
            o.tag('BIR TAWIL', full(cam(33.6, 21.85)), (300, 1450), a-1.6)
    return ov

@shot(A('p2', 'dix', -1.3))
def squares(img, t, a, dur):
    vgrad(img, [(0, NIGHT), (.5, DEEP), (1, NIGHT)]); d = ImageDraw.Draw(img)
    for x in range(0, W, 12): d.line([x, 0, x, H], fill=(14,26,54))
    for y in range(0, H, 12): d.line([0, y, W, y], fill=(14,26,54))
    big = 150*pop(a/.45); small = big*math.sqrt(2060/20580)
    d.rectangle([33+4, 250-big+4, 33+big+4, 250+4], fill=(0,0,0))
    d.rectangle([33, 250-big, 33+big, 250], fill=BLUE, outline=ICE, width=2)
    if a > .5:
        d.rectangle([33, 318-small, 33+small, 318], fill=(120,140,180), outline=WHITE, width=1)
    def ov(o):
        o.title([L("*10 fois* plus grand")], a, y=200, size=72)
        o.pix('HALAÏB', 540, 33*5+600, 9, WHITE, a-.3)
        o.pix('20 580 KM²', 540, 33*5+700, 8, WHITE, a-.45)
        o.pix('BIR TAWIL', 660, 1455, 8, ICE, a-.6)
        o.pix('2 060 KM²', 660, 1540, 7, ICE, a-.75)
    return ov

@shot(A('p2', 'lautre', -.35))
def claim_sudan(img, t, a, dur):
    cam = claim(img, t, a, 1902, 'sd')
    def ov(o):
        o.title([L("Avec l'autre : *le Soudan*")], a, y=200, size=64)
        if a > .5:
            o.tag('HALAÏB', full(cam(35.4, 22.45)), (800, 640), a-.5, fill=ICE)
            o.tag('BIR TAWIL', full(cam(33.6, 21.85)), (300, 1450), a-.8)
    return ov

@shot(A('p3'))
def dossier(img, t, a, dur):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill=(10,18,40))
    for y in range(0, H, 16):
        d.line([0, y, W, y], fill=(16,28,58))
        for x in range((y//16 % 2)*20, W, 40): d.line([x, y, x, y+16], fill=(16,28,58))
    d.rectangle([14, 96, 202, 316], fill=(34,52,92), outline=(70,104,170), width=3)
    r = random.Random(2)
    for _ in range(500): d.point((r.randrange(18, 198), r.randrange(100, 312)), fill=(48,70,116))
    def doc(x, y, w, h):
        d.rectangle([x+3, y+4, x+w+3, y+h+4], fill=(5,10,24))
        d.rectangle([x, y, x+w, y+h], fill=(226,236,255), outline=INK)
        d.rectangle([x+w//2-2, y-3, x+w//2+2, y+2], fill=BLUE, outline=INK)
        for j in range(4): d.line([x+8, y+30+j*8, x+w-30-(j*13 % 22), y+30+j*8], fill=(130,150,190))
    doc(26, 112, 164, 82); doc(26, 214, 164, 82)
    d.line([190, 153, 198, 200, 190, 255], fill=ICE)
    d.polygon([(158,150),(182,153),(180,166),(166,172),(156,160)], fill=(150,170,210), outline=INK)
    d.polygon([(150,268),(184,268),(170,240)], fill=BLUE, outline=INK)
    def stamp(o, text, x, y, age):
        if age <= 0: return
        k = 1+1.2*(1-ease(age/.18)); s = int(58*k); f = font(s); w = f.getlength(text)+40
        layer = Image.new('RGBA', (int(w)+20, s+50), (0,0,0,0)); ld = ImageDraw.Draw(layer)
        ld.rectangle([8, 8, w+8, s+36], outline=BLUE+(255,), width=8)
        ld.text((w/2+8, s/2+22), text, font=f, fill=BLUE+(255,), anchor='mm')
        layer = layer.rotate(9, expand=True, resample=Image.NEAREST)
        o.im.paste(layer, (int(x-layer.width/2), int(y-layer.height/2)), layer)
    def ov(o):
        o.title([L("La réclamer ?"), L("*Trop risqué*")], a, y=200, size=72)
        o.pix('PRENDRE BIR TAWIL', 540, 635, 6, INK, a-.2, shadow=False)
        o.pix('PERDRE HALAÏB', 540, 1145, 6, INK, a-1.2, shadow=False)
        stamp(o, 'BOF', 600, 870, a-.9)
        stamp(o, 'NON !', 600, 1385, a-2.0)
    return ov

# =============== 3. Baarle ===============
@shot(A('p4'))
def europe(img, t, a, dur):
    cam = camlerp((8, 49, 6), (4.93, 51.44, 46), a/(dur*.85))
    fills = {'Netherlands': LAND2, 'Belgium': BLUE}
    d = draw_map(img, cam, fills=fills)
    if a > dur*.55: x, y = cam(4.93, 51.44); pin(d, x, y, t, WHITE)
    def ov(o):
        o.title([L("À *Baarle*,"), L("c'est l'inverse")], a, y=200, size=72)
        if a > dur*.55:
            o.tag('PAYS-BAS', full(cam(5.5, 52.2)), (810, 640), a-dur*.55)
            o.tag('BELGIQUE', full(cam(4.6, 50.7)), (300, 1500), a-dur*.55-.2, fill=ICE)
    return ov

NL, BE = (24,46,92), (52,128,246)
def blob(cx, cy, rx, ry, seed, n=9):
    r = random.Random(seed)
    return [(cx+math.cos(i/n*6.283)*rx*r.uniform(.7,1.2), cy+math.sin(i/n*6.283)*ry*r.uniform(.7,1.2)) for i in range(n)]
ENC = []
_r = random.Random(4)
_pos = [(62,150),(104,138),(150,146),(182,170),(44,190),(88,176),(128,182),(160,206),(36,234),(70,220),(112,214),(142,238),(184,240),
        (54,266),(94,252),(122,268),(166,270),(40,300),(80,292),(110,306),(146,298),(180,304)]
for i, (x, y) in enumerate(_pos):
    big = 1.9 if i == 10 else 1
    ENC.append(blob(x, y+14, _r.uniform(9,15)*big, _r.uniform(8,13)*big, i))

def fields(d):
    d.rectangle([0, 0, W, H], fill=NL); r = random.Random(8)
    for y in range(0, H, 22):
        for x in range(0, W, 26):
            d.rectangle([x, y, x+24, y+20], fill=mix(NL, (34,62,116), r.random()*.6))
    d.line([0, 330, 70, 250, 110, 214, 160, 130, 216, 90], fill=(60,84,132), width=3)
    d.line([0, 130, 60, 190, 112, 214, 216, 300], fill=(60,84,132), width=3)
    for _ in range(90):
        x, y = r.randrange(W), r.randrange(H)
        d.rectangle([x, y, x+3, y+2], fill=(96,118,164)); d.point((x+1, y-1), fill=(150,170,212))

@shot(A('p4', 'la'))
def enclaves(img, t, a, dur):
    d = ImageDraw.Draw(img); fields(d)
    n = int(clamp((a-.3)/min(2.2, dur*.6))*22+.001)
    for i in range(n):
        age = (a-.3) - i*min(2.2, dur*.6)/22
        col = mix(WHITE, BE, clamp(age/.3))
        d.polygon(ENC[i], fill=col, outline=ICE)
    def ov(o):
        o.title([L("La *Belgique*..."), L("chez les Néerlandais")], a, y=200, size=64)
        o.pix(f'{n}', 540, 500, 20, WHITE, 9)
        o.pix('MORCEAUX BELGES', 540, 650, 7, ICE, a-.3)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1680-90, 4, GREY, a)
    return ov

@shot(A('p5'))
def counter(img, t, a, dur):
    d = ImageDraw.Draw(img); fields(d)
    k = 1+2.6*ease(a/1.3)
    def Z(p): return ((p[0]-112)*k+108, (p[1]-228)*k+222)
    for i in (5, 6, 9, 11, 14, 15, 10): d.polygon([Z(p) for p in ENC[i]], fill=BE, outline=ICE)
    for j, (cx, cy, rx, ry) in enumerate(((104,222,5,4),(120,232,4,5),(108,238,3,3))):
        if a > .9+j*.3:
            u = pop((a-.9-j*.3)/.35)
            d.polygon([Z(p) for p in blob(cx, cy, rx*u, ry*u, 40+j)], fill=NL, outline=WHITE)
    def ov(o):
        o.title([L("Et dedans..."), L("des *Pays-Bas* !")], a, y=200, size=72)
        o.tag('BELGIQUE', full(Z((100, 242))), (290, 1500), a-1.4, fill=ICE)
        o.tag('PAYS-BAS', full(Z((120, 232))), (810, 640), a-1.6)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1590, 4, GREY, a)
    return ov

def flag(d, x, y, kind, t):
    d.line([x, y, x, y+30], fill=WHITE)
    cols = {'be': [(20,20,24),(244,200,60),(214,50,60)], 'nl': [(200,40,60),(244,246,252),(34,70,170)],
            'ru': [(244,246,252),(36,70,180),(206,44,60)]}
    for i in range(12):
        dy = int(math.sin(t*5+i*.6)*1.5)
        if kind == 'be': d.line([x+1+i, y+dy, x+1+i, y+9+dy], fill=cols[kind][i//4])
        elif kind == 'us':
            for j in range(10): d.point((x+1+i, y+dy+j), fill=(34,60,140) if (i < 5 and j < 5) else ((206,44,60) if (j//2) % 2 == 0 else (244,246,252)))
        else:
            for j in range(9): d.point((x+1+i, y+dy+j), fill=cols[kind][j//3])

@shot(A('p5', 'la'))
def house(img, t, a, dur):
    vgrad(img, [(0, NIGHT), (1, (24,48,104))], 0, 300); d = ImageDraw.Draw(img); stars(d, t, 140)
    d.rectangle([0, 300, W, H], fill=(14,26,54)); d.rectangle([0, 340, W, H], fill=(9,16,36))
    for x in range(-20, W, 34): d.line([x, 366, x+16, 366], fill=(90,110,160))
    d.rectangle([28, 168, 188, 300], fill=(44,62,104), outline=INK, width=2)
    for y in range(174, 298, 8):
        for x in range(30+(y//8 % 2)*8, 180, 16): d.line([x, y, x+9, y], fill=(56,78,126))
    d.polygon([(18,170),(108,112),(198,170)], fill=(18,30,64), outline=ICE)
    d.rectangle([150, 122, 164, 152], fill=(30,44,80), outline=INK)
    for i in range(5): u = (t*.35+i*.2) % 1; d.ellipse([157+u*14-3-u*5, 118-u*44-3-u*5, 157+u*14+3+u*5, 118-u*44+3+u*5], fill=(80,100,150))
    for x in (40, 144):
        d.rectangle([x, 192, x+32, 222], fill=(170,214,255), outline=INK, width=2); d.line([x+16, 192, x+16, 222], fill=INK); d.line([x, 207, x+32, 207], fill=INK)
        d.rectangle([x, 244, x+32, 272], fill=(100,150,220), outline=INK, width=2); d.line([x+16, 244, x+16, 272], fill=INK)
    d.rectangle([66, 244, 92, 300], fill=(30,100,220), outline=INK, width=2); d.point((87, 273), fill=WHITE); d.ellipse([76,132,88,144], fill=(170,214,255))
    dashed(d, [(118, 100), (118, H)], WHITE, (a-.3)/.8, 6, 4, 3, t*10)
    flag(d, 14, 250, 'be', t); flag(d, 198, 250, 'nl', t)
    px = min(79, -12+a*34); s = (4,8,20); st = int(a*7) % 2 if px < 79 else 0
    d.ellipse([px-4, 268, px+4, 277], fill=(214,180,160), outline=INK); d.rectangle([px-5, 277, px+5, 300], fill=s)
    d.line([px-3, 300, px-3-st*4, 314], fill=s, width=3); d.line([px+3, 300, px+3+st*4, 314], fill=s, width=3)
    def ov(o):
        o.title([L("La frontière *coupe*"), L("des maisons")], a, y=200, size=66)
        o.pix('BELGIQUE', 250, 1640-70, 6, ICE, a-.6); o.pix('PAYS-BAS', 850, 1640-70, 6, ICE, a-.8)
        o.card('CE QUI DÉCIDE', 'LA PORTE', 540, 420, a-max(1.6, dur-2.0))
    return ov

# =============== 4. Diomède ===============
@shot(A('p6'))
def bering(img, t, a, dur):
    cam = camlerp((-170, 58, 2.6), (-169, 65.7, 13), a/(dur*.8))
    d = draw_map(img, cam, fills={'Russia': LAND2, 'United States of America': BLUE})
    if a > dur*.45:
        x, y = cam(-168.98, 65.78); pin(d, x, y, t, WHITE)
    def ov(o):
        o.title([L("Le détroit"), L("de *Béring*")], a, y=200, size=72)
        if a > dur*.6:
            o.tag('RUSSIE', full(cam(-174.5, 66.3)), (270, 700), a-dur*.6)
            o.tag('ALASKA (USA)', full(cam(-163.5, 65.0)), (770, 1440), a-dur*.6-.2, fill=ICE)
    return ov

def sea_islands(img, t, night=True):
    vgrad(img, [(0, NIGHT), (.6, (16,36,86)), (1, (40,84,170))], 0, 232); d = ImageDraw.Draw(img); stars(d, t, 150)
    vgrad(img, [(0, (34,72,150)), (1, (6,14,34))], 232, H); d = ImageDraw.Draw(img)
    def island(cx, w, h, seed):
        r = random.Random(seed)
        pts = [(cx-w/2, 234)] + [(cx-w/2+w*i/8, 234-h*math.sin(math.pi*(i/8))**.45*r.uniform(.82,1.08)) for i in range(1, 8)] + [(cx+w/2, 234)]
        d.polygon(pts, fill=(14,24,50), outline=(96,140,220))
        for i in range(1, 7, 2): d.polygon([pts[i], pts[i+1], ((pts[i][0]+pts[i+1][0])/2+3, pts[i][1]+14)], fill=(150,180,236))
        for k in range(12): d.line([cx-w/2+k*w/12, 240+k % 3*3, cx-w/2+k*w/12+w/14, 240+k % 3*3], fill=(20,36,76))
    island(48, 86, 70, 3); island(176, 62, 46, 9)
    r = random.Random(21)
    for i in range(90):
        y = 250+r.random()**1.3*130; x = (r.random()*W + math.sin(t*1.3+i)*5 + t*3) % W
        d.line([x, y, x+3+(y-240)/18, y], fill=(70,120,210) if i % 4 else ICE)
    for i in range(14):                          # glaces qui dérivent
        x = (i*37 - t*(3+i % 3)) % (W+30)-15; y = 262+(i*29) % 100
        d.polygon([(x, y), (x+9, y-3), (x+15, y+1), (x+6, y+3)], fill=(204,226,255))
    return d

@shot(A('p6', 'deux'))
def islands(img, t, a, dur):
    d = sea_islands(img, t)
    if a > .5: flag(d, 46, 134, 'ru', t)
    if a > .9: flag(d, 174, 158, 'us', t)
    def ov(o):
        o.title([L("Deux îles"), L("*face à face*")], a, y=200, size=72)
        o.pix('GRANDE DIOMÈDE', 290, 500, 5, WHITE, a-.6); o.pix('RUSSIE', 240, 575, 5, ICE, a-.8)
        o.pix('PETITE DIOMÈDE', 790, 660, 5, WHITE, a-1.6); o.pix('USA', 880, 735, 5, ICE, a-1.8)
    return ov

@shot(A('p7'))
def distance(img, t, a, dur):
    cam = camlerp((-169, 65.77, 330), (-168.99, 65.77, 520), a/dur)
    d = draw_map(img, cam, fills={'Russia': LAND2, 'United States of America': BLUE})
    x0, y0 = cam(-169.02, 65.775); x1, y1 = cam(-168.95, 65.755)
    dashed(d, [(x0, y0), (x1, y1)], WHITE, (a-.4)/.6, 4, 2, 2, t*8)
    def ov(o):
        o.title([L("Très *proches*")], a, y=200, size=72)
        o.card('À PEINE', '3,8 KM', 540, 420, a-.6)
        o.tag('RUSSIE', full(cam(-169.07, 65.79)), (270, 1450), a-.9)
        o.tag('USA', full(cam(-168.92, 65.755)), (820, 1500), a-1.1, fill=ICE)
    return ov

@shot(A('p7', 'mais'))
def dateline(img, t, a, dur):
    cam = camlerp((-169, 65.77, 420), (-169, 65.77, 250), a/dur)
    d = draw_map(img, cam, fills={'Russia': LAND2, 'United States of America': BLUE})
    x = cam(-169.0, 65.77)[0]
    dashed(d, [(x, 100), (x, H)], WHITE, (a-.2)/.9, 7, 4, 2, t*10)
    def ov(o):
        o.title([L("Entre elles,"), L("la *date change*")], a, y=200, size=68)
        o.pix('DEMAIN', 260, 700, 8, WHITE, a-.9); o.pix("AUJOURD'HUI", 820, 700, 7, ICE, a-1.2)
        o.pix('LIGNE DE DATE', 540, 1590, 5, GREY, a-.5)
    return ov

@shot(A('p7', 'avec'))
def clocks(img, t, a, dur):
    d = sea_islands(img, t)
    dashed(d, [(118, 100), (118, H)], WHITE, a/.8, 6, 4, 2, t*10)
    def clock(cx, cy, h, m):
        d.ellipse([cx-27, cy-27, cx+27, cy+27], fill=(226,236,255), outline=BLUE, width=3)
        for k in range(12): an = k/12*6.283; d.point((cx+math.sin(an)*21, cy-math.cos(an)*21), fill=INK)
        an = (h % 12+m/60)/12*6.283; d.line([cx, cy, cx+math.sin(an)*13, cy-math.cos(an)*13], fill=INK, width=2)
        an = m/60*6.283; d.line([cx, cy, cx+math.sin(an)*20, cy-math.cos(an)*20], fill=BLUE)
    m = (a*6) % 60
    if a > .5: clock(56, 122, 9, m); clock(176, 122, 12, m)
    def ov(o):
        o.title([L("Tu vois presque"), L("*demain*")], a, y=200, size=72)
        o.pix('MERCREDI', 280, 1330, 6, WHITE, a-.7); o.pix('9 H', 280, 1420, 9, ICE, a-.8)
        o.pix('MARDI', 880, 1330, 6, WHITE, a-.9); o.pix('12 H', 880, 1420, 9, ICE, a-1.0)
        o.card('DÉCALAGE', '21 HEURES', 540, 420, a-.3)
        o.pix('EXEMPLE', 540, 1590, 4, GREY, a-1)
    return ov

# =============== 5. conclusion ===============
@shot(A('p8'))
def outro(img, t, a, dur):
    vgrad(img, [(0, NIGHT), (.75, (14,30,74)), (1, (30,66,140))], 0, H); d = ImageDraw.Draw(img); stars(d, t, 300)
    globe(img, 30+a*9, 12, 108, 222, 52+a*3); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,338),(40,326),(96,334),(150,322),(216,336),(216,H)], fill=(4,8,20))
    s = (3,6,16); x = 108                       # silhouette de dos qui regarde la Terre
    d.ellipse([x-9, 292, x+9, 311], fill=s); d.polygon([(x-18,316),(x-9,310),(x+9,310),(x+18,316),(x+14,352),(x-14,352)], fill=s)
    d.line([x-8, 350, x-10, 374], fill=s, width=7); d.line([x+8, 350, x+10, 374], fill=s, width=7)
    d.arc([x-9, 292, x+9, 311], 200, 340, fill=ICE)
    def ov(o):
        o.title([L("Et *toi*...")], a+.1, y=200, size=92)
        o.title([L("tu savais qu'une terre"), L("pouvait n'être à *personne* ?")], a-.9, y=340, size=52) if a > .9 else None
    return ov

@cover
def couverture(img):
    cam = Cam(33.6, 22.1, 36, 210); d = nile_map(img, cam); poly(d, cam, HAL, BLUE, WHITE); poly(d, cam, BT, WHITE, INK)
    return lambda o: o.title([L("3 frontières"), L("*absurdes*")], 9, y=780, size=130)

# bruitages : (plan, décalage en s, son de la bibliothèque @fastmotion/sfx, volume). Choisis pour CE sujet, 6 à 10.
SFX += [('globe_hook', .05, 'Cinematic drum hit, big', .9), ('bt_zoom', .1, 'Zoom in', .9), ('lines', .5, 'Pen drawing', .9),
                            ('squares', .1, 'Bar growing', .9), ('dossier', 2.0, 'Impact, medium, on a hard surface', 1), ('enclaves', .3, 'Count-up, medium', .8),
                            ('house', .3, 'Doorbell', .6), ('dateline', .2, 'Pencil drawing', .9), ('clocks', .4, 'Clock ticking', .5), ('outro', .0, 'Shimmer, long, soft', .8)]

if __name__ == '__main__': main()
