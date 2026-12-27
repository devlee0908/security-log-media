import threading,http.server,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8099),functools.partial(Q,directory='/home/claude/work/three'));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1080,'height':1440})
    g.on('console',lambda m:print(m.text[:200]));g.on('pageerror',lambda e:print(e))
    g.goto('http://127.0.0.1:8099/h.html');g.wait_for_function("document.title=='ok'",timeout=120000);g.screenshot(path='/home/claude/secubrief/covers/1227weekly.png');b.close()
