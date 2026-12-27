import numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=np.array(Image.open('etopo1.jpg').convert('RGB').resize((4096,2048),Image.LANCZOS))
r,g,b=[a[...,i].astype(np.int16) for i in range(3)]
sea=((b>r+25)&(b>g+5)).astype(np.uint8); sea=cv2.medianBlur(sea*255,3)
land=255-sea; L=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32)
day=cv2.addWeighted(a,.55,cv2.cvtColor(L.astype(np.uint8),cv2.COLOR_GRAY2RGB),.25,0)
ocean=np.zeros_like(a); 
for i,(lo,k) in enumerate(((3,.05),(14,.14),(34,.26))): ocean[...,i]=np.clip(lo+L*k,0,255)
m=cv2.GaussianBlur(land,(3,3),0)[...,None]/255.
day=(day*m+ocean*(1-m)).astype(np.uint8)
cv2.imwrite('day.jpg',np.dstack([day[...,::-1]]),[1,92])
# night lights: towns clustered along coasts and plains
rng=np.random.default_rng(3); H,W=land.shape
coast=cv2.GaussianBlur(sea,(0,0),14).astype(np.float32)/255
dens=(land>128)*(.12+coast*1.2)
lat=np.abs(np.linspace(90,-90,H))[:,None]; dens=dens*np.exp(-((lat-38)/22)**2)
boost=np.ones((H,W),np.float32)*.25
for lon,la,s,k in ((5,48,9,3),(-80,38,10,2.5),(116,34,10,3),(78,23,9,2.5),(139,36,4,3),(31,29,3,2),(-46,-23,5,2),(-100,20,6,1.5),(45,33,8,1),(106,-6,4,2)):
    yy,xx=np.mgrid[0:H,0:W]; dx=(xx/W*360-180-lon); dy=(90-yy/H*180-la); boost+=k*np.exp(-(dx*dx+dy*dy)/(2*s*s))
p=(dens*boost).ravel().astype(np.float64); p/=p.sum()
lights=np.zeros(H*W,np.float32)
big=rng.choice(H*W,2600,p=p); ys,xs=np.divmod(big,W)
for y,x in zip(ys,xs):
    n=int(rng.pareto(1.6)*18)+4; s=1.5+n**.5*.45
    yy=np.clip((y+rng.normal(0,s,n)).astype(int),0,H-1); xx=(x+rng.normal(0,s,n)).astype(int)%W
    np.add.at(lights,yy*W+xx,rng.uniform(.3,1,n))
lights=lights.reshape(H,W)*(land>128)
glow=cv2.GaussianBlur(lights,(0,0),3)*2.2+lights
cv2.imwrite('lights.jpg',np.clip(glow*230,0,255).astype(np.uint8),[1,92])

# clouds: 3D noise sampled on the sphere (no seam, no pole pinch)
W,H=2048,1024
lon=np.linspace(-np.pi,np.pi,W,endpoint=False)[None,:]; la=np.linspace(np.pi/2,-np.pi/2,H)[:,None]
P=np.stack([np.cos(la)*np.cos(lon),np.sin(la)*np.ones_like(lon),np.cos(la)*np.sin(lon)])
G=rng.random((64,64,64)).astype(np.float32)
def vn(q):
    i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); r=0
    for dx in (0,1):
     for dy in (0,1):
      for dz in (0,1):
        r=r+G[(i[0]+dx)%64,(i[1]+dy)%64,(i[2]+dz)%64]*(f[0] if dx else 1-f[0])*(f[1] if dy else 1-f[1])*(f[2] if dz else 1-f[2])
    return r
warp=np.stack([vn(P*3+k*17) for k in range(3)])-.5
s=0; amp=.5; fq=4
for o in range(6): s=s+amp*vn((P+warp*.55)*np.array([1,2.0,1])[:,None,None]*fq+o*11); amp*=.55; fq*=2.1
c=np.clip((s-np.percentile(s,52))/(np.percentile(s,99)-np.percentile(s,52)),0,1)**1.3
cv2.imwrite('clouds.jpg',(c*255).astype(np.uint8),[1,92])
