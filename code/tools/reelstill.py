import json,sys
sys.path.insert(0,'.')
from playwright.sync_api import sync_playwright
from render import TEMPLATE
sp=json.load(open(sys.argv[1]));out=sys.argv[2];ts=[float(x) for x in sys.argv[3].split(',')]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920});pg.goto(TEMPLATE);pg.evaluate("document.getElementById('slide').style.height='1920px'")
    pg.evaluate("([s,m])=>setup(s,m)",[sp,{}]);pg.evaluate("document.fonts.ready");pg.evaluate("window.ICONS_READY");pg.evaluate("window.IMGS_READY")
    for t in ts:pg.evaluate(f"render({t})");pg.screenshot(path=f"{out}/q{t:05.2f}.jpg",type='jpeg',quality=85)
    b.close()
