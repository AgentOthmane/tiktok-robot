"""Le détroit de Malacca."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixel'))
from scene import *

CH = {'China': (232,176,70)}
VOIS = {'China': (232,176,70), 'Malaysia': (90,150,110), 'Indonesia': (150,90,140), 'Singapore': (255,90,70)}
ROUTE = [(56,25),(62,20),(73,7),(80,5.5),(94,6),(100,3.2),(104,1.2),(108,6),(114,16),(114,22)]
def chemin(cam, pts, n=12):
    out = []
    for a, b in zip(pts, pts[1:]):
        for i in range(n): out.append(cam(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n))
    out.append(cam(*pts[-1])); return out
def route(d, cam, pts, u, t, col=(255,240,200), w=3):
    p = chemin(cam, pts); p = p[:max(2, int(len(p)*ease(clamp(u))))]
    dashed(d, p, col, 1, 5, 3, w, t*14); x, y = p[-1]; d.ellipse([x-4,y-4,x+4,y+4], fill=(255,255,255))
def petrolier(G, x, y, s, t, val=20, edge=220):
    P = lambda dx, dy: (x+dx*s, y+dy*s)
    rim(G, lambda d: [d.polygon([P(-50,0), P(52,0), P(42,18), P(-40,18)], fill=255), d.rectangle([*P(-44,-16), *P(-24,0)], fill=255),
                      d.rectangle([*P(-38,-28), *P(-30,-16)], fill=255), d.line([P(-20,-4), P(40,-4)], fill=255, width=max(2,int(4*s)))], val, edge)
    smoke(G, t, *P(-34,-28), int(26*s)) if s > .8 else None
def large(G, t, y0=300):
    mer(G, t, y0, 30, 140)
def baril(G, x, y, s, lum=170):
    solid(G, lambda d: d.rectangle([x-14*s, y-36*s, x+14*s, y], fill=255), 40, lum, 4)
    d = ImageDraw.Draw(G)
    for k in (.25,.75): d.line([x-14*s, y-36*s*k, x+14*s, y-36*s*k], fill=230, width=2)
def nuit(t, a=110, sol=12, soly=400): return fond(6, 46, 8, 135, 270, 160, a, sol=sol, soly=soly)

@S('hook', t1='Regarde', t2='*la Chine.*', ramp=EMBER, z=.1)
def h1(t, lt, dur):
    k = clamp(lt/dur); cam = Cam(104, 35, 4.6+.8*k, cy=290); return carte(cam, CH)
@S('hook', 'économie', -.2, t1='Des usines,', t2='*des missiles.*', ramp=EMBER, ban='2E ÉCONOMIE DU MONDE', banw='deuxième')
def h2(t, lt, dur):
    G = nuit(t, 140, soly=420); usine(G, t, 420, 2, 16); usine(G, t, 440, 5, 8)
    return G
@S('hook', 'Maintenant', -.3, t1='Ce minuscule', t2="*couloir d'eau.*", ramp=COLD)
def h3(t, lt, dur):
    cam = camlerp((95, 20, 3.0), (101.5, 2.8, 22), ease(clamp(lt/2.6)), cy=295)
    im = carte(cam, VOIS); d = ImageDraw.Draw(im); x, y = cam(101.6, 2.4); u = t % 1
    d.ellipse([x-10-24*u, y-10-24*u, x+10+24*u, y+10+24*u], outline=(255,110,80), width=2); return im
@S('hook', 'ferme', -.7, t1="S'il se ferme,", t2='*le géant étouffe.*', ramp=EMBER, punch='BLOQUÉ', punchw='ferme', py=1450, shake=lambda lt: 2 if .6 < lt < 1.0 else 0)
def h4(t, lt, dur):
    G = nuit(t, 130, 10, 420); large(G, t, 340); petrolier(G, 80, 340, .9, t)
    u = ease(clamp(since(t,'hook','ferme')/.5)); d = ImageDraw.Draw(G)
    d.rectangle([160, 150+200*u-200, 176, 150+200*u+30], fill=200, outline=10)
    for i in range(int(12*u)): d.line([160, 170+i*18, 176, 160+i*18], fill=40, width=4)
    return G
@S('lieu', t1='Le détroit', t2='*de Malacca.*', ramp=COLD, ban='MALAISIE • SUMATRA', banw='Sumatra', col=(40,90,150))
def l1(t, lt, dur):
    k = clamp(lt/dur); cam = Cam(101, 3, 17+5*k, cy=300); return carte(cam, VOIS)
@S('lieu', 'point', -.5, t1='*Près de Singapour.*', ramp=COLD, num='< 3 km', numw='trois', numcol=(255,150,120))
def l2(t, lt, dur):
    cam = camlerp((102, 2.4, 25), (103.7, 1.25, 120), ease(clamp(lt/2.4)), cy=310)
    im = carte(cam, VOIS); d = ImageDraw.Draw(im); x, y = cam(103.75, 1.2); u = t % 1
    d.ellipse([x-5-20*u, y-5-20*u, x+5+20*u, y+5+20*u], outline=(255,255,255)); d.ellipse([x-4,y-4,x+4,y+4], fill=(255,110,80)); return im
@S('navires', t1="L'une des routes", t2='*les plus chargées.*', size=72, ramp=DUSK)
def n1(t, lt, dur):
    G = fond(12, 90, 30, 190, 280, 130, 120); large(G, t, 300)
    for i, (x, y, s) in enumerate(((40,306,.45),(190,318,.6),(90,352,.85),(230,380,.9),(60,420,1.1))):
        petrolier(G, (x+t*(8+i*3)) % 330-30, y+math.sin(t*2+i)*2, s, t+i)
    return G
@S('navires', 'dizaines', -.5, t1='Chaque année,', t2='*des dizaines de milliers.*', size=64, ramp=COLD,
   num=lambda t, lt: f"{int(60000*ease(lt/2.4)):,}".replace(',', ' ')+' +' , numcol=(190,230,255))
def n2(t, lt, dur):
    G = Image.new('L', (W, H), 14); d = ImageDraw.Draw(G)
    for y in range(230, 470, 4):
        for x in range(0, W, 9): d.point((x+int(math.sin(y*.3+t)*4), y), fill=50)
    n = int(clamp(lt/2.6)*28)
    for i in range(n):
        r = i % 4; x = (i*71+t*(14 if r % 2 else -14)) % 310-20
        petrolier(G, x, 270+r*52, .5, t, 60, 230)
    return G
@S('petrole', t1='Voilà', t2='*le piège.*', ramp=EMBER, punch='PÉTROLE', punchw='pétrole', py=1450)
def p1(t, lt, dur):
    G = nuit(t, 140, soly=420)
    for i, (x, s) in enumerate(((66,1.5),(135,2.0),(204,1.5))): 
        if lt > .2+i*.35: baril(G, x, 420, s)
    return G
@S('petrole', 'vient', -.6, t1='Moyen-Orient', t2='*et Afrique.*', ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def p2(t, lt, dur):
    cam = Cam(72, 14, 2.5, cy=300); im = carte(cam, {'Saudi Arabia': (190,110,60), 'Iraq': (190,110,60), 'Iran': (190,110,60), 'Angola': (190,110,60), **CH}); d = ImageDraw.Draw(im)
    route(d, cam, [(48,26),(62,20),(73,7),(94,6),(104,1.2),(114,18)], lt/2.4, t)
    route(d, cam, [(13,-10),(42,-12),(73,3),(94,5)], lt/2.4-.2, t, (255,180,120))
    return im
@S('petrole', 'arriver', -.5, t1='La route courte :', t2='*Malacca.*', ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def p3(t, lt, dur):
    cam = camlerp((86, 12, 3.0), (103, 6, 7), ease(clamp(lt/dur)), cy=300); im = carte(cam, VOIS); d = ImageDraw.Draw(im)
    route(d, cam, ROUTE, .2+lt/dur, t); return im
@S('hu', t1='*Hu Jintao.*', num='2003', numw='2003', ramp=SEPIA)
def u1(t, lt, dur):
    G = nuit(t, 110, 16, 420); d = ImageDraw.Draw(G)
    d.rectangle([20,240,250,420], fill=30); 
    for x in range(30, 250, 22): d.line([x,244,x,416], fill=44, width=6)
    figure(G, 135, 430, 130, 'docteur', face=1, seed=14, arms=[None,(168,340)]); d = ImageDraw.Draw(G); d.polygon([(100,372),(170,372),(160,470),(110,470)], fill=60, outline=200)
    for x in (30, 76, 196, 244): rim(G, lambda d, x=x: [d.ellipse([x-10,424,x+10,446], fill=255), d.polygon([(x-20,480),(x-13,448),(x+13,448),(x+20,480)], fill=255)], 6, 120)
    return G
@S('hu', 'environ', -.3, t1='Du pétrole importé', t2='*passe par là.*', size=72, ramp=SEPIA, num=lambda t, lt: f'≈ {int(80*ease(lt/1.6))} %', note="CHIFFRE CITÉ EN 2003")
def u2(t, lt, dur):
    G = nuit(t, 110)
    for i in range(5):
        x = 43+i*46; on = i < 4 and lt > .2+i*.35; baril(G, x, 380, 1.4, 230 if on else 60)
    return G
@S('hu', 'presse', -.7, t1='Le dilemme', t2='*de Malacca.*', ramp=PAPER, z=.14)
def u3(t, lt, dur):
    G = fond(30, 70, 24, 135, 280, 170, 80); d = ImageDraw.Draw(G)
    d.rectangle([36,190,234,420], fill=215, outline=20, width=3); d.text((135,214), 'LE JOURNAL', font=font(20), fill=20, anchor='mm'); d.line([46,230,224,230], fill=20, width=3)
    d.rectangle([48,242,222,322], fill=120); large(G, t, 296) if False else None
    d = ImageDraw.Draw(G); petrolier(G, 135, 292, .9, t)
    d = ImageDraw.Draw(G)
    for y in range(336, 410, 10):
        d.line([48,y,128,y], fill=80, width=3); d.line([142,y,222,y], fill=80, width=3)
    return G
@S('puissance', t1='Quelle grande', t2='*puissance ?*', ramp=COLD, punch='?', punchw='puissance', py=1450)
def g1(t, lt, dur):
    G = nuit(t, 90); large(G, t, 380); rim(G, lambda d: d.polygon([(30,380),(90,350),(130,300),(150,300),(156,344),(250,372),(232,400),(50,400)], fill=255), 6, 120); return G
@S('puissance', 'États', -.5, t1='La marine', t2='*des États-Unis.*', ramp=COLD)
def g2(t, lt, dur):
    G = fond(8, 70, 16, 80, 250, 120, 110); large(G, t, 330)
    for i, (x, y, s) in enumerate(((150,344,1.3),(56,330,.7),(226,400,.9))):
        xx = x-30+30*ease(lt/dur); rim(G, lambda d: [d.polygon([(xx-60*s,y),(xx+64*s,y),(xx+44*s,y+20*s),(xx-46*s,y+20*s)], fill=255),
            d.rectangle([xx-16*s,y-22*s,xx+18*s,y], fill=255), d.line([xx,y-22*s,xx,y-52*s], fill=255, width=3), d.line([xx+30*s,y-6*s,xx+52*s,y-14*s], fill=255, width=4)], 14, 225)
    d = ImageDraw.Draw(G); a = t*2; d.line([150,296,150+26*math.cos(a),296+8*math.sin(a)], fill=255, width=2); return G
@S('puissance', 'bloquer', -.8, t1='Bloquer les navires,', t2='*sans toucher la Chine.*', size=64, ramp=EMBER, note='SCÉNARIO, PAS UN FAIT')
def g3(t, lt, dur):
    cam = Cam(100, 14, 4.4+.5*clamp(lt/dur), cy=300); im = carte(cam, CH); d = ImageDraw.Draw(im); x, y = cam(100.5, 3.5)
    route(d, cam, [(90,6),(99,4.4)], lt/1.2, t)
    u = ease(clamp(lt/.8)); d.line([x-22*u,y-22*u,x+22*u,y+22*u], fill=(255,70,50), width=7); d.line([x+22*u,y-22*u,x-22*u,y+22*u], fill=(255,70,50), width=7)
    return im
def tuyau(G, pts, t, u):
    d = ImageDraw.Draw(G)
    d.line(pts, fill=150, width=9, joint='curve')
@S('tuyaux', t1='Des sorties', t2='*de secours.*', ramp=TEAL)
def y1(t, lt, dur):
    G = nuit(t, 110, 14, 420); d = ImageDraw.Draw(G)
    for y in (300, 356):
        d.rectangle([0,y,W,y+26], fill=90, outline=200)
        for x in range(10, W, 50): d.rectangle([x,y-5,x+8,y+31], fill=130)
        for i in range(5): u = (i*60+t*70) % 300; d.ellipse([u-6,y+7,u+6,y+19], fill=250)
    return G
@S('tuyaux', 'Birmanie', -1.0, t1='Par la Birmanie,', t2='*la Russie...*', ramp=TEAL, note='TRACÉS SIMPLIFIÉS')
def y2(t, lt, dur):
    cam = Cam(95, 34, 3.2, cy=300); im = carte(cam, {**CH, 'Myanmar': (90,160,120), 'Russia': (110,90,150), 'Kazakhstan': (150,110,80)}); d = ImageDraw.Draw(im)
    route(d, cam, [(93.6,19.4),(97,23),(102.7,25)], lt/1.0, t, (120,255,180), 4)
    route(d, cam, [(123,54),(125,46.5)], since(t,'tuyaux','Russie')/.8, t, (210,180,255), 4)
    route(d, cam, [(52,46),(70,45),(82.5,45),(87,44)], since(t,'tuyaux','centrale',-.4)/1.0, t, (255,210,150), 4)
    return im
@S('tuyaux', 'ports', -.4, t1='Des ports sur', t2="*l'océan Indien.*", ramp=COLD, note='EXEMPLES')
def y3(t, lt, dur):
    cam = Cam(81, 14, 4.2, cy=300); im = carte(cam, CH); d = ImageDraw.Draw(im)
    for i, (lo, la, nom) in enumerate(((62.3,25.1,'Gwadar'),(81.1,6.1,'Hambantota'),(93.6,19.4,'Kyaukpyu'))):
        if lt > .2+i*.5:
            x, y = cam(lo, la); u = (t+i*.3) % 1; d.ellipse([x-5-14*u,y-5-14*u,x+5+14*u,y+5+14*u], outline=(255,200,120)); d.rectangle([x-4,y-4,x+4,y+4], fill=(255,220,150)); d.text((x, y+14), nom, font=font(11), fill=(255,255,255), anchor='mm')
    return im
@S('flotte', t1='Une marine', t2='*immense.*', ramp=EMBER, ban='N°1 MONDIAL EN NOMBRE DE NAVIRES', banw='première', bs=48)
def q1(t, lt, dur):
    G = fond(8, 90, 16, 135, 250, 150, 120); large(G, t, 290); n = int(clamp(lt/2.4)*15)
    for i in range(n):
        r = i//5; x = 30+(i % 5)*52+r*10; y = 302+r*46; s = .34+r*.13
        rim(G, lambda d: [d.polygon([(x-60*s,y),(x+64*s,y),(x+44*s,y+20*s),(x-46*s,y+20*s)], fill=255), d.rectangle([x-16*s,y-22*s,x+18*s,y], fill=255), d.line([x,y-22*s,x,y-52*s], fill=255, width=2)], 14, 225)
    return G
@S('flotte', 'stocke', -.6, t1='Et elle stocke', t2='*du pétrole.*', ramp=SEPIA)
def q2(t, lt, dur):
    G = nuit(t, 100, 20, 420)
    for i, x in enumerate((55, 135, 215)):
        solid(G, lambda d: d.rectangle([x-34,300,x+34,420], fill=255), 30, 160, 8); d = ImageDraw.Draw(G)
        d.ellipse([x-34,292,x+34,308], fill=90, outline=220); h = 100*ease(clamp(lt/2.2-i*.12)); d.rectangle([x+16,414-h,x+24,414], fill=250)
    return G
@S('limite', t1='Un tuyau', t2='*ne suffit pas.*', ramp=COLD, note='SCHÉMA SIMPLIFIÉ')
def m1(t, lt, dur):
    G = nuit(t, 100, 14, 460); d = ImageDraw.Draw(G)
    d.rectangle([20,246,250,266], fill=90, outline=200)
    for i in range(3): u = 20+(i*80+t*50) % 225; d.ellipse([u,250,u+10,262], fill=250)
    large(G, t, 340)
    for i in range(int(clamp(lt/2)*9)): petrolier(G, 45+(i % 3)*90+math.sin(t+i)*4, 352+(i//3)*40, .6, t)
    return G
@S('limite', 'autres', -.5, t1='Plus long,', t2='*plus cher.*', ramp=DUSK, note='SCHÉMA SIMPLIFIÉ')
def m2(t, lt, dur):
    cam = Cam(106, 2, 4.4, cy=300); im = carte(cam, VOIS); d = ImageDraw.Draw(im)
    route(d, cam, [(92,6),(100,3.2),(104,1.2),(112,12)], 1, t)
    route(d, cam, [(92,4),(103,-9),(115.7,-8.6),(118,-2),(120,4),(120,14),(115,18)], lt/2.2, t, (255,120,90), 4)
    return im
@S('fin', t1="Un géant qui dépend", t2="*d'un couloir.*", size=68, ramp=EMBER, z=.1)
def f1(t, lt, dur):
    cam = camlerp((104, 30, 4.4), (103, 6, 9), ease(clamp(lt/dur)), cy=300); im = carte(cam, VOIS); d = ImageDraw.Draw(im)
    route(d, cam, ROUTE, 1, t); return im
@S('fin', 'Nous', -.6, t1='Des routes', t2='*invisibles.*')
def f2(t, lt, dur):
    im = globe_plan(t, R=100, lon=60, lat=12, v=12); d = ImageDraw.Draw(im)
    for i, r in enumerate((112, 126)): d.arc([135-r,285-r*.45,135+r,285+r*.45], t*60+i*180, t*60+i*180+200, fill=(255,220,150), width=2)
    return im
@S('fin', 'toi', -.8, t1='Et toi…', ramp=DUSK, ban="PAR OÙ PASSE TA VIE ?", banw='passe', banoff=-1.2, z=.14)
def f3(t, lt, dur):
    G = fond(14, 100, 12, 135, 270, 150, 120); large(G, t, 320); petrolier(G, 70+lt*14, 326, .7, t)
    d = ImageDraw.Draw(G); d.polygon([(0,480),(0,420),(150,408),(200,480)], fill=10); figure(G, 66, 418, 100, 'ouvrier', face=1, seed=2, light=235); return G

cover_std(lambda: (lambda G: (mer(G, .4, 330, 30, 140), petrolier(G, 135, 345, 1.9, .4), G)[-1])(fond(10, 90, 14, 135, 280, 160, 130)), 'LE PIÈGE', 'DE LA CHINE', 'DÉTROIT DE MALACCA', EMBER)
go([('h1', .1, 'Cinematic drum hit, big', .5), ('h4', .6, 'Cinematic metal hit, massive', .5), ('l2', .2, 'Zoom in', .5), ('n1', .2, 'Rumble, long', .35),
    ('u1', .1, 'Shutter, heavy', .6), ('g2', .2, 'Sub drop, medium', .5), ('g3', .2, 'Impact, heavy, on a hard surface', .5), ('y1', .1, 'Drips', .5), ('f3', .1, 'Riser, 2 s, soft', .25)])
