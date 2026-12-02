from common import *
import collections, random
from playwright.sync_api import sync_playwright
JS='''async ([url,body])=>{const t=(await (await fetch('/api/auth/v1/csrf/token')).json()).data;
const r=await fetch(url,{method:body?'POST':'GET',headers:{'content-type':'application/json','x-csrf':t,'x-appkey':'ops.ehr-api.auth','x-usertype':'2','x-channel':'campus'},body:body?JSON.stringify(body):undefined}); return await r.text();}'''
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); ctx=b.new_context(); pg=ctx.new_page()
    pg.goto('https://jobs.bilibili.com/campus/positions',wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(6000)
    lst={}
    for wt in ['0','3']:
        pn=1
        while True:
            body={"pageSize":50,"pageNum":pn,"positionName":"","postCode":[],"postCodeList":[],"workLocationList":[],"workTypeList":[wt],"positionTypeList":[],"deptCodeList":[],"recruitType":None,"practiceTypes":[],"onlyHotRecruit":0}
            d=json.loads(pg.evaluate(JS,['/api/campus/position/positionList',body])); time.sleep(random.uniform(0.5,1))
            if d.get('code')!=0: print('ERR',d); break
            L=d['data'].get('list') or []
            for x in L: x['_wt']=wt; lst.setdefault(x['id'],x)
            print(wt,pn,len(L),d['data'].get('total'))
            if len(L)<50: break
            pn+=1
    # also keyword search without positionType filter to catch other types
    for kw in KEYWORDS:
        for wt in ['0','3']:
            body={"pageSize":50,"pageNum":1,"positionName":kw,"postCode":[],"postCodeList":[],"workLocationList":[],"workTypeList":[wt],"positionTypeList":[],"deptCodeList":[],"recruitType":None,"practiceTypes":[],"onlyHotRecruit":0}
            d=json.loads(pg.evaluate(JS,['/api/campus/position/positionList',body])); time.sleep(0.7)
            L=(d.get('data') or {}).get('list') or []; new=0
            for x in L:
                x['_wt']=wt
                if x['id'] not in lst: lst[x['id']]=x; new+=1
            print('kw',kw,wt,len(L),(d.get('data') or {}).get('total'),'new',new)
    print('unique',len(lst)); x=next(iter(lst.values())); print(json.dumps({k:str(v)[:70] for k,v in x.items()},ensure_ascii=False))
    save_raw('哔哩哔哩',{'list':list(lst.values())})
    b.close()
