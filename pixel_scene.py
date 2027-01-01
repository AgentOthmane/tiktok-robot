"""ASML : la machine de lithographie EUV."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *
import numpy as np
from fx import shaded, sphere, spotlight, streaks, capsule, RAMP_BLUE, RAMP_ICE, RAMP_DARK

ACIER = [(14,18,28), (34,44,62), (60,76,100), (96,116,142), (150,172,196), (226,238,248)]
OR = [(40,22,6), (92,52,12), (150,94,20), (206,146,36), (240,196,74), (255,236,170)]
ROUGE = [(30,6,8), (76,16,18), (130,30,26), (188,52,36), (232,96,62), (255,170,130)]
VIOLET = (170,110,255)

def nuit_c(haut=(12,8,34), bas=(2,4,12)):
    im = Image.new('RGB', (W,H)); vgrad(im, [(0,haut), (1,bas)], 0, H); return im
def puce(im, x, y, s=1.0, t=0, lum=1.0):
    P = lambda dx, dy: (x+dx*s, y+dy*s); d = ImageDraw.Draw(im)
    for k in range(-40, 41, 10):
        for a, b in (((k,-56),(k,-46)), ((k,46),(k,56)), ((-56,k),(-46,k)), ((46,k),(56,k))): d.line([P(*a), P(*b)], fill=(240,196,74), width=max(1,int(3*s)))
    shaded(im, lambda d: d.rectangle([*P(-46,-46), *P(46,46)], fill=255), ACIER, bevel=5)
    d = ImageDraw.Draw(im); d.rectangle([*P(-30,-30), *P(30,30)], fill=(16,24,52), outline=(122,160,218))
    r = random.Random(4)
    for i in range(22):
        a, b = r.randrange(-26,26,4), r.randrange(-26,26,4); c = r.randrange(-26,26,4)
        u = .5+.5*math.sin(t*3+i); col = (int(80+120*u*lum), int(160+80*u*lum), 255)
        d.line([P(a,b), P(c,b)], fill=col); d.line([P(c,b), P(c,b+r.choice((-8,8)))], fill=col)
def telephone(im, x, y, s=1.0, t=0, ouvert=False):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(im, lambda d: d.rounded_rectangle([*P(-58,-112), *P(58,112)], 16*s, fill=255), ACIER, bevel=6)
    d = ImageDraw.Draw(im); d.rounded_rectangle([*P(-50,-100), *P(50,100)], 8*s, fill=(18,30,66))
    if ouvert: puce(im, x, y, .45*s, t)
    else:
        for i in range(12):
            cx, cy = P(-34+(i % 3)*34, -70+(i//3)*34); d.rounded_rectangle([cx-11*s,cy-11*s,cx+11*s,cy+11*s], 4, fill=((86,150,232),(255,120,80),(168,214,84),(250,190,80))[i % 4])
    d.rounded_rectangle([*P(-16,-108), *P(16,-103)], 3, fill=(4,6,12))
def machine(im, x, y, s=1.0, t=0, on=True):
    """Machine de lithographie ; y = sol."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(im, lambda d: d.rectangle([*P(-112,-70), *P(112,-6)], fill=255), ACIER, bevel=8)
    shaded(im, lambda d: d.polygon([P(-96,-70), P(-86,-118), P(-20,-128), P(-12,-70)], fill=255), RAMP_ICE, bevel=8)
    shaded(im, lambda d: d.rectangle([*P(-6,-150), *P(54,-70)], fill=255), ACIER, bevel=8)
    shaded(im, lambda d: d.rectangle([*P(60,-112), *P(104,-70)], fill=255), RAMP_BLUE, bevel=7)
    shaded(im, lambda d: d.rectangle([*P(6,-170), *P(38,-150)], fill=255), OR, bevel=4)
    d = ImageDraw.Draw(im)
    for k in range(-100, 100, 26): d.rectangle([*P(k,-56), *P(k+18,-20)], outline=(60,76,100)); d.point(P(k+4,-14), fill=(168,214,84) if on and math.sin(t*4+k) > 0 else (60,76,100))
    if on:
        d.rectangle([*P(6,-124), *P(42,-100)], fill=(30,10,60)); d.line([P(8,-112), P(40,-112)], fill=(210,170,255), width=max(1,int(3*s)))
    d.line([P(-112,-6), P(-112,0)], fill=(150,172,196), width=4); d.line([P(112,-6), P(112,0)], fill=(150,172,196), width=4)
def sol(im, y, col=(16,18,34)):
    d = ImageDraw.Draw(im); d.rectangle([0,y,W,H], fill=col); d.line([0,y,270,y], fill=(122,160,218))
    for x in range(-200, 480, 40): d.line([135+(x-135)*.35, y, x, H], fill=(36,48,84))
def carte_pb(t, s, lat=51.6, lon=5.4, fills=None):
    cam = Cam(lon, lat, s, 280); return cam, carte(cam, fills or {'Netherlands':(196,104,40), 'Germany':(60,90,150)})
def avion(im, x, y, s=1.0):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(im, lambda d: capsule(d, P(-44,0), P(46,0), 9*s), RAMP_ICE, bevel=4)
    shaded(im, lambda d: d.polygon([P(-6,-4), P(-26,-42), P(-10,-42), P(20,-4)], fill=255), ACIER, bevel=2)
    shaded(im, lambda d: d.polygon([P(-6,4), P(-26,42), P(-10,42), P(20,4)], fill=255), ACIER, bevel=2)
    shaded(im, lambda d: d.polygon([P(-36,-4), P(-52,-26), P(-40,-26), P(-24,-4)], fill=255), ROUGE, bevel=2)

@S('hook', t1='Regarde', t2='*ton téléphone.*', ramp=COLD)
def h1(t, lt, dur):
    im = nuit_c((20,16,50)); spotlight(im, 135, 20, 150, (90,110,200), .55, 90, 470); telephone(im, 135, 312, 1.05+.12*ease(lt/3), t); return im
@S('hook', 'puce', -.7, t1='Une puce,', t2="*grande comme un ongle.*", size=70, ramp=COLD)
def h2(t, lt, dur):
    im = nuit_c((20,16,50)); telephone(im, 135, 300, 1.5, t, True); return camera(im, 1.0+.55*ease(lt/2.5), 135, 300)
@S('hook', 'Les', -.3, t1='Gravée par', t2='*une seule machine.*', size=72, ramp=DUSK)
def h3(t, lt, dur):
    im = nuit_c((40,14,70)); sol(im, 420); spotlight(im, 135, 30, 150, (150,90,220), .5, 90, 430); machine(im, 135, 420, 1.0, t); return im
@S('hook', 'entreprise', -1.1, t1='Une seule', t2='*entreprise au monde.*', size=72, ramp=COLD, punch='UNE SEULE', punchw='entreprise', py=1480)
def h4(t, lt, dur):
    im = globe_plan(t, R=92, lon=-10, lat=40, v=7); return im
@S('ville', t1='Ni les États-Unis,', t2='*ni la Chine.*', size=72, ramp=COLD)
def v1(t, lt, dur):
    cam = Cam(0, 30, .74, 300); im = carte(cam, {'United States of America':(70,96,160), 'China':(160,60,44)}); d = ImageDraw.Draw(im)
    for lon, lat, w in ((-98,39,'États-Unis'), (104,35,'Chine')):
        if since(t,'ville',w) > 0:
            x, y = cam(lon,lat); d.line([x-10,y-10,x+10,y+10], fill=RED, width=5); d.line([x-10,y+10,x+10,y-10], fill=RED, width=5)
    return im
@S('ville', 'Pays-Bas', -.8, t1='Les Pays-Bas.', t2='*Veldhoven.*', ban='VELDHOVEN', banw='Veldhoven', col=(180,90,30))
def v2(t, lt, dur):
    cam, im = carte_pb(t, 14+22*ease(lt/3)); pin(ImageDraw.Draw(im), *cam(5.4,51.42), t, (255,214,120)); return im
@S('ville', 'entreprise', -.7, t1="L'entreprise :", t2='*ASML.*', ramp=DUSK, punch='ASML', punchw='ASML', py=1450)
def v3(t, lt, dur):
    im = nuit_c((60,30,80), (10,8,24)); d = ImageDraw.Draw(im); sol(im, 400)
    for x, y, w in ((24,262,64),(96,224,80),(186,250,62)):
        shaded(im, lambda d: d.rectangle([x,y,x+w,400], fill=255), ACIER, bevel=6); d = ImageDraw.Draw(im)
        for i in range(x+8, x+w-8, 12):
            for j in range(y+12, 390, 18): d.rectangle([i,j,i+6,j+8], fill=(250,210,130) if math.sin(t*1.5+i*j) > -.4 else (40,50,90))
    return im
@S('monstre', t1='*Son prix :*', ramp=EMBER, num=lambda t, lt: f'{int(200*ease(lt/1.4))} M$ +')
def m1(t, lt, dur):
    im = nuit_c((30,14,20)); spotlight(im, 135, 30, 150, (200,130,60), .45, 130, 440); sol(im, 420); machine(im, 135, 420, 1.0, t)
    d = ImageDraw.Draw(im)
    for i in range(16):
        u = (t*.5+i/16) % 1; x = 20+(i*47) % 230; yy = 160+u*140; d.ellipse([x-5,yy-3,x+5,yy+3], fill=(240,196,74), outline=(120,80,20))
    return im
@S('monstre', 'pèse', -.6, t1='*Son poids :*', ramp=COLD, num='150 t', numw='pèse')
def m2(t, lt, dur):
    im = nuit_c((16,26,52)); sol(im, 430); u = ease((lt-.2)/.8); y = 430; machine(im, 135, int(300+130*u), .86, t, False)
    d = ImageDraw.Draw(im)
    if u >= 1:
        for sd in (-1,1):
            for k in range(5): d.line([135+sd*(100+k*6), 428, 135+sd*(112+k*12), 420-k*3], fill=(200,210,230))
    return camera(im, 1.0, 135, 300, 4 if .95 < lt < 1.35 else 0, t)
@S('monstre', 'conteneurs', -.9, t1='Des dizaines', t2='*de conteneurs.*', ramp=DUSK)
def m3(t, lt, dur):
    im = nuit_c((30,40,90), (180,110,80)); sol(im, 430, (30,26,40))
    for i in range(min(40, int(lt*18))):
        x = 14+(i % 7)*35; y = 414-(i//7)*26
        shaded(im, lambda d: d.rectangle([x,y-20,x+31,y+3], fill=255), (ROUGE, RAMP_BLUE, OR, ACIER)[i % 4], bevel=2)
        d = ImageDraw.Draw(im)
        for k in range(x+5, x+30, 6): d.line([k,y-17,k,y], fill=(16,16,30))
    return im
@S('monstre', 'avions', -.9, t1='Et des', t2='*avions cargo.*', ramp=COLD)
def m4(t, lt, dur):
    im = nuit_c((30,70,130), (150,180,210)); d = ImageDraw.Draw(im); r = random.Random(6)
    for i in range(16):
        x = (r.random()*340-t*26) % 340-35; y = r.uniform(130,450); d.ellipse([x-24,y-6,x+24,y+6], fill=(180,200,226))
    for i, (x, y, s) in enumerate(((60,232,.7), (160,316,1.05), (78,410,.8))): avion(im, x+lt*26, y+math.sin(t*1.5+i)*3, s)
    return im
@S('goutte', t1='Tu ne vas', t2='*pas me croire.*', ramp=DUSK)
def g1(t, lt, dur):
    im = nuit_c((20,6,40)); sol(im, 420); machine(im, 135, 420, 1.0, t); return camera(im, 1.0+1.6*ease(lt/max(2,dur)), 158, 308)
@S('goutte', 'gouttes', -.9, t1="Des gouttes", t2="*d'étain.*", ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def g2(t, lt, dur):
    im = nuit_c((6,10,24)); shaded(im, lambda d: d.rectangle([112,140,158,190], fill=255), ACIER, bevel=6); d = ImageDraw.Draw(im); d.rectangle([130,190,140,200], fill=(150,172,196))
    for i in range(6):
        u = (t*.55+i/6) % 1; sphere(im, 135, 208+u*200, 9, RAMP_ICE)
    return im
@S('goutte', 'laser', -.6, t1='Un laser frappe', t2='*chaque goutte 2 fois.*', size=68, ramp=EMBER, note='SCHÉMA SIMPLIFIÉ', shake=lambda lt: 0)
def g3(t, lt, dur):
    im = nuit_c((14,6,20)); cyc = (lt % 1.4)/1.4; cx, cy = 150, 300
    shaded(im, lambda d: d.polygon([(0,286),(44,280),(52,300),(44,320),(0,314)], fill=255), ROUGE, bevel=6)
    if cyc < .34: sphere(im, cx, cy, 16, RAMP_ICE)
    elif cyc < .66: shaded(im, lambda d: d.ellipse([cx-7,cy-30,cx+7,cy+30], fill=255), RAMP_ICE, bevel=4)
    d = ImageDraw.Draw(im)
    if .24 < cyc < .36 or .58 < cyc < .70:
        d.line([52,300,cx,cy], fill=(255,60,50), width=7); d.line([52,300,cx,cy], fill=(255,220,200), width=3)
    if cyc >= .66:
        u = (cyc-.66)/.34; r = random.Random(5)
        for i in range(70):
            a = r.random()*6.283; q = r.uniform(20,90)*u; d.line([cx+math.cos(a)*q*.6, cy+math.sin(a)*q*.6, cx+math.cos(a)*q, cy+math.sin(a)*q], fill=mix((255,255,255), VIOLET, u), width=2)
        sphere(im, cx, cy, 5+20*(1-u), [(60,30,120),(110,60,200),(170,110,255),(210,170,255),(240,220,255),(255,255,255)])
    return im
@S('goutte', 'chaud', -1.3, t1='Plus chaud que', t2='*la surface du Soleil.*', size=68, ramp=EMBER, punch='BRÛLANT', punchw='chaud', py=1500)
def g4(t, lt, dur):
    im = nuit_c((60,14,10), (12,2,4)); spotlight(im, 135, 60, 190, (220,90,40), .5, 100, 470)
    d = ImageDraw.Draw(im)
    for i in range(28):
        a = i*math.pi/14+t*.5; q = 78+14*math.sin(t*4+i*2); d.line([135+60*math.cos(a), 292+60*math.sin(a), 135+q*math.cos(a), 292+q*math.sin(a)], fill=(255,170,80), width=3)
    sphere(im, 135, 292, 56+4*math.sin(t*6), [(120,30,10),(190,60,16),(240,110,24),(255,170,50),(255,220,120),(255,250,220)]); return im
@S('lumiere', t1='Une lumière', t2='*invisible.*', ramp=DUSK, ban='ULTRAVIOLET EXTRÊME', banw='ultraviolet', bs=58, col=(110,60,200))
def l1(t, lt, dur):
    im = nuit_c((26,8,60), (4,2,14)); d = ImageDraw.Draw(im); cx, cy = 135, 290
    for i in range(36):
        a = i*math.pi/18+t*.3; q = 40+((t*60+i*23) % 110); d.line([cx+math.cos(a)*q, cy+math.sin(a)*q, cx+math.cos(a)*(q+22), cy+math.sin(a)*(q+22)], fill=VIOLET, width=2)
    sphere(im, cx, cy, 34+3*math.sin(t*5), [(60,30,120),(110,60,200),(170,110,255),(210,170,255),(240,220,255),(255,255,255)]); return im
@S('lumiere', 'dessine', -.9, t1='Elle dessine', t2='*les circuits.*', ramp=TEAL)
def l2(t, lt, dur):
    im = nuit_c((10,16,34)); spotlight(im, 135, 6, 116, (150,100,240), .65, 90, 400)
    shaded(im, lambda d: d.ellipse([20,300,250,450], fill=255), ACIER, bevel=10); d = ImageDraw.Draw(im); u = clamp(lt/3)
    r = random.Random(7); n = int(70*u)
    for i in range(70):
        x, y = r.randrange(48,212,12), r.randrange(330,420,10); v = r.choice((-10,10))
        if i < n: d.line([x,y,x+12,y], fill=(220,190,255)); d.line([x+12,y,x+12,y+v], fill=(220,190,255))
    d.line([135,130,48+164*((lt*1.7) % 1), 330+90*u], fill=(230,210,255), width=2); return im
@S('lumiere', 'fins', -1.0, t1='Bien plus fins', t2="*qu'un cheveu.*", ramp=SEPIA, note='SCHÉMA, PAS À L\'ÉCHELLE')
def l3(t, lt, dur):
    im = nuit_c((44,26,18), (14,8,6)); shaded(im, lambda d: capsule(d, (-20,250), (300,330), 34), OR, bevel=22); d = ImageDraw.Draw(im)
    for i in range(int(22*clamp(lt/1.6))): d.line([30+i*10,380,30+i*10,430], fill=(130,214,226), width=2)
    d.text((135,448), 'CIRCUITS', font=font(16), fill=(200,240,255), anchor='mm'); d.text((135,196), 'UN CHEVEU', font=font(16), fill=(255,236,190), anchor='mm'); return im
@S('miroirs', t1='Des miroirs', t2='*presque parfaits.*', ramp=COLD, ban='FABRIQUÉS EN ALLEMAGNE', banw='Allemagne', bs=52, col=(40,80,140))
def r1(t, lt, dur):
    im = nuit_c((10,20,50))
    for i, (x, y, rx) in enumerate(((62,210,40), (196,262,48), (84,340,56))):
        shaded(im, lambda d: d.ellipse([x-rx,y-14,x+rx,y+14], fill=255), RAMP_ICE, bevel=8)
    d = ImageDraw.Draw(im); pts = [(0,130),(62,204),(196,256),(84,334),(220,386)]; dashed(d, pts, (200,150,255), clamp(lt/2), 7, 3, 4, -t*18); return im
@S('miroirs', 'Imagine', -.4, t1='Grand comme', t2="*l'Allemagne…*", ramp=TEAL)
def r2(t, lt, dur):
    cam = Cam(10.3, 51.2, 12+5*ease(lt/3), 300); return carte(cam, {'Germany':(130,190,220)})
@S('miroirs', 'bosse', -.9, t1='*La plus grosse bosse :*', ramp=COLD, num='0,1 mm', numw='dixième', note='SCHÉMA SIMPLIFIÉ')
def r3(t, lt, dur):
    im = nuit_c((20,40,80)); d = ImageDraw.Draw(im); pts = [(x, 360-9*math.exp(-((x-135)/16)**2)) for x in range(0,271,3)]
    d.polygon(pts+[(270,420),(0,420)], fill=(140,180,226)); d.line(pts, fill=(255,255,255), width=2)
    r_ = 34; d.ellipse([135-r_,352-r_,135+r_,352+r_], outline=(255,214,150), width=3); d.line([160,376,186,404], fill=(255,214,150), width=6); return im
@S('chine', t1='Qui contrôle', t2="*la machine…*", ramp=EMBER)
def c1(t, lt, dur):
    G = fond(8, 60, 8, 135, 250, 160, 100, sol=14, soly=430)
    figure(G, 56, 446, 170, 'monsieur', face=1, seed=3, light=230); figure(G, 214, 446, 170, 'bourgeois', face=-1, seed=9, light=230)
    im = tone(G, EMBER); machine(im, 135, 340+math.sin(t*2)*3, .42, t); d = ImageDraw.Draw(im)
    d.line([82,352,86,330], fill=(255,214,150), width=2); d.line([188,352,184,330], fill=(255,214,150), width=2); return im
@S('chine', '2019', -.8, t1='*Fermée à la Chine.*', size=72, num='2019', numw='2019')
def c2(t, lt, dur):
    cam = Cam(55, 35, 1.5, 300); im = carte(cam, {'Netherlands':(240,140,50), 'China':(160,60,44), 'United States of America':(70,96,160)}); d = ImageDraw.Draw(im)
    a, b = cam(5.4,52), cam(108,33); arc(d, a, b, lt/1.6, 44, (255,220,150), t)
    if lt > 1.8:
        x, y = cam(70,48); d.ellipse([x-17,y-17,x+17,y+17], outline=RED, width=5); d.line([x-12,y+12,x+12,y-12], fill=RED, width=5)
    return im
@S('course', t1='La Chine essaie', t2='*de la construire.*', size=72, ramp=EMBER)
def k1(t, lt, dur):
    im = nuit_c((50,12,16), (10,4,8)); sol(im, 420, (30,12,16)); machine(im, 135, 420, .9, t, False); d = ImageDraw.Draw(im)
    for x in range(30, 250, 36): d.line([x,240,x,420], fill=(240,150,80), width=2)
    for y in range(260, 420, 44): d.line([30,y,246,y], fill=(240,150,80), width=2)
    d.line([246,240,140,196], fill=(255,214,150), width=4); d.line([160,205,160,232+20*math.sin(t*2)], fill=(255,214,150)); return im
@S('course', 'Reuters', -1.0, t1='Fin 2025,', t2='*un prototype.*', ramp=PAPER, note='SELON REUTERS')
def k2(t, lt, dur):
    G = fond(20, 60, 20, 135, 300, 190, 80); d = ImageDraw.Draw(G); d.rectangle([40,186,230,400], fill=228, outline=20, width=3)
    d.text((135,212), 'REUTERS', font=font(22), fill=10, anchor='mm'); d.line([54,230,216,230], fill=20, width=2)
    d.text((135,252), 'CHINE : UN PROTOTYPE', font=font(13), fill=10, anchor='mm'); d.text((135,270), 'À SHENZHEN', font=font(13), fill=10, anchor='mm')
    r = random.Random(3)
    for j in range(11): d.line([56, 292+j*9, 56+r.randrange(110,158), 292+j*9], fill=110)
    return G
@S('course', "s'allume", -.8, t1="La lumière", t2="*s'allume.*", ramp=DUSK)
def k3(t, lt, dur):
    im = nuit_c((14,6,30)); sol(im, 420); on = lt > .6; 
    if on: spotlight(im, 150, 10, 130, (170,100,240), .7, 180, 430)
    machine(im, 135, 420, .95, t, on); return im
@S('course', 'aucune', -.6, t1='Mais aucune puce', t2='*à ce moment-là.*', size=70, ramp=COLD, punch='AUCUNE PUCE', punchw='aucune', py=1480)
def k4(t, lt, dur):
    im = nuit_c((16,20,40)); spotlight(im, 135, 30, 130, (90,110,150), .45, 130, 400)
    d = ImageDraw.Draw(im); d.polygon([(40,340),(230,340),(252,368),(18,368)], fill=(60,76,100), outline=(150,172,196))
    for x in range(78, 196, 14): d.line([x,306,x+7,306], fill=(150,172,196))
    d.line([78,306,78,246], fill=(150,172,196)); d.line([192,306,192,246], fill=(150,172,196)); d.line([78,246,192,246], fill=(150,172,196)); d.text((135,276), '?', font=font(34), fill=(255,255,255), anchor='mm'); return im
@S('retourne', t1='Nos téléphones,', t2='*nos hôpitaux…*', ramp=COLD)
def n1(t, lt, dur):
    im = nuit_c((12,22,48)); d = ImageDraw.Draw(im)
    def cadre(i, w):
        return since(t,'retourne',w, -.3) > 0
    if cadre(0,'téléphones'): telephone(im, 72, 232, .55, t)
    d = ImageDraw.Draw(im)
    if cadre(1,'hôpitaux'):
        shaded(im, lambda d: d.rectangle([152,196,242,284], fill=255), RAMP_ICE, bevel=6); d = ImageDraw.Draw(im); d.rectangle([190,212,204,262], fill=(232,60,50)); d.rectangle([172,230,222,244], fill=(232,60,50))
    if cadre(2,'voitures'):
        shaded(im, lambda d: d.polygon([(28,390),(34,366),(56,362),(68,340),(108,340),(124,364),(138,370),(138,390)], fill=255), ROUGE, bevel=6)
        for x in (54,114): sphere(im, x, 392, 12, ACIER)
    if cadre(3,'intelligences'): puce(im, 196, 372, .75, t)
    return im
@S('retourne', 'repose', -.9, t1='Sur quelques usines,', t2='*et une seule ville.*', size=70, ramp=EMBER)
def n2(t, lt, dur):
    im = nuit_c((40,14,20), (8,4,10)); spotlight(im, 135, 10, 60, (220,130,60), .6, 120, 440)
    d = ImageDraw.Draw(im); sphere(im, 135, 428, 16, OR)
    wob = math.sin(t*2.4)*.09*min(1, lt/2)
    pts = [(-70,0),(70,0)]
    P = lambda dx, dy: (135+dx*math.cos(wob)-dy*math.sin(wob), 408+dx*math.sin(wob)+dy*math.cos(wob))
    d.line([P(-110,0), P(110,0)], fill=(220,230,245), width=6)
    for i, (dx, dy, w) in enumerate(((-66,-30,56),(0,-30,56),(66,-30,56),(-33,-86,56),(33,-86,56),(0,-142,60))):
        x, y = P(dx,dy); shaded(im, lambda d: d.rectangle([x-w/2,y-25,x+w/2,y+25], fill=255), (RAMP_BLUE,ACIER,RAMP_ICE)[i % 3], bevel=4)
    return im
@S('fin', t1='Un monde immense,', t2='*un fil très fin.*', size=72, ramp=COLD)
def f1(t, lt, dur):
    im = nuit_c((8,8,24)); d = ImageDraw.Draw(im); stars(d, t, 470); d.line([135,130,135,236], fill=(240,230,210))
    globe(im, t*9, 22, 135, 310, 74); return im
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="TU LE SAVAIS ?", banw='savais', banoff=-1.0, z=.14, bs=68)
def f2(t, lt, dur):
    im = nuit_c((40,16,60), (10,6,20)); sol(im, 430); G = im.convert('L'); base = np.array(G).copy()
    figure(G, 92, 446, 180, 'femme', face=1, seed=13, light=235, arms=[None,(146,344)]); m = Image.fromarray(((np.array(G) != base)*255).astype(np.uint8)); im.paste(tone(G, DUSK), (0,0), m)
    telephone(im, 164, 326, .3, t); return im

def _mini():
    im = nuit_c((40,18,80)); sol(im, 420); spotlight(im, 135, 30, 160, (150,90,230), .55, 90, 430); machine(im, 135, 420, 1.05, .3); return im
cover_std(_mini, 'LA MACHINE', 'UNIQUE', 'ASML : LES PUCES', COLD)
go([('h2', .1, 'Zoom in', .6), ('v2', .2, 'Scan, subtle', .5), ('m1', .2, 'Coins pouring', .5), ('m2', .9, 'Impact, heavy, on a hard surface', .7), ('m4', .1, 'Whoosh, slow and medium', .4),
    ('g2', .3, 'Drips', .6), ('g3', .35, 'Process, clear', .5), ('l1', .1, 'Shimmer, long, bright', .4), ('c2', 1.8, 'Access denied', .45), ('k3', .6, 'Power up', .6)])
