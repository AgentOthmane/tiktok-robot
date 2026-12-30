"""Le forage de Kola."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

def couches(G, dec=0.0, x0=0, x1=270, haut=200, seed=5):
    d = ImageDraw.Draw(G); r = random.Random(seed)
    for i in range(-1, 14):
        y = haut+i*30-(dec % 30); n = i+int(dec//30)
        if y+30 < haut: continue
        c = 34+(n*47) % 90
        d.polygon([(x0, max(haut,y)), (x1, max(haut,y+6*math.sin(n))), (x1, y+32), (x0, y+32)], fill=c)
        rr = random.Random(n*13+seed)
        for k in range(14): px, py = rr.randrange(x0, x1), y+rr.randrange(4,28); d.rectangle([px, py, px+2, py+1], fill=c+50) if py > haut else None
def trou(G, t, prof, x=135, haut=200):
    d = ImageDraw.Draw(G); d.rectangle([x-7, haut, x+7, prof], fill=4); d.line([x, haut-60, x, prof-8], fill=210, width=3)
    for i in range(int((prof-haut)/14)):
        y = haut+i*14+(t*40) % 14
        if y < prof-10: d.line([x-3, y, x+3, y+4], fill=120)
    d.polygon([(x-8, prof-14), (x+8, prof-14), (x, prof+2)], fill=255); glow(G, x, prof, 22, 170)
def derrick(G, x, base, h, lum=12, edge=215):
    d = ImageDraw.Draw(G)
    d.line([x-h*.26, base, x-h*.05, base-h], fill=edge, width=3); d.line([x+h*.26, base, x+h*.05, base-h], fill=edge, width=3)
    for i in range(1, 6):
        a, b = i/6, (i-1)/6; wa, wb = h*(.26-.21*a), h*(.26-.21*b)
        d.line([x-wa, base-h*a, x+wa, base-h*a], fill=edge); d.line([x-wb, base-h*b, x+wa, base-h*a], fill=edge)
    d.rectangle([x-h*.07, base-h-6, x+h*.07, base-h], fill=edge)
def toundra(t, a=110, sol=330):
    G = fond(8, 70, 20, 190, 220, 130, a); ciel(G, t, 40, 180); d = ImageDraw.Draw(G)
    d.polygon([(0,sol),(60,sol-14),(130,sol-2),(210,sol-18),(270,sol-4),(270,480),(0,480)], fill=22); return G
def neige(G, t, n=80):
    d = ImageDraw.Draw(G); r = random.Random(7)
    for i in range(n):
        x = (r.randrange(W)+t*14+math.sin(t+i)*6) % W; y = (r.randrange(H)+t*r.uniform(18,40)) % H; d.point((x, y), fill=r.randrange(150,255))
def couvercle(G, x, y, r, t=0):
    d = ImageDraw.Draw(G); d.ellipse([x-r, y-r*.45+10, x+r, y+r*.45+10], fill=20)
    solid(G, lambda d: d.ellipse([x-r, y-r*.45, x+r, y+r*.45], fill=255), 50, 180, 5); d = ImageDraw.Draw(G)
    for i in range(10):
        a = i*math.pi/5; d.ellipse([x+r*.78*math.cos(a)-4, y+r*.35*math.sin(a)-3, x+r*.78*math.cos(a)+4, y+r*.35*math.sin(a)+3], fill=230, outline=30)
    d.ellipse([x-r*.3, y-r*.14, x+r*.3, y+r*.14], outline=40, width=2)

@S('hook', t1='Regarde ce', t2='*couvercle rouillé.*', ramp=EMBER, z=.2, cy=330)
def h1(t, lt, dur):
    G = fond(10, 50, 12, 135, 300, 160, 100); couvercle(G, 135, 330, 90, t); neige(G, t, 50); return G
@S('hook', 'marcher', -.7, t1='Tu pourrais', t2='*marcher dessus.*', ramp=COLD)
def h2(t, lt, dur):
    G = toundra(t, 100, 380); couvercle(G, 150, 412, 26); figure(G, 20+lt*46, 420, 130, 'ouvrier', phase=t*6, face=1, seed=3, light=235); neige(G, t); return G
@S('hook', 'dessous', -.5, t1='En dessous :', t2='*plus de 12 km.*', ramp=EMBER, punch='12 KM', punchw='douze', py=1440, z=.04)
def h3(t, lt, dur):
    G = vg((0,60), (200,40), (480,10)); couches(G, 0, haut=200); couvercle(G, 135, 198, 30); trou(G, t, 200+250*ease(lt/2.6)); return G
@S('guerre', t1='La guerre froide,', t2="*la course à l'espace.*", size=64, ramp=DUSK)
def g1(t, lt, dur):
    G = fond(6, 36, 8, 135, 420, 170, 100, sol=14, soly=440); ciel(G, t, 90, 400)
    for i, x in enumerate((80, 190)):
        y = 400-190*ease(lt/(dur+.4))-i*20
        rim(G, lambda d: [d.polygon([(x,y-46),(x-10,y-28),(x-10,y+18),(x+10,y+18),(x+10,y-28)], fill=255), d.polygon([(x-10,y),(x-20,y+22),(x-10,y+18)], fill=255), d.polygon([(x+10,y),(x+20,y+22),(x+10,y+18)], fill=255)], 160, 250)
        glow(G, x, y+34, 20, 230); smoke(G, t, int(x), int(y+40), 30)
    return G
@S('guerre', 'autre', -.5, t1='Une autre course :', t2='*vers le bas.*', ramp=TEAL)
def g2(t, lt, dur):
    G = vg((0,60), (200,40), (480,8)); couches(G, t*14, haut=230); trou(G, t, 300+150*ease(lt/dur), haut=230); derrick(G, 135, 232, 70); return G
@S('guerre', '1970', -.3, t1='Presqu\'île', t2='*de Kola.*', ramp=COLD, ban='1970 • GRAND NORD RUSSE', banw='Nord', col=(40,90,150))
def g3(t, lt, dur):
    k = ease(clamp(lt/2.8)); cam = camlerp((40, 62, 2.6), (32, 68, 9), k, cy=300); im = carte(cam, {'Russia': (120,100,150)}); d = ImageDraw.Draw(im)
    x, y = cam(30.6, 69.4); u = t % 1; d.ellipse([x-6-22*u,y-6-22*u,x+6+22*u,y+6+22*u], outline=(255,140,100)); d.ellipse([x-5,y-5,x+5,y+5], fill=(255,110,80)); return im
@S('guerre', 'foreuses', -.6, t1='Les foreuses', t2='*démarrent.*', ramp=COLD, shake=lambda lt: 1)
def g4(t, lt, dur):
    G = toundra(t, 110, 380); derrick(G, 135, 390, 210); d = ImageDraw.Draw(G); y = 200+(t*90) % 170; d.rectangle([129,y,141,y+22], fill=250); neige(G, t, 120); return G
@S('descente', t1='*L\'objectif.*', ramp=EMBER, num=lambda t, lt: f'{int(15*ease(lt/1.6))} KM')
def d1(t, lt, dur):
    G = vg((0,50), (240,30), (480,8)); d = ImageDraw.Draw(G); d.line([135,240,135,450], fill=200, width=2)
    for k in range(16):
        y = 240+k*14; on = lt > k*.09; d.line([135-(16 if k % 5 == 0 else 8), y, 135, y], fill=255 if on else 70, width=2)
        if k % 5 == 0: d.text((112, y), str(k), font=font(12), fill=230, anchor='rm')
    d.ellipse([152,436,176,460], outline=255, width=2); return G
@S('descente', 'géologues', -1.0, t1='Les livres', t2='*se trompaient.*', ramp=SEPIA, note='SCHÉMA SIMPLIFIÉ')
def d2(t, lt, dur):
    G = vg((0,50), (240,30), (480,8)); couches(G, t*20, 30, 240, 210); trou(G, t, 420, haut=210); return G
@S('descente', 'couche', -.8, t1="La couche attendue", t2="*n'est pas là.*", size=68, ramp=SEPIA, note='SCHÉMA SIMPLIFIÉ')
def d3(t, lt, dur):
    G = fond(10, 40, 10); d = ImageDraw.Draw(G)
    for x, titre_ in ((76,'PRÉVU'), (196,'TROUVÉ')):
        d.text((x, 214), titre_, font=font(15), fill=255, anchor='mm'); d.rectangle([x-46,232,x+46,328], fill=120); d.rectangle([x-46,328,x+46,430], fill=60 if x < 135 else 120)
    d.text((76, 378), 'BASALTE', font=font(14), fill=230, anchor='mm'); d.text((196, 280), 'GRANITE', font=font(14), fill=20, anchor='mm'); d.text((76, 280), 'GRANITE', font=font(14), fill=20, anchor='mm')
    if since(t,'descente','pas') > 0: d.text((196, 378), 'GRANITE', font=font(14), fill=20, anchor='mm')
    else: d.text((196, 378), '?', font=font(30), fill=250, anchor='mm')
    return G
@S('eau', t1='Sous tes pieds,', t2="*de l'eau.*", ramp=TEAL, punch="DE L'EAU", punchw="l'eau", py=1440)
def e1(t, lt, dur):
    G = vg((0,40), (240,28), (480,8)); couches(G, t*10, haut=190); d = ImageDraw.Draw(G); r = random.Random(3)
    for i in range(int(40*clamp(lt/1.8))):
        x, y = r.randrange(20,250), r.randrange(220,450); u = math.sin(t*3+i)*1.5; d.ellipse([x-4,y-6+u,x+4,y+4+u], fill=250); d.polygon([(x-3,y-4+u),(x,y-11+u),(x+3,y-4+u)], fill=250)
    return G
@S('eau', 'surface', -.8, t1='Elle vient', t2='*de la roche.*', ramp=TEAL, note='HYPOTHÈSE DES CHERCHEURS')
def e2(t, lt, dur):
    G = fond(6, 30, 8); d = ImageDraw.Draw(G)
    d.rectangle([0,230,270,262], fill=30, outline=200)
    d.rectangle([0,262,270,470], fill=60); r = random.Random(9)
    for i in range(36):
        x, y = r.randrange(16,254), r.randrange(290,450); d.polygon([(x-10,y),(x,y-9),(x+11,y+1),(x+1,y+9)], fill=100)
        u = (t*.5+i*.13) % 1; yy = y-u*(y-268); d.ellipse([x-3,yy-3,x+3,yy+3], fill=255)
    return G
@S('fossiles', t1='Sous le microscope,', t2='*des fossiles.*', size=68, ramp=SEPIA, num='+ 6 km', numw='six', z=.16)
def f1(t, lt, dur):
    G = fond(8, 26, 8); d = ImageDraw.Draw(G); d.ellipse([40,210,230,400], fill=150, outline=240, width=6)
    r = random.Random(12)
    for i in range(int(14*clamp(lt/2.4))):
        x, y = 135+r.uniform(-66,66), 305+r.uniform(-66,66); s = r.uniform(7,15); an = t*.2+i
        d.ellipse([x-s,y-s,x+s,y+s], outline=30, width=2)
        for k in range(8): d.line([x, y, x+s*math.cos(an+k*math.pi/4), y+s*math.sin(an+k*math.pi/4)], fill=40)
    d.line([200,388,240,440], fill=220, width=10); return G
@S('fossiles', 'restes', -.6, t1="Un océan", t2='*disparu.*', ramp=COLD, ban='DES MILLIARDS D\'ANNÉES', banw='milliards')
def f2(t, lt, dur):
    G = fond(20, 90, 14, 135, 220, 150, 110); mer(G, t, 250, 40, 160); motes(G, t, 90, 200); d = ImageDraw.Draw(G); r = random.Random(2)
    for i in range(22):
        x = (r.randrange(W)+t*9) % W; y = r.randrange(300,460)+math.sin(t+i)*5; s = r.uniform(3,9); d.ellipse([x-s,y-s,x+s,y+s], outline=230); d.ellipse([x-2,y-2,x+2,y+2], fill=240)
    return G
def thermo(G, x, v, label):
    d = ImageDraw.Draw(G); d.rounded_rectangle([x-12,220,x+12,420], 12, outline=230, width=3); d.ellipse([x-22,400,x+22,444], fill=255)
    h = 180*v/200; d.rectangle([x-6,410-h,x+6,412], fill=255); d.text((x, 460), label, font=font(13), fill=235, anchor='mm')
    d.text((x, 205), f'{int(v)}°', font=font(24), fill=255, anchor='mm')
@S('chaleur', t1='Plus on descend,', t2='*plus ça chauffe.*', size=72, ramp=EMBER, z=.05)
def c1(t, lt, dur):
    G = vg((0,10), (250,50), (480,170)); couches_ = None; d = ImageDraw.Draw(G)
    trou(G, t, 220+220*ease(lt/dur), haut=200); glow(G, 135, 470, 130, 230); motes(G, t, 80, 250); return G
@S('chaleur', 'attendaient', -.6, t1='Prévu : 100°.', t2='*Trouvé : 180°.*', ramp=EMBER)
def c2(t, lt, dur):
    G = fond(8, 50, 14, 195, 340, 110, 140); thermo(G, 76, 100*ease(lt/1.0), 'PRÉVU'); thermo(G, 194, 180*ease(since(t,'chaleur','trouvent',-.2)/1.4), 'RÉEL'); return G
@S('chaleur', 'roche', -.3, t1='La roche', t2='*devient presque molle.*', size=68, ramp=EMBER)
def c3(t, lt, dur):
    G = fond(8, 60, 10, 135, 320, 150, 150); d = ImageDraw.Draw(G)
    for i in range(6):
        y = 230+i*40; pts = [(x, y+math.sin(x*.05+t*3+i)*(3+i*2)) for x in range(0, 271, 6)]
        d.line(pts, fill=250-i*14, width=9)
    return G
@S('arret', t1='*Le record.*', ramp=COLD, num=lambda t, lt: f"{int(12262*ease(lt/2.6)):,}".replace(',', ' '), numw='1989')
def a1(t, lt, dur):
    G = vg((0,40), (240,30), (480,8)); couches(G, t*60*(1-ease(lt/dur)), haut=270); trou(G, t, 300+150*ease(lt/2.6), haut=270); return G
@S('arret', 'impossible', -1.0, t1="L'URSS disparaît.", t2='*Chantier abandonné.*', size=68, ramp=DUSK)
def a2(t, lt, dur):
    G = toundra(t, 80, 380); derrick(G, 135, 390, 200, edge=int(215-140*ease(lt/dur)))
    d = ImageDraw.Draw(G); d.line([150,300,190,318], fill=120, width=3); neige(G, t, 150); return G
@S('echelle', t1='2 millièmes', t2='*du chemin.*', ramp=DUSK, note='ÉCHELLE DE LA LIGNE RESPECTÉE')
def x1(t, lt, dur):
    G = fond(4, 20, 4); ciel(G, t, 80, 460); d = ImageDraw.Draw(G); R = 110; cx, cy = 135, 320
    for r, c in ((R,90),(int(R*.55),150),(int(R*.19),245)): d.ellipse([cx-r,cy-r,cx+r,cy+r], fill=c)
    d.pieslice([cx-R,cy-R,cx+R,cy+R], -95, -85, fill=30)
    d.line([cx, cy-R, cx, cy-R+1], fill=255, width=3); u = (t % 1.2)/1.2
    d.ellipse([cx-3-14*u,cy-R-3-14*u,cx+3+14*u,cy-R+3+14*u], outline=255); return G
@S('echelle', 'pomme', -.6, t1='Même pas', t2="*la peau d'une pomme.*", size=72, ramp=TOXIC, z=.2, cy=290)
def x2(t, lt, dur):
    G = fond(6, 34, 8); solid(G, lambda d: [d.ellipse([52,226,152,390], fill=255), d.ellipse([118,226,218,390], fill=255)], 90, 210, 16)
    d = ImageDraw.Draw(G); d.line([135,240,142,196], fill=60, width=6); d.ellipse([144,190,182,212], fill=150)
    d.line([135,232,135,232+10*ease(lt/1.5)], fill=10, width=3); return G
@S('fin', t1='Nous avons marché', t2='*sur la Lune.*', size=68, ramp=COLD)
def z1(t, lt, dur):
    G = fond(4, 20, 4); ciel(G, t, 120, 470); glow(G, 160, 250, 80, 140); d = ImageDraw.Draw(G); d.ellipse([112,202,208,298], fill=220)
    for x, y, r in ((140,234,11),(178,262,8),(160,224,5)): d.ellipse([x-r,y-r,x+r,y+r], fill=170)
    d.pieslice([-90,380,360,800], 180, 360, fill=60); figure(G, 66, 396, 80, 'ouvrier', face=1, seed=6, light=230); d = ImageDraw.Draw(G); d.ellipse([57,312,77,332], outline=255, width=3); return G
@S('fin', 'sous', -.6, t1='Sous nos pieds,', t2="*presque tout est inconnu.*", size=60, ramp=EMBER)
def z2(t, lt, dur):
    G = vg((0,40), (200,30), (480,6)); couches(G, t*12, haut=200); d = ImageDraw.Draw(G); d.rectangle([0,int(330+20*math.sin(t)),270,480], fill=6)
    figure(G, 135, 200, 70, 'femme', face=1, seed=4, light=240); d = ImageDraw.Draw(G)
    for i, (x, y) in enumerate(((70,390),(190,420),(135,365))):
        if lt > .3+i*.5: d.text((x, y), '?', font=font(34), fill=180, anchor='mm')
    return G
@S('fin', 'toi', -.8, t1='Et toi…', ramp=EMBER, ban="QU'Y A-T-IL TOUT EN BAS ?", banw='bas', banoff=-1.4, z=.14)
def z3(t, lt, dur):
    G = fond(8, 40, 8, 135, 440, 160, 140); couches(G, 0, haut=300); couvercle(G, 190, 298, 30); figure(G, 76, 300, 150, 'ouvrier', face=1, seed=11, light=235); trou(G, t, 440, x=190, haut=306); return G

cover_std(lambda: (lambda G: (couches(G, 0, haut=250), trou(G, .5, 420, haut=250), derrick(G, 135, 252, 80), G)[-1])(fond(10, 80, 12, 135, 280, 170, 130)), '12 KM', 'SOUS TERRE', 'FORAGE DE KOLA', EMBER)
go([('h1', .1, 'Cinematic metal hit, big', .4), ('h3', .2, 'Faller, 4 s, strong', .4), ('g1', .1, 'Rumble, long', .4), ('g4', .1, 'Ratchet, heavy', .6), ('e1', .3, 'Drips', .8),
    ('c2', .2, 'Riser, 4 s, soft', .3), ('a1', 2.6, 'Impact, deep, on a hard surface', .6), ('x1', .1, 'Sub drop, long', .5), ('z3', .1, 'Riser, 2 s, soft', .25)])
