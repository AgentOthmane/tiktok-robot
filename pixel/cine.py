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

# ---------- personnages détaillés et animés ----------
CLOCK = [0.0]          # instant courant, posé par le plan : respiration et petits gestes
KINDS = ('monsieur', 'femme', 'ouvrier', 'bourgeois', 'vieux', 'enfant', 'dame', 'pasteur', 'docteur')

def _seg(d, pts, widths, lum):
    for (a, b), r in zip(zip(pts, pts[1:]), widths):
        d.line([a, b], fill=lum, width=max(1, int(round(r))))
        if r >= 3:
            for x, y in (a, b): d.ellipse([x-r/2, y-r/2, x+r/2, y+r/2], fill=lum)
def _pt(o, an, ln): return (o[0]+math.sin(an)*ln, o[1]+math.cos(an)*ln)      # an = 0 : vers le bas

def figure(G, x, y, h, kind='monsieur', phase=None, face=1, arms=None, bag=False, light=170, seed=0, off=(-2, -1)):
    """Personnage habillé (y = sol). phase : marche avec genoux et coudes ; sinon respiration et petits gestes."""
    r = random.Random(seed*31+KINDS.index(kind)); t = CLOCK[0]+seed*1.7
    child = kind == 'enfant'; woman = kind in ('femme', 'dame'); old = kind == 'vieux'
    if child: h *= .68
    u = h/(6.0 if child else 7.5); wide = r.uniform(.85, 1.22)
    coat = r.choice((26, 38, 52, 66)); trouser = r.choice((14, 22, 30))
    skin = 112; breath = math.sin(t*2.2)*u*.07
    L = Image.new('L', (W, H), 0); M = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(L)
    walk = phase is not None
    bob = abs(math.sin(phase))*u*.16 if walk else 0
    hipy = y-3.45*u+bob*.6; hip = (x, hipy)
    lean = face*(u*.75 if old else u*.22 if walk else math.sin(t*.9)*u*.06)
    neck = (x+lean, hipy-(2.45 if not old else 2.15)*u-breath)
    # jambes
    for i in (0, 1):
        if walk:
            p = phase+i*math.pi; th = math.sin(p)*.46*face; bend = max(0.0, math.cos(p))*.95
            knee = _pt(hip, th, u*1.75); foot = _pt(knee, th-bend*face, u*1.75)
            foot = (foot[0], min(foot[1], y))
        else:
            sx = (-.42 if i == 0 else .42)*u*wide
            knee = (x+sx*.8+face*u*.05, y-1.75*u); foot = (x+sx, y)
        if not woman:
            _seg(d, [(hip[0]+(-.22 if i == 0 else .22)*u, hip[1]), knee, foot], [u*.66, u*.46], trouser if i == 0 else trouser+14)
            _seg(d, [foot, (foot[0]+face*u*.6, foot[1])], [u*.36], 8)
        else:
            d.ellipse([foot[0]-u*.3, y-u*.34, foot[0]+u*.45, y], fill=8)
    sw = math.sin(phase*2)*u*.16 if walk else math.sin(t*1.4)*u*.05
    # sac ou panier porté dans le dos du corps
    # buste, jupe ou manteau
    bw = u*(.82 if not child else .7)*wide
    sh_l = (neck[0]-bw, neck[1]+u*.3); sh_r = (neck[0]+bw, neck[1]+u*.3)
    if woman:
        d.polygon([(hip[0]-u*.5, hip[1]-u*.5), (hip[0]+u*.5, hip[1]-u*.5), (x+u*1.35*wide+sw, y-u*.22), (x+u*.4+sw, y-u*.08), (x-u*1.35*wide+sw, y-u*.22)], fill=coat+8)
        for k in (-.6, .1, .7): d.line([(hip[0]+k*u*.3, hip[1]), (x+k*u*1.2+sw, y-u*.25)], fill=max(6, coat-14))
        d.polygon([sh_l, sh_r, (hip[0]+u*.46, hip[1]-u*.4), (hip[0]-u*.46, hip[1]-u*.4)], fill=coat)
        if kind == 'femme':
            d.polygon([(hip[0]-u*.42, hip[1]-u*.45), (hip[0]+u*.42, hip[1]-u*.45), (x+u*.7+sw, y-u*1.0), (x-u*.55+sw, y-u*1.0)], fill=128)
        d.polygon([(sh_l[0]-u*.08, sh_l[1]), (sh_r[0]+u*.08, sh_r[1]), (neck[0]+lean*0, neck[1]+u*1.5)], fill=76 if kind == 'femme' else 96)
    else:
        long = kind in ('monsieur', 'pasteur', 'docteur', 'vieux')
        hem = hip[1]+(u*1.35 if long else u*.25)
        d.polygon([sh_l, sh_r, (hip[0]+u*.62*wide, hip[1]), (hip[0]+u*(.86 if long else .6)*wide+sw, hem), (hip[0]+u*.1, hem-u*(.5 if long else 0)),
                   (hip[0]-u*(.86 if long else .6)*wide+sw, hem), (hip[0]-u*.62*wide, hip[1])], fill=coat)
        d.polygon([(neck[0]-u*.3, neck[1]+u*.12), (neck[0]+u*.3, neck[1]+u*.12), (neck[0]+face*u*.06, neck[1]+u*1.15)], fill=186 if kind != 'ouvrier' else 130)
        if kind == 'ouvrier':
            for sd in (-1, 1): d.line([(neck[0]+sd*u*.45, neck[1]+u*.2), (hip[0]+sd*u*.3, hip[1])], fill=12, width=max(1, int(u*.2)))
        else:
            for k in (1.5, 2.0): d.point((neck[0]+face*u*.1, neck[1]+u*k), fill=190)
        d.line([(hip[0]-u*.62*wide, hip[1]-u*.1), (hip[0]+u*.62*wide, hip[1]-u*.1)], fill=10, width=max(1, int(u*.14)))
    # bras
    hands = []
    for i, sd in enumerate((-1, 1)):
        a = (neck[0]+sd*bw*.92, neck[1]+u*.42)
        if arms and arms[i]:
            hd = arms[i]; el = ((a[0]+hd[0])/2+sd*u*.28, (a[1]+hd[1])/2+u*.4)
        elif walk:
            p = phase+i*math.pi; sh = -math.sin(p)*.55*face
            el = _pt(a, sh+sd*.08, u*1.3); hd = _pt(el, sh+face*(.35+max(0, -math.cos(p))*.5), u*1.2)
        else:
            g = max(0.0, math.sin(t*.8+i*2.4))**6                     # geste de temps en temps
            el = _pt(a, sd*(.14+.25*g), u*1.3); hd = _pt(el, sd*.08+face*2.0*g, u*1.2)
        _seg(d, [a, el, hd], [u*.46, u*.36], coat+12 if i == 1 else max(8, coat-10))
        d.ellipse([hd[0]-u*.19, hd[1]-u*.19, hd[0]+u*.19, hd[1]+u*.19], fill=skin); hands.append(hd)
    if old:
        hx, hy = hands[1 if face > 0 else 0]; d.line([(hx, hy), (hx+face*u*.5, y)], fill=150, width=max(1, int(u*.18)))
    if bag:
        hx, hy = hands[1]; d.arc([hx-u*.4, hy-u*.4, hx+u*.4, hy+u*.4], 180, 360, fill=90); d.rounded_rectangle([hx-u*.6, hy+u*.1, hx+u*.7, min(y, hy+u*1.1)], 2, fill=82)
    # tête de trois quarts
    hr = u*(.56 if child else .47)
    cx = neck[0]+face*u*(.14 if old else .05)+math.sin(t*.7)*u*.05; cy = neck[1]-hr*1.08
    d.line([(neck[0], neck[1]+u*.2), (cx, cy)], fill=skin-30, width=max(1, int(u*.34)))
    d.ellipse([cx-hr, cy-hr*1.15, cx+hr, cy+hr*1.15], fill=skin)
    d.polygon([(cx+face*hr*.9, cy-hr*.2), (cx+face*hr*1.32, cy+hr*.25), (cx+face*hr*.85, cy+hr*.35)], fill=skin)
    hair = r.choice((16, 30, 44)) if not old else 175
    d.pieslice([cx-hr*1.12, cy-hr*1.3, cx+hr*1.12, cy+hr*.7], 150 if face > 0 else 230, 310 if face > 0 else 390, fill=hair)
    if hr >= 4:
        if math.sin(t*.9+seed) < .97: d.rectangle([cx+face*hr*.45, cy-hr*.15, cx+face*hr*.45+1, cy-hr*.15+1], fill=10)
        if kind == 'docteur': d.ellipse([cx+face*hr*.45-3, cy-hr*.15-3, cx+face*hr*.45+3, cy-hr*.15+3], outline=230)
    if kind in ('monsieur', 'vieux'):
        d.rectangle([cx-hr*1.55, cy-hr*.95, cx+hr*1.55, cy-hr*.65], fill=10)
        d.rectangle([cx-hr*.95, cy-hr*(2.7 if kind == 'monsieur' else 1.9), cx+hr*.95, cy-hr*.9], fill=12); d.line([cx-hr*.95, cy-hr*1.15, cx+hr*.95, cy-hr*1.15], fill=96, width=max(1, int(hr*.25)))
    elif kind == 'bourgeois':
        d.pieslice([cx-hr*1.15, cy-hr*2.0, cx+hr*1.15, cy-hr*.1], 180, 360, fill=14); d.rectangle([cx-hr*1.45, cy-hr*1.1, cx+hr*1.45, cy-hr*.88], fill=14)
    elif kind == 'pasteur':
        d.pieslice([cx-hr, cy-hr*1.8, cx+hr, cy-hr*.3], 180, 360, fill=10); d.rectangle([cx-hr*1.9, cy-hr*1.12, cx+hr*1.9, cy-hr*.9], fill=10)
        d.rectangle([neck[0]-u*.14, neck[1]+u*.05, neck[0]+u*.14, neck[1]+u*.55], fill=235)
    elif kind in ('ouvrier', 'enfant'):
        d.pieslice([cx-hr*1.2, cy-hr*1.75, cx+hr*1.2, cy-hr*.15], 180, 360, fill=40); d.line([(cx, cy-hr*.95), (cx+face*hr*1.75, cy-hr*.85)], fill=40, width=max(1, int(hr*.32)))
    elif woman:
        d.ellipse([cx-face*hr*1.55-hr*.7, cy-hr*.5, cx-face*hr*1.55+hr*.7+face*hr*.5, cy+hr*.7], fill=hair)
        d.pieslice([cx-hr*1.45, cy-hr*1.65, cx+hr*1.45, cy+hr*.9], 165 if face > 0 else 200, 340 if face > 0 else 375, fill=150 if kind == 'femme' else 46)
        if kind == 'dame': d.line([(cx-face*hr*.4, cy-hr*1.5), (cx-face*hr*1.7, cy-hr*2.2)], fill=180, width=max(1, int(hr*.3)))
    a = np.array(L); m = a > 0
    s = np.roll(np.roll(m, -off[0], 1), -off[1], 0)
    out = np.array(G)
    near = np.zeros_like(m); 
    for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)): near |= np.roll(m, k, ax)
    out[near & ~m] = 4
    out[m] = a[m]
    if h > 30: out[m & ~s] = light
    G.paste(Image.fromarray(out))

def birds(img, t, y=170, n=7, val=20, seed=2):
    d = ImageDraw.Draw(img); r = random.Random(seed)
    for i in range(n):
        x = (r.random()*W+t*r.uniform(14, 30)) % (W+40)-20; yy = y+r.uniform(-30, 30)+math.sin(t*2+i)*4; f = math.sin(t*9+i*2)*3; s = r.choice((3, 4, 5))
        d.line([x-s, yy-f, x, yy, x+s, yy-f], fill=val)
def dog(img, x, y, t, val=6, face=1):
    d = ImageDraw.Draw(img); p = t*11
    d.ellipse([x-12, y-17, x+9, y-8], fill=val); d.line([x+face*8, y-14, x+face*13, y-21], fill=val, width=5); d.ellipse([x+face*13-4, y-25, x+face*13+5, y-18], fill=val)
    for k, ox in enumerate((-9, -6, 4, 7)):
        s = math.sin(p+k*1.9); d.line([x+ox, y-10, x+ox+s*3, y-5, x+ox+s*5, y-max(0, s)*3], fill=val, width=2)
    d.line([x-face*11, y-14, x-face*18, y-20+math.sin(t*8)*3], fill=val, width=2)
