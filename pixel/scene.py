"""Outils communs des vidéos pixel (style validé le 30/12) : titres, bandeaux, plans, décors, cartes."""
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

def banniere(o, text, age, y=1560, fill=RED, size=72, label=None): cap(o, text, age, y, fill, size=min(size, int(930/(.70*len(text)))), label=label)

def S(p, word=None, off=0, t1=None, t2=None, size=80, ban=None, banw=None, banoff=-.6, col=RED, bs=68, lab=None,
      num=None, numw=None, numcol=(255,214,150), ramp=COLD, z=.08, cx=135, cy=300, note=None, punch=None, punchw=None, shake=None, py=1380):
    """Un plan : la fonction dessine (niveaux de gris -> teintés ; ou image couleur telle quelle) ; titre, chiffre et bandeau automatiques."""
    def deco(fn):
        @plan(p, word, off)
        def run(t, lt, dur):
            G = fn(t, lt, dur)
            if G.mode == 'L':
                sh = shake(lt) if shake else 0
                im = camera(tone(G, ramp), 1.0+z*ease(lt/dur), cx, cy, sh, t)
            else: im = G
            def ov(o):
                if t1: titre(o, lt, *([t1] + ([t2] if t2 else [])), size=size)
                if num is not None:
                    v = num(t, lt) if callable(num) else num
                    nombre(o, v, since(t, p, numw, -.3) if numw else lt-.2, 440, 190, numcol)
                if punch: o.punch([(punch, 200, True)], atemps(since(t, p, punchw, -.6)), y=py)
                if ban:
                    txt = ban(t, lt) if callable(ban) else ban
                    banniere(o, txt, since(t, p, banw, banoff) if banw else lt-.35, 1560, col, bs, lab)
                if note: o.pix(note, 540, 1655, 4, CREAM, lt)
            return im, ov
        run.__name__ = fn.__name__
        SHOTS[-1] = (SHOTS[-1][0], fn.__name__, SHOTS[-1][2])
        return fn
    return deco

# ---------- fonds rapides ----------
def fond(haut=8, mil=60, bas=8, hx=135, hy=280, r=140, a=100, sol=None, soly=384):
    G = vg((0,haut), (300,mil), (480,bas)); glow(G, hx, hy, r, a)
    if sol is not None: ImageDraw.Draw(G).rectangle([0, soly, W, H], fill=sol)
    return G
def ciel(G, t, n=80, ymax=260, seed=4):
    d = ImageDraw.Draw(G); r = random.Random(seed)
    for i in range(n):
        x, y = r.randrange(W), r.randrange(10, ymax)
        if math.sin(t*2.5+i) > -.4: d.point((x, y), fill=r.randrange(150, 255))
def carte(cam, fills=None, atlas=None):
    im = Image.new('RGB', (W, H), (8,10,22)); draw_map(im, cam, fills or {}, atlas=atlas); return im
def arc(d, a, b, u, haut=30, col=(255,240,200), t=0, w=3):
    u = ease(clamp(u))
    if u <= 0: return
    pts = [(a[0]+(b[0]-a[0])*i/30*u, a[1]+(b[1]-a[1])*i/30*u-math.sin(math.pi*i/30*u)*haut) for i in range(31)]
    dashed(d, pts, col, 1, 5, 3, w, t*14); x, y = pts[-1]; d.ellipse([x-5,y-5,x+5,y+5], fill=(255,255,255))
def globe_plan(t, R=96, lon=-20, lat=22, v=9, cy=285):
    im = Image.new('RGB', (W, H), (8,6,18)); d = ImageDraw.Draw(im); stars(d, t, 470)
    globe(im, lon+t*v, lat, 135, cy, R); return im
def engrenage(G, x, y, r, an, lum=170, dents=None, creux=4):
    dents = dents or max(8, int(r/3))
    pts = []
    for i in range(dents*4):
        a = an+i*2*math.pi/(dents*4); rr = r+(3 if i % 4 in (1, 2) else -1)
        pts.append((x+rr*math.cos(a), y+rr*math.sin(a)))
    d = ImageDraw.Draw(G); d.polygon(pts, fill=lum, outline=8)
    d.ellipse([x-r*.72, y-r*.72, x+r*.72, y+r*.72], fill=int(lum*.45))
    for k in range(creux):
        a = an+k*2*math.pi/creux; d.line([x, y, x+r*.74*math.cos(a), y+r*.74*math.sin(a)], fill=lum, width=max(2, int(r*.13)))
    d.ellipse([x-r*.16, y-r*.16, x+r*.16, y+r*.16], fill=lum, outline=8)
def bibli(G, x0=14, x1=256, ys=(150,214,278)):
    d = ImageDraw.Draw(G)
    for y0 in ys:
        d.rectangle([x0, y0+46, x1, y0+52], fill=70); x = x0+4; r = random.Random(y0)
        while x < x1-6:
            w = r.randrange(6,13); h = r.randrange(28,45); d.rectangle([x, y0+46-h, x+w-2, y0+46], fill=r.randrange(22,110)); x += w
def cover_std(fond_fn, l1, l2, bas, ramp=COLD):
    @cover
    def miniature(img):
        G = fond_fn(); img.paste(G if G.mode == 'RGB' else tone(G, ramp))
        def ov(o):
            o.punch([(l1, 170, False), (l2, 190, True)], 9, y=260)
            cap(o, bas, 9, 1590, size=76)
        return ov
def go(sfx):
    SFX.extend(sfx); ajuste(); main()
