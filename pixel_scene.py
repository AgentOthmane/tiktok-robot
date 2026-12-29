"""Et si la Lune disparaissait ? (science). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *

def village(d, t):
    d.polygon([(0,H),(0,318),(60,300),(130,316),(216,296),(216,H)], fill=(5,10,24))
    for i, x in enumerate((24, 56, 150, 184)):
        y = 310+(i % 2)*6
        d.rectangle([x-11, y-14, x+11, y+6], fill=(12,22,46)); d.polygon([(x-14,y-14),(x,y-27),(x+14,y-14)], fill=(20,36,72))
        d.rectangle([x-4, y-8, x+2, y-2], fill=(150,200,255))
    person(d, 104, 340, 1.4, rim=(60,100,170))

@shot(0)
def vanish(img, t, a, dur):
    d = night(img, t)
    gone = clamp((a-2.2)/.5)
    if gone < 1:
        moon(d, 108, 170, 40*(1-gone))
    if a > 2.2:
        r = random.Random(3)
        for i in range(60):
            an = r.random()*6.28; v = 20+r.random()*55; k = a-2.2
            if k < 1.6: d.point((108+math.cos(an)*v*k, 170+math.sin(an)*v*k), fill=mix(WHITE, DEEP, k/1.6))
    village(d, t)
    return lambda o: title(o, a+.5, "Et si la *Lune*", "disparaissait ?", size=80)

@shot(A('p0', 'tu'))
def planet(img, t, a, dur):
    night(img, t, ymax=384); globe(img, 10+a*14, 20, 108, 220, 80+a*4)
    return lambda o: title(o, a, "Toute la planète", "le *sentirait*", size=74)

@shot(A('p1'))
def dark(img, t, a, dur):
    u = ease((a-.6)/1.4)
    d = night(img, t, bottom=mix((60,110,200), (6,12,28), u))
    if u < 1: moon(d, 160, 130, 22, mix((214,232,255), (20,34,70), u))
    village(d, t)
    def ov(o):
        title(o, a, "Des nuits", "beaucoup plus *noires*", size=62)
        o.pix('SANS CLAIR DE LUNE', 540, 560, 6, ICE, a-1.2)
    return ov

@shot(A('p1', 'et'))
def animals(img, t, a, dur):
    d = night(img, t, bottom=(32,66,134), ymax=200)
    r = random.Random(9)
    for i in range(14):
        x = i*17+r.randrange(-6, 7); h = 90+r.randrange(60)
        d.rectangle([x-2, 320-h//3, x+2, 330], fill=(3,7,18))
        d.polygon([(x-16, 320-h//4), (x, 320-h), (x+16, 320-h//4)], fill=(6,13,30))
    d.rectangle([0, 320, W, H], fill=(3,7,18))
    for i, (x, y) in enumerate(((46,300),(150,286),(104,340),(182,338),(30,360),(128,372))):
        if a > .3+i*.45 and (t*1.3+i*.7) % 3 > .2:
            for dx in (-5, 5): d.ellipse([x+dx-3, y-2, x+dx+3, y+2], fill=ICE); d.line([x+dx, y-2, x+dx, y+2], fill=(3,7,18))
    ox = 30+a*26; oy = 226+math.sin(a*3)*6; w = math.sin(a*9)*12
    d.polygon([(ox-5,oy),(ox-28,oy-w),(ox-6,oy+8)], fill=(2,5,14), outline=ICE); d.polygon([(ox+5,oy),(ox+28,oy-w),(ox+6,oy+8)], fill=(2,5,14), outline=ICE)
    d.ellipse([ox-7, oy-7, ox+7, oy+12], fill=(2,5,14), outline=ICE)
    for dx in (-3, 3): d.point((ox+dx, oy-2), fill=WHITE)
    def ov(o):
        title(o, a, "La vie *nocturne*", "perturbée", size=68)
        o.card('LEURS SORTIES', 'RÉGLÉES SUR LA LUNE', 540, 460, a-1.2)
    return ov

def tide_scene(img, t, level, a):
    night(img, t, bottom=(30,66,140), ymax=170)
    d = ocean(img, t, int(level), 4)
    d.polygon([(128,H),(128,300),(150,268),(150,206),(216,206),(216,H)], fill=(10,18,40), outline=(80,120,200))
    d.rectangle([168,176,196,206], fill=(16,28,56), outline=EDGE); d.polygon([(164,176),(182,158),(200,176)], fill=(24,44,88)); d.rectangle([176,186,184,196], fill=ICE)
    d.line([124,200,124,330], fill=WHITE)
    for y in range(206, 330, 12): d.line([120, y, 124, y], fill=WHITE)
    return d

@shot(A('p2'))
def tides(img, t, a, dur):
    level = 258-30*math.sin(a*2.1)
    d = tide_scene(img, t, level, a); mx = 50+a*8; moon(d, mx, 130, 20)
    for k in range(3):
        u = (a*.9+k/3) % 1
        x = 60+k*14; y = level-u*(level-160); d.line([x, y, x, y+6], fill=ICE); d.line([x-2, y+2, x, y], fill=ICE); d.line([x+2, y+2, x, y], fill=ICE)
    def ov(o):
        title(o, a, "La Lune crée", "les *marées*", size=72)
    return ov

@shot(A('p3'))
def suntide(img, t, a, dur):
    u = ease(a/1.2); amp = 30-17*u; level = 258-amp*math.sin(a*2.1)
    d = tide_scene(img, t, level, a)
    d.ellipse([28,108,74,154], fill=(236,242,255))
    for k in range(12):
        an = k/12*6.28+t; d.line([51+math.cos(an)*27, 131+math.sin(an)*27, 51+math.cos(an)*34, 131+math.sin(an)*34], fill=ICE)
    def ov(o):
        title(o, a, "Il resterait", "le *Soleil*", size=72)
        o.pix('SOLEIL SEUL', 540, 440, 7, ICE, a-.5)
    return ov

@shot(A('p3', 'des'))
def bars(img, t, a, dur):
    d = gridbg(img)
    for x, h, col in ((48, 160, BLUE), (128, 68, (120,180,255))):
        hh = h*ease((a-.2)/.9)
        d.rectangle([x+4, 300-hh+4, x+48, 304], fill=(0,0,0)); d.rectangle([x, 300-hh, x+44, 300], fill=col, outline=ICE)
    d.line([30, 301, 190, 301], fill=WHITE, width=2)
    def ov(o):
        title(o, a, "Moins de la *moitié*", "d'aujourd'hui", size=64)
        o.pix('AVEC LA LUNE', 350, 1560, 4, WHITE, a-.3); o.pix('SANS', 750, 1560, 5, ICE, a-.6)
        o.pix('HAUTEUR DES MARÉES', 540, 1650, 4, GREY, a-.8)
    return ov

@shot(A('p3', 'et'))
def coast(img, t, a, dur):
    cam = camlerp((-4, 47, 20), (-1.8, 48.6, 75), a/dur)
    d = draw_map(img, cam)
    x, y = cam(-1.51, 48.64); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "Des côtes", "*bouleversées*", size=72)
        o.tag('MONT-SAINT-MICHEL', full((x, y)), (540, 1500), a-.6)
    return ov

@shot(A('p4'))
def eclipse(img, t, a, dur):
    d = night(img, t, bottom=(10,20,48), ymax=384)
    cx, cy = 108, 210
    for r, c in ((64,(20,44,100)),(52,(40,86,180)),(44,(120,190,255))):
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=c)
    off = -90+90*ease(a/1.1)
    d.ellipse([cx+off-40, cy-40, cx+off+40, cy+40], fill=(3,6,16))
    if a > 1.6:
        k = clamp((a-1.6)/.3)
        d.line([50, 150, 50+116*k, 150+116*k], fill=WHITE, width=6)
        if k >= 1: d.line([166, 150, 50, 266], fill=WHITE, width=6)
    def ov(o):
        title(o, a, "Plus aucune", "*éclipse*", size=76)
    return ov

@shot(A('p4', 'jour', -.5))
def daysky(img, t, a, dur):
    u = ease((a-.4)/1.8)
    vgrad(img, [(0, mix((60,120,220), (90,160,250), u)), (1, mix((20,44,96), (60,120,210), u))]); d = ImageDraw.Draw(img)
    d.ellipse([84, 160, 132, 208], fill=WHITE)
    x = 108+150*u
    if x < 190: d.ellipse([x-24, 160, x+24, 208], fill=(8,14,30))
    village(d, t)
    def ov(o):
        title(o, a, "Plus de *nuit*", "en plein jour", size=72)
    return ov

def tilted(img, t, ang, a, ghost=None):
    night(img, t, bottom=(12,26,60), ymax=384); globe(img, 20+a*25, 0, 108, 228, 62)
    d = ImageDraw.Draw(img)
    def axis(an, col, w, dash=False):
        dx, dy = math.sin(math.radians(an)), -math.cos(math.radians(an))
        for s in (1, -1):
            p0 = (108+dx*62*s, 228+dy*62*s); p1 = (108+dx*96*s, 228+dy*96*s)
            if dash: dashed(d, [p0, p1], col, 1, 4, 3)
            else: d.line([p0, p1], fill=col, width=w)
    axis(0, GREY, 1, True); axis(ang, WHITE, 3)
    return d

@shot(A('p5'))
def later(img, t, a, dur):
    d = night(img, t, bottom=(16,34,78))
    cx, cy = 108, 220
    d.polygon([(72,150),(144,150),(112,218),(104,218)], outline=ICE)
    d.polygon([(72,290),(144,290),(112,222),(104,222)], outline=ICE)
    d.line([66,148,150,148], fill=WHITE, width=4); d.line([66,292,150,292], fill=WHITE, width=4)
    u = clamp(a/dur)
    d.polygon([(72+32*u,150+64*u),(144-32*u,150+64*u),(112,218),(104,218)], fill=(120,190,255))
    d.polygon([(108-34*u,289),(108+34*u,289),(108,289-40*u)], fill=(120,190,255))
    d.line([108,222,108,288], fill=ICE)
    def ov(o):
        title(o, a, "Le pire prendrait", "*du temps*", size=68)
        o.pix('TRÈS LONGTEMPS', 540, 1590, 6, ICE, a-.8)
    return ov

@shot(A('p5', 'la'))
def tilt(img, t, a, dur):
    d = tilted(img, t, 23.4*ease(a/1.1), a)
    if a > 1.2: d.arc([108-78, 228-78, 108+78, 228+78], 270, 293, fill=ICE, width=2)
    def ov(o):
        title(o, a, "La Terre", "est *penchée*", size=76)
        o.card('INCLINAISON', 'ENVIRON 23°', 540, 440, a-1.2)
        o.pix('LES SAISONS', 540, 1650, 6, ICE, a-2.6)
    return ov

@shot(A('p6'))
def steady(img, t, a, dur):
    d = tilted(img, t, 23.4+.6*math.sin(a*3), a)
    an = t*.9; x, y = 108+math.cos(an)*92, 228+math.sin(an)*26
    moon(d, x, y, 9)
    def ov(o):
        title(o, a, "La Lune", "la *stabilise*", size=76)
    return ov

@shot(A('p6', 'sans'))
def wobble(img, t, a, dur):
    ang = 23.4+34*math.sin(a*1.9)*ease(a/1.2)
    tilted(img, t, ang, a)
    def ov(o):
        title(o, a, "Sans elle,", "elle pourrait *basculer*", size=62)
        o.pix('LE CLIMAT CHANGERAIT', 540, 1650, 5, ICE, a-1.6)
        o.pix('SUR UN TEMPS TRÈS LONG', 540, 480, 4, GREY, a-.6)
    return ov

@shot(A('p7'))
def away(img, t, a, dur):
    d = night(img, t, ymax=384)
    globe(img, -30+a*10, 10, 44, 250, 46); d = ImageDraw.Draw(img)
    x = 140+a*9; y = 180-a*3
    moon(d, x, y, 17)
    dashed(d, [(72, 232), (x-20, y+10)], ICE, 1, 4, 3, 1, -t*12)
    def ov(o):
        title(o, a, "Elle *s'éloigne*", "de nous", size=76)
        o.card('CHAQUE ANNÉE', 'ENVIRON 4 CM', 540, 460, a-1.2)
    return ov

@shot(A('p7', 'trop'))
def ruler(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([20, 200, 196, 250], fill=(226,236,255), outline=INK, width=2)
    for i in range(0, 41):
        x = 28+i*4; d.line([x, 200, x, 200+(16 if i % 10 == 0 else 8)], fill=INK)
    u = ease(a/1.6)
    d.rectangle([28, 262, 28+160*u, 276], fill=BLUE, outline=ICE)
    def ov(o):
        title(o, a, "Trop *lent*", "pour tes yeux", size=72)
        o.pix('4 CM', 540, 1500, 12, WHITE, a-.3)
    return ov

@shot(A('p8'))
def outro(img, t, a, dur):
    d = night(img, t)
    moon(d, 108, 190, 34+a*2)
    d.polygon([(0,H),(0,322),(70,306),(150,318),(216,300),(216,H)], fill=(4,8,20))
    person(d, 108, 344, 1.9, rim=(110,170,255))
    def ov(o):
        title(o, a, "Et *toi*...", size=92)
        if a > .8: title(o, a-.8, "tu vas la regarder", "*autrement* ?", size=56, y=330)
    return ov

@cover
def couverture(img):
    d = night(img, 3); moon(d, 108, 250, 62); village(d, 3)
    return lambda o: title(o, 9, "Et si la Lune", "*disparaissait ?*", size=112, y=560)

SFX += [('vanish', 2.2, 'Dissolve', 1), ('animals', .3, 'Swish, soft', .7), ('suntide', .2, 'Count-down, medium', .7), ('bars', .2, 'Bar growing', .8),
        ('eclipse', 1.6, 'Cinematic slam, big', .7), ('later', .1, 'Clock ticking', .4), ('wobble', .2, 'Rumble, medium', .8), ('away', 1.2, 'Ding, low', .6)]

if __name__ == '__main__': main()
