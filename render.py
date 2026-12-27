import sys,base64,os,subprocess,time,mimetypes
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.abspath(__file__))
def route(r):
    p=ROOT+r.request.url.split('http://x',1)[1].split('?')[0]
    if not os.path.isfile(p): return r.fulfill(status=404)
    ct='text/javascript' if p.endswith('js') else mimetypes.guess_type(p)[0] or 'application/octet-stream'
    r.fulfill(path=p,content_type=ct)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(); pg.on('console',lambda m:print('CONSOLE',m.text)); pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('http://x/**',route); pg.goto('http://x/index.html'); pg.wait_for_function('window.ready',timeout=90000)
    def shot(t): return base64.b64decode(pg.evaluate(f'render({t})').split(',')[1])
    if sys.argv[1]=='stills':
        for t in map(float,sys.argv[2:]):
            s=time.time(); open(f's_{t:05.1f}.jpg','wb').write(shot(t)); print(t,round(time.time()-s,2))
    else:
        a,bb=int(sys.argv[2]),int(sys.argv[3]); out=f'part{sys.argv[4]}'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,bb):
            ff.stdin.write(shot(f/30))
            if f%150==0: print(f,flush=True)
        ff.stdin.close()
        if ff.wait()==0: os.rename(out+'.tmp.mp4',out+'.mp4')
