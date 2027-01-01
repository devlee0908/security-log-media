"""Full-screen 3D reel: python reel3d/render3d.py <scene.html> <reels/D> still <out.jpg> t1 t2 ...   |   ... video <out.mp4>
Serves reel3d/ + three's node_modules (THREE env, default /home/claude/work/three) + reels/D/caps.json. Video = 2 workers, 30fps, audio from reels/D/mix.m4a."""
import sys,os,subprocess,threading,http.server,tempfile,multiprocessing as mp
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).parent;THREE=Path(os.environ.get('THREE','/home/claude/work/three'));FPS=30
def serve(D):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
        def translate_path(s,p):
            p=p.split('?')[0].lstrip('/');assert '..' not in p
            return str(THREE/p if p.startswith('node_modules/') else Path(D)/p if p=='caps.json' else H/p)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
def run(html,D,jobs,w=1):
    port=serve(D)
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);g=b.new_page(viewport={'width':1080,'height':1920})
        g.on('console',lambda m:m.type=='error' and print(m.text[:300]));g.on('pageerror',lambda e:print('ERR',e))
        g.goto(f'http://127.0.0.1:{port}/{html}');g.wait_for_function("document.title=='ok'",timeout=90000)
        for t,out in jobs:
            g.evaluate(f'render({t})');g.screenshot(path=out,type='jpeg',quality=93)
        d=g.evaluate('DUR');b.close();return d
if __name__=='__main__':
    html,D,mode,out,*ts=sys.argv[1:]
    if mode=='still':
        with tempfile.TemporaryDirectory() as tmp:
            f=[(float(t),f'{tmp}/{i:03d}.jpg') for i,t in enumerate(ts)];run(html,D,f);n=len(f);c=min(n,6)
            subprocess.run(['ffmpeg','-y','-v','error','-i',f'{tmp}/%03d.jpg','-vf',f'scale={1080 if n==1 else 360}:-1,tile={c}x{-(-n//c)}','-frames:v','1','-q:v','3',out],check=True)
    else:
        dur=run(html,D,[]);n=round(dur*FPS);tmp=Path(D)/'frames';tmp.mkdir(exist_ok=True)
        ps=[mp.Process(target=run,args=(html,D,[(i/FPS,f'{tmp}/{i:05d}.jpg') for i in range(a,n,2)])) for a in (0,1)]
        [p.start() for p in ps];[p.join() for p in ps];assert len(list(tmp.glob('*.jpg')))>=n
        subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',f'{tmp}/%05d.jpg','-i',f'{D}/mix.m4a','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','copy','-t',str(n/FPS),'-movflags','+faststart',out],check=True)
