from common import *
import concurrent.futures as cf
def pa():
    s=session(**{'Content-Type':'application/json','Referer':'https://campus.pingan.com/freshGraduates','Origin':'https://campus.pingan.com'}); out={}
    for pt in ('1','2'):
        p=1
        while True:
            r=req(s,'POST','https://campus.pingan.com/zztj-recruit-talent-webserver/rctt/candidate/position/campus/positionSearch/queryPositionPage',json={"PageNum":p,"pageNum":p,"businessUnitId":"","pageSize":10,"positionCategoryId":"","wecruitId":"6c1db1bba8c33deab19a733ec785711a","positionType":pt,"wecruitPlatform":True,"workCity":"","interviewCity":""},retries=2)
            d=(r.json().get('data') if r else None) or {}; L=d.get('list') or []; n=len(out)
            for x in L: x['_pt']=pt; out.setdefault(x.get('idPosition') or x.get('positionId') or json.dumps(x,sort_keys=True)[:300],x)
            if p==1: print('平安',pt,{k:v for k,v in d.items() if k!='list'},len(L))
            if len(L)<10 or len(out)==n or p>200: break
            p+=1
    print('平安',len(out)); save_raw('中国平安',{'list':list(out.values())}); x=next(iter(out.values())); print({k:str(v)[:50] for k,v in x.items() if v})
def nb():
    s=session(**{'Content-Type':'application/json','Referer':'https://zhaopin.nbcb.com.cn/'}); out={}
    for rt in (1,3,2,4):
        p=1
        while True:
            r=req(s,'POST','https://zhaopin.nbcb.com.cn/api/position/schoolByPage/list',json={"education":"","publishTime":"","page":p,"pageSize":50,"workLocation":"","recruitmentType":rt},retries=1)
            try: d=r.json()['data']
            except Exception: break
            L=d.get('list') or []
            for x in L: x['_rt']=rt; out.setdefault(x.get('id') or x.get('positionId') or str(x),x)
            if p==1: print('宁波',rt,d.get('total'),len(L))
            if not d.get('hasNextPage'): break
            p+=1
    save_raw('宁波银行',{'list':list(out.values())}); x=next(iter(out.values())); print({k:str(v)[:50] for k,v in x.items() if v})
def cib():
    s=session(**{'Content-Type':'application/json','Referer':'https://job.cib.com.cn/portal/'}); out={}
    for rt in ('CR','IR','TR','SX','INTERN'):
        r=req(s,'POST','https://job.cib.com.cn/ersApi/recruitposition/portalPage',json={"recruitType":rt,"visibilityFlag":"Y","positionStatus":"P","pagination":{"pageIndex":1,"pageSize":100}},retries=1)
        if r: print('兴业',rt,r.text[:150]); 
        try:
            for x in r.json()['data']['list']: x['_rt']=rt; out[x['positionId']]=x
        except Exception as e: pass
    save_raw('兴业银行',{'list':list(out.values())})
def tel():
    s=session(Referer='https://job.chinatelecom.com.cn/wt/TELE/web/index')
    for u in ('https://job.chinatelecom.com.cn/wt/web/platform/mvc/officialWeb/getPostList?corpCode=TELE&recruitType=1&pageNo=1&pageSize=50',):
        r=req(s,'GET',u,retries=1); print('电信',r and r.text[:300])
def cmbc():
    s=session(Referer='https://career.cmbc.com.cn/')
    for rid in ('campus','trainee','intern','internship','school','practice'):
        r=req(s,'POST','https://career.cmbc.com.cn/portal/rest/careerrecruitment/search.view',data={'searchRecruitmentIds':rid,'view':'careerRecruitmentList','pageNo':1,'pageSize':50},retries=1); print('民生',rid,r and r.text[:260])
with cf.ThreadPoolExecutor(6) as ex:
    fs={ex.submit(f):f.__name__ for f in (pa,nb,cib,tel,cmbc)}
    for f in cf.as_completed(fs):
        try: f.result()
        except Exception as e: print('FAIL',fs[f],repr(e)[:200])
