"""Le chat de Schrödinger. python3 pixel_scene.py check | render muet.mp4"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

def chat(G, x, y, s, t, mort=False, val=10, edge=215):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    if mort:
        rim(G, lambda d: [d.ellipse([*P(-34,-18), *P(26,4)], fill=255), d.ellipse([*P(16,-20), *P(46,4)], fill=255),
                          d.polygon([P(36,-18), P(48,-30), P(46,-10)], fill=255), d.line([P(-30,-4), P(-54,4)], fill=255, width=max(2,int(6*s)))], val, edge)
        d = ImageDraw.Draw(G)
        for dx in (26, 36): d.line([P(dx-3,-12), P(dx+3,-6)], fill=250); d.line([P(dx+3,-12), P(dx-3,-6)], fill=250)
    else:
        q = math.sin(t*3)*7
        rim(G, lambda d: [d.ellipse([*P(-22,-44), *P(22,4)], fill=255), d.ellipse([*P(-18,-72), *P(18,-38)], fill=255),
                          d.polygon([P(-17,-60), P(-16,-84), P(-3,-70)], fill=255), d.polygon([P(17,-60), P(16,-84), P(3,-70)], fill=255),
                          d.line([P(18,-2), P(36,-8), P(38+q*.4,-32+q)], fill=255, width=max(2,int(6*s)))], val, edge)
        d = ImageDraw.Draw(G); o = 0 if math.sin(t*1.7) > .96 else 1
        for dx in (-7, 7):
            if o: d.ellipse([*P(dx-3,-59), *P(dx+3,-52)], fill=255); d.line([P(dx,-58), P(dx,-53)], fill=10)
            else: d.line([P(dx-3,-55), P(dx+3,-55)], fill=250)
def boite(G, x, y, w, h, ouvert=0.0, lum=(30,150)):
    solid(G, lambda d: d.rectangle([x-w/2, y-h, x+w/2, y], fill=255), lum[0], lum[1], 6)
    d = ImageDraw.Draw(G)
    for k in (-.3, .3): d.line([x+k*w, y-h+4, x+k*w, y-4], fill=lum[0]+10, width=2)
    a = -ouvert*1.9
    d.line([x-w/2-4, y-h-2, x-w/2-4+(w+8)*math.cos(a), y-h-2+(w+8)*math.sin(a)], fill=lum[1], width=7)
def atome(G, x, y, r, t, double=0.0):
    d = ImageDraw.Draw(G)
    for off in ((-double, double) if double > 0 else (0,)):
        cx = x+off*r*1.5
        glow(G, cx, y, r*.9, 150); d = ImageDraw.Draw(G)
        for k in range(3):
            an = k*math.pi/3; pts = []
            for i in range(41):
                a = i*2*math.pi/40; px, py = r*math.cos(a), r*.34*math.sin(a)
                pts.append((cx+px*math.cos(an)-py*math.sin(an), y+px*math.sin(an)+py*math.cos(an)))
            d.line(pts, fill=130)
            a = t*3+k*2.1; px, py = r*math.cos(a), r*.34*math.sin(a)
            ex, ey = cx+px*math.cos(an)-py*math.sin(an), y+px*math.sin(an)+py*math.cos(an); d.ellipse([ex-3,ey-3,ex+3,ey+3], fill=255)
        d.ellipse([cx-6, y-6, cx+6, y+6], fill=240)
def montage(G, t, lt, frappe):
    """atome, détecteur, marteau, fiole ; frappe : 0 à 1."""
    d = ImageDraw.Draw(G); d.rectangle([10, 372, 260, 380], fill=110)
    atome(G, 44, 320, 28, t)
    solid(G, lambda d: d.rectangle([86, 322, 128, 372], fill=255), 30, 170)
    d = ImageDraw.Draw(G); d.arc([93, 330, 121, 358], 180, 360, fill=250, width=2); an = -2.4+(1.8*frappe if frappe else math.sin(t*7)*.06)
    d.line([107, 344, 107+13*math.cos(an), 344+13*math.sin(an)], fill=255, width=2)
    a = -1.75+1.75*ease(frappe); hx, hy = 160+52*math.cos(a), 344+52*math.sin(a)
    d.line([160, 372, 160, 344], fill=150, width=5); d.line([160, 344, hx, hy], fill=200, width=4)
    solid(G, lambda d: d.ellipse([hx-12, hy-9, hx+12, hy+9], fill=255), 30, 220, 3)
    d = ImageDraw.Draw(G)
    if frappe < .95:
        d.polygon([(206,372), (200,352), (208,342), (208,330), (218,330), (218,342), (226,352), (220,372)], outline=245); d.polygon([(203,370), (202,355), (224,355), (223,370)], fill=170)
    else:
        r = random.Random(2)
        for i in range(16): x = 213+r.uniform(-30,30); y = 372-r.uniform(0,16); d.polygon([(x,y), (x+4,y-6), (x+7,y)], fill=220)
def salle(t, ramp_mil=44, a=90): return fond(6, ramp_mil, 8, 135, 260, 150, a, sol=14, soly=392)

@S('hook', t1='Regarde cette', t2='*boîte.*', ramp=DUSK, z=.14, cy=330)
def h1(t, lt, dur):
    G = salle(t); beam(G, 135, 60, 420, 8, 90, 80); boite(G, 135, 392, 120, 96); motes(G, t, 50, 170); return G
@S('hook', 'chat', -.5, t1='Il y a', t2='*un chat.*', ramp=DUSK)
def h2(t, lt, dur):
    G = salle(t); boite(G, 135, 420, 130, 60, ouvert=ease(lt/1.2)*.9); chat(G, 135, 360, 1.2, t); return G
@S('hook', 'pendant', -.4, t1='Mort et vivant', t2='*en même temps ?*', ramp=COLD, punch='LES DEUX ?', punchw='même', py=640)
def h3(t, lt, dur):
    G = salle(t); chat(G, 80, 370, 1.1, t); chat(G, 196, 372, 1.0, t, mort=True)
    d = ImageDraw.Draw(G)
    for y in range(130, 400, 9): d.line([135, y, 135, y+4], fill=180 if math.sin(t*5+y) > 0 else 90)
    return G
@S('annee', t1='Nous sommes en', size=72, num='1935', numw='1935', ramp=SEPIA)
def a1(t, lt, dur):
    G = fond(10, 50, 8, 190, 250, 120, 110, sol=16, soly=420); bibli(G, ys=(180,244,308))
    figure(G, 100, 448, 170, 'docteur', face=1, seed=3, light=235); return G
@S('annee', 'quelque', -.6, t1='Sa propre science', t2='*le dérange.*', size=72, ramp=SEPIA, ban='ERWIN SCHRÖDINGER', banw='quelque', col=(150,90,30))
def a2(t, lt, dur):
    G = fond(8, 36, 8, 135, 240, 140, 90)
    rim(G, lambda d: profile(d, 120, 280, 100), 18, 215, (4,-2))
    d = ImageDraw.Draw(G); d.ellipse([148,232,176,258], outline=235, width=2)
    for i in range(3): atome(G, 214, 180+i*76, 16, t+i*2)
    return G
@S('petit', t1='Regarde', t2='*très petit.*', ramp=TEAL, z=.5, cy=300)
def p1(t, lt, dur):
    G = fond(4, 30, 4, 135, 300, 150, 90); atome(G, 135, 300, 26+60*ease(lt/dur), t); motes(G, t, 90, 150); return G
@S('petit', 'niveau', -.4, t1='Les règles', t2='*changent.*', ramp=TEAL, ban='UN ATOME', banw='atome')
def p2(t, lt, dur):
    G = fond(4, 24, 4, 135, 290, 150, 90); atome(G, 135, 290, 86, t*1.4); return G
@S('petit', 'mesure', -.6, t1='Deux états', t2='*à la fois.*', ramp=TEAL, ban='SUPERPOSITION', banw='appellent', col=(30,120,110))
def p3(t, lt, dur):
    G = fond(4, 24, 4, 135, 290, 160, 80); atome(G, 135, 290, 52, t, double=ease(lt/1.6)*.95+math.sin(t*4)*.05); return G
@S('piege', t1='Il imagine', t2='*un piège.*', ramp=EMBER, note='EXPÉRIENCE DE PENSÉE')
def g1(t, lt, dur):
    G = salle(t, 60, 100); figure(G, 62, 440, 150, 'docteur', face=1, seed=3, arms=[None,(118,348)])
    boite(G, 182, 408, 110, 92); return G
@S('piege', 'Aucun', -.3, t1='Aucun chat', t2="*n'a été enfermé.*", size=72, ramp=PAPER, ban="TOUT EST DANS SA TÊTE", banw='tête', bs=60)
def g2(t, lt, dur):
    G = fond(20, 60, 16, 140, 250, 160, 90)
    rim(G, lambda d: profile(d, 90, 340, 92), 30, 225, (4,-2))
    d = ImageDraw.Draw(G)
    for x, y, r in ((152,268,6), (166,248,10), (196,200,56)): d.ellipse([x-r,y-r,x+r,y+r], fill=190, outline=20)
    chat(G, 196, 232, .7, t, val=25, edge=60); return G
@S('piege', 'Dans', -.3, t1='Un atome, un marteau,', t2='*du poison.*', size=70, ramp=EMBER, note='SCHÉMA SIMPLIFIÉ')
def g3(t, lt, dur):
    G = salle(t, 30, 70); n = since(t,'piege','atome')
    montage(G, t, lt, 0); d = ImageDraw.Draw(G)
    for i, w in enumerate(('atome','détecteur','marteau','fiole')):
        x = (44, 107, 185, 213)[i]
        if since(t,'piege',w) < 0: d.rectangle([x-30, 270, x+30, 371], fill=30)
    return G
@S('meca', t1="L'atome se", t2='*désintègre.*', ramp=EMBER)
def m1(t, lt, dur):
    G = salle(t, 30, 70); montage(G, t, lt, 0); k = since(t,'meca','détecteur',-.4)
    if k > 0:
        d = ImageDraw.Draw(G); u = clamp(k/.7); x = 44+63*u; d.ellipse([x-5, 318, x+5, 328], fill=255); glow(G, x, 323, 24, 180)
    return G
@S('meca', 'marteau', -.5, t1='La fiole', t2='*se brise.*', ramp=TOXIC, shake=lambda lt: 2 if .9 < lt < 1.3 else 0, z=.06)
def m2(t, lt, dur):
    G = salle(t, 30, 70); f = clamp((lt-.4)/.5); montage(G, t, lt, f)
    if f >= .95: smoke(G, t, 180, 372, 110)
    return G
@S('meca', 'reste', -.8, t1="Sinon, rien.", t2='*Il dort.*', ramp=COLD)
def m3(t, lt, dur):
    G = salle(t, 40, 80); boite(G, 135, 420, 150, 50, ouvert=1); 
    rim(G, lambda d: [d.ellipse([88,338,184,376], fill=255), d.ellipse([160,324,206,366], fill=255), d.polygon([(166,334),(170,312),(182,328)], fill=255), d.polygon([(186,328),(200,314),(202,338)], fill=255)], 14, 200)
    d = ImageDraw.Draw(G); d.arc([172,338,182,348], 20, 160, fill=250); d.arc([188,338,198,348], 20, 160, fill=250)
    for i in range(3):
        u = (t*.4+i/3) % 1; d.text((206+u*26, 306-u*80), 'z', font=font(10+int(14*u)), fill=int(255-120*u))
    return G
@S('double', t1='Tu vois', t2='*le problème ?*', ramp=DUSK)
def d1(t, lt, dur):
    G = salle(t, 50, 90); atome(G, 135, 280, 46, t, double=.95); return G
@S('double', 'détecteur', -.7, t1='Alors tout', t2='*est double.*', ramp=DUSK)
def d2(t, lt, dur):
    G = salle(t, 30, 60)
    A_ = G.copy(); montage(A_, t, lt, 0); B_ = G.copy(); montage(B_, t, lt, 1)
    off = int(4+3*math.sin(t*3)); B_ = Image.fromarray(np.roll(np.array(B_), off, 1))
    return Image.blend(A_, B_, .5)
@S('double', 'chat', -.5, t1='Et le chat ?', t2='*Mort et vivant.*', ramp=COLD, punch='?', punchw='jusqu')
def d3(t, lt, dur):
    G = salle(t, 50, 100)
    A_ = G.copy(); chat(A_, 135, 380, 1.7, t); B_ = G.copy(); chat(B_, 135, 380, 1.7, t, mort=True)
    return Image.blend(A_, B_, .5+.35*math.sin(t*2.6))
@S('absurde', t1='Pour lui,', t2="*c'est absurde.*", ramp=SEPIA)
def b1(t, lt, dur):
    G = fond(10, 56, 8, 200, 240, 130, 100, sol=16, soly=410)
    d = ImageDraw.Draw(G); d.rectangle([20,140,250,262], fill=26, outline=90, width=4)
    boite(G, 70, 236, 40, 30); chat(G, 180, 240, .5, t, val=20, edge=180)
    figure(G, 135, 448, 160, 'docteur', face=1, seed=3, arms=[None,(186,296)]); return G
@S('absurde', 'collègues', -.8, t1='Regardez où mène', t2='*votre théorie.*', size=72, ramp=SEPIA, ban='UN TRUC NOUS ÉCHAPPE', banw='quelque', bs=56)
def b2(t, lt, dur):
    G = fond(10, 56, 8, 135, 250, 150, 100, sol=16, soly=400)
    for x, k, sd, fc in ((36,'monsieur',5,1), (84,'bourgeois',6,1), (196,'vieux',7,-1), (240,'pasteur' if False else 'monsieur',8,-1)):
        figure(G, x, 438, 118, k, face=fc, seed=sd)
    boite(G, 139, 420, 58, 52); return G
@S('mesure', t1='Quand le hasard', t2='*se décide ?*', size=72, ramp=COLD)
def s1(t, lt, dur):
    G = fond(6, 40, 6, 135, 260, 160, 90); ciel(G, t, 60)
    for i, (x, y) in enumerate(((70,230),(200,230),(135,350))):
        u = clamp((lt-.2-i*.7)/.4)
        if u > 0:
            d = ImageDraw.Draw(G); d.ellipse([x-30*u,y-30*u,x+30*u,y+30*u], outline=220, width=3); d.text((x, y), '?', font=font(30), fill=255, anchor='mm')
    return G
@S('mesure', 'bien', -.8, t1='Deux mondes,', t2='*deux chats ?*', ramp=DUSK)
def s2(t, lt, dur):
    G = fond(6, 36, 6, 135, 300, 160, 80); u = ease(lt/2.0); d = ImageDraw.Draw(G)
    d.line([135,460,135,380], fill=200, width=4); d.line([135,380,135-70*u,380-70*u], fill=200, width=4); d.line([135,380,135+70*u,380-70*u], fill=200, width=4)
    chat(G, 135-72*u, 300-10*u, .8, t); chat(G, 135+72*u, 300-10*u, .8, t, mort=True); return G
@S('labo', t1='Et là, ça devient', t2='*étrange.*', ramp=TEAL)
def l1(t, lt, dur):
    G = fond(6, 40, 6, 135, 270, 140, 110, sol=14, soly=410)
    for y in (300, 326, 352):
        d = ImageDraw.Draw(G); d.line([20, y, 250, y], fill=200 if math.sin(t*9+y) > -.5 else 120, width=1)
    for x in (30, 240): solid(G, lambda d: d.rectangle([x-14, 280, x+14, 372], fill=255), 24, 160)
    figure(G, 135, 448, 130, 'docteur', face=1, seed=9)
    return G
@S('labo', 'Pas', -.4, t1='Pas un chat.', t2='*Des particules.*', ramp=TEAL)
def l2(t, lt, dur):
    G = fond(4, 24, 4, 135, 290, 160, 80)
    d = ImageDraw.Draw(G)
    for i in range(6):
        x = 40+i*38; y = 290+math.sin(t*3+i*1.3)*14; glow(G, x, y, 24, 170); d = ImageDraw.Draw(G); d.ellipse([x-7,y-7,x+7,y+7], fill=255)
    return G
@S('labo', '2012', -.3, t1='Prix Nobel', t2='*de physique.*', ramp=SEPIA, num='2012', ban='HAROCHE ET WINELAND', banw='Serge', col=(160,110,30), bs=60)
def l3(t, lt, dur):
    G = fond(8, 40, 8, 135, 340, 110, 130); r = 52
    solid(G, lambda d: d.ellipse([135-r, 340-r, 135+r, 340+r], fill=255), 80, 240, 10)
    d = ImageDraw.Draw(G); d.ellipse([99,304,171,376], outline=60, width=2); d.text((135,340), 'N', font=font(44), fill=50, anchor='mm')
    motes(G, t, 60, 230); return G
@S('fin', t1="L'absurde est", t2='*devenu un outil.*', size=76, ramp=COLD)
def f1(t, lt, dur):
    G = salle(t, 50, 90); boite(G, 135, 420, 130, 60, ouvert=1); chat(G, 135, 360, 1.2, t); motes(G, t, 60, 200); return G
@S('fin', 'nous', -.6, t1='Un monde fait', t2="*d'atomes.*")
def f2(t, lt, dur): return globe_plan(t, R=92+16*ease(lt/dur))
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="CE QUE TU NE REGARDES PAS ?", banw='regardes', banoff=-1.0, bs=56, z=.14, cy=330)
def f3(t, lt, dur):
    G = salle(t, 40, 80); ciel(G, t, 60, 200); beam(G, 190, 100, 420, 6, 60, 70)
    figure(G, 60, 428, 150, 'bourgeois', face=1, seed=12, light=235); boite(G, 190, 392, 90, 74); return G

cover_std(lambda: (lambda G: (chat(G, 135, 372, 1.7, .3), boite(G, 135, 440, 170, 68, 1), G)[-1])(fond(8, 60, 8, 135, 300, 150, 110)), 'LE CHAT DE', 'SCHRÖDINGER', 'MORT OU VIVANT ?', DUSK)
go([('h1', .1, 'Cinematic drum hit, massive', .5), ('h3', .3, 'Sub drop, long', .6), ('g1', .2, 'Pencil drawing', .5), ('m2', .9, 'Cinematic slam, big', .4),
    ('m2', .95, 'Glass slide', .7), ('d1', .2, 'Riser, 2 s, strong', .3), ('s1', .2, 'Clock ticking', .4), ('l3', .1, 'Ding, high', .3), ('f3', .2, 'Latch, heavy', .5)])
