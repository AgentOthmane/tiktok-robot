"""Londres 1854 : la fontaine qui tuait (essai couleur du 30/12). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
from fx import *

lerp = lambda a, b, u: a+(b-a)*u
def since(t, p, w=None, off=0): return t-A(p, w, off)
def titles(o, t, *seq):
    cur = [s for s in seq if t >= s[0]] or [seq[0]]
    s = cur[-1]; title(o, max(0, t-s[0])+.01, *s[1:], size=72)

SKIN = (236,190,150); SICK = (96,150,235); BRICK = (150,66,52); BRICK2 = (104,44,48); SLATE = (52,46,72)
LAMP = (255,206,110); WOOD = (130,84,46); WOOD2 = (88,56,34); GREEN = (120,190,90); WATER = (80,190,210)
RED = (232,62,62); CREAM = (240,222,180); GOLD = (232,180,60); IRON = (60,88,80); IRON2 = (96,132,118); DARK = (16,12,26)

# ---------- éléments ----------
def house(d, x, y, w, h, col, seed, lit=1.0, t=0, roof=SLATE):
    """y = sol. lit : part des fenêtres allumées."""
    r = random.Random(seed)
    d.rectangle([x, y-h, x+w, y], fill=col, outline=DARK)
    d.polygon([(x-2, y-h), (x+w/2, y-h-14), (x+w+2, y-h)], fill=roof, outline=DARK)
    d.rectangle([x+w*.68, y-h-20, x+w*.68+6, y-h-6], fill=BRICK2, outline=DARK)
    for j in range(int((h-22)//18)):
        for i in range(int((w-6)//13)):
            wx = x+5+i*13; wy = y-h+7+j*18; on = r.random() < lit
            d.rectangle([wx, wy, wx+7, wy+10], fill=LAMP if on else (34,30,52), outline=DARK)
            d.line([wx+3, wy, wx+3, wy+10], fill=DARK); d.line([wx, wy+4, wx+7, wy+4], fill=DARK)
    d.rectangle([x+w/2-5, y-16, x+w/2+5, y], fill=WOOD2, outline=DARK)

def folk(d, x, y, s=1.0, coat=(60,70,130), skin=SKIN, t=0, walk=False, hat=True, dress=False, sad=False):
    """Personnage du XIXe siècle ; y = sol."""
    st = math.sin(t*7+x*.3) if walk else 0; bob = abs(st)*1.2*s if walk else math.sin(t*2+x)*.5
    P = lambda dx, dy: (x+dx*s, y+dy*s-bob)
    for sd in (-1, 1):
        d.line([P(sd*3, -14), (x+(sd*3+sd*st*5)*s, y)], fill=DARK, width=max(2, int(3*s)))
    if dress: d.polygon([P(-5,-28), P(5,-28), P(11,-5), P(-11,-5)], fill=coat, outline=DARK)
    else: d.polygon([P(-7,-28), P(7,-28), P(8,-11), P(-8,-11)], fill=coat, outline=DARK)
    for sd in (-1, 1): d.line([P(sd*6, -26), P(sd*(10+st*2*sd), -16)], fill=coat, width=max(2, int(3*s)))
    d.ellipse([*P(-6,-41), *P(6,-29)], fill=skin, outline=DARK)
    d.point(P(-2,-36), fill=DARK); d.point(P(3,-36), fill=DARK)
    if sad: d.line([*P(-2,-31), *P(3,-32)], fill=DARK)
    if hat:
        d.rectangle([*P(-8,-42), *P(8,-40)], fill=DARK)
        d.rectangle([*P(-5,-50 if not dress else -46), *P(5,-41)], fill=DARK if not dress else coat, outline=DARK)

def pump(d, x, y, s=1.0, t=0, handle=1.0, flow=True):
    """Pompe à eau en fonte ; y = sol. handle < 1 : la poignée se détache et tombe."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    d.rectangle([*P(-22,-6), *P(22,0)], fill=(90,84,104), outline=DARK)
    d.rectangle([*P(-11,-72), *P(11,-6)], fill=IRON, outline=DARK)
    d.rectangle([*P(-6,-70), *P(-2,-8)], fill=IRON2)
    for yy in (-72,-54,-16): d.rectangle([*P(-14,yy), *P(14,yy+6)], fill=IRON2, outline=DARK)
    d.ellipse([*P(-12,-86), *P(12,-68)], fill=IRON, outline=DARK); d.ellipse([*P(-4,-94), *P(4,-84)], fill=GOLD, outline=DARK)
    d.polygon([P(-11,-48), P(-30,-46), P(-30,-38), P(-24,-38), P(-24,-42), P(-11,-42)], fill=IRON2, outline=DARK)
    if handle >= 1: hx, hy, an = 11, -62, -.55+.18*math.sin(t*4)*flow
    else:
        u = 1-handle; hx, hy, an = 11+30*u, -62+56*u*u, -.55+2.4*u
    ex, ey = hx+34*math.cos(an), hy+34*math.sin(an)
    d.line([P(hx,hy), P(ex,ey)], fill=DARK, width=int(8*s)); d.line([P(hx,hy), P(ex,ey)], fill=GOLD, width=int(4*s))
    d.ellipse([*P(ex-4,ey-4), *P(ex+4,ey+4)], fill=GOLD, outline=DARK)
    if flow:
        for k in range(12):
            u = (t*1.8+k/12) % 1
            d.rectangle([*P(-28-u*5,-37+u*u*34), *P(-26-u*5,-33+u*u*34)], fill=WATER if k % 3 else WHITE)

def glass(d, x, y, s=1.0, t=0, level=.8, col=WATER):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    top = -40*level
    d.polygon([P(-11,top), P(11,top), P(9,0), P(-9,0)], fill=col)
    d.line([*P(-11,top+math.sin(t*3)), *P(11,top-math.sin(t*3))], fill=WHITE)
    d.line([P(-14,-44), P(-10,2), P(10,2), P(14,-44)], fill=WHITE, width=2)
    d.line([*P(-9,-36), *P(-7,-8)], fill=WHITE)

def sky(img, top, mid, low, y1=300):
    vgrad(img, [(0, top), (.6, mid), (1, low)], 0, y1)

def ground(d, y, col=(58,48,64), line=(92,78,96)):
    d.rectangle([0, y, W, H], fill=col); d.line([0, y, W, y], fill=line)
    r = random.Random(4)
    for i in range(260):
        xx = r.randrange(W); yy = r.randrange(y+3, H); d.line([xx, yy, xx+3+(yy-y)//14, yy], fill=line)

def street(img, t, lit=.7, night=True, gy=300):
    if night: sky(img, (28,10,56), (112,40,92), (236,120,76), gy)
    else: sky(img, (60,120,190), (150,180,200), (240,200,130), gy)
    d = ImageDraw.Draw(img)
    if night: stars(d, t, 110); moon(d, 176, 82, 15, (255,232,190))
    for i, (x, w, h, c) in enumerate(((-12,58,132,BRICK2), (44,46,100,(86,66,104)), (128,44,112,(120,70,60)), (170,56,144,BRICK))):
        house(d, x, gy-22, w, h, c, 30+i, lit, t)
    ground(d, gy-22)
    return d

def lamp(d, x, y, t):
    d.line([x, y, x, y-70], fill=DARK, width=3)
    r = 9+math.sin(t*5+x)
    d.ellipse([x-r, y-78-r, x+r, y-78+r], outline=(255,190,90))
    d.rectangle([x-4, y-84, x+4, y-72], fill=LAMP, outline=DARK)

# ---------- 1. accroche ----------
@shot(0)
def hook(img, t, lt, dur):
    k = since(t,'hook','bleus'); m = since(t,'hook','boivent'); d = street(img, t, .65)
    lamp(d, 24, 318, t); lamp(d, 196, 318, t)
    pump(d, 148, 322, 1.25, t)
    u = ease(since(t,'hook','deviennent')/2.2)
    drink = ease(m/.8)
    folk(d, 74, 330, 2.1, (70,120,110), mix(SKIN, SICK, u), t, sad=u > .5)
    gx = lerp(104, 88, drink); gyy = lerp(300, 262, drink)
    glass(d, gx, gyy, .62, t, .8)
    if k > 0:
        for i in range(9):
            q = (t*.35+i/9) % 1; x = 40+i*8+math.sin(t+i)*4
            d.line([x, 250-q*90, x, 254-q*90], fill=(120,170,240))
    def ov(o):
        if k < 0: o.punch([('LONDRES', 120, False), ('1854', 180, True)], t+.3, y=150)
        elif m < 0: o.punch([('DES GENS', 96, False), ('DEVIENNENT BLEUS', 100, True)], k+.05, y=180)
        else:
            o.punch([('ET ILS EN', 100, False), ('REDEMANDENT', 130, True)], m+.05, y=180)
            if since(t,'hook','délicieux') > 0: o.card(None, 'ILS TROUVENT ÇA DÉLICIEUX', 540, 1590, since(t,'hook','délicieux'), fill=(150,40,80), size=50)
    return ov

# ---------- 2. Soho ----------
@shot(A('soho'))
def soho(img, t, lt, dur):
    b = since(t,'soho','bombe'); e = since(t,'soho','égouts')
    d = street(img, t, .8, night=False)
    for i, (x0, sp, c, dr) in enumerate(((10,16,(150,60,70),True), (70,-12,(50,80,120),False), (120,20,(90,110,70),False), (180,-18,(160,110,50),True), (40,-24,(70,60,100),False))):
        folk(d, (x0+sp*lt) % 250-16, 318+(i % 3)*9, 1.0, c, SKIN, t, True, dress=dr)
    # charrette
    cx = 250-((lt*22) % 320); d.rectangle([cx-22, 328, cx+22, 342], fill=WOOD, outline=DARK)
    for wx in (cx-14, cx+14):
        d.ellipse([wx-9, 338, wx+9, 356], outline=DARK, width=3); a = lt*5; d.line([wx-8*math.cos(a), 347-8*math.sin(a), wx+8*math.cos(a), 347+8*math.sin(a)], fill=DARK)
    if e > 0:
        lv = ease(e/2)
        d.ellipse([108-70*lv, 362-9*lv, 108+70*lv, 362+9*lv], fill=(96,120,50))
        for i in range(10):
            q = (t*.8+i/10) % 1; x = 50+i*13; d.ellipse([x-2, 362-q*22*lv-2, x+2, 362-q*22*lv+2], outline=GREEN)
    if b > 0:
        cyc = (t*1.4) % 1
        for k in range(3):
            r = ((cyc+k/3) % 1)*78; d.ellipse([108-r, 370-r*.25, 108+r, 370+r*.25], outline=RED)
    def ov(o):
        titles(o, t, (A('soho'), 'LONDRES, *1854*'), (A('soho','dans'), 'LE QUARTIER DE *SOHO*'), (A('soho','personne'), 'PERSONNE NE *SAIT*'))
        if since(t,'soho','entassées') > 0 and b < 0:
            o.card('FAMILLES', 'ENTASSÉES', 540, 520, since(t,'soho','entassées'), fill=(96,50,110))
        if b > 0: o.card(None, 'UNE BOMBE SOUS LEURS PIEDS', 540, 520, b, fill=(190,40,50), size=52)
    return ov

# ---------- 3. les chiffres ----------
DAYS = [(31,56), (1,143), (2,116)]
@shot(A('chiffres'))
def chiffres(img, t, lt, dur):
    vgrad(img, [(0, (50,12,44)), (.6, (26,14,48)), (1, (10,8,24))], 0, H); d = ImageDraw.Draw(img)
    for y in range(120, 300, 30): d.line([16, y, 204, y], fill=(78,40,76))
    d.line([16, 300, 204, 300], fill=CREAM, width=2)
    k1 = since(t,'chiffres','56'); k2 = since(t,'chiffres','143'); k3 = since(t,'chiffres','dix')
    ks = [k1, k2, k2-1.1]; vals = []
    for i, ((day, v), k) in enumerate(zip(DAYS, ks)):
        x = 30+i*56; u = ease(k/1.2); h = v*1.12*u; vals.append((x, h, int(v*u), k))
        if h > 8:
            col = (GOLD, RED, (232,120,60))[i]
            d.rectangle([x, 300-h, x+36, 299], fill=col, outline=DARK)
            d.rectangle([x+3, 300-h+3, x+9, 297], fill=mix(col, WHITE, .35))
    if k3 > 0:
        for i in range(int(min(1, k3/3)*14)):
            x = 14+i*14; folk(d, x+(k3-i*.2)*9 if i > 8 else x, 362, .62, (90,80,120), (200,180,190), t, i > 8, dress=i % 3 == 0)
    def ov(o):
        titles(o, t, (A('chiffres'), 'NOUVEAUX *MALADES*'), (A('chiffres','dix'), 'EN *DIX JOURS*'))
        for i, (x, h, n, k) in enumerate(vals):
            cx = (x+18)*K
            if k > 0:
                o.pix(str(n), cx, (300-h)*K-50, 9, WHITE, k)
                o.pix(('31 AOÛT', '1 SEPT', '2 SEPT')[i].replace('Û', 'U'), cx, 1545, 5, CREAM, k)
        if k3 > 0: o.card('FRAPPÉS À MORT', 'PLUS DE %d' % int(500*ease(k3/1.6)), 540, 470, k3, fill=(190,40,50), size=80)
    return ov

# ---------- 4. l'air ----------
@shot(A('miasme'))
def miasme(img, t, lt, dur):
    od = since(t,'miasme','odeurs'); f = since(t,'miasme','ferme'); v = since(t,'miasme','verres')
    d = street(img, t, max(.05, .9-.85*ease(f/2)) if f > 0 else .9, night=False)
    for x, c in ((40,(30,30,46)), (90,(54,40,30))):
        folk(d, x, 340, 1.7, c, SKIN, t)
    if v < 0: pump(d, 168, 342, .9, t)
    else:
        pump(d, 168, 342, .9, t); folk(d, 140, 346, 1.5, (130,60,80), SKIN, t, dress=True); glass(d, 122, 318, .55, t, min(1, .15+v*.35))
    # brume verte
    a = np.array(img).astype(float); yy, xx = np.mgrid[0:H, 0:W]
    amp = ease(since(t,'miasme','lair')/1.5) if since(t,'miasme','lair') > 0 else .15
    fog = np.sin(xx*.045+t*.9+np.sin(yy*.03))+np.sin(yy*.06-t*.6+xx*.02)
    band_ = np.clip(1-np.abs(yy-215)/90, 0, 1)
    q = (np.floor(np.clip(fog*.35+.45, 0, 1)*band_*amp*4+BAYER[yy % 4, xx % 4])/4)[..., None]*.75
    img.paste(Image.fromarray((a*(1-q)+np.array((150,196,80.))*q).clip(0,255).astype(np.uint8)))
    def ov(o):
        titles(o, t, (A('miasme'), 'LES SAVANTS SONT *SÛRS*'.replace('Û','U')), (A('miasme','maladie'), 'ÇA VIENT DE *L\'AIR*'), (A('miasme','verres')-.8, 'ET ON CONTINUE DE *BOIRE*'))
        if od > 0 and f < 0: o.card(None, 'MAUVAISES ODEURS', 540, 520, od, fill=(80,120,40))
        if f > 0 and v < -.8: o.card(None, 'FENÊTRES FERMÉES', 540, 520, f, fill=(96,50,110))
    return ov

# ---------- 5. John Snow ----------
@shot(A('snow'))
def snow(img, t, lt, dur):
    m = since(t,'snow','examine'); p = since(t,'snow','preuve'); e = 0
    vgrad(img, [(0, (46,26,40)), (1, (20,12,22))], 0, H); d = ImageDraw.Draw(img)
    for x in range(0, W, 18): d.line([x, 0, x, 296], fill=(58,32,46))
    d.rectangle([14, 92, 86, 178], fill=(30,40,90), outline=WOOD, width=3); d.line([50, 92, 50, 178], fill=WOOD, width=2); moon(d, 68, 114, 8)
    spotlight(img, 150, 8, 70, (230,170,80), .5, 110, 300); d = ImageDraw.Draw(img)
    folk(d, 60, 344, 3.0, (44,52,96), SKIN, t, hat=False)
    d.pieslice([41, 221, 79, 246], 180, 360, fill=(90,56,36))
    for ex in (52, 68): d.ellipse([ex-6, 230, ex+6, 241], outline=DARK)
    d.line([58, 235, 62, 235], fill=DARK)
    d.rectangle([0, 300, W, 316], fill=WOOD, outline=DARK); d.rectangle([0, 316, W, H], fill=WOOD2)
    d.line([186, 300, 186, 252], fill=GOLD, width=3); d.polygon([(170,252), (202,252), (194,234), (178,234)], fill=(70,150,110), outline=DARK)
    d.ellipse([180, 248, 192, 260], fill=LAMP)
    for i in range(3):
        d.rectangle([96+i*4, 292-i*7, 130+i*4, 298-i*7], fill=(CREAM, (150,60,60), (60,100,110))[i], outline=DARK)
    if p < 0: glass(d, 150, 300, 1.0, t, .85, (130,200,220))
    if m > 0 and p < 0:
        lx = 150+math.sin(m*1.3)*14; ly = 262+math.cos(m*1.7)*9
        d.ellipse([lx-30, ly-30, lx+30, ly+30], fill=(176,226,232), outline=GOLD, width=4)
        r = random.Random(3)
        for i in range(7):
            x = lx+r.uniform(-18,18)+math.sin(t*1.5+i)*3; y = ly+r.uniform(-18,18)+math.cos(t*1.2+i)*3
            d.ellipse([x-1, y-1, x+1, y+1], fill=(130,170,180))
        d.line([lx+21, ly+21, lx+38, ly+40], fill=WOOD, width=6)
    if p > 0:
        for i in range(int(min(1, p/1.6)*8)):
            x = 98+(i % 4)*29; y = 232+(i//4)*34
            d.rectangle([x, y, x+22, y+28], fill=CREAM, outline=DARK)
            for k in range(4): d.line([x+3, y+6+k*5, x+19, y+6+k*5], fill=(120,100,90))
            d.ellipse([x+14, y+18, x+19, y+23], fill=RED)
    def ov(o):
        titles(o, t, (A('snow'), 'JOHN *SNOW*'), (A('snow','soupçonne')-.6, 'IL SOUPÇONNE *L\'EAU*'), (A('snow','elle'), 'PRESQUE *PROPRE*...'), (A('snow','preuve')-.4, 'SA PREUVE : *LES MORTS*'))
        if since(t,'snow','médecin') > 0 and m < 0: o.card(None, 'MÉDECIN À LONDRES', 540, 400+80, since(t,'snow','médecin'), fill=(44,80,130))
    return ov

# ---------- 6. la carte ----------
PX, PY = 108, 236
rn = random.Random(12)
DOTS = []
for i in range(130):
    q = abs(rn.gauss(0, 34)); an = rn.random()*6.283
    DOTS.append((PX+math.cos(an)*q, PY+math.sin(an)*q*1.05))
DOTS = [(x, y) for x, y in DOTS if 14 < x < 202 and 118 < y < 350]
@shot(A('carte'))
def carte(img, t, lt, dur):
    a1 = since(t,'carte','frapper'); p = since(t,'carte','point'); f = since(t,'carte','forme'); bs = since(t,'carte','fontaine')
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill=(60,44,36))
    d.rectangle([6, 108, 209, 360], fill=CREAM, outline=DARK, width=2)
    for y0, y1 in ((120,146), (158,190), (202,222), (250,276), (288,316), (328,350)):
        for i, (x0, x1) in enumerate(((14,52), (64,96), (122,160), (172,201))):
            d.rectangle([x0, y0, x1, y1], fill=(214,186,140), outline=(150,116,84))
    d.line([8, PY, 207, PY], fill=(186,150,108), width=9)
    if a1 > 0 and p < 1.5:
        path = [(10,PY), (57,PY), (57,196), (116,196), (116,282), (168,282), (168,PY), (PX+14,PY)]
        u = (a1*.18) % 1; n = len(path)-1; i = min(n-1, int(u*n)); q = u*n-i
        x = lerp(path[i][0], path[i+1][0], q); y = lerp(path[i][1], path[i+1][1], q)
        dashed(d, path[:i+1]+[(x, y)], (60,80,150), 1, 4, 3, 2)
        folk(d, x, y+4, .75, (44,52,96), SKIN, t, True)
    n = int(len(DOTS)*clamp(p/(dur-(A('carte','point')-A('carte'))-3.5))) if p > 0 else 0
    for i, (x, y) in enumerate(DOTS[:n]):
        d.ellipse([x-2, y-2, x+2, y+2], fill=RED, outline=(120,20,30))
    if f > 0:
        r = lerp(96, 44, ease(f/1.6))
        d.ellipse([PX-r, PY-r, PX+r, PY+r], outline=(60,80,150), width=2)
    if bs > 0:
        rr = 9+(t*22) % 14; d.ellipse([PX-rr, PY-rr, PX+rr, PY+rr], outline=(40,90,220), width=2)
    d.rectangle([PX-7, PY-9, PX+7, PY+7], fill=(40,90,220), outline=WHITE, width=2); d.line([PX+4, PY-9, PX+11, PY-15], fill=DARK, width=2)
    def ov(o):
        titles(o, t, (A('carte'), 'PORTE APRÈS *PORTE*'), (A('carte','point')-.3, 'UN MORT = UN *POINT*'), (A('carte','forme')-.3, 'UNE FORME *APPARAÎT*'), (A('carte','fontaine'), 'LA FONTAINE DE *BROAD STREET*'))
        if bs > 0: o.tag('LA FONTAINE', (PX*K, PY*K), (880, 500), bs, fill=(40,90,220), fg=WHITE)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1845-190, 4, CREAM, lt)
    return ov

# ---------- 7. l'hospice ----------
@shot(A('asile'))
def asile(img, t, lt, dur):
    five = since(t,'asile','cinq',0); n = since(t,'asile','hospice'); r = since(t,'asile','raison'); pu = since(t,'asile','puits')
    cinq2 = since(t,'asile','seulement')
    vgrad(img, [(0, (20,44,70)), (1, (12,22,40))], 0, H); d = ImageDraw.Draw(img)
    d.rectangle([20, 112, 196, 316], fill=(116,88,82), outline=DARK)
    d.polygon([(14,112), (108,88), (202,112)], fill=SLATE, outline=DARK)
    d.rectangle([28, 122, 188, 260], fill=(36,26,40))
    shown = int(530*clamp(n/2.6)) if n > 0 else 0; dead = {41, 133, 250, 377, 468}
    for i in range(shown):
        x = 31+(i % 27)*6; y = 124+(i//27)*6.8
        red = i in dead and cinq2 > -.6
        col = RED if red else (240,206,140)
        d.rectangle([x, y, x+2, y+1], fill=col); d.rectangle([x, y+2, x+2, y+4], fill=col)
        if red: d.ellipse([x-3, y-3, x+5, y+7], outline=RED)
    d.rectangle([96, 272, 120, 316], fill=WOOD2, outline=DARK)
    d.rectangle([0, 316, W, H], fill=(52,44,58))
    if pu > -1.2:
        folk(d, 160, 352, 1.3, (110,100,70), SKIN, t)
        d.ellipse([44, 330, 100, 346], fill=(110,100,110), outline=DARK); d.ellipse([52, 332, 92, 342], fill=WATER)
        d.line([50, 338, 50, 296], fill=WOOD, width=3); d.line([94, 338, 94, 296], fill=WOOD, width=3); d.line([46, 296, 98, 296], fill=WOOD, width=4)
        by = 320+math.sin(t*2)*8; d.line([72, 298, 72, by], fill=CREAM); d.rectangle([66, by, 78, by+9], fill=WOOD2, outline=DARK)
    def ov(o):
        titles(o, t, (A('asile'), 'QUELQUE CHOSE *CLOCHE*'), (A('asile','hospice'), 'UN HOSPICE, À *DEUX PAS*'), (A('asile','raison'), 'SON PROPRE *PUITS*'))
        if n > 0: o.card('PAUVRES ENFERMÉS', str(shown), 320, 1590, n, fill=(96,50,110), size=72) if r < 0 else None
        if cinq2 > -.6 and r < 0: o.card('MORTS', '5', 790, 1590, cinq2+.6, fill=(190,40,50), size=72)
    return ov

# ---------- 8. la brasserie ----------
def barrel(d, x, y, s=1.0):
    d.ellipse([x-14*s, y-36*s, x+14*s, y], fill=WOOD, outline=DARK)
    for yy in (-28, -9): d.line([x-13*s, y+yy*s, x+13*s, y+yy*s], fill=(96,96,104), width=3)
    d.line([x, y-35*s, x, y-1], fill=WOOD2)
@shot(A('brasserie'))
def brasserie(img, t, lt, dur):
    z = since(t,'brasserie','aucun'); bi = since(t,'brasserie','bière')
    vgrad(img, [(0, (70,36,20)), (1, (34,18,12))], 0, H); d = ImageDraw.Draw(img)
    for y in range(100, 296, 14):
        for x in range(-10+(y//14 % 2)*14, W, 28): d.rectangle([x, y, x+26, y+12], fill=(120,60,40))
    for x, y in ((28,196), (58,196), (43,162), (170,196), (192,196)): barrel(d, x, y)
    ground(d, 300, (60,42,32), (96,70,48))
    for i, (x, c) in enumerate(((50,(150,110,60)), (108,(90,120,90)), (166,(140,70,60)))):
        folk(d, x, 350, 2.0, c, SKIN, t, hat=i != 1)
        lift = max(0, math.sin(t*2.4+i*2))*26 if bi > 0 else 0
        mx, my = x+22, 318-lift
        d.rectangle([mx-7, my-16, mx+7, my], fill=GOLD, outline=DARK); d.rectangle([mx-8, my-20, mx+8, my-15], fill=WHITE); d.arc([mx+4, my-13, mx+14, my-3], 270, 90, fill=CREAM, width=2)
    def ov(o):
        titles(o, t, (A('brasserie'), 'LA *BRASSERIE* VOISINE'), (A('brasserie','boivent'), 'ILS BOIVENT DE LA *BIÈRE*'))
        if z > 0: o.card('OUVRIERS MORTS', '0', 540, 480, z, fill=(40,120,80), size=96)
    return ov

# ---------- 9. Hampstead ----------
def bottle(d, x, y):
    d.rectangle([x-7, y-20, x+7, y], fill=(60,150,110), outline=DARK); d.rectangle([x-3, y-30, x+3, y-20], fill=(60,150,110), outline=DARK)
    d.rectangle([x-5, y-14, x+5, y-6], fill=CREAM)
@shot(A('veuve'))
def veuve(img, t, lt, dur):
    loin = since(t,'veuve','loin'); me = since(t,'veuve','meurt'); go = since(t,'veuve','adorait'); li = since(t,'veuve','livrer')
    sky(img, (80,140,200), (150,200,210), (232,226,180), 210); d = ImageDraw.Draw(img)
    d.ellipse([-70, 150, 150, 300], fill=(92,150,90)); d.ellipse([90, 170, 320, 310], fill=(70,128,80))
    d.rectangle([0, 214, W, H], fill=(84,132,74))
    house(d, 140, 196, 52, 58, (170,100,80), 7, 1.0 if me < 0 else 0, t, (110,50,60))
    house(d, 8, 350, 44, 62, BRICK2, 9, .8, t); pump(d, 76, 352, .7, t)
    road = [(92,350), (150,330), (130,292), (70,276), (92,240), (166,206)]
    d.line(road, fill=(186,150,108), width=9, joint='curve')
    folk(d, 122, 200, 1.0, (120,70,130), SKIN if me < 0 else SICK, t, dress=True, sad=me > 0)
    if go > 0:
        u = clamp(go/max(1, (A('veuve','bouteilles')-A('veuve','adorait'))+.8)); n = len(road)-1; i = min(n-1, int(u*n)); q = u*n-i
        x = lerp(road[i][0], road[i+1][0], q); y = lerp(road[i][1], road[i+1][1], q)
        dashed(d, road[:i+1]+[(x, y)], RED, 1, 4, 3, 2)
        d.rectangle([x-15, y-10, x+15, y], fill=WOOD, outline=DARK)
        for wx in (x-10, x+10): d.ellipse([wx-5, y-3, wx+5, y+7], outline=DARK, width=2)
        bottle(d, x-6, y-10); bottle(d, x+8, y-10)
    def ov(o):
        titles(o, t, (A('veuve'), 'UNE FEMME À *HAMPSTEAD*'), (A('veuve','meurt'), 'ELLE MEURT *AUSSI*'), (A('veuve','adorait'), 'ELLE *ADORAIT* CETTE EAU'), (A('veuve','livrer')-.4, 'LIVRÉE EN *BOUTEILLES*'))
        if loin > 0 and go < 0: o.tag('LOIN DE SOHO', (166*K, 166*K), (640, 620), loin, fill=(40,90,60), fg=WHITE)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return ov

# ---------- 10. la poignée ----------
@shot(A('poignee'))
def poignee(img, t, lt, dur):
    meet = since(t,'poignee','présente'); doubt = since(t,'poignee','doutent'); off = since(t,'poignee','retirer'); no = since(t,'poignee','boire')
    if off < -1.2:
        vgrad(img, [(0, (50,30,30)), (1, (24,14,18))], 0, H); d = ImageDraw.Draw(img)
        spotlight(img, 108, 24, 100, (230,180,100), .45, 90, 320); d = ImageDraw.Draw(img)
        for i, x in enumerate((28, 76, 140, 188)):
            folk(d, x, 300, 2.0, ((70,40,50), (40,60,70), (60,60,40), (50,40,70))[i], SKIN, t, hat=False)
        d.rectangle([4, 262, 212, 278], fill=WOOD, outline=DARK); d.rectangle([12, 278, 204, 312], fill=WOOD2, outline=DARK)
        d.rectangle([80, 252, 136, 264], fill=CREAM, outline=DARK)
        for i in range(14): d.ellipse([88+(i*17) % 40, 254+(i*7) % 7, 90+(i*17) % 40, 256+(i*7) % 7], fill=RED)
        folk(d, 108, 368, 2.2, (44,52,96), SKIN, t, hat=True)
        def ov(o):
            titles(o, t, (A('poignee'), '*7 SEPTEMBRE*'), (A('poignee','doutent'), 'ILS *DOUTENT*...'))
            if doubt > 0:
                for i, x in enumerate((140, 940)): o.pix('?', x, 1010, 16, GOLD, doubt)
        return ov
    d = street(img, t, .5)
    pump(d, 100, 338, 1.9, t, handle=1-ease(off/.9) if off > 0 else 1, flow=off < .2)
    if off < .9:
        folk(d, 178, 344, 1.9, (40,60,70), SKIN, t)
    else:
        folk(d, 186, 344, 1.9, (40,60,70), SKIN, t); d.line([170, 296, 178, 262], fill=GOLD, width=5)
    if no > 0:
        d.line([66, 232, 140, 308], fill=RED, width=7); d.line([140, 232, 66, 308], fill=RED, width=7)
    def ov(o):
        titles(o, t, (A('poignee','retirer')-1.2, '*DÈS LE LENDEMAIN*'), (A('poignee','poignée'), 'PLUS DE *POIGNÉE*'))
        if no > 0: o.card(None, 'PERSONNE NE PEUT BOIRE', 540, 1590, no, fill=(190,40,50), size=50)
    return ov

# ---------- 11. la courbe ----------
CURVE = [1,1,8,56,143,116,54,46,36,20,28,12,11,5,5,1]     # nouveaux cas du 28 août au 12 septembre (tableau de Snow)
@shot(A('courbe'))
def courbe(img, t, lt, dur):
    fx_ = since(t,'courbe','faux'); ba = since(t,'courbe','baissait'); fu = since(t,'courbe','fui'); tot = since(t,'courbe','total')
    vgrad(img, [(0, (12,40,56)), (1, (8,16,30))], 0, H); d = ImageDraw.Draw(img)
    for y in range(130, 300, 30): d.line([14, y, 204, y], fill=(30,70,86))
    d.line([14, 300, 204, 300], fill=CREAM, width=2)
    pts = [(18+i*12, 300-v*1.12) for i, v in enumerate(CURVE)]
    u = clamp(lt/3.5)*(len(pts)-1)
    for i in range(len(pts)):
        if i <= u:
            x, y = pts[i]; col = (80,200,160) if i > 11 else RED if 3 <= i <= 5 else GOLD
            d.rectangle([x-4, y, x+4, 299], fill=col, outline=DARK)
    hx = pts[11][0]
    if since(t,'courbe','geste') > 0:
        dashed(d, [(hx, 108), (hx, 298)], WHITE, ease(since(t,'courbe','geste')/.8), 5, 4, 2)
    if ba > 0:
        q = ease(ba/1.4); x0, y0 = 74, 136; x1, y1 = lerp(74, hx-4, q), lerp(136, 268, q)
        d.line([x0, y0, x1, y1], fill=WHITE, width=4)
        if q > .9: d.polygon([(x1+2, y1+6), (x1-10, y1-1), (x1+2, y1-10)], fill=WHITE)
    if fu > 0:
        for i in range(8):
            x = 150-((fu*26+i*30) % 190); folk(d, x, 362, .75, (110,90,130), SKIN, t, True, dress=i % 3 == 0)
    def ov(o):
        titles(o, t, (A('courbe'), 'LA *LÉGENDE*'), (A('courbe','faux'), 'C\'EST *FAUX*'), (A('courbe','habitants')-.4, 'LES GENS AVAIENT *FUI*'), (A('courbe','total'), 'LE *BILAN*'))
        if since(t,'courbe','geste') > 0 and tot < 0: o.pix('POIGNÉE RETIRÉE', 760, 500, 5, WHITE, since(t,'courbe','geste'))
        o.pix('31 AOUT', 270, 1545, 5, CREAM, lt); o.pix('8 SEPT', hx*K, 1545, 5, CREAM, since(t,'courbe','geste'))
        if tot > 0: o.card('MORTS', 'PLUS DE %d' % int(600*ease(tot/1.5)), 660, 640, tot, fill=(190,40,50), size=72)
    return ov

# ---------- 12. la fosse ----------
@shot(A('source'))
def source(img, t, lt, dur):
    pa = since(t,'source','pasteur'); be = since(t,'source','bébé'); li = since(t,'source','linges'); je = since(t,'source','jeté'); fu = since(t,'source','fuyait'); pu = since(t,'source','puits')
    sky(img, (40,24,70), (150,70,90), (230,140,90), 190); d = ImageDraw.Draw(img)
    house(d, 8, 190, 70, 88, BRICK, 40, .5 if be < 0 else .1, t)
    pump(d, 166, 190, .9, t)
    d.rectangle([0, 190, W, H], fill=(82,56,40)); d.line([0, 190, W, 190], fill=(120,150,70), width=3)
    r = random.Random(8)
    for i in range(240):
        x = r.randrange(W); y = r.randrange(198, H); d.rectangle([x, y, x+2, y+1], fill=(104,74,52))
    d.rectangle([150, 190, 182, 334], fill=(24,30,52), outline=(150,130,120), width=3)
    d.rectangle([153, 270, 179, 331], fill=WATER)
    d.rectangle([34, 240, 100, 300], fill=(44,34,30), outline=(150,110,90), width=3)
    lv = .25+.6*ease(je/1.6) if je > 0 else .25
    d.rectangle([37, 297-54*lv, 97, 297], fill=(120,140,60))
    d.line([43, 190, 43, 240], fill=(130,120,120), width=5)
    if je > 0 and je < 2.5:
        for k in range(8):
            q = (t*2+k/8) % 1; d.rectangle([42, 190+q*56, 45, 195+q*56], fill=GREEN)
    if fu > -.2:
        q = ease((fu+.2)/1.8); d.line([100, 270, 104, 276, 100, 282, 105, 290], fill=DARK, width=2)
        for i in range(26):
            v = (i/26+t*.25) % 1
            if v <= q: x = 102+v*52; y = 280+math.sin(v*9+i)*6; d.ellipse([x-2, y-2, x+2, y+2], fill=GREEN)
        if q >= 1:
            a = np.array(img); sl = a[270:332, 153:180]; m = (np.indices(sl.shape[:2]).sum(0)+int(t*8)) % 5 < 2; sl[m] = (130,160,60); img.paste(Image.fromarray(a)); d = ImageDraw.Draw(img)
    if pa > 0 and be < 0: folk(d, 112, 190, 1.4, (24,20,30), SKIN, t)
    if li > 0 and je < .4:
        folk(d, 100, 190, 1.3, (90,110,150), SKIN, t, dress=True, hat=False)
        d.ellipse([112, 170, 134, 186], fill=WOOD, outline=DARK); d.rectangle([116, 166+math.sin(t*5)*2, 130, 174], fill=WHITE)
    def ov(o):
        titles(o, t, (A('source'), 'LE PLUS *DÉRANGEANT*'), (A('source','pasteur'), 'UN PASTEUR *ENQUÊTE*'), (A('source','mère')-.3, 'L\'EAU DU *LINGE*'), (A('source','fosse')+0, 'JETÉE DANS UNE *FOSSE*'), (A('source','fuyait')-.5, 'LA FOSSE *FUYAIT*'))
        if be > 0 and li < 0: o.tag('UN BÉBÉ MALADE', (43*K, 150*K), (600, 560), be, fill=(96,50,110), fg=WHITE)
        if je > 0: o.tag('FOSSE', (60*K, 298*K), (300, 1610), je, fill=(80,110,40), fg=WHITE)
        if pu > 0: o.tag('PUITS', (166*K, 326*K), (830, 1610), pu, fill=(30,110,140), fg=WHITE)
        o.pix('SCHÉMA SIMPLIFIÉ', 870, 1740-100, 3, CREAM, lt) if pu < 0 else None
    return ov

# ---------- 13. fin ----------
@shot(A('fin'))
def fin(img, t, lt, dur):
    mo = since(t,'fin','mort'); toi = since(t,'fin','toi'); sa = since(t,'fin','sais')
    if toi < 0:
        d = street(img, t, .25)
        pump(d, 150, 334, 1.3, t, handle=0, flow=False)
        folk(d, 66, 340, 2.1, (44,52,96), SKIN if mo < 0 else (170,170,190), t, sad=True)
        for i in range(70):
            x = (i*37+t*14) % W; y = (i*53+t*160) % 340; d.line([x, y, x-1, y+5], fill=(150,160,220))
        def ov(o):
            titles(o, t, (A('fin'), 'ILS ONT *REFUSÉ*'), (A('fin','mort')-.4, 'SNOW MEURT SANS *CONVAINCRE*'))
        return ov
    vgrad(img, [(0, (14,20,56)), (.6, (30,60,110)), (1, (8,10,26))], 0, H)
    spotlight(img, 108, 20, 96, (120,190,255), .6, 80, 350); d = ImageDraw.Draw(img)
    for i in range(40):
        q = (t*.12+i/40) % 1; x = 20+(i*47) % 180; d.ellipse([x-1, 350-q*240-1, x+1, 350-q*240+1], fill=(150,210,240))
    d.ellipse([52, 318, 164, 340], fill=(12,18,40))
    glass(d, 108, 326, 3.2, t, .72*ease(toi/1.6)+.05)
    if toi < 1.6: d.rectangle([106, 120, 110, 326-40*3.2*.72*ease(toi/1.6)], fill=WATER)
    if sa > 0:
        a = np.array(img); reg = a[245:322, 80:136]; m = (reg[..., 2] > 180) & (reg[..., 1] > 150) & (reg[..., 0] < 120)
        k = ease(sa/3)*.75; reg[m] = (reg[m]*(1-k)+np.array((130,160,60))*k).astype(np.uint8); img.paste(Image.fromarray(a))
    def ov(o):
        titles(o, t, (A('fin','toi'), 'ET *TOI* ?'), (A('fin','sais')-.3, 'D\'OÙ VIENT *TON EAU* ?'))
    return ov

# ---------- miniature ----------
@cover
def miniature(img):
    d = street(img, 2.0, .7)
    pump(d, 112, 344, 2.1, 1.3); glass(d, 50, 330, 1.2, .5, .85, (110,200,120))
    def ov(o):
        o.punch([('LA FONTAINE', 130, False), ('QUI TUAIT', 140, True)], 9, y=330)
        o.card(None, 'LONDRES 1854', 540, 1590, 9, fill=(150,40,80), size=84)
    return ov

SFX += [('hook', .1, 'Cinematic drum hit, massive', .5), ('soho', max(0, A('soho','bombe')-A('soho')), 'Sub drop, long', .7),
        ('chiffres', max(0, A('chiffres','56')-A('chiffres')), 'Bar growing', .7), ('chiffres', max(0, A('chiffres','dix')-A('chiffres')), 'Count-up, medium', .6),
        ('carte', max(0, A('carte','point')-A('carte')), 'Pencil drawing', .7), ('veuve', max(0, A('veuve','adorait')-A('veuve')), 'Glass slide', .8),
        ('poignee', max(0, A('poignee','retirer')-A('poignee')), 'Latch, heavy', .9), ('courbe', max(0, A('courbe','faux')-A('courbe')), 'Cinematic slam, big', .5),
        ('source', max(0, A('source','jeté')-A('source')), 'Splash', .5), ('fin', max(0, A('fin','toi')-A('fin')), 'Drips', .7)]
import numpy as np
if __name__ == '__main__': main()
