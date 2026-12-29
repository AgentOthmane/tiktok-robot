import numpy as np, sherpa_onnx, wave, json, subprocess, re, difflib, unicodedata
import os
S=json.load(open('script.json')); L=S['scenes']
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
def norm(s): return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
A=os.environ.get('ASR','/home/claude/viet/asr/')+'sherpa-onnx-streaming-zipformer-fr-2023-04-14/'
rec=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=A+'tokens.txt',encoder=A+'encoder-epoch-29-avg-9-with-averaged-model.int8.onnx',
 decoder=A+'decoder-epoch-29-avg-9-with-averaged-model.onnx',joiner=A+'joiner-epoch-29-avg-9-with-averaged-model.int8.onnx',num_threads=2)
def listen(seg):
    hw=listen(seg)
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
