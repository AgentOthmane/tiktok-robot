import numpy as np, wave, json, subprocess
SR=44100; meta=json.load(open('meta.json')); I=json.load(open('info.json')); dur=meta[-1]['b']; N=int(dur*SR); rng=np.random.default_rng(5)
import os,hashlib
P=os.environ.get('SFX','/home/claude/moon/sfx/node_modules/@fastmotion/sfx/')
H=int(hashlib.sha1(json.load(open('script.json'))['slug'].encode()).hexdigest(),16); KEY=2**(((H>>8)%7-3)/12); J=json.load(open(P+'sounds.json'))['sounds']; byname={s['name']:s for s in J}; C={}
def S(n):
    if n not in C:
        x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',P+byname[n]['file'],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float); C[n]=x/(np.abs(x).max()+1e-9)
    return C[n]
def add(b,t,s,g):
    i=int(t*SR)
    if i<0: s=s[-i:]; i=0
    j=min(N,i+len(s))
    if j>i: b[i:j]+=s[:j-i]*g
def hit(b,t,s,g): add(b,t-np.argmax(np.abs(s))/SR,s,g)
tt=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(lo/(f+1e-6))**6)/(1+(f/hi)**6); return np.fft.irfft(X,len(x))
def nz(d,lo,hi):
    x=band(rng.standard_normal(int(d*SR)),lo,hi); return x/np.abs(x).max()
def fade(x,a=.1,r=.3):
    x=x.copy(); na=min(int(a*SR),len(x)); nr=min(int(r*SR),len(x)); x[:na]*=np.linspace(0,1,na); x[len(x)-nr:]*=np.linspace(1,0,nr); return x
def heli(d):
    t=tt(d); am=np.clip(np.sin(2*np.pi*11*t),0,1)**3; x=nz(d,30,420)*am*1.6+nz(d,400,2500)*am*.25+np.sin(2*np.pi*56*t)*am*.5; return fade(x/np.abs(x).max(),.5,.6)
def rain(d):
    x=nz(d,900,9000)*.5; 
    for k in rng.integers(0,len(x)-200,int(d*90)): x[k:k+200]+=np.exp(-np.arange(200)/30)*rng.uniform(-1,1)
    return fade(x/np.abs(x).max(),.3,.6)
def birds(d):
    x=np.zeros(int(d*SR))
    for i in range(int(d*5)):
        t=tt(rng.uniform(.06,.18)); f=rng.uniform(1800,4200); y=np.sin(2*np.pi*np.cumsum(f+900*np.sin(2*np.pi*rng.uniform(8,30)*t))/SR)*np.sin(np.pi*t/t[-1])
        k=rng.integers(0,len(x)-len(y)); x[k:k+len(y)]+=y*rng.uniform(.2,1)
    t=tt(d); x+=nz(d,4500,6500)*(.5+.5*np.sin(2*np.pi*18*t))*.25; return fade(x/np.abs(x).max(),.2,.6)
def explo():
    t=tt(2.2); x=nz(2.2,20,500)*np.exp(-t*2.6)+nz(2.2,500,4000)*np.exp(-t*14)*.6+np.sin(2*np.pi*np.cumsum(34+50*np.exp(-t*6))/SR)*np.exp(-t*2.2); return x/np.abs(x).max()
def heart():
    x=np.zeros(int(1.9*SR)); t=tt(.22); th=np.sin(2*np.pi*np.cumsum(45+50*np.exp(-t*30))/SR)*np.exp(-t*18)
    for a,g in ((0,1),(.26,.7),(.95,1),(1.21,.7)): k=int(a*SR); x[k:k+len(th)]+=th*g
    return x
def whistle():
    t=tt(1.3); return fade(np.sin(2*np.pi*np.cumsum(1900*np.exp(-t*.75))/SR)*(t/1.3),.05,.04)
def shot():
    t=tt(1.2); x=nz(1.2,100,6000)*(np.exp(-t*30)+.25*np.exp(-t*4)); return x/np.abs(x).max()
def crowd(d):
    t=tt(d); x=nz(d,250,1500)*(.65+.35*np.abs(np.sin(2*np.pi*2.4*t)))+nz(d,500,900)*(.5+.5*np.sin(2*np.pi*.9*t))*.6; return fade(x/np.abs(x).max(),.4,.8)
def fanw(d):
    t=tt(d); x=nz(d,60,900)*(.25+.75*np.clip(np.sin(2*np.pi*np.cumsum(3+6*t/d)/SR),0,1)**2); return fade(x/np.abs(x).max(),.3,.3)
fx=np.zeros(N)
def E(t,k,v):
    h=lambda n,g:hit(fx,t,S(n),g*v); a=lambda s,g:add(fx,t,s,g*v)
    if k=='slam': h('Cinematic slam, big',.42)
    elif k=='boom': h('Boom hit, strong',.6); h('Cinematic drum hit, massive',.4)
    elif k=='heli': a(heli(2.6),.4)
    elif k=='tick': a(S('Clock ticking')[:int(1.6*SR)],.45)
    elif k=='heart': a(heart(),.6)
    elif k=='riser': r=S('Riser, 2 s, strong'); add(fx,t+.7-len(r)/SR,r,.28*v)
    elif k=='flip': h('Page turn',.55)
    elif k=='tv': a(S('TV static')[:int(.5*SR)],.25); a(S('Radio tuning')[:int(.9*SR)],.18)
    elif k=='rattle':
        for i in range(16): add(fx,t+i*.055+rng.uniform(0,.03),S('Plastic touch'),.3*v*rng.uniform(.4,1))
    elif k=='jet': a(fade(nz(2.4,150,2500)*np.sin(np.pi*tt(2.4)/2.4)**2,.1,.1),.32)
    elif k=='ping': h('Ding, high',.2)
    elif k=='slice': h('Swipe, fast and firm',.5); h('Impact, deep, on a hard surface',.4)
    elif k=='scratch': h('Pencil tick',.6)
    elif k=='rain': a(rain(7.5 if v==1 else 6),.17)
    elif k=='jungle': a(birds(6),.14)
    elif k=='birds': a(birds(4.5),.22)
    elif k=='low': h('Sub drop, long',.45)
    elif k=='leaves': h('Fabric slide',.55); add(fx,t+.35,S('Paper slide'),.4); add(fx,t+.8,S('Fabric slide'),.45)
    elif k=='truck': a(fade(nz(2.5,40,300),.4,.8),.3)
    elif k=='whistle': a(whistle(),.22)
    elif k=='explo':
        for i,(d,g) in enumerate(((0,.7),(.35,.45),(.8,.35))): add(fx,t+d,explo(),g*v)
    elif k=='spray': a(fade(nz(2.8,1500,8000),.3,1.2),.2)
    elif k=='crowd': a(crowd(5),.3)
    elif k=='shot':
        for d in (0,.13,.31): add(fx,t+d,shot(),.42*v)
    elif k=='door': h('Latch, heavy',.45)
    elif k=='fan': a(fanw(1.9),.35)
    elif k in byname: h(k,.4)                    # tout son de la bibliothèque, par son nom
    elif k=='wind': a(fade(nz(3.6,120,1400)*(.6+.4*np.sin(2*np.pi*.8*tt(3.6))),.4,1),.34)
    elif k=='wave': a(fade(nz(3.4,60,2600)*np.sin(np.pi*tt(3.4)/3.4)**3,.1,.2),.45)
    elif k=='rumble': a(fade(nz(3.5,18,110),.3,1.2),.55)
# Bruitages : seulement les événements voulus par la scène (rien d'automatique sur les coupes), et jamais le même deux fois de près.
last={}
for t,k,v in sorted(I['events'],key=lambda e:e[0]):
    if t-last.get(k,-99)<(10 if k in('crowd','rain','wind','birds','jungle') else 25): continue
    last[k]=t; E(t,k,v)
# Ambiances cinema (champ "mood" de script.json) : triste, tension, epique, mystere. Sans "mood" : ancienne musique.
def cinema(mood):
    mu=np.zeros(N); r_=np.random.default_rng(H%2**32)
    def filt(x,lo,hi):
        X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)/(1+(lo/(f+1e-6))**4);return np.fft.irfft(X,len(x))
    def piano(f,d=2.6):
        t=tt(d);x=sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.3+k*.7)) for k,a in enumerate((1,.45,.22,.12,.06),1));return x*np.minimum(1,t*180)
    def strings(f,d,cut):
        t=tt(d);x=sum(2*((f*(1+k)*t+r_.random())%1)-1 for k in (-.006,-.002,.002,.006))/4;return fade(filt(x,50,cut),min(.6,d/3),min(.7,d/3))
    def drum():
        t=tt(.7);return np.sin(2*np.pi*np.cumsum(52+90*np.exp(-t*28))/SR)*np.exp(-t*6)+filt(r_.standard_normal(len(t)),80,900)*np.exp(-t*22)*.5
    semi=lambda n:146.8*KEY*2**(n/12)
    bpm,cut={'triste':(72,1400),'tension':(100,1100),'epique':(112,2400),'mystere':(64,900)}[mood]
    beat=60/(bpm+H%9); roots=[[0,-4,3,-5],[0,5,-2,3],[0,-7,-4,-5],[0,3,-4,-2]][(H>>12)%4]
    motif=[[12,19,15,None,14,19,24,None],[24,22,19,None,15,17,19,None],[12,15,19,22,19,15,14,None],[19,None,15,12,None,14,15,None]][(H>>20)%4]
    T_=0.;b=0
    while T_<dur:
        root=roots[(b//4)%4]
        if b%4==0:
            d=min(beat*4+.5,dur-T_)
            if d>.3:
                for n,g_ in ((root-12,.5),(root,.35),(root+3,.25),(root+7,.25)): add(mu,T_,strings(semi(n),d,cut),g_)
        n=motif[b%8]
        if mood in('triste','mystere') and n is not None: add(mu,T_,piano(semi(n+(root if mood=='mystere' else 0))),.4 if mood=='triste' else .3)
        if mood=='tension':
            for q in range(4): add(mu,T_+q*beat/4,strings(semi(root),.16,1800),.55 if q==0 else .3)
            if b%2==0: add(mu,T_,drum(),.35)
        if mood=='epique':
            for q in range(2): add(mu,T_+q*beat/2,strings(semi((n if n is not None else 12)+0),.3,2600),.3)
            add(mu,T_,drum(),.5 if b%2==0 else .25)
        if mood=='mystere' and b%8==0: add(mu,T_,np.sin(2*np.pi*semi(root-24)*tt(min(beat*8,dur-T_)))*fade(np.ones(int(min(beat*8,dur-T_)*SR)),1,1),.3)
        T_+=beat;b+=1
    return mu
def abime():
    """Ambiance immersive : bourdon grave qui respire, nappes mineures lentes, cloches lointaines, battement sourd, réverbération."""
    r_=np.random.default_rng(H%2**32); t=tt(dur)[:N]; base=55*KEY
    drone=sum(a*np.sin(2*np.pi*base*m*t+r_.random()*6) for m,a in ((1,1),(1.004,.8),(1.5,.35),(2.003,.3)))
    drone*=.7+.3*np.sin(2*np.pi*t/13)
    pad=np.zeros(N); CH=((0,3,7),(-4,0,3),(-7,-4,0),(-5,-1,2)); d=9.6; T_=0.; i=0
    while T_<dur:
        x=tt(d+2)
        y=sum(np.sin(2*np.pi*base*4*2**(n/12)*(1+k)*x+r_.random()*6) for n in CH[i%4] for k in (-.003,0,.003))/9
        add(pad,T_,fade(y,3.5,3.5),1.0); T_+=d; i+=1
    bell=np.zeros(N); T_=6.
    while T_<dur-4:
        f=base*8*2**(r_.choice((0,3,7,8,12,14))/12); x=tt(3.5)
        y=(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*3))*np.exp(-x*1.5)*np.minimum(1,x*60)
        add(bell,T_,y,1.0); T_+=r_.uniform(4.5,8.5)
    beat=np.zeros(N); x=tt(.5); th=np.sin(2*np.pi*np.cumsum(38+40*np.exp(-x*25))/SR)*np.exp(-x*9); T_=0.
    while T_<dur:
        g=.25+.75*min(1,T_/dur); add(beat,T_,th,g); add(beat,T_+.34,th,g*.55); T_+=2.4
    air=nz(dur,200,1100)[:N]; air=np.pad(air,(0,N-len(air)))*(.5+.5*np.sin(2*np.pi*t/17))
    dry=drone*.22+pad*.55+bell*.30+beat*.55+air*.10
    ir=r_.standard_normal(int(2.8*SR))*np.exp(-tt(2.8)*2.2); ir=band(ir,120,3500); ir/=np.sqrt((ir**2).sum())
    n=1<<int(np.ceil(np.log2(N+len(ir)))); wet=np.fft.irfft(np.fft.rfft(dry,n)*np.fft.rfft(ir,n),n)[:N]
    return fade(dry*.7+wet*.55,2.5,2)
# score: slow minor pads + piano-like motif; scenes listed in script.json 'pulse' add a beat, 'soft' ones stay gentle
SC=json.load(open('script.json')); mu=np.zeros(N); beat=60/(68+H%24)
def note(f,d,dec):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*3)+.15*np.sin(6*np.pi*f*t)*np.exp(-t*5))*np.exp(-t*dec)*np.minimum(1,t*120)
def pad(fs,d):
    t=tt(d); x=sum(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.004*t)+.2*np.sin(4*np.pi*f*t) for f in fs); return fade(x/len(fs),.7,.7)
PROG=[[[110,130.81,164.81],[87.31,110,130.81],[130.81,164.81,196],[98,123.47,146.83]],[[110,130.81,164.81],[146.83,174.61,220],[98,123.47,146.83],[130.81,164.81,196]],[[82.41,98,123.47],[130.81,164.81,196],[98,123.47,146.83],[146.83,185,220]],[[146.83,174.61,220],[116.54,146.83,174.61],[87.31,110,130.81],[130.81,164.81,196]]]
CH=[[f*KEY for f in c] for c in PROG[(H>>16)%4]]
T=0;b=0
while T<dur:
    c=CH[(b//4)%4]; cur=next((m['id'] for m in meta if m['a']<=T<m['b']),meta[-1]['id'])
    war=cur in SC.get('pulse',[]); soft=cur in SC.get('soft',[])
    if b%4==0: add(mu,T,pad(c,min(beat*4+.6,dur-T)),.2)
    add(mu,T,note(c[[0,2,1,2][b%4]]*4,1.4,3),.11 if soft else .07)
    if b%8 in(3,6): add(mu,T+beat/2,note(c[2]*4,1.2,3.5),.07)
    if war and not soft:
        for q in range(4): add(mu,T+q*beat/4,note(c[0]/2,.16,22),.3 if q==0 else .14)
        t=tt(.35); add(mu,T,np.sin(2*np.pi*np.cumsum(48+80*np.exp(-t*30))/SR)*np.exp(-t*11),.4)
    b+=1;T+=beat
if SC.get('mood') in ('triste','tension','epique','mystere'): mu=cinema(SC['mood'])
if SC.get('mood')=='abime': mu=abime()
with wave.open('vo.wav') as f: vo=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]; vo*=.92/np.abs(vo).max()
k=int(.25*SR); env=np.clip(np.convolve((np.abs(vo)>.02).astype(float),np.ones(k)/k,'same')*2,0,1)
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean())
mu*=rms(vo)/rms(mu)*10**((-20.5 if SC.get('mood')=='abime' else -22)/20)   # musique 22 dB sous la voix (« la musique est trop forte », 30/12)
mix=vo*1.05+mu+fx*(1-.3*env)*.75
mix=np.tanh(mix); mix*=.93/np.abs(mix).max(); mix[-SR//2:]*=np.linspace(1,0,SR//2)
with wave.open('audio.wav','wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32000).astype(np.int16).tobytes())
print('ok',dur,len(I['events']),'events')
