"""Vidéo « sans combinaison dans l'espace ». python3 pixel_scene.py check | render muet.mp4"""
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *

SKIN, SUIT, SHADE = (222,180,150), (226,236,255), (150,170,210)
def space(img, t, planet=True, py=520, r=230):
    vgrad(img, [(0, NIGHT), (1, DEEP)]); d = ImageDraw.Draw(img); stars(d, t, 384)
    if planet:
        d.ellipse([108-r-5, py-r-5, 108+r+5, py+r+5], fill=(28,66,140))
        d.ellipse([108-r, py-r, 108+r, py+r], fill=(14,44,104), outline=ICE)
        rr = random.Random(3)
        for i in range(26):
            x = (rr.random()*300 + t*3) % 300 - 40; y = py-r+8+rr.random()*90
            if (x-108)**2+(y-py)**2 < (r-14)**2: d.ellipse([x, y, x+14+rr.random()*26, y+5+rr.random()*6], fill=(44,90,170))
    return ImageDraw.Draw(img)

def body(d, x, y, s=1.0, col=BLUE, skin=SKIN, swell=1.0, tilt=0.0, suit=False, t=0):
    """Personnage pixel centré en (x, y) = poitrine."""
    c, sn = math.cos(tilt), math.sin(tilt)
    def P(px, py): return (x+(px*c-py*sn)*s, y+(px*sn+py*c)*s)
    def limb(a, b, w, f):
        d.line([P(*a), P(*b)], fill=INK, width=int(w*s*swell)+2); d.line([P(*a), P(*b)], fill=f, width=max(1, int(w*s*swell)))
    w = math.sin(t*1.7)*3
    arm = SUIT if suit else col
    limb((-8,-8), (-24, 4+w), 7, arm); limb((8,-8), (24,-14-w), 7, arm)
    limb((-5,14), (-12,40-w), 8, SUIT if suit else (26,40,84)); limb((5,14), (13,38+w), 8, SUIT if suit else (26,40,84))
    for hx, hy in ((-25,5+w),(25,-15-w)):
        px, py = P(hx, hy); r = 4*s*swell; d.ellipse([px-r, py-r, px+r, py+r], fill=SHADE if suit else skin, outline=INK)
    bw = 10*swell
    d.polygon([P(-bw,-13), P(bw,-13), P(bw*.85,17), P(-bw*.85,17)], fill=SUIT if suit else col, outline=INK)
    hx, hy = P(0,-23); r = 10*s*(1+(swell-1)*.5)
    if suit:
        d.ellipse([hx-r*1.35, hy-r*1.35, hx+r*1.35, hy+r*1.35], fill=SUIT, outline=INK)
        d.ellipse([hx-r*.9, hy-r*.8, hx+r*.9, hy+r*.8], fill=(20,40,90), outline=ICE)
        d.line([hx-r*.5, hy-r*.4, hx-r*.1, hy-r*.55], fill=WHITE)
    else:
        d.ellipse([hx-r, hy-r, hx+r, hy+r], fill=skin, outline=INK)
        d.chord([hx-r, hy-r, hx+r, hy+r*.5], 180, 360, fill=(30,24,30))
        d.point((hx-r*.35, hy+1), fill=INK); d.point((hx+r*.35, hy+1), fill=INK)
        d.line([hx-r*.25, hy+r*.55, hx+r*.25, hy+r*.55], fill=INK)

def gridbg(img, col=(14,26,54), bg=(8,14,30)):
    d = ImageDraw.Draw(img); d.rectangle([0,0,W,H], fill=bg)
    for x in range(0, W, 12): d.line([x,0,x,H], fill=col)
    for y in range(0, H, 12): d.line([0,y,W,y], fill=col)
    return d

@shot(0)
def hook(img, t, a, dur):
    d = space(img, t)
    body(d, 108+math.sin(a*.8)*8, 205-a*4, 1.5+a*.06, tilt=-.35+a*.09, t=t)
    def ov(o):
        o.title([L("Dans l'espace"), L("*sans combinaison* ?")], a+.5, y=200, size=78)
    return ov

@shot(A('p0', 'il'))
def timer(img, t, a, dur):
    d = space(img, t, False)
    u = clamp(a/dur); d.ellipse([48,150,168,270], outline=(40,60,110), width=8)
    d.arc([48,150,168,270], -90, -90+360*(1-u), fill=ICE, width=8)
    body(d, 108, 212, .9, tilt=u*.8, t=t)
    def ov(o):
        o.title([L("Il te reste"), L("*environ 15 secondes*")], a, y=200, size=68)
        o.pix(f'{max(0, int(15*(1-u)+.99))} S', 540, 1500, 16, WHITE, 9)
        o.pix('AVANT DE PERDRE CONNAISSANCE', 540, 1630, 4, ICE, a-.5)
    return ov

@shot(A('p1'))
def cinema(img, t, a, dur):
    d = ImageDraw.Draw(img); d.rectangle([0,0,W,H], fill=(6,8,18))
    d.rectangle([14,120,202,268], fill=(16,28,60), outline=WHITE, width=3)
    for x in range(20, 200, 16):
        d.rectangle([x,124,x+7,130], fill=WHITE); d.rectangle([x,258,x+7,264], fill=WHITE)
    body(d, 108, 196, 1.0, t=t)
    r = random.Random(4)
    for i in range(14):
        an = i/14*6.283; rr = 38+10*math.sin(t*9+i)
        d.line([108+math.cos(an)*30, 194+math.sin(an)*30, 108+math.cos(an)*rr*1.3, 194+math.sin(an)*rr*1.1], fill=(120,160,230), width=2)
    k = ease((a-.5)/.25)
    if k > 0:
        d.line([20,126,20+176*k,126+136*k], fill=BLUE, width=9); d.line([196,126,196-176*k,126+136*k], fill=BLUE, width=9)
    for y in range(300, 384, 20):
        for x in range((y//20 % 2)*12, W, 26): d.ellipse([x,y,x+20,y+22], fill=(3,4,10))
    def ov(o):
        o.title([L("Oublie"), L("les *films*")], a, y=200, size=80)
    return ov

@shot(A('p1', 'ton'))
def noboom(img, t, a, dur):
    d = space(img, t, False)
    body(d, 108, 206, 1.35, tilt=-.12, t=t)
    for i in range(12):
        an = i/12*6.283; u = (a*.8) % 1
        d.line([108+math.cos(an)*(48+u*30), 206+math.sin(an)*(60+u*30), 108+math.cos(an)*(58+u*30), 206+math.sin(an)*(72+u*30)], fill=(60,100,170))
    def ov(o):
        o.title([L("Pas d'*explosion*")], a, y=200, size=74)
        o.pix("TON CORPS N'EXPLOSE PAS", 540, 1630, 5, WHITE, a-.3)
    return ov

@shot(A('p1', 'tu', -.3))
def frost(img, t, a, dur):
    d = space(img, t, False)
    body(d, 108, 216, 1.45, col=(120,180,240), t=t*.25)
    r = random.Random(14)
    for i in range(int(46*ease(a/1.8))):
        x, y = 44+r.random()*128, 130+r.random()*170
        for dx, dy in ((5,0),(0,5),(3,3),(3,-3)): d.line([x-dx*.7,y-dy*.7,x+dx*.7,y+dy*.7], fill=(200,230,255))
    def ov(o):
        o.title([L("Pas de *gel*"), L("d'un seul coup")], a, y=200, size=72)
    return ov

@shot(A('p1', 'vrai', -.35))
def pressure(img, t, a, dur):
    d = space(img, t, False)
    body(d, 108, 210, 1.3, t=t)
    u = clamp(a/1.6)
    for i in range(8):
        an = i/8*6.283+.39; r = 92 - 8*math.sin(t*4+i)
        x, y = 108+math.cos(an)*r*.95, 210+math.sin(an)*r
        if i/8 > u*.999:
            d.line([x, y, x-math.cos(an)*26, y-math.sin(an)*26], fill=ICE, width=4)
            px, py = x-math.cos(an)*30, y-math.sin(an)*30
            d.ellipse([px-3,py-3,px+3,py+3], fill=ICE)
    def ov(o):
        o.title([L("Le vrai danger"), L("*plus de pression*")], a, y=200, size=68)
        v = int(round(100*(1-ease(a/1.8))))
        o.card('PRESSION AUTOUR DE TOI', f'{v} %', 540, 420, a-.2)
        if a > 1.8: o.pix("PLUS D'AIR. PLUS RIEN.", 540, 1630, 6, WHITE, a-1.8)
    return ov

def lungs_art(d, k, col):
    cx, cy = 108, 222
    d.rectangle([cx-4, cy-72, cx+4, cy-20], fill=SHADE, outline=INK)
    for y in range(cy-68, cy-24, 8): d.line([cx-4,y,cx+4,y], fill=INK)
    for side in (-1, 1):
        pts = [(cx+side*6, cy-34), (cx+side*(30*k), cy-44*k), (cx+side*(58*k), cy-10), (cx+side*(64*k), cy+46*k), (cx+side*(36*k), cy+58*k), (cx+side*8, cy+34)]
        d.polygon(pts, fill=col, outline=ICE)
        d.line([cx+side*3, cy-22, cx+side*24*k, cy+4, cx+side*44*k, cy+28*k], fill=WHITE, width=2)
        d.line([cx+side*24*k, cy+4, cx+side*18*k, cy+34*k], fill=WHITE)
        d.line([cx+side*24*k, cy+4, cx+side*46*k, cy-6], fill=WHITE)

@shot(A('p2'))
def lungs(img, t, a, dur):
    d = gridbg(img); lungs_art(d, .95+.05*math.sin(t*3), (44,96,190))
    def ov(o):
        o.title([L("Surtout,"), L("*ne bloque pas* ton souffle")], a, y=200, size=60)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1630, 4, GREY, a)
    return ov

@shot(A('p2', 'lair'))
def lungs_big(img, t, a, dur):
    d = gridbg(img); k = 1+.38*ease(a/2.2); lungs_art(d, k, mix((44,96,190), (150,200,255), ease(a/2.5)))
    if a > 2.0:
        for side in (-1,1):
            x = 108+side*40
            d.line([x,200,x+side*5,214,x-side*3,224,x+side*6,240], fill=INK, width=3)
    for side in (-1,1):
        x = 108+side*(78+6*math.sin(t*6))
        d.line([x-side*14,240,x,240], fill=ICE, width=3); d.polygon([(x,233),(x+side*9,240),(x,247)], fill=ICE)
    def ov(o):
        o.title([L("L'air enfermé"), L("*gonflerait*")], a, y=200, size=72)
        if a > 2.0: o.card('RISQUE', 'DÉCHIRURE', 540, 420, a-2.0)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1630, 4, GREY, a)
    return ov

@shot(A('p3'))
def boil(img, t, a, dur):
    d = gridbg(img)
    d.polygon([(52,130),(164,130),(152,296),(64,296)], fill=(12,24,52), outline=WHITE)
    d.polygon([(56,170),(160,170),(152,292),(64,292)], fill=(34,84,180))
    r = random.Random(6)
    for i in range(46):
        sp = 24+40*r.random(); x = 68+r.random()*80; y = 290-((t*sp + r.random()*120) % 120); s = 2+r.random()*5
        d.ellipse([x-s/2,y-s/2,x+s/2,y+s/2], outline=WHITE)
    for x in range(56, 160, 6): d.line([x,170+int(2*math.sin(t*9+x)),x+5,170+int(2*math.sin(t*9+x+2))], fill=ICE, width=2)
    def ov(o):
        o.title([L("L'eau se met"), L("à *bouillir*")], a, y=200, size=74)
        o.card('PAS PAR LA CHALEUR', 'À 37 °C', 540, 420, a-1.0)
    return ov

@shot(A('p3', 'et'))
def swell(img, t, a, dur):
    d = space(img, t, False); k = 1+.75*ease((a-.2)/2.0)
    d.rectangle([20,304,196,306], fill=(40,60,110))
    body(d, 62, 232, 1.35, t=0)
    body(d, 150, 232, 1.35, swell=k, t=0)
    def ov(o):
        o.title([L("Tu *gonfles*")], a, y=200, size=84)
        o.card('VOLUME DU CORPS', 'PRESQUE × 2', 540, 420, a-.8)
        o.pix('NORMAL', 310, 1600, 6, ICE, a-.3); o.pix('DANS LE VIDE', 750, 1600, 6, WHITE, a-.8)
    return ov

@shot(A('p3', 'mais'))
def skin(img, t, a, dur):
    d = gridbg(img)
    for i, (y, col) in enumerate(((170,(236,196,164)), (196,(214,150,128)), (232,(170,92,90)))):
        pts = [(x, y-22*math.sin(math.pi*x/216)*ease(a/1.2)+2*math.sin(x*.08+i)) for x in range(0,217,4)]
        d.polygon(pts+[(216,300),(0,300)], fill=col); d.line(pts, fill=INK, width=2)
    r = random.Random(2)
    for i in range(40):
        x, y = r.randrange(216), 240+r.randrange(56); d.ellipse([x,y,x+3,y+3], fill=(120,60,70))
    def ov(o):
        o.title([L("Mais ta *peau*"), L("tient le coup")], a, y=200, size=72)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1630, 4, GREY, a)
    return ov

def chamber(img, t, hose=True, loose=0.0, person=True, dim=1.0, air=0.0):
    d = gridbg(img, (20,30,58), (9,13,28))
    d.rectangle([0,306,W,H], fill=(14,22,44))
    d.rounded_rectangle([26,126,190,310], 40, fill=(30,46,86), outline=(120,150,210), width=4)
    d.ellipse([52,142,164,296], fill=(8,16,38), outline=ICE, width=3)
    for k in range(16):
        an = k/16*6.283; x, y = 108+math.cos(an)*66, 219+math.sin(an)*86; d.ellipse([x-2,y-2,x+2,y+2], fill=(170,190,230))
    if person: body(d, 108, 222, 1.15, suit=True, t=0 if loose else t*.4)
    if hose:
        end = (100-loose*52, 228+loose*52+ (math.sin(t*22)*8*loose))
        d.line([(30,280), (52,282), (70,262+loose*26), end], fill=(230,190,90), width=4)
    if air > 0:
        r = random.Random(8)
        for i in range(int(80*air)):
            x = 56+((r.random()*110 + t*46) % 104); y = 170+r.random()*100
            d.line([x,y,x+5,y], fill=WHITE)
    return d

@shot(A('p4'))
def human(img, t, a, dur):
    d = space(img, t, False)
    body(d, 108, 222, 1.7, suit=True, t=t)
    def ov(o):
        o.title([L("Un homme"), L("l'a *presque vécu*")], a, y=200, size=72)
    return ov

@shot(A('p4', '1966'))
def houston(img, t, a, dur):
    cam = camlerp((-97, 36, 4), (-95.1, 29.6, 30), a/(dur*.9))
    d = draw_map(img, cam, fills={'United States of America': LAND2})
    x, y = cam(-95.09, 29.56); pin(d, x, y, t, WHITE)
    def ov(o):
        o.title([L("Houston, *1966*")], a, y=200, size=76)
        o.tag('CENTRE DE LA NASA', full((x, y)), (540, 1420), a-1.0)
    return ov

@shot(A('p4', 'jim'))
def test(img, t, a, dur):
    d = chamber(img, t)
    def ov(o):
        o.title([L("*Jim LeBlanc*")], a, y=200, size=80)
        o.pix('TEST DE COMBINAISON', 540, 1630, 5, WHITE, a-.8)
        o.card('DANS UNE', 'CHAMBRE À VIDE', 540, 420, a-max(.6, dur-2.0), size=58)
    return ov

@shot(A('p5'))
def leak(img, t, a, dur):
    d = chamber(img, t, loose=ease((a-.4)/.35))
    if a > .7:
        for i in range(14):
            u = (t*2+i/14) % 1
            d.line([48-u*36, 280+math.sin(i*3)*u*30, 48-u*36-5, 280+math.sin(i*3)*u*30], fill=WHITE, width=2)
    def ov(o):
        o.title([L("Le tuyau"), L("se *détache*")], a, y=200, size=76)
        v = int(round(100*(1-.97*ease((a-.7)/2.0))))
        o.card('PRESSION DE SA COMBINAISON', 'EN CHUTE' if a > 2.0 else 'NORMALE', 540, 420, a-.2, size=58)
    return ov

@shot(A('p5', 'sa', -.2))
def tongue(img, t, a, dur):
    d = gridbg(img)
    d.ellipse([28,130,188,300], fill=(170,110,100), outline=INK, width=3)
    d.ellipse([48,152,168,278], fill=(40,8,22))
    for i in range(7):
        x = 58+i*15; d.rectangle([x,156+abs(i-3)*5,x+12,170+abs(i-3)*5], fill=WHITE, outline=INK)
    d.ellipse([66,210,150,290], fill=(220,100,120), outline=INK, width=2); d.line([108,222,108,270], fill=(170,70,96), width=2)
    r = random.Random(12)
    for i in range(34):
        u = (t*1.8+r.random()) % 1; x = 72+r.random()*72; y = 216+r.random()*44-u*14; s = 1+u*5
        d.ellipse([x-s,y-s,x+s,y+s], outline=WHITE)
    def ov(o):
        o.title([L("Sa salive"), L("*bouillonne*")], a, y=200, size=76)
        o.pix('SON DERNIER SOUVENIR', 540, 1630, 5, ICE, a-.4)
    return ov

@shot(A('p5', 'puis'))
def black(img, t, a, dur):
    d = ImageDraw.Draw(img); d.rectangle([0,0,W,H], fill=(0,0,0))
    u = 1-ease(a/.8)
    if u > 0: d.ellipse([108-150*u, 210-190*u, 108+150*u, 210+190*u], fill=(16,30,66))
    def ov(o):
        o.pix('LE NOIR', 540, 900, 14, WHITE, a-.2)
    return ov

@shot(A('p6'))
def air(img, t, a, dur):
    d = chamber(img, t, hose=False, air=ease(a/1.0))
    def ov(o):
        o.title([L("L'air *revient*")], a, y=200, size=78)
        v = int(100*ease(a/2.0))
        o.card('PRESSION', 'ELLE REMONTE', 540, 420, a-.2, size=58)
    return ov

@shot(A('p6', 'il'))
def awake(img, t, a, dur):
    vgrad(img, [(0, NIGHT), (.6, DEEP), (1, (30,70,150))]); d = ImageDraw.Draw(img)
    for i in range(16):
        an = i/16*6.283+t*.25
        d.line([108+math.cos(an)*56, 214+math.sin(an)*56, 108+math.cos(an)*150, 214+math.sin(an)*150], fill=(26,52,110), width=5)
    body(d, 108, 228, 1.6, col=(60,130,240), t=t)
    def ov(o):
        o.title([L("Il *se réveille*")], a, y=200, size=76)
        o.card('SÉQUELLES', 'AUCUNE', 540, 420, a-1.0)
    return ov

def balloon(d, x, y, r):
    d.ellipse([x-r, y-r*1.2, x+r, y+r], fill=(206,220,250), outline=INK, width=2)
    d.arc([x-r*.5, y-r*1.2, x+r*.5, y+r], 90, 270, fill=SHADE); d.arc([x-r*.5, y-r*1.2, x+r*.5, y+r], 270, 90, fill=SHADE)
    d.line([x-r*.6, y+r*.75, x-5, y+r+30], fill=WHITE); d.line([x+r*.6, y+r*.75, x+5, y+r+30], fill=WHITE)
    d.rectangle([x-9, y+r+28, x+9, y+r+44], fill=(230,190,90), outline=INK)

@shot(A('p7'))
def ascent(img, t, a, dur):
    u = ease(a/dur)
    vgrad(img, [(0, NIGHT), (.45, mix((40,90,180), NIGHT, u)), (1, mix((120,190,255), (30,70,160), u))]); d = ImageDraw.Draw(img); stars(d, t, int(60+200*u))
    d.ellipse([-90, 330+u*20, 306, 620], fill=(20,52,110), outline=ICE)
    balloon(d, 108+math.sin(t)*3, 230-u*40, 34)
    def ov(o):
        o.title([L("*1960* : Joe Kittinger")], a, y=200, size=66)
        km = int(30*ease((a-.4)/max(1.0, dur*.7)))
        o.card('ALTITUDE', f'PLUS DE {km} KM' if km >= 30 else f'{km} KM', 540, 420, a-.4)
    return ov

def hand(d, x, y, k, glove):
    col = SHADE if glove else SKIN
    def cap(a, b, w):
        d.line([a, b], fill=INK, width=int(w)+3); d.line([a, b], fill=col, width=int(w))
        d.ellipse([b[0]-w/2, b[1]-w/2, b[0]+w/2, b[1]+w/2], fill=col, outline=INK)
    for i, (dx, ln) in enumerate(((-21,44),(-7,54),(7,52),(21,40))):
        cap((x+dx*k*.9, y), (x+dx*k*1.15, y-ln), 10*k)
    cap((x-22*k, y+22), (x-44*k, y-4), 11*k)
    d.ellipse([x-28*k, y-16, x+28*k, y+44], fill=col, outline=INK, width=2)
    d.rectangle([x-19, y+36, x+19, y+90], fill=SUIT, outline=INK, width=2); d.rectangle([x-22, y+44, x+22, y+54], fill=BLUE, outline=INK)

@shot(A('p7', 'et', -.9))
def glove(img, t, a, dur):
    d = gridbg(img); hand(d, 108, 222, 1.0, True)
    if a > .8:
        for i in range(8):
            u = (t*2.2+i/8) % 1
            d.line([136+u*40, 214-u*22+math.sin(i)*8, 140+u*40, 212-u*22+math.sin(i)*8], fill=WHITE, width=2)
    def ov(o):
        o.title([L("Son gant droit"), L("*perd la pression*")], a, y=200, size=66)
    return ov

@shot(A('p7', 'sa', .0))
def hand_big(img, t, a, dur):
    d = gridbg(img); hand(d, 108, 222, 1+.55*ease(a/1.3), False)
    def ov(o):
        o.title([L("Sa main *gonfle*")], a, y=200, size=76)
        o.card('VOLUME', '× 2', 540, 420, a-.6)
    return ov

@shot(A('p7', 'quelques'))
def hand_ok(img, t, a, dur):
    d = gridbg(img); hand(d, 108, 222, 1.55-.55*ease((a-.2)/1.6), False)
    def ov(o):
        o.title([L("Quelques heures"), L("plus tard : *normale*")], a, y=200, size=62)
    return ov

def capsule(img, t, a, chute=True, gas=0.0):
    vgrad(img, [(0, NIGHT), (.6, (16,36,86)), (1, (60,120,210))]); d = ImageDraw.Draw(img); stars(d, t, 200)
    y = 228+math.sin(t*1.4)*3
    if chute:
        d.chord([48, 110, 168, 190], 180, 360, fill=(210,224,255), outline=INK)
        for x in range(52, 168, 23): d.line([x, 150, 108, y-30], fill=WHITE)
    d.pieslice([72, y-34, 144, y+66], 200, 340, fill=(110,130,170), outline=INK)
    d.polygon([(74,y+4),(84,y-28),(132,y-28),(142,y+4),(128,y+30),(88,y+30)], fill=(130,148,188), outline=INK)
    d.ellipse([96,y-14,120,y+10], fill=(14,26,60), outline=WHITE, width=2)
    for i in range(int(20*gas)):
        u = (t*1.6+i/20) % 1
        d.ellipse([140+u*46, y-12-u*30+math.sin(i*5)*8*u, 143+u*46, y-9-u*30+math.sin(i*5)*8*u], outline=WHITE)
    return d

@shot(A('p8'))
def soyuz(img, t, a, dur):
    capsule(img, t, a, chute=False)
    d = ImageDraw.Draw(img); d.ellipse([-90, 330, 306, 620], fill=(20,52,110), outline=ICE)
    def ov(o):
        o.title([L("*1971* : Soyouz 11")], a, y=200, size=76)
        o.pix('TROIS COSMONAUTES', 540, 1590, 6, WHITE, a-1.0)
    return ov

@shot(A('p8', 'au'))
def valve(img, t, a, dur):
    capsule(img, t, a, chute=False, gas=ease((a-.9)/.5))
    def ov(o):
        o.title([L("Une *valve*"), L("s'ouvre")], a, y=200, size=76)
        if a > 1.2: o.tag('L\'AIR S\'ÉCHAPPE', full((150, 206)), (640, 640), a-1.2)
    return ov

@shot(A('p8', 'aucun', -.2))
def memorial(img, t, a, dur):
    d = ImageDraw.Draw(img); vgrad(img, [(0, NIGHT), (1, DEEP)]); d = ImageDraw.Draw(img); stars(d, t, 300)
    for i, x in enumerate((60, 108, 156)):
        v = .7+.3*math.sin(t*2+i*2)
        for r in (9, 5): d.ellipse([x-r,210-r,x+r,210+r], fill=mix(DEEP, WHITE, v if r == 5 else .25))
    def ov(o):
        o.title([L("Aucun ne *survit*")], a, y=200, size=70)
    return ov

@shot(A('p9'))
def thin(img, t, a, dur):
    d = space(img, t, False)
    globe(img, 10+a*10, 20, 108, 232, 74); d = ImageDraw.Draw(img)
    d.arc([31, 155, 185, 309], 0, 360, fill=ICE, width=1)
    def ov(o):
        o.title([L("Une fine"), L("*couche d'air*")], a, y=200, size=76)
    return ov

@shot(A('p9', 'et'))
def outro(img, t, a, dur):
    d = space(img, t, True, 560, 260)
    body(d, 108, 232-a*2, 1.0, suit=True, tilt=math.sin(t*.7)*.12, t=t)
    d.line([108,250, 150,300, 216,318], fill=WHITE, width=2)
    def ov(o):
        o.title([L("Et *toi*...")], a+.1, y=200, size=92)
        if a > .8: o.title([L("tu accepterais de sortir"), L("dans *l'espace* ?")], a-.8, y=340, size=56)
    return ov

@cover
def couverture(img):
    d = space(img, 1.0, True, 540, 240); body(d, 108, 268, 1.35, tilt=-.3, t=1.0)
    return lambda o: o.title([L("Sans"), L("combinaison"), L("dans *l'espace*")], 9, y=640, size=112)

SFX += [('hook', .05, 'Sub drop, long', .9), ('timer', .1, 'Stopwatch', .8), ('cinema', .5, 'Impact, medium, on a soft surface', .9),
        ('swell', .3, 'Inflate', 1), ('boil', .2, 'Drips', .8), ('leak', .4, 'Latch, light', 1), ('black', .0, 'Power down', .7),
        ('air', .1, 'Reverse whoosh, long and soft', .8), ('valve', .9, 'Signal drop', .7), ('outro', .0, 'Shimmer, long, bright', .7)]

if __name__ == '__main__': main()
