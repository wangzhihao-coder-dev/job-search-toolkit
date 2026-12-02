import os
# usage: python netcap.py URL [filter] [wait_ms]
import sys, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
url=sys.argv[1]; flt=sys.argv[2] if len(sys.argv)>2 else ''; wait=int(sys.argv[3]) if len(sys.argv)>3 else 6000
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page()
    def on_resp(resp):
        rq=resp.request
        if rq.resource_type in ('xhr','fetch') and flt in rq.url:
            try: body=resp.text()[:700]
            except Exception as e: body=str(e)
            print('==',rq.method,rq.url); 
            if rq.post_data: print('  POST:',rq.post_data[:500])
            print('  RESP:',body.replace('\n',' '))
    pg.on('response',on_resp)
    pg.goto(url,wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(wait)
    b.close()
