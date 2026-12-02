from common import *
from playwright.sync_api import sync_playwright
def hsbc():
    s=session(Referer='https://portal.careers.hsbc.com/careers'); out={}
    for loc in ('China','Hong Kong'):
        st=0
        while st<900:
            r=req(s,'GET','https://portal.careers.hsbc.com/api/apply/v2/jobs',params={'domain':'hsbc.com','start':st,'num':10,'location':loc,'sort_by':'relevance'},retries=2)
            if not r: break
            d=r.json(); L=d.get('positions') or []
            for x in L: out[x['id']]={**x,'_loc':loc}
            st+=10
            if not L or st>=(d.get('count') or 0): break
        print('汇丰',loc,d.get('count'),len(out))
    from eng_wd import RE
    k=[x for x in out.values() if RE.search(x['name'])]; print(len(k),[(x['name'],x['location']) for x in k][:20])
    for x in k:
        r=req(s,'GET',f"https://portal.careers.hsbc.com/api/apply/v2/jobs/{x['id']}",params={'domain':'hsbc.com'},retries=1)
        if r: x['_jd']=r.json().get('job_description')
    save_raw('fo_汇丰',{'company':'汇丰','list':k})
def pg():
    out={}
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); g=b.new_page()
        for kw in ('Campus','Intern',''):
            fr=0
            while fr<200:
                g.goto(f'https://careers.pg.com.cn/cn/en/search-results?keywords={kw}&from={fr}&s=1',timeout=90000,wait_until='domcontentloaded'); g.wait_for_timeout(4000)
                d=g.evaluate("(()=>{try{const e=phApp.ddo.eagerLoadRefineSearch;return [e.totalHits,e.data.jobs]}catch(x){return [0,[]]}})()")
                for x in d[1]: out[x['jobId']]=x
                fr+=10
                if fr>=d[0]: break
            print('宝洁',kw,d[0],len(out))
        for x in out.values(): print('  ',x['title'],x.get('cityState'),x.get('type'))
        b.close()
    save_raw('宝洁',{'list':list(out.values())})
def dtt():
    from eng_custom import hot
    hot('德勤','ehjobs.deloitte.com.cn','SU649e304a6a9f0ef690533e9a')
for f in (hsbc,pg,dtt):
    try: f()
    except Exception as e: print('FAIL',f.__name__,repr(e)[:200])
