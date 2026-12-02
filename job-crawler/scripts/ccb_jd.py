from common import *
from playwright.sync_api import sync_playwright
P=os.path.join(RAW,'建设银行.json'); d=json.load(open(P,encoding='utf-8')); fail=0
key=lambda x:'&'.join(f'{k}={x[k]}' for k in('planId','planPost','planType'))+'&orgId='+(x['secondOrgId'] or x['orgId'])
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page()
    def op(): pg.goto('https://wealth.ccb.com/cn/job/job_detail.html?'+key(d['list'][900])+'&secondOrgId='+d['list'][900]['secondOrgId'],timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000); print('open',pg.url[:70],flush=True)
    op(); n=0
    for x in d['list']:
        if x.get('_d'): continue
        try:
            t=pg.evaluate("u=>new Promise((r,j)=>{const x=new XMLHttpRequest();x.open('GET','https://wealth.ccb.com'+u);x.onload=()=>r(x.responseText);x.onerror=()=>j('err');x.send()})",'/tran/WCCMainPlatV5?CCB_IBSVersion=V5&isAjaxRequest=true&SERVLET_NAME=WCCMainPlatV5&TXCODE=NHR107&'+key(x)); j=json.loads(t.strip(),strict=False)
            if j.get('SUCCESS')=='true': x['_d']={k:j.get(k) for k in('postDesc','PostRequest','planName')}; x.pop('_e',None); fail=0
            else: x['_e']=j.get('ERRORMSG'); fail+=1
        except Exception as e: x['_e']=str(e)[:60]; fail+=1
        n+=1; time.sleep(.4)
        if fail in (3,8,20):
            print('fail',fail,x['_e'],flush=True)
            time.sleep(8*fail/3)
            try: op()
            except Exception as e: print(str(e)[:60])
        if fail>25: print('STOP',x['_e']); break
        if n%100==0: json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print(n,sum(bool(y.get('_d')) for y in d['list']),flush=True)
    json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print('DONE',sum(bool(y.get('_d')) for y in d['list']),len(d['list']))
