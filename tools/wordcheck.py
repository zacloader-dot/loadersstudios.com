# Run before every website release: checks every page at 15 screen widths for split words, stretched pictures and sideways scrolling.
# Usage: serve the site locally, then: python3 tools/wordcheck.py http://localhost:PORT  (must print FAILS 0)
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1]
PAGES=['/','/studio/','/apps/','/quizenshi/','/news/','/contact/','/for-business/','/sleep-sounds/','/defectloop/','/privacy/','/sleep-sounds/privacy/','/defectloop/terms/']
SIZES=[(1920,1080),(1664,900),(1536,864),(1440,900),(1366,768),(1280,800),(1024,768),(900,1000),(768,1024),(701,900),(600,900),(430,932),(390,844),(360,740),(320,640)]
JS="""() => {
 const bad=[];
 document.querySelectorAll('h1,h2,h3,.btn,.button,.door .tag,.nav a,.brand').forEach(el=>{
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const t=n.textContent;const re=/\\S+/g;let m;
   while(m=re.exec(t)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);
    const rs=[...r.getClientRects()].filter(x=>x.width>0);
    if(rs.length>1&&Math.abs(rs[0].top-rs[rs.length-1].top)>2)bad.push(m[0]+' in: '+el.textContent.trim().slice(0,50));}}
 });
 document.querySelectorAll('img').forEach(im=>{const r=im.getBoundingClientRect();if(!im.naturalWidth||r.width<2||r.height<2)return;
  const fit=getComputedStyle(im).objectFit;if(fit==='cover'||fit==='contain')return;
  const a=r.width/r.height,b=im.naturalWidth/im.naturalHeight;if(Math.abs(a/b-1)>0.02)bad.push('stretched picture: '+im.src.split('/').pop()+' shown '+Math.round(r.width)+'x'+Math.round(r.height));});
 if(document.documentElement.scrollWidth>innerWidth)bad.push('page wider than screen: '+document.documentElement.scrollWidth);
 return bad;}"""
fails=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in SIZES:
        ctx=b.new_context(viewport={'width':w,'height':h})
        pg=ctx.new_page()
        for u in PAGES:
            pg.goto(BASE+u); pg.wait_for_timeout(250); pg.evaluate("Promise.all([...document.images].map(i=>i.loading='eager'))"); pg.wait_for_timeout(300)
            for x in pg.evaluate(JS): fails+=1; print(f'{w}x{h} {u}: {x}')
        ctx.close()
    b.close()
print('FAILS',fails)
