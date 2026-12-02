from common import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    pg=b.new_page(); pg.goto('https://job.icbc.com.cn/pc/index.html#/main/home',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
    for rt in ('R00301','R00302','R00303','R00304'):
        for u,bd in (('post/qryPostList',{"pageSize":10,"page":1,"struIds":"","recruitType":rt}),('announ/qryAnnounList',{"page":1,"pageSize":10,"projectType":rt})):
            t=pg.evaluate("async([u,b])=>{const r=await fetch('/icbc/trmo/'+u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public:{call_app:'F-TRM'},private:b})});return await r.text()}",[u,bd])
            try: j=json.loads(t)['data']; print('工行',rt,u,j.get('total'),[{k:v for k,v in x.items() if k in('announTitle','title','postName','publishTime','endTime','beginTime','signEndTime','projectName','announName','startTime')} for x in (j.get('dataList') or [])[:4]],list((j.get('dataList') or [{}])[0])[:30])
            except Exception as e: print(rt,u,t[:150])
    # 农行逐机构
    ctx=b.new_context(); pg=ctx.new_page(); hits=[]
    def openp():
        pg.goto('about:blank'); pg.goto('https://career.abchina.com.cn/build/index.html',timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000); pg.locator('text=校园招聘 >> visible=true').first.click(); pg.wait_for_timeout(4000)
    for o in ('研发中心','数据中心','北京分行','上海分行','深圳分行','江苏分行','广东分行','农银理财','农银金科','总行管理本部'):
        try:
            openp(); pg.locator(f'text={o} >> visible=true').first.click(timeout=6000); pg.wait_for_timeout(5000)
            q=ctx.pages[-1]; print('农行',o,q.url[-40:],'|',q.inner_text('body').replace('\n',' / ')[:330])
            if q is not pg: q.close()
        except Exception as e: print('农行',o,str(e)[:90].replace('\n',' '))
    b.close()
