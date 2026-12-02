import os
# url, then texts to click sequentially; prints json xhr w/ list-like
from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')
url=sys.argv[1]; ts=sys.argv[2:]
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page()
    def f(r):
        if r.request.resource_type in('xhr','fetch') and not any(k in r.url for k in('log','track','sentry','hubble','getBM','CityData','queryIPCode','queryPostType')):
            try: t=r.text()
            except Exception: t=''
            try: pd=(r.request.post_data or '')[:260]
            except Exception: pd='?'
            if t[:1] in '{[': print('  ',r.request.method,r.status,r.url[:170],'|',pd,'|',len(t),t[:200].replace('\n',' '))
    ctx.on('response',f)
    try: pg.goto(url,timeout=50000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
    except Exception as e: print(str(e)[:100])
    for t in ts:
        print('CLICK',t)
        try: ctx.pages[-1].get_by_text(t).first.click(timeout=5000); ctx.pages[-1].wait_for_timeout(6000)
        except Exception as e: print('  ERR',str(e)[:100].replace('\n',' '))
    q=ctx.pages[-1]; print('END',q.url,q.title()); print(q.inner_text('body')[:350].replace('\n',' / ')); b.close()
