import os
from playwright.sync_api import sync_playwright
import sys,json
sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page()
    def f(r):
        if 'widgets' in r.url:
            try: print('W',(r.request.post_data or '')[:900],'=>',r.text()[:500])
            except Exception as e: pass
    pg.on('response',f)
    pg.goto('https://careers.pg.com.cn/cn/en/search-results?keywords=Campus',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(15000)
    print(pg.inner_text('body')[:1500])
    d=pg.evaluate("(()=>{try{const e=phApp.ddo.eagerLoadRefineSearch;return [e.totalHits,e.hits,e.data.jobs.slice(0,2)]}catch(x){return String(x)}})()"); print(json.dumps(d,ensure_ascii=False)[:1500])
    b.close()
