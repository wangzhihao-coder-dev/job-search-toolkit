import os
from playwright.sync_api import sync_playwright
import sys,json
sys.stdout.reconfigure(encoding='utf-8')
R=(os.environ.get('JOB_RAW_DIR') or '../raw_全岗位')+'/'; L=lambda f:json.load(open(R+f+'.json',encoding='utf-8'))['list']
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    def go(n,u,t=None):
        ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page()
        def f(r):
            if r.request.resource_type in('xhr','fetch') and not any(k in r.url for k in('log','track','sentry','touch.ccb')):
                try: s=r.text()
                except Exception: return
                if s.strip()[:1] in '{[': print('  ',n,r.request.method,r.url[:240],(r.request.post_data or '')[:200],'|',s.strip()[:500].replace('\n',' '))
        try:
            pg.goto(u,timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(7000); ctx.on('response',f)
            if t: pg.evaluate(t); pg.wait_for_timeout(7000)
            else: pg.reload(); pg.wait_for_timeout(7000)
            print(n,'END',ctx.pages[-1].url,ctx.pages[-1].inner_text('body')[:200].replace('\n',' / '))
        except Exception as e: print(n,str(e)[:100])
        ctx.close()
    c=L('招商银行')[0]; go('招行',f"https://career.cmbchina.com/positionDetail/school?publishId={c['publishGID']}")
    h=L('海尔集团')[0]; go('海尔','https://maker.haier.net/client/campus/activityindex.html',"[...document.querySelectorAll('*')].filter(x=>x.children.length==0&&x.textContent.trim().startsWith('%s')).pop().click()"%h['name'][:6])
    go('建行','https://wealth.ccb.com/cn/job/plan_index.html?planType=XY',"(()=>{const a=[...document.querySelectorAll('a')].filter(x=>/详情|查看|专员|岗|管理培训/.test(x.innerText)&&/plan|post/i.test(x.outerHTML));console.log(a.length);document.title=a.map(x=>x.outerHTML.slice(0,150)).slice(0,4).join('##');if(a[0])a[0].click()})()")
    b.close()
