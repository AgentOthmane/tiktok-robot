"""Le droit de veto à l'ONU (politique). python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from base import *
from decors import *
lerp = lambda a, b, u: a+(b-a)*u

P5 = [('ÉTATS-UNIS', -98, 39), ('CHINE', 104, 35), ('RUSSIE', 80, 60), ('ROYAUME-UNI', -2, 54), ('FRANCE', 2, 46.5)]
CX, CY = 108, 246

def seats(n=15):
    return [(CX+math.cos(math.radians(-90+i*360/n))*82, CY+math.sin(math.radians(-90+i*360/n))*66) for i in range(n)]

def chamber(img, t, a, colors, speed=12):
    """colors[i] : None (pas encore voté) ou une couleur."""
    d = gridbg(img)
    d.ellipse([CX-58, CY-44, CX+58, CY+44], outline=(90,150,255), width=5)
    for i, (x, y) in enumerate(seats(len(colors))):
        col = colors[i] if a*speed > i else None
        d.ellipse([x-5, y-9, x+5, y+1], fill=col or (30,50,100), outline=ICE)
        d.rectangle([x-7, y+2, x+7, y+10], fill=col or (30,50,100), outline=ICE)
    return d

def cross(d, x, y, r, col=WHITE, w=5):
    d.line([x-r, y-r, x+r, y+r], fill=col, width=w); d.line([x+r, y-r, x-r, y+r], fill=col, width=w)

YES, NO, ABS = (44,120,255), (255,255,255), (120,130,160)

def hand(d, x, y, s=1.0, col=(226,236,255)):
    d.rectangle([x-20*s, y-6*s, x+20*s, y+36*s], fill=col, outline=BLUE, width=2)
    for i, h in enumerate((30, 40, 42, 32)):
        fx = x-20*s+i*10.3*s
        d.rectangle([fx, y-h*s, fx+9*s, y], fill=col, outline=BLUE, width=2)
    d.polygon([(x-20*s,y+10*s),(x-36*s,y-4*s),(x-30*s,y-12*s),(x-18*s,y+0*s)], fill=col, outline=BLUE)
    d.rectangle([x-16*s, y+36*s, x+16*s, y+58*s], fill=(20,40,90), outline=ICE)

@shot(0)
def hook(img, t, a, dur):
    d = gridbg(img)
    y = lerp(470, 232, ease(a/.7)); hand(d, 108, y, 1.5)
    r = random.Random(2)
    for i in range(34):
        x = 8+(i % 9)*24+r.randrange(-4, 4); yy = 346+(i//9)*12
        person(d, x, yy+20, .6, rim=(70,120,210))
    def ov(o):
        title(o, a+.5, "Un seul pays peut", "*tout bloquer*", size=76)
    return ov

@shot(A('p0', 'lonu', -.3))
def allfor(img, t, a, dur):
    chamber(img, t, a, [YES]*14+[NO if a > 2.2 else None], 8)
    d = ImageDraw.Draw(img)
    if a > 2.6: cross(d, CX, CY, 34)
    def ov(o):
        title(o, a, "Tous pour ?", "*Un seul non* suffit", size=68)
    return ov

@shot(A('p0', 'meme', -.4))
def alone(img, t, a, dur):
    d = gridbg(img)
    for i in range(48):
        x = 16+(i % 8)*26; y = 168+(i//8)*30
        person(d, x, y+22, .7, rim=(70,130,230))
    u = ease((a-.3)/.5); w = lerp(150, 74, u)
    d.ellipse([108-w/2, 243-w/2, 108+w/2, 243+w/2], fill=(6,12,28), outline=WHITE, width=4); cross(d, 108, 243, w*.28, w=6)
    def ov(o):
        title(o, a, "Même si *tous*", "les autres sont pour", size=60)
    return ov

@shot(A('p1'))
def council(img, t, a, dur):
    chamber(img, t, a, [YES]*15, 7)
    def ov(o):
        title(o, a, "Le Conseil", "de *sécurité*", size=80)
        o.card('AUTOUR DE LA TABLE', '15 PAYS', 540, 1600, a-1.4)
    return ov

@shot(A('p1', 'sanctions', -.4))
def powers(img, t, a, dur):
    d = gridbg(img)
    y = 150
    for i, col in enumerate((BLUE, (90,160,255), (150,200,255))):
        u = ease((a-i*.7)/.5); x = lerp(230, 30, u); yy = 156+i*62
        d.rectangle([x, yy, x+156, yy+44], fill=(10,20,44), outline=col, width=3)
    def ov(o):
        title(o, a, "Il peut", "*décider* de...", size=72)
        for i, s in enumerate(('DES SANCTIONS', 'DES MISSIONS DE PAIX', "L'USAGE DE LA FORCE")):
            o.pix(s, 540, 890+i*310, 6 if i == 0 else 5, WHITE, a-.4-i*.7)
    return ov

@shot(A('p2'))
def five(img, t, a, dur):
    cam = camlerp((0, 30, .76), (0, 32, .8), a/dur)
    d = draw_map(img, cam); pts = [cam(lo, la) for _, lo, la in P5]
    for i, p in enumerate(pts):
        if a > .5+i*.75: pin(d, p[0], p[1], t+i, WHITE)
    def ov(o):
        title(o, a, "Cinq membres", "*permanents*", size=76)
        boxes = [(230, 1400), (880, 1380), (780, 620), (240, 660), (540, 1520)]
        for i, (n, _, _) in enumerate(P5):
            o.tag(n, full(pts[i]), boxes[i], a-.6-i*.75)
    return ov

@shot(A('p2', 'et', -.2))
def veto(img, t, a, dur):
    d = gridbg(img)
    drop = ease((a-.3)/.35); yy = lerp(60, 204, drop)
    d.rectangle([44, 232, 172, 282], fill=(10,20,44), outline=ICE, width=2)
    d.rectangle([92, yy-60, 124, yy-6], fill=(60,110,210), outline=WHITE); d.rectangle([64, yy-6, 152, yy+28], fill=(226,236,255), outline=BLUE, width=3)
    if a > .65:
        for k in range(8):
            an = k/8*6.283; rr = 62+(a-.65)*90
            if rr < 100: d.line([108+math.cos(an)*rr, 232+math.sin(an)*rr*.6, 108+math.cos(an)*(rr+10), 232+math.sin(an)*(rr+10)*.6], fill=WHITE, width=3)
    def ov(o):
        title(o, a, "Le droit", "de *veto*", size=96)
        o.pix('VETO', 540, 1560, 14, WHITE, a-.7)
    return ov

def vote_screen(img, t, a, yes, no, abst, head, lines, country):
    cols = [YES]*yes + [ABS]*abst + [NO]*no
    d = chamber(img, t, a, cols, 7)
    done = a*7 > len(cols)+3
    
    def ov(o):
        title(o, a, *lines, size=68)
        o.card(head, f'POUR : {yes}', 540, 500, a-1.2)
        if done: o.pix('REJETÉ', 540, 1230, 9, WHITE, a-(len(cols)+3)/7)
    return ov

@shot(A('p3'))
def ukraine_map(img, t, a, dur):
    cam = camlerp((36, 52, 5), (32, 50, 8), a/dur)
    d = draw_map(img, cam); x, y = cam(31.2, 49); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "25 février", "*2022*", size=92)
        o.tag('UKRAINE', full((x, y)), (540, 1500), a-.5)
    return ov

@shot(A('p3', 'onze', -.4))
def ukraine_vote(img, t, a, dur):
    return vote_screen(img, t, a, 11, 1, 3, "CONTRE L'INVASION", ("La Russie", "vote *non*"), 'RUSSIE')

@shot(A('p4'))
def gaza_map(img, t, a, dur):
    cam = camlerp((35, 32, 8), (34.6, 31.6, 22), a/dur)
    d = draw_map(img, cam); x, y = cam(34.4, 31.45); pin(d, x, y, t, WHITE)
    def ov(o):
        title(o, a, "Septembre", "*2025*", size=92)
        o.tag('GAZA', full((x, y)), (300, 1500), a-.5)
    return ov

@shot(A('p4', 'quatorze', -.4))
def gaza_vote(img, t, a, dur):
    return vote_screen(img, t, a, 14, 1, 0, 'POUR UN CESSEZ-LE-FEU', ("Les États-Unis", "votent *non*"), 'USA')

@shot(A('p5'))
def winners(img, t, a, dur):
    d = gridbg(img)
    for i in range(5):
        u = ease((a-i*.3)/.6); x = 24+i*42; y = lerp(460, 290, u)
        d.rectangle([x-14, y, x+14, max(y, 330)], fill=(20,44,96), outline=ICE); person(d, x, y, 1.6, rim=(120,190,255))
    for k in range(5):
        an = -math.pi/2+k*4*math.pi/5
        an2 = -math.pi/2+(k+1)*4*math.pi/5
        d.line([108+math.cos(an)*40, 170+math.sin(an)*40, 108+math.cos(an2)*40, 170+math.sin(an2)*40], fill=ICE, width=2)
    def ov(o):
        title(o, a, "Les *vainqueurs*", "de 39-45", size=72)
        o.pix('SECONDE GUERRE MONDIALE', 540, 520, 5, ICE, a-.8)
    return ov

@shot(A('p5', 'en', -.1))
def charter(img, t, a, dur):
    d = gridbg(img)
    d.rectangle([48, 130, 172, 310], fill=(226,236,255), outline=BLUE, width=3)
    r = random.Random(6)
    for i in range(12):
        y = 152+i*12; w = r.randrange(60, 100); d.line([60, y, 60+w*clamp(a*1.6-i*.12), y], fill=(40,70,130), width=3)
    px = 70+math.sin(a*9)*40; d.line([px, 296, px+26, 264], fill=(20,30,60), width=5)
    def ov(o):
        title(o, a, "En *1945*,", "ils écrivent les règles", size=58)
        o.pix('LA CHARTE DE L\'ONU', 540, 1630, 5, ICE, a-.4)
    return ov

@shot(A('p6'))
def lock(img, t, a, dur):
    d = gridbg(img)
    d.arc([70, 140, 146, 240], 180, 360, fill=(226,236,255), width=9)
    d.line([74, 190, 74, 214], fill=(226,236,255), width=9); d.line([141, 190, 141, 214], fill=(226,236,255), width=9)
    d.rectangle([54, 210, 162, 300], fill=(20,44,96), outline=ICE, width=3)
    for i in range(5):
        x = 66+i*21
        d.ellipse([x-6, 245, x+6, 257], fill=WHITE if a > .6+i*.4 else (6,12,28), outline=ICE)
    def ov(o):
        title(o, a, "Pour le supprimer :", "*5 accords*", size=62)
        o.pix('IL FAUT LES CINQ', 540, 1640, 6, ICE, a-1.8)
    return ov

@shot(A('p6', 'chacun', -.2))
def loop(img, t, a, dur):
    d = gridbg(img)
    d.arc([48, 160, 168, 280], 30+a*90, 320+a*90, fill=ICE, width=6)
    an = math.radians(320+a*90); x, y = 108+57*math.cos(an), 220+57*math.sin(an)
    d.polygon([(x+math.cos(an)*9, y+math.sin(an)*9), (x-math.cos(an)*9, y-math.sin(an)*9), (x-math.sin(an)*14, y+math.cos(an)*14)], fill=WHITE)
    hand(d, 108, 222, .7)
    def ov(o):
        title(o, a, "Chacun protège", "son *propre pouvoir*", size=58)
    return ov

@shot(A('p7'))
def balance(img, t, a, dur):
    d = gridbg(img)
    an = math.sin(a*1.4)*.16; cx, cy = 108, 190
    d.line([cx, cy, cx, 300], fill=ICE, width=4); d.rectangle([70, 298, 146, 308], fill=BLUE)
    for s, col in ((-1, BLUE), (1, (150,200,255))):
        x = cx+s*math.cos(an)*66; y = cy+s*math.sin(an)*66
        d.line([cx, cy, x, y], fill=WHITE, width=4)
        d.line([x-22, y+44, x, y, x+22, y+44], fill=ICE); d.polygon([(x-24, y+44), (x+24, y+44), (x+14, y+54), (x-14, y+54)], fill=col, outline=WHITE)
    def ov(o):
        title(o, a, "Protection", "ou *blocage* ?", size=80)
        o.pix('ÉVITER UN AFFRONTEMENT', 540, 1600, 5, ICE, a-.6)
    return ov

@shot(A('p7', 'critiques', -.6))
def frozen(img, t, a, dur):
    d = gridbg(img)
    d.ellipse([CX-58, CY-44, CX+58, CY+44], outline=(90,150,255), width=5)
    for x, y in seats():
        d.ellipse([x-5, y-9, x+5, y+1], fill=(30,50,100), outline=ICE); d.rectangle([x-7, y+2, x+7, y+10], fill=(30,50,100), outline=ICE)
    u = ease(a/1.2)
    for s in (-1, 1):
        for k in range(int(12*u)):
            x = CX+s*(96-k*15); y = CY+s*(k*11-66)
            d.ellipse([x-9, y-6, x+9, y+6], outline=(226,236,255), width=3)
    def ov(o):
        title(o, a, "Ou une ONU", "*paralysée* ?", size=72)
        o.pix('SELON SES CRITIQUES', 540, 520, 5, WHITE, a-.6)
    return ov

@shot(A('p8'))
def outro(img, t, a, dur):
    night(img, t, ymax=200); globe(img, 10+a*16, 20, 108, 260, 66); d = ImageDraw.Draw(img)
    def ov(o):
        title(o, a, "Et *toi*...", size=92)
        if a > .6: title(o, a-.6, "tu trouves ça", "*normal* ?", size=64, y=330)
    return ov

@cover
def couverture(img):
    d = gridbg(img); hand(d, 108, 270, 1.3); d.ellipse([46, 200, 170, 324], outline=WHITE, width=6); d.line([64, 218, 152, 306], fill=WHITE, width=6)
    return lambda o: title(o, 9, "*Droit de veto*", "à l'ONU", size=120, y=520)

SFX += [('hook', .6, 'Cinematic metal hit, big', .8), ('council', .2, 'Button click, firm', .5), ('powers', .1, 'Card slide', .8), ('veto', .65, 'Impact, heavy, on a hard surface', 1),
        ('ukraine_vote', 2.6, 'Failure, thud', .7), ('gaza_vote', 3, 'Failure, thud', .7), ('charter', .2, 'Pen writing', .6), ('lock', .5, 'Lock, heavy', .9), ('balance', .2, 'Slider, heavy', .5)]

if __name__ == '__main__': main()
