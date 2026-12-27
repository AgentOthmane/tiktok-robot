import numpy as np, sherpa_onnx, wave, json, subprocess, re, difflib, unicodedata
import os
from piper import PiperVoice, SynthesisConfig
S=json.load(open('script.json')); L=S['scenes']
VOICE=PiperVoice.load(os.environ.get('VOICE','/home/claude/voice/fr_FR-tom-medium/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx'))
CFG=SynthesisConfig(length_scale=.76,noise_scale=.6,noise_w_scale=.8)
def parse(t):
    spoken=[];words=[]
    for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}([.,?!:]*)|(\S+)',t):
        if m.group(4):
            w=m.group(4); spoken.append(w)
            if w in('?','!',':'): words[-1]['w']+=' '+w
            else: words.append(dict(w=w,sp=[w]))
        else:
            spoken.append(m.group(2)+m.group(3)); words.append(dict(w=m.group(1)+m.group(3),sp=m.group(2).split()))
    return ' '.join(spoken),words
sr=44100; T=0; out=[]; meta=[]
def say(text):
    ch=list(VOICE.synthesize(text,CFG)); x=np.concatenate([c.audio_float_array for c in ch]); r=ch[0].sample_rate
    x=x*.8/np.abs(x).max(); nz=np.where(np.abs(x)>.012)[0]; x=x[max(0,nz[0]-200):nz[-1]+1200]
    return np.interp(np.arange(int(len(x)*sr/(r*1.05)))*r*1.05/sr,np.arange(len(x)),x)
for sid,t in L:
    spoken,words=parse(t); parts=[]
    for sent in re.split(r'(?<=[.?!])\s+',spoken):
        if sent: parts+=[say(sent),np.zeros(int(.32*sr))]
    x=np.concatenate(parts[:-1])
    gap=.55 if sid in('hook','draw','child') else .38
    meta.append(dict(id=sid,a=T,b=T+len(x)/sr+gap,d=len(x)/sr,words=words)); out+=[x,np.zeros(int(gap*sr))]; T+=len(x)/sr+gap
x=np.concatenate(out+[np.zeros(int(1.2*sr))]); meta[-1]['b']=len(x)/sr; x*=.9/np.abs(x).max()
def save(n,x,r=sr):
    with wave.open(n,'wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(r);f.writeframes((x*32000).astype(np.int16).tobytes())
save('vo_raw.wav',x)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vo_raw.wav','-af','highpass=f=50,rubberband=pitch=0.9,bass=g=4:f=130,treble=g=-1.5:f=5000,acompressor=threshold=-18dB:ratio=2.5:makeup=2,alimiter=limit=0.95','vo.wav'],check=True)
# word timestamps
A=os.environ.get('ASR','/home/claude/viet/asr/')+'sherpa-onnx-streaming-zipformer-fr-2023-04-14/'
rec=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=A+'tokens.txt',encoder=A+'encoder-epoch-29-avg-9-with-averaged-model.int8.onnx',
 decoder=A+'decoder-epoch-29-avg-9-with-averaged-model.onnx',joiner=A+'joiner-epoch-29-avg-9-with-averaged-model.int8.onnx',num_threads=2)
def norm(s): return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
heard_all=[]; sc=0; st=0
for m in meta:
    seg=x[int(m['a']*sr):int((m['a']+m['d'])*sr)]
    y=np.interp(np.arange(int(len(seg)*16000/sr))*sr/16000,np.arange(len(seg)),seg).astype(np.float32)
    s=rec.create_stream(); s.accept_waveform(16000,np.zeros(4800,np.float32)); s.accept_waveform(16000,y); s.accept_waveform(16000,np.zeros(16000,np.float32)); s.input_finished()
    while rec.is_ready(s): rec.decode_stream(s)
    tok=rec.tokens(s); ts=rec.timestamps(s)
    hw=[]
    for k,t in zip(tok,ts):
        if k.startswith(('▁',' ')) or not hw: hw.append([k.strip('▁ '),max(0,t-.3)])
        else: hw[-1][0]+=k
    heard=' '.join(h[0] for h in hw); heard_all.append((m['id'],heard))
    sp=[(i,norm(p)) for i,w in enumerate(m['words']) for p in w['sp'] if norm(p)]
    hn=[norm(h[0]) for h in hw]
    sm=difflib.SequenceMatcher(None,[p for _,p in sp],hn,autojunk=False)
    anchor={}
    for i,j,n in sm.get_matching_blocks():
        for k in range(n):
            wi=sp[i+k][0]
            if wi not in anchor: anchor[wi]=hw[j+k][1]
    W=m['words']; cl=np.cumsum([0]+[len(w['w'])+2 for w in W])
    pts={0:0.0,len(W):m['d']}
    for i,v in anchor.items():
        if i>0: pts[i]=min(v,m['d'])
    keys=sorted(pts); clean=[keys[0]]
    for k in keys[1:]:
        if pts[k]>pts[clean[-1]] or k==len(W): clean.append(k)
    st+=len(anchor); sc+=len(W)
    for i,w in enumerate(W):
        w['t']=m['a']+float(np.interp(cl[i],[cl[k] for k in clean],[pts[k] for k in clean])); del w['sp']
json.dump(meta,open('meta.json','w'),ensure_ascii=False)
print('total',len(x)/sr,'anchored',st,'/',sc)
for h in heard_all: print(*h)
