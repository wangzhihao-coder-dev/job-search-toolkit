from common import *
import glob,concurrent.futures as cf
from playwright.sync_api import sync_playwright
from eng_wd import RE
HOOK="(()=>{const o=JSON.parse;window.__d={};const w=(x,n)=>{if(!x||typeof x!=='object'||n>4)return;if(x.id&&typeof x.jobDescription==='string'){window.__d[x.id]=x.jobDescription}for(const k of Object.keys(x).slice(0,60)){w(x[k],n+1)}};JSON.parse=function(...a){const r=o.apply(this,a);try{w(r,0)}catch(e){}return r}})()"
def work(a):
    fn,url,ids=a; got={}
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.add_init_script(HOOK)
        pg.route(re.compile(r'\.(png|jpe?g|gif|svg|woff2?|mp4)(\?|$)'),lambda r:r.abort())
        try:
            pg.goto(url+'#/job/'+ids[0],timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
            miss=0
            for i in ids:
                pg.evaluate(f"location.hash='#/job/{i}'")
                for _ in range(16):
                    v=pg.evaluate(f"window.__d['{i}']||''")
                    if v: got[i]=v; miss=0; break
                    pg.wait_for_timeout(250)
                else: miss+=1
                if miss>6: break
                pg.wait_for_timeout(350)
        except Exception as e: print(fn,str(e)[:80])
        b.close()
    return fn,got
if __name__=='__main__':
    T=[];P0=os.path.join(RAW,'_moka_jd.json');res=json.load(open(P0,encoding='utf-8')) if os.path.exists(P0) else {}
    for f in glob.glob(os.path.join(RAW,'moka_*.json')):
        if sys.argv[1:] and not any(a in f for a in sys.argv[1:]): continue
        d=json.load(open(f,encoding='utf-8')); L=d['list']
        if 'social' in d['url'] or '/apply/' in d['url']: L=[x for x in L if RE.search((x.get('title') or '')+' '+(x.get('commitment') or ''))]
        ids=[x['id'] for x in L]; print(os.path.basename(f),len(ids))
        for k in range(0,len(ids),400): T.append((f,d['url'],ids[k:k+400]))
    with cf.ThreadPoolExecutor(5) as ex:
        for fu in cf.as_completed([ex.submit(work,t) for t in T]):
            try: f,g=fu.result()
            except Exception as e: print('FAIL',repr(e)[:100]); continue
            res.setdefault(os.path.basename(f),{}).update(g); print(os.path.basename(f),len(g),flush=True)
            json.dump(res,open(os.path.join(RAW,'_moka_jd.json'),'w',encoding='utf-8'),ensure_ascii=False)
