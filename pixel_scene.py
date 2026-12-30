"""Les dix jours effacés de 1582."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

def page(G, x, y, w, jour, mois, lum=225):
    d = ImageDraw.Draw(G); h = w*1.2
    d.rectangle([x-w/2+5, y-h/2+5, x+w/2+5, y+h/2+5], fill=4); d.rectangle([x-w/2, y-h/2, x+w/2, y+h/2], fill=lum, outline=20, width=2)
    d.rectangle([x-w/2, y-h/2, x+w/2, y-h/2+h*.24], fill=90); d.text((x, y-h/2+h*.12), mois, font=font(max(8, int(w*.14))), fill=250, anchor='mm')
    d.text((x, y+h*.12), str(jour), font=font(int(w*.56)), fill=16, anchor='mm')
def grille(G, barres, x0=30, y0=210):
    d = ImageDraw.Draw(G); d.rectangle([x0-8, y0-28, x0+218, y0+180], fill=218, outline=30, width=2)
    d.rectangle([x0-8, y0-28, x0+218, y0-4], fill=90); d.text((x0+105, y0-16), 'DÉCEMBRE 1582', font=font(13), fill=250, anchor='mm')
    for j in range(1, 32):
        c, l = (j-1) % 7, (j-1)//7; x, y = x0+c*31+15, y0+l*36+14
        d.text((x, y), str(j), font=font(15), fill=20, anchor='mm')
        if 10 <= j <= 19 and j-10 < barres:
            d.line([x-11, y-11, x+11, y+11], fill=60, width=3); d.line([x+11, y-11, x-11, y+11], fill=60, width=3)
def chambre(t, lune=True, a=80):
    G = fond(6, 30, 8, 200, 230, 110, a, sol=12, soly=420); d = ImageDraw.Draw(G)
    d.rectangle([156,180,240,286], fill=40, outline=130, width=3); d.line([198,180,198,286], fill=130, width=2)
    if lune: d.ellipse([168,196,192,220], fill=240)
    else: glow(G, 196, 232, 60, 220)
    return G
def lit(G, t, dort=True):
    rim(G, lambda d: [d.rectangle([30,390,230,418], fill=255), d.rectangle([30,330,44,440], fill=255), d.rectangle([216,370,230,440], fill=255),
                      d.ellipse([52,358,92,396], fill=255), d.polygon([(86,394),(100,368+math.sin(t*1.6)*3),(216,378),(216,394)], fill=255)], 30, 180)
def soleil_terre(G, t, a, ecart=0.0):
    d = ImageDraw.Draw(G); d.ellipse([37,224,233,376], outline=110, width=2); glow(G, 135, 300, 60, 220); d = ImageDraw.Draw(G); d.ellipse([115,280,155,320], fill=255)
    x, y = 135+98*math.cos(a), 300+76*math.sin(a); d.ellipse([x-10,y-10,x+10,y+10], fill=190, outline=250)
    if ecart: x, y = 135+98*math.cos(a-ecart), 300+76*math.sin(a-ecart); d.ellipse([x-10,y-10,x+10,y+10], outline=250, width=2)

@S('hook', t1='Imagine.', t2='*Tu t\'endors.*', ramp=DUSK, z=.14, cy=330)
def h1(t, lt, dur):
    G = chambre(t); lit(G, t); page(G, 72, 250, 70, 9, 'DÉC.')
    for i in range(3):
        u = (t*.35+i/3) % 1; ImageDraw.Draw(G).text((90+u*30, 340-u*70), 'z', font=font(10+int(12*u)), fill=int(250-110*u))
    return G
@S('hook', 'réveilles', -.5, t1='Le lendemain,', t2='*nous sommes le 20.*', size=72, ramp=PAPER, punch='10 JOURS', punchw='Dix', py=1480)
def h2(t, lt, dur):
    G = chambre(t, lune=False, a=150); n = 9+int(11*clamp(since(t,'hook','nous',-.2)/.9)); page(G, 135, 320, 120, n, 'DÉCEMBRE'); return G
@S('hook', 'film', -.9, t1='En France,', t2="*c'est arrivé.*", ramp=COLD)
def h3(t, lt, dur):
    k = clamp(lt/dur); cam = Cam(2.5, 46.6, 17+4*k, cy=300); im = carte(cam, {'France': (90,130,220)}); return im
@S('annee', t1='Pour comprendre,', t2='*remontons.*', ramp=SEPIA, ban='16 SIÈCLES EN ARRIÈRE', banw='seize')
def a1(t, lt, dur):
    G = fond(8, 50, 8, 135, 300, 160, 110); d = ImageDraw.Draw(G)
    for i in range(14):
        y = 200+((i*30+t*(120 if 0 < since(t,'annee','remonter') < 2.2 else 8)) % 270); d.line([40,y,230,y], fill=90); d.rectangle([128,y-4,142,y+4], fill=200)
    return G
@S('annee', 'homme', -1.0, t1='Un homme :', t2='*Jules César.*', ramp=EMBER, ban='ROME, ANTIQUITÉ', banw='César')
def a2(t, lt, dur):
    G = fond(8, 90, 10, 135, 250, 150, 130)
    d = ImageDraw.Draw(G)
    for x in (24, 222): d.rectangle([x,180,x+24,440], fill=34); d.rectangle([x-5,172,x+29,184], fill=70)
    rim(G, lambda d: profile(d, 128, 290, 108), 14, 235, (4,-2))
    d = ImageDraw.Draw(G)
    for i in range(12):
        a = -2.9+i*.17; x, y = 128+62*math.cos(a), 258+70*math.sin(a); d.ellipse([x-9,y-4,x+9,y+4], fill=190, outline=40)
    return G
@S('cesar', t1='365 jours,', t2='*plus un tous les 4 ans.*', size=64, ramp=SEPIA)
def c1(t, lt, dur):
    G = fond(8, 50, 8)
    for i in range(4):
        u = clamp((lt-.3-i*.55)/.35)
        if u > 0: page(G, 48+i*58, 300-20*(1-u), 50, 366 if i == 3 else 365, f'AN {i+1}', 245 if i == 3 else 190)
    return G
@S('cesar', 'simple', -.9, t1='Simple, propre,', t2='*et faux.*', ramp=SEPIA, punch='FAUX', punchw='faux', py=1450)
def c2(t, lt, dur):
    G = fond(8, 56, 8); page(G, 135, 300, 130, 365, 'UNE ANNÉE')
    if since(t,'cesar','faux') > 0:
        d = ImageDraw.Draw(G); d.line([60,220,210,390], fill=30, width=9)
    return G
@S('erreur', t1='La Terre', t2='*tourne autour du Soleil.*', size=64, ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def e1(t, lt, dur):
    G = fond(4, 20, 4); ciel(G, t, 80, 460); soleil_terre(G, t, t*1.2); return G
@S('erreur', 'différence', -.7, t1='Chaque année,', t2="*une petite erreur.*", ramp=DUSK, num='≈ 11 min', numw='onze', note='SCHÉMA SIMPLIFIÉ')
def e2(t, lt, dur):
    G = fond(4, 20, 4); ciel(G, t, 80, 460); soleil_terre(G, t, t*.9, .35); return G
@S('erreur', 'Personne', -.3, t1='Personne', t2='*ne les sent.*', ramp=COLD)
def e3(t, lt, dur):
    G = fond(6, 40, 6, sol=14, soly=420); d = ImageDraw.Draw(G); d.ellipse([60,225,210,375], fill=26, outline=220, width=5)
    for i in range(12):
        a = i*math.pi/6; d.line([135+60*math.cos(a),300+60*math.sin(a),135+70*math.cos(a),300+70*math.sin(a)], fill=220, width=2)
    a = -math.pi/2+1.15*ease(lt/dur); d.line([135,300,135+62*math.cos(a),300+62*math.sin(a)], fill=255, width=4); d.line([135,300,135+40,300], fill=220, width=5)
    figure(G, 42, 448, 110, 'femme', face=1, seed=3); figure(G, 228, 448, 110, 'monsieur', face=-1, seed=5); return G
@S('derive', t1='Mais elles', t2="*s'accumulent.*", ramp=EMBER)
def d1(t, lt, dur):
    G = fond(8, 70, 10, 135, 330, 150, 110); n = int(clamp(lt/max(dur-1,1))*10)
    for i in range(n): page(G, 46+(i % 5)*45, 285+(i//5)*66, 38, i+1, 'JOUR')
    return G
@S('derive', 'bout', -.6, t1='16 siècles plus tard :', t2='*10 jours de retard.*', size=64, ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def d2(t, lt, dur):
    G = fond(6, 36, 6); d = ImageDraw.Draw(G)
    d.text((36,238), 'CIEL', font=font(14), fill=255, anchor='lm'); d.text((36,338), 'CALENDRIER', font=font(14), fill=255, anchor='lm')
    u = ease(lt/2.4)
    for y in (264, 364):
        d.line([30,y,240,y], fill=140, width=3)
        for x in range(30, 241, 21): d.line([x,y-6,x,y+6], fill=140)
    for x, y in ((210, 264), (210-105*u, 364)): d.ellipse([x-12,y-12,x+12,y+12], fill=255)
    d.line([210,280,210,348], fill=110); return G
@S('derive', 'printemps', -.5, t1='Le printemps', t2='*est décalé.*', ramp=TEAL)
def d3(t, lt, dur):
    G = fond(30, 110, 20, 190, 220, 120, 100, sol=18, soly=410); d = ImageDraw.Draw(G)
    d.rectangle([96,300,110,420], fill=20); d.line([103,330,60,280], fill=20, width=7); d.line([103,320,150,268], fill=20, width=7)
    r = random.Random(8)
    for i in range(int(clamp(lt/2.4)*90)):
        x, y = 104+r.uniform(-72,72), 268+r.uniform(-52,44); d.ellipse([x-4,y-4,x+4,y+4], fill=r.randrange(180,255))
    page(G, 214, 250, 56, '?', 'MARS'); return G
@S('pape', t1='Pâques dépend', t2='*du printemps.*', ramp=SEPIA)
def p1(t, lt, dur):
    G = fond(10, 70, 10, 135, 220, 130, 140, sol=16, soly=420); d = ImageDraw.Draw(G)
    d.rectangle([60,270,210,420], fill=34); d.pieslice([60,210,210,330], 180, 360, fill=46); d.line([135,178,135,214], fill=230, width=4); d.line([124,190,146,190], fill=230, width=4)
    d.rectangle([118,360,152,420], fill=150)
    for x in (80,170): d.pieslice([x,300,x+22,324], 180, 360, fill=190); d.rectangle([x,312,x+22,346], fill=190)
    return G
@S('pape', 'pape', -.6, t1='Grégoire XIII', t2='*va trancher.*', ramp=EMBER, ban='PAPE DE 1572 À 1585', banw='Grégoire')
def p2(t, lt, dur):
    G = fond(8, 70, 10, 135, 240, 150, 130, sol=16, soly=440)
    rim(G, lambda d: [d.polygon([(112,212),(135,148),(158,212)], fill=255), d.ellipse([113,204,157,250], fill=255), d.polygon([(70,440),(104,252),(166,252),(200,440)], fill=255),
                      d.line([196,190,206,440], fill=255, width=5), d.line([182,208,212,206], fill=255, width=4)], 40, 235)
    d = ImageDraw.Draw(G); d.line([135,262,135,330], fill=250, width=3); d.line([118,282,152,282], fill=250, width=3); return G
@S('pape', 'ralentir', -.7, t1='Il va couper', t2='*le temps.*', ramp=EMBER, shake=lambda lt: 0)
def p3(t, lt, dur):
    G = fond(8, 50, 8); u = ease(clamp(since(t,'pape','couper')/.5)); d = ImageDraw.Draw(G)
    for i in range(7): page(G, 27+i*36, 300+(46*u if i in (2,3,4) else 0), 32, 3+i, 'J')
    a = since(t,'pape','couper',-.6); x = 40+200*clamp(a/.8); d = ImageDraw.Draw(G); d.line([x-14,238,x+14,268], fill=255, width=5); d.line([x+14,238,x-14,268], fill=255, width=5); d.ellipse([x-24,224,x-10,240], outline=255, width=3); d.ellipse([x+10,224,x+24,240], outline=255, width=3)
    return G
@S('coupe', t1='Jeudi 4,', t2='*puis vendredi 15.*', ramp=PAPER, ban='ROME, OCTOBRE 1582', banw='Rome', col=(150,90,30))
def k1(t, lt, dur):
    G = fond(20, 80, 16, 135, 300, 170, 80); u = clamp(since(t,'coupe','suivi',-.2)/.5)
    page(G, 76, 310, 96, 4, 'OCT.', 225 if u < .5 else 150)
    if u > 0: page(G, 194, 310-30*(1-u), 104, 15, 'OCT.', 245)
    return G
@S('coupe', 'France', -.5, t1='En France :', t2='*en décembre.*', ramp=PAPER)
def k2(t, lt, dur):
    G = fond(20, 70, 16); grille(G, int(clamp((lt-.6)/2.6)*10)); return G
@S('coupe', 'anniversaires', -.5, t1='Rayés', t2="*d'un trait.*", ramp=EMBER, ban='10 → 19 DÉCEMBRE', banw='rayés')
def k3(t, lt, dur):
    G = fond(8, 50, 8)
    for i in range(10):
        a = clamp(lt-.2-i*.22, 0, 3); page(G, 46+(i % 5)*45, 260+(i//5)*66+a*a*26, 38, 10+i, 'DÉC.')
    return G
@S('monde', t1='Tout le monde', t2="*n'obéit pas.*", ramp=COLD)
def m1(t, lt, dur): return globe_plan(t, R=104, lon=-10, lat=40, v=12)
@S('monde', 'Angleterre', -.7, t1="L'Angleterre", t2='*attend 1752.*', ramp=COLD)
def m2(t, lt, dur):
    cam = Cam(-2, 54, 19+2*clamp(lt/dur), cy=300); return carte(cam, {'United Kingdom': (230,120,90)})
@S('monde', 'Russie', -.6, t1='La Russie', t2='*attend 1918.*', ramp=COLD)
def m3(t, lt, dur):
    cam = Cam(70, 60, 2.1+.2*clamp(lt/dur), cy=300); return carte(cam, {'Russia': (230,120,90)})
@S('monde', 'Voilà', -.3, t1="Révolution d'Octobre :", t2='*en novembre.*', size=64, ramp=EMBER)
def m4(t, lt, dur):
    G = fond(10, 100, 14, 135, 240, 160, 130, sol=16, soly=430)
    for x in range(20, 260, 30): figure(G, x, 448, 100, 'ouvrier', face=1, seed=x, light=200)
    u = since(t,'monde','novembre',-.4); page(G, 135, 260, 100, 7 if u > 0 else 25, 'NOV. 1917' if u > 0 else 'OCT. 1917'); return G
@S('auj', t1='Ce calendrier,', t2='*c\'est le tien.*', ramp=TEAL)
def j1(t, lt, dur):
    G = fond(8, 60, 8, sol=14, soly=420); rim(G, lambda d: d.rounded_rectangle([86,190,184,410], 14, fill=255), 30, 230)
    page(G, 135, 300, 70, 31, 'DÉC.'); figure(G, 40, 448, 120, 'femme', face=1, seed=9); return G
@S('auj', 'Demain', -.3, t1='Demain,', t2="*on change d'année.*", size=72, ramp=DUSK)
def j2(t, lt, dur):
    G = fond(4, 30, 4, 135, 420, 190, 90, sol=10, soly=430); ciel(G, t, 60, 300); d = ImageDraw.Draw(G)
    for k, (x, y) in enumerate(((66,230),(198,260),(130,190))):
        u = (t*.55+k*.33) % 1
        for i in range(18):
            a = i*math.pi/9; r = 6+52*u; d.line([x+r*.6*math.cos(a), y+r*.6*math.sin(a), x+r*math.cos(a), y+r*math.sin(a)], fill=int(255-200*u), width=2)
    page(G, 135, 350, 90, 1, 'JANVIER'); return G
@S('auj', 'date', -.6, t1='Corrigée,', t2='*négociée.*', ramp=SEPIA)
def j3(t, lt, dur):
    G = fond(10, 60, 10); page(G, 135, 300, 140, 1, 'JANVIER'); d = ImageDraw.Draw(G); a = math.sin(t*3)*22
    d.line([170+a,360,230+a,440], fill=80, width=10); d.line([170+a,360,178+a,371], fill=255, width=10); return G
@S('fin', t1='Le temps', t2='*est-il fixe ?*', ramp=COLD)
def f1(t, lt, dur):
    G = fond(6, 40, 6); d = ImageDraw.Draw(G)
    d.polygon([(95,200),(175,200),(141,300),(175,400),(95,400),(129,300)], outline=230, width=4)
    u = clamp(lt/dur); d.polygon([(104+22*u,215+60*u),(166-22*u,215+60*u),(135,296)], fill=190); d.polygon([(135-34*u,398),(135+34*u,398),(135,398-60*u)], fill=190)
    d.line([135,300,135,396], fill=220, width=1); motes(G, t, 40, 200); return G
@S('fin', 'dates', -.5, t1="C'est nous", t2='*qui les inventons.*', size=72, ramp=PAPER)
def f2(t, lt, dur):
    G = fond(20, 70, 16)
    r = random.Random(4)
    for i in range(14): page(G, r.randrange(30,240), (r.randrange(180,450)+t*14*(1+i % 3)) % 320+160, 40, r.randrange(1,31), '')
    return G
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="QUELS JOURS GARDERAIS-TU ?", banw='voudrais', banoff=-1.0, bs=54, z=.14)
def f3(t, lt, dur):
    G = chambre(t); figure(G, 76, 430, 150, 'femme', face=1, seed=12, light=235); grille_ = None
    page(G, 190, 360, 74, 20, 'DÉC.'); return G

cover_std(lambda: (lambda G: (page(G, 135, 330, 150, 20, 'DÉCEMBRE'), G)[-1])(fond(10, 90, 12, 135, 300, 170, 130)), '10 JOURS', 'EFFACÉS', 'DÉCEMBRE 1582', EMBER)
go([('h2', .2, 'Riser, 1 s, strong', .4), ('h2', 1.0, 'Page turn', .9), ('a1', .2, 'Clock ticking', .4), ('c1', .3, 'Count-up, short', .5), ('d1', .1, 'Fast ticking', .35),
    ('p3', 1.0, 'Scissors', .9), ('k3', .2, 'Paper slide', .8), ('j2', .2, 'Firework', .4), ('f1', .1, 'Sub drop, long', .45)])
