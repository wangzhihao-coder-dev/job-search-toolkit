from common import *
from playwright.sync_api import sync_playwright
from eng_moka import HOOK
T=[('毕马威_校招','kpmg',76195),('毕马威_实习','kpmg',74356),('普华永道','pwc',148260)]
res=json.load(open(os.path.join(RAW,'_moka_bu.json'),encoding='utf-8'))
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    for name,org,sid in T:
        f=os.path.join(RAW,f'moka_{name}.json'); d=json.load(open(f,encoding='utf-8')); have={x['id'] for x in d['list']}
        pg=b.new_page(); pg.add_init_script(HOOK)
        try:
            pg.goto(d['url']+'#/jobs',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(9000)
            tree=pg.evaluate("""async([o,s])=>{const r=await fetch('/api/outer/ats-apply/website/jobs/departments/structure',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({orgId:o,siteId:s,locale:'zh-CN'})});return await r.json()}""",[org,sid])['data']
            print(name,[(x['id'],x['label']) for x in tree][:40])
            for t in [x for x in tree if not x['parentId']] if any(not x['parentId'] for x in tree) else tree:
                ids=set();n=1;tot=None
                while n<40:
                    pg.evaluate("window.__cap=[]"); pg.evaluate(f"location.hash='#/jobs?department%5B0%5D={t['id']}&page={n}&pageSize=50'")
                    for _ in range(30):
                        pg.wait_for_timeout(400)
                        if pg.evaluate("window.__cap.length"): pg.wait_for_timeout(500); break
                    k=len(ids)
                    for c in pg.evaluate("window.__cap"):
                        tot=(c.get('jobStats') or {}).get('total') or tot
                        for j in c['jobs']:
                            ids.add(j['id'])
                            if j['id'] not in have: have.add(j['id']); d['list'].append(j)
                    if len(ids)==k or (tot and len(ids)>=tot): break
                    n+=1
                for i in ids: res.setdefault(i,[]).append(t['label'])
                print('  ',t['label'],len(ids),tot)
            json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False); print(name,len(d['list']),flush=True)
        except Exception as e: print(name,str(e)[:100])
        pg.close()
    b.close()
json.dump(res,open(os.path.join(RAW,'_moka_bu.json'),'w',encoding='utf-8'),ensure_ascii=False)
