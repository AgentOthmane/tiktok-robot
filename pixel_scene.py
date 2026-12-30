"""Comment l'Europe a pris le contrôle du monde (30/12). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from cine import *
import cine

lerp = lambda a, b, u: a+(b-a)*u
RED = (255, 84, 56); CREAM = (244, 228, 198); BLACK = (12, 6, 8); GOLD = (250, 190, 80); CYAN = (130, 214, 226); SICKB = (86, 150, 232); GRN = (168, 214, 84)
def since(t, p, w=None, off=0): return t-A(p, w, off)

def titre(o, a, *lines, size=70, y=230):
    o.title([L(x) for x in lines], a, y=y, size=size)
FINPLAN = [0.0]
def atemps(age):
    """Un texte attendu trop tard apparaît au plus tard 1,9 s avant la fin du plan."""
    return max(age, cine.CLOCK[0]-(FINPLAN[0]-1.9))
def cap(o, text, age, y=1570, fill=RED, fg=(255,255,255), size=54, label=None, x=540):
    """Bandeau franc, à angles droits."""
    age = atemps(age)
    if age <= 0: return
    u = ease(age/.25); f = font(size); lm = pixel_mask(label) if label else None
    w = max(f.getlength(text), lm.width*4 if lm else 0)+64; h = size+(84 if label else 40)
    x0 = x-w/2; y0 = y-h/2
    o.d.rectangle([x0+10, y0+10, x0+10+w*u, y0+h+10], fill=(0,0,0,150)); o.d.rectangle([x0, y0, x0+w*u, y0+h], fill=fill+(255,))
    if u > .85:
        if label:
            big = lm.resize((lm.width*4, lm.height*4), Image.NEAREST); o.im.paste(fg, (int(x-big.width/2), int(y0+4)), big)
        o.d.text((x, y+(20 if label else 0)), text, font=f, fill=fg+(255,), anchor='mm')
    o.log('carte:'+text, (x0, y0, x0+w, y0+h))
def nombre(o, text, age, y, size=300, fill=(255,255,255)):
    age = atemps(age)
    if age <= 0: return
    f = font(int(size*(1+.18*(1-ease(age/.2))))); o.d.text((540, y), text, font=f, fill=fill+(255,), anchor='mm', stroke_width=8, stroke_fill=BLACK+(255,))
    w = font(size).getlength(text); o.log('titre:'+text, (540-w/2, y-size*.4, 540+w/2, y+size*.4))

# coupes franches : aucun effet entre les plans (demandé le 30/12)
def plan(p, word=None, off=0, fx=True):
    """Déclare un plan qui commence sur un mot."""
    def deco(fn):
        def run(img, t, lt, dur):
            cine.CLOCK[0] = t; FINPLAN[0] = t-lt+dur; im, ov = fn(t, lt, dur); img.paste(im); return ov
        run.__name__ = fn.__name__
        SHOTS.append((0 if p == 'hook' and word is None else A(p, word, off), fn.__name__, run))
        return fn
    return deco

# ---------- décors communs ----------

def banniere(o, text, age, y=1570, fill=RED, size=54, label=None): cap(o, text, age, y, fill, size=size, label=label)
def T(o, a, *l, size=82): titre(o, a, *l, size=size)

def paves(G, y, lum=26, hi=70):
    d = ImageDraw.Draw(G); d.rectangle([0, y, W, H], fill=lum); r = random.Random(4)
    for i in range(520):
        yy = int(y+2+(r.random()**1.4)*(H-y-2)); xx = r.randrange(W); d.line([xx, yy, xx+2+(yy-y)//16, yy], fill=hi if r.random() < .5 else lum+14)

# ---------- cartes ----------
EUROPE = ['France','Germany','Italy','Spain','Portugal','United Kingdom','Ireland','Netherlands','Belgium','Poland','Austria','Switzerland','Denmark','Norway','Sweden','Finland',
 'Czechia','Slovakia','Hungary','Romania','Bulgaria','Greece','Serbia','Croatia','Bosnia and Herz.','Albania','Lithuania','Latvia','Estonia','Belarus','Ukraine','Moldova','Slovenia','Macedonia','Montenegro','Luxembourg','Iceland','Kosovo']
# ordre de conquête stylisé (schéma) : Amériques, Asie, Océanie, Afrique, reste
PRIS = ['Mexico','Peru','Brazil','Cuba','Colombia','Argentina','Chile','Bolivia','Venezuela','Ecuador','United States of America','Canada','Paraguay','Uruguay','Guatemala',
 'India','Indonesia','Philippines','Sri Lanka','Myanmar','Vietnam','Cambodia','Laos','Malaysia','Australia','New Zealand','Papua New Guinea','Russia','Kazakhstan',
 'Algeria','Nigeria','Dem. Rep. Congo','Sudan','Egypt','South Africa','Angola','Mozambique','Tanzania','Kenya','Mali','Niger','Chad','Mauritania','Zambia','Namibia','Botswana','Zimbabwe',
 'Madagascar','Cameroon','Somalia','Libya','Ghana','Côte d\'Ivoire','Senegal','Guinea','Uganda','Morocco','Tunisia','Pakistan','Bangladesh','Iraq','Syria','Jordan','Yemen','Oman','Uzbekistan','Turkmenistan','Greenland']
AFRIQUE = ['Algeria','Nigeria','Dem. Rep. Congo','Sudan','S. Sudan','Egypt','South Africa','Angola','Mozambique','Tanzania','Kenya','Mali','Niger','Chad','Mauritania','Zambia','Namibia','Botswana','Zimbabwe',
 'Madagascar','Cameroon','Somalia','Somaliland','Libya','Ghana','Côte d\'Ivoire','Senegal','Guinea','Uganda','Morocco','Tunisia','Gabon','Congo','Central African Rep.','Eq. Guinea','Benin','Togo','Burkina Faso',
 'Sierra Leone','Gambia','Guinea-Bissau','W. Sahara','Eritrea','Djibouti','Rwanda','Burundi','Malawi','Lesotho','eSwatini','Liberia','Ethiopia']
def carte(cam, fills, atlas=None):
    im = Image.new('RGB', (W, H), (8,10,22)); draw_map(im, cam, fills, atlas=atlas); return im
def carte_europe(t, lt, dur, z0=9, z1=2.0, u=None):
    u = ease(clamp(lt/dur)) if u is None else u
    cam = camlerp((14, 50, z0*1.0), (10, 26, z1), u, cy=270)
    return cam

def mer(G, t, y0, lum=40, hi=120):
    d = ImageDraw.Draw(G); d.rectangle([0, y0, W, H], fill=lum); r = random.Random(8)
    for i in range(240):
        y = y0+3+(r.random()**1.3)*(H-y0-3); x = (r.random()*W+t*(6+(y-y0)/9)) % (W+30)-15; l = 3+(y-y0)/14
        d.line([x, y+math.sin(t*2+i)*1.5, x+l, y+math.sin(t*2+i)*1.5], fill=hi if i % 3 == 0 else lum+22)
def jonque(G, x, y, s, t, val=8, rimv=215):
    b = math.sin(t*1.6+x)*3*s
    P = lambda dx, dy: (x+dx*s, y+dy*s+b)
    def shape(d):
        d.polygon([P(-70,-10), P(-56,-30), P(-40,-12), P(44,-14), P(66,-36), P(74,-8), P(52,16), P(-52,16)], fill=255)
        for mx, h, w in ((-34,86,20), (6,118,26), (42,74,18)):
            d.line([P(mx,-12), P(mx,-h-18)], fill=255, width=max(1, int(3*s)))
            d.polygon([P(mx-w, -h-6), P(mx+w*.8, -h-14), P(mx+w, -28), P(mx-w*.9, -24)], fill=255)
    rim(G, shape, val, rimv)
    d = ImageDraw.Draw(G)
    for mx, h, w in ((-34,86,20), (6,118,26), (42,74,18)):
        for k in range(1, 6):
            yy = -28-(h-28)*k/6; d.line([P(mx-w*.95, yy+3), P(mx+w*.95, yy-2)], fill=90)
        d.polygon([P(mx, -h-18), P(mx+14+math.sin(t*5+mx)*2, -h-15), P(mx, -h-11)], fill=rimv)
def caravelle(G, x, y, s, t, val=8, rimv=225):
    b = math.sin(t*1.9+x)*2.5*s
    P = lambda dx, dy: (x+dx*s, y+dy*s+b)
    def shape(d):
        d.polygon([P(-48,-14), P(-34,-24), P(-24,-12), P(34,-12), P(58,-24), P(40,12), P(-36,12)], fill=255)
        for mx, h in ((-18,74), (14,92)):
            d.line([P(mx,-12), P(mx,-h)], fill=255, width=max(1, int(2.5*s)))
            d.polygon([P(mx-19,-h+12), P(mx+19,-h+12), P(mx+23,-h+30), P(mx+19,-30), P(mx-19,-30), P(mx-14,-h+32)], fill=255)
    rim(G, shape, val, rimv)
    d = ImageDraw.Draw(G)
    for mx, h in ((-18,74), (14,92)):
        cy = -h/2-6
        d.line([P(mx,cy-12), P(mx,cy+12)], fill=150, width=max(1,int(2*s))); d.line([P(mx-9,cy-3), P(mx+9,cy-3)], fill=150, width=max(1,int(2*s)))
def canon(G, x, y, s, fire=-1.0, t=0, face=1):
    P = lambda dx, dy: (x+dx*s*face, y+dy*s)
    k = 8*max(0, 1-fire*3) if fire >= 0 else 0
    solid(G, lambda d: d.polygon([P(-34-k,-42), P(46-k,-52), P(46-k,-38), P(-30-k,-20)], fill=255), 24, 215)
    solid(G, lambda d: d.ellipse([*P(-44-k,-44), *P(-26-k,-22)] if face > 0 else [*P(-26-k,-44), *P(-44-k,-22)], fill=255), 24, 200)
    solid(G, lambda d: d.polygon([P(-30-k,-24), P(10-k,-26), P(-46-k,8), P(-60-k,8)], fill=255), 14, 130, 3)
    d = ImageDraw.Draw(G); cx, cy = P(-4-k,-8); r = 20*s
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=170, width=max(2, int(4*s)))
    for i in range(8):
        an = i*math.pi/4-(k/8 if fire >= 0 else 0); d.line([cx, cy, cx+r*math.cos(an), cy+r*math.sin(an)], fill=130, width=max(1,int(2*s)))
    d.ellipse([cx-4*s, cy-4*s, cx+4*s, cy+4*s], fill=220)
    if 0 <= fire < .9:
        mx, my = P(52,-46); u = fire/.9
        if fire < .18:
            glow(G, mx, my, 90*s, 230); d = ImageDraw.Draw(G)
            for i in range(9):
                an = -.9+i*.22; l = (18+(i % 3)*12)*s; d.line([mx, my, mx+face*math.cos(an)*l, my+math.sin(an)*l*.7], fill=255, width=2)
        r2 = random.Random(3)
        for i in range(14):
            px = mx+face*(u*60+r2.uniform(-10,18))*s; py = my-u*26*s+r2.uniform(-12,12)*s; rr = (5+u*14)*s*r2.uniform(.6,1.2)
            d.ellipse([px-rr, py-rr, px+rr, py+rr], fill=int(190-150*u+r2.uniform(0,30)))
def usine(G, t, base, seed=2, lum=18):
    d = ImageDraw.Draw(G); r = random.Random(seed)
    for i, x in enumerate((24, 84, 196, 240)):
        h = (170, 126, 190, 118)[i]
        for k in range(16):
            u = (t*.35+k/16+i*.2) % 1; px = x+u*70+math.sin(k+t)*5; py = base-h-10-u*130; rr = 5+u*19
            d.ellipse([px-rr, py-rr, px+rr, py+rr], fill=int(128-86*u))
        d.polygon([(x-8, base), (x-5, base-h), (x+6, base-h), (x+9, base)], fill=lum); d.rectangle([x-7, base-h-4, x+8, base-h], fill=lum+30)
    x = 0
    while x < W:
        w = 46; d.polygon([(x, base), (x, base-52), (x+w*.66, base-76), (x+w*.66, base-52), (x+w, base-52), (x+w, base)], fill=lum+10)
        for wx in range(x+6, x+w-6, 11): d.rectangle([wx, base-36, wx+5, base-24], fill=225 if math.sin(t*2+wx) > -.6 else 130)
        x += w
def vapeur(G, x, y, s, t):
    P = lambda dx, dy: (x+dx*s, y+dy*s+math.sin(t*1.3)*2)
    d = ImageDraw.Draw(G)
    for k in range(14):
        u = (t*.5+k/14) % 1; px, py = P(4-u*96, -62-u*30); rr = (4+u*13)*s; d.ellipse([px-rr, py-rr, px+rr, py+rr], fill=int(150-110*u))
    rim(G, lambda d: [d.polygon([P(-70,-14), P(68,-14), P(52,12), P(-58,12)], fill=255), d.rectangle([*P(-28,-32), *P(26,-14)], fill=255),
                      d.rectangle([*P(-4,-62), *P(12,-30)], fill=255), d.line([P(-52,-14), P(-52,-66)], fill=255, width=2), d.line([P(48,-14), P(48,-62)], fill=255, width=2)], 8, 220)
    d = ImageDraw.Draw(G)
    for i in range(7): d.point(P(-24+i*8,-22), fill=230)
def mitrailleuse(G, x, y, s, t, fire):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    d = ImageDraw.Draw(G)
    for a, b in (((0,-22), (-26,16)), ((0,-22), (24,16)), ((0,-22), (0,18))): d.line([P(*a), P(*b)], fill=10, width=max(2, int(5*s)))
    solid(G, lambda d: d.rectangle([*P(-18,-36), *P(14,-18)], fill=255), 20, 190)
    solid(G, lambda d: d.rectangle([*P(14,-33), *P(62,-22)], fill=255), 30, 225, 3)
    d = ImageDraw.Draw(G)
    for k in range(22, 58, 7): d.line([P(k,-33), P(k,-22)], fill=20)
    if fire and int(t*14) % 2 == 0:
        mx, my = P(66,-27); glow(G, mx, my, 34*s, 220); d = ImageDraw.Draw(G)
        for an in (-.5, 0, .5): d.line([mx, my, mx+math.cos(an)*18*s, my+math.sin(an)*14*s], fill=255, width=2)

# =============== ACCROCHE ===============
def europe_rouge(extra=None): 
    f = {n: (255,110,72) for n in EUROPE}; f.update(extra or {}); return f

@plan('hook', fx=False)
def h1(t, lt, dur):
    im = carte(camlerp((12, 49, 8.5), (16, 46, 4.0), ease(clamp(lt/dur)), cy=260), europe_rouge())
    def ov(o):
        T(o, lt+.3, 'Regarde ce petit', '*bout de terre.*', size=88)
    return im, ov

@plan('hook', 'peine', -0.3)
def h2(t, lt, dur):
    G = vg((0,6), (240,26), (480,6)); glow(G, 135, 240, 190, 90); motes(G, t, 60, 130)
    im = tone(G, COLD); d = ImageDraw.Draw(im)
    n = int(8*clamp((lt-.2)/1.1)+.001)
    for i in range(100):
        x = 58+(i % 10)*17; y = 150+(i//10)*17
        on = i < n; d.rectangle([x, y, x+12, y+12], fill=(255,100,70) if on else (38,56,96), outline=(10,12,24))
    def ov(o):
        T(o, lt, 'Sur la Terre,', '*presque rien.*')
        nombre(o, f'{n} %', lt-.2, 1570, 220, (255,140,100))
    return im, ov

@plan('hook', 'quatre', -0.1)
def h3(t, lt, dur):
    k = clamp(since(t,'hook','Européens')/max(.5, A('hook','Comment',-1.6)-A('hook','Européens')))
    k = max(k, clamp(lt/max(.5, dur-1.9)))
    n = int(len(PRIS)*ease(k))
    im = carte(Cam(12, 14, .86+.03*clamp(lt/dur), cy=250), europe_rouge({c: (232,70,52) for c in PRIS[:n]}))
    def ov(o):
        T(o, lt, 'En quatre siècles,', '*tout bascule.*')
        nombre(o, f'{int(84*ease(k))} %', since(t,'hook','Européens'), 1500, 240, (255,140,100))
        o.pix('CONQUIS DE 1492 À 1914 - SCHÉMA', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('hook', 'Comment', -1.2)
def h4(t, lt, dur):
    G = vg((0,6), (260,52), (330,150), (480,8)); glow(G, 135, 300, 120, 120, 1.6, .8)
    mer(G, t, 330, 26, 110); figure(G, 135, 420, 150, 'bourgeois', face=1, light=235, seed=1)
    caravelle(G, 226, 338, .6, t); birds(G, t, 190, 6)
    im = camera(tone(G, DUSK), 1.0+.12*ease(lt/dur), 135, 320)
    def ov(o):
        o.punch([('COMMENT ?', 190, True)], lt+.05, y=250)
    return im, ov

# =============== LA CHINE ===============
@plan('chine')
def c1(t, lt, dur):
    y = int(1405*1) 
    im = carte(camlerp((60, 30, 1.6), (108, 30, 4.6), ease(clamp(lt/2.6)), cy=260), {'China': (232,176,70), 'Taiwan': (232,176,70)})
    def ov(o):
        T(o, lt, 'Retour en', size=64) if False else T(o, lt, 'Nous sommes en', size=72)
        nombre(o, '1405', lt-.3, 420, 200, (255,214,120))
    return im, ov

@plan('chine', 'choisirais', -0.3)
def c2(t, lt, dur):
    G = vg((0,10), (300,150), (330,90), (480,20)); glow(G, 200, 250, 130, 110)
    mer(G, t, 330, 36, 130)
    for x, k in ((24,0), (62,1), (226,2)):
        pass
    rim(G, lambda d: [d.polygon([(30,318), (240,318), (212,296), (58,296)], fill=255), d.rectangle([78,258,192,296], fill=255),
                      d.polygon([(54,262), (135,222), (216,262)], fill=255), d.rectangle([98,210,172,232], fill=255), d.polygon([(78,214), (135,180), (192,214)], fill=255)], 10, 225)
    d = ImageDraw.Draw(G)
    for x in range(90, 190, 17): d.rectangle([x, 270, x+7, 290], fill=200)
    figure(G, 135, 420, 120, 'pasteur' if False else 'vieux', face=1, light=230, seed=4)
    im = camera(tone(G, DUSK), 1.0+.08*ease(lt/dur), 135, 300)
    def ov(o):
        T(o, lt, 'Le futur maître', '*du monde ?*')
        banniere(o, 'LA CHINE', since(t,'chine','Chine',-1.2), 1560, (206,120,30), 96)
    return im, ov

@plan('chine', 'amiral', -0.4)
def c3(t, lt, dur):
    G = vg((0,30), (230,170), (270,120), (480,30)); glow(G, 40, 230, 110, 110)
    mer(G, t, 268, 34, 140)
    n = 1+int(8*clamp(lt/(dur*.75)))
    pos = [(150,392,1.15), (50,316,.55), (222,322,.6), (118,292,.38), (188,284,.3), (30,282,.28), (84,440,.7), (246,388,.55), (236,276,.24)]
    for x, y, s in sorted(pos[:n], key=lambda p: p[1]): jonque(G, x+lt*4, y, s, t)
    birds(G, t, 150, 7)
    im = camera(tone(G, SEPIA), 1.1-.1*ease(lt/dur), 150, 320)
    def ov(o):
        T(o, lt, "L'amiral", '*Zheng He*')
        k = clamp(since(t,'chine','27')/1.2); banniere(o, f'{int(27000*ease(k)):,}'.replace(',', ' '), since(t,'chine','27'), 1560, (150,90,20), 100, 'HOMMES : PLUS DE')
    return im, ov

# =============== LE RETOUR ===============
def quai(t, lt, stop):
    G = vg((0,8), (260,70), (480,10)); glow(G, 210, 180, 60, 130)
    mer(G, t*(1-stop), 300, 24, 80)
    jonque(G, 70, 330, .8, t*(1-stop), 8, 150); jonque(G, 196, 318, .6, t*(1-stop), 8, 130)
    d = ImageDraw.Draw(G); d.polygon([(0,384), (270,362), (270,480), (0,480)], fill=16)
    for x in range(8, 270, 28): d.rectangle([x, 366-int(x/13)+14, x+5, 400-int(x/13)+14], fill=40)
    return G

@plan('retour')
def r_1(t, lt, dur):
    G = quai(t, lt, clamp(since(t,'retour','tout')/.6))
    figure(G, 200, 430, 112, 'vieux', face=-1, light=200, seed=2)
    im = camera(tone(G, COLD), 1.0+.08*ease(lt/dur), 135, 320)
    def ov(o):
        T(o, lt, 'Puis, en', size=72)
        nombre(o, '1433', since(t,'retour','1433'), 420, 200, (170,210,255))
        banniere(o, "TOUT S'ARRÊTE", since(t,'retour','tout',-.5), 1560, size=84)
    return im, ov

@plan('retour', 'cour', -0.3)
def r_2(t, lt, dur):
    G = vg((0,10), (300,40), (480,10)); glow(G, 135, 260, 150, 110)
    d = ImageDraw.Draw(G)
    for x in (26, 70, 200, 244): d.rectangle([x-10, 110, x+10, 400], fill=18); d.rectangle([x-14, 110, x+14, 124], fill=40)
    for i in range(3): d.rectangle([60-i*16, 350+i*16, 210+i*16, 366+i*16], fill=54-i*10)
    rim(G, lambda d: [d.rectangle([108,236,162,350], fill=255), d.polygon([(100,236), (135,202), (170,236)], fill=255)], 20, 200)
    figure(G, 135, 350, 130, 'bourgeois', face=1, light=235, seed=5, arms=[(104, 246), None] if lt > 1.0 else None)
    figure(G, 54, 440, 96, 'ouvrier', face=1, seed=6); figure(G, 224, 440, 96, 'vieux', face=-1, seed=7)
    im = camera(tone(G, EMBER), 1.0+.1*ease(lt/dur), 135, 300)
    def ov(o):
        T(o, lt, 'La cour', "*n'en veut plus.*")
        banniere(o, 'UN SEUL POUVOIR', since(t,'retour','pouvoir'), 1560, size=72)
    return im, ov

@plan('retour', 'flotte', -0.5)
def r_3(t, lt, dur):
    u = clamp(lt/dur)
    G = vg((0,6), (250,int(60-40*u)), (480,6)); mer(G, 0, 300, 18, 54)
    for x, y, s in ((60,330,.7), (170,350,.95), (240,316,.4)): jonque(G, x, y, s, 0, 8, int(160-100*u))
    motes(G, t, 50, 140)
    im = camera(tone(G, COLD), 1.12-.1*ease(u), 140, 320)
    def ov(o):
        T(o, lt, 'La flotte', '*ne repart pas.*')
    return im, ov

# =============== L'EUROPE DIVISÉE ===============
ETATS = {'France': (222,74,60), 'Spain': (236,170,60), 'Portugal': (90,190,120), 'United Kingdom': (90,140,230), 'Germany': (150,110,200), 'Italy': (70,180,190),
 'Poland': (210,100,150), 'Austria': (240,130,60), 'Netherlands': (250,200,90), 'Sweden': (100,160,210), 'Norway': (180,90,90), 'Denmark': (200,80,110), 'Switzerland': (120,200,160),
 'Belgium': (170,190,80), 'Czechia': (230,110,90), 'Hungary': (130,170,90), 'Romania': (170,120,180), 'Greece': (90,170,220), 'Bulgaria': (200,150,80), 'Serbia': (160,90,140),
 'Croatia': (220,140,120), 'Lithuania': (140,200,110), 'Belarus': (110,130,200), 'Ukraine': (215,185,75), 'Finland': (150,190,220), 'Ireland': (90,200,130)}
@plan('europe')
def e1(t, lt, dur):
    noms = list(ETATS); n = int(len(noms)*ease(clamp((lt-.5)/(dur*.6))))
    im = carte(camlerp((12, 48, 4.0), (10, 50, 8.6), ease(clamp(lt/dur)), cy=265), {c: ETATS[c] for c in noms[:n]})
    def ov(o):
        T(o, lt, "En Europe,", "*c'est l'inverse.*")
        banniere(o, 'DES DIZAINES D\'ÉTATS', since(t,'europe','dizaines',-.9), 1560, (60,90,170), 66)
    return im, ov

@plan('europe', 'qui', -0.5)
def e2(t, lt, dur):
    G = vg((0,8), (330,110), (480,16)); glow(G, 135, 320, 120, 90, 1.6, .7)
    paves(G, 372, 16, 50)
    k = lt % 1.5
    canon(G, 52, 372, .95, k-.2 if k > .2 else -1, t, 1); canon(G, 218, 372, .95, k-.95 if k > .95 else -1, t, -1)
    figure(G, 18, 444, 100, 'ouvrier', face=1, seed=8); figure(G, 254, 444, 100, 'monsieur', face=-1, seed=9)
    smoke(G, t, 150, 420, 50)
    hit = (.2 < k < .35) or (.95 < k < 1.1)
    im = camera(tone(G, EMBER), 1.04, 135, 310, 2 if hit else 0, t)
    def ov(o):
        T(o, lt, 'La guerre,', '*presque sans arrêt.*')
    return im, ov

@plan('europe', 'Quand', -0.2)
def e3(t, lt, dur):
    cam = Cam(2, 45, 9.5, cy=265)
    im = carte(cam, {'Portugal': (110,44,44) if since(t,'europe','non') > 0 else ETATS['Portugal'], 'Spain': (236,170,60) if since(t,'europe','voisin') > 0 else (60,70,100)})
    d = ImageDraw.Draw(im); a = cam(-8, 39.6); b = cam(-4, 40.4)
    k = since(t,'europe','frappe')
    if k > 0:
        u = ease(clamp(k/1.0)); pts = [(a[0]+(b[0]-a[0])*i/20*u, a[1]+(b[1]-a[1])*i/20*u-math.sin(math.pi*i/20*u)*26) for i in range(21)]
        d.line(pts, fill=(255,230,180), width=3); x, y = pts[-1]; d.ellipse([x-5,y-5,x+5,y+5], fill=(255,255,255))
    def ov(o):
        T(o, lt, 'Un roi dit', '*non ?*', size=96)
        banniere(o, 'ON VA CHEZ LE VOISIN', since(t,'europe','frappe',-.3), 1560, (170,100,20), 62)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('europe', 'Et', -0.2)
def e4(t, lt, dur):
    G = vg((0,20), (250,150), (290,210), (480,30)); glow(G, 210, 270, 100, 120)
    mer(G, t, 290, 44, 180)
    for x, y, s in ((120,370,1.15), (204,318,.6), (60,306,.45)): caravelle(G, x+lt*9, y, s, t)
    birds(G, t, 180, 8)
    im = camera(tone(G, DUSK), 1.0+.08*ease(lt/dur), 150, 320)
    def ov(o):
        T(o, lt, 'Colomb finit', '*par partir.*')
        banniere(o, '1492', lt-.4, 1560, (40,110,130), 110)
    return im, ov

# =============== LA POUDRE ===============
@plan('poudre')
def po1(t, lt, dur):
    G = vg((0,6), (300,30), (480,6)); glow(G, 135, 300, 140, 130)
    solid(G, lambda d: d.polygon([(52,360), (64,338), (206,338), (218,360), (190,392), (80,392)], fill=255), 16, 150)
    d = ImageDraw.Draw(G); r = random.Random(6)
    for i in range(700):
        q = r.random(); x = 135+r.gauss(0,30); top = 338-max(0, 62-abs(x-135))*1.05
        d.point((x, top+r.random()*(340-top)), fill=r.choice((6,14,30,80,190)))
    for i in range(26):
        u = (t*.9+i*.137) % 1; an = -1.57+((i*53) % 100-50)/60
        d.point((135+math.cos(an)*u*70, 274+math.sin(an)*u*90+u*u*40), fill=255)
    im = camera(tone(G, SEPIA), 1.0+.18*ease(lt/dur), 135, 320)
    def ov(o):
        T(o, lt, 'Regarde cette', '*poudre noire.*')
    return im, ov

@plan('poudre', 'Elle', -0.3)
def po2(t, lt, dur):
    im = carte(camlerp((60, 40, 1.7), (50, 40, 2.1), clamp(lt/dur), cy=260), {'China': (232,176,70), **{c: (255,110,72) for c in EUROPE}})
    cam = camlerp((60, 40, 1.7), (50, 40, 2.1), clamp(lt/dur), cy=260); d = ImageDraw.Draw(im)
    u = ease(clamp(since(t,'poudre','Chine')/1.4))
    if u > 0:
        a = cam(105, 34); b = cam(10, 50)
        pts = [(a[0]+(b[0]-a[0])*i/30*u, a[1]+(b[1]-a[1])*i/30*u-math.sin(math.pi*i/30*u)*34) for i in range(31)]
        dashed(d, pts, (255,240,200), 1, 5, 3, 3, t*14); x, y = pts[-1]; d.ellipse([x-5,y-5,x+5,y+5], fill=(255,255,255))
    def ov(o):
        T(o, lt, 'Elle vient', '*de Chine.*')
    return im, ov

@plan('poudre', 'Mais', -0.3)
def po3(t, lt, dur):
    G = vg((0,8), (340,90), (480,12)); glow(G, 135, 280, 140, 70)
    paves(G, 380, 18, 50)
    stage = min(2, int(lt/(dur/3)))
    s = (.7, 1.05, 1.5)[stage]; k = lt % (dur/3)
    canon(G, 120 if stage == 2 else 130, 380, s, k-.7 if k > .7 else -1, t, 1)
    figure(G, 42, 446, 118, 'ouvrier', face=1, seed=11)
    im = camera(tone(G, EMBER), 1.02, 135, 320, 2 if .7 < k < .85 else 0, t)
    def ov(o):
        T(o, lt, 'Toujours', '*perfectionnés.*')
        banniere(o, ('CANON', 'PLUS GROS', 'PLUS LOIN')[stage], k+.01, 1560, size=76)
    return im, ov

@plan('poudre', 'Pour', -0.2)
def po5(t, lt, dur):
    G = vg((0,8), (300,44), (480,8)); glow(G, 190, 230, 110, 120)
    d = ImageDraw.Draw(G)
    for y0 in (150, 214, 278):
        d.rectangle([14, y0+46, 256, y0+52], fill=70); x = 18; r = random.Random(y0)
        while x < 250:
            w = r.randrange(6,13); h = r.randrange(28,45); d.rectangle([x, y0+46-h, x+w-2, y0+46], fill=r.randrange(22,110)); x += w
    figure(G, 92, 440, 170, 'docteur', face=1, light=235, seed=12)
    d = ImageDraw.Draw(G); d.rectangle([150, 372, 256, 384], fill=90); d.rectangle([160, 384, 168, 450], fill=40); d.rectangle([236, 384, 244, 450], fill=40)
    d.polygon([(166,370), (200,356), (236,370), (200,378)], fill=235); d.line([200,356,200,378], fill=60)
    im = camera(tone(G, SEPIA), 1.0+.08*ease(lt/dur), 135, 310)
    def ov(o):
        T(o, lt, "L'historien", '*Philip Hoffman*', size=76)
        banniere(o, 'LA GUERRE PERMANENTE', since(t,'poudre','tout',-.7), 1560, size=62, label='SA THÈSE')
    return im, ov

# =============== L'AMÉRIQUE ===============
@plan('ameriques')
def am1(t, lt, dur):
    G = vg((0,30), (240,160), (300,90), (480,10)); glow(G, 60, 240, 110, 100)
    mer(G, t, 258, 40, 140)
    for x, y, s in ((66,274,.4), (108,268,.3), (32,268,.25)): caravelle(G, x+lt*3, y, s, t)
    d = ImageDraw.Draw(G); d.polygon([(0,360), (80,330), (170,342), (270,300), (270,480), (0,480)], fill=14)
    for x, h in ((196,96), (236,128), (262,90)):
        d.line([x, 330, x+6, 330-h], fill=14, width=5)
        for an in (-2.8,-2.2,-1.6,-1.0,-.35): d.line([x+6, 330-h, x+6+math.cos(an)*30, 330-h+math.sin(an)*18+10+math.sin(t*2+x)*2], fill=14, width=4)
    for x, k, sd in ((60,'monsieur',20), (96,'ouvrier',21), (128,'bourgeois',22)):
        figure(G, x+lt*5, 424, 86, k, phase=t*4+sd, face=1, seed=sd)
    im = camera(tone(G, DUSK), 1.0+.08*ease(lt/dur), 135, 320)
    def ov(o):
        T(o, lt, "Puis c'est", "*l'Amérique.*")
        banniere(o, 'ÇA DEVIENT TERRIBLE', since(t,'ameriques','là',-.8), 1560, size=68)
    return im, ov

@plan('ameriques', 'Une', -0.2)
def am2(t, lt, dur):
    G = vg((0,6), (300,40), (480,6)); glow(G, 135, 270, 150, 80); motes(G, t, 50, 110)
    im = tone(G, TOXIC); d = ImageDraw.Draw(im)
    r = random.Random(14)
    for i in range(int(70*clamp(lt/dur*1.4))+3):
        x = r.uniform(30, 240); y = r.uniform(150, 420); rr = r.uniform(3, 11)*(1+.12*math.sin(t*3+i))
        x += math.sin(t*.8+i)*5; y += math.cos(t*.6+i*2)*5
        d.ellipse([x-rr,y-rr,x+rr,y+rr], fill=(70,120,40), outline=(190,226,90))
        d.ellipse([x-rr*.35,y-rr*.35,x+rr*.35,y+rr*.35], fill=(200,240,120))
        for k in range(6):
            an = k*math.pi/3+t; d.point((x+math.cos(an)*(rr+3), y+math.sin(an)*(rr+3)), fill=(190,226,90))
    def ov(o):
        T(o, lt, 'Une maladie', '*voyage avec eux.*', size=74)
        banniere(o, 'LA VARIOLE', since(t,'ameriques','voyage',-.3), 1560, (70,120,30), 96)
    return im, ov

def pyramide(G, x, base, w, lum=16, edge=170):
    for i in range(6):
        ww = w*(1-i*.14); y = base-i*w*.11
        rim(G, lambda d: d.rectangle([x-ww, y-w*.11, x+ww, y], fill=255), lum, edge)
    d = ImageDraw.Draw(G); d.rectangle([x-w*.18, base-6*w*.11-w*.16, x+w*.18, base-6*w*.11], fill=lum+8, outline=edge)
    d.polygon([(x-w*.1, base), (x+w*.1, base), (x+w*.05, base-6*w*.11), (x-w*.05, base-6*w*.11)], fill=lum+30)
@plan('ameriques', 'Elle', -0.2)
def am3(t, lt, dur):
    u = clamp(lt/dur)
    G = vg((0,10), (330,int(150-80*u)), (480,10)); glow(G, 210, 240, 90, 90)
    pyramide(G, 135, 366, 96); pyramide(G, 34, 360, 40, 12, 90); pyramide(G, 236, 360, 40, 12, 90)
    mer(G, t*.4, 368, 22, 70)
    smoke(G, t, 200, 380, 60, .6)
    im = camera(tone(G, TOXIC), 1.0+.12*ease(u), 135, 310)
    def ov(o):
        T(o, lt, 'La capitale', '*aztèque.*')
        banniere(o, 'TENOCHTITLAN, 1520', lt-.4, 1560, (60,100,30), 64)
    return im, ov

@plan('ameriques', 'conquérants', -0.6)
def am4(t, lt, dur):
    G = vg((0,30), (250,150), (480,20)); glow(G, 135, 260, 130, 90)
    pyramide(G, 214, 300, 44, 40, 130)
    d = ImageDraw.Draw(G); d.polygon([(0,306), (270,296), (270,480), (0,480)], fill=34)
    n = int(12*clamp(since(t,'ameriques','milliers')/1.6))
    r = random.Random(3)
    for i in sorted(range(n), key=lambda i: i//4):
        row = i//4; x = 34+(i % 4)*62+row*14
        figure(G, x+lt*3, 340+row*46, 60+row*16, 'ouvrier', phase=t*4+i, face=1, seed=30+i, light=150)
    figure(G, 232, 438, 108, 'bourgeois', phase=t*3.4, face=1, light=240, seed=2)
    im = camera(tone(G, EMBER), 1.0+.07*ease(lt/dur), 135, 330)
    def ov(o):
        T(o, lt, 'Ils ne sont', '*pas seuls.*')
        banniere(o, 'DES MILLIERS D\'ALLIÉS', since(t,'ameriques','milliers'), 1560, size=66, label="ENNEMIS DES AZTÈQUES")
    return im, ov

# =============== LA TRAITE ===============
@plan('traite')
def tr1(t, lt, dur):
    G = vg((0,4), (250,44), (290,26), (480,4)); glow(G, 200, 210, 70, 80)
    mer(G, t*.6, 290, 14, 60)
    caravelle(G, 90+lt*7, 372, 1.6, t*.7, 6, 110)
    im = camera(tone(G, COLD), 1.0+.1*ease(lt/dur), 135, 330)
    def ov(o):
        T(o, lt, 'Il leur faut', '*des bras.*')
    return im, ov

@plan('traite', 'Environ', -0.3)
def tr2(t, lt, dur):
    u = clamp(since(t,'traite','Environ')/2.6)
    cam = Cam(-22, 6, 1.75, cy=270)
    im = carte(cam, {c: (120,90,60) for c in AFRIQUE})
    d = ImageDraw.Draw(im)
    for i, (a, b) in enumerate((((8,4), (-38,-9)), ((0,5), (-72,18)), ((-15,12), (-61,12)), ((12,-8), (-43,-22)))):
        pa = cam(*a); pb = cam(*b)
        pts = [(pa[0]+(pb[0]-pa[0])*k/30, pa[1]+(pb[1]-pa[1])*k/30-math.sin(math.pi*k/30)*(14+i*5)) for k in range(31)]
        dashed(d, pts, (255,120,90), clamp(u*1.6-i*.12), 4, 3, 2, t*16)
    def ov(o):
        T(o, lt, 'Embarqués', '*de force.*')
        k = clamp(since(t,'traite','Environ')/1.6)
        banniere(o, f'{12.5*ease(k):.1f}'.replace('.', ',')+' MILLIONS', since(t,'traite','Environ'), 1550, (120,30,24), 92, 'ENVIRON')
    return im, ov

# =============== LE CHARBON ===============
@plan('charbon')
def ch1(t, lt, dur):
    G = vg((0,12), (300,120), (480,10)); glow(G, 135, 250, 160, 70)
    mer(G, t, 330, 30, 100); caravelle(G, 60+lt*6, 348, .6, t); jonque(G, 200-lt*5, 350, .7, t)
    im = camera(tone(G, DUSK), 1.0+.08*ease(lt/dur), 135, 320)
    def ov(o):
        T(o, lt, 'Vers', size=72)
        nombre(o, '1800', lt-.2, 420, 200, (255,214,150))
        banniere(o, "RIEN N'EST JOUÉ", since(t,'charbon','jeu',-.6), 1560, (40,110,130), 76)
    return im, ov

@plan('charbon', 'Alors', -0.2)
def ch2(t, lt, dur):
    G = vg((0,30), (320,130), (480,10))
    usine(G, t, 396)
    d = ImageDraw.Draw(G); d.rectangle([0, 396, W, H], fill=12)
    for i, x in enumerate(range(30, 280, 62)): figure(G, (x+t*9) % 300-10, 446, 54, 'ouvrier', phase=t*4+i, face=1, seed=40+i)
    im = camera(tone(G, EMBER), 1.14-.14*ease(clamp(lt/2.4)), 135, 300)
    def ov(o):
        T(o, lt, 'Le charbon,', '*les usines,*')
    return im, ov

@plan('charbon', 'bateaux', -0.3)
def ch3(t, lt, dur):
    G = vg((0,20), (260,150), (300,80), (480,20)); glow(G, 60, 230, 90, 100)
    mer(G, t*2, 300, 34, 150)
    vapeur(G, 120+lt*16, 368, 1.5, t)
    im = camera(tone(G, SEPIA), 1.04, 135, 320)
    def ov(o):
        T(o, lt, 'les bateaux', '*à vapeur,*')
    return im, ov

@plan('charbon', 'mitrailleuses', -0.3)
def ch4(t, lt, dur):
    G = vg((0,8), (330,110), (480,10)); glow(G, 160, 300, 110, 70)
    d = ImageDraw.Draw(G); d.polygon([(0,372), (90,360), (200,378), (270,366), (270,480), (0,480)], fill=16)
    mitrailleuse(G, 118, 366, 1.7, t, .3 < lt < 4)
    figure(G, 40, 430, 120, 'ouvrier', face=1, seed=13, arms=[None, (88, 330)])
    smoke(G, t, 250, 420, 50)
    im = camera(tone(G, COLD), 1.0+.1*ease(lt/dur), 150, 320, 1 if .3 < lt < 4 else 0, t)
    def ov(o):
        T(o, lt, 'les', '*mitrailleuses.*', size=92)
    return im, ov

@plan('charbon', 'richesses', -0.7)
def ch5(t, lt, dur):
    G = vg((0,8), (300,44), (480,8)); glow(G, 135, 250, 160, 80)
    usine(G, t, 300, 2, 14)
    cam_x = 135
    d = ImageDraw.Draw(G)
    for i in range(34):
        u = (t*.45+i/34) % 1; side = -1 if i % 2 else 1
        x = cam_x+side*(150*(1-u)); y = 450-(150*u)-math.sin(math.pi*u)*30+((i*37) % 17)
        d.rectangle([x-6, y-5, x+6, y+5], fill=(150, 210, 250)[i % 3], outline=10); d.line([x-6, y, x+6, y], fill=60)
    im = tone(G, SEPIA)
    def ov(o):
        T(o, lt, 'Les colonies', '*nourrissent*', size=80)
        banniere(o, 'LA MACHINE', since(t,'charbon','nourrissent',-.3), 1560, (170,100,20), 92)
    return im, ov

# =============== L'AFRIQUE ===============
ORDRE_AF = [c for c in AFRIQUE if c not in ('Ethiopia', 'Liberia', 'Algeria', 'South Africa', 'Senegal')]
random.Random(7).shuffle(ORDRE_AF)
def afrique(n, camz):
    f = {c: (78,104,76) for c in AFRIQUE}
    for c in ['Algeria', 'South Africa', 'Senegal']+ORDRE_AF[:n]: f[c] = (232,70,52)
    return carte(Cam(18, 3, camz, cy=265), f)
@plan('afrique')
def af1(t, lt, dur):
    im = afrique(0, 2.9+.25*clamp(lt/dur))
    def ov(o):
        T(o, lt, 'Regarde', "*l'Afrique.*", size=96)
        banniere(o, '1870 : 1 DIXIÈME', since(t,'afrique','1870'), 1560, (170,60,40), 76)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('afrique', 'dixième', 0.5)
def af2(t, lt, dur):
    k = ease(clamp((lt-.1)/max(.5, min(1.6, dur-2.0))))
    im = afrique(int(len(ORDRE_AF)*k), 3.15)
    def ov(o):
        nombre(o, str(int(1870+44*k)), lt, 330, 200, (255,190,150))
        banniere(o, 'PRESQUE 9 DIXIÈMES', since(t,'afrique','neuf',-.6), 1560, size=72)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('afrique', 'temps', -0.4)
def af3(t, lt, dur):
    u = clamp(lt/dur)
    G = vg((0,10), (330,int(140-70*u)), (480,10)); glow(G, 135, 330-60*u, 90, 150)
    d = ImageDraw.Draw(G); d.rectangle([0, 370, W, H], fill=14)
    for x, k, h, sd in ((46,'enfant',110,50), (135,'monsieur',130,51), (224,'vieux',122,52)):
        figure(G, x, 436, h, k, face=1, seed=sd, light=230)
    im = tone(G, DUSK)
    def ov(o):
        T(o, lt, "Le temps", "*d'une vie.*", size=96)
    return im, ov

# =============== LE RETOURNEMENT ===============
def globe_plan(t, tint=None, R=96):
    im = Image.new('RGB', (W, H), (8,6,18)); d = ImageDraw.Draw(im); stars(d, t, 470)
    globe(im, -20+t*9, 22, 135, 285, R); return im
@plan('retournement')
def x1(t, lt, dur):
    im = globe_plan(t, R=80+22*ease(clamp(lt/dur)))
    def ov(o):
        T(o, lt, 'Régner', '*pour toujours ?*')
        o.punch([('NON.', 240, True)], atemps(since(t,'retournement','Eh',-.8)), y=1380)
    return im, ov

@plan('retournement', 'Cette', -0.2)
def x2(t, lt, dur):
    G = vg((0,6), (300,70), (480,8)); glow(G, 135, 300, 150, 60)
    paves(G, 372, 14, 40)
    k = lt % 1.4
    turn = since(t,'retournement','retournent') > 0
    canon(G, 52, 372, .95, k-.2 if turn and k > .2 else -1, t, 1 if turn else -1); canon(G, 218, 372, .95, k-.8 if turn and k > .8 else -1, t, -1 if turn else 1)
    mitrailleuse(G, 118, 438, .9, t, turn)
    smoke(G, t, 180, 430, 60)
    im = camera(tone(G, EMBER), 1.03, 135, 320, 2 if turn and (.2 < k < .34 or .8 < k < .94) else 0, t)
    def ov(o):
        nombre(o, '1914', lt, 330, 200, (255,200,170))
        banniere(o, 'CONTRE EUX-MÊMES', since(t,'retournement','retournent',-.7), 1560, size=72)
    return im, ov

@plan('retournement', 'Deux', -0.2)
def x3(t, lt, dur):
    u = clamp(lt/dur)
    G = vg((0,8), (300,60), (480,6)); glow(G, 135, 320, 130, 50)
    d = ImageDraw.Draw(G); r = random.Random(17)
    x = -10
    while x < W:
        w = r.randrange(22,40); h = r.randrange(50,150)
        d.polygon([(x,380), (x,380-h), (x+w*.3,380-h+r.randrange(8,30)), (x+w*.55,380-h*.7), (x+w,380-h*r.uniform(.4,.9)), (x+w,380)], fill=16)
        x += w
    d.rectangle([0,380,W,H], fill=10)
    for i in range(60):
        xx_ = r.uniform(0,W); d.polygon([(xx_,400+r.uniform(0,60)), (xx_+r.uniform(4,14),404+r.uniform(0,60)), (xx_+r.uniform(-4,6),412+r.uniform(0,60))], fill=r.randrange(24,60))
    smoke(G, t, 150, 400, 70, .5); motes(G, t, 60, 160, v=10)
    im = camera(tone(G, COLD), 1.0+.1*ease(u), 135, 330)
    def ov(o):
        T(o, lt, 'Deux guerres', '*mondiales.*')
    return im, ov

@plan('retournement', 'empires', -0.6)
def x4(t, lt, dur):
    k = ease(clamp(lt/(dur*.8)))
    n = int(len(PRIS)*(1-k))
    im = carte(Cam(12, 14, .9, cy=250), europe_rouge({c: (232,70,52) for c in PRIS[:n]}))
    def ov(o):
        T(o, lt, 'Les empires', "*s'effondrent.*")
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

# =============== LA FIN ===============
@plan('fin')
def f1(t, lt, dur):
    G = vg((0,8), (300,50), (480,8)); glow(G, 135, 260, 130, 90)
    d = ImageDraw.Draw(G); d.rectangle([0, 384, W, H], fill=18)
    for x, k, sd, fc in ((58,'docteur',60,1), (212,'bourgeois',61,-1)): figure(G, x, 440, 140, k, face=fc, seed=sd, light=215, arms=[None, (x+fc*38, 320)])
    d = ImageDraw.Draw(G); d.rectangle([100, 334, 170, 346], fill=110); d.rectangle([128, 346, 142, 440], fill=40); d.ellipse([118, 296, 152, 330], outline=200, width=2); d.line([135,330,135,336], fill=200, width=3)
    d.arc([124, 296, 146, 330], 90, 270, fill=150)
    im = camera(tone(G, SEPIA), 1.0+.08*ease(lt/dur), 135, 320)
    def ov(o):
        T(o, lt, 'Les historiens', '*en débattent.*', size=76)
    return im, ov

@plan('fin', 'Mais', -0.2)
def f2(t, lt, dur):
    G = vg((0,6), (300,36), (480,6)); glow(G, 135, 200, 90, 90)
    d = ImageDraw.Draw(G)
    fork = [((135,480), (135,360)), ((135,360), (40,190)), ((135,360), (230,190)), ((135,360), (135,170))]
    for i, (a, b) in enumerate(fork):
        d.line([a, b], fill=60, width=14)
        u = clamp((lt-.3-i*.25)/1.0)
        if u > 0: d.line([a, (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)], fill=210, width=4)
    figure(G, 135, 448, 100, 'bourgeois', face=1, seed=62, light=240)
    motes(G, t, 60, 170)
    im = camera(tone(G, TEAL), 1.0+.1*ease(lt/dur), 135, 310)
    def ov(o):
        T(o, lt, "Rien n'était", "*écrit d'avance.*")
    return im, ov

@plan('fin', 'Nous', -0.2)
def f3(t, lt, dur):
    im = globe_plan(t+40, R=100+14*ease(clamp(lt/dur)))
    def ov(o):
        T(o, lt, 'Nous vivons', '*dans ce monde-là.*', size=74)
    return im, ov

@plan('fin', 'Et', -0.3)
def f4(t, lt, dur):
    G = vg((0,8), (250,60), (330,170), (480,10)); glow(G, 135, 310, 110, 120, 1.6, .8)
    d = ImageDraw.Draw(G); d.polygon([(0,388), (70,366), (135,340), (200,368), (270,390), (270,480), (0,480)], fill=12)
    figure(G, 135, 344, 76, 'enfant' if False else 'bourgeois', face=1, light=245, seed=63)
    for i in range(60):
        r = random.Random(i); d = ImageDraw.Draw(G)
        if math.sin(t*3+i) > -.3: d.point((r.randrange(W), r.randrange(20,220)), fill=250)
    birds(G, t, 230, 5)
    im = camera(tone(G, DUSK), 1.0+.14*ease(lt/dur), 135, 310)
    def ov(o):
        T(o, lt, 'Et toi…', size=96)
        banniere(o, 'QUI ÉCRIRA LA SUITE ?', since(t,'fin','qui'), 1560, size=68)
    return im, ov

@cover
def miniature(img):
    img.paste(carte(Cam(16, 36, 4.3, cy=280), europe_rouge()))
    def ov(o):
        o.punch([("L'EUROPE", 190, True), ('ET LE MONDE', 130, False)], 9, y=260)
        cap(o, 'COMMENT ?', 9, 1590, size=92)
    return ov

SFX += [('h1', .1, 'Cinematic drum hit, massive', .5), ('h4', .05, 'Cinematic slam, big', .4),
        ('c3', max(0, A('chine','27')-A('chine','amiral')+.4), 'Count-up, medium', .5), ('r_1', max(0, A('retour','tout')-A('retour')), 'Sub drop, long', .6),
        ('e2', .2, 'Cinematic drum hit, massive', .4), ('po1', .2, 'Sub drop, long', .4), ('tr1', .1, 'Sub drop, long', .6),
        ('af2', .2, 'Count-up, medium', .5), ('x2', .1, 'Cinematic slam, big', .5), ('f2', .2, 'Pencil drawing', .5)]
def ajuste(mini=2.7):
    """Aucun plan plus court que mini : on emprunte du temps au voisin qui en a, quel que soit le rythme de la voix."""
    SHOTS.sort(key=lambda s: s[0]); st = [s[0] for s in SHOTS]+[END]; n = len(SHOTS)
    for _ in range(12):
        for i in range(n):
            manque = mini-(st[i+1]-st[i])
            if manque <= 0: continue
            if i > 0:
                g = min(manque, max(0, st[i]-st[i-1]-mini)); st[i] -= g; manque -= g
            if i+1 < n and manque > 0:
                g = min(manque, max(0, st[i+2]-st[i+1]-mini)); st[i+1] += g; manque -= g
            if manque > 0 and i > 1:       # voisin déjà au minimum : on prend deux plans plus tôt
                g = min(manque, max(0, st[i-1]-st[i-2]-mini)); st[i-1] -= g; st[i] -= g
    SHOTS[:] = [(st[i], nom, fn) for i, (_, nom, fn) in enumerate(SHOTS)]
ajuste()
if __name__ == '__main__': main()
