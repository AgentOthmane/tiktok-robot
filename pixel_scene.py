"""Opération Azorian : la CIA repêche un sous-marin soviétique (1968-1975)."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *
import numpy as np
from fx import shaded, sphere, spotlight, streaks, capsule, RAMP_BLUE, RAMP_ICE, RAMP_DARK

ACIER = [(14,18,28), (34,44,62), (60,76,100), (96,116,142), (150,172,196), (220,232,244)]
ROUGE = [(30,6,8), (76,16,18), (130,30,26), (188,52,36), (232,96,62), (255,170,130)]
OR = [(40,22,6), (92,52,12), (150,94,20), (206,146,36), (240,196,74), (255,236,170)]

def abysse(t, haut=(20,70,110), bas=(2,5,14), surf=None):
    im = Image.new('RGB', (W,H), bas); vgrad(im, [(0,haut), (.55,mix(haut,bas,.7)), (1,bas)], 0, H)
    d = ImageDraw.Draw(im); r = random.Random(11)
    for i in range(120):
        x = (r.random()*W+math.sin(t*.6+i)*4) % W; y = (r.random()*H+t*r.uniform(3,10)) % H; d.point((x,y), fill=(110,150,180))
    return im
def navire(im, x, y, s=1.0, t=0, trou=False):
    """Glomar Explorer : coque, derrick central, grues."""
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(im, lambda d: d.polygon([P(-110,-20), P(96,-20), P(120,-34), P(104,10), P(-100,10)], fill=255), ACIER, bevel=6)
    shaded(im, lambda d: d.rectangle([*P(-100,-52), *P(-66,-20)], fill=255), RAMP_ICE, bevel=3)
    shaded(im, lambda d: d.rectangle([*P(66,-44), *P(92,-20)], fill=255), RAMP_ICE, bevel=3)
    d = ImageDraw.Draw(im)
    for sd in (-1, 1): d.line([P(sd*30,-20), P(sd*7,-112)], fill=(232,120,70), width=max(2,int(3*s)))
    for k in range(6):
        u = k/6; w = 30-23*u; yy = -20-92*u; d.line([P(-w,yy), P(w-4,yy-15)], fill=(232,120,70)); d.line([P(w,yy), P(-w+4,yy-15)], fill=(232,120,70))
    d.rectangle([*P(-10,-118), *P(10,-110)], fill=(240,210,160))
    for mx in (-52, 44): d.line([P(mx,-20), P(mx,-60)], fill=(210,220,235), width=2); d.line([P(mx,-58), P(mx+22,-40)], fill=(210,220,235))
    if trou: d.rectangle([*P(-34,-8), *P(34,10)], fill=(2,6,14), outline=(130,214,226))
def sousmarin(im, x, y, s=1.0, ramp=ACIER, ang=0, missiles=False, etoile=True):
    tmp = Image.new('RGB', (W,H), (255,0,255))
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    shaded(tmp, lambda d: capsule(d, P(-92,0), P(86,0), 20*s), ramp, bevel=max(3,9*s))
    shaded(tmp, lambda d: d.polygon([P(-26,-18), P(-16,-46), P(22,-46), P(30,-18)], fill=255), ramp, bevel=5)
    shaded(tmp, lambda d: d.polygon([P(-104,-22), P(-90,0), P(-104,22), P(-112,18), P(-106,0), P(-112,-18)], fill=255), ramp, bevel=3)
    d = ImageDraw.Draw(tmp); d.line([P(2,-46), P(2,-62)], fill=(150,172,196), width=2)
    if missiles:
        for k in (-12, 2, 16): d.rectangle([*P(k-4,-38), *P(k+4,6)], fill=(20,12,14)); d.polygon([P(k-4,-28), P(k,-38), P(k+4,-28)], fill=(255,84,56)); d.rectangle([*P(k-2,-27), *P(k+2,2)], fill=(232,232,240))
    if etoile:
        cx, cy = P(52,-2); pts = [(cx+(9 if i % 2 == 0 else 4)*s*math.sin(i*math.pi/5), cy-(9 if i % 2 == 0 else 4)*s*math.cos(i*math.pi/5)) for i in range(10)]
        d.polygon(pts, fill=(255,60,50))
    a = np.array(tmp); m = Image.fromarray((((a != (255,0,255)).any(2))*255).astype(np.uint8))
    if ang: m = m.rotate(ang, center=(x,y)); tmp = tmp.rotate(ang, center=(x,y))
    im.paste(tmp, (0,0), m)
def pince(im, x, y, s=1.0, ouv=1.0, haut=0, casse=False):
    """Pince au bout d'un train de tubes ; y = poutre."""
    P = lambda dx, dy: (x+dx*s, y+dy*s); d = ImageDraw.Draw(im)
    d.line([x, haut, x, y], fill=(200,210,225), width=max(2,int(5*s)))
    for yy in range(int(haut)+6, int(y), 16): d.rectangle([x-4*s, yy, x+4*s, yy+3], fill=(232,120,70))
    shaded(im, lambda d: d.rectangle([*P(-88,-6), *P(88,8)], fill=255), OR, bevel=4)
    for i, k in enumerate((-72,-36,0,36,72)):
        if casse and i in (3,4): 
            shaded(im, lambda d: d.line([P(k,8), P(k+6,22)], fill=255, width=max(3,int(6*s))), ROUGE, bevel=2); continue
        for sd in (-1,1):
            e = (10+14*ouv)*sd
            shaded(im, lambda d: d.line([P(k,8), P(k+e,30), P(k+e*.25+(1-ouv)*0,52-ouv*4)], fill=255, width=max(3,int(5*s)), joint='curve'), OR, bevel=2)
def cailloux(im, y, n=26, seed=4, col=ACIER):
    r = random.Random(seed)
    for i in range(n): sphere(im, r.uniform(4,266), y+r.uniform(-6,30), r.uniform(5,11), col)
def surface(t, haut=(14,24,50), bas=(232,150,90), hz=300):
    im = Image.new('RGB', (W,H)); vgrad(im, [(0,haut), (1,bas)], 0, hz); d = ImageDraw.Draw(im); d.rectangle([0,hz,W,H], fill=(10,34,62)); r = random.Random(8)
    for i in range(170):
        y = hz+3+(r.random()**1.3)*(H-hz-3); x = (r.random()*W+t*(4+(y-hz)/10)) % (W+30)-15; d.line([x,y,x+3+(y-hz)/16,y], fill=(70,130,176) if i % 3 == 0 else (28,66,106))
    return im
def pacifique(t, s=1.5, lon=-170, lat=32):
    cam = Cam(lon, lat, s, 270); return cam, carte(cam, {'United States of America':(70,96,150), 'Russia':(130,50,44)})

@S('hook', t1='Regarde', t2='*ce navire.*', ramp=COLD)
def h1(t, lt, dur):
    im = surface(t); navire(im, 135, 340+math.sin(t*1.4)*2, .9+.05*ease(lt/3), t); return im
@S('hook', 'cailloux', -1.0, t1='Des cailloux,', t2='*pour un milliardaire ?*', size=70, ramp=COLD)
def h2(t, lt, dur):
    im = abysse(t); cailloux(im, 390, 34); navire(im, 135, 170, .45, t)
    d = ImageDraw.Draw(im); dashed(d, [(135,180),(135,380)], (200,230,255), clamp(lt/1.5), 5, 4, 2, t*10); return im
@S('hook', 'pourtant', -.5, t1='Sous sa coque,', t2='*une pince.*', ramp=COLD, punch='UNE PINCE', punchw='pince', py=1500)
def h3(t, lt, dur):
    im = abysse(t, (24,80,120)); navire(im, 135, 190, .8, t, True); pince(im, 135, 200+80*ease(lt/2.5), .75, 1, 188); return im
@S('hook', 'appartient', -1.2, t1="Elle appartient", t2="*à l'ennemi.*", ramp=COLD)
def h4(t, lt, dur):
    im = abysse(t, (10,30,60)); spotlight(im, 135, 10, 150, (120,30,30), .6, 100, 470); sousmarin(im, 135, 360, .95, ang=-6); return im
@S('perdu', t1='Mars 1968,', t2='*le Pacifique.*', ramp=COLD)
def p1(t, lt, dur):
    cam, im = pacifique(t, 1.5+.3*ease(lt/dur)); pin(ImageDraw.Draw(im), *cam(-180,40), t, (255,90,60)); return im
@S('perdu', 'sous-marin', -.5, t1='Le K-129', t2='*ne répond plus.*', ramp=TEAL, ban='SOUS-MARIN SOVIÉTIQUE', banw='soviétique', bs=56, col=(150,40,30))
def p2(t, lt, dur):
    im = abysse(t, (24,84,124)); sousmarin(im, 135, 280+lt*9, 1.0, ang=-min(10,lt*3)); d = ImageDraw.Draw(im)
    for i in range(12): 
        u = (t*.5+i/12) % 1; d.ellipse([56+i % 3*5, 260-u*130, 60+i % 3*5+u*3, 264-u*130+u*3], outline=(190,230,240))
    return im
@S('perdu', 'bord', -.5, t1='Des missiles,', t2='*près de 100 hommes.*', size=72, ramp=EMBER, note='SCHÉMA SIMPLIFIÉ')
def p3(t, lt, dur):
    im = abysse(t, (40,30,50)); sousmarin(im, 135, 280, 1.15, missiles=True, etoile=False); d = ImageDraw.Draw(im)
    r = random.Random(2); n = int(98*clamp((lt-.8)/2.4))
    for i in range(n):
        x = 44+(i % 14)*14; y = 322+(i//14)*11; d.ellipse([x-2,y-5,x+2,y-1], fill=(255,214,150)); d.rectangle([x-3,y,x+3,y+7], fill=(255,214,150))
    return im
@S('cherche', t1='Les Soviétiques', t2='*ne trouvent rien.*', size=72, ramp=TOXIC)
def c1(t, lt, dur):
    im = Image.new('RGB', (W,H), (6,20,16)); d = ImageDraw.Draw(im); cx, cy = 135, 300
    for r_ in (40,75,110): d.ellipse([cx-r_,cy-r_,cx+r_,cy+r_], outline=(50,130,90))
    d.line([cx-115,cy,cx+115,cy], fill=(30,80,60)); d.line([cx,cy-115,cx,cy+115], fill=(30,80,60))
    a = t*2.2
    for k in range(14): d.line([cx,cy,cx+110*math.cos(a-k*.05),cy+110*math.sin(a-k*.05)], fill=(int(180-k*11),int(255-k*14),int(150-k*9)))
    return im
@S('cherche', 'micros', -.8, t1='Des micros', t2='*au fond des mers.*', ramp=COLD, ban='ÉCOUTE SOUS-MARINE AMÉRICAINE', banw='micros', bs=46, col=(40,80,140))
def c2(t, lt, dur):
    im = abysse(t, (18,60,100)); d = ImageDraw.Draw(im); d.polygon([(0,400),(60,384),(140,402),(210,386),(270,398),(270,480),(0,480)], fill=(26,30,46))
    for i, x in enumerate((50,135,220)):
        shaded(im, lambda d: d.rectangle([x-7,366,x+7,396], fill=255), ACIER, bevel=3); sphere(im, x, 360, 8, OR)
    d = ImageDraw.Draw(im)
    for i in range(6):
        u = (t*.45+i/6) % 1; r_ = 12+170*u; c = int(255*(1-u)); d.arc([135-r_,200-r_,135+r_,200+r_], 10, 170, fill=(c,c,min(255,c+40)), width=2)
    sphere(im, 135, 200, 7, ROUGE); return im
@S('cherche', 'photographient', -.8, t1='Ils photographient', t2="*l'épave.*", size=70, ramp=COLD)
def c3(t, lt, dur):
    im = abysse(t, (4,12,26)); spotlight(im, 135, 12, 130, (110,150,190), .75, 140, 440); cailloux(im, 400, 18); sousmarin(im, 135, 374, .85, ang=8)
    d = ImageDraw.Draw(im)
    for x0, y0, sx, sy in ((30,300,1,1),(240,300,-1,1),(30,440,1,-1),(240,440,-1,-1)): d.line([x0,y0,x0+22*sx,y0], fill=(255,255,255), width=3); d.line([x0,y0,x0,y0+22*sy], fill=(255,255,255), width=3)
    if 1.2 < lt < 1.4 or 2.6 < lt < 2.8: im = Image.blend(im, Image.new('RGB',(W,H),(255,255,255)), .6)
    return im
@S('profondeur', t1='Environ', t2='*5 000 mètres.*', ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def d1(t, lt, dur):
    im = abysse(t, (60,150,190)); d = ImageDraw.Draw(im); navire(im, 100, 172, .34, t); d = ImageDraw.Draw(im); u = ease(lt/2.6)
    d.line([230,176,230,386], fill=(220,235,250), width=2)
    for i in range(6): d.line([224,176+i*42,236,176+i*42], fill=(220,235,250)); d.text((210,176+i*42), f'{i*1000}', font=font(10), fill=(220,235,250), anchor='rm')
    d.polygon([(226,176+210*u),(242,168+210*u),(242,184+210*u)], fill=(255,84,56)); sousmarin(im, 100, 392, .4, ang=6); return im
@S('profondeur', 'Titanic', -.6, t1='Plus profond', t2='*que le Titanic.*', ramp=COLD, note='ÉPAVE DU TITANIC : ENVIRON 3 800 M')
def d2(t, lt, dur):
    im = abysse(t, (20,70,110)); d = ImageDraw.Draw(im)
    d.line([20,310,250,310], fill=(130,214,226)); d.line([20,396,250,396], fill=(255,84,56))
    d.polygon([(40,292),(140,292),(134,310),(46,310)], fill=(150,172,196))
    for k in range(4): d.rectangle([58+k*20,278,66+k*20,292], fill=(220,120,70))
    d.text((196,298), '3 800 m', font=font(15), fill=(200,240,255), anchor='mm')
    if lt > .9: sousmarin(im, 96, 378, .45); d = ImageDraw.Draw(im); d.text((200,380), '~5 000 m', font=font(17), fill=(255,150,110), anchor='mm')
    return im
@S('profondeur', 'CIA', -.6, t1='La CIA veut', t2='*la prendre.*', ramp=EMBER, punch='EN SECRET', punchw='sache', py=1480)
def d3(t, lt, dur):
    G = fond(8, 60, 8, 135, 240, 150, 110, sol=14, soly=420); d = ImageDraw.Draw(G); d.rectangle([96,140,174,196], fill=190, outline=20)
    d.text((135,168), 'CIA', font=font(24), fill=10, anchor='mm'); d.rectangle([30,380,240,396], fill=110); d.rectangle([44,396,56,450], fill=50); d.rectangle([214,396,226,450], fill=50)
    for x, k, sd, f in ((52,'monsieur',3,1), (135,'bourgeois',7,1), (220,'monsieur',11,-1)): figure(G, x, 444, 165, k, face=f, seed=sd, light=225)
    d = ImageDraw.Draw(G); d.rectangle([30,380,240,396], fill=130, outline=20); d.polygon([(112,372),(168,372),(176,380),(104,380)], fill=240); return G
@S('couverture', t1='Il faut', t2='*un énorme mensonge.*', size=70, ramp=SEPIA)
def v1(t, lt, dur):
    G = fond(14, 70, 14, 135, 300, 180, 90, sol=22, soly=410); d = ImageDraw.Draw(G)
    d.polygon([(74,196),(196,196),(196,276),(166,338),(135,356),(104,338),(74,276)], fill=232, outline=20)
    for x in (108,162): d.ellipse([x-17,240,x+17,258], fill=20)
    d.arc([104,274,166,322], 20, 160, fill=20, width=5); d.line([74,214,40,262], fill=160, width=3); d.line([196,214,230,262], fill=160, width=3); return G
@S('couverture', 'Howard', -.8, t1='Howard Hughes', t2='*prête son nom.*', ramp=DUSK, ban='MILLIARDAIRE AMÉRICAIN', banw='Howard', bs=56, col=(120,60,30))
def v2(t, lt, dur):
    G = fond(8, 80, 8, 135, 250, 160, 120, sol=16, soly=430); beam(G, 135, 100, 440, 20, 120, 80)
    figure(G, 135, 440, 230, 'monsieur', face=1, seed=17, light=240)
    d = ImageDraw.Draw(G)
    for i in range(14):
        x = 20+(i*41) % 240; y = (lt*70+i*57) % 300+140
        if abs(x-135) > 55: d.rectangle([x,y,x+18,y+10], fill=170, outline=40); d.text((x+9,y+5), '$', font=font(9), fill=20, anchor='mm')
    return G
@S('couverture', 'construit', -.5, t1='Le Glomar', t2='*Explorer.*', ramp=COLD, note='OFFICIELLEMENT : MINIER')
def v3(t, lt, dur):
    im = surface(t, (30,60,110), (240,190,130), 300); navire(im, 135, 360, 1.12, t); return im
@S('couverture', 'manganèse', -.6, t1='Ramasser', t2='*du manganèse.*', ramp=TEAL)
def v4(t, lt, dur):
    im = abysse(t, (14,60,80)); spotlight(im, 135, 20, 150, (60,150,150), .45, 90, 470)
    for i, (x,y,r_) in enumerate(((80,330,34),(178,302,26),(150,392,44),(60,404,22),(226,380,28))):
        if lt > i*.25: sphere(im, x, y+math.sin(t+i)*3, r_, ACIER)
    return im
@S('couverture', 'presse', -.4, t1='La presse', t2='*y croit.*', ramp=PAPER)
def v5(t, lt, dur):
    G = fond(20, 60, 20, 135, 300, 190, 80); d = ImageDraw.Draw(G); u = ease(lt/.5); w = 100*u
    d.rectangle([135-w,190,135+w,400], fill=228, outline=20, width=3)
    if u > .9:
        d.text((135,212), 'LE JOURNAL', font=font(17), fill=10, anchor='mm'); d.line([44,228,226,228], fill=20, width=2)
        d.text((135,248), 'UN MILLIARDAIRE', font=font(14), fill=10, anchor='mm'); d.text((135,266), 'EXPLORE LES FONDS', font=font(14), fill=10, anchor='mm')
        r = random.Random(3)
        for j in range(13):
            for x in (46,140): d.line([x, 284+j*8, x+r.randrange(60,84), 284+j*8], fill=110)
    return G
@S('pince', t1='Juillet 1974,', t2='*sur place.*', ramp=DUSK)
def n1(t, lt, dur):
    im = surface(t, (40,20,60), (240,120,70), 290); navire(im, 30+110*ease(lt/3), 336+math.sin(t*1.4)*2, .85, t); return im
@S('pince', 'Tube', -.5, t1='Tube après tube,', t2='*la pince descend.*', size=72, ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def n2(t, lt, dur):
    im = abysse(t, (24,80,120)); navire(im, 135, 180, .6, t, True); u = ease(clamp(lt/max(3,dur)))
    pince(im, 135, 212+110*u, .6, 1, 178); sousmarin(im, 135, 390, .6); return im
@S('pince', 'soviétiques', -1.2, t1='Les Soviétiques', t2='*observent.*', ramp=EMBER)
def n3(t, lt, dur):
    G = fond(10, 90, 10, 135, 280, 170, 100); d = ImageDraw.Draw(G); d.rectangle([0,330,W,H], fill=26)
    d.polygon([(148,330),(246,330),(236,346),(158,346)], fill=12); d.rectangle([184,306,212,330], fill=12); d.line([198,306,198,276], fill=12, width=3)
    im = tone(G, EMBER); m = Image.new('L', (W,H), 255); md = ImageDraw.Draw(m)
    for x in (88,182): md.ellipse([x-80,250,x+80,410], fill=0)
    im.paste((4,3,6), (0,0), m); d = ImageDraw.Draw(im)
    for x in (88,182): d.ellipse([x-80,250,x+80,410], outline=(90,80,90), width=3)
    d.line([135+math.sin(t)*3,318,135+math.sin(t)*3,342], fill=(255,120,90)); return im
@S('casse', t1='La pince', t2='*se referme.*', ramp=COLD)
def k1(t, lt, dur):
    im = abysse(t, (8,30,56)); spotlight(im, 135, 30, 150, (90,120,160), .5, 100, 470); sousmarin(im, 135, 392, .75); pince(im, 135, 340+14*ease(lt), .85, 1-ease(clamp((lt-.5)/1.2)), 100); return im
@S('casse', 'remontée', -.5, t1='Elle remonte.', ramp=COLD, num=lambda t, lt: f'- {int(5000-1400*clamp(lt/1.6)):,} m'.replace(',', ' '))
def k2(t, lt, dur):
    im = abysse(t, (12,40,70)); y = 300-lt*8; sousmarin(im, 135, y+50, .75); pince(im, 135, y, .85, 0, 150); d = ImageDraw.Draw(im)
    for i in range(16):
        x = (i*37) % 260+5; yy = (i*53+lt*80) % 330+150; d.line([x,yy,x,yy+12], fill=(90,140,180))
    return im
@S('casse', 'griffes', -.8, t1='Les griffes', t2='*cassent.*', ramp=EMBER, punch='CRAC', punchw='casse', py=1420, shake=lambda lt: 0)
def k3(t, lt, dur):
    im = abysse(t, (50,20,30)); br = lt > .8; sousmarin(im, 90 if br else 135, 330, .75)
    if br: sousmarin(im, 172, 340+(lt-.8)*45, .45, ang=-22-(lt-.8)*10, etoile=False)
    pince(im, 135, 270, .85, 0, 150, br); return camera(im, 1.02, 135, 280, 4 if br and lt < 1.8 else 0, t)
@S('casse', 'retombe', -.5, t1='Dans', t2='*le noir.*', ramp=COLD)
def k4(t, lt, dur):
    im = abysse(t, (8,22,44)); sousmarin(im, 140+math.sin(lt)*8, 210+lt*62, .7, ramp=RAMP_DARK, ang=-30-lt*14, etoile=False); return im
@S('reste', t1="Seul l'avant", t2='*arrive.*', ramp=COLD)
def s1(t, lt, dur):
    im = Image.new('RGB', (W,H), (10,14,26)); spotlight(im, 135, 60, 170, (170,130,80), .5, 110, 470); d = ImageDraw.Draw(im)
    d.rectangle([0,392,W,H], fill=(44,40,46))
    for x in (14,256): d.rectangle([x-8,140,x+8,392], fill=(70,60,60))
    y = 356-26*(1-ease(lt/1.6)); shaded(im, lambda d: d.polygon([(60,y-28),(160,y-30),(196,y-18),(212,y),(196,y+20),(160,y+28),(60,y+28),(72,y+10),(56,y-4),(74,y-14)], fill=255), ACIER, bevel=9)
    G = im.convert('L'); base = np.array(G).copy()
    for x in (34,238): figure(G, x, 458, 92, 'ouvrier', face=1 if x < 135 else -1, seed=x, light=230)
    m = Image.fromarray(((np.array(G) != base)*255).astype(np.uint8)); im.paste(tone(G, SEPIA), (0,0), m)
    return im
@S('reste', 'intérieur', -.5, t1='Les corps de', t2='*six marins.*', ramp=COLD)
def s2(t, lt, dur):
    G = fond(6, 34, 6, 135, 300, 180, 60); d = ImageDraw.Draw(G)
    for i in range(6):
        u = ease(clamp((lt-.2-i*.28)/.4)); x = 50+(i % 3)*85; y = 260+(i//3)*110
        if u > 0:
            glow(G, x, y, 34*u, 120); d = ImageDraw.Draw(G); d.rectangle([x-2,y-6,x+2,y+20], fill=int(230*u)); d.polygon([(x,y-24+math.sin(t*9+i)*2),(x-5,y-10),(x,y-6),(x+5,y-10)], fill=255)
    return G
@S('reste', 'adversaires', -.8, t1='Avec les', t2='*honneurs militaires.*', size=70, ramp=DUSK)
def s3(t, lt, dur):
    G = fond(20, 110, 20, 135, 270, 170, 90); d = ImageDraw.Draw(G); d.rectangle([0,330,W,H], fill=40)
    for i in range(30):
        x = (i*47+t*6) % 280-5; y = 338+(i*13) % 40; d.line([x,y,x+12,y], fill=110)
    d.rectangle([0,390,W,H], fill=20); d.line([0,390,270,390], fill=180, width=3)
    for x, sd in ((36,2),(82,5),(190,8),(236,12)): figure(G, x, 456, 130, 'ouvrier', face=1 if x < 135 else -1, arms=[None,(x+(8 if x < 135 else -8), 356)], seed=sd, light=230)
    d = ImageDraw.Draw(G); d.line([135,390,135,230], fill=220, width=3); d.polygon([(137,232),(182,236+math.sin(t*4)*4),(180,262+math.sin(t*4+1)*4),(137,258)], fill=190); return G
@S('reste', 'filment', -.5, t1='Et ils', t2='*filment.*', ramp=SEPIA)
def s4(t, lt, dur):
    G = fond(8, 60, 8, 60, 300, 200, 80); beam(G, 66, 250, 380, 6, 60, 60); d = ImageDraw.Draw(G)
    d.rectangle([92,276,190,346], fill=60, outline=230, width=3); d.polygon([(92,292),(56,276),(56,346),(92,330)], fill=120, outline=230)
    for cx in (118,166):
        engrenage(G, cx, 250, 24, t*3, 190, creux=5)
    d = ImageDraw.Draw(G); d.line([140,346,104,450], fill=200, width=5); d.line([140,346,178,450], fill=200, width=5); d.line([140,346,140,454], fill=160, width=4)
    if int(t*3) % 2: d.ellipse([174,286,184,296], fill=255)
    return G
@S('fuite', t1='1975 :', t2='*tout sort.*', ramp=PAPER)
def f1(t, lt, dur):
    G = fond(20, 60, 20, 135, 300, 190, 80); d = ImageDraw.Draw(G)
    for i in range(3):
        u = ease(clamp((lt-i*.45)/.4))
        if u <= 0: continue
        x, y = 40+i*22, 180+i*66; d.rectangle([x,y,x+150*u,y+92], fill=228, outline=20, width=3)
        if u > .9: d.text((x+75,y+20), ('LOS ANGELES TIMES','JACK ANDERSON','NEW YORK TIMES')[i], font=font(12), fill=10, anchor='mm'); d.text((x+75,y+48), 'LE SOUS-MARIN', font=font(15), fill=10, anchor='mm'); d.line([x+14,y+70,x+136,y+70], fill=110, width=2)
    return G
@S('fuite', 'CIA', -.6, t1='La CIA', t2='*répond :*', ramp=EMBER)
def f2(t, lt, dur):
    G = fond(8, 70, 8, 135, 260, 150, 120, sol=16, soly=430)
    figure(G, 135, 446, 210, 'monsieur', face=1, seed=23, light=240); d = ImageDraw.Draw(G); d.rectangle([88,336,182,452], fill=60, outline=230, width=3); d.text((135,372), 'CIA', font=font(20), fill=240, anchor='mm')
    for x in (114,135,156): d.line([x,336,x+(x-135)*.3,318], fill=200, width=2); d.ellipse([x+(x-135)*.3-6,308,x+(x-135)*.3+6,320], fill=30, outline=230)
    return G
@S('fuite', 'ni', -.6, t1='« Ni confirmer', t2='*ni démentir. »*', ramp=PAPER, z=0)
def f3(t, lt, dur):
    G = fond(16, 50, 14, 135, 300, 170, 80); d = ImageDraw.Draw(G); d.rectangle([34,196,236,420], fill=226, outline=20, width=3); r = random.Random(5)
    for j in range(13):
        y = 214+j*15; x = 48
        while x < 220:
            w = r.randrange(12,44); d.rectangle([x,y,min(x+w,222),y+7], fill=20 if lt > .3+j*.14 else 120); x += w+6
    return G
@S('fin', t1="Aujourd'hui encore,", t2='*des secrets.*', ramp=COLD, ban='ARCHIVES EN PARTIE CAVIARDÉES', banw='secrète', bs=44, col=(150,40,30))
def z1(t, lt, dur):
    G = fond(6, 44, 6, 135, 300, 180, 80, sol=14, soly=430); d = ImageDraw.Draw(G)
    for k in range(3):
        x = 30+k*76; d.rectangle([x,200,x+64,430], fill=70, outline=180, width=2)
        for j in range(4): d.rectangle([x+6,210+j*54,x+58,256+j*54], fill=100, outline=30); d.rectangle([x+22,226+j*54,x+42,232+j*54], fill=220)
    return G
@S('fin', 'Nous', -.4, t1='Des histoires', t2='*pas finies.*', ramp=COLD)
def z2(t, lt, dur):
    im = abysse(t, (14,44,76)); spotlight(im, 135, 10, 120, (80,120,170), .5, 120, 460); cailloux(im, 420, 16)
    sousmarin(im, 135, 390, .6, ang=-18, etoile=False); return im
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="ILS N'ONT RIEN TROUVÉ ?", banw='trouvé', banoff=-1.2, z=.14, bs=56)
def z3(t, lt, dur):
    im = surface(t, (20,10,36), (200,90,70), 310); navire(im, 190, 330, .4, t); d = ImageDraw.Draw(im); d.polygon([(0,420),(120,412),(140,480),(0,480)], fill=(16,10,18))
    G = im.convert('L'); base = np.array(G).copy(); figure(G, 72, 428, 150, 'ouvrier', face=1, seed=13, light=235)
    m = Image.fromarray(((np.array(G) != base)*255).astype(np.uint8)); im.paste(tone(G, DUSK), (0,0), m); return im

def _mini():
    im = abysse(.3, (24,90,130)); navire(im, 135, 236, .6, .3, True); pince(im, 135, 310, .75, .6, 232); sousmarin(im, 135, 372, .8); return im
cover_std(_mini, 'VOLER UN', 'SOUS-MARIN', 'LA CIA, 1974')
go([('h3', .2, 'Latch, heavy', .7), ('p2', .2, 'Rumble, medium', .5), ('c1', .3, 'Scan, clear', .45), ('c3', 1.2, 'Shutter, heavy', .8), ('v5', .1, 'Paper slide', .8),
    ('n2', .2, 'Ratchet, heavy', .5), ('k3', .8, 'Cinematic metal hit, massive', .55), ('k4', .1, 'Faller, 4 s, soft', .4), ('f3', .3, 'Whiteboard marker drawing', .6)])
