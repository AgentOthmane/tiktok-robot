"""Rendu « cinéma » : chaque plan est dessiné en niveaux de lumière puis coloré par une rampe tramée.
Lumières, silhouettes à contre-jour aux proportions réelles, caméra, fumée, pluie, poussière."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H

BAYER = (np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
BY = np.tile(BAYER, (H//4+1, W//4+1))[:H, :W]
YY, XX = np.mgrid[0:H, 0:W]
def _ramp(*c): return np.array(c, float)
EMBER = _ramp((8,3,4),(32,8,8),(78,18,14),(146,38,22),(226,76,44),(255,150,92),(255,226,190))
SEPIA = _ramp((10,6,4),(30,18,12),(62,36,22),(110,66,34),(170,110,54),(224,168,92),(255,232,180))
TOXIC = _ramp((3,8,6),(8,24,18),(18,52,34),(40,92,48),(88,142,56),(166,198,78),(238,246,170))
COLD  = _ramp((3,5,12),(9,18,36),(20,38,68),(40,70,108),(74,116,156),(142,184,212),(230,244,255))
DUSK  = _ramp((9,4,16),(30,12,44),(68,24,70),(130,42,78),(204,78,72),(244,142,86),(255,224,160))
PAPER = _ramp((24,16,12),(70,48,34),(122,92,62),(170,140,100),(208,182,138),(232,212,172),(250,238,208))
TEAL  = _ramp((2,8,10),(6,26,32),(12,52,60),(20,90,96),(46,140,138),(122,200,184),(226,250,232))

new = lambda v=0: Image.new('L', (W, H), v)
def vg(*stops):
    """Dégradé vertical ; stops = (y, lumière)."""
    a = np.interp(np.arange(H), [s[0] for s in stops], [s[1] for s in stops])
    return Image.fromarray(np.repeat(a[:, None], W, 1).astype(np.uint8))
def glow(img, x, y, r, amp=120, sx=1.0, sy=1.0):
    a = np.array(img).astype(float)
    q = np.clip(1-np.hypot((XX-x)/sx, (YY-y)/sy)/r, 0, 1)**1.6
    img.paste(Image.fromarray(np.clip(a+q*amp, 0, 255).astype(np.uint8)))
def beam(img, x, y0, y1, top, bot, amp=70):
    a = np.array(img).astype(float); u = np.clip((YY-y0)/(y1-y0), 0, 1)
    v = np.clip(1-np.abs(XX-x)/(top+(bot-top)*u), 0, 1)**.45*((YY >= y0) & (YY <= y1))*(1-u*.4)
    img.paste(Image.fromarray(np.clip(a+v*amp, 0, 255).astype(np.uint8)))
def tone(img, ramp):
    a = np.asarray(img).astype(float)/255*(len(ramp)-1)
    i = np.clip(np.floor(a+(BY-.5)*.9+.5), 0, len(ramp)-1).astype(int)
    return Image.fromarray(ramp[i].astype(np.uint8))

def rim(img, shape, body=14, edge=190, off=(-2, -1), soft=None):
    """Silhouette à contre-jour : corps sombre, liseré de lumière du côté off."""
    m = new(); shape(ImageDraw.Draw(m)); a = np.array(m) > 127
    s = np.roll(np.roll(a, -off[0], 1), -off[1], 0)
    out = np.array(img); out[a] = body; out[a & ~s] = edge
    img.paste(Image.fromarray(out))
def solid(img, shape, ramp_lo=40, ramp_hi=230, bevel=5, light=(-.6, -.7)):
    """Volume éclairé (relief calculé à partir de la forme)."""
    m = new(); shape(ImageDraw.Draw(m)); a = np.array(m) > 127
    if not a.any(): return
    z = np.array(m.filter(ImageFilter.GaussianBlur(bevel)), float)/255
    gy, gx = np.gradient(z*bevel*2.4)
    n = np.dstack([-gx, -gy, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    l = np.array([light[0], light[1], .5]); l /= np.linalg.norm(l)
    i = np.clip(n @ l, 0, 1)**1.3
    out = np.array(img)
    out[a] = (ramp_lo+i*(ramp_hi-ramp_lo))[a]
    edge = (np.array(m.filter(ImageFilter.MaxFilter(3))) > 127) & ~a; out[edge] = 4
    img.paste(Image.fromarray(out))

def limb(d, pts, w):
    for (a, b), r in zip(zip(pts, pts[1:]), w):
        d.line([a, b], fill=255, width=max(1, int(r)))
        for x, y in (a, b): d.ellipse([x-r/2, y-r/2, x+r/2, y+r/2], fill=255)

def person(d, x, y, h, phase=None, hat='top', dress=False, face=1, arm=None, bag=False):
    """Adulte aux proportions réelles (tête = h/7,5) ; y = sol ; phase != None : marche."""
    u = h/7.5; s = math.sin(phase) if phase is not None else 0
    bob = abs(math.cos(phase))*u*.18 if phase is not None else 0
    hip = (x, y-3.5*u-bob); neck = (x+face*u*.15, y-6.15*u-bob)
    if dress:
        d.polygon([(hip[0]-u*.55, hip[1]-u), (hip[0]+u*.55, hip[1]-u), (x+u*1.55+s*u*.3, y), (x-u*1.55+s*u*.3, y)], fill=255)
    else:
        for k in (s, -s):
            foot = (x+k*u*1.25, y-max(0, k)*u*.25)
            knee = ((hip[0]+foot[0])/2+face*u*.22*max(0, -k+.3), (hip[1]+foot[1])/2)
            limb(d, [hip, knee, foot], [u*.72, u*.5]); d.line([foot, (foot[0]+face*u*.55, foot[1])], fill=255, width=max(1, int(u*.35)))
    d.polygon([(neck[0]-u*.9, neck[1]+u*.15), (neck[0]+u*.9, neck[1]+u*.15), (hip[0]+u*(.75 if not dress else .5), hip[1]+u*.3), (hip[0]-u*(.75 if not dress else .5), hip[1]+u*.3)], fill=255)
    sh = (neck[0], neck[1]+u*.45)
    hands = arm if arm else [(x-u*1.05-s*u*.8, hip[1]+u*.15), (x+u*1.05+s*u*.8, hip[1]+u*.15)]
    for sd, hd in zip((-1, 1), hands):
        a = (sh[0]+sd*u*.75, sh[1]); el = ((a[0]+hd[0])/2+sd*u*.3, (a[1]+hd[1])/2+u*.15)
        limb(d, [a, el, hd], [u*.45, u*.36])
    cy = neck[1]-u*.55
    d.ellipse([neck[0]-u*.45, cy-u*.58, neck[0]+u*.48, cy+u*.56], fill=255)
    d.line([neck, (neck[0], cy)], fill=255, width=max(1, int(u*.4)))
    if hat == 'top':
        d.rectangle([neck[0]-u*.82, cy-u*.55, neck[0]+u*.85, cy-u*.38], fill=255)
        d.rectangle([neck[0]-u*.48, cy-u*1.45, neck[0]+u*.5, cy-u*.5], fill=255)
    elif hat == 'cap':
        d.pieslice([neck[0]-u*.55, cy-u*.85, neck[0]+u*.6, cy+u*.1], 180, 360, fill=255)
        d.line([neck[0], cy-u*.4, neck[0]+face*u*.95, cy-u*.35], fill=255, width=max(1, int(u*.18)))
    elif hat == 'bonnet':
        d.ellipse([neck[0]-u*.68-face*u*.12, cy-u*.8, neck[0]+u*.55-face*u*.12, cy+u*.3], fill=255)
    if bag:
        hx, hy = hands[1]; d.rectangle([hx-u*.55, hy, hx+u*.75, hy+u*1.0], fill=255)

def profile(d, x, y, s, face=1):
    """Tête de profil en gros plan ; (x, y) = centre ; s = demi-hauteur."""
    P = [(-.55,-.75),(-.2,-1.0),(.25,-.98),(.55,-.74),(.62,-.45),(.6,-.3),(.66,-.14),(.9,.12),(.7,.18),(.66,.27),
         (.72,.34),(.62,.40),(.70,.48),(.6,.55),(.62,.72),(.45,.84),(.12,.78),(.02,.95),(.08,1.5),(-.75,1.5),(-.6,.75),(-.82,.3),(-.85,-.3)]
    d.polygon([(x+face*px*s, y+py*s) for px, py in P], fill=255)

def drops(img, t, n=130, v=170, val=120, seed=3, slant=2):
    d = ImageDraw.Draw(img); r = random.Random(seed)
    for i in range(n):
        x = r.randrange(-20, W+20); y = (r.random()*H+t*v*r.uniform(.8, 1.25)) % H
        d.line([x, y, x-slant, y+r.randrange(4, 10)], fill=val)
def motes(img, t, n=60, val=200, seed=9, y0=60, y1=H, v=6):
    d = ImageDraw.Draw(img); r = random.Random(seed)
    for i in range(n):
        x = (r.random()*W+math.sin(t*.7+i)*7) % W; y = y0+((r.random()*(y1-y0)-t*v*r.uniform(.4, 1.6)) % (y1-y0))
        if math.sin(t*3+i*1.7) > -.2: d.point((x, y), fill=val)
def smoke(img, t, y0, y1, amp=110, sp=1.0):
    a = np.array(img).astype(float)
    f = (np.sin(XX*.035+t*.8*sp+np.sin(YY*.028+t*.3)*2)+np.sin(YY*.05+t*1.1*sp+np.sin(XX*.022)*3))*.5
    env = np.clip((YY-y0)/(y1-y0), 0, 1)*(YY <= H)
    img.paste(Image.fromarray(np.clip(a+np.clip(f, 0, 1)*env*amp, 0, 255).astype(np.uint8)))

def camera(img, z=1.0, cx=None, cy=None, shake=0, t=0):
    """Zoom et recadrage (mouvement d'appareil), sans lissage."""
    cx = W/2 if cx is None else cx; cy = H/2 if cy is None else cy
    if shake: cx += math.sin(t*71)*shake; cy += math.cos(t*57)*shake
    z = max(z, 1.0); w, h = W/z, H/z
    x0 = min(max(cx-w/2, 0), W-w); y0 = min(max(cy-h/2, 0), H-h)
    return img.resize((W, H), Image.NEAREST, box=(x0, y0, x0+w, y0+h))

def glitch(img, k, seed=1):
    """Déchirure brève au changement de plan (k de 1 à 0)."""
    a = np.array(img); r = random.Random(seed)
    for i in range(14):
        y = r.randrange(H-12); hh = r.randrange(2, 12); a[y:y+hh] = np.roll(a[y:y+hh], int(r.uniform(-30, 30)*k), 1)
    a = np.clip(a.astype(int)+int(70*k*k), 0, 255).astype(np.uint8)
    img.paste(Image.fromarray(a))
