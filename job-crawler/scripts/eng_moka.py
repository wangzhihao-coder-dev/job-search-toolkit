from common import *
import concurrent.futures as cf
from playwright.sync_api import sync_playwright
HOOK="""(()=>{const o=JSON.parse;window.__cap=[];JSON.parse=function(...a){const r=o.apply(this,a);try{const d=r&&(r.data||r);if(d&&Array.isArray(d.jobs)&&d.jobs.length&&d.jobs[0].title){window.__cap.push(o(JSON.stringify(d)))}else if(d&&d.jobs&&Array.isArray(d.jobs)&&d.jobStats){window.__cap.push(o(JSON.stringify(d)))}}catch(e){}return r}})()"""
TEN=json.load(open('moka_list.json',encoding='utf-8'))
def run(it):
    name,url=it[0],it[1]
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.add_init_script(HOOK)
        PS=[50];lst={};base=url.split('#')[0]
        def go(n):
            pg.evaluate("window.__cap=[]") if n>1 else None
            u=f'{base}#/jobs?page={n}&pageSize={PS[0]}'
            if n==1: pg.goto(u,timeout=90000,wait_until='domcontentloaded')
            else: pg.evaluate(f"location.hash='#/jobs?page={n}&pageSize={PS[0]}'")
            for _ in range(60):
                pg.wait_for_timeout(500)
                c=pg.evaluate("window.__cap.length")
                if c: pg.wait_for_timeout(600); break
            return pg.evaluate("window.__cap")
        n=1;total=None;err='';empty=0
        while n<150:
            try: caps=go(n)
            except Exception as e: err=str(e)[:80]; break
            new=0
            for c in caps:
                js=c.get('jobStats') or {}
                total=js.get('total') or c.get('total') or total
                for j in c['jobs']:
                    if j['id'] not in lst: lst[j['id']]=j; new+=1
            if new==0:
                empty+=1
                if empty>=2 or not total: 
                    if PS[0]==50 and total and len(lst)<total and len(lst)<=50: PS[0]=15; n=1; empty=0; pg.goto('about:blank'); continue
                    break
            else: empty=0
            if total and len(lst)>=total: break
            n+=1; time.sleep(random.uniform(.5,1))
        if total and len(lst)<total:
            for n2 in range(1,8):
                try:
                    pg.evaluate("window.__cap=[]"); pg.evaluate(f"location.hash='#/jobs?page={n2}&pageSize=15'"); pg.wait_for_timeout(4000)
                    for c in pg.evaluate("window.__cap"):
                        for j in c['jobs']: lst.setdefault(j['id'],j)
                except Exception as e: err=str(e)[:80]
                if len(lst)>=total: break
        title=pg.title(); b.close()
    save_raw('moka_'+name,{'url':base,'company':it[2] if len(it)>2 else name,'list':list(lst.values())}); return name,title[:30],len(lst),total,n,err
if __name__=='__main__':
    L=[i for i in TEN if len(sys.argv)<2 or i[0] in sys.argv[1:]]
    with cf.ThreadPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(run,i) for i in L]):
            try: print(*f.result(),flush=True)
            except Exception as e: print('FAIL',repr(e)[:200],flush=True)
