from common import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    pg=b.new_page(); pg.goto('https://job.icbc.com.cn/pc/index.html#/main/home',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000); out={}
    for rt in ('R00301','R00303'):
        n=1
        while n<120:
            t=pg.evaluate("async b=>{const r=await fetch('/icbc/trmo/post/qryPostList',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public:{call_app:'F-TRM'},private:b})});return await r.text()}",{"pageSize":50,"page":n,"struIds":"","recruitType":rt}); time.sleep(.7)
            j=json.loads(t)['data']; L=j.get('dataList') or []
            for x in L: out[(x['postId'],x.get('struId'),x.get('isn'))]=x
            if not L or n*50>=(j.get('total') or 0) and len(L)<50 or len(out)>=(j.get('total') or 0): break
            n+=1
        print(rt,j.get('total'),len(out))
    save_raw('工商银行',{'list':list(out.values())}); x=next(iter(out.values())); print({k:str(v)[:90] for k,v in x.items()})
    b.close()
