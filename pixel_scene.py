"""La création de la bombe atomique (histoire). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
from fx import *
lerp = lambda a, b, u: a+(b-a)*u
LOS = (-106.3, 35.88); OAK = (-84.27, 36.01); HAN = (-119.5, 46.6); TRI = (-106.47, 33.68); HIRO = (132.46, 34.39); NAGA = (129.87, 32.75)

WASH = (-77.04, 38.9)

def since(t, p, w, off=0):
    """Secondes écoulées depuis le mot : ce qui s'affiche suit la voix."""
    return t-A(p, w, off)

def nucleus(d, cx, cy, r, seed=1, col=BLUE):
    rn = random.Random(seed)
    for i in range(int(r*1.6)):
        an = rn.random()*6.283; q = math.sqrt(rn.random())*r; x = cx+math.cos(an)*q; y = cy+math.sin(an)*q
        d.ellipse([x-4, y-4, x+4, y+4], fill=col if i % 2 else (226,236,255), outline=(20,40,90))

def atom_split(d, a, start):
    cx, cy = 108, 236; u = ease((a-start)/1.1)
    if a < start:
        nucleus(d, cx+math.sin(a*30)*clamp(a)*2, cy, 34)
        x = lerp(-10, cx-38, clamp(a/max(start, .1))); d.ellipse([x-5, cy-5, x+5, cy+5], fill=WHITE)
    else:
        for s in (-1, 1): nucleus(d, cx+s*56*u, cy+s*14*u, 24, 2+s)
        for k in range(10):
            an = k/10*6.283; r = 14+u*90; d.line([cx+math.cos(an)*r, cy+math.sin(an)*r, cx+math.cos(an)*(r+12*(1-u)+3), cy+math.sin(an)*(r+12*(1-u)+3)], fill=WHITE, width=2)

@shot(0)
def hook(img, t, a, dur):
    vgrad(img, [(0, (3,6,16)), (1, (8,18,44))]); spotlight(img, 108, 20, 112); streaks(img, t)
    z = .8+.2*ease(a/1.6); d = ImageDraw.Draw(img)
    orbit = lambda an, q: (108+math.cos(q)*98*z*math.cos(an)-math.sin(q)*34*z*math.sin(an), 258+math.cos(q)*98*z*math.sin(an)+math.sin(q)*34*z*math.cos(an))
    for an in (0, 1.05, 2.1): d.line([orbit(an, i/48*6.283) for i in range(49)], fill=(70,130,230), width=2)
    cluster(img, 108, 258, 34*z, ball=9*z)
    for k, an in enumerate((0, 1.05, 2.1)):
        x, y = orbit(an, t*3+k*2); sphere(img, x, y, 7, RAMP_ICE)
    def ov(o):
        o.punch([('COMMENT ON A CRÉÉ', 78, False), ('LA BOMBE', 176, True), ('ATOMIQUE', 150, False)], a+.5, y=170)
    return ov

@shot(A('p0', 'tout'))
def discovery(img, t, a, dur):
    d = gridbg(img); nucleus(d, 108, 240, 30, 6)
    x = 108+math.sin(a*2.2)*34*(1-clamp(a/1.8)); y = 240+math.cos(a*2.2)*18*(1-clamp(a/1.8))
    d.ellipse([x-52, y-52, x+52, y+52], outline=ICE, width=5); d.line([x+37, y+37, x+78, y+88], fill=ICE, width=9)
    def ov(o):
        title(o, a, "Tout commence dans", "un *laboratoire*", size=64)
        o.card('AU DÉPART', 'UNE DÉCOUVERTE', 540, 520, since(t, 'p0', 'decouverte'))
    return ov

def skyline(d, n=9, lights=1.0, y=310):
    r = random.Random(17)
    for i in range(n):
        x = 6+i*24; h = r.randrange(26, 56); d.rectangle([x, y-h, x+18, y], fill=(14,28,60), outline=EDGE)
        if i/n < lights:
            for wy in range(int(y-h+6), int(y-6), 10): d.rectangle([x+5, wy, x+9, wy+4], fill=(150,200,255))
    d.rectangle([0, y, W, H], fill=(8,14,32))

@shot(A('p0', 'et', -.2))
def secretcity(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=200); d = ImageDraw.Draw(img); skyline(d, lights=clamp(since(t, 'p0', 'villes')/1.2))
    def ov(o):
        title(o, a, "Jusqu'à des *villes*", "secrètes", size=70)
        o.card('CONSTRUITES', 'EN SECRET', 540, 520, since(t, 'p0', 'construites'))
    return ov

@shot(A('p1'))
def lab(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([20, 300, 196, 310], fill=ICE); d.rectangle([30, 310, 40, 372], fill=EDGE); d.rectangle([176, 310, 186, 372], fill=EDGE)
    for i, x in enumerate((52, 104, 158)):
        d.polygon([(x-6, 254), (x+6, 254), (x+6, 270), (x+18, 299), (x-18, 299), (x+6-12, 270)], fill=(10,20,44), outline=WHITE)
        d.polygon([(x-13, 286), (x+13, 286), (x+17, 298), (x-17, 298)], fill=BLUE)
        for k in range(3):
            u = (t*.8+k/3+i*.2) % 1; d.ellipse([x-3, 284-u*40, x+1, 288-u*40], outline=ICE)
    def ov(o):
        title(o, a, "Décembre *1938*", "en Allemagne", size=68)
        o.card('DES CHIMISTES', 'ALLEMANDS', 540, 560, since(t, 'p1', 'chimistes', -.3))
    return ov

@shot(A('p1', 'quon', -.3))
def split(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 20, 100); d = ImageDraw.Draw(img); start = max(.8, A('p1', 'deux')-(t-a)); u = ease((a-start)/1.1)
    if a < start:
        cluster(img, 108+math.sin(a*30)*clamp(a)*2, 246, 36, ball=9); sphere(img, lerp(-10, 66, clamp(a/max(start, .1))), 246, 8, RAMP_ICE)
    else:
        for s in (-1, 1): cluster(img, 108+s*58*u, 246+s*16*u, 25, ball=8, seed=2+s)
        for k in range(10):
            an = k/10*6.283; r = 16+u*92; d.line([108+math.cos(an)*r, 246+math.sin(an)*r, 108+math.cos(an)*(r+12*(1-u)+4), 246+math.sin(an)*(r+12*(1-u)+4)], fill=WHITE, width=2)
    def ov(o):
        title(o, a, "Casser un noyau", "d'*uranium*", size=68)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1600, 4, GREY, a-.3)
    return ov

@shot(A('p1', 'et', -.2))
def energy(img, t, a, dur):
    d = gridbg(img); cx, cy = 108, 240
    for k in range(5):
        u = (a*.8+k/5) % 1; r = 10+u*96; d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=mix((226,236,255), (20,40,90), u), width=3)
    sphere(img, cx, cy, 28+math.sin(a*9)*2, RAMP_ICE)
    def ov(o):
        title(o, a, "Une énergie", "*énorme*", size=92)
    return ov

@shot(A('p2'))
def scholars(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([24, 130, 192, 228], fill=(10,22,48), outline=ICE, width=3)
    for i, w in enumerate((120, 90, 140, 70)): d.line([40, 148+i*20, 40+w*clamp(a*1.1-i*.35), 148+i*20], fill=(150,200,255), width=2)
    for i in range(3):
        if a > i*.35: person(d, 52+i*56, 350, 2.2, rim=(150,200,255))
    def ov(o):
        title(o, a, "Des savants", "voient le *danger*", size=68)
        o.card('ALERTE', 'DANGER', 540, 540, since(t, 'p2', 'danger'))
    return ov

@shot(A('p2', 'et', -.1))
def danger(img, t, a, dur):
    cam = camlerp((10, 50, 3.4), (10.4, 51, 6), a/dur); d = draw_map(img, cam); x, y = cam(10.4, 51.2); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "Et si les *nazis*", "en faisaient une arme ?", size=56)
        o.tag('ALLEMAGNE', full((x, y)), (540, 1500), since(t, 'p2', 'nazis', -.4))
    return ov

@shot(A('p2', 'aout', -.5))
def letter(img, t, a, dur):
    gridbg(img); spotlight(img, 100, 30, 110); d = ImageDraw.Draw(img); u = ease(a/.6); y = lerp(420, 130, u)
    d.rectangle([44, y, 172, y+180], fill=(226,236,255), outline=BLUE, width=3)
    r = random.Random(4)
    for i in range(10): d.line([58, y+22+i*13, 58+r.randrange(60, 100)*clamp(a*1.2-i*.14), y+22+i*13], fill=(40,70,130), width=3)
    s = clamp(since(t, 'p2', 'signe')/1.0)
    if s > 0:
        pts = [(70+i*3, y+160+math.sin(i*1.1)*6-i*.3) for i in range(int(20*s)+2)]; d.line(pts, fill=(10,20,44), width=2)
    q = clamp(since(t, 'p2', 'signe', -.5)/.5)
    if q > 0:
        px = 70+60*s; pen_hand(img, px+(1-ease(q))*120, y+160+math.sin(int(20*s)*1.1)*6-20*s*.3*(s > 0), 1.0)
    def ov(o):
        title(o, a, "Août *1939*", "la lettre d'Einstein", size=64)
        o.card('SIGNÉE', 'EINSTEIN', 540, 500, since(t, 'p2', 'signe'))
    return ov

@shot(A('p2', 'pour', -.1))
def washington(img, t, a, dur):
    cam = camlerp((-95, 39, 3.0), (-79, 39, 7), a/dur); d = draw_map(img, cam); p = cam(*WASH)
    pin(d, p[0], p[1], t, WHITE)
    def ov(o):
        title(o, a, "Une alerte pour", "la *Maison-Blanche*", size=64)
        o.tag('WASHINGTON', full(p), (540, 1450), a)
        o.card('POUR', 'LE PRÉSIDENT', 540, 520, since(t, 'p2', 'president'))
    return ov

@shot(A('p3'))
def later(img, t, a, dur):
    cam = camlerp((-98, 39, 2.4), (-98, 39, 3.0), a/dur); d = draw_map(img, cam, fills={'United States of America': (60,120,220)})
    def ov(o):
        title(o, a, "Trois ans", "plus tard", size=88)
        o.card('AUX', 'ÉTATS-UNIS', 540, 1500, since(t, 'p3', 'etats', -.2))
    return ov

@shot(A('p3', 'lancent', -.1))
def folder(img, t, a, dur):
    d = gridbg(img)
    d.polygon([(34,150),(92,150),(104,166),(182,166),(182,314),(34,314)], fill=(30,60,130), outline=ICE)
    d.rectangle([34, 180, 182, 314], fill=(44,86,170), outline=ICE)
    if since(t, 'p3', 'secret', -.5) > 0:
        d.rectangle([56, 226, 160, 262], fill=(8,14,30), outline=WHITE, width=3)
    def ov(o):
        title(o, a, "Un programme", "*secret*", size=84)
        o.pix('SECRET', 540, 1190, 9, WHITE, since(t, 'p3', 'secret', -.5))
        o.card('NOM DE CODE', 'PROJET MANHATTAN', 540, 520, since(t, 'p3', 'manhattan', -.4))
    return ov

@shot(A('p3', 'son', -.2))
def chief(img, t, a, dur):
    night(img, t, bottom=(30,62,124), ymax=200); spotlight(img, 108, 14, 74, y0=60); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,300),(50,268),(100,296),(160,262),(216,290),(216,H)], fill=(8,16,36))
    person(d, 108, 346, 3.2, rim=(150,200,255)); d.rectangle([90, 236, 126, 240], fill=(3,6,16), outline=ICE); d.rectangle([98, 224, 118, 238], fill=(3,6,16), outline=ICE)
    def ov(o):
        title(o, a, "Robert", "*Oppenheimer*", size=80)
        o.pix('DIRECTEUR SCIENTIFIQUE', 540, 520, 5, ICE, a-.3)
    return ov

@shot(A('p4'))
def stadium(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=180); d = ImageDraw.Draw(img)
    d.rectangle([0, 320, W, H], fill=(8,14,32))
    d.polygon([(16,320),(16,200),(200,270),(200,320)], fill=(20,40,86), outline=ICE)
    for i in range(1, 7): d.line([16, 200+i*17, 16+i*26, 200+i*17], fill=EDGE, width=2)
    for x in (20, 196): d.line([x, 200 if x < 100 else 270, x, 130], fill=ICE, width=2); d.rectangle([x-9, 122, x+9, 132], fill=WHITE)
    if since(t, 'p4', 'stade') > 0:
        r = 3+(t*14) % 10; d.ellipse([60-r, 296-r, 60+r, 296+r], outline=WHITE)
    def ov(o):
        title(o, a, "Décembre *1942*", "à Chicago", size=68)
        o.pix('SOUS LES GRADINS', 540, 500, 5, ICE, since(t, 'p4', 'gradins'))
    return ov

@shot(A('p4', 'une', -.2))
def chain(img, t, a, dur):
    d = gridbg(img); step = .85
    nodes = [(108, 150, 0)]
    for g in range(1, 4):
        for i in range(2**g): nodes.append((14+(i+.5)*188/2**g, 150+g*56, g))
    for k, (x, y, g) in enumerate(nodes):
        if g and a > g*step:
            parent = [n for n in nodes if n[2] == g-1]; j = [n for n in nodes if n[2] == g].index((x, y, g)); px, py, _ = parent[j//2]
            d.line([px, py, x, y], fill=(90,150,240))
        if a > g*step: d.ellipse([x-8, y-8, x+8, y+8], fill=WHITE if a-g*step < .25 else BLUE, outline=ICE)
    def ov(o):
        title(o, a, "La réaction", "en *chaîne*", size=76)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 640, 4, GREY, a-.3)
        o.card('LA PREUVE', "C'EST POSSIBLE", 540, 520-60, since(t, 'p4', 'preuve'))
    return ov

def usa(img, t, a, dur, sites):
    cam = camlerp((-100, 39, 2.9), (-101, 39, 3.3), a/dur); d = draw_map(img, cam); out = []
    for name, ll, when, box in sites:
        p = cam(*ll)
        if t-when > 0: pin(d, p[0], p[1], t, WHITE)
        out.append((name, p, t-when, box))
    return out

@shot(A('p5'))
def faster(img, t, a, dur):
    d = gridbg(img); m = (a*a*90+a*40) % 60; clock(d, 108, 240, 70, int(a*a*1.5) % 12, m)
    for i in range(5):
        u = (a*1.6+i/5) % 1; y = 160+i*40; d.line([-20+u*60, y, 10+u*60, y], fill=ICE, width=2); d.line([230-u*60, y+14, 200-u*60, y+14], fill=ICE, width=2)
    def ov(o):
        title(o, a, "Tout", "*s'accélère*", size=92)
    return ov

@shot(A('p5', 'des', -.1))
def rising(img, t, a, dur):
    night(img, t, bottom=(34,70,140), ymax=200); d = ImageDraw.Draw(img); r = random.Random(8)
    for i in range(8):
        x = 8+i*26; h = r.randrange(40, 96)*ease(clamp(a*1.1-i*.12))
        d.rectangle([x, 320-h, x+20, 320], fill=(14,28,60), outline=EDGE)
        for wy in range(int(326-h), 312, 12): d.rectangle([x+6, wy, x+12, wy+5], fill=(150,200,255))
    d.rectangle([0, 320, W, H], fill=(8,14,32))
    def ov(o):
        title(o, a, "De nouvelles villes", "*sortent de terre*", size=64)
    return ov

@shot(A('p5', 'oak', -.5))
def sites(img, t, a, dur):
    pts = usa(img, t, a, dur, [('OAK RIDGE', OAK, A('p5', 'oak'), (850, 1420)), ('HANFORD', HAN, A('p5', 'hanford'), (270, 620))])
    def ov(o):
        title(o, a, "Des villes", "*secrètes*", size=84)
        for n, p, s, box in pts: o.tag(n, full(p), box, s)
        o.card('ON Y PRODUIT', 'LE COMBUSTIBLE', 540, 520, since(t, 'p5', 'produit', -.2))
    return ov

@shot(A('p5', 'los', -.5))
def alamos(img, t, a, dur):
    night(img, t, bottom=(44,90,170), ymax=180); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,286),(20,286),(34,246),(80,246),(96,292),(136,292),(150,262),(196,262),(216,292),(216,H)], fill=(10,20,44), outline=EDGE)
    for i in range(6):
        x = 14+i*34; d.rectangle([x, 318, x+26, 338], fill=(22,44,92), outline=ICE); d.polygon([(x-2,318),(x+13,306),(x+28,318)], fill=(34,64,124))
        d.rectangle([x+9, 324, x+16, 331], fill=(150,200,255))
    def ov(o):
        title(o, a, "*Los Alamos*", "le laboratoire", size=68)
        o.card('AU MILIEU', 'DU DÉSERT', 540, 520, since(t, 'p5', 'desert'))
        o.card('ON Y FABRIQUE', 'LA BOMBE', 540, 1600, since(t, 'p5', 'fabrique'))
    return ov

@shot(A('p6'))
def crowd(img, t, a, dur):
    d = gridbg(img); n = int(77*ease(a/3.4))
    for i in range(n):
        x = 18+(i % 11)*18; y = 160+(i//11)*30
        person(d, x, y+22, .7, rim=(110,170,255))
    def ov(o):
        title(o, a, "Environ *130 000*", "personnes", size=68)
        o.card('SUR UN SEUL', 'PROJET', 540, 520, since(t, 'p6', 'travaillent', -.2))
    return ov

@shot(A('p6', 'et', -.2))
def blind(img, t, a, dur):
    d = gridbg(img)
    for i in range(3):
        x = 48+i*60; person(d, x, 330, 2.6, rim=ICE)
        q = clamp(since(t, 'p6', 'ignorent')*2-i*.3)
        if q > 0: d.text((0, 0), '', fill=WHITE); d.arc([x-9, 196, x+9, 214], 180, 90, fill=WHITE, width=3); d.line([x, 214, x, 222], fill=WHITE, width=3); d.rectangle([x-2, 227, x+1, 231], fill=WHITE)
    def ov(o):
        title(o, a, "Beaucoup", "ne *savent pas*", size=76)
    return ov

@shot(A('p6', 'le', -.3))
def money(img, t, a, dur):
    gridbg(img); spotlight(img, 108, 24, 118); streaks(img, t, 9, 12)
    for i in range(5):
        for k in range(int(clamp(a*1.6-i*.2)*(4+i*2))):
            x = 30+i*39; y = 334-k*9; shaded(img, lambda d: d.ellipse([x-17, y-7, x+17, y+6], fill=255), RAMP_BLUE, bevel=3)
    def ov(o):
        title(o, a, "Près de", "*2 milliards $*", size=80)
        o.pix("DOLLARS DE L'ÉPOQUE", 540, 520, 5, ICE, a-.6)
    return ov

def desert(img, t, flash):
    night(img, t, bottom=mix((30,60,120), (200,224,255), flash), ymax=180); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,306),(40,292),(90,308),(150,290),(216,304),(216,H)], fill=(8,14,32))
    d.line([150, 292, 150, 236], fill=EDGE, width=2); d.line([138, 292, 150, 236, 162, 292], fill=EDGE); d.rectangle([144, 228, 156, 238], fill=(3,6,16), outline=ICE)
    return d

@shot(A('p7'))
def newmexico(img, t, a, dur):
    cam = camlerp((-101, 38, 4), (-103, 35.5, 5.5), a/dur); d = draw_map(img, cam); p = cam(*TRI); pin(d, p[0], p[1], t, WHITE)
    def ov(o):
        title(o, a, "*16 juillet* 1945", "premier essai", size=68)
        o.tag('NOUVEAU-MEXIQUE', full(p), (540, 1500), a-.6)
    return ov

@shot(A('p7', 'au', -.1))
def trinity(img, t, a, dur):
    d = desert(img, t, .25*ease(a/dur)); u = ease(a/dur)
    person(d, 16+30*u, 330, 1.2, rim=ICE, step=math.sin(a*7)); person(d, 38+30*u, 332, 1.2, rim=ICE, step=math.sin(a*7+2))
    if int(a*3) % 2 == 0: d.ellipse([147, 230, 153, 236], fill=WHITE)
    def ov(o):
        title(o, a, "Au petit", "*matin*", size=88)
        o.card('DANS LE', 'DÉSERT', 540, 520, since(t, 'p7', 'desert'))
    return ov

@shot(A('p7', 'une', -.3))
def flash(img, t, a, dur):
    u = clamp(1-abs(a-.7)/1.6); d = desert(img, t, u)
    r = 8+80*ease(a/1.4); d.ellipse([150-r, 270-r, 150+r, 270+r], outline=WHITE, width=3)
    d.ellipse([150-r*.4, 270-r*.4, 150+r*.4, 270+r*.4], fill=(240,246,255))
    d.polygon([(0,H),(0,306),(40,292),(90,308),(150,290),(216,304),(216,H)], fill=(8,14,32))
    person(d, 40, 330, 1.2, rim=WHITE); person(d, 62, 332, 1.2, rim=WHITE)
    def ov(o):
        title(o, a, "Ça", "*marche*", size=110)
    return ov

def calendar(d, a, col=BLUE):
    d.rectangle([50, 176, 166, 300], fill=(226,236,255), outline=ICE, width=3); d.rectangle([50, 176, 166, 204], fill=col)
    for k in range(int(clamp(a/1.1)*21)):
        x = 60+(k % 7)*14; y = 214+(k//7)*22; d.line([x, y, x+10, y+14], fill=(40,70,130), width=2); d.line([x+10, y, x, y+14], fill=(40,70,130), width=2)

@shot(A('p8'))
def weeks(img, t, a, dur):
    d = gridbg(img); calendar(d, a)
    def ov(o):
        title(o, a, "*Trois semaines*", "plus tard", size=80)
    return ov

def strike(img, t, a, dur, ll, name, start, end):
    cam = camlerp(start, end, a/dur); d = draw_map(img, cam); p = cam(*ll); pin(d, p[0], p[1], t, WHITE)
    for k in range(3):
        u = (a*.7+k/3) % 1; r = 6+u*46; d.ellipse([p[0]-r, p[1]-r*.5, p[0]+r, p[1]+r*.5], outline=mix((226,236,255), (20,40,90), u))
    return p

@shot(A('p8', '6', -.4))
def japan(img, t, a, dur):
    p = strike(img, t, a, dur, HIRO, 'HIROSHIMA', (136, 36, 9), (132.6, 34.6, 26))
    def ov(o):
        title(o, a, "*6 août*", "1945", size=88)
        o.tag('HIROSHIMA', full(p), (540, 1500), since(t, 'p8', 'hiroshima', -.6))
    return ov

@shot(A('p8', '9', -.4))
def nagasaki(img, t, a, dur):
    p = strike(img, t, a, dur, NAGA, 'NAGASAKI', (132.4, 34.4, 20), (130.2, 33.0, 32))
    def ov(o):
        title(o, a, "*9 août*", "1945", size=88)
        o.tag('NAGASAKI', full(p), (540, 1500), since(t, 'p8', 'nagasaki', -.6))
    return ov

def crane(d, x, y, s, col=(226,236,255)):
    d.polygon([(x-18*s,y-2*s),(x,y+6*s),(x-4*s,y-18*s)], fill=col, outline=BLUE)
    d.polygon([(x+18*s,y-4*s),(x,y+6*s),(x+8*s,y-16*s)], fill=col, outline=BLUE)
    d.polygon([(x-7*s,y+2*s),(x+7*s,y+2*s),(x,y+11*s)], fill=col, outline=BLUE)
    d.line([x+16*s,y-4*s,x+27*s,y-14*s,x+31*s,y-10*s], fill=col, width=2)

@shot(A('p9'))
def yearend(img, t, a, dur):
    d = gridbg(img); calendar(d, a*.8, (60,110,210))
    def ov(o):
        title(o, a, "Avant la fin", "de *1945*", size=84)
        o.card('LE BILAN', 'TRÈS LOURD', 540, 520, a-.8)
    return ov

@shot(A('p9', 'entre', -.1))
def memorial(img, t, a, dur):
    night(img, t, bottom=(24,48,100), ymax=384); d = ImageDraw.Draw(img)
    for i, (x, y, s) in enumerate(((48,200,1.0),(150,180,.8),(108,250,1.4),(56,310,.8),(162,300,1.1))):
        if a > i*.3: crane(d, x+math.sin(t+i)*4, y+math.sin(t*1.7+i)*5, s)
    def ov(o):
        title(o, a, "*150 000* à plus de", "*200 000* morts", size=62)
        o.pix('FIN 1945, SELON LES ESTIMATIONS', 540, 520, 4, ICE, since(t, 'p9', 'estimations', -1))
    return ov

@shot(A('p9', 'le', -.2))
def surrender(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([52, 140, 164, 290], fill=(226,236,255), outline=BLUE, width=3)
    for i in range(8): d.line([64, 160+i*13, 152, 160+i*13], fill=(40,70,130), width=3)
    d.line([104, 268, 104+40*clamp(a), 262], fill=(10,20,44), width=3)
    def ov(o):
        title(o, a, "Le Japon", "*capitule*", size=88)
    return ov

@shot(A('p9', 'seconde', -.3))
def peace(img, t, a, dur):
    cam = camlerp((60, 25, 1.6), (20, 30, 1.15), a/dur); d = draw_map(img, cam)
    def ov(o):
        title(o, a, "La Seconde Guerre", "mondiale *s'arrête*", size=64)
        o.card('FIN DE LA GUERRE', '1945', 540, 1450, a-.4)
    return ov

@shot(A('p10'))
def outro(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([20, 140, 196, 268], fill=(10,22,48), outline=ICE, width=3); nucleus(d, 70, 204, 26, 9)
    for i, w in enumerate((60, 40, 70)): d.line([112, 180+i*24, 112+w*clamp(a*1.2-i*.4), 180+i*24], fill=(150,200,255), width=2)
    person(d, 108, 352, 2.2, rim=(150,200,255))
    def ov(o):
        title(o, a, "Et *toi*...", size=92)
        o.card('SI TU ÉTAIS', "L'UN DES SAVANTS", 540, 520, since(t, 'p10', 'si', -.1))
    return ov

@shot(A('p10', 'est', -.1))
def choice(img, t, a, dur):
    night(img, t, ymax=240); spotlight(img, 108, 10, 70, y0=80); streaks(img, t, 3, 14); d = ImageDraw.Draw(img); d.polygon([(0,H),(0,320),(216,300),(216,H)], fill=(4,8,20))
    person(d, 108, 346, 2.4+.5*ease(a/dur), rim=(150,200,255))
    def ov(o):
        title(o, a, "Tu aurais", "*continué* ?", size=92)
    return ov

@cover
def couverture(img):
    d = gridbg(img); nucleus(d, 108, 262, 46)
    for k, an in enumerate((0, 60, 120)):
        c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
        d.line([(108+math.cos(i/40*6.283)*92*c-math.sin(i/40*6.283)*32*s, 262+math.cos(i/40*6.283)*92*s+math.sin(i/40*6.283)*32*c) for i in range(41)], fill=ICE, width=3)
    return lambda o: title(o, 9, "La création de", "la *bombe atomique*", size=92, y=440)

SFX += [('hook', .1, 'Riser, 2 s, soft', .5), ('split', .9, 'Burst', .8), ('letter', .1, 'Paper slide', .9), ('folder', .3, 'Book closing', .7),
        ('stadium', .2, 'Power up', .5), ('chain', .1, 'Bubble pop, medium', .7), ('money', .2, 'Coins stacking', .7),
        ('flash', .5, 'Cinematic thunderclap, massive', .8), ('surrender', .2, 'Pencil writing', .6)]

if __name__ == '__main__': main()
