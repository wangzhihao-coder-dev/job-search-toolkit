import os
from playwright.sync_api import sync_playwright
import sys,json
sys.stdout.reconfigure(encoding='utf-8')
R=(os.environ.get('JOB_RAW_DIR') or '../raw_全岗位')+'/'; L=lambda f:json.load(open(R+f+'.json',encoding='utf-8'))['list']
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    def go(n,u,click=None,w=8000):
        ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page()
        def f(r):
            if r.request.resource_type in('xhr','fetch') and not any(k in r.url for k in('log','track','sentry','touch.ccb','lookup','dict')):
                try: s=r.text().strip()
                except Exception: return
                if s[:1] in '{[' and len(s)>150: print('  ',n,r.request.method,r.url[:210],'|',(r.request.post_data or '')[:200],'|',len(s),s[:260].replace('\n',' '))
        try:
            if not click: ctx.on('response',f)
            pg.goto(u,timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(w)
            if click:
                ctx.on('response',f); pg.evaluate(click); pg.wait_for_timeout(w)
            q=ctx.pages[-1]; print(n,'END',q.url[:150],'|',q.inner_text('body')[:700].replace('\n',' / '))
        except Exception as e: print(n,str(e)[:120])
        ctx.close()
    h=[x for x in L('华为') if '请您详见' in (x.get('mainBusiness') or '')][0]
    go('华为',f"https://career.huawei.com/cn/job-details?advertisementId={h['advertisementId']}")
    go('民生','https://career.cmbc.com.cn/#/app/recruitment/trainee')
    go('民生d','https://career.cmbc.com.cn/#/app/recruitment/trainee',"(()=>{const e=[...document.querySelectorAll('*')].filter(x=>x.children.length==0&&x.textContent.trim()=='实习生岗');e[0]&&e[0].click()})()")
    go('建行','https://wealth.ccb.com/cn/job/plan_index.html?planType=XY',"(()=>{const a=[...document.querySelectorAll('a,tr,td,span')].filter(x=>/岗|培训生/.test(x.innerText)&&x.innerText.length<60&&(x.onclick||x.getAttribute('onclick')||x.href));window.__h=a.slice(0,3).map(x=>x.outerHTML.slice(0,300));a[0]&&a[0].click();document.body.prepend(JSON.stringify(window.__h))})()")
    b.close()
