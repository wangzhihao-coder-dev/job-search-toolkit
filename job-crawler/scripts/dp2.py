import os
from playwright.sync_api import sync_playwright
import sys,json,base64,urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
R=(os.environ.get('JOB_RAW_DIR') or '../raw_全岗位')+'/'; L=lambda f:json.load(open(R+f+'.json',encoding='utf-8'))['list']
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    def hook(ctx,n,ml=500):
        def f(r):
            if r.request.resource_type in('xhr','fetch') and not any(k in r.url for k in('log','track','touch.ccb','NBQ','bannerConfig','configuration')):
                try: s=r.text().strip()
                except Exception: return
                if s[:1] in '{[' and len(s)>120: print('  ',n,r.request.method,r.url[:260],'|',(r.request.post_data or '')[:200],'|',len(s),s[:ml].replace('\n',' '))
        ctx.on('response',f)
    # 建行：取消“正在报名”，再看按钮
    ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page(); pg.goto('https://wealth.ccb.com/cn/job/job_list.html?planType=XY',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000); hook(ctx,'建行')
    try:
        pg.get_by_text('正在报名').first.click(timeout=5000); pg.wait_for_timeout(6000)
        print(pg.inner_text('body')[200:700].replace('\n',' / ')); print(pg.evaluate("[...document.querySelectorAll('table tr')].slice(0,3).map(x=>x.outerHTML.slice(0,900))"))
        pg.evaluate("(()=>{const a=[...document.querySelectorAll('table a')];a.length&&a[a.length>3?0:a.length-1].click()})()"); pg.wait_for_timeout(7000); q=ctx.pages[-1]; print('建行END',q.url,q.inner_text('body')[:900].replace('\n',' / '))
    except Exception as e: print('建行',str(e)[:150])
    ctx.close()
    ctx=b.new_context(); pg=ctx.new_page(); pg.goto('https://career.cmbc.com.cn/#/app/recruitment/trainee',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(7000); hook(ctx,'民生')
    try:
        pg.get_by_text('查看职位').nth(1).click(timeout=6000); pg.wait_for_timeout(5000); q=ctx.pages[-1]; print('民生1',q.url)
        q.get_by_text('实习生岗').first.click(timeout=6000); q.wait_for_timeout(6000); q=ctx.pages[-1]; print('民生2',q.url,q.inner_text('body')[:900].replace('\n',' / '))
    except Exception as e: print('民生',str(e)[:150])
    ctx.close()
    ctx=b.new_context(); pg=ctx.new_page(); pg.goto('https://job.icbc.com.cn/pc/index.html#/main/school/home/post',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000); hook(ctx,'工行',900)
    x=[y for y in L('工商银行') if y['postTypeName']=='科技菁英'][0]
    try:
        for u in ('post/qryPostDetail','post/qryPost','post/queryPostDetail','post/qryPostInfo'):
            t=pg.evaluate("async([u,b])=>{const r=await fetch('/icbc/trmo/'+u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public:{call_app:'F-TRM'},private:b})});return (await r.text()).slice(0,400)}",[u,{'postId':x['postId'],'isn':x['isn'],'projectId':x['projectId'],'struId':x['struId'],'batchId':x['batchId']}]); print('工行',u,t)
        pg.evaluate("[...document.querySelectorAll('*')].filter(e=>e.children.length==0&&/科技菁英|客服经理|专业英才|管理培训生|客户经理/.test(e.textContent)).slice(0,1).forEach(e=>e.click())"); pg.wait_for_timeout(6000); q=ctx.pages[-1]; print('工行END',q.url,q.inner_text('body')[:1000].replace('\n',' / '))
    except Exception as e: print('工行',str(e)[:150])
    b.close()
