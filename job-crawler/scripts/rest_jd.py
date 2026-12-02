from common import *
from playwright.sync_api import sync_playwright
s=session(Referer='https://career.cmbc.com.cn/'); P=os.path.join(RAW,'民生银行.json'); d=json.load(open(P,encoding='utf-8'))
for x in []:
    r=req(s,'GET',f"https://career.cmbc.com.cn/portal/rest/careerrecruitment/view/{x['id']}.view",params={'view':'careerRecruitmentView','recruitmentId':x['id']},retries=2)
    try: x['_d']=r.json()['data']
    except Exception: pass
0 and json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False); print('民生',sum(bool(x.get('_d')) for x in d['list']),flush=True)
G=json.load(open(os.path.join(RAW,'_clean.json'),encoding='utf-8')); M=[o for o in G if not o['duty'] and not o['req'] and o['co'] in('得物','海尔集团','腾讯','MiniMax','Momenta','高通','博世','西部数据','毕马威','吉利控股','艾伯维')]
out={}
HK="(()=>{const o=JSON.parse;window.__d={};const w=(x,n)=>{if(!x||typeof x!=='object'||n>4)return;if(x.id&&typeof x.jobDescription==='string'){window.__d[x.id]=x.jobDescription}for(const k of Object.keys(x).slice(0,60)){w(x[k],n+1)}};JSON.parse=function(...a){const r=o.apply(this,a);try{w(r,0)}catch(e){}return r}})()"
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True)
    for o in M:
        pg=b.new_page(); pg.add_init_script(HK)
        try:
            pg.goto(o['lk'],timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(6500)
            t=''
            if '#/job/' in o['lk']: t=pg.evaluate("window.__d['%s']||''"%o['lk'].split('#/job/')[1])
            out[o['lk']]={'co':o['co'],'t':o['t'],'jd':t,'body':pg.inner_text('body')[:5000],'url':pg.url}
        except Exception as e: out[o['lk']]={'co':o['co'],'t':o['t'],'jd':'','body':'ERR '+str(e)[:60]}
        pg.close()
    b.close()
json.dump(out,open(os.path.join(RAW,'_rest_jd.json'),'w',encoding='utf-8'),ensure_ascii=False)
import collections; seen=collections.Counter()
for k,v in out.items():
    seen[v['co']]+=1
    if seen[v['co']]<=2: print('##',v['co'],v['t'][:24],len(v['jd']),v.get('url','')[:70],'|',v['body'][:420].replace('\n',' / '),flush=True)
