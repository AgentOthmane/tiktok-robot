"""La réserve mondiale de graines du Svalbard (géographie, science). python3 pixel_scene.py check | render muet.mp4"""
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
def snow(img, t, n=70, seed=2):
    d = ImageDraw.Draw(img); r = random.Random(seed)
    for i in range(n):
        x = (r.random()*W+math.sin(t+i)*4+t*6) % W; y = (r.random()*H+t*(10+r.random()*18)) % H
        d.point((x, y), fill=WHITE if i % 3 == 0 else (150,200,255))
def aurora(img, t):
    d = ImageDraw.Draw(img)
    for k, col in enumerate(((30,80,150), (50,120,200), (90,170,240))):
        for x in range(0, W, 3):
            y = 96+k*12+math.sin(x/34+t*.5+k)*16; d.line([x, y, x, y+8+6*math.sin(x/11+t+k*2)], fill=col)
def door(img, x, y, s, t, open_=0.0):
    """Porte en béton qui sort de la pente ; y = sol."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    poly(img, [P(-20,0), P(-14,-66), P(12,-74), P(20,0)], RAMP_ICE, 5)
    poly(img, [P(-14,-66), P(12,-74), P(10,-52), P(-13,-48)], RAMP_BLUE, 3)
    d = ImageDraw.Draw(img)
    for k in range(10):
        if (k+int(t*5)) % 3 == 0: d.point(P(-10+k*2, -60+(k % 4)*2), fill=WHITE)
    d.rectangle([*P(-9,-32), *P(9,0)], fill=(10,22,50), outline=INK)
    if open_ > 0: d.rectangle([*P(-9*open_,-32), *P(9*open_,0)], fill=(226,240,255))
    else: d.line([*P(0,-32), *P(0,0)], fill=(60,108,188))
def mountain(img, t, open_=0.0, dx=0):
    night(img, t, bottom=(30,66,134), ymax=200); aurora(img, t)
    poly(img, [(-30,330),(30,226),(62,246),(112,150),(150,214),(176,196),(246,330)], RAMP_DARK, 16)
    poly(img, [(112,150),(90,193),(104,186),(114,198),(126,184),(141,199)], RAMP_ICE, 5)
    poly(img, [(-20,384),(-20,318),(60,300),(130,314),(240,292),(240,384)], RAMP_ICE, 20)
    door(img, 108+dx, 318, 1.15, t, open_); snow(img, t)
def seedbox(img, x, y, s=1.0, ramp=RAMP_BLUE):
    rect(img, x-14*s, y-18*s, x+14*s, y, ramp, 4, 2); d = ImageDraw.Draw(img)
    d.rectangle([x-14*s, y-12*s, x+14*s, y-10*s], fill=(12,26,58)); d.rectangle([x-6*s, y-8*s, x+6*s, y-3*s], fill=(226,240,255))
def wheat(img, x, y, t, s=1.0, grow=1.0):
    d = ImageDraw.Draw(img); h = 70*s*grow; sw = math.sin(t*1.5+x)*3
    d.line([x, y, x+sw, y-h], fill=(90,150,240), width=max(1, int(2*s)))
    for k in range(6):
        if grow*7 > k:
            yy = y-h+k*7*s; xx = x+sw*(1-k/10)
            for sx in (-1, 1): sphere(img, xx+sx*4*s, yy, 3.4*s, RAMP_ICE)
    sphere(img, x+sw, y-h-4*s, 3.4*s*grow, RAMP_ICE)
def sprout(img, x, y, s, t):
    d = ImageDraw.Draw(img); top = (x+math.sin(t*1.4)*2*s, y-40*s); tube(img, (x, y), top, 2.5*s, RAMP_BLUE)
    for sx in (-1, 1):
        poly(img, [top, (top[0]+sx*14*s, top[1]-14*s), (top[0]+sx*30*s, top[1]-10*s), (top[0]+sx*16*s, top[1]+1)], RAMP_ICE, 5)
def cutaway(img, t, depth=1.0, lights=3.0, water=0.0, ice=0.0, fixed=False, boxes=True):
    """Coupe de la montagne : entrée à gauche, tunnel, trois salles à droite."""
    night(img, t, bottom=(30,66,134), ymax=170)
    poly(img, [(-20,384),(-20,300),(34,262),(96,168),(150,140),(196,172),(236,160),(236,384)], RAMP_DARK, 18)
    door(img, 30, 272, .62, t)
    d = ImageDraw.Draw(img); a, b = (38,266), (112,300); u = clamp(depth)
    e = (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
    d.line([a, e], fill=(36,70,140), width=13); d.line([a, e], fill=(9,20,46), width=9)
    if water > 0:
        w = (lerp(a[0], b[0], water*.45), lerp(a[1], b[1], water*.45))
        d.line([(a[0], a[1]+2), (w[0], w[1]+2)], fill=ICE if ice > .5 else (58,122,222), width=5)
        if ice > .5:
            for k in range(5): d.point((lerp(a[0], w[0], k/5), lerp(a[1], w[1], k/5)+1), fill=WHITE)
    if fixed: d.line([a, (lerp(a[0], b[0], .5), lerp(a[1], b[1], .5))], fill=WHITE, width=2)
    if u >= 1:
        for k in range(3):
            y0 = 222+k*42; on = lights > k
            d.line([b, (122, y0+20)], fill=(36,70,140), width=7)
            d.rounded_rectangle([120, y0, 206, y0+38], 4, fill=(30,62,124) if on else (8,16,40), outline=ICE)
            if on: d.line([126, y0+3, 200, y0+3], fill=WHITE)
            if boxes:
                for i in range(6):
                    for j in range(2): seedbox(img, 130+i*13, y0+19+j*16, .42, RAMP_ICE if (i+j+k) % 2 else RAMP_BLUE)
                d = ImageDraw.Draw(img)
    snow(img, t, 30); return ImageDraw.Draw(img)
def aisle(img, t, fill=1.0):
    """Intérieur : rayonnages en perspective."""
    vgrad(img, [(0, (20,44,96)), (.5, (8,18,44)), (1, (3,7,18))]); spotlight(img, 108, 30, 70, strength=.6)
    d = ImageDraw.Draw(img); vx, vy = 108, 212
    for sx in (-1, 1):
        for k in range(-2, 5):
            d.line([vx+sx*16, vy+k*11, vx+sx*140, vy+k*96], fill=(58,108,188), width=2)
        for i in range(5, -1, -1):
            z = .14+.86*(i/5)**1.5; x = vx+sx*(22+96*z)
            d.line([x, vy-z*2*96, x, vy+z*4*42], fill=(36,70,140), width=2)
            for k in range(4):
                if (5-i)*4+k < 24*fill+(0 if sx < 0 else -1):
                    s = .28+z*.95; seedbox(img, x-sx*13*s, vy+(k-1.2)*56*z, s, RAMP_BLUE if (i+k) % 2 else RAMP_DARK)
            d = ImageDraw.Draw(img)
    d.rectangle([vx-12, vy-20, vx+12, vy+40], fill=(226,240,255) if int(t*2) % 7 else (176,206,245))
def bank(img, x, y, t):
    """Banque de graines : bâtiment."""
    poly(img, [(x-64,y-66),(x,y-102),(x+64,y-66)], RAMP_BLUE, 6); rect(img, x-58, y-66, x+58, y, RAMP_DARK, 7)
    d = ImageDraw.Draw(img)
    for i in range(4):
        for j in range(2): d.rectangle([x-46+i*27, y-56+j*26, x-34+i*27, y-40+j*26], fill=(226,240,255) if (i+j) % 3 else (58,122,222))
    d.rectangle([x-8, y-22, x+8, y], fill=(6,11,28), outline=ICE)

SVA = (15.6, 78.2); ALE = (36.9, 36.0); LIB = (35.9, 33.9); MAR = (-6.8, 34.0)

# ---------- scènes ----------
@shot(0)
def hook(img, t, a, dur):
    boom = since(t, 'p0', 'du', -.2)
    mountain(img, t, open_=ease(since(t, 'p0', 'cache', -.2)/1.2))
    if boom > 0:
        r = random.Random(3)
        for i in range(int(60*clamp(boom/3.5))):
            x = 108+(r.random()-.5)*170; y = 372-r.random()*44*clamp(boom/3.5); sphere(img, x, y, 4, RAMP_ICE if i % 2 else RAMP_BLUE)
    def ov(o):
        if t < A('p0', 'du', -.2):
            o.punch([('SOUS LA GLACE', 130, False), ('NOTRE', 150, False), ('SURVIE', 220, True)], a+.5, y=160)
        else:
            titles(o, t, (A('p0', 'du', -.2), "Blé, riz, *maïs*"), (A('p0', 'des', -.2), "Des *graines*"))
            o.card('DES CENTAINES DE', 'MILLIONS', 540, 470, since(t, 'p0', 'centaines', -.2))
    return ov

@shot(A('p1'))
def carte(img, t, a, dur):
    mi = since(t, 'p1', 'a', -.2)
    cam = camlerp((14, 70, 3.0), (15, 74, 3.3), a/max(2.0, dur*.55))
    d = draw_map(img, cam, fills={'Norway': (58,122,222)}, atlas=C50); p = cam(*SVA)
    pin(d, p[0], p[1], t, WHITE)
    u = clamp(mi/1.2)
    if u > 0: dashed(d, [cam(16, 69), p, (p[0], max(122, p[1]-40))], WHITE, u, on=4, off=3, width=2, phase=-t*12)
    def ov(o):
        titles(o, t, (A('p1'), "Le *Svalbard*"), (A('p1', 'a', -.2), "Vers le *pôle Nord*"), (A('p1', 'cest', -.2), "La *réserve mondiale*"))
        o.tag('SVALBARD', full(p), (300, p[1]*5+40), since(t, 'p1', 'svalbard', -.2))
        o.tag('NORVÈGE', full(cam(12, 65)), (260, 1500), since(t, 'p1', 'norvege', -.2))
        o.pix('PÔLE NORD', 760, 620, 4, ICE, mi-.6)
        o.card('OUVERTE EN', '2008', 540, 470, since(t, 'p1', '2008', -.2))
    return ov

@shot(A('p2'))
def porte(img, t, a, dur):
    der = since(t, 'p2', 'derriere', -.2)
    if der < 0:
        mountain(img, t)
        d = ImageDraw.Draw(img); person(d, 70, 326, 1.2, rim=ICE)
    else:
        cutaway(img, t, depth=der/max(1.0, A('p2', '130', .3)-A('p2', 'derriere')), lights=0, boxes=False)
    def ov(o):
        titles(o, t, (A('p2'), "De *l'extérieur*..."), (A('p2', 'derriere', -.2), "*Derrière* la porte"))
        o.card('JUSTE UNE', 'PORTE', 540, 470, since(t, 'p2', 'porte', -.2) if der < 0 else 0)
        n = int(130*clamp(der/max(1.0, A('p2', '130', .3)-A('p2', 'derriere'))))
        if der > 0:
            o.pix(f'{n} M', 540, 480, 13, WHITE, 1)
            o.pix('DANS LA MONTAGNE', 540, 590, 5, ICE, since(t, 'p2', 'metres', -.2))
            o.pix('SCHÉMA SIMPLIFIÉ', 270, 760, 3, GREY, der)
    return ov

@shot(A('p3'))
def salles(img, t, a, dur):
    stop = since(t, 'p3', 'machines', -.2); cold = since(t, 'p3', 'moins', -.2)
    lights = 0 if stop > .4 else clamp(a/1.6)*3.2
    d = cutaway(img, t, lights=lights)
    x = 70; rect(img, x-7, 276, x+7, 338, RAMP_ICE, 3, 6); sphere(img, x, 338, 11, RAMP_BLUE); d = ImageDraw.Draw(img)
    lvl = lerp(284, 322, ease(cold/1.2)) if cold > 0 else 284
    d.rectangle([x-2, lvl, x+2, 334], fill=(36,110,240))
    if stop > 0:
        r = random.Random(6)
        for i in range(int(22*clamp(since(t, 'p3', 'sol', -.2)/1.5))):
            px, py = 118+r.random()*92, 224+r.random()*150
            for k in range(3):
                an = k*1.047; d.line([px-math.cos(an)*4, py-math.sin(an)*4, px+math.cos(an)*4, py+math.sin(an)*4], fill=WHITE)
    def ov(o):
        titles(o, t, (A('p3'), "*Trois* grandes salles"), (A('p3', 'il', -.2), "Il y fait *froid*"), (A('p3', 'et', -.2), "Et en cas de *panne* ?"))
        o.card('TEMPÉRATURE', '-18 °C', 540, 470, cold if stop < 0 else 0)
        o.card('', 'MACHINES À L\'ARRÊT', 540, 440, stop, size=50)
        o.card('LE SOL GELÉ', 'GARDE LE FROID', 540, 590, since(t, 'p3', 'sol', -.2), size=50)
        o.pix('SCHÉMA SIMPLIFIÉ', 270, 760, 3, GREY, a-.3)
    return ov

@shot(A('p4'))
def rayons(img, t, a, dur):
    aisle(img, t, clamp(a/max(2.0, A('p4', 'et', -.2)-A('p4'))))
    place = since(t, 'p4', 'reste', -.2)
    def ov(o):
        titles(o, t, (A('p4'), "*Aujourd'hui*"), (A('p4', 'venus', -.2), "Presque *tous les pays*"), (A('p4', 'et', -.2), "Et il reste *de la place*"))
        n = int(1400000*ease(a/max(1.0, A('p4', 'million', .2)-A('p4'))))
        o.pix(f'{n:,}'.replace(',', ' '), 540, 440, 11, WHITE, 1)
        o.pix("ÉCHANTILLONS DE GRAINES", 540, 540, 5, ICE, since(t, 'p4', 'dechantillons', -.3))
        if place > 0:
            x0, y0 = 140, 1560; o.d.rectangle([x0, y0, x0+800, y0+60], outline=WHITE+(255,), width=6, fill=(5,8,18,230))
            o.d.rectangle([x0+8, y0+8, x0+8+784*.31*ease(place/.8), y0+52], fill=ICE+(255,))
            o.pix('PLACE TOTALE : 4,5 MILLIONS', 540, 1650, 4, WHITE, place-.3)
    return ov

@shot(A('p5'))
def danger(img, t, a, dur):
    burn = since(t, 'p5', 'bruler', -.2); flood = since(t, 'p5', 'inondees', -.2); war = since(t, 'p5', 'guerre', -.3)
    d = dark(img, t, glow=.5, speed=25)
    d.rectangle([0, 330, W, H], fill=(6,12,28))
    bank(img, 108, 334, t)
    d = ImageDraw.Draw(img)
    if burn > 0 and flood < 0:
        for x in (60, 92, 132, 164):
            for i in range(6):
                u = (t*1.3+i/6+x*.13) % 1; sphere(img, x+math.sin(t*7+i)*4, 280-u*62, 9*(1-u)+2, RAMP_ICE if i % 2 else RAMP_BLUE)
        d = ImageDraw.Draw(img); smoke(d, 120, 220, t, n=9, rise=90, spread=30, size=10)
    if flood > 0:
        h = 52*ease(flood/.9) if war < 0 else 52*(1-clamp(war/.6))
        if h > 1:
            pts = [(x, 336-h+math.sin(x/9+t*4)*3) for x in range(0, W+6, 6)]
            d.polygon(pts+[(W,H),(0,H)], fill=(36,86,170)); d.line(pts, fill=WHITE)
    if war > 0:
        d = ImageDraw.Draw(img)
        for pts in (((70,268),(84,290),(76,306),(90,334)), ((140,270),(128,292),(142,310),(132,334))): d.line(pts, fill=INK, width=4)
        for x in (78, 138): smoke(d, x, 268, t+x, n=10, col=(90,110,160), rise=100, spread=22, size=11)
    def ov(o):
        titles(o, t, (A('p5'), "Mais *pourquoi* ?"), (A('p5', 'parce', -.2), "Des *banques de graines*"), (A('p5', 'bruler', -.2), "Le *feu*"), (A('p5', 'etre', -.2), "L'eau"), (A('p5', 'ou', -.2), "La *guerre*"))
        o.card('CHAQUE PAYS A', 'SES RÉSERVES', 540, 470, since(t, 'p5', 'chaque', -.2) if burn < 0 else 0)
    return ov

@shot(A('p6'))
def coffre(img, t, a, dur):
    bk = since(t, 'p6', 'ca', -.2)
    if bk < 0:
        cam = camlerp((10, 38, .85), (14, 46, 1.0), a/3.0); d = draw_map(img, cam, atlas=C50); p = cam(*SVA)
        for k, ll in enumerate(((-99,19), (-77,-12), (37,-1), (78,20), (105,34), (-90,15), (8,9))):
            u = clamp((a-.2-k*.25)/1.6)
            if u <= 0: continue
            q = cam(*ll); m = ((p[0]+q[0])/2, (p[1]+q[1])/2-26)
            dashed(d, [q, m, p], ICE if k % 2 else WHITE, u, on=4, off=3, width=2)
            x, y = (lerp(q[0], m[0], u*2), lerp(q[1], m[1], u*2)) if u < .5 else (lerp(m[0], p[0], u*2-1), lerp(m[1], p[1], u*2-1))
            seedbox(img, x, y, .42); d = ImageDraw.Draw(img)
    else:
        d = dark(img, t, floor=346, glow=.7, speed=25)
        box(img, lambda d: d.ellipse([28, 170, 188, 330], fill=255), RAMP_BLUE, 14)
        box(img, lambda d: d.ellipse([46, 188, 170, 312], fill=255), RAMP_DARK, 9)
        d = ImageDraw.Draw(img); an = ease((bk-.3)/1.4)*4.7
        for k in range(4):
            b = an+k*1.571; tube(img, (108, 250), (108+math.cos(b)*46, 250+math.sin(b)*46), 4, RAMP_ICE); sphere(img, 108+math.cos(b)*46, 250+math.sin(b)*46, 7, RAMP_ICE)
        sphere(img, 108, 250, 15, RAMP_ICE)
        for i, x in enumerate((60, 108, 156)):
            if since(t, 'p6', 'boites', -.2)-i*.3 > 0: seedbox(img, x, 370, 1.2)
    def ov(o):
        titles(o, t, (A('p6'), "Ils envoient un *double*"), (A('p6', 'ca', -.2), "Comme un *coffre*"), (A('p6', 'les', -.2), "Ça reste *à eux*"))
        o.card('LE PAYS QUI DÉPOSE', 'RESTE PROPRIÉTAIRE', 540, 460, since(t, 'p6', 'restent', -.2), size=54)
    return ov

@shot(A('p7'))
def alep(img, t, a, dur):
    syr = since(t, 'p7', 'en', -.2); ble = since(t, 'p7', 'ble', -.3)
    if ble < 0:
        cam = camlerp((24, 38, 3.2), (37.4, 35.4, 13), syr/2.0 if syr > 0 else 0)
        d = draw_map(img, cam, fills={'Syria': (58,122,222)}); p = cam(*ALE)
        if syr > 1.0: pin(d, p[0], p[1], t, WHITE)
    else:
        d = dark(img, t, floor=344, glow=.7, speed=20)
        for x, key in ((48, 'ble'), (108, 'dorge'), (168, 'lentilles')):
            g = since(t, 'p7', key, -.3)
            if g <= 0: continue
            if key == 'lentilles':
                wheat(img, x, 344, t, .7, clamp(g/.8))
                for i in range(7): sphere(img, x-18+i*6, 338-(i % 2)*6, 7*clamp((g-i*.08)/.3)+.5, RAMP_BLUE)
            else: wheat(img, x, 344, t, 1.5 if key == 'ble' else 1.25, clamp(g/.8))
    def ov(o):
        titles(o, t, (A('p7'), "Un jour, il faut *l'ouvrir*"), (A('p7', 'en', -.2), "En *Syrie*"), (A('p7', 'ble', -.3), "Des graines *précieuses*"))
        if ble < 0:
            o.punch([('LE COFFRE', 120, False), ("S'OUVRE", 170, True)], since(t, 'p7', 'ouvrir', -.2) if syr < 0 else 0, y=1350)
            if syr > 1.2: o.tag('ALEP', full(cam(*ALE)), (760, 640), syr-1.2)
        o.pix('BLÉ', 240, 620, 8, WHITE, ble); o.pix('ORGE', 540, 700, 8, WHITE, since(t, 'p7', 'dorge', -.2)); o.pix('LENTILLES', 830, 800, 6, WHITE, since(t, 'p7', 'lentilles', -.2))
    return ov

@shot(A('p8'))
def sortie(img, t, a, dur):
    out = since(t, 'p8', 'des', -.2)
    mountain(img, t, open_=ease(out/.8) if out > 0 else 0, dx=0)
    d = ImageDraw.Draw(img)
    if out > 0:
        for i in range(5):
            u = clamp((out-.5-i*.55)/1.8)
            if u <= 0: continue
            x = 108+u*(70-i*30); y = 320+u*(44-(i % 2)*16); person(d, x+17, y, 1.1, step=math.sin(t*8+i), rim=ICE); seedbox(img, x, y-10, .8); d = ImageDraw.Draw(img)
    def ov(o):
        titles(o, t, (A('p8'), "La *guerre*"), (A('p8', 'en', -.2), "*2015*"), (A('p8', 'des', -.2), "Des boîtes *ressortent*"))
        o.card('LES SCIENTIFIQUES', 'BLOQUÉS', 540, 470, since(t, 'p8', 'ne', -.2) if out < 0 and since(t, 'p8', 'en') < 0 else 0)
        o.punch([('1re FOIS', 190, True)], since(t, 'p8', 'premiere', -.2), y=400)
    return ov

@shot(A('p9'))
def replante(img, t, a, dur):
    pl = since(t, 'p9', 'ou', -.3); back = since(t, 'p9', 'et', -.2)
    if pl < 0 or back > 1.0:
        cam = camlerp((14, 52, 1.9), (16, 55, 2.0), a/dur); d = draw_map(img, cam, atlas=C50, fills={'Lebanon': (226,240,255), 'Morocco': (58,122,222), 'Syria': (30,62,124)})
        p = cam(*SVA)
        for ll in (LIB, MAR):
            q = cam(*ll); m = ((p[0]+q[0])/2+(14 if ll == LIB else -14), (p[1]+q[1])/2)
            pts = [p, m, q] if back < 0 else [q, m, p]
            u = clamp(a/1.8) if back < 0 else clamp((back-1.0)/1.8)
            dashed(d, pts, WHITE, u, on=5, off=3, width=2)
            x, y = (lerp(pts[0][0], m[0], u*2), lerp(pts[0][1], m[1], u*2)) if u < .5 else (lerp(m[0], pts[2][0], u*2-1), lerp(m[1], pts[2][1], u*2-1))
            seedbox(img, x, y, .55); d = ImageDraw.Draw(img)
    else:
        night(img, t, bottom=(60,110,190), ymax=170); sphere(img, 172, 168, 17, RAMP_ICE)
        poly(img, [(0,250),(70,228),(140,246),(216,230),(216,384),(0,384)], RAMP_DARK, 14)
        d = ImageDraw.Draw(img)
        for k in range(-7, 8): d.line([108+k*9, 252, 108+k*44, H], fill=(36,70,140), width=2)
        for j, y in enumerate((284, 320, 362)):
            for i in range(5):
                sprout(img, 24+i*42+(j % 2)*14, y, (.3+j*.12)*ease((pl+(back if back > 0 else 0)*.3-i*.15-j*.2)/1.0)+.02, t+i)
    def ov(o):
        titles(o, t, (A('p9'), "Liban et *Maroc*"), (A('p9', 'ou', -.2), "On les *plante*"), (A('p9', 'et', -.2), "Puis elles *reviennent*"))
        if pl < 0:
            cam2 = camlerp((14, 52, 1.9), (16, 55, 2.0), a/dur)
            o.tag('LIBAN', full(cam2(*LIB)), (860, 1600), since(t, 'p9', 'liban', -.2)); o.tag('MAROC', full(cam2(*MAR)), (240, 1620), since(t, 'p9', 'maroc', -.2))
        o.card('DEUX ANS PLUS TARD', 'DE RETOUR', 540, 470, since(t, 'p9', 'nouvelles', -.2))
    return ov

@shot(A('p10'))
def alerte(img, t, a, dur):
    w = since(t, 'p10', 'de', -.2); g = since(t, 'p10', 'puis', -.2)
    cutaway(img, t, water=clamp(w/1.6), ice=clamp(g/.5))
    d = ImageDraw.Draw(img)
    hot = since(t, 'p10', 'chaleur', -.3)
    if hot > 0 and g < 0:
        sphere(img, 48, 172, 17, RAMP_ICE); d = ImageDraw.Draw(img)
        for k in range(10):
            an = k/10*6.283+t; d.line([48+math.cos(an)*22, 172+math.sin(an)*22, 48+math.cos(an)*30, 172+math.sin(an)*30], fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p10'), "Une *alerte*"), (A('p10', 'quavec', -.3), "La *chaleur*"), (A('p10', 'de', -.2), "De *l'eau* dans le tunnel"), (A('p10', 'puis', -.2), "Elle *gèle*"))
        o.card('ON L\'APPREND EN', '2017', 540, 470, since(t, 'p10', '2017', -.2) if hot < 0 else 0)
        o.pix('SCHÉMA SIMPLIFIÉ', 270, 760, 3, GREY, a-.3)
    return ov

@shot(A('p11'))
def repare(img, t, a, dur):
    fx_ = since(t, 'p11', 'norvege', -.2)
    cutaway(img, t, water=1-clamp(fx_/1.0) if fx_ > 0 else 1, ice=1, fixed=fx_ > 1.0)
    d = ImageDraw.Draw(img)
    if fx_ > 0 and fx_ < 3: person(d, 62, 290, .8, rim=WHITE)
    ok = since(t, 'p11', 'touchees', -.2)
    if ok > 0:
        d.line([138,180,152,196,184,160], fill=WHITE, width=int(7*pop(ok/.35)))
    def ov(o):
        titles(o, t, (A('p11'), "Graines *intactes*"), (A('p11', 'depuis', -.2), "Une entrée *refaite*"))
        o.card('MAINTENANT', 'ÉTANCHE', 540, 470, since(t, 'p11', 'etanche', -.3))
        o.pix('SCHÉMA SIMPLIFIÉ', 270, 760, 3, GREY, a-.3)
    return ov

@shot(A('p12'))
def fin(img, t, a, dur):
    d = dark(img, t, floor=344, glow=.85, speed=30)
    poly(img, [(56,346),(84,326),(108,322),(134,328),(160,346)], RAMP_DARK, 6)
    sprout(img, 108, 326, 1.2+.8*ease(a/dur), t); snow(img, t, 40)
    def ov(o):
        titles(o, t, (A('p12'), "Et *toi*..."))
        o.card('UNE SEULE PLANTE', 'LAQUELLE ?', 540, 470, since(t, 'p12', 'choisirais', -.3))
    return ov

@cover
def couverture(img):
    mountain(img, 1, open_=1)
    return lambda o: title(o, 9, "La réserve", "*de graines*", size=130, y=480)

SFX += [('hook', 1.6, 'Shop door bell', 0), ('hook', .1, 'Cinematic metal hit, big', .45), ('carte', .1, 'Whoosh, slow and soft', .5),
        ('salles', .2, 'Switch, heavy', .6), ('rayons', .2, 'Riser, 4 s, soft', .35), ('danger', 1.0, 'Rumble, medium', .7), ('coffre', 3.0, 'Lock, heavy', .7),
        ('alep', 4.0, 'Shimmer, short, soft', .35), ('sortie', 2.0, 'Latch, heavy', .7), ('alerte', 3.5, 'Drips', .8), ('repare', 2.0, 'Success, soft', .4)]
SFX[:] = [s for s in SFX if s[3] > 0]
if __name__ == '__main__': main()
