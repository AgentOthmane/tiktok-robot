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
    import json
    info=pg.evaluate('info'); json.dump(info,open('info.json','w'))
    c=info['cuts']+[info['end']]; print('shots',len(info['cuts']),'end',info['end'])
    ts=[float(a) for a in sys.argv[1:]] or [c[i]+(c[i+1]-c[i])*.6 for i in range(len(c)-1)]
    for i,t in enumerate(ts): open(f'p_{i:03d}.jpg','wb').write(shot(t))
