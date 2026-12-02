from common import *
import base64,urllib.parse
from playwright.sync_api import sync_playwright
P=os.path.join(RAW,'工商银行.json'); d=json.load(open(P,encoding='utf-8'))
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.goto('https://job.icbc.com.cn/pc/index.html#/main/school/home/post',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
    js="async id=>{const r=await fetch('/icbc/trmo/post/qryPostById',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public:{call_app:'F-TRM'},private:{postId:id}})});return await r.text()}"
    n=0
    for x in d['list']:
        if x.get('_ok'): continue
        try:
            v=(json.loads(pg.evaluate(js,x['postId'])).get('data') or {}); t=v.get('postDepict'); x['_ok']=1
            if t: x['_jd']=clean(urllib.parse.unquote(base64.b64decode(t).decode()).replace('&nbsp;',' '))
        except Exception as e: print(str(e)[:80],flush=True)
        n+=1; time.sleep(.35)
        if n%200==0: json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print(n,sum(bool(y.get('_jd')) for y in d['list']),flush=True)
    json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print('DONE',sum(bool(y.get('_jd')) for y in d['list']),len(d['list']))
