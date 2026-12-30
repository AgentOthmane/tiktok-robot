"""Le signal Wow!"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

def feuille(G, t, cercle=0.0, mot=False, code='6EQUJ5', y0=196, lum=222, defile=0.0):
    d = ImageDraw.Draw(G); d.rectangle([22,y0,248,y0+246], fill=lum, outline=30, width=2)
    r = random.Random(3)
    for j in range(16):
        y = y0+14+j*15-(defile % 15)
        for i in range(12):
            v = r.choice('1 1 2 11 3  2 1')
            if not (i == 6 and 4 <= j <= 9): d.text((36+i*18, y), v, font=font(11), fill=60, anchor='mm')
    for k, ch in enumerate(code): d.text((144, y0+74+k*15), ch, font=font(15), fill=10, anchor='mm')
    for y in range(y0+8, y0+240, 20): d.ellipse([25,y,29,y+4], fill=40); d.ellipse([241,y,245,y+4], fill=40)
def rouge(o_im, cercle, mot, y0=196):
    """cercle rouge et mot, dessinés en couleur par-dessus."""
    d = ImageDraw.Draw(o_im)
    if cercle > 0: d.arc([128, y0+62, 160, y0+162], -90, -90+360*ease(clamp(cercle)), fill=(230,30,30), width=4)
    if mot: d.text((202, y0+100), 'Wow!', font=font(24), fill=(230,30,30), anchor='mm')
    return o_im
def radio(G, t, x=135, base=410, s=1.0, an=0.0):
    d = ImageDraw.Draw(G)
    d.rectangle([x-110*s, base-8, x+110*s, base], fill=30, outline=150)
    d.polygon([(x-100*s,base-8), (x-86*s,base-96*s), (x-70*s,base-8)], outline=220, width=2)
    for i in range(7): d.line([x-100*s+i*4*s, base-8, x-86*s, base-96*s], fill=150)
    pts = [(x+96*s-math.sin(i/12*math.pi)*18*s, base-8-i*9*s) for i in range(13)]
    d.line(pts, fill=235, width=max(3,int(5*s)))
    for p in pts[::3]: d.line([p, (x+108*s, base-8)], fill=120)
    d.rectangle([x-8*s, base-24*s, x+6*s, base-8], fill=200)
def onde(G, x0, y0, x1, y1, t, n=6, col=240):
    d = ImageDraw.Draw(G); an = math.atan2(y1-y0, x1-x0); L = math.hypot(x1-x0, y1-y0)
    for i in range(n):
        u = (i/n+t*.45) % 1; x, y = x0+(x1-x0)*u, y0+(y1-y0)*u; r = 10+10*u
        a = math.degrees(an); d.arc([x-r,y-r,x+r,y+r], a-60, a+60, fill=int(col*(.35+.65*u)), width=3)
def nuit(t, a=90, sol=10, soly=410): 
    G = fond(4, 30, 8, 135, 250, 160, a); ciel(G, t, 120, 380); ImageDraw.Draw(G).rectangle([0,soly,W,H], fill=sol); return G
INT = [6, 14, 26, 30, 19, 5]

@S('hook', t1='Regarde cette', t2='*feuille.*', ramp=PAPER, z=.16, cy=300)
def h1(t, lt, dur):
    G = fond(16, 50, 12, 135, 300, 170, 90); feuille(G, t, defile=max(0, 1-lt)*60); return G
@S('hook', 'entouré', -.7, t1='Un seul mot :', t2='*Wow !*', ramp=PAPER, z=0)
def h2(t, lt, dur):
    G = fond(16, 50, 12, 135, 300, 170, 90); feuille(G, t)
    return rouge(tone(G, PAPER), since(t,'hook','entouré')/.9, since(t,'hook','écrit') > 0)
@S('hook', 'peut', -.8, t1='Reçu du ciel', t2="*ce soir d'été.*", ramp=COLD, punch='WOW !', punchw='peut', py=1440)
def h3(t, lt, dur):
    G = nuit(t, 110); radio(G, t, 135, 418, .8); onde(G, 40, 170, 190, 350, t); return G
@S('ohio', t1='Août 1977,', t2='*dans l\'Ohio.*', ramp=DUSK, ban='ÉTATS-UNIS', banw='Ohio')
def o1(t, lt, dur):
    G = nuit(t, 100); radio(G, t, 135, 418, 1.0); return G
@S('ohio', 'grande', -.8, t1='Big Ear,', t2='*la grande oreille.*', ramp=COLD)
def o2(t, lt, dur):
    G = nuit(t, 120); radio(G, t, 135, 420, 1.15); onde(G, 135, 150, 230, 330, t, 5); return G
@S('ohio', 'Jour', -.4, t1='Jour et nuit,', t2='*il écoute.*', ramp=DUSK)
def o3(t, lt, dur):
    u = (lt*.45) % 1; G = fond(int(10+80*max(0,math.sin(u*6.28))), int(36+90*max(0,math.sin(u*6.28))), 8, 135, 250, 130, 80); d = ImageDraw.Draw(G)
    a = math.pi+u*2*math.pi; x, y = 135+105*math.cos(a), 320+110*math.sin(a); d.ellipse([x-13,y-13,x+13,y+13], fill=250)
    d.rectangle([0,412,W,H], fill=10); radio(G, t, 135, 420, .9); return G
@S('papier', t1='Une machine', t2='*imprime.*', ramp=PAPER)
def p1(t, lt, dur):
    G = fond(10, 46, 10, sol=16, soly=430); d = ImageDraw.Draw(G); h = int(clamp(lt/2.4)*190)
    d.rectangle([70,238,200,238+h], fill=225)
    r = random.Random(int(5))
    for j in range(h//12):
        for i in range(8): d.text((80+i*16, 248+j*12), r.choice(' 1 2 1 1'), font=font(10), fill=50, anchor='mm')
    solid(G, lambda d: d.rectangle([48,196,222,240], fill=255), 40, 170, 6); d = ImageDraw.Draw(G)
    for x in (66,86,106): d.ellipse([x-4,210,x+4,218], fill=250 if math.sin(t*8+x) > 0 else 60)
    return G
@S('papier', 'bruit', -.7, t1='Du bruit,', t2='*encore du bruit.*', ramp=TOXIC)
def p2(t, lt, dur):
    G = fond(6, 24, 6); d = ImageDraw.Draw(G); r = random.Random(int(t*14))
    for k, y in enumerate((250, 320, 390)):
        d.line([(x, y+r.uniform(-16,16)) for x in range(10, 262, 5)], fill=220-k*40, width=2)
    return G
@S('papier', 'Quelques', -.3, t1='Puis Jerry Ehman', t2='*lit les pages.*', size=72, ramp=SEPIA, ban='ASTRONOME', banw='astronome')
def p3(t, lt, dur):
    G = fond(8, 50, 8, 180, 260, 130, 130, sol=20, soly=420); d = ImageDraw.Draw(G); d.rectangle([60,330,250,342], fill=110)
    figure(G, 66, 440, 160, 'docteur', face=1, seed=21, arms=[None,(128,322)]); d = ImageDraw.Draw(G)
    u = (t*1.4) % 1; d.polygon([(130,330),(200,330),(200-60*u,276+20*u),(132,286)], fill=225, outline=40); d.rectangle([128,322,210,332], fill=200); return G
@S('code', t1='Et soudain :', t2='*6EQUJ5.*', ramp=PAPER, z=0, shake=lambda lt: 2 if lt < .35 else 0)
def c1(t, lt, dur):
    G = fond(16, 50, 12, 135, 300, 170, 90); feuille(G, t); return rouge(tone(G, PAPER), lt/1.0, False)
@S('code', 'force', -.9, t1='La force', t2='*du signal.*', ramp=COLD, note='INTENSITÉ REPRÉSENTÉE PAR LES CARACTÈRES')
def c2(t, lt, dur):
    G = fond(6, 30, 6); d = ImageDraw.Draw(G); d.line([30,420,250,420], fill=200, width=2)
    pts = []
    for i, (ch, v) in enumerate(zip('6EQUJ5', INT)):
        x = 48+i*36; u = ease(clamp((lt-.2-i*.4)/.35)); h = v*6*u
        if u > 0:
            d.rectangle([x-12, 420-h, x+12, 420], fill=150 if i != 3 else 245); pts.append((x, 420-h))
        d.text((x, 438), ch, font=font(18), fill=255, anchor='mm')
    if len(pts) > 1: d.line(pts, fill=255, width=2)
    return G
@S('code', 'Exactement', -.4, t1='Une source lointaine', t2='*qui passe.*', size=68, ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def c3(t, lt, dur):
    G = nuit(t, 80); beam(G, 135, 410, 180, 70, 10, 110); radio(G, t, 135, 420, .55); d = ImageDraw.Draw(G)
    x = 20+230*clamp(lt/dur); glow(G, x, 230, 26, 240); d = ImageDraw.Draw(G); d.ellipse([x-6,224,x+6,236], fill=255)
    k = math.exp(-((x-135)/45)**2); d.rectangle([60,300-60*k,72,300], fill=240); return G
@S('duree', t1='Il dure', t2='*72 secondes.*', ramp=EMBER, num=lambda t, lt: f'{int(72*ease(lt/1.0))} s')
def d1(t, lt, dur):
    G = fond(6, 40, 8); d = ImageDraw.Draw(G); d.ellipse([65,250,205,390], outline=110, width=6)
    u = ease(lt/2.6); d.arc([65,250,205,390], -90, -90+360*u, fill=255, width=8); a = -math.pi/2+2*math.pi*u; d.line([135,320,135+54*math.cos(a),320+54*math.sin(a)], fill=255, width=3); return G
@S('duree', 'fréquence', -.8, t1="La fréquence", t2="*de l'hydrogène.*", ramp=TEAL, num='1420', numw='fréquence', note='FRÉQUENCE EN MHZ')
def d2(t, lt, dur):
    G = fond(6, 30, 8); d = ImageDraw.Draw(G); d.line([16,420,254,420], fill=200, width=2); r = random.Random(int(t*10))
    for x in range(18, 254, 5):
        h = r.uniform(4,18) if abs(x-150) > 5 else 130*ease(lt/1.2); d.line([x,420,x,420-h], fill=255 if abs(x-150) <= 5 else 110, width=3)
    return G
@S('duree', 'élément', -.5, t1="Le plus courant", t2="*de l'Univers.*", ramp=DUSK)
def d3(t, lt, dur):
    G = fond(4, 24, 4); ciel(G, t, 160, 470); atome_ = None; d = ImageDraw.Draw(G); glow(G, 135, 310, 80, 190); d = ImageDraw.Draw(G)
    d.ellipse([123,298,147,322], fill=250); d.ellipse([55,270,215,350], outline=140); a = t*2.2; x, y = 135+80*math.cos(a), 310+40*math.sin(a); d.ellipse([x-6,y-6,x+6,y+6], fill=255)
    d.text((135,310), 'H', font=font(18), fill=10, anchor='mm'); return G
@S('pourquoi', t1='Quel canal', t2='*choisirais-tu ?*', ramp=COLD)
def q1(t, lt, dur):
    G = nuit(t, 80); d = ImageDraw.Draw(G)
    for x, y, r in ((52,240,26),(220,370,34)):
        d.ellipse([x-r,y-r,x+r,y+r], fill=120, outline=230); d.ellipse([x-r*1.6,y-r*.4,x+r*1.6,y+r*.4], outline=150)
    onde(G, 80, 256, 196, 352, t, 6); return G
@S('pourquoi', 'scientifiques', -.4, t1='Des scientifiques', t2="*l'avaient proposé.*", size=68, ramp=SEPIA, ban='PROPOSÉ DÈS 1959', banw='proposé')
def q2(t, lt, dur):
    G = fond(8, 46, 8, sol=14, soly=430); d = ImageDraw.Draw(G); d.rectangle([24,200,246,332], fill=28, outline=160, width=4)
    d.line([40,312,230,312], fill=170); 
    for x in range(42, 230, 6): h = 80 if 132 <= x <= 138 else 8+(x*7) % 11; d.line([x,312,x,312-h], fill=255 if h > 40 else 140, width=2)
    d.text((136, 218), 'H', font=font(18), fill=255, anchor='mm')
    figure(G, 66, 448, 110, 'monsieur', face=1, seed=2); figure(G, 208, 448, 110, 'femme', face=-1, seed=7); return G
@S('pourquoi', 'Voilà', -.3, t1='Les mains', t2='*tremblent.*', ramp=EMBER, shake=lambda lt: 1, z=.2, cy=300)
def q3(t, lt, dur):
    G = fond(16, 60, 12, 135, 300, 170, 110); feuille(G, t); d = ImageDraw.Draw(G); d.line([60+math.sin(t*30)*3,460,126+math.sin(t*26)*3,330], fill=30, width=12); d.line([126,330,133,318], fill=250, width=6); return G
@S('retour', t1='On écoute', t2='*à nouveau.*', ramp=DUSK, ban='CONSTELLATION DU SAGITTAIRE', banw='Sagittaire', bs=52, col=(100,50,130))
def r1(t, lt, dur):
    G = nuit(t, 90); d = ImageDraw.Draw(G)
    pts = [(70,240),(104,222),(130,252),(166,228),(196,256),(170,292),(128,286),(130,252)]
    n = int(clamp((lt-.6)/2.0)*len(pts))
    if n > 1: d.line(pts[:n], fill=190)
    for x, y in pts: d.ellipse([x-3,y-3,x+3,y+3], fill=255)
    radio(G, t, 135, 420, .7); return G
@S('retour', 'Encore', -.4, t1='Encore', t2='*et encore.*', ramp=COLD)
def r2(t, lt, dur):
    G = nuit(t, 90)
    for i, (x, s) in enumerate(((56,.42),(135,.5),(214,.42))):
        solid(G, lambda d: d.pieslice([x-60*s*1.6, 330-60*s, x+60*s*1.6, 330+60*s], 0, 180, fill=255), 40, 190, 6); d = ImageDraw.Draw(G)
        d.line([x,330+60*s,x,410], fill=200, width=5); d.line([x,300,x,348], fill=170, width=2)
        d.arc([x-30,268-20+math.sin(t*3+i)*6,x+30,268+40+math.sin(t*3+i)*6], 220, 320, fill=200, width=2)
    return G
@S('retour', 'Rien', -.5, t1='Rien.', t2='*Le silence.*', ramp=COLD, punch='SILENCE', punchw='silence', py=1440)
def r3(t, lt, dur):
    G = fond(4, 18, 4); ciel(G, t, 50, 470); d = ImageDraw.Draw(G); u = ease(lt/1.0)
    d.line([(x, 320+math.sin(x*.2+t*8)*30*(1-u)) for x in range(10, 262, 3)], fill=230, width=2); return G
@S('pistes', t1='Un avion ?', t2='*Un satellite ?*', ramp=TEAL)
def s1(t, lt, dur):
    G = nuit(t, 80); d = ImageDraw.Draw(G); x = 30+lt*40
    d.polygon([(x,250),(x+50,244),(x+66,250),(x+50,256)], fill=220); d.polygon([(x+22,248),(x+34,222),(x+40,248)], fill=220); d.polygon([(x+22,252),(x+34,278),(x+40,252)], fill=220)
    if since(t,'pistes','satellite') > 0:
        y = 340; d.rectangle([180,y,204,y+20], fill=230); d.rectangle([140,y+4,176,y+16], fill=150, outline=240); d.rectangle([208,y+4,244,y+16], fill=150, outline=240)
    return G
@S('pistes', '2024', -.6, t1="Un nuage", t2="*d'hydrogène ?*", ramp=DUSK, num='2024', numw='2024', note="HYPOTHÈSE, PAS UNE PREUVE")
def s2(t, lt, dur):
    G = fond(4, 24, 4); ciel(G, t, 100, 470); pulse = ease(clamp(since(t,'pistes','briller',-.6)/.8))
    r = random.Random(6)
    for i in range(16): glow(G, 135+r.uniform(-60,60), 340+r.uniform(-34,34), r.uniform(26,46), 60+int(90*pulse))
    if pulse > .3: onde(G, 135, 340, 250, 430, t, 4)
    return G
@S('fin', t1='Une feuille,', t2='*un cercle rouge.*', ramp=PAPER, z=0)
def f1(t, lt, dur):
    G = fond(16, 50, 12, 135, 300, 170, 90); feuille(G, t); return rouge(tone(G, PAPER), lt/1.4, lt > 1.2)
@S('fin', 'Nous', -.6, t1='Nous écoutons', t2='*depuis si peu.*', ramp=COLD)
def f2(t, lt, dur):
    im = globe_plan(t, R=92, lon=-90, lat=30, v=11); d = ImageDraw.Draw(im)
    for i in range(3):
        u = (t*.3+i/3) % 1; r = 96+60*u; c = int(255*(1-u)); d.ellipse([135-r,285-r,135+r,285+r], outline=(c,c,int(c*.7)))
    return im
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="FAUDRAIT-IL RÉPONDRE ?", banw='répondre', banoff=-1.4, z=.14)
def f3(t, lt, dur):
    G = nuit(t, 110, 10, 420); beam(G, 190, 90, 420, 4, 56, 80); figure(G, 76, 428, 150, 'ouvrier', face=1, seed=13, light=235); radio(G, t, 196, 420, .4); return G

cover_std(lambda: (lambda G: (radio(G, .3, 135, 430, 1.0), onde(G, 40, 200, 180, 360, .3), G)[-1])(nuit(.3, 130, 12, 428)), 'SIGNAL', 'WOW !', "VENU DE L'ESPACE", DUSK)
go([('h2', .2, 'Pen drawing', .8), ('h3', .2, 'Radio tuning', .5), ('p1', .1, 'Typing, steady, medium', .5), ('c1', .05, 'Cinematic drum hit, massive', .5), ('d1', .1, 'Stopwatch', .5),
    ('q3', .1, 'Sub drop, long', .5), ('r1', .1, 'Scan, subtle', .5), ('r3', .9, 'Signal drop', .6), ('f3', .2, 'Riser, 2 s, soft', .25)])
