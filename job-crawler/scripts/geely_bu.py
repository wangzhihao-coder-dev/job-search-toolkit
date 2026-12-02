from common import *
from playwright.sync_api import sync_playwright
from eng_moka import HOOK
tag={}
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.add_init_script(HOOK)
    pg.goto('https://campus.geely.com/campus-recruitment/geely/78436/#/jobs',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(9000)
    tree=pg.evaluate("""async()=>{const r=await fetch('/api/outer/ats-apply/website/jobs/departments/structure',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({orgId:'geely',siteId:78436,locale:'zh-CN'})});return await r.text()}"""); print(tree[:600])
    for did in ('1924332','1920466','1912645','1932009','3628144','1916540'):
        ids=set();n=1;tot=None;nm=''
        while n<40:
            pg.evaluate("window.__cap=[]"); pg.evaluate(f"location.hash='#/jobs?department%5B0%5D={did}&page={n}&pageSize=50'")
            for _ in range(30):
                pg.wait_for_timeout(400)
                if pg.evaluate("window.__cap.length"): pg.wait_for_timeout(500); break
            k=len(ids)
            for c in pg.evaluate("window.__cap"):
                tot=(c.get('jobStats') or {}).get('total') or tot
                for j in c['jobs']: ids.add(j['id'])
            if n==1:
                bd=pg.inner_text('body'); nm=pg.evaluate("[...document.querySelectorAll('[class*=tag],[class*=Tag],[class*=selected],[class*=Selected]')].map(e=>e.innerText.trim()).filter(x=>x&&x.length<20).slice(0,6)")
            if len(ids)==k or (tot and len(ids)>=tot): break
            n+=1
        tag[did]=list(ids); print(did,len(ids),tot,nm)
    pg.goto('https://campus.geely.com/',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000); pg.screenshot(path='g.png',full_page=True)
    print(pg.inner_text('body')[:800])
    b.close()
json.dump(tag,open(os.path.join(RAW,'_geely_bu.json'),'w',encoding='utf-8'))
