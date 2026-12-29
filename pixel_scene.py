"""Le chat de Schrödinger (science). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
import numpy as np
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
# ---------- décors du sujet ----------
def cat(img, x, y, s=1.0, t=0, ramp=RAMP_BLUE, eyes=True):
    """Chat assis ; y = sol."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    sw = math.sin(t*2.2)*6
    tube(img, P(12, -6), P(30, -10), 4*s, ramp); tube(img, P(30, -10), P(33+sw*.5, -34), 3.5*s, ramp)
    box(img, lambda d: d.ellipse([*P(-18, -40), *P(18, 4)], fill=255), ramp, 9*s)
    for sx in (-1, 1): poly(img, [P(sx*17, -50), P(sx*16, -76), P(sx*3, -62)], ramp, 3)
    box(img, lambda d: d.ellipse([*P(-19, -68), *P(19, -34)], fill=255), ramp, 9*s)
    for sx in (-1, 1): tube(img, P(sx*7, -12), P(sx*8, 1), 4*s, ramp)
    d = ImageDraw.Draw(img)
    if eyes:
        blink = (t % 3.1) < .14
        for sx in (-1, 1):
            if blink: d.line([*P(sx*11, -52), *P(sx*4, -52)], fill=WHITE)
            else:
                d.ellipse([*P(sx*7.5-4, -56), *P(sx*7.5+4, -49)], fill=WHITE); d.line([*P(sx*7.5, -56), *P(sx*7.5, -49)], fill=INK, width=max(1, int(2*s)))
    d.polygon([P(-3, -46), P(3, -46), P(0, -43)], fill=ICE)
    for sx in (-1, 1):
        for k in (-1, 1): d.line([*P(sx*6, -43), *P(sx*27, -44+k*4)], fill=(150,200,255))
def ghost(img, x, y, s, t, alpha=.55):
    """Le même chat en double, effacé : l'autre état (jamais montré mort)."""
    base = img.copy(); cat(base, x, y, s, t, RAMP_ICE, eyes=False); img.paste(Image.blend(img, base, clamp(alpha)))
def atom(img, x, y, r, t, orbit=True):
    cluster(img, x, y, r, ball=max(3, r*.45), seed=4)
    if orbit:
        d = ImageDraw.Draw(img)
        for k in range(3):
            an = k*1.047; pts = []
            for i in range(41):
                u = i/40*6.283; a, b = math.cos(u)*r*2.6, math.sin(u)*r*.9
                pts.append((x+a*math.cos(an)-b*math.sin(an), y+a*math.sin(an)+b*math.cos(an)))
            d.line(pts, fill=(58,122,222))
            px, py = pts[int((t*26+k*13) % 40)]; sphere(img, px, py, max(2, r*.22), RAMP_ICE); d = ImageDraw.Draw(img)
def steelbox(img, x0, y0, x1, y1, open_=True, ajar=0.0):
    """Boîte vue de face ; open_ : intérieur visible."""
    rect(img, x0-6, y0-6, x1+6, y1+8, RAMP_DARK, 6, 5)
    d = ImageDraw.Draw(img)
    if open_:
        d.rectangle([x0, y0, x1, y1], fill=(9,20,46))
        for k in range(1, 6): d.line([x0+(x1-x0)*k/6, y0, x0+(x1-x0)*k/6, y1], fill=(16,34,72))
        d.line([x0, y1-18, x1, y1-18], fill=(52,96,180)); d.rectangle([x0, y1-17, x1, y1], fill=(12,26,58))
    else:
        rect(img, x0, y0, x1, y1, RAMP_BLUE, 9, 4); d = ImageDraw.Draw(img)
        for px in (x0+7, x1-7):
            for py in (y0+7, y1-7): sphere(img, px, py, 3, RAMP_ICE)
    d = ImageDraw.Draw(img)
    if ajar > 0:
        h = 22*ajar
        d.polygon([(x0+8, y0-6), (x1-8, y0-6), (x1+20, y0-6-h*3), (x0-20, y0-6-h*3)], fill=mix((12,26,58), (150,200,255), .5*ajar))
    rect(img, x0-10, y0-16-30*ajar, x1+10, y0-4-30*ajar, RAMP_BLUE, 4, 3)
def detector(img, x, y, on, t):
    rect(img, x-14, y-22, x+14, y, RAMP_DARK, 4); d = ImageDraw.Draw(img)
    d.ellipse([x-8, y-17, x+8, y-5], fill=(226,240,255) if on and int(t*8) % 2 == 0 else (10,22,50), outline=ICE)
    if on:
        for r in (16, 23): d.arc([x-r, y-11-r, x+r, y-11+r], 200, 340, fill=WHITE)
def hammer(img, x, y, fall):
    """(x, y) = axe ; fall 0 -> levé, 1 -> abattu."""
    an = math.radians(lerp(-95, -8, ease(fall))); hx, hy = x+math.cos(an)*30, y+math.sin(an)*30
    tube(img, (x, y), (hx, hy), 2.5, RAMP_ICE); nx, ny = -math.sin(an), math.cos(an)
    tube(img, (hx-nx*8, hy-ny*8), (hx+nx*8, hy+ny*8), 5, RAMP_BLUE); sphere(img, x, y, 3.5, RAMP_DARK)
def flask(img, x, y, broken, t):
    if broken <= 0:
        poly(img, [(x-4,y-26),(x+4,y-26),(x+4,y-16),(x+11,y),(x-11,y),(x-4,y-16)], RAMP_ICE, 3)
        d = ImageDraw.Draw(img); d.rectangle([x-5, y-29, x+5, y-26], fill=(36,70,140)); d.polygon([(x-7,y-8),(x+7,y-8),(x+9,y-2),(x-9,y-2)], fill=(58,122,222))
    else:
        d = ImageDraw.Draw(img); r = random.Random(7)
        for i in range(12):
            a = x+(r.random()-.5)*34; d.polygon([(a,y),(a+3,y-5-r.random()*5),(a+6,y)], fill=ICE if i % 2 else (58,122,222))
        smoke(d, x, y-6, t, n=10, col=(120,170,236), rise=56*clamp(broken), spread=10, size=7)

# ---------- scènes ----------
@shot(0)
def hook(img, t, a, dur):
    d = dark(img, t, floor=338, glow=.75, speed=70)
    steelbox(img, 40, 222, 176, 330, open_=True)
    alive = since(t, 'p0', 'vivant', -.2)
    split = since(t, 'p0', 'mort', -.2)
    u = ease(split/.6) if split > 0 else 0
    if u > 0: ghost(img, 108+34*u, 322, 1.25, t, .5*u)
    cat(img, 108-30*u, 322, 1.25, t)
    def ov(o):
        if t < A('p0', 'ce', -.2):
            o.punch([('UN CHAT', 150, False), ('MORT', 230, True), ('ET VIVANT', 140, False)], a+.5, y=170)
        else:
            titles(o, t, (A('p0', 'ce', -.2), "Pas une *blague*"), (A('p0', 'idees', -.4), "Une idée *célèbre*"))
            o.card('TOUTE LA', 'PHYSIQUE', 540, 470, since(t, 'p0', 'physique', -.2))
    return ov

@shot(A('p1'))
def atomes(img, t, a, dur):
    d = dark(img, t, glow=.55)
    z = since(t, 'p1', 'atomes', -.3)
    atom(img, 108, 250, 17+5*ease(z/.8 if z > 0 else 0), t)
    reg = since(t, 'p1', 'suivent', -.2)
    if reg > 0:
        for i, (x, y) in enumerate(((34,160),(184,176),(40,330),(176,338))):
            if reg-i*.25 > 0: atom(img, x+math.sin(t*2+i)*4, y+math.cos(t*1.7+i)*5, 6, t+i)
    def ov(o):
        titles(o, t, (A('p1'), "Tout commence en *1935*"), (A('p1', 'des', -.2), "Le monde des *atomes*"), (A('p1', 'suivent', -.2), "Des règles *étranges*"))
        if z < 0: o.punch([('1935', 260, True)], a-.3, y=420)
    return ov

@shot(A('p2'))
def deux(img, t, a, dur):
    d = dark(img, t, floor=334, glow=.5)
    two = since(t, 'p2', 'deux', -.3); mes = since(t, 'p2', 'mesure', -.4); pick = since(t, 'p2', 'choisit', -.2)
    u = ease(two/.8) if two > 0 else 0; v = ease(pick/.5) if pick > 0 else 0
    xl, xr = 108-48*u, 108+48*u
    if v > 0: xl = lerp(xl, 108, v)
    if v < 1:
        base = img.copy(); sphere(base, xr, 252+math.sin(t*3+2)*5*u, 26, RAMP_ICE); img.paste(Image.blend(img, base, (1-v)*(1 if u < .2 else .5+.4*abs(math.sin(t*4)))))
    base = img.copy(); sphere(base, xl, 252+math.sin(t*3)*5*u*(1-v), 26+4*v, RAMP_BLUE); img.paste(Image.blend(img, base, 1 if u < .2 or v > .5 else .55+.45*abs(math.cos(t*4))))
    d = ImageDraw.Draw(img)
    if mes > 0:
        y = lerp(130, 172, ease(mes/.6))
        d.ellipse([78, y-16, 138, y+16], fill=(226,240,255), outline=INK, width=2); sphere(img, 108+(math.sin(t*2)*6 if pick < 0 else 0), y, 12, RAMP_BLUE); d = ImageDraw.Draw(img)
        d.ellipse([104, y-5, 110, y+1], fill=WHITE)
        for k in range(9): d.line([108+(k-4)*4, y+18, 108+(k-4)*13, y+52], fill=(90,150,240))
    def ov(o):
        titles(o, t, (A('p2'), "Une *particule*"), (A('p2', 'deux', -.3), "*Deux états* en même temps"), (A('p2', 'mesure', -.4), "On la *mesure*..."), (A('p2', 'choisit', -.2), "Elle *choisit*"))
        o.card('ÉTAT', 'A', 230, 1560, two if pick < 0 else 0); o.card('ÉTAT', 'B', 850, 1560, two-.3 if pick < 0 else 0)
        o.card('UN SEUL', 'RÉSULTAT', 540, 1560, pick-.3)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1650, 4, GREY, a-.3)
    return ov

@shot(A('p3'))
def lettres(img, t, a, dur):
    d = dark(img, t, floor=322, glow=.45, speed=30)
    ein = since(t, 'p3', 'einstein', -.3); me = since(t, 'p3', 'il', -.2)
    for x, show in ((40, 9), (178, ein)):
        if show <= 0: continue
        person(d, x, 300, 2.6, rim=ICE); rect(img, x-32, 296, x+32, 308, RAMP_BLUE, 3); d = ImageDraw.Draw(img)
        d.line([x-24, 308, x-24, 350], fill=(40,74,140), width=3); d.line([x+24, 308, x+24, 350], fill=(40,74,140), width=3)
        d.rectangle([x-10, 289, x+10, 296], fill=(226,240,255))
    if me > 0:
        for k in range(3):
            u = (me*.45+k/3) % 1; x = lerp(50, 166, u if k % 2 == 0 else 1-u); y = 232-math.sin(u*math.pi)*52+k*10
            rect(img, x-13, y-9, x+13, y+9, RAMP_ICE, 3, 2); d = ImageDraw.Draw(img); d.line([x-12, y-8, x, y+1, x+12, y-8], fill=(36,70,140))
    def ov(o):
        titles(o, t, (A('p3'), "Il trouve ça *absurde*"), (A('p3', 'il', -.2), "Des *lettres*"), (A('p3', 'einstein', -.3), "Einstein *se méfie*"))
        o.tag('SCHRÖDINGER', full((40, 214)), (290, 700), since(t, 'p3', 'schrodinger', -.2))
        o.tag('EINSTEIN', full((178, 214)), (830, 820), ein)
    return ov

def scene_box(img, t, n, decay=0.0, detect=0, fall=0.0, broken=0.0, catdim=0.0):
    """La boîte et ses objets (n : nombre d'objets visibles : chat, atome, détecteur, marteau, flacon)."""
    d = dark(img, t, floor=346, glow=.55, speed=30)
    steelbox(img, 12, 186, 204, 338)
    if n >= 1: cat(img, 46, 328, 1.05, t)
    if catdim > 0:
        base = img.copy(); ImageDraw.Draw(base).rectangle([12, 186, 90, 338], fill=(3,7,18)); img.paste(Image.blend(img, base, clamp(catdim)*.8))
    if n >= 2:
        if decay < .5: atom(img, 176, 224, 8, t)
        else:
            d = ImageDraw.Draw(img)
            for k in range(10):
                an = k/10*6.283; q = 6+((t*40+k*3) % 18); d.line([176, 224, 176+math.cos(an)*q, 224+math.sin(an)*q], fill=WHITE if k % 2 else ICE)
            sphere(img, 176, 224, 5)
    if n >= 3: detector(img, 176, 298, detect, t)
    if n >= 4: hammer(img, 146, 298, fall)
    if n >= 5: flask(img, 116, 324, broken, t)

@shot(A('p4'))
def boite(img, t, a, dur):
    ws = [since(t, 'p4', w, -.2) for w in ('chat', 'atome', 'detecteur', 'marteau', 'flacon')]
    scene_box(img, t, sum(1 for v in ws if v > 0))
    def ov(o):
        titles(o, t, (A('p4'), "Imagine une *boîte*"), (A('p4', 'dedans', -.2), "Dedans, il y a..."))
        for v, (name, anc, at) in zip(ws, (('CHAT', (230, 1310), (240, 1040)), ('ATOME', (880, 1110), (860, 850)), ('DÉTECTEUR', (880, 1470), (860, 1610)), ('MARTEAU', (730, 1380), (640, 1060)), ('POISON', (580, 1500), (470, 1220)))):
            o.tag(name, anc, at, v)
        o.pix('EXPÉRIENCE IMAGINÉE', 540, 470, 5, ICE, a-.5)
    return ov

@shot(A('p5'))
def chaine(img, t, a, dur):
    desi = since(t, 'p5', 'desintegrer', -.3); sin = since(t, 'p5', 'sinon', -.2)
    det = since(t, 'p5', 'detecteur', -.2); mar = since(t, 'p5', 'marteau', -.2); cas = since(t, 'p5', 'casse', -.2); mort = since(t, 'p5', 'meurt', -.3)
    if sin < 0: scene_box(img, t, 5, decay=1 if desi > .2 else 0, detect=det > 0, fall=mar/.5 if mar > 0 else 0, broken=cas/.8 if cas > 0 else 0, catdim=mort/.8 if mort > 0 else 0)
    else: scene_box(img, t, 5)
    d = ImageDraw.Draw(img)
    if a < A('p5', 's', -.2)-A('p5'): clock(d, 108, 140, 26, 12, 60*clamp(a/max(1, A('p5', 'latome', -.2)-A('p5'))))
    def ov(o):
        titles(o, t, (A('p5'), "En *une heure*..."), (A('p5', 's', -.2), "S'il se *désintègre*"), (A('p5', 'sinon', -.2), "*Sinon*, il vit"))
        o.card('UNE CHANCE SUR', 'DEUX', 540, 470, since(t, 'p5', 'chance', -.2) if desi < 0 else 0)
        o.pix('1. DÉTECTEUR', 540, 420, 6, ICE, det if mar < 0 and sin < 0 else 0)
        o.pix('2. MARTEAU', 540, 420, 6, ICE, mar if cas < 0 and sin < 0 else 0)
        o.pix('3. FLACON CASSÉ', 540, 420, 6, ICE, cas if mort < 0 and sin < 0 else 0)
        o.card('', 'LE CHAT MEURT', 540, 450, mort if sin < 0 else 0)
        o.card('', 'LE CHAT VIT', 540, 450, sin)
        o.pix('EXPÉRIENCE IMAGINÉE', 540, 1650, 4, GREY, a-.3)
    return ov

@shot(A('p6'))
def fermee(img, t, a, dur):
    d = dark(img, t, floor=348, glow=.6, speed=20)
    donc = since(t, 'p6', 'donc', -.2); aussi = since(t, 'p6', 'aussi', -.4)
    if donc < 0:
        steelbox(img, 44, 236, 172, 334, open_=False)
        u = .5+.5*math.sin(t*4)
        base = img.copy(); atom(base, 82, 172, 10, t); img.paste(Image.blend(img, base, .45+.55*u))
        base = img.copy(); sphere(base, 138, 172, 12, RAMP_DARK); d2 = ImageDraw.Draw(base)
        for k in range(10):
            an = k/10*6.283; d2.line([138, 172, 138+math.cos(an)*22, 172+math.sin(an)*22], fill=ICE)
        img.paste(Image.blend(img, base, .45+.55*(1-u)))
    else:
        steelbox(img, 24, 200, 192, 334)
        u = ease(donc/.8)
        cat(img, 108-40*u, 322, 1.3, t)
        ghost(img, 108+40*u, 322, 1.3, t, .25+.35*abs(math.sin(t*2)))
    def ov(o):
        titles(o, t, (A('p6'), "Personne ne *regarde*"), (A('p6', 'donc', -.2), "Alors le *chat* aussi ?"))
        o.pix('DÉSINTÉGRÉ ?', 540, 640, 6, ICE, since(t, 'p6', 'latome', -.2) if donc < 0 else 0)
        o.pix('OUI ET NON', 540, 730, 8, WHITE, since(t, 'p6', 'deux', -.3) if donc < 0 else 0)
        o.card('MORT ET VIVANT', 'EN MÊME TEMPS', 540, 480, aussi)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1660, 4, GREY, a-.3)
    return ov

@shot(A('p7'))
def absurde(img, t, a, dur):
    d = dark(img, t, floor=330, glow=.55)
    no = since(t, 'p7', 'peut', -.2); manque = since(t, 'p7', 'manque', -.2)
    cat(img, 72, 324, 1.5, t); ghost(img, 148, 324, 1.5, t, .5)
    d = ImageDraw.Draw(img)
    if no > 0:
        cross(d, 108, 270, 52*pop(no/.35), WHITE, 7)
    if manque > 0:
        for i, (x, y) in enumerate(((48,156),(84,156),(120,156),(156,156))):
            if i == 2:
                d.rectangle([x-15, y-15, x+15, y+15], outline=WHITE if int(t*3) % 2 else (58,122,222), width=2)
            else: rect(img, x-16, y-16, x+16, y+16, RAMP_BLUE, 4); d = ImageDraw.Draw(img)
    def ov(o):
        titles(o, t, (A('p7'), "C'était *son but*"), (A('p7', 'un', -.2), "*Impossible* !"), (A('p7', 'il', -.2), "Il manque *une pièce*"))
        o.pix('?', 600, 780, 18, WHITE, manque-.3)
    return ov

@shot(A('p8'))
def tete(img, t, a, dur):
    d = dark(img, t, glow=.45, speed=25)
    poly(img, [(20,384),(26,344),(56,322),(60,300),(46,286),(40,258),(30,248),(42,232),(44,206),(62,184),(96,180),(120,200),(124,232),(112,266),(100,284),(102,316),(136,344),(146,384)], RAMP_DARK, 14)
    tete_ = since(t, 'p8', 'elle', -.2)
    d = ImageDraw.Draw(img)
    for i, (x, y, r) in enumerate(((112,190,5),(126,174,8))):
        if tete_-i*.2 > 0: sphere(img, x, y, r, RAMP_ICE)
    if tete_-.4 > 0:
        for x, y, r in ((142,150,30),(176,160,28),(160,132,28),(128,160,22),(186,142,20)): sphere(img, x, y, r, RAMP_ICE)
        steelbox(img, 134, 140, 182, 178); cat(img, 158, 176, .5, t)
    def ov(o):
        titles(o, t, (A('p8'), "*Rassure-toi*"), (A('p8', 'elle', -.2), "Seulement *dans la tête*"))
        o.card('CETTE EXPÉRIENCE', 'JAMAIS FAITE', 540, 480, since(t, 'p8', 'personne', -.2))
    return ov

def pair(img, t, collapse, r=30):
    u = ease(collapse)
    base = img.copy(); sphere(base, 108-26*(1-u), 250, r, RAMP_BLUE); img.paste(Image.blend(img, base, max(u, .55+.45*abs(math.sin(t*3)))))
    if u < 1:
        base = img.copy(); sphere(base, 108+26*(1-u), 250, r, RAMP_ICE); img.paste(Image.blend(img, base, (1-u)*(.55+.45*abs(math.cos(t*3)))))

@shot(A('p9'))
def fragile(img, t, a, dur):
    d = dark(img, t, floor=334, glow=.55)
    air = since(t, 'p9', 'lair', -.2); lum = since(t, 'p9', 'lumiere', -.2); gone = since(t, 'p9', 'disparait', -.2)
    pair(img, t, gone/.6 if gone > 0 else 0)
    d = ImageDraw.Draw(img)
    if air > 0:
        r = random.Random(8)
        for i in range(12):
            u = (t*.5+r.random()) % 1; an = r.random()*6.283; q = lerp(110, 42, u)
            sphere(img, 108+math.cos(an)*q, 250+math.sin(an)*q, 4, RAMP_DARK)
        d = ImageDraw.Draw(img)
    if lum > 0:
        for k in range(4):
            u = (t*1.2+k/4) % 1; x0 = -10+u*90; y0 = 120+k*14+u*90
            d.line([x0, y0, x0+22, y0+22], fill=WHITE, width=2)
    def ov(o):
        titles(o, t, (A('p9'), "La *réponse* d'aujourd'hui"), (A('p9', 'cet', -.2), "Un état *très fragile*"), (A('p9', 'au', -.2), "Au moindre *contact*"))
        o.tag('AIR', full((160, 290)), (880, 1590), air)
        o.tag('LUMIÈRE', full((56, 186)), (240, 640), lum)
        o.card('ÉTAT DOUBLE', 'DISPARU', 540, 480, gone)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1660, 4, GREY, a-.3)
    return ov

def _catpts():
    base = Image.new('RGB', (W, H), (0, 0, 0)); cat(base, 108, 326, 1.9, 1.0, RAMP_ICE, eyes=False)
    m = np.array(base).sum(2) > 60
    return [(x-108, y-326) for y in range(150, 334, 7) for x in range(30+(y//7 % 2)*3, 190, 7) if m[y, x]]
CATPTS = _catpts()
@shot(A('p10'))
def milliards(img, t, a, dur):
    d = dark(img, t, floor=336, glow=.55)
    touch = since(t, 'p10', 'touchent', -.3); fade_ = since(t, 'p10', 'sefface', -.2)
    if fade_ < 1.2: ghost(img, 108, 326, 1.9, t, .35*(1-clamp(fade_/1.2)))
    n = int(len(CATPTS)*clamp(a/max(1.0, A('p10', 'qui', -.3)-A('p10'))))
    for i, (x, y) in enumerate(CATPTS[:n]): sphere(img, 108+x, 326+y+math.sin(t*5+i)*.8, 3.7, RAMP_BLUE if i % 3 else RAMP_ICE)
    if touch > 0:
        d = ImageDraw.Draw(img); r = random.Random(4)
        for i in range(26):
            u = (t*.8+r.random()) % 1; an = r.random()*6.283; q = lerp(120, 52, u); x, y = 108+math.cos(an)*q, 262+math.sin(an)*q*1.2
            d.line([x, y, x+math.cos(an)*7, y+math.sin(an)*7], fill=WHITE)
    def ov(o):
        titles(o, t, (A('p10'), "Un chat, c'est..."), (A('p10', 'qui', -.3), "Touché *sans arrêt*"), (A('p10', 'son', -.2), "Effacé *aussitôt*"))
        o.card('DES MILLIARDS DE', "MILLIARDS D'ATOMES", 540, 470, since(t, 'p10', 'milliards', -.2) if touch < 0 else 0, size=58)
        o.card('ÉTAT DOUBLE', 'EFFACÉ', 540, 470, fade_)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1660, 4, GREY, a-.3)
    return ov

@shot(A('p11'))
def haroche(img, t, a, dur):
    d = dark(img, t, floor=334, glow=.4, speed=25)
    piege = since(t, 'p11', 'piege', -.3); obs = since(t, 'p11', 'observe', -.2); nobel = since(t, 'p11', 'prix', -.3)
    for sx, x in ((1, 26), (-1, 190)):
        box(img, lambda d: d.ellipse([x-14, 196, x+14, 306], fill=255), RAMP_ICE, 8)
        rect(img, x-sx*16-6, 300, x-sx*16+6, 338, RAMP_DARK, 3)
    d = ImageDraw.Draw(img)
    amp = 26*(1-clamp(obs/3.5)) if obs > 0 else 26
    for s in (1, -1):
        pts = [(x, 251+s*math.sin((x-40)/136*math.pi*4)*amp*math.cos(t*4)) for x in range(40, 177, 3)]
        d.line(pts, fill=(58,122,222) if s < 0 else ICE, width=1)
    if piege > 0:
        for k in range(4):
            u = (t*.55+k/4) % 1; x = 40+136*(u*2 if u < .5 else 2-u*2); sphere(img, x, 251+(k-1.5)*12, 5, RAMP_ICE)
    if nobel > 0:
        d = ImageDraw.Draw(img); y = lerp(100, 160, ease(nobel/.5))
        d.polygon([(96,y-36),(108,y-12),(120,y-36),(112,y-36),(108,y-28),(104,y-36)], fill=(58,122,222))
        sphere(img, 108, y, 19, RAMP_ICE); d = ImageDraw.Draw(img); d.ellipse([96, y-12, 120, y+12], outline=(36,70,140), width=2)
    def ov(o):
        titles(o, t, (A('p11'), "En petit, *ça marche*"), (A('p11', 'le', -.2), "*Serge Haroche*"), (A('p11', 'observe', -.2), "Il la voit *disparaître*"), (A('p11', 'il', -.2), "Récompensé"))
        o.tag('MIROIR', full((26, 200)), (170, 880), piege)
        o.pix('GRAINS DE LUMIÈRE', 540, 1600, 5, WHITE, since(t, 'p11', 'grains', -.2))
        o.card('PRIX NOBEL', '2012', 540, 470, nobel-.3)
        o.pix('SCHÉMA SIMPLIFIÉ', 540, 1665, 3, GREY, a-.3)
    return ov

@shot(A('p12'))
def regard(img, t, a, dur):
    d = dark(img, t, floor=346, glow=.6, speed=80)
    look = since(t, 'p12', 'regarde', -.5)
    steelbox(img, 52, 262, 164, 336, open_=False)
    h = 6+22*ease(a/1.0)*(1 if look < 0 else 1+.25*ease(look/.4))
    d = ImageDraw.Draw(img)
    d.polygon([(56,180),(80,180-h),(108,180-h*1.25),(136,180-h),(160,180),(136,180+h),(108,180+h*1.25),(80,180+h)], fill=(226,240,255), outline=ICE)
    sphere(img, 108+math.sin(t*1.4)*9*(1 if look < 0 else 0), 180, min(17, h), RAMP_BLUE); d = ImageDraw.Draw(img)
    d.ellipse([104, 176, 112, 184], fill=INK); d.ellipse([110, 172, 114, 176], fill=WHITE)
    def ov(o):
        titles(o, t, (A('p12'), "Une question *ouverte*"), (A('p12', 'que', -.2), "Que se passe-t-il..."), (A('p12', 'au', -.2), "quand on *regarde* ?"))
        o.punch([('?', 280, True)], look, y=400)
    return ov

@shot(A('p13'))
def fin(img, t, a, dur):
    d = dark(img, t, floor=336, glow=.8, speed=30)
    steelbox(img, 86, 258, 190, 326, open_=True, ajar=.25+.45*ease(a/dur))
    cat(img, 138, 318, .8, t)
    d = ImageDraw.Draw(img); person(d, 38, 340, 2.6, rim=WHITE)
    def ov(o):
        titles(o, t, (A('p13'), "Et *toi*..."))
        o.card('', 'TU OUVRIRAIS ?', 540, 470, since(t, 'p13', 'tu', -.2))
    return ov

@cover
def couverture(img):
    d = dark(img, 1, floor=346, glow=.8)
    steelbox(img, 40, 232, 176, 338); cat(img, 80, 328, 1.3, 1); ghost(img, 138, 328, 1.3, 1, .5)
    return lambda o: title(o, 9, "Le chat de", "*Schrödinger*", size=130, y=560)

SFX += [('hook', .1, 'Riser, 2 s, soft', .45), ('atomes', .2, 'Shimmer, medium, sparkle', .35), ('deux', .5, 'Morph', .5), ('lettres', .3, 'Paper slide', .6),
        ('boite', .1, 'Box opening', .7), ('chaine', 0.6, 'Classic phone ring', 0), ('absurde', .4, 'Error, soft', .5),
        ('fragile', .2, 'Dissolve', .5), ('haroche', 1.0, 'Ding, high', .4), ('regard', .2, 'Reverse whoosh, medium and soft', .5)]
SFX[:] = [s for s in SFX if s[3] > 0]
if __name__ == '__main__': main()
