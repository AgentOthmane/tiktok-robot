"""Londres 1854 : la fontaine qui tuait (essai couleur du 30/12, version cinéma). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from cine import *

lerp = lambda a, b, u: a+(b-a)*u
RED = (255, 84, 56); CREAM = (244, 228, 198); BLACK = (12, 6, 8); GOLD = (250, 190, 80); CYAN = (130, 214, 226); SICKB = (86, 150, 232); GRN = (168, 214, 84)
def since(t, p, w=None, off=0): return t-A(p, w, off)

def titre(o, a, *lines, size=70, y=230):
    o.title([L(x) for x in lines], a, y=y, size=size)
def cap(o, text, age, y=1570, fill=RED, fg=(255,255,255), size=54, label=None, x=540):
    """Bandeau franc, à angles droits."""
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
    if age <= 0: return
    f = font(int(size*(1+.18*(1-ease(age/.2))))); o.d.text((540, y), text, font=f, fill=fill+(255,), anchor='mm', stroke_width=8, stroke_fill=BLACK+(255,))
    w = font(size).getlength(text); o.log('titre:'+text, (540-w/2, y-size*.4, 540+w/2, y+size*.4))

# ---------- transitions douces, jamais deux fois la même de suite, aucun flash ----------
TRANS = dict(h2='fondu', h3='noir', h4='monte', h5='coupe', s1='noir', s2='iris', s3='monte', s4='fondu', c1='noir', c2='glisse', c3='fondu', c4='fondu',
             m1='noir', m2='monte', m3='coupe', m4='fondu', sn1='noir', sn2='iris', sn3='fondu', sn4='volet', k1='noir', k2='noir', k3='coupe', k4='iris',
             a1='noir', a2='fondu', a3='monte', b1='glisse', b2='fondu', v1='noir', v2='fondu', v3='glisse', v4='coupe', p1='noir', p2='coupe', p3='fondu', p4='noir',
             q1='noir', q2='volet', q3='coupe', q4='fondu', r1='noir', r2='iris', r3='glisse', r4='monte', r5='coupe', f1='noir', f2='fondu', f3='iris', f4='fondu')
DUREE = .45
def raccord(prev, cur, mode, u):
    """prev -> cur, u de 0 à 1."""
    e = ease(u); w, h = cur.size
    if mode == 'fondu': return Image.blend(prev, cur, e)
    if mode == 'noir':
        base_, k = (prev, 1-ease(u*2)) if u < .5 else (cur, ease(u*2-1))
        return Image.blend(Image.new('RGB', cur.size), base_, k)
    out = prev.copy()
    if mode == 'glisse': x = int(w*e); out.paste(prev, (-x, 0)); out.paste(cur, (w-x, 0))
    elif mode == 'monte': y = int(h*e); out.paste(prev, (0, -y)); out.paste(cur, (0, h-y))
    else:
        if mode == 'iris': m = np.hypot(XX-135, YY-270) < e*320
        elif mode == 'volet': m = XX+(YY % 40 < 20)*30 < e*(w+30)
        else: m = np.kron(np.random.default_rng(4).random((60, 34)), np.ones((8, 8)))[:h, :w] < e       # damier
        out.paste(cur, (0, 0), Image.fromarray((m*255).astype(np.uint8)))
    return out

PREV = {}
def plan(p, word=None, off=0, fx=True):
    """Déclare un plan qui commence sur un mot."""
    def deco(fn):
        def run(img, t, lt, dur):
            im, ov = fn(t, lt, dur); mode = TRANS.get(fn.__name__, 'coupe')
            i = next(k for k, s in enumerate(SHOTS) if s[1] == fn.__name__)
            d = min(DUREE, dur*.35)
            if i and mode != 'coupe' and lt < d:
                if i not in PREV:
                    a0, _, before = SHOTS[i-1]; tmp = Image.new('RGB', im.size); start = SHOTS[i][0]
                    before(tmp, start, start-a0, start-a0); PREV[i] = tmp
                im = raccord(PREV[i], im, mode, lt/d)
            img.paste(im); return ov
        run.__name__ = fn.__name__
        SHOTS.append((0 if p == 'hook' and word is None else A(p, word, off), fn.__name__, run))
        SHOTS.sort(key=lambda s: s[0])
        return fn
    return deco

# ---------- décors communs ----------
def skyline(G, base, seed, lum, win=0, tmax=110):
    d = ImageDraw.Draw(G); r = random.Random(seed); x = -6
    while x < W:
        w = r.randrange(18, 40); h = r.randrange(30, tmax)
        d.rectangle([x, base-h, x+w, H], fill=lum)
        k = r.random()
        if k < .4: d.polygon([(x, base-h), (x+w/2, base-h-r.randrange(8,18)), (x+w, base-h)], fill=lum)
        for _ in range(r.randrange(1, 4)):
            cx = x+r.randrange(2, max(3, w-5)); d.rectangle([cx, base-h-r.randrange(6, 14), cx+4, base-h], fill=lum)
        if win:
            for wy in range(base-h+6, base-6, 11):
                for wx in range(x+4, x+w-5, 8):
                    if r.random() < win: d.rectangle([wx, wy, wx+2, wy+4], fill=205)
        x += w
def stpaul(G, x, base, lum):
    d = ImageDraw.Draw(G)
    d.rectangle([x-34, base-46, x+34, base], fill=lum); d.rectangle([x-20, base-70, x+20, base-46], fill=lum)
    d.pieslice([x-23, base-100, x+23, base-48], 180, 360, fill=lum); d.rectangle([x-4, base-112, x+4, base-96], fill=lum); d.line([x, base-126, x, base-112], fill=lum, width=2)
def paves(G, y, lum=26, hi=70):
    d = ImageDraw.Draw(G); d.rectangle([0, y, W, H], fill=lum); r = random.Random(4)
    for i in range(520):
        yy = int(y+2+(r.random()**1.4)*(H-y-2)); xx = r.randrange(W); d.line([xx, yy, xx+2+(yy-y)//16, yy], fill=hi if r.random() < .5 else lum+14)
def pompe(G, x, y, s=1.0, handle=1.0, t=0, lo=30, hi=215):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    solid(G, lambda d: d.rectangle([*P(-26,-9), *P(26,0)], fill=255), lo, hi-70)
    solid(G, lambda d: d.rectangle([*P(-12,-96), *P(12,-8)], fill=255), lo, hi)
    for yy, hh, ww in ((-98,9,17), (-74,6,15), (-24,7,16)):
        solid(G, lambda d: d.rectangle([*P(-ww,yy), *P(ww,yy+hh)], fill=255), lo, hi, 2)
    solid(G, lambda d: d.ellipse([*P(-13,-116), *P(13,-92)], fill=255), lo, hi)
    solid(G, lambda d: d.ellipse([*P(-5,-126), *P(5,-114)], fill=255), lo+20, 250, 2)
    solid(G, lambda d: d.polygon([P(-12,-62), P(-36,-60), P(-36,-46), P(-28,-46), P(-28,-52), P(-12,-52)], fill=255), lo, hi, 2)
    if handle >= 1: hx, hy, an = 12, -82, -.5
    else: u = 1-handle; hx, hy, an = 12+40*u, -82+78*u*u, -.5+2.6*u
    ex, ey = hx+48*math.cos(an), hy+48*math.sin(an)
    solid(G, lambda d: limb(d, [P(hx,hy), P(ex,ey)], [6*s]), lo+10, 245, 2)
    solid(G, lambda d: d.ellipse([*P(ex-6,ey-6), *P(ex+6,ey+6)], fill=255), lo+10, 250, 2)
    if handle >= 1: solid(G, lambda d: d.ellipse([*P(8,-87), *P(18,-77)], fill=255), lo, 240, 2)
def lampadaire(G, x, y, h=120, amp=110):
    d = ImageDraw.Draw(G); glow(G, x, y-h-8, 58, amp)
    d = ImageDraw.Draw(G); d.rectangle([x-2, y-h, x+1, y], fill=10); d.rectangle([x-9, y-h-2, x+8, y-h], fill=10)
    d.polygon([(x-7, y-h-17), (x+6, y-h-17), (x+4, y-h-3), (x-5, y-h-3)], fill=252, outline=10); d.polygon([(x-10, y-h-17), (x, y-h-25), (x+9, y-h-17)], fill=10)
def verre(img, cx, y, s, level, t, liquid=(86,170,190)):
    """Verre en couleur posé sur l'image teintée ; y = base."""
    d = ImageDraw.Draw(img); P = lambda dx, dy: (cx+dx*s, y+dy*s)
    lv = max(0, min(1, level))
    if lv > 0:
        top = -4-70*lv; wl = lambda yy: 24+(-yy)*.13
        pts = [P(-wl(-4), -4)]+[P(-wl(-top*0+(-top)*0) if False else -wl(top), top+math.sin(t*5)*1.2)]
        pts = [P(-wl(-4), -4), P(-wl(top), top+math.sin(t*5)*1.2), P(wl(top), top-math.sin(t*5)*1.2), P(wl(-4), -4)]
        d.polygon(pts, fill=liquid); d.line([pts[1], pts[2]], fill=(226,250,250), width=2)
        r = random.Random(5)
        for i in range(12):
            q = (r.random()+t*.25) % 1; bx = r.uniform(-18, 18); d.point(P(bx, -6-q*64*lv), fill=(210,245,245))
    d.line([P(-37,-92), P(-24,0), P(24,0), P(37,-92)], fill=(236,244,244), width=2)
    d.ellipse([*P(-37,-97), *P(37,-87)], outline=(236,244,244))
    d.line([P(-29,-80), P(-21,-12)], fill=(255,255,255), width=max(1, int(2*s)))

# =============== ACCROCHE ===============
@plan('hook', fx=False)
def h1(t, lt, dur):
    G = vg((0,8), (150,40), (300,168), (330,120), (480,10)); glow(G, 135, 292, 110, 90, 1.5, .8)
    skyline(G, 312, 3, 62, .0, 80); stpaul(G, 196, 318, 46); skyline(G, 340, 8, 30, .07, 74)
    paves(G, 338, 18, 62); lampadaire(G, 46, 420, 150); beam(G, 46, 262, 430, 6, 66, 60)
    pompe(G, 154, 426, 1.15, t=t); smoke(G, t, 250, 460, 46)
    im = camera(tone(G, DUSK), 1.0+.10*ease(lt/dur), 150, 330); drops(G, t)
    d = ImageDraw.Draw(im)
    for i in range(70):
        r = random.Random(i); x = r.randrange(W); y = (r.random()*H+t*190) % H; d.line([x, y, x-1, y+5], fill=(190,130,140))
    def ov(o):
        o.punch([('LONDRES', 130, False), ('1854', 230, True)], lt+.3, y=200)
    return im, ov

@plan('hook', 'deviennent')
def h2(t, lt, dur):
    u = ease(lt/1.6)
    G = vg((0,6), (240,36), (480,6)); glow(G, 214, 250, 190, 150)
    rim(G, lambda d: profile(d, 118, 272, 108), 20, 225, (4, -2))
    d = ImageDraw.Draw(G); d.polygon([(154,238), (170,234), (172,240), (158,243)], fill=170); d.ellipse([161,235,167,242], fill=8)
    motes(G, t, 80, 150)
    im = camera(tone(G, COLD if u > .5 else EMBER), 1.0+.16*ease(lt/dur), 150, 250)
    def ov(o):
        titre(o, lt, 'Ils deviennent', '*bleus.*', size=96); o.acc
    return im, ov

@plan('hook', 'meurent')
def h3(t, lt, dur):
    u = clamp(lt/1.8)
    G = vg((0, int(lerp(150, 6, u))), (300, int(lerp(225, 36, u))), (480, 8))
    glow(G, 40+190*u, 190+130*u*u, 40, 190)
    skyline(G, 440, 12, 16, .02+.2*u, 110)
    d = ImageDraw.Draw(G); d.rectangle([92, 250, 178, 480], fill=14); d.polygon([(88,250), (135,196), (182,250)], fill=14); d.line([135,170,135,200], fill=14, width=3)
    d.ellipse([99, 258, 171, 330], fill=232, outline=8, width=3)
    for k in range(12):
        an = k*math.pi/6; d.line([135+29*math.cos(an), 294+29*math.sin(an), 135+33*math.cos(an), 294+33*math.sin(an)], fill=20, width=2)
    mn = -math.pi/2+u*math.pi*2*7; hr = math.pi*(-.5+.0)+u*math.pi*2*.58+math.pi*1.2
    d.line([135, 294, 135+28*math.cos(mn), 294+28*math.sin(mn)], fill=10, width=2); d.line([135, 294, 135+18*math.cos(hr), 294+18*math.sin(hr)], fill=10, width=4)
    im = tone(G, DUSK)
    def ov(o):
        titre(o, lt, 'Morts avant', '*la nuit.*', size=96)
    return im, ov

@plan('hook', 'qui')
def h4(t, lt, dur):
    G = vg((0,4), (300,30), (480,8)); beam(G, 135, 0, 480, 20, 130, 62)
    solid(G, lambda d: d.rectangle([-20, 150, 96, 196], fill=255), 20, 190, 8)
    solid(G, lambda d: d.polygon([(84,156), (132,162), (146,186), (146,212), (122,212), (122,194), (84,190)], fill=255), 20, 215, 6)
    solid(G, lambda d: d.rectangle([116,208,152,218], fill=255), 30, 240, 2)
    motes(G, t, 50, 170)
    im = tone(G, TEAL); d = ImageDraw.Draw(im)
    lv = ease(lt/dur*1.1)*.82+.06
    for k in range(26):
        y = 218+k*9
        if y > 430-70*1.5*lv: break
        d.line([134+math.sin(t*20+k)*1.5, y, 134+math.sin(t*20+k+1)*1.5, y+9], fill=(170,234,240), width=7)
    verre(im, 135, 432, 1.5, lv, t)
    d = ImageDraw.Draw(im); d.line([20, 434, 250, 434], fill=(90,150,150), width=3)
    def ov(o):
        titre(o, lt, 'Ce qui les tue,', 'ils le *boivent.*')
        if since(t,'hook','chaque') > 0: cap(o, 'CHAQUE JOUR', since(t,'hook','chaque'), 1770-200, RED)
    return im, ov

@plan('hook', 'parce')
def h5(t, lt, dur):
    G = vg((0,6), (260,60), (480,8)); glow(G, 40, 220, 220, 120)
    rim(G, lambda d: profile(d, 90, 268, 100), 16, 235, (-4, -2))
    motes(G, t, 60, 190)
    im = tone(G, EMBER)
    verre(im, 196, 382, 1.05, .72-.3*ease(lt/dur), t)
    d = ImageDraw.Draw(im); d.ellipse([158, 326, 176, 372], fill=(14,6,8)); d.line([170, 366, 250, 480], fill=(14,6,8), width=34)
    im = camera(im, 1.0+.12*ease(lt/dur), 150, 300)
    def ov(o):
        titre(o, lt, 'Ils la trouvent', '*délicieuse.*', size=84)
    return im, ov

# =============== SOHO ===============
def rue(G, t, lt):
    d = ImageDraw.Draw(G)
    for side in (-1, 1):
        for k in range(6):
            a = 1-k/6.2; b = 1-(k+1)/6.2
            x0 = 135+side*(34+135*a*1.15); x1 = 135+side*(34+135*b*1.15)
            top0 = 250-230*a; top1 = 250-230*b; bot0 = 262+170*a; bot1 = 262+170*b
            d.polygon([(x0, top0), (x1, top1), (x1, bot1), (x0, bot0)], fill=int(30+k*9), outline=8)
            for f in (.2, .42, .64):
                ya = top0+(bot0-top0)*f; yb = top1+(bot1-top1)*f; hh = (bot0-top0)*.11
                xa = lerp(x0, x1, .3); xb = lerp(x0, x1, .7); lit = random.Random(k*7+int(f*10)+side).random() < .45
                d.polygon([(xa, lerp(ya,yb,.3)), (xb, lerp(ya,yb,.7)), (xb, lerp(ya,yb,.7)+hh*.8), (xa, lerp(ya,yb,.3)+hh)], fill=225 if lit else 10)
    d.polygon([(101,262), (169,262), (300,480), (-30,480)], fill=36)
    r = random.Random(6)
    for i in range(330):
        q = r.random(); y = 264+q*q*216; x = 135+(r.random()-.5)*(68+(y-262)*1.5); d.line([x, y, x+1+(y-262)/30, y], fill=80 if i % 3 else 18)

@plan('soho')
def s1(t, lt, dur):
    G = vg((0,190), (262,150), (480,20)); rue(G, t, lt)
    for i, (x, s, sp, hat) in enumerate(((122,.3,2,'top'), (158,.38,-3,'bonnet'), (96,.52,4,'cap'), (182,.66,-6,'top'), (44,.92,8,'top'))):
        xx = x+sp*lt; yy = 262+175*s
        rim(G, lambda d: person(d, xx, yy, 190*s, t*4+i*1.7, hat, hat == 'bonnet', 1 if sp > 0 else -1), 8, 150, (-1, -1))
    smoke(G, t, 200, 480, 40); motes(G, t, 40, 220)
    im = camera(tone(G, SEPIA), 1.0+.14*ease(lt/dur), 135, 290)
    def ov(o):
        titre(o, lt, 'Soho,', '*août 1854*', size=96)
    return im, ov

@plan('soho', 'familles')
def s2(t, lt, dur):
    G = vg((0,8), (480,24)); d = ImageDraw.Draw(G)
    d.rectangle([14, 130, 256, 480], fill=52, outline=110, width=3); d.polygon([(8,130), (135,96), (262,130)], fill=26)
    rooms = [(x, y) for y in (138, 222, 306, 390) for x in (20, 99, 178)]
    order = [4, 7, 1, 10, 3, 8, 0, 11, 5, 6, 2, 9]
    for n, i in enumerate(order):
        x, y = rooms[i]; on = lt > n*.14
        d.rectangle([x, y, x+72, y+76], fill=14, outline=92)
        if not on: continue
        ImageDraw.Draw(G).rectangle([x+2, y+2, x+70, y+74], fill=88); glow(G, x+36, y+20, 50, 120); d = ImageDraw.Draw(G); d.line([x+36, y, x+36, y+12], fill=20); d.rectangle([x+33, y+12, x+39, y+18], fill=250)
        d.rectangle([x+4, y+58, x+34, y+62], fill=20); d.line([x+6, y+62, x+6, y+74], fill=20, width=2); d.line([x+32, y+62, x+32, y+74], fill=20, width=2)
        r = random.Random(i)
        for k in range(r.randrange(3, 5)):
            px = x+10+k*17+r.randrange(-3, 3); h = r.choice((34, 48, 52))
            rim(G, lambda dd: person(dd, px, y+75, h+22, t*.6 if k == 0 else None, None, k % 2 == 1), 16, 150, (-1, -1)); d = ImageDraw.Draw(G)
    im = tone(G, EMBER)
    im = camera(im, 1.22-.22*ease(lt/dur), 135, 260)
    def ov(o):
        titre(o, lt, 'Des familles', '*entassées*')
    return im, ov

@plan('soho', 'égouts')
def s3(t, lt, dur):
    G = vg((0,26), (200,48), (480,10)); d = ImageDraw.Draw(G)
    d.rectangle([0, 0, W, 176], fill=70); paves(G, 176, 80, 130); d = ImageDraw.Draw(G)
    skyline(G, 150, 5, 34, .1, 90); d = ImageDraw.Draw(G); d.rectangle([0, 150, W, 188], fill=96); d.rectangle([0, 188, W, 480], fill=40)
    for y in range(194, 480, 11):
        for x in range(-12+(y//11 % 2)*12, W, 24): d.rectangle([x, y, x+22, y+9], fill=54, outline=22)
    d.ellipse([22, 220, 248, 520], fill=10, outline=120, width=7)
    lv = 440-86*ease(lt/dur*1.3)
    d.rectangle([0, lv, W, 480], fill=90)
    for i in range(16):
        y = lv+4+i*6; x = (i*47+t*46) % 300-20; d.line([x, y, x+26, y], fill=170, width=2)
    d.rectangle([100, 186, 116, 250], fill=12, outline=110)
    for k in range(6):
        q = (t*1.6+k/6) % 1; d.ellipse([105, 248+q*(lv-250), 111, 256+q*(lv-250)], fill=160)
    motes(G, t, 30, 120, y0=280)
    im = tone(G, TOXIC)
    def ov(o):
        titre(o, lt, 'Les égouts', '*débordent*')
    return im, ov

@plan('soho', 'personne')
def s4(t, lt, dur):
    G = vg((0,30), (480,30)); d = ImageDraw.Draw(G)
    for k, (x0, y0, x1, y1) in enumerate(((0,0,96,190), (174,0,270,150), (0,292,80,480), (192,262,270,480), (108,372,166,480), (106,0,166,120))):
        d.rectangle([x0+6, y0+6, x1+6, y1+6], fill=8); d.rectangle([x0, y0, x1, y1], fill=72, outline=120)
        for y in range(y0+8, y1-4, 9): d.line([x0, y, x1, y], fill=56)
    r = random.Random(2)
    for i in range(500):
        x = r.randrange(W); y = r.randrange(H); d.point((x, y), fill=64)
    b = since(t,'soho','bombe')
    if b > 0:
        for k in range(4):
            q = ((b*.7+k/4) % 1); rr = 16+q*150; d.ellipse([135-rr, 244-rr, 135+rr, 244+rr], outline=int(250-150*q), width=3)
    glow(G, 135, 244, 80, 90); d = ImageDraw.Draw(G)
    d.ellipse([121,230,149,258], fill=16, outline=235, width=3); d.rectangle([133,216,137,240], fill=235); d.ellipse([130,210,140,220], fill=250)
    for i in range(9):
        an = i*.7+t*.12*(1 if i % 2 else -1); rr = 48+(i*29) % 80; x = 135+math.cos(an)*rr; y = 244+math.sin(an)*rr
        d.ellipse([x+4, y+4, x+16, y+13], fill=10); d.ellipse([x-5, y-5, x+5, y+5], fill=20, outline=190); d.ellipse([x-2, y-2, x+2, y+2], fill=8)
    im = camera(tone(G, EMBER), 1.35-.3*ease(lt/dur), 135, 244, 0, t)
    def ov(o):
        titre(o, lt, 'Personne ne voit', '*la bombe*')
        if since(t,'soho','pieds') > 0: cap(o, 'SOUS LEURS PIEDS', since(t,'soho','pieds'))
    return im, ov

# =============== LES CHIFFRES ===============
def croix(G, n, t, y0, cols=26, step=9, hi=235, base=34):
    d = ImageDraw.Draw(G)
    for i in range(560):
        x = 19+(i % cols)*step; y = y0+(i//cols)*11; v = hi if i < n else base
        d.rectangle([x+1, y, x+3, y+2], fill=v); d.rectangle([x, y+3, x+4, y+7], fill=v)

@plan('chiffres')
def c1(t, lt, dur):
    k = since(t,'chiffres','56')
    G = vg((0,6), (260,30), (480,6)); glow(G, 135, 260, 190, 60)
    order = sorted(range(560), key=lambda i: random.Random(i).random())[:int(56*ease(k/1.0)) if k > 0 else 0]
    d = ImageDraw.Draw(G); S = set(order)
    for i in range(286):
        x = 24+(i % 22)*10.5; y = 300+(i//22)*12; v = 250 if (i*13) % 286 < len(S) else 40
        d.rectangle([x+1, y, x+3, y+2], fill=v); d.rectangle([x, y+3, x+4, y+8], fill=v)
    im = tone(G, EMBER)
    def ov(o):
        titre(o, lt, 'Le *31 août*', size=90)
        if k > 0:
            nombre(o, str(int(56*ease(k/1.0))), k, 620, 340)
            cap(o, 'TOMBENT MALADES', since(t,'chiffres','tombent'), 920)
    return im, ov

@plan('chiffres', 'lendemain')
def c2(t, lt, dur):
    k = since(t,'chiffres','143'); G = vg((0,8), (480,16)); d = ImageDraw.Draw(G)
    for y in range(160, 401, 30): d.line([16, y, 254, y], fill=44)
    d.line([16, 400, 254, 400], fill=220, width=2)
    u = ease(k/1.0) if k > 0 else 0
    for x, h, v in ((40, 80, 120), (150, 204*u, 250)):
        if h > 6:
            d.polygon([(x+70, 400-h), (x+82, 400-h-10), (x+82, 390), (x+70, 400)], fill=int(v*.45))
            d.polygon([(x, 400-h), (x+12, 400-h-10), (x+82, 400-h-10), (x+70, 400-h)], fill=int(v*.8))
            d.rectangle([x, 400-h, x+70, 399], fill=v)
    motes(G, t, 40, 150)
    im = tone(G, EMBER)
    def ov(o):
        titre(o, lt, 'Le lendemain', size=84)
        o.pix('56', 75*4, 320*4-56, 10, (255,255,255), lt); o.pix('31 AOUT', 75*4, 1650, 5, CREAM, lt)
        if k > 0:
            o.pix(str(int(143*u)), 185*4, int(400-204*u-10)*4-60, 13, (255,255,255), k); o.pix('1 SEPT', 185*4, 1650, 5, CREAM, k)
    return im, ov

@plan('chiffres', 'en')
def c3(t, lt, dur):
    k = since(t,'chiffres','cinq'); G = vg((0,8), (480,8))
    n = int(500*ease(k/1.8)) if k > 0 else 0
    croix(G, n, t, 136, hi=240, base=46)
    im = camera(tone(G, EMBER), 1.5-.5*ease(lt/dur*1.4), 135, 290)
    def ov(o):
        titre(o, lt, 'En *dix jours*', size=90)
        if k > 0: cap(o, 'PLUS DE %d' % int(500*ease(k/1.8)), k, 1575, RED, size=100, label='FRAPPÉS À MORT')
    return im, ov

@plan('chiffres', 'autres')
def c4(t, lt, dur):
    G = vg((0,30), (240,150), (340,226), (370,90), (480,14)); glow(G, 225, 330, 70, 110)
    skyline(G, 352, 21, 46, 0, 90); paves(G, 368, 16, 50)
    for i, (x, h, hat) in enumerate(((10,130,'top'), (62,100,'bonnet'), (96,70,None), (140,122,'cap'), (196,112,'bonnet'), (246,132,'top'), (290,90,'cap'))):
        xx = (x+lt*34) % 340-30
        rim(G, lambda d: person(d, xx, 426+(i % 2)*10, h, t*6+i, hat, hat == 'bonnet', 1, bag=i % 2 == 0), 6, 120, (1, -1))
    cx = (lt*26+120) % 380-70
    d = ImageDraw.Draw(G); d.polygon([(cx-30,392), (cx+28,392), (cx+22,414), (cx-24,414)], fill=8)
    solid(G, lambda d: [d.ellipse([cx-26+i*14, 372+(i % 2)*6, cx-6+i*14, 394], fill=255) for i in range(3)], 8, 60, 3)
    d = ImageDraw.Draw(G)
    for wx in (cx-14, cx+14):
        d.ellipse([wx-11, 410, wx+11, 432], outline=6, width=3)
        for j in range(4): an = t*4+j*math.pi/4; d.line([wx-10*math.cos(an), 421-10*math.sin(an), wx+10*math.cos(an), 421+10*math.sin(an)], fill=6)
    im = camera(tone(G, DUSK), 1.0+.08*ease(lt/dur), 135, 380)
    def ov(o):
        titre(o, lt, 'Les autres', '*s\'enfuient*')
    return im, ov

# =============== L'AIR ===============
def facade(G, t, closed):
    d = ImageDraw.Draw(G); d.rectangle([0, 0, W, H], fill=74)
    for y in range(8, 480, 12):
        for x in range(-12+(y//12 % 2)*14, W, 28): d.rectangle([x, y, x+26, y+10], fill=86, outline=52)
    for n, (x, y) in enumerate(((24,150), (148,150), (24,310), (148,310))):
        d.rectangle([x-6, y-8, x+104, y+128], fill=40); d.rectangle([x, y, x+98, y+118], fill=200)
        d.line([x+49, y, x+49, y+118], fill=30, width=4); d.line([x, y+58, x+98, y+58], fill=30, width=4)
        rim(G, lambda dd: profile(dd, x+26+(n % 2)*46, y+84, 26, 1 if n % 2 == 0 else -1), 40, 90)
        d = ImageDraw.Draw(G)
        u = ease((closed-n*.25)/.35)
        for x0, sd in ((x, 1), (x+98, -1)):
            x1 = x0+sd*49*u
            if u > 0:
                d.rectangle([min(x0,x1), y, max(x0,x1), y+118], fill=62, outline=14)
                for yy in range(y+6, y+116, 9): d.line([min(x0,x1)+2, yy, max(x0,x1)-2, yy], fill=124, width=2)

@plan('miasme')
def m1(t, lt, dur):
    G = vg((0,26), (200,44), (480,8)); beam(G, 135, 80, 480, 14, 150, 80)
    d = ImageDraw.Draw(G)
    for x in (18, 70, 200, 252): d.rectangle([x-9, 120, x+9, 380], fill=58, outline=96); d.rectangle([x-13, 112, x+13, 122], fill=110)
    d.line([135, 0, 135, 150], fill=8, width=2); d.arc([96, 120, 174, 174], 0, 180, fill=150, width=3)
    for i in range(7):
        x = 99+i*12; y = 150+int(math.sin(i/6*math.pi)*22); glow(G, x, y, 14, 130); d = ImageDraw.Draw(G); d.rectangle([x-1, y-6, x+1, y], fill=250)
    for i, (x, h) in enumerate(((58,210), (212,205), (135,236))):
        arm = [(x-30, 300), (x+44, 234+math.sin(t*2.6)*6)] if i == 2 else None
        rim(G, lambda dd: person(dd, x, 436, h, None, 'top' if i < 2 else None, False, 1 if i != 1 else -1, arm), 10, 200, (-1 if i != 1 else 1, -2))
    d = ImageDraw.Draw(G); d.rectangle([0, 386, W, 480], fill=20); d.rectangle([0, 386, W, 392], fill=130); motes(G, t, 40, 180)
    im = camera(tone(G, SEPIA), 1.0+.12*ease(lt/dur), 135, 290)
    def ov(o):
        titre(o, lt, 'Les savants', '*sont sûrs*')
    return im, ov

@plan('miasme', 'maladie')
def m2(t, lt, dur):
    G = vg((0,14), (300,50), (480,14)); skyline(G, 380, 17, 26, .08, 150); paves(G, 380, 20, 60)
    for k, x in enumerate((30, 100, 178, 244)):
        d = ImageDraw.Draw(G); d.ellipse([x-20, 412+(k % 2)*26, x+20, 424+(k % 2)*26], fill=4, outline=150)
        for i in range(34):
            q = (t*.22+i/34+k*.13) % 1; rr = 5+q*30; xx = x+math.sin(q*7+i+k)*q*38; yy = 416+(k % 2)*26-q*300
            a = Image.new('L', (W, H), 0); ImageDraw.Draw(a).ellipse([xx-rr, yy-rr, xx+rr, yy+rr], fill=int(30*(1-q)))
            G = Image.fromarray(np.clip(np.array(G).astype(int)+np.array(a), 0, 255).astype(np.uint8))
    im = tone(G, TOXIC)
    def ov(o):
        titre(o, lt, 'La maladie', 'voyage dans')
        if since(t,'miasme','lair') > 0: nombre(o, "L'AIR", since(t,'miasme','lair'), 640, 320, (226,255,150))
    return im, ov

@plan('miasme', 'alors')
def m3(t, lt, dur):
    G = new(); facade(G, t, since(t,'miasme','ferme')); smoke(G, t, 100, 480, 90, 1.4)
    im = camera(tone(G, TOXIC), 1.0+.08*ease(lt/dur))
    def ov(o):
        titre(o, lt, 'On ferme', '*les fenêtres*')
        if since(t,'miasme','nez') > 0: cap(o, 'ON SE BOUCHE LE NEZ', since(t,'miasme','nez'), 1590)
    return im, ov

@plan('miasme', 'et')
def m4(t, lt, dur):
    G = vg((0,6), (330,40), (480,6)); glow(G, 135, 300, 140, 70)
    solid(G, lambda d: limb(d, [(300,470), (206,396), (170,372)], [62, 40]), 10, 170, 9)
    im = tone(G, EMBER)
    lift = ease(lt/dur)*36
    verre(im, 135, 420-lift, 1.9, .8, t)
    G2 = new(); m = new()
    for k in range(4):
        solid(m, lambda d: limb(d, [(188, 392-lift-k*19), (158, 384-lift-k*19), (132+k*3, 388-lift-k*19)], [17, 14]), 30, 190, 4)
    a = np.array(m) > 0; im_a = np.array(im); im_a[a] = np.asarray(tone(m, EMBER))[a]; im = Image.fromarray(im_a)
    def ov(o):
        titre(o, lt, 'Et on continue', '*de boire*')
    return im, ov

# =============== JOHN SNOW ===============
def bureau(G, t, lx=206):
    d = ImageDraw.Draw(G)
    for x in range(0, W, 26): d.line([x, 0, x, 480], fill=30)
    d.rectangle([22, 110, 108, 250], fill=54, outline=96, width=4); d.line([65, 110, 65, 250], fill=96, width=3); d.line([22, 178, 108, 178], fill=96, width=3)
    glow(G, 88, 140, 22, 130)
def chandelle(G, x, y, t, lit=True):
    d = ImageDraw.Draw(G); d.rectangle([x-4, y-34, x+4, y], fill=170); d.rectangle([x-9, y, x+9, y+4], fill=90)
    if lit:
        glow(G, x, y-44, 90, 120+int(math.sin(t*11)*10)); d = ImageDraw.Draw(G)
        d.polygon([(x, y-54-math.sin(t*9)*2), (x+4, y-42), (x, y-35), (x-4, y-42)], fill=255)
    else:
        for i in range(12):
            q = (t*.3+i/12) % 1; d.point((x+math.sin(q*9)*q*9, y-36-q*80), fill=int(150*(1-q)))

@plan('snow')
def sn1(t, lt, dur):
    G = vg((0,16), (340,34), (480,8)); bureau(G, t); chandelle(G, 214, 372, t)
    rim(G, lambda d: (profile(d, 122, 262, 56), d.polygon([(40,480), (66,362), (100,332), (148,332), (176,366), (190,480)], fill=255)), 14, 215, (3, -1))
    d = ImageDraw.Draw(G); d.ellipse([140, 244, 160, 262], outline=250, width=2); d.line([140, 251, 100, 244], fill=190)
    d.rectangle([0, 378, W, 480], fill=26); d.rectangle([0, 378, W, 384], fill=130)
    motes(G, t, 30, 170)
    im = camera(tone(G, SEPIA), 1.0+.14*ease(lt/dur), 140, 290)
    def ov(o):
        titre(o, lt, 'Un médecin', '*n\'y croit pas*')
        if since(t,'snow','john') > 0: cap(o, 'JOHN SNOW', since(t,'snow','john'), 1590, size=84, label='MÉDECIN À LONDRES')
    return im, ov

@plan('snow', 'depuis')
def sn2(t, lt, dur):
    G = vg((0,4), (480,4)); glow(G, 135, 300, 150, 62)
    yd = 290+math.sin(t*1.6)*4
    solid(G, lambda d: (d.ellipse([75, yd-40, 195, yd+80], fill=255), d.polygon([(135,yd-130), (84,yd-4), (186,yd-4)], fill=255)), 20, 238, 24)
    d = ImageDraw.Draw(G); d.arc([92, yd-22, 178, yd+64], 100, 170, fill=255, width=6)
    for k in range(3):
        q = (t*.45+k/3) % 1; d.ellipse([135-q*120, 410-q*18, 135+q*120, 410+q*18], outline=int(150*(1-q)), width=2)
    im = tone(G, TEAL)
    def ov(o):
        titre(o, lt, 'Il soupçonne', '*l\'eau*', size=90)
    return im, ov

def microscope(t, lt, n, seed=3):
    G = vg((0,3), (480,3)); d = ImageDraw.Draw(G); d.ellipse([17, 160, 253, 396], fill=178, outline=80, width=6)
    glow(G, 120, 250, 130, 50); r = random.Random(seed)
    lay = new(); dl = ImageDraw.Draw(lay)
    for i in range(n):
        x = 135+r.uniform(-86, 86)+math.sin(t*.9+i)*6; y = 278+r.uniform(-86, 86)+math.cos(t*.7+i*2)*6; s = r.choice((1,2,2,3,5))
        if i % 3 == 0: dl.arc([x-s*3, y-s*2, x+s*3, y+s*2], i*40, i*40+190, fill=255, width=2)
        else: dl.ellipse([x-s, y-s, x+s, y+s], fill=255)
    m = np.array(ImageDraw.Draw(lay) and lay) > 0; a = np.array(G); circ = (XX-135)**2+(YY-278)**2 < 108**2; a[m & circ] = 86
    G = Image.fromarray(a); d = ImageDraw.Draw(G)
    d.line([135, 164, 135, 190], fill=60); d.line([135, 366, 135, 392], fill=60); d.line([21, 278, 47, 278], fill=60); d.line([223, 278, 249, 278], fill=60)
    return G

@plan('snow', 'mais')
def sn3(t, lt, dur):
    im = camera(tone(microscope(t, lt, 26), TEAL), 1.0+.1*ease(lt/dur), 135, 278)
    def ov(o):
        titre(o, lt, 'Au microscope…')
        if since(t,'snow','propre') > 0: cap(o, 'PRESQUE PROPRE', since(t,'snow','propre'), 1610, (30,96,104))
    return im, ov

@plan('snow', 'lui', -.2)
def sn4(t, lt, dur):
    G = vg((0,30), (480,14)); glow(G, 130, 270, 230, 80)
    solid(G, lambda d: d.polygon([(16,150), (132,158), (132,448), (10,438)], fill=255), 120, 224, 8)
    solid(G, lambda d: d.polygon([(138,158), (254,150), (260,438), (138,448)], fill=255), 110, 214, 8)
    d = ImageDraw.Draw(G); r = random.Random(14); n = int(lt*9)
    for i in range(min(n, 36)):
        x = 26 if i < 18 else 148; y = 174+(i % 18)*14; cx = x
        while cx < x+88:
            w = r.randrange(5, 16); d.line([cx, y, cx+w, y+r.choice((-1,0,0,1))], fill=30, width=2); cx += w+4
    px = 40+(min(n,35)//18)*122+(t*190) % 70; py = 174+(min(n,35) % 18)*14
    solid(G, lambda d: limb(d, [(px, py), (px+34, py-46)], [5]), 10, 110, 2)
    solid(G, lambda d: limb(d, [(330, py+80), (px+54, py+4), (px+20, py-22)], [58, 30]), 14, 150, 8)
    im = tone(G, PAPER)
    def ov(o):
        titre(o, lt, 'Sa preuve :', '*les morts*')
    return im, ov

# =============== LA CARTE ===============
@plan('carte')
def k1(t, lt, dur):
    nk = since(t,'carte','frapper')
    G = vg((0,30), (480,20)); d = ImageDraw.Draw(G)
    d.rectangle([48, 130, 222, 480], fill=12)
    solid(G, lambda dd: dd.rectangle([58, 140, 212, 480], fill=255), 34, 128, 10)
    d = ImageDraw.Draw(G)
    for y0 in (160, 268, 376): 
        for x0 in (74, 142): d.rectangle([x0, y0, x0+54, y0+90], outline=40, width=3); d.rectangle([x0+4, y0+4, x0+50, y0+86], outline=96)
    d.rectangle([118, 240, 152, 262], fill=16, outline=170); d.text((135, 251), '40', fill=230, anchor='mm')
    glow(G, 30, 180, 150, 90); hit = abs(math.sin(nk*7.5))**6 if 0 < nk < 2.2 else 0
    hx = 205-16*hit
    solid(G, lambda dd: limb(dd, [(320, 470), (240, 372), (hx+8, 316)], [56, 36]), 8, 160, 8)
    solid(G, lambda dd: (dd.ellipse([hx-22, 296, hx+14, 336], fill=255), [limb(dd, [(hx-8, 302+i*9), (hx-22, 304+i*9)], [10]) for i in range(4)]), 20, 210, 4)
    d = ImageDraw.Draw(G)
    if hit > .6:
        for a in (2.6, 3.14, 3.7): d.line([hx-30+12*math.cos(a), 316+12*math.sin(a), hx-30+26*math.cos(a), 316+26*math.sin(a)], fill=250, width=2)
    im = camera(tone(G, SEPIA), 1.0+.1*ease(lt/dur), 150, 300, 1 if hit > .7 else 0, t)
    def ov(o):
        titre(o, lt, 'Porte après', '*porte*', size=90)
    return im, ov

PX, PY = 135, 280
rn = random.Random(12); DOTS = []
for i in range(170):
    q = abs(rn.gauss(0, 46)); an = rn.random()*6.283; x = PX+math.cos(an)*q; y = PY+math.sin(an)*q*1.1
    if 14 < x < 256 and 130 < y < 450: DOTS.append((x, y))
def plan_ville():
    G = vg((0,20), (480,20)); d = ImageDraw.Draw(G); r = random.Random(33)
    xs = [-30, 34, 86, 135, 190, 236, 300]; ys = [90, 150, 205, 280, 330, 392, 450, 510]
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            x0, x1, y0, y1 = xs[i]+6, xs[i+1]-6, ys[j]+5, ys[j+1]-5
            d.rectangle([x0, y0, x1, y1], fill=54, outline=92)
            for _ in range(4):
                a = r.randrange(int(x0), int(x1)); b = r.randrange(int(y0), int(y1)); d.line([a, y0, a, b], fill=40); d.line([x0, b, a, b], fill=40)
    d.line([0, PY, W, PY], fill=12, width=13)
    return G
BASE_PLAN = plan_ville()
def points(im, n, t):
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(DOTS[:n]):
        d.ellipse([x-4, y-4, x+4, y+4], fill=(40,8,8)); d.ellipse([x-2, y-2, x+2, y+2], fill=(255,70,50))
    if 0 < n < len(DOTS):
        x, y = DOTS[n-1]; d.ellipse([x-9, y-9, x+9, y+9], outline=(255,190,160))

@plan('carte', 'chaque')
def k2(t, lt, dur):
    n = int(len(DOTS)*.6*clamp(lt/dur)**1.3)
    im = tone(BASE_PLAN, COLD); points(im, n, t)
    im = camera(im, 1.55, lerp(105, 160, clamp(lt/dur)), lerp(240, 310, clamp(lt/dur)))
    def ov(o):
        titre(o, lt, 'Chaque mort', 'devient *un point*')
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('carte', 'peu', -.2)
def k3(t, lt, dur):
    n = int(len(DOTS)*(.6+.4*ease(lt/(dur*.8))))
    im = tone(BASE_PLAN, COLD); points(im, n, t); d = ImageDraw.Draw(im)
    f = since(t,'carte','forme')
    if f > 0:
        r = lerp(140, 62, ease(f/1.4)); d.ellipse([PX-r, PY-r, PX+r, PY+r], outline=(255,255,255), width=2)
        for a in (0, math.pi/2, math.pi, -math.pi/2): d.line([PX+math.cos(a)*r, PY+math.sin(a)*r, PX+math.cos(a)*(r+14), PY+math.sin(a)*(r+14)], fill=(255,255,255), width=2)
    im = camera(im, 1.45-.45*ease(lt/dur), PX, PY)
    def ov(o):
        titre(o, lt, 'Une forme', '*apparaît*')
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('carte', 'celle')
def k4(t, lt, dur):
    G = vg((0,6), (330,60), (480,12)); glow(G, 135, 320, 170, 110); skyline(G, 410, 44, 26, .08, 120); paves(G, 408, 16, 60)
    beam(G, 135, 60, 436, 12, 90, 90); pompe(G, 135, 432, 1.7, t=t)
    im = tone(G, EMBER); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for i in range(46):
        x = 135+r.uniform(-130, 130); y = 420+r.uniform(-4, 52)
        if lt > i*.025 and abs(x-135) > 34: d.ellipse([x-3, y-2, x+3, y+2], fill=(255,70,50))
    im = camera(im, 1.0+.16*ease(lt/dur), 135, 330)
    def ov(o):
        o.punch([('LA FONTAINE', 110, False), ('DE BROAD STREET', 130, True)], lt+.05, y=190)
    return im, ov

# =============== L'HOSPICE ===============
@plan('asile')
def a1(t, lt, dur):
    G = vg((0,8), (220,60), (420,30), (480,10)); glow(G, 216, 150, 60, 80); d = ImageDraw.Draw(G); d.ellipse([204, 138, 228, 162], fill=236)
    d.polygon([(18,226), (135,168), (252,226)], fill=18); d.rectangle([26, 226, 244, 430], fill=38, outline=80)
    d.rectangle([122, 186, 148, 210], fill=200, outline=10)
    for j, y in enumerate((244, 292, 340)):
        for i in range(7):
            x = 38+i*29; lit = random.Random(j*11+i).random() < .55
            d.rectangle([x, y, x+17, y+30], fill=214 if lit else 14, outline=8, width=2)
            for k in (5, 11): d.line([x+k, y, x+k, y+30], fill=14, width=2)
    d.rectangle([118, 378, 152, 430], fill=10); d.pieslice([118, 362, 152, 394], 180, 360, fill=10)
    for x in range(0, W, 9): d.rectangle([x, 414, x+2, 480], fill=4); d.polygon([(x-1,414), (x+1,406), (x+3,414)], fill=4)
    d.rectangle([0, 430, W, 434], fill=4); smoke(G, t, 340, 480, 40)
    im = camera(tone(G, COLD), 1.0+.14*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'Quelque chose', '*ne colle pas*')
        if since(t,'asile','hospice') > 0: cap(o, 'UN HOSPICE', since(t,'asile','hospice'), 1760-190, (36,66,108), size=64, label='À DEUX PAS DE LÀ')
    return im, ov

@plan('asile', 'enferme')
def a2(t, lt, dur):
    n = since(t,'asile','plus'); c = since(t,'asile','cinq',0); c = since(t,'asile','seulement')+.7
    G = vg((0,8), (480,12)); shown = int(530*ease(n/2.0)) if n > 0 else int(530*.1*lt)
    croix(G, min(shown, 530), t, 180, hi=150, base=30)
    im = tone(G, COLD); d = ImageDraw.Draw(im)
    if c > 0:
        for k, i in enumerate((41, 133, 250, 377, 468)):
            if c > k*.15:
                x = 19+(i % 26)*9; y = 180+(i//26)*11; d.rectangle([x, y, x+4, y+7], fill=(255,70,50)); d.ellipse([x-6, y-5, x+10, y+12], outline=(255,120,90), width=2)
    def ov(o):
        titre(o, lt, 'Plus de *500*', 'pauvres')
        if c > 0: cap(o, '5 MORTS SEULEMENT', c, 1620, RED, size=62)
    return im, ov

@plan('asile', 'raison')
def a3(t, lt, dur):
    G = vg((0,40), (200,90), (480,10)); d = ImageDraw.Draw(G)
    d.rectangle([0, 210, W, 480], fill=44); r = random.Random(8)
    for i in range(420):
        x = r.randrange(W); y = r.randrange(214, H); d.line([x, y, x+3, y], fill=64)
    d.rectangle([14, 120, 76, 210], fill=20); d.polygon([(8,120), (45,96), (82,120)], fill=20)
    d.rectangle([108, 208, 170, 452], fill=8, outline=150, width=5)
    for y in range(218, 450, 14): d.line([108, y, 114, y], fill=150); d.line([164, y, 170, y], fill=150)
    d.line([112, 196, 112, 148], fill=20, width=4); d.line([166, 196, 166, 148], fill=20, width=4); d.polygon([(100,150), (139,128), (178,150)], fill=30)
    by = 190+150*ease(lt/(dur*.8)); d.line([139, 150, 139, by], fill=200); d.polygon([(130,by), (148,by), (145,by+16), (133,by+16)], fill=190, outline=30)
    im = tone(G, TEAL); d = ImageDraw.Draw(im)
    d.rectangle([113, 366, 165, 446], fill=(80,180,196)); 
    for k in range(5): y = 374+k*14; d.line([118+(t*30+k*13) % 26, y, 134+(t*30+k*13) % 26, y], fill=(220,250,250))
    def ov(o):
        titre(o, lt, 'Ils avaient leur', '*propre puits*')
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655+0, 4, CREAM, lt) if False else o.pix('SCHÉMA SIMPLIFIÉ', 870, 1655, 3, CREAM, lt)
    return im, ov

# =============== LA BRASSERIE ===============
@plan('brasserie')
def b1(t, lt, dur):
    G = vg((0,14), (480,26)); d = ImageDraw.Draw(G)
    for x in range(0, W, 30): d.line([x, 0, x, 480], fill=30, width=2)
    for cx, s in ((52,1.0), (220,.95)):
        solid(G, lambda dd: dd.polygon([(cx-52*s,200), (cx+52*s,200), (cx+62*s,420), (cx-62*s,420)], fill=255), 16, 170, 26, (-.9,-.2))
        d = ImageDraw.Draw(G)
        for y in (222, 300, 392): d.line([cx-60*s, y, cx+60*s, y], fill=26, width=6)
        for x in range(int(cx-44), int(cx+50), 15): d.line([x, 202, x+(x-cx)*.18, 418], fill=40)
    beam(G, 135, 60, 440, 8, 66, 90); d = ImageDraw.Draw(G); d.rectangle([0, 420, W, 480], fill=24)
    rim(G, lambda dd: person(dd, 135, 440, 150, None, 'cap'), 8, 220, (-2, -1))
    for i in range(30):
        q = (t*.18+i/30) % 1; d = ImageDraw.Draw(G); d.point((52+math.sin(i*3+t)*40*q, 196-q*140), fill=150)
    im = camera(tone(G, SEPIA), 1.0+.1*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'La brasserie', '*voisine*')
        if since(t,'brasserie','aucun') > 0: cap(o, '0 OUVRIER MORT', since(t,'brasserie','aucun'), 1620, RED, size=68)
    return im, ov

@plan('brasserie', 'eux')
def b2(t, lt, dur):
    G = vg((0,8), (480,20)); glow(G, 135, 300, 200, 90)
    solid(G, lambda d: d.arc([160, 250, 236, 370], 270, 90, fill=255, width=17), 40, 220, 5)
    solid(G, lambda d: d.rectangle([80, 214, 190, 420], fill=255), 90, 240, 20, (-.9,-.3))
    d = ImageDraw.Draw(G)
    for x in (100, 122, 148, 170): d.line([x, 226, x, 408], fill=120, width=3)
    r = random.Random(2)
    for i in range(18):
        x = 82+r.random()*104; y = 214+r.randrange(-12, 6); s = r.randrange(9, 17); solid(G, lambda dd: dd.ellipse([x-s, y-s, x+s, y+s], fill=255), 150, 255, 4)
    d = ImageDraw.Draw(G)
    for i in range(16):
        q = (t*.4+i/16) % 1; d.point((92+(i*37) % 88, 400-q*170), fill=255)
    d.rectangle([0, 422, W, 480], fill=30); d.rectangle([0, 422, W, 428], fill=110)
    im = tone(G, PAPER if False else SEPIA)
    im = camera(im, 1.18-.18*ease(lt/dur), 140, 300)
    def ov(o):
        titre(o, lt, 'Eux boivent', 'de la *bière*')
        if since(t,'brasserie','privé') > 0: cap(o, 'ET UN PUITS PRIVÉ', since(t,'brasserie','privé'), 1630, (36,66,108))
    return im, ov

# =============== HAMPSTEAD ===============
def collines(t, night=False):
    G = vg((0,60), (250,205), (480,60)); glow(G, 60, 236, 70, 80); d = ImageDraw.Draw(G)
    for base, amp, lum, ph in ((262,22,150,0), (300,28,104,2), (352,26,62,4), (420,18,26,1)):
        pts = [(x, base+math.sin(x*.024+ph)*amp) for x in range(-10, W+20, 6)]
        d.polygon(pts+[(W+10, H), (-10, H)], fill=lum)
        r = random.Random(ph+5)
        for i in range(9):
            x = r.randrange(W); y = base+math.sin(x*.024+ph)*amp; s = 5+r.randrange(6)
            d.rectangle([x-1, y-s, x+1, y+3], fill=max(8, lum-50)); d.ellipse([x-s*.7, y-s*2.4, x+s*.7, y-s*.6], fill=max(8, lum-44))
    return G
def maison(G, x, y, s, lit=True):
    d = ImageDraw.Draw(G); P = lambda dx, dy: (x+dx*s, y+dy*s)
    d.rectangle([*P(-30,-40), *P(30,0)], fill=18); d.polygon([P(-36,-40), P(0,-66), P(36,-40)], fill=10); d.rectangle([*P(14,-66), *P(22,-48)], fill=10)
    for dx in (-22, 8):
        d.rectangle([*P(dx,-32), *P(dx+14,-12)], fill=250 if lit else 30); d.line([*P(dx+7,-32), *P(dx+7,-12)], fill=18)

@plan('veuve')
def v1(t, lt, dur):
    G = collines(t); maison(G, 188, 270, 1.0)
    d = ImageDraw.Draw(G); skyline(G, 448, 51, 12, .1, 46); d = ImageDraw.Draw(G)
    im = tone(G, DUSK); d = ImageDraw.Draw(im)
    lo = since(t,'veuve','loin'); u = ease(lo/1.2) if lo > 0 else 0
    if u > 0:
        pts = [(74,418), (110,388), (96,346), (150,326), (138,292), (186,272)]
        dashed(d, pts, (255,245,235), u, 5, 4, 2)
    d.ellipse([68,412,80,424], fill=(255,80,52)); d.ellipse([182,266,192,276], fill=(255,255,255))
    im = camera(im, 1.0+.08*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'Une femme à', '*Hampstead*')
        if u > 0: o.pix('SOHO', 450, 1662, 5, (255,255,255), lo); o.pix('LOIN DE L\'ÉPIDÉMIE', 640, 720, 5, (255,255,255), lo)
    return im, ov

@plan('veuve', 'elle')
def v2(t, lt, dur):
    out = lt > dur*.55
    G = vg((0,26), (480,16)); d = ImageDraw.Draw(G)
    d.rectangle([40, 130, 230, 400], fill=88 if out else 190, outline=92, width=8)
    if not out: glow(G, 190, 320, 130, 70)
    d = ImageDraw.Draw(G)
    rim(G, lambda dd: (profile(dd, 118, 262, 46), dd.polygon([(58,400), (80,318), (112,300), (146,314), (166,400)], fill=255), dd.ellipse([70,224,112,266], fill=255)), 14, 90 if out else 120, (2, -1))
    d = ImageDraw.Draw(G); d.line([135, 130, 135, 400], fill=24, width=6); d.line([40, 240, 230, 240], fill=24, width=6)
    chandelle(G, 196, 396, t, not out); d = ImageDraw.Draw(G); d.rectangle([20, 400, 250, 414], fill=70)
    for x, y in ((6, 120), (224, 120)): d.polygon([(x, y), (x+40, y), (x+22, y+120), (x+36, y+290), (x, y+300)], fill=34)
    im = tone(G, COLD if out else EMBER)
    im = camera(im, 1.0+.12*ease(lt/dur), 135, 280)
    def ov(o):
        titre(o, lt, 'Elle meurt', '*du même mal*')
    return im, ov

@plan('veuve', 'snow')
def v3(t, lt, dur):
    G = collines(t); d = ImageDraw.Draw(G); d.rectangle([0, 396, W, 480], fill=30); d.line([0, 396, W, 396], fill=120, width=2)
    x = -40+lt*34
    def horse(dd):
        bx = x+120
        dd.ellipse([bx-28, 348, bx+28, 378], fill=255); limb(dd, [(bx+20, 356), (bx+36, 330), (bx+52, 334)], [16, 12]); dd.ellipse([bx+44, 328, bx+60, 342], fill=255)
        for k, ox in enumerate((-22, -12, 14, 24)):
            s = math.sin(t*7+k*1.6); limb(dd, [(bx+ox, 370), (bx+ox+s*7, 386), (bx+ox+s*11, 398-max(0, s)*4)], [7, 5])
        limb(dd, [(bx-26, 356), (bx-40, 376)], [5])
    rim(G, horse, 8, 190, (-1, -2))
    d = ImageDraw.Draw(G); d.line([x+92, 364, x+40, 368], fill=8, width=3); d.rectangle([x-28, 362, x+42, 378], fill=8)
    for i in range(5): d.rectangle([x-22+i*13, 344, x-14+i*13, 362], fill=236, outline=8); d.rectangle([x-20+i*13, 336, x-16+i*13, 344], fill=236, outline=8)
    rim(G, lambda dd: person(dd, x+50, 368, 70, None, 'cap'), 8, 170)
    d = ImageDraw.Draw(G)
    for wx in (x-10, x+24):
        d.ellipse([wx-17, 368, wx+17, 402], outline=6, width=4)
        for j in range(4): an = t*4+j*math.pi/4; d.line([wx-16*math.cos(an), 385-16*math.sin(an), wx+16*math.cos(an), 385+16*math.sin(an)], fill=6)
    motes(G, t, 30, 230, y0=200, y1=360)
    im = tone(G, SEPIA)
    im = camera(im, 1.3, x+80, 340)
    def ov(o):
        titre(o, lt, 'Elle adorait', '*le goût*')
        if since(t,'veuve','broad') > 0: cap(o, 'DE BROAD STREET', since(t,'veuve','broad'), 1620)
    return im, ov

@plan('veuve', 'faisait', -.3)
def v4(t, lt, dur):
    G = vg((0,10), (300,54), (480,8)); glow(G, 135, 260, 160, 80)
    for i in range(5):
        x = 30+i*52; a = lt-i*.18
        if a <= 0: continue
        dy = (1-ease(a/.25))*-60
        solid(G, lambda d: (d.rectangle([x-19, 262+dy, x+19, 402+dy], fill=255), d.ellipse([x-19, 244+dy, x+19, 280+dy], fill=255), d.rectangle([x-7, 198+dy, x+7, 262+dy], fill=255)), 30, 210, 9, (-.9,-.3))
        d = ImageDraw.Draw(G); d.rectangle([x-9, 190+dy, x+9, 202+dy], fill=110); d.rectangle([x-19, 308+dy, x+19, 356+dy], fill=226)
        d.line([x-13, 322+dy, x+13, 322+dy], fill=60, width=2); d.line([x-9, 334+dy, x+9, 334+dy], fill=60); d.line([x-13, 272+dy, x-13, 296+dy], fill=255, width=3)
    d = ImageDraw.Draw(G); d.rectangle([0, 402, W, 416], fill=116); d.rectangle([0, 416, W, 480], fill=30)
    im = tone(G, TEAL)
    def ov(o):
        titre(o, lt, 'Livrée chez elle', '*en bouteilles*')
    return im, ov

# =============== LA POIGNÉE ===============
@plan('poignee')
def p1(t, lt, dur):
    G = vg((0,8), (480,14)); glow(G, 135, 270, 190, 110)
    d = ImageDraw.Draw(G); d.ellipse([52, 168, 218, 400], fill=96, outline=160, width=4); d.ellipse([64, 182, 206, 386], outline=70, width=2)
    d.polygon([(108,256), (164,252), (168,318), (112,322)], fill=232)
    for y in range(264, 312, 8): d.line([118, y, 158, y-2], fill=90)
    for i in range(int(clamp(lt/3)*22)):
        x = 122+(i*23) % 34; y = 264+(i*17) % 46; d.rectangle([x, y, x+2, y+2], fill=20)
    for i, (x, y) in enumerate(((135,146), (40,214), (230,214), (38,344), (232,344), (135,424))):
        d.ellipse([x-30, y-19, x+30, y+19], fill=14, outline=130); d.ellipse([x-12, y-13, x+12, y+13], fill=40, outline=200 if i == 5 else 110)
    im = camera(tone(G, SEPIA), 1.0+.14*ease(lt/dur), 135, 280)
    def ov(o):
        titre(o, lt, 'Le *7 septembre*', size=84)
    return im, ov

@plan('poignee', 'aux', fx=False)
def p2(t, lt, dur):
    G = vg((0,10), (300,44), (480,8)); beam(G, 135, 0, 440, 30, 150, 80)
    for i, (x, f) in enumerate(((46,1), (222,-1), (135,1))):
        rim(G, lambda d: (profile(d, x, 250+(i == 2)*-30, 40, f), d.polygon([(x-58,420), (x-34,306-(i == 2)*30), (x+34,306-(i == 2)*30), (x+58,420)], fill=255)), 14, 196, (-f*2, -1))
    d = ImageDraw.Draw(G); d.rectangle([0, 392, W, 480], fill=26); d.rectangle([0, 392, W, 402], fill=150)
    im = camera(tone(G, EMBER), 1.1-.1*ease(lt/dur), 135, 280)
    def ov(o):
        titre(o, lt, 'Ils *doutent*…', size=90)
    return im, ov

def pompe_plan(t, h, night=False):
    G = vg((0,30), (300,150), (400,80), (480,16)); skyline(G, 400, 61, 40, .06, 130); paves(G, 398, 20, 66)
    pompe(G, 118, 438, 2.0, h, t)
    return G

@plan('poignee', 'mais')
def p3(t, lt, dur):
    off = since(t,'poignee','retirer'); h = 1-ease(off/.8) if off > 0 else 1
    G = pompe_plan(t, h)
    if off <= .1:
        solid(G, lambda d: limb(d, [(300, 390), (232, 306), (162, 270)], [44, 24]), 10, 190, 6)
        solid(G, lambda d: limb(d, [(176, 244), (146, 272), (136, 270)], [10, 8]), 30, 245, 2)
    im = tone(G, DUSK)
    im = camera(im, 1.6-.6*ease(max(0, off)/1.5) if off > 0 else 1.6, 140, 290, 1 if 0 < off < .3 else 0, t)
    def ov(o):
        titre(o, lt, 'Dès le', '*lendemain*', size=90)
        if off > 0: cap(o, 'POIGNÉE RETIRÉE', off, 1620, RED, size=66)
    return im, ov

@plan('poignee', 'plus')
def p4(t, lt, dur):
    G = vg((0,4), (330,42), (480,6)); skyline(G, 396, 61, 18, .03, 130); paves(G, 396, 10, 38)
    lampadaire(G, 40, 440, 190, 90); beam(G, 135, 100, 446, 10, 96, 80); pompe(G, 135, 440, 1.45, 0, t)
    smoke(G, t, 300, 480, 40)
    im = camera(tone(G, COLD), 1.2-.2*ease(lt/dur), 135, 340)
    def ov(o):
        titre(o, lt, 'Plus personne', '*ne peut boire*')
    return im, ov

# =============== LA COURBE ===============
CURVE = [1,1,8,56,143,116,54,46,36,20,28,12,11,5,5,1]     # nouveaux cas du 28 août au 12 septembre (tableau de Snow)
def courbe_img(u, ramp=EMBER):
    G = vg((0,8), (480,16)); d = ImageDraw.Draw(G)
    for y in range(190, 401, 35): d.line([14, y, 256, y], fill=40)
    d.line([14, 400, 256, 400], fill=210, width=2)
    pts = [(20+i*15.4, 400-v*1.45) for i, v in enumerate(CURVE)]
    n = u*(len(pts)-1); line = []
    for i, (x, y) in enumerate(pts):
        if i <= n: line.append((x, y))
    i = int(n)
    if i < len(pts)-1:
        q = n-i; line.append((lerp(pts[i][0], pts[i+1][0], q), lerp(pts[i][1], pts[i+1][1], q)))
    if len(line) > 1:
        d.polygon(line+[(line[-1][0], 399), (line[0][0], 399)], fill=74)
        d.line(line, fill=248, width=3)
        x, y = line[-1]; d.ellipse([x-4, y-4, x+4, y+4], fill=255)
    return tone(G, ramp), pts

@plan('courbe')
def q1(t, lt, dur):
    fa = since(t,'courbe','faux')
    G = vg((0,16), (480,22)); d = ImageDraw.Draw(G)
    solid(G, lambda dd: dd.polygon([(26,150), (246,142), (254,446), (20,452)], fill=255), 150, 236, 6)
    d = ImageDraw.Draw(G); d.rectangle([44, 164, 228, 188], fill=34); d.line([36,198,238,194], fill=40, width=3)
    pompe(G, 90, 350, .9, 0, t, 40, 200); d = ImageDraw.Draw(G); r = random.Random(5)
    for col, x0 in ((0, 138), (1, 36)):
        for y in range(212 if col == 0 else 366, 436, 9):
            x = x0
            while x < x0+(94 if col == 0 else 204):
                w = r.randrange(6, 18); d.line([x, y, x+w, y], fill=92, width=2); x += w+4
    im = tone(G, PAPER)
    im = camera(im, 1.12-.12*ease(lt/1.5), 135, 290, 1 if 0 < fa < .25 else 0, t)
    def ov(o):
        titre(o, lt, 'La légende :', '« tout s\'est *arrêté* »')
        if fa > 0:
            u = ease(fa/.18); s = 230*(1+.8*(1-u)); lay = Image.new('RGBA', (900, 420), (0,0,0,0)); dd = ImageDraw.Draw(lay)
            dd.rectangle([20, 60, 880, 360], outline=(220,30,24,255), width=22); dd.text((450, 212), 'FAUX', font=font(230), fill=(220,30,24,255), anchor='mm')
            lay = lay.rotate(9, Image.NEAREST); k = 1+.6*(1-u); lay = lay.resize((int(900*k), int(420*k)), Image.NEAREST)
            o.im.paste(lay, (int(540-lay.width/2), int(1150-lay.height/2)), lay)
    return im, ov

@plan('courbe', 'lépidémie')
def q2(t, lt, dur):
    im, pts = courbe_img(ease(lt/dur*1.05)*.55)
    def ov(o):
        titre(o, lt, 'L\'épidémie *baissait*', 'déjà')
        o.pix('31 AOUT', 270, 1650, 5, CREAM, lt); o.pix('NOUVEAUX CAS', 790, 640, 4, CREAM, lt)
    return im, ov

@plan('courbe', 'parce', fx=False)
def q3(t, lt, dur):
    im, pts = courbe_img(.55+.45*ease(lt/(dur*.8))); d = ImageDraw.Draw(im)
    x = pts[11][0]; dashed(d, [(x, 200), (x, 398)], (255,255,255), ease(lt/.8), 6, 4, 2)
    for i in range(7):
        xx = 270-((lt*40+i*34) % 290); d2 = d
        G = new(); 
        m = new(); person(ImageDraw.Draw(m), xx, 462, 44, t*7+i, 'top' if i % 2 else 'bonnet', i % 3 == 0, -1)
        a = np.array(im); a[np.array(m) > 127] = (196, 96, 66); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    def ov(o):
        titre(o, lt, 'Les habitants', 'avaient *fui*')
        o.pix('POIGNÉE RETIRÉE', 760, 640, 5, (255,255,255), lt); o.pix('8 SEPT', int(x*4), 1650, 5, CREAM, lt)
    return im, ov

@plan('courbe', 'au')
def q4(t, lt, dur):
    k = since(t,'courbe','six')
    G = vg((0,6), (480,10)); glow(G, 135, 250, 200, 56)
    d = ImageDraw.Draw(G)
    for i in range(616):
        x = 24+(i % 44)*5; y = 342+(i//44)*8; v = 215 if i < 616*ease(lt/2.0) else 30
        d.rectangle([x, y, x+2, y+5], fill=v)
    im = tone(G, EMBER)
    def ov(o):
        titre(o, lt, 'Au total', size=90)
        if k > -.3:
            nombre(o, '+ DE %d' % int(600*ease((k+.3)/1.2)), k+.3, 660, 220)
            cap(o, 'MORTS', since(t,'courbe','personnes'), 920, size=80)
    return im, ov

# =============== LA FOSSE ===============
@plan('source')
def r1(t, lt, dur):
    G = vg((0,10), (480,26)); d = ImageDraw.Draw(G); r = random.Random(3)
    for x in range(-10, W, 34):
        h = r.randrange(150, 260); d.rectangle([x, 410-h, x+30, 410], fill=22)
    glow(G, 176, 330, 120, 150); paves(G, 408, 16, 56)
    rim(G, lambda dd: person(dd, 112+lt*5, 432, 190, t*3, 'top', False, 1, [(96+lt*5, 340), (170+lt*5, 326)]), 6, 170, (2, -1))
    d = ImageDraw.Draw(G); lx = 170+lt*5; d.line([lx, 326, lx, 336], fill=10, width=2); d.rectangle([lx-7, 336, lx+7, 356], fill=250, outline=10, width=2)
    smoke(G, t, 260, 480, 55)
    im = camera(tone(G, SEPIA), 1.0+.18*ease(lt/dur), 150, 320)
    def ov(o):
        titre(o, lt, 'Le plus', '*dérangeant*', size=90)
        if since(t,'source','pasteur') > 0: cap(o, 'UN PASTEUR', since(t,'source','pasteur'), 1595, (110,60,30), size=64, label='IL VEUT PROUVER L\'ERREUR')
    return im, ov

@plan('source', 'remonte')
def r2(t, lt, dur):
    G = vg((0,14), (480,10)); d = ImageDraw.Draw(G)
    for y in range(0, 480, 13):
        for x in range(-12+(y//13 % 2)*15, W, 30): d.rectangle([x, y, x+27, y+11], fill=32, outline=14)
    d.rectangle([60, 180, 210, 390], fill=206, outline=8, width=7); glow(G, 135, 290, 110, 40); d = ImageDraw.Draw(G)
    sway = math.sin(t*1.8)*.12
    d.pieslice([90, 296, 186, 372], 0, 180, fill=18); d.rectangle([90, 318, 186, 336], fill=18); d.pieslice([150, 282, 190, 346], 180, 360, fill=18)
    for sx in (108, 168): d.arc([sx-26+sway*30, 340, sx+26+sway*30, 380], 30, 150, fill=18, width=5)
    d.line([135, 180, 135, 390], fill=8, width=5); d.rectangle([48, 390, 222, 404], fill=90)
    im = camera(tone(G, EMBER), 1.0+.3*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'Jusqu\'à un', '*bébé malade*')
        o.pix('40 BROAD STREET', 540, 1650, 6, CREAM, lt)
    return im, ov

@plan('source', 'sa')
def r3(t, lt, dur):
    G = vg((0,14), (480,20)); glow(G, 135, 280, 200, 90); je = since(t,'source','jeté')
    solid(G, lambda d: d.polygon([(46,312), (224,312), (200,410), (70,410)], fill=255), 20, 150, 12)
    d = ImageDraw.Draw(G); d.ellipse([46, 296, 224, 330], fill=96, outline=190, width=4)
    w = math.sin(t*5)*12
    solid(G, lambda dd: dd.polygon([(92+w,304), (130+w,288), (176+w,300), (180+w,320), (132+w,330), (96+w,322)], fill=255), 130, 250, 6)
    for sd in (-1, 1):
        solid(G, lambda dd: limb(dd, [(135+sd*190, 150), (135+sd*96, 240), (135+sd*40+w, 300)], [40, 22]), 14, 180, 6)
    d = ImageDraw.Draw(G)
    for i in range(14):
        q = (t*.9+i/14) % 1; x = 135+math.sin(i*4.1)*96; d.point((x, 300-math.sin(q*3.14)*40), fill=230)
    d.rectangle([0, 410, W, 420], fill=80)
    im = camera(tone(G, SEPIA), 1.0+.1*ease(lt/dur), 135, 290)
    def ov(o):
        titre(o, lt, 'Sa mère lave', '*ses linges*')
    return im, ov

def coupe(t, lv, leak):
    G = vg((0,40), (190,110), (480,20)); d = ImageDraw.Draw(G)
    skyline(G, 198, 71, 30, .1, 70); d = ImageDraw.Draw(G)
    d.rectangle([0, 196, W, 480], fill=54); d.line([0, 196, W, 196], fill=150, width=3); r = random.Random(8)
    for i in range(480):
        x = r.randrange(W); y = r.randrange(202, H); d.line([x, y, x+3, y], fill=76 if i % 2 else 40)
    pompe(G, 204, 198, .75, 1, t); d = ImageDraw.Draw(G)
    d.rectangle([188, 198, 222, 436], fill=8, outline=150, width=4)
    d.rectangle([24, 262, 118, 340], fill=14, outline=150, width=4)
    d.line([40, 196, 40, 262], fill=130, width=7)
    im = tone(G, SEPIA); d = ImageDraw.Draw(im)
    d.rectangle([192, 356, 218, 432], fill=(70,160,180))
    d.rectangle([28, 336-70*lv, 114, 336], fill=(108,128,42))
    for k in range(5): x = 34+(t*14+k*17) % 70; d.line([x, 336-70*lv+2, x+8, 336-70*lv+2], fill=(190,220,90))
    if leak > 0:
        for i in range(60):
            v = (i/60+t*.2) % 1
            if v <= leak: x = 118+v*76; y = 320+v*66+math.sin(v*11+i)*7; d.ellipse([x-2, y-2, x+2, y+2], fill=(168,214,84))
    if leak >= 1:
        a = np.array(im); sl = a[356:433, 192:219]; m = (np.indices(sl.shape[:2]).sum(0)+int(t*8)) % 5 < 2; sl[m] = (132,160,54); im = Image.fromarray(a)
    return im

@plan('source', 'puis')
def r4(t, lt, dur):
    im = coupe(t, .25+.65*ease(lt/(dur*.8)), 0); d = ImageDraw.Draw(im)
    for k in range(10):
        q = (t*2.2+k/10) % 1; d.rectangle([38, 200+q*(62), 42, 207+q*62], fill=(168,214,84))
    im = camera(im, 1.0+.08*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'L\'eau finit dans', 'une *fosse*')
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1655, 4, CREAM, lt)
    return im, ov

@plan('source', 'fuyait', -.8, fx=False)
def r5(t, lt, dur):
    fu = since(t,'source','fuyait')
    im = coupe(t, .9, ease((fu+.6)/1.8))
    im = camera(im, 1.0+.35*ease(lt/1.2), 150, 320, 1 if 0 < fu < .3 else 0, t)
    def ov(o):
        titre(o, lt, 'Juste à côté', 'du *puits*')
        if fu > 0: cap(o, 'LA FOSSE FUYAIT', fu, 1610, (92,120,30), size=70)
    return im, ov

# =============== FIN ===============
@plan('fin')
def f1(t, lt, dur):
    G = vg((0,16), (300,40), (480,8)); beam(G, 135, 0, 470, 20, 150, 74); d = ImageDraw.Draw(G)
    for x in (28, 242): d.rectangle([x-12, 130, x+12, 400], fill=58, outline=96)
    for i, x in enumerate((66, 135, 204)):
        rim(G, lambda dd: person(dd, x, 374, 170, None, 'top', False, -1 if i == 2 else 1), 8, 180, (-1, -2))
    d = ImageDraw.Draw(G); d.rectangle([10, 334, 260, 480], fill=22); d.rectangle([10, 334, 260, 344], fill=150)
    for i in range(3): d.rectangle([28+i*82, 362, 90+i*82, 448], outline=70, width=3)
    im = camera(tone(G, SEPIA), 1.15-.15*ease(lt/dur), 135, 300)
    def ov(o):
        titre(o, lt, 'Les autorités', '*refusent*', size=90)
    return im, ov

@plan('fin', 'et')
def f2(t, lt, dur):
    out = lt > 1.2
    G = vg((0,14), (340,52), (480,10)); bureau(G, t); beam(G, 112, 120, 398, 14, 84, 70); d = ImageDraw.Draw(G)
    d.rectangle([66, 270, 76, 400], fill=12); d.rectangle([150, 270, 160, 400], fill=12); d.rectangle([66, 270, 160, 290], fill=12)
    for x in (92, 112, 132): d.rectangle([x, 290, x+4, 350], fill=12)
    d.rectangle([60, 366, 170, 378], fill=14)
    d.rectangle([0, 398, W, 480], fill=30); d.rectangle([0, 398, W, 404], fill=110)
    d.ellipse([178, 384, 202, 392], outline=150, width=2); d.ellipse([206, 384, 230, 392], outline=150, width=2)
    chandelle(G, 236, 394, t, not out)
    im = camera(tone(G, COLD), 1.0+.14*ease(lt/dur), 150, 320)
    def ov(o):
        titre(o, lt, 'Snow meurt', 'sans *convaincre*')
    return im, ov

@plan('fin', 'toi')
def f3(t, lt, dur):
    G = vg((0,6), (330,44), (480,6)); beam(G, 135, 0, 440, 16, 120, 80)
    solid(G, lambda d: d.rectangle([-10, 196, 110, 222], fill=255), 40, 250, 8)
    solid(G, lambda d: d.arc([66, 196, 146, 276], 270, 360, fill=255, width=24), 40, 255, 7)
    solid(G, lambda d: d.rectangle([52, 172, 70, 198], fill=255), 40, 245, 4)
    solid(G, lambda d: d.rectangle([34, 160, 90, 174], fill=255), 40, 255, 3)
    motes(G, t, 50, 180)
    im = tone(G, COLD); d = ImageDraw.Draw(im); lv = .06+.76*ease(lt/dur)
    for k in range(24):
        y = 240+k*9
        if y > 432-106*lv: break
        d.line([134+math.sin(t*22+k), y, 134+math.sin(t*22+k+1), y+9], fill=(180,232,246), width=7)
    verre(im, 135, 434, 1.55, lv, t)
    d = ImageDraw.Draw(im); d.line([20, 436, 250, 436], fill=(90,130,160), width=3)
    def ov(o):
        titre(o, lt, 'Et *toi* ?', size=110)
    return im, ov

@plan('fin', 'est-ce')
def f4(t, lt, dur):
    G = vg((0,3), (480,3)); beam(G, 135, 0, 436, 10, 100, 100); d = ImageDraw.Draw(G); d.ellipse([60, 414, 210, 446], fill=40); motes(G, t, 70, 190)
    im = tone(G, COLD); sv = since(t,'fin','sais')
    k = ease(sv/3) if sv > 0 else 0
    verre(im, 135, 430, 2.0, .82, t, mix((86,170,190), (122,148,52), k*.85))
    im = camera(im, 1.0+.12*ease(lt/dur), 135, 340)
    def ov(o):
        titre(o, lt, 'Sais-tu vraiment', '*d\'où elle vient* ?')
    return im, ov

# ---------- miniature ----------
@cover
def miniature(img):
    G = vg((0,8), (200,50), (330,180), (480,14)); glow(G, 135, 300, 140, 80, 1.4, 1)
    skyline(G, 356, 3, 52, .05, 90); paves(G, 354, 16, 60); beam(G, 135, 120, 440, 10, 100, 80); pompe(G, 135, 420, 1.55, 1, 1.3)
    img.paste(tone(G, DUSK)); verre(img, 56, 420, .8, .85, .5, (122,148,52))
    def ov(o):
        o.punch([('LA FONTAINE', 130, False), ('QUI TUAIT', 150, True)], 9, y=330)
        cap(o, 'LONDRES 1854', 9, 1590, size=92)
    return ov

SFX += [('h1', .1, 'Cinematic drum hit, massive', .5), ('s4', max(0, A('soho','bombe')-A('soho','personne')), 'Sub drop, long', .7),
        ('c1', max(0, A('chiffres','56')-A('chiffres')), 'Bar growing', .7), ('c3', max(0, A('chiffres','cinq')-A('chiffres','en')), 'Count-up, medium', .6),
        ('k2', .2, 'Pencil drawing', .7), ('v3', .2, 'Glass slide', .8),
        ('p3', max(0, A('poignee','retirer')-A('poignee','mais')), 'Latch, heavy', .9), ('q1', max(0, A('courbe','faux')-A('courbe')), 'Cinematic slam, big', .5),
        ('r4', .2, 'Splash', .5), ('f3', .1, 'Drips', .7)]
if __name__ == '__main__': main()
