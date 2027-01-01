"""La flotte jaune, prisonnière du canal de Suez (1967-1975)."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *
import numpy as np
from fx import shaded, sphere, spotlight, streaks, pen_hand, RAMP_BLUE, RAMP_ICE

OR = [(40,22,6), (92,52,12), (150,94,20), (206,146,36), (240,196,74), (255,236,170)]
ROUILLE = [(30,10,8), (74,24,16), (120,42,24), (170,72,34), (214,118,54), (250,184,110)]
SABLE = (222,170,70)

def cargo(im, x, y, s=1.0, ramp=OR, sable=0.0, t=0):
    """Cargo vu de profil ; y = ligne de flottaison."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(im, lambda d: d.polygon([P(-92,-24), P(-66,-24), P(-60,-18), P(74,-18), P(102,-30), P(86,8), P(-80,8)], fill=255), ramp, bevel=max(2, 6*s))
    shaded(im, lambda d: d.rectangle([*P(-78,-52), *P(-40,-22)], fill=255), RAMP_ICE, bevel=max(1.5, 4*s))
    shaded(im, lambda d: d.rectangle([*P(-68,-68), *P(-56,-50)], fill=255), ROUILLE, bevel=2)
    d = ImageDraw.Draw(im)
    for k in range(5): d.rectangle([*P(-75+k*7,-44), *P(-72+k*7,-39)], fill=(16,24,48))
    for mx in (-8, 40):
        d.line([P(mx,-18), P(mx,-62)], fill=(230,220,200), width=max(1,int(2*s))); d.line([P(mx,-56), P(mx+24,-26)], fill=(190,180,160))
    for k, dx in enumerate((-26, 4, 36, 64)):
        shaded(im, lambda d: d.rectangle([*P(dx-10,-28), *P(dx+12,-18)], fill=255), ROUILLE if k % 2 else RAMP_BLUE, bevel=2)
    if sable > 0:
        d = ImageDraw.Draw(im); r = random.Random(9)
        for i in range(int(420*sable*s)):
            d.point(P(r.uniform(-86,92), -18+r.uniform(-4,14)) if i % 2 else P(r.uniform(-78,-40), r.uniform(-54,-46)), fill=(250,214,130))
def eau(im, t, y0, col=(16,52,92), hi=(86,150,190)):
    d = ImageDraw.Draw(im); d.rectangle([0,y0,W,H], fill=col); r = random.Random(8)
    for i in range(190):
        y = y0+3+(r.random()**1.3)*(H-y0-3); x = (r.random()*W+t*(4+(y-y0)/10)) % (W+30)-15; l = 3+(y-y0)/16
        d.line([x, y, x+l, y], fill=hi if i % 3 == 0 else (32,76,118))
def ciel_c(haut=(12,18,44), bas=(220,130,60), hz=300):
    im = Image.new('RGB', (W, H)); vgrad(im, [(0,haut), (.65,mix(haut,bas,.55)), (1,bas)], 0, hz); return im
def desert(im, y, t):
    d = ImageDraw.Draw(im)
    d.polygon([(0,y), (40,y-16), (96,y-2), (160,y-22), (220,y-6), (270,y-18), (270,y+8), (0,y+8)], fill=(120,72,34))
def lac(t, sable=0.0, n=3, hz=300, haut=(12,18,44), bas=(226,140,62)):
    im = ciel_c(haut, bas, hz); desert(im, hz, t); eau(im, t, hz+6)
    for x, y, s in [(70,330,.46), (200,322,.38), (132,392,.92), (40,436,.6), (238,448,.6)][:max(1,n)]:
        cargo(im, x, y+math.sin(t*1.3+x)*1.5, s, OR, sable, t)
    return im
def timbre(im, x, y, s=1.0, txt=True):
    P = lambda dx, dy: (x+dx*s, y+dy*s); d = ImageDraw.Draw(im)
    d.rectangle([*P(-70,-84), *P(70,84)], fill=(244,232,200))
    for k in range(-70, 71, 14):
        for yy in (-84, 84): d.ellipse([*P(k-4,yy-4), *P(k+4,yy+4)], fill=(20,16,28))
    for k in range(-84, 85, 14):
        for xx in (-70, 70): d.ellipse([*P(xx-4,k-4), *P(xx+4,k+4)], fill=(20,16,28))
    d.rectangle([*P(-56,-68), *P(56,54)], fill=(52,120,160))
    d.ellipse([*P(8,-58), *P(44,-22)], fill=(250,196,80))
    d.rectangle([*P(-56,22), *P(56,54)], fill=(20,60,96))
    cargo(im, *P(0,26), .5*s, ROUILLE)
    d = ImageDraw.Draw(im)
    if txt: d.text(P(0,69), 'GRAND LAC AMER', font=font(11*s), fill=(60,30,20), anchor='mm')
def suez(t, s, lat=29.9, lon=32.6, ferme=0.0, lac_pin=False):
    cam = Cam(lon, lat, s, 270)
    im = carte(cam, {'Egypt':(120,86,44), 'Israel':(70,96,150)}); d = ImageDraw.Draw(im)
    pts = [cam(32.31,31.25), cam(32.31,30.6), cam(32.4,30.35), cam(32.55,29.95)]
    d.line(pts, fill=(110,220,255), width=3); dashed(d, pts, (255,255,255), 1, 4, 5, 2, -t*16)
    if lac_pin: pin(d, *cam(32.4,30.35), t, (255,210,90))
    if ferme > 0:
        for p in (pts[0], pts[-1]):
            u = ease(ferme); r = 9*u; d.line([p[0]-r,p[1]-r,p[0]+r,p[1]+r], fill=RED, width=5); d.line([p[0]-r,p[1]+r,p[0]+r,p[1]-r], fill=RED, width=5)
    return im

@S('hook', t1='Regarde ce', t2='*petit timbre.*', ramp=PAPER)
def h1(t, lt, dur):
    im = Image.new('RGB', (W,H), (14,10,22)); spotlight(im, 135, 20, 150, (150,100,40), .7, 60, 470)
    timbre(im, 135, 300, 1.15+.12*ease(lt/3)); return im
@S('hook', 'Aucun', -.2, t1="Aucun pays", t2="*ne l'a imprimé.*", ramp=PAPER)
def h2(t, lt, dur):
    im = Image.new('RGB', (W,H), (44,26,18)); d = ImageDraw.Draw(im); spotlight(im, 100, 30, 170, (170,120,60), .6, 60, 470)
    timbre(im, 118, 290, .95); d = ImageDraw.Draw(im)
    x = 190-50*math.sin(t*2.2); y = 352+6*math.sin(t*7)
    pen_hand(im, x, y, .8, OR); return im
@S('hook', 'navire', -.8, t1='Des marins', t2="*qui n'avancent plus.*", ramp=DUSK)
def h3(t, lt, dur): return lac(t, 0, 3)
@S('hook', 'certains', -.4, t1='Certains vont', t2='*attendre 8 ans.*', ramp=EMBER, punch='8 ANS', punchw='huit', py=1470)
def h4(t, lt, dur):
    im = ciel_c((24,8,20), (210,80,40), 300); eau(im, t, 306, (40,20,40), (150,80,80)); cargo(im, 135, 340, 1.05, ROUILLE, .5); streaks(im, t); return im
@S('canal', t1='Juin 1967.', t2='*Deux mers.*', ramp=COLD)
def c1(t, lt, dur): return suez(t, 13+3*ease(lt/dur), 31, 33)
@S('canal', 'canal', -.5, t1='Le canal', t2='*de Suez.*', ban='ÉGYPTE', banw='canal', col=(140,90,30))
def c2(t, lt, dur): return suez(t, 62+10*ease(lt/dur), 30.3, 32.6)
@S('canal', 'cargos', -.5, t1='Les cargos', t2='*passent.*', ramp=DUSK)
def c3(t, lt, dur):
    im = ciel_c((20,60,120), (240,190,120), 300); desert(im, 300, t); eau(im, t, 306)
    cargo(im, 30+lt*26, 370, .95, ROUILLE); cargo(im, 190+lt*15, 322, .4, OR)
    d = ImageDraw.Draw(im); d.polygon([(0,420),(60,440),(40,480),(0,480)], fill=(150,96,44)); d.polygon([(270,420),(210,440),(230,480),(270,480)], fill=(150,96,44)); return im
@S('guerre', t1='La guerre', t2='*des Six Jours.*', ramp=EMBER, shake=lambda lt: 3 if lt < .5 else 1)
def g1(t, lt, dur):
    G = fond(8, 60, 10, 135, 300, 190, 130, sol=16, soly=400)
    for k, (x, h) in enumerate(((30,90),(220,120),(150,60))):
        for i in range(12):
            u = (t*.35+i/12+k*.3) % 1; r = 6+u*20
            ImageDraw.Draw(G).ellipse([x+u*30-r, 400-u*h*1.8-r, x+u*30+r, 400-u*h*1.8+r], fill=int(110-80*u))
    jet = (-40+lt*120) % 380-50; d = ImageDraw.Draw(G)
    d.polygon([(jet,212),(jet+52,204),(jet+70,212),(jet+52,216)], fill=230); d.polygon([(jet+24,210),(jet+8,188),(jet+40,210)], fill=230)
    canon(G, 60, 404, 1.0, (lt % 1.6), t); return G
@S('guerre', 'ferme', -.4, t1="L'Égypte ferme", t2='*les deux entrées.*', size=72)
def g2(t, lt, dur): return suez(t, 72, 30.3, 32.6, clamp((lt-.5)/.5))
@S('guerre', 'coulés', -.5, t1='Bateaux coulés,', t2='*mines.*', ramp=TOXIC)
def g3(t, lt, dur):
    im = Image.new('RGB', (W,H), (8,30,52)); vgrad(im, [(0,(30,100,130)), (1,(4,14,30))], 180, H)
    d = ImageDraw.Draw(im); d.line([(x,180+math.sin(x*.1+t*3)*3) for x in range(0,272,6)], fill=(150,220,230), width=2)
    epave = Image.new('RGBA', (W,H)); tmp = Image.new('RGB', (W,H), (255,0,255)); cargo(tmp, 135, 300, .95, ROUILLE)
    a = np.array(tmp); m = Image.fromarray((((a != (255,0,255)).any(2))*255).astype(np.uint8))
    m = m.rotate(-17, center=(135,300)); tmp = tmp.rotate(-17, center=(135,300)); im.paste(tmp, (0,110), m)
    for x, y, k in ((52,262,0), (214,300,1), (74,352,2)):
        yy = y+math.sin(t*1.6+k)*5; d = ImageDraw.Draw(im); d.line([x,yy,x,470], fill=(60,90,110))
        for an in range(8): d.line([x,yy,x+19*math.cos(an*.785),yy+19*math.sin(an*.785)], fill=(150,150,160), width=3)
        sphere(im, x, yy, 12, RAMP_BLUE)
    return im
@S('guerre', 'milieu', -.4, t1='Le Grand', t2='*Lac Amer.*', ban='14 NAVIRES PRIS AU PIÈGE', banw='quatorze', bs=56, col=(160,60,30))
def g4(t, lt, dur):
    im = Image.new('RGB', (W,H), (150,104,52)); d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(900): d.point((r.randrange(W), r.randrange(H)), fill=(176,128,70))
    d.polygon([(122,0),(134,0),(140,170),(196,215),(220,300),(182,372),(140,388),(140,480),(128,480),(128,392),(70,360),(48,280),(72,214),(124,170)], fill=(24,78,120))
    n = int(14*clamp((lt-.3)/max(1, dur*.6)))
    for i in range(n):
        x = 98+(i % 4)*28+(i//4 % 2)*9; y = 226+(i//4)*36
        shaded(im, lambda d: d.polygon([(x-5,y-13),(x,y-19),(x+5,y-13),(x+5,y+12),(x-5,y+12)], fill=255), OR, bevel=2)
    return im
@S('attente', t1='Quelques semaines,', t2='*croit-on.*', size=72, ramp=PAPER)
def a1(t, lt, dur):
    G = fond(20, 60, 20, 135, 300, 190, 70); d = ImageDraw.Draw(G)
    d.rectangle([55,190,215,370], fill=225, outline=30, width=3); d.rectangle([55,190,215,226], fill=70)
    mois = ['JUIN 1967','JUILLET 1967','SEPT. 1967','DÉC. 1967','1968','1969','1971','1973']; i = min(7, int(max(0,lt-.5)*2.4))
    d.text((135,208), mois[i], font=font(15), fill=255, anchor='mm')
    for j in range(5):
        for k in range(7):
            x, y = 66+k*21, 238+j*25; d.rectangle([x,y,x+15,y+18], outline=120)
            if j*7+k < int(lt*11) % 36: d.line([x,y,x+15,y+18], fill=40, width=2); d.line([x,y+18,x+15,y], fill=40, width=2)
    return G
@S('attente', 'sable', -1.4, t1='Le sable', t2='*recouvre tout.*', ramp=SEPIA)
def a2(t, lt, dur):
    im = ciel_c((60,36,20), (220,160,80), 300); eau(im, t, 306, (80,66,44), (160,130,80)); cargo(im, 135, 350, 1.2, OR, clamp(lt/3))
    d = ImageDraw.Draw(im); r = random.Random(5)
    for i in range(int(90+260*clamp(lt/3))):
        x = (r.random()*W+t*r.uniform(70,170)) % W; y = r.randrange(110,470); d.line([x,y,x+r.randrange(3,11),y+1], fill=(240,200,120))
    return im
@S('attente', 'flotte', -.6, t1='La flotte', t2='*jaune.*', ramp=EMBER, punch='FLOTTE JAUNE', punchw='flotte', py=1500)
def a3(t, lt, dur): return lac(t, 1.0, 5, 288, (60,40,10), (250,190,60))
@S('peuple', t1='Aller où ?', t2='*Nulle part.*', ramp=DUSK)
def p1(t, lt, dur):
    G = fond(8, 70, 10, 135, 280, 150, 100); d = ImageDraw.Draw(G); d.rectangle([0,390,W,H], fill=24)
    for x in range(0,271,30): d.line([x,340,x,390], fill=150, width=3)
    d.line([0,340,270,340], fill=170, width=4); d.line([0,362,270,362], fill=110, width=2)
    figure(G, 96, 456, 210, 'ouvrier', face=1, seed=4, light=225); figure(G, 190, 450, 190, 'monsieur', face=-1, seed=8, light=225); return G
@S('peuple', 'Anglais', -.3, t1='Huit pays,', t2='*un seul lac.*', ramp=COLD, note='EN PLEINE GUERRE FROIDE')
def p2(t, lt, dur):
    im = Image.new('RGB', (W,H), (10,18,40)); spotlight(im, 135, 60, 180, (60,90,150), .5, 80, 470)
    noms = [('ANGLAIS','Anglais'),('POLONAIS','Polonais'),('ALLEMANDS','Allemands'),('SUÉDOIS','Suédois'),('BULGARES','Bulgares')]
    d = ImageDraw.Draw(im)
    for i, (n, w) in enumerate(noms):
        if since(t,'peuple',w) < 0: continue
        u = ease(since(t,'peuple',w)/.3); y = 176+i*44
        d.rectangle([135-92*u, y, 135+92*u, y+36], fill=(28,48,96), outline=(122,160,218))
        d.text((135, y+19), n, font=font(17), fill=(255,255,255), anchor='mm')
    return im
@S('peuple', 'réunissent', -.6, t1='Ils fondent', t2='*une association.*', ramp=SEPIA, ban='OCTOBRE 1967', banw='fondent', col=(140,90,30))
def p3(t, lt, dur):
    G = fond(14, 70, 14, 135, 220, 150, 110, sol=26, soly=430); d = ImageDraw.Draw(G)
    d.line([135,120,135,218], fill=120); d.polygon([(112,232),(158,232),(148,214),(122,214)], fill=250)
    for x, k, sd, f in ((44,'ouvrier',2,1), (92,'monsieur',5,1), (180,'bourgeois',9,-1), (228,'docteur',12,-1)):
        figure(G, x, 432, 150, k, face=f, seed=sd, light=225)
    d = ImageDraw.Draw(G); d.rectangle([46,366,224,380], fill=150, outline=20); d.rectangle([60,380,70,440], fill=60); d.rectangle([200,380,210,440], fill=60); return G
@S('jeux', t1='Football', t2='*sur le pont.*', ramp=TEAL)
def j1(t, lt, dur):
    im = ciel_c((20,60,120), (180,210,220), 300); eau(im, t, 300)
    d = ImageDraw.Draw(im); d.polygon([(0,380),(270,366),(270,480),(0,480)], fill=(130,70,44)); d.line([0,380,270,366], fill=(250,196,120), width=3)
    G = im.convert('L')
    for x, sd, f in ((62,1,1), (206,6,-1)): figure(G, x, 436, 118, 'ouvrier', phase=t*7+sd, face=f, seed=sd, light=235)
    m = Image.fromarray(((np.array(G) != np.array(im.convert('L')))*255).astype(np.uint8)); im.paste(tone(G, PAPER), (0,0), m)
    u = (t*.9) % 1; x = 82+106*(u if int(t*.9) % 2 == 0 else 1-u); y = 418-math.sin(math.pi*u)*90
    sphere(im, x, y, 9, RAMP_ICE); return im
@S('jeux', '1968', -.6, t1='Leurs propres', t2='*Jeux olympiques.*', ramp=COLD, num='1968', numw='1968')
def j2(t, lt, dur):
    im = lac(t, .6, 3, 300, (16,30,70), (120,160,200)); d = ImageDraw.Draw(im)
    for i, (dx, dy, c) in enumerate(((-34,0,(86,150,232)), (0,0,(240,240,240)), (34,0,(255,84,56)), (-17,16,(250,196,80)), (17,16,(110,200,100)))):
        u = clamp((lt-.6-i*.3)/.4)
        if u > 0: d.arc([135+dx-15, 222+dy-15, 135+dx+15, 222+dy+15], -90, -90+360*u, fill=c, width=4)
    return im
@S('jeux', 'médailles', -1.0, t1='Des médailles', t2='*faites à bord.*', ramp=EMBER)
def j3(t, lt, dur):
    im = Image.new('RGB', (W,H), (16,10,24)); spotlight(im, 135, 20, 160, (170,120,50), .7, 60, 470)
    for i, (x, y, r, rp) in enumerate(((66,318,34,RAMP_ICE), (135,292,48,OR), (206,328,32,ROUILLE))):
        if lt < .2+i*.35: continue
        a = math.sin(t*1.7+i)*6; d = ImageDraw.Draw(im)
        d.polygon([(x-18,150),(x-4,150),(x+a+4,y-r+4),(x+a-10,y-r+6)], fill=(200,50,50)); d.polygon([(x+4,150),(x+18,150),(x+a+10,y-r+6),(x+a-4,y-r+4)], fill=(240,240,240))
        sphere(im, x+a, y, r, rp); d = ImageDraw.Draw(im); d.text((x+a, y), str((2,1,3)[i]), font=font(r), fill=(40,20,10), anchor='mm')
    return im
@S('timbres', t1='Et ils dessinent', t2='*des timbres.*', size=72)
def m1(t, lt, dur):
    im = Image.new('RGB', (W,H), (56,32,20)); spotlight(im, 135, 60, 190, (180,130,70), .55, 60, 470)
    for i, (x, y, s) in enumerate(((76,250,.6), (196,264,.6), (84,372,.6), (192,380,.6))):
        if lt > .2+i*.45: timbre(im, x, y+math.sin(t*1.4+i)*3, s, False)
    return im
@S('timbres', 'Sans', -.4, t1='Un petit pays', t2='*flottant.*', ramp=DUSK, note='COINCÉ ENTRE DEUX ARMÉES')
def m2(t, lt, dur):
    im = lac(t, .8, 5, 290, (30,16,50), (230,120,70)); d = ImageDraw.Draw(im)
    d.line([135,226,135,330], fill=(240,230,210), width=2)
    d.polygon([(136,228),(190,232+math.sin(t*5)*4),(188,262+math.sin(t*5+1)*4),(136,258)], fill=(250,196,80)); d.text((162,245), 'GBLA', font=font(13), fill=(40,20,10), anchor='mm'); return im
@S('releve', t1='Les équipages', t2='*se relaient.*', ramp=COLD, num=lambda t, lt: f'{int(3000*ease((lt-.6)/2.2)):,}'.replace(',', ' ')+' +', numw=None, note='PERSONNES PASSÉES À BORD')
def e1(t, lt, dur):
    G = fond(8, 50, 8, 135, 300, 180, 100, sol=18, soly=420); d = ImageDraw.Draw(G); d.polygon([(0,420),(270,420),(270,430),(0,430)], fill=90)
    for i in range(6):
        x = (i*56+lt*36) % 330-30; figure(G, x, 440, 120, ('ouvrier','monsieur','femme' if i == 3 else 'ouvrier')[i % 3], phase=t*6+i*2, face=1, seed=i*3+1, bag=True, light=225)
    return G
@S('releve', 'contournent', -1.0, t1="Toute l'Afrique", t2='*à contourner.*', ramp=COLD, note='TRAJET SIMPLIFIÉ')
def e2(t, lt, dur):
    cam = Cam(28, 12, 2.5, 280); im = carte(cam, {'Egypt':(150,90,40)}); d = ImageDraw.Draw(im)
    route = [(0,50),(-10,44),(-18,28),(-20,14),(-12,0),(2,-8),(10,-22),(18,-35),(30,-36),(42,-22),(52,-4),(56,12),(66,18),(72,18)]
    pts = [cam(*p) for p in route]; u = clamp(lt/max(2.5, dur*.75)); dashed(d, pts, (255,200,90), u, 6, 3, 3, -t*12)
    d.line([cam(32.3,31.3), cam(32.6,29.9)], fill=RED, width=5); return im
@S('releve', 'construit', -.6, t1='Des pétroliers', t2='*toujours plus grands.*', size=70, ramp=DUSK)
def e3(t, lt, dur):
    im = ciel_c((16,24,56), (200,110,80), 240); eau(im, t, 246)
    for i, (y, s) in enumerate(((276,.4), (336,.7), (420,1.15))):
        u = ease((lt-i*.6)/.5)
        if u <= 0: continue
        x = 135-(1-u)*220; shaded(im, lambda d: d.polygon([(x-105*s,y-14*s),(x+88*s,y-14*s),(x+112*s,y-30*s),(x+96*s,y+16*s),(x-96*s,y+16*s)], fill=255), ROUILLE, bevel=5)
        shaded(im, lambda d: d.rectangle([x-94*s,y-46*s,x-62*s,y-14*s], fill=255), RAMP_ICE, bevel=3)
    return im
@S('retour', t1='1975 :', t2='*le canal va rouvrir.*', size=72)
def r1(t, lt, dur): return suez(t, 68+6*ease(lt/dur), 30.3, 32.6, clamp(1-(lt-1.0)/.8), True)
@S('retour', 'dérange', -.6, t1='Sur les', t2='*quatorze…*', ramp=EMBER)
def r2(t, lt, dur):
    im = Image.new('RGB', (W,H), (18,10,24)); spotlight(im, 135, 60, 190, (150,80,50), .4, 80, 470)
    out = since(t,'retour','seuls')
    for i in range(14):
        x, y = 48+(i % 4)*58+(29 if i >= 12 else 0), 190+(i//4)*56
        if i in (5, 6) or out < 0: cargo(im, x, y, .27, OR if out < 0 or i not in (5,6) else RAMP_ICE)
        elif out < (i % 7)*.12: cargo(im, x, y, .27, OR)
        else: cargo(im, x, y, .27, [(8,8,14),(16,16,24),(26,26,36),(38,38,50),(52,52,66),(70,70,84)])
    if out > .9:
        d = ImageDraw.Draw(im); d.rectangle([76,222,196,266], outline=(130,214,226), width=2)
    return im
@S('retour', 'allemands', -.5, t1='Deux navires', t2='*rentrent.*', ramp=COLD, ban='ALLEMAGNE DE L\'OUEST', banw='allemands', bs=52, col=(40,80,140))
def r3(t, lt, dur):
    im = ciel_c((24,40,80), (240,170,100), 300); eau(im, t, 306); cargo(im, 60+lt*14, 346, .72, RAMP_ICE); cargo(im, 150+lt*14, 410, .95, OR); return im
@S('retour', 'Hambourg', -.4, t1='Hambourg,', t2='*la foule.*', ramp=DUSK)
def r4(t, lt, dur):
    G = fond(20, 110, 20, 135, 240, 170, 90); d = ImageDraw.Draw(G)
    for x, h in ((10,70),(48,96),(86,64),(190,88),(232,70)):
        d.polygon([(x,300),(x,300-h),(x+16,300-h-22),(x+32,300-h),(x+32,300)], fill=36)
    d.rectangle([0,300,W,H], fill=30); r = random.Random(2)
    d.polygon([(70,296),(210,296),(196,326),(84,326)], fill=150, outline=240); d.rectangle([88,272,112,296], fill=220); d.line([150,296,150,240], fill=220, width=2)
    for row, (y, n, hh) in enumerate(((372,12,46), (412,10,62), (466,8,90))):
        for i in range(n):
            x = (i+.5)*270/n+r.uniform(-7,7); bras = math.sin(t*5+i*2+row) > .2
            figure(G, x, y, hh+r.uniform(-6,6), r.choice(('monsieur','femme','ouvrier','bourgeois')), face=r.choice((-1,1)), seed=row*20+i,
                   arms=[(x-hh*.22, y-hh*1.02), None] if bras else None, light=200)
    return G
@S('fin', t1='Huit ans,', t2='*pour six jours.*', ramp=EMBER, punch='8 ANS', punchw='Huit', py=1470)
def f1(t, lt, dur):
    im = lac(t, 1.0, 3, 300, (30,8,16), (200,70,40)); return im
@S('fin', 'Nous', -.4, t1='Les portes', t2='*du monde.*', ramp=COLD)
def f2(t, lt, dur):
    im = globe_plan(t, R=96, lon=20, lat=22, v=8); return im
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="AVEC QUI SERAIS-TU COINCÉ ?", banw='avec', banoff=-1.0, z=.14, bs=50)
def f3(t, lt, dur):
    G = fond(10, 90, 12, 190, 260, 150, 100, sol=16, soly=400); ciel(G, t, 60, 250); d = ImageDraw.Draw(G)
    for x in range(0,271,34): d.line([x,366,x,402], fill=130, width=3)
    d.line([0,366,270,366], fill=170, width=4); figure(G, 100, 448, 170, 'ouvrier', face=1, seed=13, light=235); return G

def _mini():
    im = lac(.3, 1.0, 3, 300, (40,26,8), (240,170,50)); return im
cover_std(_mini, 'LA FLOTTE', 'JAUNE', 'CANAL DE SUEZ, 1967')
go([('h2', .2, 'Pen drawing', .8), ('g1', .05, 'Cinematic thunderclap, big', .45), ('g2', .5, 'Latch, heavy', .8), ('g3', .2, 'Splash', .6), ('a1', .6, 'Page turn', .8),
    ('a2', .1, 'wind', .6), ('p3', .2, 'Wood touch', .7), ('j3', .2, 'Shimmer, medium, soft', .4), ('r3', .1, 'wave', .5)])
