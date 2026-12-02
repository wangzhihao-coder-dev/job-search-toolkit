import os
from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    for i in range(4):
        ctx=b.new_context(); pg=ctx.new_page()
        pg.goto('https://job.byd.com/portal/pc/#/school/home',wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(7000)
        if i==0:
            t=pg.evaluate("fetch('/portal/api/portal-api/postEntryConfig/list').then(r=>r.json())"); print(str(t)[:1400])
        ctx.on('response',lambda r: (print('  ',r.request.method,r.url[:130],(r.request.post_data or '')[:300],r.text()[:700]) if r.request.resource_type in('xhr','fetch') and 'portal-api' in r.url and 'CodeTree' not in r.url else None))
        try: pg.get_by_text('立即投递').nth(i).click(timeout=6000); ctx.pages[-1].wait_for_timeout(7000); q=ctx.pages[-1]; print('##',i,q.url,q.inner_text('body')[:350].replace('\n',' / '))
        except Exception as ex: print(i,str(ex)[:100])
        ctx.close()
    b.close()
