from common import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(); pg=ctx.new_page(); cap={}
    def f(r):
        if 'getJobPage' in r.url: cap['h']=r.headers; cap['u']=r.url
    pg.on('request',f); lst={}
    for rt in ('FRESH_GRADUATE','INTERN'):
        pg.goto('https://career.huawei.com/cn/campus-recruitment-job-list?recruitmentType='+rt,timeout=60000); pg.wait_for_timeout(8000)
    h={k:v for k,v in cap['h'].items() if k.lower() not in('content-length','host')}
    print([k for k in h])
    for jt in ('CR',):
      for rt in ('FRESH_GRADUATE','INTERN','INTERNS','SUMMER_CAMP',None):
        n=1
        while True:
            body={"curPage":n,"pageSize":10,"jobType":jt}
            if rt: body['recruitmentType']=[rt]
            r=ctx.request.post(cap['u'],headers=h,data=json.dumps(body)); time.sleep(.6)
            j=r.json(); d=j.get('data') or {}
            L=d.get('result') or d.get('list') or d.get('records') or d.get('data') or []
            for x in L: lst.setdefault(str(x.get('jobId') or x.get('id')),{**x,'_rt':rt})
            if n==1: print(rt,{k:str(v)[:80] for k,v in d.items()})
            if len(L)<10 or n>40: break
            n+=1
    print(len(lst)); 
    if lst: print({k:str(v)[:50] for k,v in next(iter(lst.values())).items() if v})
    save_raw('华为',{'list':list(lst.values())}); b.close()
