import os
from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')
url=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(ignore_https_errors=True,viewport={'width':1600,'height':1000}); pg=ctx.new_page()
    pg.goto(url,timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(int(sys.argv[3]) if len(sys.argv)>3 else 9000); pg.screenshot(path=sys.argv[2]); print(pg.url); print(pg.inner_text('body')[:500]); print(pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.innerText.trim().slice(0,20)+' '+a.href).slice(0,40)")); b.close()
