import json,sys,io
sys.path.insert(0,'.')
from playwright.sync_api import sync_playwright
from PIL import Image
from render import setup_slide
sp=json.load(open(sys.argv[1]));ims=[];bots=[];qa=[]
T=float(sys.argv[3]) if len(sys.argv)>3 else 5.5
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1440})
    for i,s in enumerate(sp['slides']):
        setup_slide(pg,s,sp['meta']);pg.evaluate(f"render({T})")
        if s['type']=='content':bots.append(round(pg.evaluate("document.querySelector('.text').getBoundingClientRect().bottom")))
        q=pg.evaluate("window.QA?window.QA.splice(0):[]");qa+=[(i+1,x) for x in q]
        ims.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=85))).resize((540,720)))
    b.close()
sh=Image.new('RGB',(540*5,720*2),'white')
for i,im in enumerate(ims):sh.paste(im,((i%5)*540,(i//5)*720))
sh.save(sys.argv[2],quality=88);print('text bottom max',max(bots) if bots else '-')
for i,x in qa[:30]:print('QA slide',i,x)
