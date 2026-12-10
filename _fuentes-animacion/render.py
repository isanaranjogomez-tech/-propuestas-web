import sys,json
from playwright.sync_api import sync_playwright
from PIL import Image
src,out,scale=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1.4
mode=sys.argv[4] if len(sys.argv)>4 else 'full'
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={"width":1000,"height":int(sys.argv[5]) if len(sys.argv)>5 else 1300},device_scale_factor=scale)
    pg.goto("file:///home/claude/gen/"+src);pg.wait_for_timeout(500)
    if mode=='full':
        pg.screenshot(path=out,omit_background=True)
    else:
        ids=pg.evaluate("[...document.querySelectorAll('svg>g')].map(g=>g.id)")
        froms=pg.evaluate("window.FROMS")
        meta=[]
        for i in ids:
            pg.evaluate(f"document.querySelectorAll('svg>g').forEach(g=>g.style.display=g.id==='{i}'?'':'none')")
            p=f"/tmp/layer-{i}.png";pg.screenshot(path=p,omit_background=True)
            im=Image.open(p);bb=im.getbbox()
            if not bb: continue
            c=im.crop(bb);fn=f"{out}/{i}.webp";c.save(fn,"WEBP",quality=82,method=6)
            meta.append({"id":i,"x":bb[0]/scale,"y":bb[1]/scale,"w":(bb[2]-bb[0])/scale,"h":(bb[3]-bb[1])/scale,"from":froms[int(i[1:])] if i.startswith('p') else None})
        json.dump(meta,open(out+"/layers.json","w"),indent=0);print(len(meta))
    b.close()
