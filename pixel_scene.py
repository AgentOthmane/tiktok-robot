"""La guerre de 38 minutes (histoire). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
lerp = lambda a, b, u: a+(b-a)*u
ZAN = (39.3, -6.13)

def palace(d, x=108, y=300, s=1.0, broken=0.0, flag=1.0, flagfall=0.0):
    """Palais à arcades ; y = sol."""
    col = (20,40,86)
    d.rectangle([x-72*s, y-70*s, x+72*s, y], fill=col, outline=EDGE)
    for fl in (0, 1):
        for i in range(7):
            ax = x-62*s+i*20.6*s; ay = y-62*s+fl*32*s
            d.rectangle([ax-6*s, ay, ax+6*s, ay+22*s], fill=(5,10,26)); d.ellipse([ax-6*s, ay-6*s, ax+6*s, ay+6*s], fill=(5,10,26))
    d.polygon([(x-80*s, y-70*s), (x, y-96*s), (x+80*s, y-70*s)], fill=(30,56,110), outline=EDGE)
    if broken:
        r = random.Random(13)
        for i in range(int(14*broken)):
            bx = x+r.uniform(-66, 66)*s; by = y-r.uniform(10, 86)*s; q = r.uniform(6, 14)*s
            d.polygon([(bx-q, by), (bx, by-q), (bx+q, by+2), (bx+2, by+q)], fill=(3,6,16))
    if flag:
        top = y-148*s; d.line([x, y-96*s, x, top], fill=WHITE)
        fy = lerp(top, y-100*s, flagfall)
        d.polygon([(x, fy), (x+26*s, fy+5*s), (x, fy+12*s)], fill=(150,200,255))

def harbour(img, t, ymax=210):
    night(img, t, bottom=(60,104,180), ymax=110); ocean(img, t, ymax, 3); return ImageDraw.Draw(img)

def shore(img, t, a, **kw):
    night(img, t, bottom=(52,92,170), ymax=120); d = ImageDraw.Draw(img)
    d.polygon([(0,H),(0,300),(216,300),(216,H)], fill=(8,14,32))
    palace(d, **kw); return d

def boom(d, x, y, u, r=16):
    if 0 < u < 1:
        for k in range(10):
            an = k/10*6.283; d.line([x+math.cos(an)*r*u*.5, y+math.sin(an)*r*u*.5, x+math.cos(an)*r*(u+.3), y+math.sin(an)*r*(u+.3)], fill=WHITE, width=2)
        d.ellipse([x-r*.4*(1-u), y-r*.4*(1-u), x+r*.4*(1-u), y+r*.4*(1-u)], fill=(226,236,255))

@shot(0)
def hook(img, t, a, dur):
    d = shore(img, t, a)
    for i in range(3):
        u = (a*1.1+i*.33) % 1.0; boom(d, 60+i*48, 250-(i % 2)*20, u)
    def ov(o):
        title(o, a+.5, "La guerre la plus", "*courte* du monde", size=72)
    return ov

@shot(A('p0', 'environ', -.2))
def watch(img, t, a, dur):
    d = gridbg(img)
    cx, cy, r = 108, 236, 70
    d.rectangle([cx-8, cy-r-16, cx+8, cy-r-2], fill=WHITE)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(10,20,44), outline=WHITE, width=5)
    m = 38*ease(a/1.8)
    d.pieslice([cx-r+10, cy-r+10, cx+r-10, cy+r-10], -90, -90+m*6, fill=BLUE)
    for k in range(12):
        an = k/12*6.283; d.line([cx+math.sin(an)*(r-9), cy-math.cos(an)*(r-9), cx+math.sin(an)*(r-3), cy-math.cos(an)*(r-3)], fill=ICE)
    an = math.radians(m*6); d.line([cx, cy, cx+math.sin(an)*(r-14), cy-math.cos(an)*(r-14)], fill=WHITE, width=3)
    def ov(o):
        title(o, a, "Environ", "*38 minutes*", size=96)
        o.pix("MOINS D'UNE HEURE", 540, 1640, 6, ICE, a-1.6)
    return ov

@shot(A('p1'))
def worldzan(img, t, a, dur):
    night(img, t, ymax=384); u = ease(a/2)
    lon, lat = lerp(-20, ZAN[0], u), lerp(35, -4, u)
    globe(img, lon, lat, 108, 240, 84+a*3); d = ImageDraw.Draw(img)
    p = globe_xy(*ZAN, lon, lat, 108, 240, 84+a*3)
    if p: r = 4+(a*14) % 10; d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], outline=WHITE)
    def ov(o):
        title(o, a, "Année", "*1896*", size=110)
    return ov

@shot(A('p1', 'une', -.2))
def island(img, t, a, dur):
    cam = camlerp((41, -6, 9), (39.6, -6.1, 26), a/dur)
    d = draw_map(img, cam); x, y = cam(*ZAN); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "L'île de", "*Zanzibar*", size=88)
        o.tag('ZANZIBAR', full((x, y)), (760, 1500), a-.4)
        o.pix("AFRIQUE DE L'EST", 340, 1640, 5, ICE, a-1)
    return ov

@shot(A('p1', 'les', -.2))
def power(img, t, a, dur):
    d = harbour(img, t, 270)
    ship(d, -20+a*24, 290, 1.3); ship(d, 150+a*8, 276, .8)
    def ov(o):
        title(o, a, "Les Britanniques", "veulent *leur* sultan", size=64)
    return ov

def throne(d, x, y, s=1.0):
    d.rectangle([x-22*s, y-78*s, x+22*s, y-24*s], fill=(30,60,130), outline=ICE, width=2)
    d.polygon([(x-22*s, y-78*s), (x, y-96*s), (x+22*s, y-78*s)], fill=(44,90,180), outline=ICE)
    d.rectangle([x-28*s, y-30*s, x+28*s, y-16*s], fill=(60,110,210), outline=ICE)
    for k in (-26, 20): d.rectangle([x+k*s, y-16*s, x+(k+6)*s, y], fill=ICE)

def interior(img):
    d = gridbg(img)
    for x in (24, 192): d.rectangle([x-10, 120, x+10, 330], fill=(20,40,86), outline=EDGE)
    d.rectangle([0, 330, W, 334], fill=ICE)
    return d

@shot(A('p2'))
def empty(img, t, a, dur):
    d = interior(img); throne(d, 108, 330, 1.4)
    def ov(o):
        title(o, a, "Le *25 août*", "le sultan meurt", size=68)
    return ov

@shot(A('p2', 'un', -.2))
def khalid(img, t, a, dur):
    d = interior(img); throne(d, 108, 330, 1.4)
    u = ease(a/1.2); x = lerp(-20, 108, u); y = lerp(330, 314, clamp((a-1.2)*3))
    person(d, x, y, 2.4, step=math.sin(a*14) if u < 1 else 0, rim=WHITE)
    def ov(o):
        title(o, a, "*Khalid* prend", "le palais", size=76)
        o.pix('SANS LEUR ACCORD', 540, 500, 6, ICE, a-2)
    return ov

@shot(A('p3'))
def london(img, t, a, dur):
    cam = camlerp((10, 30, 3), (20, 20, 2.6), a/dur)
    d = draw_map(img, cam); p0 = cam(-.12, 51.5); p1 = cam(*ZAN); u = ease(a/1.3)
    dashed(d, [p0, (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))], WHITE, 1, 5, 3, 2, -t*14)
    pin(d, *p0, t, WHITE); pin(d, *p1, t, ICE)
    def ov(o):
        title(o, a, "Londres envoie", "un *ultimatum*", size=64)
        o.tag('LONDRES', full(p0), (230, 1100), a-.2); o.tag('ZANZIBAR', full(p1), (830, 1600), a-1)
    return ov

@shot(A('p3', 'il', -.1))
def deadline(img, t, a, dur):
    d = interior(img); clock(d, 108, 232, 66, 8, 20+a*8)
    def ov(o):
        title(o, a, "Partir avant", "*9 heures*", size=80)
        o.card('ULTIMATUM', 'LE 27 AOÛT', 540, 1600, a-.3)
    return ov

@shot(A('p4'))
def barricade(img, t, a, dur):
    d = shore(img, t, a)
    r = random.Random(5)
    for i in range(int(clamp(a/1.4)*24)):
        x = 34+(i % 8)*21; y = 312-(i//8)*11
        d.rectangle([x-9, y-6, x+9, y+4], fill=(46,70,126), outline=ICE)
    for i in range(7):
        if a > 1+i*.18: person(d, 34+i*25, 346, .9, rim=(120,190,255))
    def ov(o):
        title(o, a, "Il *reste*", "et se barricade", size=72)
    return ov

@shot(A('p4', 'face', -.2))
def navy(img, t, a, dur):
    d = harbour(img, t, 214)
    palace(d, 176, 214, .42)
    for i, (x, y, s) in enumerate(((40, 246, .8), (104, 286, 1.15), (162, 340, 1.4))):
        ship(d, x-30+a*9, y+math.sin(t*2+i)*2, s); smoke(d, x-36+a*9, y-22*s, t+i*.3, rise=30, size=4)
    def ov(o):
        title(o, a, "En face, la", "*Royal Navy*", size=76)
    return ov

@shot(A('p5'))
def nine(img, t, a, dur):
    d = interior(img); clock(d, 108, 232, 70, 9, min(2, a*1.2))
    def ov(o):
        title(o, a, "*9 h 02*", "c'est parti", size=92)
    return ov

@shot(A('p5', 'les', -.2))
def fire(img, t, a, dur):
    d = harbour(img, t, 250); palace(d, 162, 250, .6, broken=clamp((a-.8)/3), flagfall=0)
    for x, y in ((40, 300), (96, 340)):
        ship(d, x, y+math.sin(t*2)*2, 1.0)
    for k in range(5):
        u = (a*1.5-k*.4) % 2
        if a*1.5 > k*.4 and u < 1:
            x = lerp(70, 140+k*10, u); y = lerp(284, 215, u)-math.sin(u*3.14)*46
            d.ellipse([x-3, y-3, x+3, y+3], fill=WHITE); boom(d, 66, 282, u*2)
        if a*1.5 > k*.4 and 1 <= u < 1.6: boom(d, 140+k*10, 215, (u-1)/.6, 20)
    def ov(o):
        title(o, a, "Les canons", "*ouvrent le feu*", size=72)
    return ov

@shot(A('p5', 'palais', -.6))
def wood(img, t, a, dur):
    d = shore(img, t, a, broken=ease(a/2.2), flag=1)
    for i in range(3): smoke(d, 60+i*48, 240, t+i*.4, rise=90, size=10)
    def ov(o):
        title(o, a, "Un palais en", "grande partie en *bois*", size=56)
    return ov

@shot(A('p6'))
def flagdown(img, t, a, dur):
    d = shore(img, t, a, broken=1, flagfall=ease((a-.8)/1.6))
    smoke(d, 70, 240, t, rise=80, size=9)
    def ov(o):
        title(o, a, "*9 h 40*", "le drapeau tombe", size=80)
    return ov

@shot(A('p7'))
def cost(img, t, a, dur):
    d = gridbg(img); n = int(500*ease(a/2.5))
    for i in range(n):
        x = 14+(i % 25)*7.8; y = 138+(i//25)*9.6
        d.rectangle([x, y, x+4, y+6], fill=(90,160,255))
    def ov(o):
        title(o, a, "Environ *500*", "morts ou blessés", size=68)
        o.pix('CÔTÉ ZANZIBAR', 540, 520, 6, ICE, a-1)
    return ov

@shot(A('p7', 'et', -.2))
def one(img, t, a, dur):
    d = gridbg(img); d.rectangle([104, 222, 112, 236], fill=WHITE)
    r = 14+(a*20) % 16; d.ellipse([108-r, 229-r, 108+r, 229+r], outline=ICE)
    def ov(o):
        title(o, a, "Et *un seul*", "blessé", size=96)
        o.pix('CÔTÉ BRITANNIQUE', 540, 1640, 5, ICE, a-.5)
    return ov

@shot(A('p8'))
def consul(img, t, a, dur):
    night(img, t, bottom=(30,60,124), ymax=150); d = ImageDraw.Draw(img)
    d.rectangle([0, 320, W, H], fill=(8,14,32))
    d.rectangle([124, 190, 200, 320], fill=(22,44,92), outline=ICE); d.polygon([(118,190),(162,160),(206,190)], fill=(34,64,124), outline=ICE)
    d.rectangle([150, 270, 174, 320], fill=(3,6,16), outline=WHITE)
    for x in (136, 178): d.rectangle([x, 212, x+14, 238], fill=(150,200,255))
    u = ease(a/2.4); x = lerp(10, 162, u)
    if u < .98: person(d, x, 326, 1.8, step=math.sin(a*14), rim=WHITE)
    def ov(o):
        title(o, a, "Khalid se *réfugie*", "chez les Allemands", size=60)
        o.pix("CONSULAT D'ALLEMAGNE", 540, 1700 - 80, 5, ICE, a-.6)
    return ov

@shot(A('p8', 'et', -.2))
def newsultan(img, t, a, dur):
    d = interior(img); throne(d, 108, 330, 1.4); person(d, 108, 314, 2.4, rim=ICE)
    pass
    def ov(o):
        title(o, a, "L'après-midi même,", "*leur* sultan", size=62)
    return ov

@shot(A('p9'))
def outro(img, t, a, dur):
    d = shore(img, t, a, broken=1, flag=0); person(d, 108, 356, 2.0, rim=WHITE)
    def ov(o):
        title(o, a, "Et *toi*...", size=92)
        if a > .6: title(o, a-.6, "tu serais", "*resté* ?", size=68, y=330)
    return ov

@cover
def couverture(img):
    d = shore(img, 3, 0); boom(d, 66, 250, .5, 22); boom(d, 156, 230, .4, 22)
    return lambda o: title(o, 9, "La guerre de", "*38 minutes*", size=124, y=420)

SFX += [('hook', .1, 'Boom hit, strong', .8), ('watch', .1, 'Stopwatch', .5), ('khalid', 1.2, 'Wood touch', .9), ('deadline', .2, 'Fast ticking', .5),
        ('nine', 1.5, 'Alarm clock', .4), ('fire', .2, 'Boom hit, medium', .8), ('wood', .2, 'Impact, medium, on a firm surface', .8),
        ('flagdown', .8, 'Fabric slide', .9), ('one', .1, 'Number landing', .7), ('consul', 2.2, 'Latch, heavy', .7)]

if __name__ == '__main__': main()
