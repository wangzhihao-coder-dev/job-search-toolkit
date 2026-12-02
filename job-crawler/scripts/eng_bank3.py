from common import *
from playwright.sync_api import sync_playwright
def safe(f):
    try: f()
    except Exception as e: print('FAIL',f.__name__,repr(e)[:200].replace('\n',' '))
def cmbc():
    s=session(Referer='https://career.cmbc.com.cn/'); out={}
    for n in (1,2,3):
        r=req(s,'POST','https://career.cmbc.com.cn/portal/rest/careerrecruitment/search.view',data={'searchRecruitmentIds':'trainee','view':'careerRecruitmentList','pageNo':n,'pageSize':50})
        for x in r.json()['data'].get('items',[]): out[str(x)]=x
    save_raw('民生银行',{'list':list(out.values())}); print('民生',len(out),next(iter(out.values())))
def cmb():
    s=session(**{'Content-Type':'application/json','Referer':'https://career.cmbchina.com/'}); out={}
    tid={'校招':'96574F8D-C7ED-4772-AE7C-BAC896D190C1'}
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.goto('https://career.cmbchina.com/campus/home',wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(7000)
        for i in range(1,3):
            try:
                pg.get_by_text('马上投递').nth(i).click(timeout=4000); pg.wait_for_timeout(4000); m=re.search(r'positionlist/([\w-]+)',pg.url); print(i,pg.url)
                if m: tid['实习' if i==1 else '其他']=m.group(1)
                pg.go_back(); pg.wait_for_timeout(4000)
            except Exception as e: print('cmb nth',i,str(e)[:60]); break
        try:
            if '实习' not in tid: pg.get_by_text('梦工场').first.click(timeout=4000); pg.wait_for_timeout(4000); print(pg.url); m=re.search(r'positionlist/([\w-]+)',pg.url); m and tid.__setitem__('实习',m.group(1))
        except Exception as e: print(str(e)[:60])
        b.close()
    for k,t in tid.items():
        n=1
        while n<60:
            r=req(s,'POST','https://career.cmbchina.com/api/campusRecruitmentWebsite/job/getList',json={"orgIdList":[],"keywords":"","locationIdList":[],"pageIndex":n,"pageSize":10,"recruitmentTypeId":t,"jobTypeIdList":[]},retries=2)
            d=(r.json().get('body') if r else None) or {}; L=d.get('data') or []
            for x in L: x['_k']=k; x['_tid']=t; out[x['publishGID']]=x
            if n==1: print('招行',k,d.get('total'))
            if len(L)<10: break
            n+=1
    save_raw('招商银行',{'list':list(out.values())}); print(len(out),next(iter(out.values())))
def br():
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(); pg=ctx.new_page()
        def nb():
            pg.goto('https://zhaopin.nbcb.com.cn/#/campus-recruitment',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000); out={}
            for rt in (1,2,3,4):
                n=1
                while n<40:
                    t=pg.evaluate("async b=>{const r=await fetch('/api/position/schoolByPage/list',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});return await r.text()}",{"education":"","publishTime":"","page":n,"pageSize":50,"workLocation":"","recruitmentType":rt}); time.sleep(.7)
                    try: d=json.loads(t)['data']
                    except Exception: break
                    for x in d.get('list') or []: x['_rt']=rt; out[x.get('id') or str(x)]=x
                    if n==1: print('宁波',rt,d.get('total'))
                    if not d.get('hasNextPage'): break
                    n+=1
            save_raw('宁波银行',{'list':list(out.values())}); print({k:str(v)[:50] for k,v in next(iter(out.values())).items() if v} if out else '')
        def cib():
            got={}; q=ctx.new_page()
            def f(r):
                if 'recruitposition/portalPage' in r.url:
                    try:
                        j=r.json(); rt=json.loads(r.request.post_data)['recruitType']
                        for x in j['data']['list']: x['_rt']=rt; got[x['positionId']]=x
                        print('cib',rt,j['data']['total'],len(got))
                    except Exception as e: print(str(e)[:80])
            q.on('response',f)
            for m in ('校园招聘','实习生招聘'):
                q.goto('https://job.cib.com.cn/portal/#/home',timeout=90000,wait_until='domcontentloaded'); q.wait_for_timeout(8000)
                q.get_by_text(m).first.click(); q.wait_for_timeout(5000)
                for n in range(2,15):
                    c=q.locator('li.number, .ant-pagination-item',has_text=re.compile(rf'^\s*{n}\s*$'))
                    if not c.count(): print('pager none',n,q.locator('[class*=pag]').count()); break
                    c.first.click(); q.wait_for_timeout(2500)
            save_raw('兴业银行',{'list':list(got.values())}); print('兴业',len(got)); print({k:str(v)[:50] for k,v in next(iter(got.values())).items() if v})
        def tel():
            q=ctx.new_page()
            def f(r):
                if r.request.resource_type in ('xhr','fetch') and re.search('post|posi|list',r.url,re.I):
                    try: print('tel',r.request.method,r.url[:200],(r.request.post_data or '')[:200],r.text()[:400])
                    except Exception as e: pass
            q.on('response',f); q.goto('https://job.chinatelecom.com.cn/wt/TELE/web/index#/',timeout=90000,wait_until='domcontentloaded'); q.wait_for_timeout(9000); q.mouse.wheel(0,5000); q.wait_for_timeout(4000); print(q.inner_text('body')[-500:])
        for f in (nb,cib,tel): safe(f)
        b.close()
for f in (cmbc,cmb,br): safe(f)
