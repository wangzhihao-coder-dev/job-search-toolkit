from common import *
import concurrent.futures as cf,base64,urllib.parse
from playwright.sync_api import sync_playwright
P=lambda n:os.path.join(RAW,n+'.json')
def rd(n): return json.load(open(P(n),encoding='utf-8'))
def wr(n,d): json.dump(d,open(P(n),'w',encoding='utf-8'),ensure_ascii=False)
def cmb():
    d=rd('招商银行'); s=session(Referer='https://career.cmbchina.com/')
    for x in d['list']:
        r=req(s,'GET','https://career.cmbchina.com/api/campusRecruitmentWebsite/job/getDetail?publishId='+x['publishGID'],retries=2)
        try: x['_d']=r.json()['body']
        except Exception: pass
    wr('招商银行',d); print('招行',sum(bool(x.get('_d')) for x in d['list']),len(d['list']),flush=True)
def haier():
    d=rd('海尔集团'); s=session(); m=re.compile(r'岗位描述(.*?)(?:岗位要求|任职要求)(.*?)(?:工作地点|申请岗位|分享|<footer|$)',re.S)
    for x in d['list']:
        if not x.get('click_url'): continue
        r=req(s,'GET','https://maker.haier.net'+x['click_url'],retries=2)
        if r:
            r.encoding='utf-8'; h=re.sub(r'<script.*?</script>|<style.*?</style>','',r.text,flags=re.S); t=clean(h); i=t.find('岗位描述'); x['_t']=t[i:i+3500] if i>=0 else ''
    wr('海尔集团',d); print('海尔',sum(bool(x.get('_t')) for x in d['list']),flush=True); print(d['list'][0].get('_t','')[:900])
def tx():
    d=rd('腾讯'); s=session()
    for p in d['list']:
        if p.get('positionSource')=='workday' and not d['details'].get(p['postId']):
            m=re.search(r'/Tencent_Careers(/job/.+)$',p['positionUrl'] or '')
            if not m: continue
            r=req(s,'GET','https://tencent.wd1.myworkdayjobs.com/wday/cxs/tencent/Tencent_Careers'+m.group(1),retries=1)
            try: i=r.json()['jobPostingInfo']; d['details'][p['postId']]={'desc':i.get('jobDescription'),'title':i.get('title'),'workCityList':[i.get('location')],'tidName':''}
            except Exception: pass
    wr('腾讯',d); print('腾讯',sum(bool(v) for v in d['details'].values()),flush=True)
def abbv():
    for n in ('fo_艾伯维','fo_西部数据'):
        d=rd(n); s=session()
        for x in d['list']:
            r=req(s,'GET',x['ref'],retries=1)
            if r: x['_d']=r.json()
        wr(n,d); print(n,sum(bool(x.get('_d')) for x in d['list']))
def icbc():
    with sync_playwright() as p:
        b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); pg=b.new_page(); pg.goto('https://job.icbc.com.cn/pc/index.html#/main/home',timeout=90000,wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
        t=pg.evaluate("async()=>{const r=await fetch('/icbc/trmo/post/qryPostType',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public:{call_app:'F-TRM'},private:{}})});return await r.text()}")
        b.close()
    m={}
    for x in json.loads(t)['data']['dataList']:
        try: m[x['postTypeId']]=clean(urllib.parse.unquote(base64.b64decode(x['description']).decode()))
        except Exception as e: m[x['postTypeId']]=''
    d=rd('工商银行')
    for x in d['list']: x['_jd']=m.get(x['postTypeId'],'')
    wr('工商银行',d); print('工行',len(m),sum(bool(x['_jd']) for x in d['list']),list(m.items())[0][1][:200],flush=True)
def ccb():
    s=session(Referer='https://wealth.ccb.com/cn/job/plan_index.html?planType=XY'); x=rd('建设银行')['list'][0]
    for tc in ('NHR106','NHR102','NHR107','NHR108','NHR109','NHR110'):
        r=s.get('https://wealth.ccb.com/tran/WCCMainPlatV5',params={'CCB_IBSVersion':'V5','isAjaxRequest':'true','SERVLET_NAME':'WCCMainPlatV5','TXCODE':tc,'planId':x['planId'],'planPost':x['planPost'],'planPostId':x['planPost'],'planType':'XY'},timeout=30); print(tc,r.text.strip()[:500])
if __name__=='__main__':
    for f in (icbc,ccb,tx,abbv,cmb,haier):
        try: f()
        except Exception as e: print('FAIL',f.__name__,repr(e)[:200],flush=True)
