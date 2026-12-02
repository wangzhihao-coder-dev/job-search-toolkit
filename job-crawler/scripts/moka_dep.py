from common import *
from playwright.sync_api import sync_playwright
import glob
H="(()=>{const o=JSON.parse;window.__n={};const w=(x,n)=>{if(!x||typeof x!=='object'||n>7)return;if(x.id&&typeof x.name==='string'&&typeof x.id==='number')window.__n[x.id]=[x.name,x.parentId||x.parent_id||x.parentID||0];for(const k of Object.keys(x)){w(x[k],n+1)}};JSON.parse=function(...a){const r=o.apply(this,a);try{w(r,0)}catch(e){}return r};const j=Response.prototype.json;Response.prototype.json=async function(){const r=await j.call(this);try{w(r,0)}catch(e){}return r}})()"
res={}
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    for f in glob.glob(os.path.join(RAW,'moka_*.json')):
        d=json.load(open(f,encoding='utf-8')); ids={str(x.get('deptId')) for x in d['list'] if x.get('deptId')}
        if not ids: continue
        pg=b.new_page(); pg.add_init_script(H)
        try:
            pg.goto(d['url']+'#/jobs',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(10000); n=pg.evaluate('window.__n')
            hit=ids&set(n); res.update(n); print(os.path.basename(f),len(ids),len(hit),[n[i] for i in list(hit)[:4]])
        except Exception as e: print(f,str(e)[:60])
        pg.close()
    b.close()
json.dump(res,open(os.path.join(RAW,'_moka_dep.json'),'w',encoding='utf-8'),ensure_ascii=False)
