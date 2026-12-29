"""Le piège de Thucydide (géopolitique, histoire). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
from fx import *
lerp = lambda a, b, u: a+(b-a)*u
def since(t, p, w, off=0):
    """Secondes écoulées depuis le mot : ce qui s'affiche suit la voix."""
    return t-A(p, w, off)
def titles(o, t, *seq):
    """(instant, ligne...) : le titre change avec la phrase, l'image reste."""
    cur = [s for s in seq if t >= s[0]] or [seq[0]]
    s = cur[-1]; title(o, max(0, t-s[0])+.01, *s[1:], size=72)
def dark(img, t, floor=None, glow=.6, speed=40, top=(14,32,74)):
    """Salle sombre : faisceau, traînées, sol."""
    vgrad(img, [(0, top), (.55, (7,15,38)), (1, (3,7,18))]); spotlight(img, 108, 40, 108, strength=glow); streaks(img, t, speed=speed)
    d = ImageDraw.Draw(img)
    if floor:
        d.rectangle([0, floor, W, H], fill=(6,12,28)); d.line([0, floor, W, floor], fill=(40,74,140))
        for k in range(-6, 7): d.line([108+k*14, floor, 108+k*44, H], fill=(16,32,66))
    return d
def box(img, shape, ramp=RAMP_BLUE, b=6): shaded(img, shape, ramp, bevel=b)
def rect(img, x0, y0, x1, y1, ramp=RAMP_BLUE, b=5, r=3):
    shaded(img, lambda d: d.rounded_rectangle([x0, y0, x1, y1], r, fill=255), ramp, bevel=b)
def poly(img, pts, ramp=RAMP_BLUE, b=6): shaded(img, lambda d: d.polygon(pts, fill=255), ramp, bevel=b)
def tube(img, a, b, r, ramp=RAMP_BLUE): shaded(img, lambda d: capsule(d, a, b, r), ramp, bevel=max(1.5, r*.7))
def cross(d, x, y, r, col=WHITE, w=3):
    d.line([x-r, y-r, x+r, y+r], fill=col, width=w); d.line([x-r, y+r, x+r, y-r], fill=col, width=w)
import numpy as np
# ---------- décors du sujet ----------
def helmet(img, x, y, s=1.0, ramp=RAMP_BLUE, crest=RAMP_ICE):
    """Casque grec de face ; y = bas du casque."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    poly(img, [P(-30,-62), P(-26,-86), P(-8,-100), P(16,-98), P(34,-80), P(40,-50), P(28,-52), P(20,-76), P(0,-84), P(-18,-74)], crest, 5*s)
    poly(img, [P(-30,0), P(-36,-42), P(-30,-66), P(-14,-80), P(14,-80), P(30,-66), P(36,-42), P(30,0), P(12,6), P(6,-22), P(-6,-22), P(-12,6)], ramp, 12*s)
    d = ImageDraw.Draw(img)
    d.polygon([P(-24,-44), P(-6,-38), P(-6,-30), P(-20,-32)], fill=INK); d.polygon([P(24,-44), P(6,-38), P(6,-30), P(20,-32)], fill=INK)
    d.line([*P(0,-70), *P(0,-28)], fill=(226,240,255), width=max(1, int(2*s)))
def soldier(img, x, y, s=1.0, t=0, rise=1.0):
    d = ImageDraw.Draw(img); person(d, x, y, s, rim=ICE)
    d.line([x+9*s, y+2, x+9*s, y-46*s], fill=ICE, width=1); d.polygon([(x+6*s, y-46*s), (x+9*s, y-54*s), (x+12*s, y-46*s)], fill=WHITE)
    sphere(img, x-4*s, y-16*s, 8*s, RAMP_BLUE)
def trireme(img, x, y, s=1.0, t=0):
    P = lambda dx, dy: (x+dx*s, y+dy*s+math.sin(t*1.8+x)*1.5)
    poly(img, [P(-30,-8), P(26,-8), P(40,-14), P(30,4), P(-24,4), P(-36,-18)], RAMP_BLUE, 4)
    d = ImageDraw.Draw(img); d.line([*P(-2,-8), *P(-2,-44)], fill=ICE, width=1)
    poly(img, [P(-20,-42), P(16,-42), P(12,-18), P(-16,-18)], RAMP_ICE, 5)
    d = ImageDraw.Draw(img)
    for k in range(6): d.line([*P(-20+k*8, 2), *P(-26+k*8+math.sin(t*4)*3, 12)], fill=ICE)
def warship(img, x, y, s=1.0, ramp=RAMP_BLUE):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    poly(img, [P(-44,-10), P(46,-10), P(36,6), P(-38,6)], ramp, 4)
    rect(img, *P(-16,-22), *P(14,-10), RAMP_ICE, 3); rect(img, *P(-6,-34), *P(4,-22), RAMP_DARK, 2)
    d = ImageDraw.Draw(img); d.line([*P(-36,-14), *P(-20,-14)], fill=WHITE); d.line([*P(20,-14), *P(38,-18)], fill=WHITE); d.line([*P(-1,-34), *P(-1,-48)], fill=ICE)
def scales(img, tilt, left, right):
    """Balance ; tilt > 0 : le plateau gauche monte."""
    tube(img, (108, 214), (108, 338), 4, RAMP_ICE); poly(img, [(84,352),(108,330),(132,352)], RAMP_DARK, 5)
    a = tilt*.3; l = (108-64*math.cos(a), 214-64*math.sin(a)); r = (108+64*math.cos(a), 214+64*math.sin(a))
    tube(img, l, r, 3.5, RAMP_ICE); sphere(img, 108, 214, 8, RAMP_ICE)
    for (x, y), fn in ((l, left), (r, right)):
        d = ImageDraw.Draw(img); d.line([x, y, x-22, y+52], fill=ICE); d.line([x, y, x+22, y+52], fill=ICE)
        rect(img, x-26, y+52, x+26, y+59, RAMP_BLUE, 3); fn(img, x, y+52)
def column(img, x, y, h, broken=0.0):
    rect(img, x-12, y-6, x+12, y, RAMP_DARK, 3); top = y-h*(1-.45*broken)
    rect(img, x-8, top, x+8, y-6, RAMP_BLUE, 5)
    d = ImageDraw.Draw(img)
    for k in (-4, 0, 4): d.line([x+k, top+3, x+k, y-9], fill=(20,40,88))
    if broken < .2: rect(img, x-13, top-8, x+13, top, RAMP_ICE, 3)
    else: d.polygon([(x-8,top),(x-2,top-7),(x+2,top-1),(x+8,top-6),(x+8,top+2),(x-8,top+2)], fill=(62,108,188))
def trap(img, x, y, r, open_=1.0):
    """Piège à mâchoires vu de face."""
    h = r*.75*clamp(open_)+4
    for sy in (-1, 1):
        pts = [(x+math.cos(a)*r, y+sy*math.sin(a)*h) for a in np.linspace(0, math.pi, 24)]
        for p, q in zip(pts, pts[1:]): tube(img, p, q, 4, RAMP_ICE)
        for k in range(1, 8):
            px, py = pts[k*3]; poly(img, [(px-5, py), (px+5, py), (px, py-sy*14)], RAMP_ICE, 2)
    for sx in (-1, 1): sphere(img, x+sx*r, y, 9, RAMP_BLUE)
    rect(img, x-20, y-4, x+20, y+4, RAMP_DARK, 3)
def flagdisc(img, x, y, r, stars_, t):
    """Disque « pays » : pas de drapeau exact, juste des étoiles ou des bandes."""
    sphere(img, x, y, r, RAMP_BLUE); d = ImageDraw.Draw(img)
    def star(cx, cy, q):
        d.polygon([(cx+math.sin(k*math.pi/5)*(q if k % 2 == 0 else q*.45), cy-math.cos(k*math.pi/5)*(q if k % 2 == 0 else q*.45)) for k in range(10)], fill=WHITE)
    if stars_ == 'cn':
        star(x-r*.3, y-r*.2, r*.3)
        for dx, dy in ((.15,-.5),(.34,-.28),(.34,0),(.15,.22)): star(x+dx*r, y+dy*r, r*.1)
    else:
        for k in (-1, 1, 3):
            yy = y+k*r*.18; w = math.sqrt(max(0, r*r-(yy-y)**2))*.9; d.line([x-w, yy, x+w, yy], fill=(226,240,255), width=2)
        for i in range(3):
            for j in range(2): star(x-r*.42+i*r*.26, y-r*.46+j*r*.24, r*.09)

GRE = (22.6, 37.9); SPA = (22.43, 37.07); ATH = (23.73, 37.98)
def greece(img, a, dur, fill=(30,62,124), zoom=(46, 54)):
    cam = camlerp((23.2, 38.2, zoom[0]), (23.2, 37.9, zoom[1]), a/dur)
    return draw_map(img, cam, fills={'Greece': fill}), cam

# ---------- scènes ----------
@shot(0)
def hook(img, t, a, dur):
    q = since(t, 'p0', 'question', -.2); pg = since(t, 'p0', 'piege', -.3)
    d = dark(img, t, floor=340, glow=.6, speed=80)
    if pg < 0:
        sh = math.sin(t*20)*1.2 if a < 4 else 0
        flagdisc(img, 56+sh, 270, 40, 'cn', t); flagdisc(img, 160-sh, 270, 40, 'us', t)
        d = ImageDraw.Draw(img); pts = [(108,224),(100,252),(115,268),(102,294),(112,320)]
        d.line(pts, fill=WHITE if int(t*6) % 2 else ICE, width=3)
    else:
        trap(img, 108, 268, 74, 1)
    def ov(o):
        if t < A('p0', 'en', -.2):
            o.punch([('CHINE - USA', 140, False), ('LA GUERRE', 180, True), ('?', 210, False)], a+.5, y=150)
            o.tag('CHINE', full((56, 310)), (260, 1640), a-.6); o.tag('ÉTATS-UNIS', full((160, 310)), (810, 1640), a-.6)
        else:
            titles(o, t, (A('p0', 'en', -.2), "*Mai* 2026"), (q if q < 0 else A('p0', 'question', -.2), "La *question* à Trump"), (A('p0', 'et', -.2), "Un *piège* très ancien"))
            if pg < 0:
                o.card('PÉKIN', 'MAI 2026', 540, 480, since(t, 'p0', 'mai', -.2))
                o.tag('CHINE', full((56, 310)), (260, 1640), 9); o.tag('ÉTATS-UNIS', full((160, 310)), (810, 1640), 9)
            else: o.card('VIEUX DE', '2 400 ANS', 540, 480, since(t, 'p0', '2400', -.2))
    return ov

@shot(A('p1'))
def thucy(img, t, a, dur):
    gr = since(t, 'p1', 'qui', -.2)
    if gr < 0:
        d = dark(img, t, floor=344, glow=.7, speed=20)
        helmet(img, 108, 324, 1.35)
    else:
        d = dark(img, t, floor=None, glow=.4, speed=15)
        rect(img, 26, 190, 160, 356, RAMP_ICE, 5, 4)
        for x in (20, 166): rect(img, x-6, 184, x+6, 362, RAMP_BLUE, 4, 6)
        d = ImageDraw.Draw(img); n = int(min(gr*3.2, 13))
        for k in range(n):
            y = 204+k*11; w = 110 if k % 4 != 3 else 70; d.line([36, y, 36+w, y], fill=(36,70,140), width=2)
        k = min(int(gr*3.2), 12); pen_hand(img, 40+((gr*3.2) % 1)*104, 204+k*11, .85)
    def ov(o):
        titles(o, t, (A('p1'), "*Thucydide*"), (A('p1', 'cest', -.2), "Un *général* grec"), (A('p1', 'qui', -.2), "Il *raconte* la guerre"), (A('p1', 'deux', -.3), "Deux *cités*"))
        o.card('', 'SPARTE', 280, 540, since(t, 'p1', 'sparte', -.2)); o.card('', 'ATHÈNES', 800, 540, since(t, 'p1', 'athenes', -.2))
    return ov

@shot(A('p2'))
def face(img, t, a, dur):
    ath = since(t, 'p2', 'athenes', -.3)
    if ath < 0:
        d, cam = greece(img, a, dur); p = cam(*SPA); pin(d, p[0], p[1], t, WHITE)
        arm = since(t, 'p2', 'armee', -.2)
        rect(img, 20, 300, 196, 372, RAMP_DARK, 8, 8)
        for i in range(6):
            if arm > -.2 and arm-i*.18 > -.2: soldier(img, 40+i*27, 362, 1.25, t)
    else:
        night(img, t, bottom=(40,84,160), ymax=190); ocean(img, t, 262)
        poly(img, [(-10,268),(30,236),(78,268)], RAMP_DARK, 8)
        for k in range(4): column(img, 14+k*13, 250, 30)
        for i, (x, y, key) in enumerate(((170,296,0),(92,322,1),(166,358,2),(52,372,3))):
            u = since(t, 'p2', ('athenes', 'flotte', 'commerce', 'allies')[key], -.3)
            if u > 0: trireme(img, x+(1-ease(u/1.0))*130, y, .7+y/900, t)
    def ov(o):
        titles(o, t, (A('p2'), "*Sparte*, la puissance"), (A('p2', 'athenes', -.3), "*Athènes* monte"))
        if ath < 0: o.card('PUISSANCE INSTALLÉE', 'SPARTE', 540, 470, a-.4)
        else:
            o.pix('FLOTTE', 540, 430, 9, WHITE, since(t, 'p2', 'flotte', -.2)); o.pix('COMMERCE', 540, 540, 9, ICE, since(t, 'p2', 'commerce', -.2)); o.pix('ALLIÉS', 540, 650, 9, WHITE, since(t, 'p2', 'allies', -.2))
    return ov

@shot(A('p3'))
def balance(img, t, a, dur):
    up = since(t, 'p3', 'grandit', -.3); fear = since(t, 'p3', 'peur', -.3); war = since(t, 'p3', 'eclater', -.2)
    d = dark(img, t, floor=352, glow=.55, speed=30)
    tilt = -1+2*ease(up/1.6) if up > 0 else -1
    sh = math.sin(t*26)*2 if fear > 0 else 0
    scales(img, tilt, lambda im, x, y: helmet(im, x, y, .42, RAMP_ICE, RAMP_BLUE), lambda im, x, y: helmet(im, x+sh, y, .5, RAMP_BLUE, RAMP_DARK))
    d = ImageDraw.Draw(img)
    if war > 0:
        for k in range(16):
            an = k/16*6.283; r0 = 14+((war*50+k*7) % 22); d.line([108+math.cos(an)*r0, 214+math.sin(an)*r0, 108+math.cos(an)*(r0+14), 214+math.sin(an)*(r0+14)], fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p3'), "La *vraie cause*"), (A('p3', 'athenes', -.2), "Athènes *grandit*"), (A('p3', 'et', -.2), "Sparte a *peur*"), (A('p3', 'a', -.2), "La *méfiance*"))
        o.pix('ATHÈNES', 220, 1600-0, 6, ICE, a-.4); o.pix('SPARTE', 860, 1600, 6, WHITE, a-.4)
        o.punch([('GUERRE', 220, True)], war, y=520)
    return ov

@shot(A('p4'))
def ruines(img, t, a, dur):
    lose = since(t, 'p4', 'perd', -.3); ep = since(t, 'p4', 'epuisee', -.3); all_ = since(t, 'p4', 'toute', -.3)
    night(img, t, bottom=(26,52,108), ymax=230)
    poly(img, [(-10,330),(60,304),(150,318),(230,300),(230,390),(-10,390)], RAMP_DARK, 14)
    br = (ease(lose/.8) if lose > 0 else 0, ease(ep/.8) if ep > 0 else 0, ease(all_/.8) if all_ > 0 else 0)
    for i, x in enumerate((28, 60, 92, 124, 156, 188)):
        column(img, x, 326+(i % 2)*8, 92, br[0] if i in (0, 3) else br[1] if i in (1, 4) else br[2])
    for x in (44, 140):
        if lose > 0: smoke(ImageDraw.Draw(img), x, 318, t+x, n=10, col=(80,104,160), rise=110, spread=24, size=10)
    def ov(o):
        titles(o, t, (A('p4'), "La guerre *dure*"), (A('p4', 'athenes', -.2), "Athènes *perd*"), (A('p4', 'mais', -.2), "Sparte *épuisée*"), (A('p4', 'au', -.2), "La Grèce *affaiblie*"))
        n = max(1, int(27*clamp(a/max(1.0, A('p4', 'ans', .2)-A('p4')))))
        o.pix(f'ANNÉE {n}', 540, 450, 11, WHITE, 1)
        o.pix('431 - 404 AVANT J.-C.', 540, 560, 5, ICE, a-1.5)
    return ov

@shot(A('p5'))
def harvard(img, t, a, dur):
    d = dark(img, t, floor=350, glow=.6, speed=25)
    hist = since(t, 'p5', 'etudie', -.3)
    rect(img, 24, 326, 192, 340, RAMP_DARK, 3)
    for k in range(6):
        u = clamp((a-k*.45)/.5)
        if u > 0: rect(img, 34+(k % 2)*7, 312-k*13-(1-u)*60, 92+(k % 3)*6, 323-k*13-(1-u)*60, (RAMP_BLUE, RAMP_ICE, RAMP_DARK)[k % 3], 3, 2)
    person(d, 150, 326, 3.4, rim=WHITE)
    if hist > 0:
        u = clamp(hist/2.4); d.line([14, 196, 14+188*u, 196], fill=ICE, width=3)
        for k in range(6):
            if u*5 >= k: sphere(img, 14+k*37.6, 196, 6, RAMP_ICE)
    def ov(o):
        titles(o, t, (A('p5'), "Bien *plus tard*"), (A('p5', 'graham', -.3), "*Graham Allison*"), (A('p5', 'se', -.2), "Ça se *répète* ?"), (A('p5', 'etudie', -.3), "500 ans d'*histoire*"))
        o.card('PROFESSEUR À', 'HARVARD', 540, 470, since(t, 'p5', 'harvard', -.3) if hist < 0 else 0)
        o.pix('1500', 110, 1060, 5, WHITE, hist); o.pix('2000', 970, 1060, 5, WHITE, hist-2.2)
    return ov

def grid16(img, t, shown, war, peace=0.0):
    for i in range(16):
        if shown*16 <= i: continue
        x = 42+(i % 4)*44; y = 190+(i//4)*44; w = i < 12 and war*12 > i
        rect(img, x-19, y-19, x+19, y+19, RAMP_ICE if w else RAMP_BLUE if peace > 0 and i >= 12 else RAMP_DARK, 5, 5)
        d = ImageDraw.Draw(img)
        if w:
            for sx in (-1, 1): d.line([x-10*sx, y+10, x+10*sx, y-10], fill=INK, width=3); d.line([x-10*sx, y+3, x-3*sx, y+10], fill=INK, width=2)
        if peace > 0 and i >= 12 and peace*4 > i-12: d.line([x-9, y, x-2, y+8, x+10, y-8], fill=WHITE, width=4)
@shot(A('p6'))
def seize(img, t, a, dur):
    d = dark(img, t, glow=.45, speed=20)
    seiz = since(t, 'p6', 'seize', -.3); douze = since(t, 'p6', 'douze', -.3)
    grid16(img, t, clamp(seiz/2.2) if seiz > 0 else 0, clamp(douze/1.8) if douze > 0 else 0)
    def ov(o):
        titles(o, t, (A('p6'), "Une puissance qui *monte*"), (A('p6', 'seize', -.3), "*Seize* cas"), (A('p6', 'et', -.2), "Le *résultat*"))
        o.punch([('12 SUR 16', 170, True)], douze, y=430)
        o.card('', 'LA GUERRE', 540, 690, since(t, 'p6', 'guerre', -.3))
    return ov

@shot(A('p7'))
def marine(img, t, a, dur):
    boom = since(t, 'p7', 'tout', -.3); shp = since(t, 'p7', 'construit', -.3); inq = since(t, 'p7', 'inquiete', -.3)
    if shp < 0:
        cam = camlerp((4, 53, 7), (5, 53, 9), a/4.0); d = draw_map(img, cam, atlas=C50, fills={'Germany': (58,122,222), 'United Kingdom': (120,190,255)})
    else:
        night(img, t, bottom=(40,84,160), ymax=180); ocean(img, t, 240)
        for i, (x, y, s) in enumerate(((158,262,.7),(60,292,.85),(150,330,1.0),(62,372,1.1))):
            u = clamp((shp-i*.5)/1.0)
            if u > 0: warship(img, x+(1-ease(u))*170, y, s)
        if boom > 0:
            d = ImageDraw.Draw(img)
            for x in (50, 108, 170): smoke(d, x, 250, t+x, n=10, col=(110,140,200), rise=90, spread=20, size=13)
    def ov(o):
        titles(o, t, (A('p7'), "Au *20e siècle*"), (A('p7', 'construit', -.3), "Des *navires* de guerre"), (A('p7', 'et', -.2), "Londres *s'inquiète*"), (A('p7', 'en', -.2), "*Tout explose*"))
        if shp < 0:
            cam = camlerp((4, 53, 7), (5, 53, 9), a/4.0)
            o.tag('ALLEMAGNE', full(cam(10, 51)), (820, 1400), since(t, 'p7', 'lallemagne', -.3)); o.tag('ROYAUME-UNI', full(cam(-2, 53)), (270, 640), a-.3)
        o.punch([('1914', 260, True)], since(t, 'p7', '1914', -.3), y=420)
    return ov

@shot(A('p8'))
def froide(img, t, a, dur):
    near = since(t, 'p8', 'entre', -.2); cuba = since(t, 'p8', 'surtout', -.3); nev = since(t, 'p8', 'pourtant', -.3)
    if near < 0:
        d = dark(img, t, glow=.45); grid16(img, t, 1, 1, clamp(since(t, 'p8', 'quatre', -.2)/1.6))
    elif cuba < 0:
        d = dark(img, t, floor=344, glow=.55)
        flagdisc(img, 56, 270, 40, 'us', t); sphere(img, 160, 270, 40, RAMP_DARK); d = ImageDraw.Draw(img)
        d.polygon([(160+math.sin(k*math.pi/5)*(20 if k % 2 == 0 else 9), 270-math.cos(k*math.pi/5)*(20 if k % 2 == 0 else 9)) for k in range(10)], fill=WHITE)
    else:
        cam = camlerp((-80, 26, 6), (-81, 23, 11), cuba/2.0); d = draw_map(img, cam, atlas=C50, fills={'Cuba': (226,240,255), 'United States of America': (58,122,222)})
        p = cam(-79, 22); pin(d, p[0], p[1], t, WHITE)
        y = p[1]; stop = clamp(cuba/1.8)
        dashed(d, [(206, y+74), (p[0]+22, y+22)], WHITE, stop, on=5, off=3, width=3, phase=-t*20)
        dashed(d, [(p[0]-8, y-86), (p[0], y-30)], ICE, stop, on=5, off=3, width=3, phase=-t*20)
        if stop >= 1: cross(d, p[0]+17, y+17, 6, ICE, 3)
    def ov(o):
        titles(o, t, (A('p8'), "Mais *4 fois*, non"), (A('p8', 'entre', -.2), "USA et *URSS*"), (A('p8', 'surtout', -.3), "Cuba, *tout près*"), (A('p8', 'pourtant', -.3), "Jamais *face à face*"))
        if near < 0: o.card('GUERRE ÉVITÉE', '4 FOIS', 540, 1600, since(t, 'p8', 'evitee', -.3))
        elif cuba < 0: o.pix('ÉTATS-UNIS', 280, 1600, 5, WHITE, near); o.pix('URSS', 800, 1600, 6, WHITE, near)
        else: o.card('CRISE DE CUBA', '1962', 540, 470, cuba)
        o.card('', 'PAS DE GUERRE DIRECTE', 540, 1600, nev, size=52)
    return ov

@shot(A('p9'))
def chine(img, t, a, dur):
    eco = since(t, 'p9', 'economie', -.3); mar = since(t, 'p9', 'marine', -.3); tw = since(t, 'p9', 'taiwan', -.3)
    if eco >= 0 and mar < 0:
        d = dark(img, t, floor=344, glow=.5)
        for i in range(5):
            u = ease((eco-i*.3)/.8); h = (34+i*27)*u
            if h > 4: rect(img, 34+i*31, 344-h, 58+i*31, 344, RAMP_ICE if i == 4 else RAMP_BLUE, 5, 2)
        d = ImageDraw.Draw(img)
        if eco > 1.0: d.line([30,300, 90,276, 130,250, 180,190], fill=WHITE, width=3); d.polygon([(186,182),(170,188),(182,202)], fill=WHITE)
    elif mar >= 0 and tw < 0:
        night(img, t, bottom=(40,84,160), ymax=180); ocean(img, t, 230)
        for i in range(12):
            u = clamp((mar-i*.14)/.6)
            if u > 0: warship(img, 38+(i % 3)*70+(1-ease(u))*180, 254+(i//3)*40, .48+(i//3)*.07)
    else:
        tz = since(t, 'p9', 'taiwan', -.3)
        cam = camlerp((110, 33, 4.6), (119, 24, 12), tz/1.6 if tz > 0 else 0)
        d = draw_map(img, cam, atlas=C50, fills={'China': (58,122,222), 'Taiwan': (226,240,255)})
        if tz > .8:
            p = cam(121, 23.7); pin(d, p[0], p[1], t, WHITE)
            for k in range(3):
                u = (t*.6+k/3) % 1; r = 8+u*34; d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], outline=mix(WHITE, (30,62,124), u))
    def ov(o):
        titles(o, t, (A('p9'), "Aujourd'hui, la *Chine*"), (A('p9', 'son', -.2), "*2e* économie"), (A('p9', 'sa', -.2), "La marine *la plus grande*"), (A('p9', 'et', -.2), "*Taïwan*"))
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1650, 4, GREY, eco if mar < 0 else 0)
        o.card('EN NOMBRE DE', 'NAVIRES', 540, 470, since(t, 'p9', 'navires', -.3) if tw < 0 else 0)
        o.card('AU CENTRE DES', 'TENSIONS', 540, 470, since(t, 'p9', 'tensions', -.3))
    return ov

@shot(A('p10'))
def debat(img, t, a, dur):
    d = dark(img, t, floor=None, glow=.5, speed=20)
    ex = since(t, 'p10', 'exemples', -.3); ec = since(t, 'p10', 'quaucune', -.3)
    grid16(img, t, 1, 1)
    d = ImageDraw.Draw(img)
    if ex > 0:
        for k, i in enumerate((1, 6, 8, 11, 14)):
            if ex-k*.3 > 0:
                x = 42+(i % 4)*44; y = 190+(i//4)*44; sphere(img, x+9, y-9, 10, RAMP_BLUE); d = ImageDraw.Draw(img)
                d.line([x+9, y-14, x+9, y-8], fill=WHITE, width=2); d.point((x+9, y-4), fill=WHITE)
    for i, x in enumerate((36, 72, 144, 180)):
        if a-i*.3 > .3: person(d, x, 378, 1.1, rim=ICE)
    def ov(o):
        titles(o, t, (A('p10'), "Des historiens *critiquent*"), (A('p10', 'ils', -.2), "Des exemples *choisis* ?"), (A('p10', 'quaucune', -.3), "Rien n'est *écrit*"))
        o.card('UNE IDÉE', 'DÉBATTUE', 540, 480, since(t, 'p10', 'critiquent', -.3) if ec < 0 else 0)
        o.card('AUCUNE GUERRE', "N'EST ÉCRITE", 540, 480, ec)
    return ov

@shot(A('p11'))
def avert(img, t, a, dur):
    warn = since(t, 'p11', 'avertissement', -.3); fear = since(t, 'p11', 'peur', -.3)
    d = dark(img, t, floor=344, glow=.65, speed=30)
    s = 1 if warn < 0 else 1+.12*(1-ease(warn/.4))
    poly(img, [(108, 262-92*s), (108+78*s, 262+48*s), (108-78*s, 262+48*s)], RAMP_ICE, 10)
    poly(img, [(108, 262-66*s), (108+56*s, 262+33*s), (108-56*s, 262+33*s)], RAMP_DARK, 7)
    rect(img, 101, 232, 115, 270, RAMP_ICE, 4, 4); sphere(img, 108, 284, 8, RAMP_ICE)
    d = ImageDraw.Draw(img); person(d, 30, 360, 1.6, rim=ICE); person(d, 186, 360, 1.6, rim=ICE)
    def ov(o):
        titles(o, t, (A('p11'), "Pas une *fatalité*"), (A('p11', 'cest', -.2), "Un *avertissement*"), (A('p11', 'pour', -.2), "Ne pas céder à la *peur*"))
        o.card('SELON ALLISON', 'ÉVITABLE', 540, 480, since(t, 'p11', 'fatalite', -.3))
        o.pix('DIRIGEANTS : GARDER SON CALME', 540, 660, 4, WHITE, fear)
    return ov

@shot(A('p12'))
def fin(img, t, a, dur):
    d = dark(img, t, floor=344, glow=.75, speed=50)
    trap(img, 108, 262, 70, 1-.35*ease(a/dur))
    flagdisc(img, 40, 312, 20, 'cn', t); flagdisc(img, 176, 312, 20, 'us', t)
    def ov(o):
        titles(o, t, (A('p12'), "Et *toi*..."))
        o.card('LE PIÈGE', 'ÉVITÉ ?', 540, 470, since(t, 'p12', 'eviter', -.3))
    return ov

@cover
def couverture(img):
    d = dark(img, 1, floor=346, glow=.8)
    trap(img, 108, 284, 82, 1); flagdisc(img, 72, 284, 22, 'cn', 1); flagdisc(img, 144, 284, 22, 'us', 1)
    return lambda o: title(o, 9, "Le piège de", "*Thucydide*", size=130, y=520)

SFX += [('hook', .1, 'Cinematic drum hit, big', .45), ('thucy', 4.0, 'Pen writing', .7), ('face', .2, 'Swish, medium', .5), ('balance', 5.0, 'Cinematic metal hit, big', .5),
        ('ruines', 2.0, 'Rumble, short', .7), ('seize', 1.5, 'Typing, quick, medium', .5), ('marine', 1.0, 'Riser, 4 s, soft', .4), ('froide', 4.0, 'Alert, soft', .35),
        ('chine', 1.0, 'Fill', .45), ('avert', 1.0, 'Attention, soft', .45)]
if __name__ == '__main__': main()
