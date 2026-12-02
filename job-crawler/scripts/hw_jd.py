from common import *
from playwright.sync_api import sync_playwright
P=os.path.join(RAW,'华为.json'); d=json.load(open(P,encoding='utf-8')); cap={}
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(); pg=ctx.new_page()
    pg.on('request',lambda r: cap.update({r.url:r.headers}) if 'getPositionIntentionList' in r.url else None)
    h=[x for x in d['list'] if '请您详见' in (x.get('mainBusiness') or '')][0]
    pg.goto(f"https://career.huawei.com/cn/job-details?advertisementId={h['advertisementId']}",timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(9000)
    u=next(iter(cap)); H={k:v for k,v in cap[u].items() if k.lower() not in('content-length','host')}; first=1
    for x in d['list']:
        r=ctx.request.post(u,headers=H,data=json.dumps({'jobId':int(x['jobId'])})); time.sleep(.6)
        try: L=r.json().get('data') or []
        except Exception: L=[]
        if L and first: print({k:str(v)[:80] for k,v in L[0].items()}); first=0
        x['_int']=L
    json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print(sum(bool(x['_int']) for x in d['list']),sum(len(x['_int']) for x in d['list'])); b.close()
