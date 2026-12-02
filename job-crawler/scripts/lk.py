import os
from playwright.sync_api import sync_playwright
import sys,re
sys.stdout.reconfigure(encoding='utf-8')
URL=re.compile(r"https?://[^\s\"<>]+")
K=re.compile(r'moka|zhiye|hotjob|workday|myworkday|feishu|51job|zhaopin|successfactors|avature|taleo|campus|graduate|intern|student|apply|recruit|jobs?\b|csi|校|实习|申请',re.I)
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page()
    for u in sys.argv[1:]:
        try:
            pg.goto(u,timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(8000)
            h=pg.content(); print('##',pg.url,pg.title())
            print('  html',list(dict.fromkeys(x for x in URL.findall(h) if re.search(r'moka|zhiye|hotjob|workday|feishu|51job|zhaopin|successfactors|avature|taleo|tal\.net|nowcoder|csod|icims|smartrec|deloitte\.com\.cn|hirevue|joinpwc|pwchk|ey\.com\.cn|campus|apply',x)))[:30])
            print('  a',[x[:150] for x in dict.fromkeys(pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.innerText.trim().replace(/\s+/g,' ').slice(0,16)+' '+a.href)")) if K.search(x)][:30])
        except Exception as e: print(u,str(e)[:100])
    b.close()
