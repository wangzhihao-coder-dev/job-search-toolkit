import os
# 探站: ex.py URL [点击文字...]  打印菜单/链接/JSON接口
from playwright.sync_api import sync_playwright
import sys,re
sys.stdout.reconfigure(encoding='utf-8')
url=sys.argv[1]; ts=sys.argv[2:]
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(ignore_https_errors=True,locale='zh-CN',viewport={'width':1500,'height':1000}); seen=set()
    def f(r):
        try:
            if r.request.resource_type in('xhr','fetch') and not re.search('log|track|sentry|analytics|cookie|onetrust|adobe|doubleclick|clarity',r.url):
                t=r.text()
                if t[:1] in '{[': 
                    k=r.url.split('?')[0]
                    if k not in seen: seen.add(k); print('  X',r.request.method,r.status,r.url[:190],'|',(r.request.post_data or '')[:200],'|',len(t),t[:160].replace('\n',' '))
        except Exception: pass
    ctx.on('response',f); pg=ctx.new_page()
    try: r=pg.goto(url,timeout=60000,wait_until='domcontentloaded'); print('HTTP',r and r.status); pg.wait_for_timeout(9000)
    except Exception as e: print('ERR',str(e)[:120])
    for t in ts:
        print('CLICK',t)
        try: ctx.pages[-1].get_by_text(t,exact=False).first.click(timeout=7000); ctx.pages[-1].wait_for_timeout(7000)
        except Exception as e: print('  ERR',str(e)[:100].replace('\n',' '))
    q=ctx.pages[-1]; print('END',q.url,q.title()); print('BODY',q.inner_text('body')[:500].replace('\n',' / '))
    ls=q.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.innerText.trim().slice(0,18)+' '+a.href)"); print('A',[x[:140] for x in dict.fromkeys(ls) if re.search('job|career|campus|intern|student|校|实习|招|recruit|apply|position',x,re.I)][:25]); b.close()
