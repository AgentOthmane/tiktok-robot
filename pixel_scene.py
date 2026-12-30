"""La machine d'Anticythère."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

def bloc(G, cx, cy, s, fente=0.0, t=0):
    pts = [(-70,-40),(-30,-66),(28,-58),(72,-30),(66,30),(30,62),(-36,58),(-74,20)]
    solid(G, lambda d: d.polygon([(cx+x*s, cy+y*s) for x, y in pts], fill=255), 26, 150, 9)
    d = ImageDraw.Draw(G); r = random.Random(3)
    for i in range(120):
        x, y = r.uniform(-58,58)*s, r.uniform(-48,48)*s; d.point((cx+x, cy+y), fill=r.randrange(40,190))
    if fente > 0:
        w = 30*s*fente
        d.polygon([(cx-6*s,cy-62*s), (cx+w,cy-10*s), (cx+4*s,cy+60*s), (cx-w,cy+6*s)], fill=6)
        if fente > .5:
            engrenage(G, int(cx), int(cy-10*s), 18*s*fente, .3+t*.2, 190); engrenage(G, int(cx+6*s), int(cy+26*s), 11*s*fente, -t*.3, 150)
def fondmer(t, dark=False):
    G = vg((0, 60 if not dark else 30), (250, 22), (480, 6)); beam(G, 90, -20, 420, 6, 90, 60); beam(G, 210, -20, 380, 4, 60, 45)
    motes(G, t, 70, 140); ImageDraw.Draw(G).polygon([(0,480),(0,420),(70,404),(150,424),(220,400),(270,416),(270,480)], fill=10); return G
def plongeur(G, x, y, s, t):
    P = lambda dx, dy: (x+dx*s, y+dy*s); k = math.sin(t*4)*6
    rim(G, lambda d: [d.line([P(0,0), P(-6,34)], fill=255, width=max(3,int(9*s))), d.line([P(-6,34), P(-20,52+k)], fill=255, width=max(2,int(6*s))),
                      d.line([P(-6,34), P(6,54-k)], fill=255, width=max(2,int(6*s))), d.ellipse([*P(-6,-18), *P(12,0)], fill=255),
                      d.line([P(0,4), P(22,20+k*.5)], fill=255, width=max(2,int(5*s))), d.line([P(0,4), P(-18,18-k*.5)], fill=255, width=max(2,int(5*s)))], 80, 235)
    d = ImageDraw.Draw(G)
    for i in range(4):
        u = (t*.5+i/4) % 1; d.ellipse([x+8*s-2, y-18*s-u*90-2, x+8*s+2+u*3, y-18*s-u*90+2+u*3], outline=200)
def statue(G, x, base, h, penche=0):
    rim(G, lambda d: [d.polygon([(x-h*.16,base), (x-h*.11+penche,base-h*.72), (x+h*.11+penche,base-h*.72), (x+h*.16,base)], fill=255),
                      d.ellipse([x-h*.09+penche, base-h*.93, x+h*.09+penche, base-h*.73], fill=255),
                      d.line([(x+penche,base-h*.64), (x+h*.3,base-h*.78)], fill=255, width=max(2,int(h*.07)))], 95, 235)
def rouages(G, t, cx=135, cy=300, k=1.0, lum=1.0):
    engrenage(G, cx-30*k, cy, 62*k, t*.5, int(190*lum), 48)
    engrenage(G, cx+52*k, cy-38*k, 36*k, -t*.5*62/36, int(150*lum), 28)
    engrenage(G, cx+38*k, cy+48*k, 30*k, -t*.5*62/30, int(215*lum), 24)
    engrenage(G, cx+80*k, cy+22*k, 14*k, t*.5*62/14*.6, int(120*lum), 12, 3)
def atelier(t, a=110): return fond(6, 46, 8, 135, 290, 160, a, sol=14, soly=420)

@S('hook', t1='Regarde ce', t2='*bloc de métal.*', ramp=TEAL, z=.2, cy=300)
def h1(t, lt, dur):
    G = atelier(t, 80); beam(G, 135, 40, 420, 8, 100, 80); bloc(G, 135, 300, 1.2); motes(G, t, 60, 180); return G
@S('hook', 'Pendant', -.4, t1='Personne', t2="*n'y fait attention.*", ramp=SEPIA)
def h2(t, lt, dur):
    G = atelier(t, 80); d = ImageDraw.Draw(G); d.rectangle([20,380,250,390], fill=110)
    bloc(G, 190, 360, .5)
    for x, k, sd in ((50,'bourgeois',3), (96,'monsieur',5)): figure(G, x, 448, 150, k, face=-1, seed=sd)
    return G
@S('hook', 'pourtant', -.5, t1="Il n'aurait", t2='*jamais dû exister.*', ramp=EMBER, punch='IMPOSSIBLE', punchw='jamais', py=1450, z=.2, cy=300)
def h3(t, lt, dur):
    G = atelier(t, 120); bloc(G, 135, 290, 1.35, fente=ease(lt/1.4), t=t); return G
@S('tempete', t1='Une tempête', t2='*en Grèce.*', num='1900', numw='1900', ramp=COLD, shake=lambda lt: 1, z=.05)
def t1_(t, lt, dur):
    G = vg((0,20), (240,70), (300,40), (480,10))
    mer(G, t*2.4, 330, 30, 150); caravelle(G, 135+math.sin(t*1.4)*8, 352+math.sin(t*3)*9, 1.1, t)
    d = ImageDraw.Draw(G); r = random.Random(int(t*12))
    for i in range(130):
        x, y = r.randrange(W), r.randrange(H); d.line([x, y, x-4, y+10], fill=120)
    return G
@S('tempete', 'abritent', -.6, t1='Une petite île :', t2='*Anticythère.*', ramp=COLD, ban='ENTRE LA CRÈTE ET LE PÉLOPONNÈSE', banw='Anticythère', bs=44, col=(40,90,150))
def t2_(t, lt, dur):
    k = ease(lt/dur); cam = Cam(23.3, 35.9, 62-26*k, cy=300)
    im = carte(cam, {'Greece': (60,74,110)}); d = ImageDraw.Draw(im)
    x, y = cam(23.3, 35.87); u = (t % 1.0)
    d.ellipse([x-6-20*u, y-6-20*u, x+6+20*u, y+6+20*u], outline=(255,120,90)); d.ellipse([x-4,y-4,x+4,y+4], fill=(255,110,80))
    return im
@S('tempete', 'mer', -.6, t1="L'un d'eux", t2='*plonge.*', ramp=TEAL)
def t3_(t, lt, dur):
    G = fondmer(t); plongeur(G, 135, 130+230*ease(lt/dur), 1.3, t); return G
@S('epave', t1='Au fond,', t2='*une épave antique.*', ramp=TEAL, z=.12)
def e1(t, lt, dur):
    G = fondmer(t, True)
    rim(G, lambda d: d.polygon([(20,372), (60,420), (210,424), (256,356), (200,388), (80,390)], fill=255), 18, 140)
    for x in (80,130,180): ImageDraw.Draw(G).line([x,390,x-16,300], fill=26, width=5)
    plongeur(G, 70+40*ease(lt/dur), 230, .8, t); return G
@S('epave', 'statues', -.4, t1='Du marbre,', t2='*du bronze.*', ramp=TEAL)
def e2(t, lt, dur):
    G = fondmer(t, True)
    for i, (x, h, pn, w) in enumerate(((70,150,-8,'statues'), (140,190,4,'bronze'), (212,130,14,'objets'))):
        if since(t,'epave',w,-.2) > 0: statue(G, x, 430, h, pn)
    return G
@S('epave', 'fouilles', -.6, t1='Des mois', t2='*de plongées.*', ramp=TEAL, ban='PLONGÉES DANGEREUSES', banw='dangereuse')
def e3(t, lt, dur):
    G = fondmer(t); d = ImageDraw.Draw(G)
    d.line([150,0,150,300], fill=120); plongeur(G, 96, 300+math.sin(t)*12, .9, t)
    d = ImageDraw.Draw(G); d.line([150,200,150,320+math.sin(t*.8)*10], fill=170); statue(G, 160, 420-50*ease(lt/dur), 110, 3); return G
@S('bloc', t1='Ce bloc', t2='*se fend.*', ramp=EMBER, z=.2, cy=290)
def b1(t, lt, dur):
    G = atelier(t, 100); bloc(G, 135, 290, 1.3, fente=ease(since(t,'bloc','fend')/1.0), t=t); return G
@S('bloc', 'intérieur', -.6, t1='À l\'intérieur :', t2='*des engrenages.*', ramp=EMBER, z=.16)
def b2(t, lt, dur):
    G = atelier(t, 120); rouages(G, t, 135, 300, .7+.35*ease(lt/2.0)); return G
@S('bloc', 'horloge', -1.0, t1='Comme dans', t2='*une horloge.*', ramp=SEPIA)
def b3(t, lt, dur):
    G = atelier(t, 100); d = ImageDraw.Draw(G)
    d.ellipse([45,200,225,380], fill=20, outline=200, width=5)
    for i in range(12):
        a = i*math.pi/6; d.line([135+74*math.cos(a), 290+74*math.sin(a), 135+84*math.cos(a), 290+84*math.sin(a)], fill=210, width=3)
    d.line([135,290,135+46*math.cos(t*.4), 290+46*math.sin(t*.4)], fill=255, width=5); d.line([135,290,135+66*math.cos(t*2.4), 290+66*math.sin(t*2.4)], fill=255, width=3)
    engrenage(G, 135, 420, 34, t, 140); engrenage(G, 192, 424, 20, -t*1.7, 110); return G
@S('impossible', t1='Environ', t2='*2 000 ans.*', ramp=PAPER, z=.1)
def i1(t, lt, dur):
    G = vg((0,60), (300,140), (330,70), (480,20)); glow(G, 200, 190, 90, 200); d = ImageDraw.Draw(G)
    d.ellipse([178,168,222,212], fill=250)
    d.polygon([(20,330), (135,252), (250,330)], fill=40)
    for x in range(34, 246, 30): d.rectangle([x,330,x+12,420], fill=50); d.rectangle([x-3,326,x+15,332], fill=70)
    d.rectangle([20,420,250,432], fill=44)
    for x, sd in ((60,2),(204,8)): figure(G, x, 468, 80, 'ouvrier', face=1 if x < 135 else -1, seed=sd)
    return G
@S('impossible', 'connaît', -.8, t1='La roue,', t2='*le moulin.*', ramp=PAPER)
def i2(t, lt, dur):
    G = fond(40, 130, 30, 135, 200, 180, 70, sol=20, soly=420); d = ImageDraw.Draw(G)
    d.polygon([(150,420), (160,250), (230,250), (242,420)], fill=34); d.polygon([(154,250), (195,216), (236,250)], fill=50)
    for k in range(4):
        a = t*1.2+k*math.pi/2; d.line([195,262, 195+66*math.cos(a), 262+66*math.sin(a)], fill=215, width=7)
    engrenage(G, 70, 380, 38, t*1.2, 120, 10, 6); return G
@S('impossible', 'personne', -.6, t1='Des dents', t2="*d'un millimètre.*", ramp=PAPER, num='≈ 1 mm', numw='millimètre', z=.3, cy=320)
def i3(t, lt, dur):
    G = atelier(t, 120); engrenage(G, 60, 390, 150, t*.06, 190, 64, 4)
    d = ImageDraw.Draw(G)
    d.ellipse([120,230,220,330], outline=255, width=5); d.line([205,316,250,366], fill=235, width=8); return G
@S('rayons', t1='Il faudra', t2='*un siècle.*', ramp=COLD, num=lambda t, lt: str(1901+int(104*ease(lt/2.4))), numcol=(190,230,255))
def r1(t, lt, dur):
    G = atelier(t, 90); bloc(G, 135, 330, 1.0); y = 262+int((t*60) % 136)
    d = ImageDraw.Draw(G); d.line([50,y,220,y], fill=255, width=2); return G
@S('rayons', 'scanner', -.8, t1='Au scanner,', t2='*elle parle.*', ramp=TOXIC, ban='DES DIZAINES D\'ENGRENAGES', banw='dizaines', col=(30,110,80), note='SCHÉMA SIMPLIFIÉ')
def r2(t, lt, dur):
    G = fond(6, 20, 6, 135, 290, 160, 70); y = 190+int(230*ease(lt/2.2))
    R = G.copy(); rouages(R, t*.3, 135, 300, 1.05)
    G.paste(R.crop((0,0,W,y)), (0,0)); P = G.copy(); bloc(P, 135, 300, 1.25); G.paste(P.crop((0,y,W,H)), (0,y))
    ImageDraw.Draw(G).line([20,y,250,y], fill=255, width=3); return G
@S('rayons', 'milliers', -.5, t1='Des milliers', t2='*de lettres.*', ramp=TOXIC, z=.22)
def r3(t, lt, dur):
    G = fond(6, 34, 6, 135, 290, 170, 80); d = ImageDraw.Draw(G); r = random.Random(5)
    greek = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
    n = int(230*clamp(lt/2.2)); k = 0
    for row in range(11):
        for col in range(17):
            
            l = r.randrange(120,255); x, y = 27+col*13.4, 186+row*22
            if k < n:
                for _ in range(3): d.line([x+r.choice((0,3,6)), y+r.choice((0,4,8)), x+r.choice((0,3,6)), y+r.choice((0,4,8))], fill=l, width=1)
            k += 1
    return G
def cosmos(G, t, lune_var=False):
    d = ImageDraw.Draw(G)
    for r in (50, 92, 124): d.ellipse([135-r, 300-r*.9, 135+r, 300+r*.9], outline=80)
    glow(G, 135, 300, 30, 120); d = ImageDraw.Draw(G); d.ellipse([124,289,146,311], fill=120)
    a = t*.5; x, y = 135+92*math.cos(a), 300+83*math.sin(a); glow(G, x, y, 28, 220); d = ImageDraw.Draw(G); d.ellipse([x-13,y-13,x+13,y+13], fill=255)
    b = t*1.3+(.55*math.sin(t*1.3) if lune_var else 0); x, y = 135+50*math.cos(b), 300+45*math.sin(b); d.ellipse([x-8,y-8,x+8,y+8], fill=190); d.ellipse([x-3,y-9,x+9,y+5], fill=60)
@S('ciel', t1='Tu tournes', t2='*une manivelle.*', ramp=DUSK)
def c1(t, lt, dur):
    G = atelier(t, 80); d = ImageDraw.Draw(G)
    d.rectangle([52,210,200,420], fill=30, outline=130, width=4)
    d.ellipse([72,240,180,348], outline=210, width=3); d.line([126,294,126+44*math.cos(t*.9),294+44*math.sin(t*.9)], fill=255, width=3); d.line([126,294,126+30*math.cos(t*2.6),294+30*math.sin(t*2.6)], fill=200, width=3)
    a = t*3.4; hx, hy = 226+22*math.cos(a), 320+22*math.sin(a); d.line([200,320,226,320], fill=190, width=6); d.line([226,320,hx,hy], fill=220, width=5); d.ellipse([hx-6,hy-6,hx+6,hy+6], fill=255)
    return G
@S('ciel', 'suit', -.8, t1='Le Soleil', t2='*et la Lune.*', ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def c2(t, lt, dur):
    G = fond(4, 24, 4); ciel(G, t, 90, 470); cosmos(G, t); return G
@S('ciel', 'reproduit', -.5, t1='La Lune', t2='*accélère, ralentit.*', ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def c3(t, lt, dur):
    G = fond(4, 24, 4); ciel(G, t, 90, 470); cosmos(G, t*1.4, True); return G
@S('eclipse', t1='Elle annonce', t2='*les éclipses.*', ramp=EMBER, z=.14)
def x1(t, lt, dur):
    G = fond(4, 30, 4); ciel(G, t, 90, 470); glow(G, 135, 290, 120, 190); d = ImageDraw.Draw(G)
    d.ellipse([85,240,185,340], fill=245); o = 150*(1-ease(since(t,'eclipse','éclipses',-.8)/2.4)); d.ellipse([86+o,241-o*.25,186+o,341-o*.25], fill=10); return G
@S('eclipse', 'cadran', -1.0, t1='Et même', t2='*les Jeux olympiques.*', size=72, ramp=SEPIA, ban='UN CADRAN DE 4 ANS', banw='Jeux')
def x2(t, lt, dur):
    G = atelier(t, 110); d = ImageDraw.Draw(G); d.ellipse([45,200,225,380], fill=24, outline=210, width=5)
    for k in range(4):
        a = k*math.pi/2; d.line([135,290,135+88*math.cos(a),290+88*math.sin(a)], fill=110, width=2)
        d.text((135+56*math.cos(a+math.pi/4), 290+56*math.sin(a+math.pi/4)), str(k+1), font=font(24), fill=230, anchor='mm')
    a = -math.pi/4+int(t*1.5)*math.pi/2; d.line([135,290,135+76*math.cos(a),290+76*math.sin(a)], fill=255, width=6); d.ellipse([127,282,143,298], fill=255); return G
@S('qui', t1='Qui l\'a', t2='*fabriquée ?*', ramp=SEPIA, punch='?', punchw='sait')
def q1(t, lt, dur):
    G = atelier(t, 100); rim(G, lambda d: [d.ellipse([105,200,165,262], fill=255), d.polygon([(70,440),(96,286),(135,262),(174,286),(200,440)], fill=255)], 14, 200)
    rouages(G, t*.4, 135, 390, .35); return G
@S('qui', 'donc', -.8, t1="D'autres machines,", t2="*d'autres artisans.*", size=68, ramp=SEPIA)
def q2(t, lt, dur):
    G = atelier(t, 100); d = ImageDraw.Draw(G)
    d.rectangle([10,398,260,408], fill=90); figure(G, 52, 448, 130, 'ouvrier', face=1, seed=4); figure(G, 224, 448, 130, 'ouvrier', face=-1, seed=6)
    for i, (x, y) in enumerate(((68,240), (135,290), (204,232))):
        if lt > .3+i*.7: rouages(G, t+i, x, y, .34)
    return G
@S('qui', 'disparu', -1.0, t1='Presque tout', t2='*a disparu.*', ramp=EMBER, ban='SANS DOUTE FONDU', banw='fondu', banoff=-1.2)
def q3(t, lt, dur):
    G = fond(4, 24, 4, 135, 420, 190, 150); d = ImageDraw.Draw(G)
    d.polygon([(70,330),(200,330),(180,420),(90,420)], fill=50); d.ellipse([70,318,200,344], fill=220)
    for i in range(3):
        u = clamp(lt/3-i*.2); engrenage(G, 96+i*40, 160+170*u, 22*(1-u*.6), t*2+i, int(200*(1-u*.4)))
    motes(G, t, 90, 240); return G
@S('fin', t1='Plus de', t2='*mille ans.*', ramp=PAPER, ban="AVANT DE REVOIR ÇA EN EUROPE", banw='Europe', bs=54)
def f1(t, lt, dur):
    G = fond(20, 80, 14, 135, 240, 170, 90, sol=16, soly=430); d = ImageDraw.Draw(G)
    d.line([30,300,30+210*ease(lt/2.6),300], fill=240, width=4)
    for x, l in ((30,'Antiquité'),(240,'Moyen Âge')):
        d.ellipse([x-6,294,x+6,306], fill=255 if x < 30+210*ease(lt/2.6)+1 else 80)
    rouages(G, t, 52, 222, .34); rouages(G, t, 208, 384, .34); return G
@S('fin', 'Nous', -.6, t1='Parfois,', t2='*on oublie.*', ramp=COLD)
def f2(t, lt, dur):
    G = atelier(t, 80); rouages(G, t*(1-ease(lt/dur)), 135, 300, 1.0, 1-.6*ease(lt/dur)); motes(G, t, 90, 180); return G
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="QU'EST-CE QU'ON POURRAIT PERDRE ?", banw='perdre', banoff=-1.4, bs=52, z=.14)
def f3(t, lt, dur):
    G = fond(8, 50, 8, 135, 250, 160, 100, sol=14, soly=420); ciel(G, t, 80, 250)
    figure(G, 78, 452, 160, 'ouvrier', face=1, seed=11); bloc(G, 200, 400, .55); return G

cover_std(lambda: (lambda G: (rouages(G, .7, 135, 320, 1.05), G)[-1])(fond(8, 50, 8, 135, 300, 160, 100)), 'MACHINE', 'IMPOSSIBLE', 'ANTICYTHÈRE', SEPIA)
go([('h1', .1, 'Sub drop, long', .6), ('t1_', .1, 'Cinematic thunderclap, big', .4), ('t3_', .1, 'Splash', .6), ('b1', .9, 'Cinematic metal hit, big', .4),
    ('b2', .2, 'Ratchet, heavy', .7), ('r2', .1, 'Scan, clear', .5), ('c1', .1, 'Ratchet, light', .7), ('x1', .1, 'Riser, 2 s, strong', .3), ('f3', .2, 'Clock ticking', .35)])
