from common import *
import concurrent.futures as cf
from playwright.sync_api import sync_playwright
def wy():
    out=[]
    s=session(Referer='https://campus.game.163.com/')
    def lst(host,pid,nm):
        p=1;n=0
        while True:
            r=req(s,'GET',f'https://{host}/api/campuspc/position/getJobList?pageSize=50&currentPage={p}&projectId={pid}',retries=2)
            d=(r.json().get('data') if r else None) or {}; L=d.get('list') or []
            for x in L: x['_proj']=nm; x['_host']=host; out.append(x); n+=1
            if not L or p>=d.get('pages',0): break
            p+=1
        print('网易',host,pid,nm,n)
    pr=req(s,'GET','https://campus.game.163.com/api/campuspc/hy/project/queryOpenList').json()['data']
    for x in pr:
        if 'test' not in x['projectName'].lower(): lst('campus.game.163.com',x['projectId'],x['projectName'])
    nav=req(s,'GET','https://campus.163.com/api/campuspc/project/navigation/list').json()['data']
    seen=set()
    for g in nav:
        for c in g.get('children') or []:
            m=re.search(r'campus\.163\.com/.*id=(\d+)',c['link'] or ''); print('  nav',g['title'],c['title'],c['link'])
            if m and m.group(1) not in seen: seen.add(m.group(1)); lst('campus.163.com',m.group(1),c['title'])
    s2=session(Referer='https://leihuo.163.com/')
    for pid in range(70,90):
        r=req(s2,'GET',f'https://xiaozhao.leihuo.netease.com/api/apply/job/list/show?job_name=&page_size=100&page_number=1&project_id={pid}',retries=1)
        try: L=r.json()['data']['apply_job_list']
        except Exception: continue
        if L:
            print('雷火',pid,len(L))
            for x in L: x['_proj']=f'雷火项目{pid}'; x['_host']='leihuo.163.com'; out.append(x)
    save_raw('网易',{'list':out})
def ctrip():
    s=session(**{'Content-Type':'application/json','Referer':'https://careers.ctrip.com/'}); lst={}
    for cat in (2,3,4):
        p=1
        while True:
            r=req(s,'POST','https://careers.ctrip.com/api/hrrecruit/getJobAd',json={"condition":{"fromId":[],"keyword":"","kind":[],"country":[],"city":[],"bucode":[],"jobFamilyCode":[],"jobFamilyGroupCode":[],"category":cat},"pager":{"index":str(p),"size":"50"},"head":{"language":"zh_CN","version":"1"}},retries=2)
            v=(r.json().get('retValue') if r else None) or {}; L=v.get('recruitJobAdList') or []
            for x in L: x['_cat']=cat; lst.setdefault(x['id'],x)
            if not L or p*50>=int(v.get('total') or 0): break
            p+=1
        print('携程',cat,v.get('total'))
    save_raw('携程',{'list':list(lst.values())})
def hik():
    s=session(Referer='https://campushr.hikvision.com/school'); lst={}
    for jn in ('应届生','实习生','实习'):
        p=1
        while True:
            r=req(s,'POST','https://campushr.hikvision.com/api/search/crsPositionSearch/getPositionByQuery',data={'batchId':'','postAdSnList':'','interviewMethodList':'','keyWord':'','jobNature':jn,'pageNum':p,'pageSize':50},retries=2)
            d=(r.json().get('data') if r else None) or {}; L=d.get('list') or []
            for x in L: x['_jn']=jn; lst.setdefault(x['id'],x)
            if not L or p*50>=d.get('total',0): break
            p+=1
        print('海康',jn,d.get('total'))
    save_raw('海康威视',{'list':list(lst.values())})
def mhy():
    s=session(**{'Content-Type':'application/json','Referer':'https://jobs.mihoyo.com/','Origin':'https://jobs.mihoyo.com'}); lst={};p=1
    while True:
        r=req(s,'POST','https://ats.openout.mihoyo.com/ats-portal/v1/job/list',json={"pageNo":p,"pageSize":50,"channelDetailIds":[1],"hireType":1},retries=2)
        d=(r.json().get('data') if r else None) or {}; L=d.get('list') or []
        for x in L: lst.setdefault(x['id'],x)
        if not L or len(lst)>=int(d.get('total') or 0): break
        p+=1
    print('米哈游',len(lst),d.get('total'))
    for i,x in lst.items():
        r=req(s,'POST','https://ats.openout.mihoyo.com/ats-portal/v1/job/info',json={"id":i,"channelDetailIds":[1],"hireType":1},retries=1)
        if r: x['_d']=r.json().get('data')
    save_raw('米哈游',{'list':list(lst.values())})
def haier():
    s=session(Referer='https://maker.haier.net/client/campus/activityindex.html',**{'X-Requested-With':'XMLHttpRequest'}); out=[]
    for u,k in (('campus','校招'),('practice','转正实习')):
        for aid in ((68,) if u=='campus' else (55,56,57,58,60,62,65,66,67,69)):
            p=1
            while True:
                r=req(s,'POST',f'https://maker.haier.net/client/{u}/getactivityresearchlist.html',data={'from':'jituan','page':p,'pagesize':50,'place':'','keyword':'','aid':aid},retries=1)
                try: d=r.json()['data']; L=d['list'] or []
                except Exception: break
                for x in L: x['_k']=k; x['_act']=d['activity']; x['_aid']=aid; out.append(x)
                if not L or p*50>=int(d['count']): break
                p+=1
    print('海尔',len(out)); save_raw('海尔集团',{'list':out})
def vivo():
    s=session(**{'Content-Type':'application/json','Referer':'https://hr-campus.vivo.com/'}); lst={}
    for c in ('2','3'):
        p=0
        while True:
            r=req(s,'POST','https://hr-campus.vivo.com/api/Jobad/GetJobAdPageList',json={"PageIndex":p,"PageSize":100,"Category":[c],"KeyWords":"","SpecialType":0,"PortalId":"","DisplayFields":["Category","Kind","LocId","Org"]},retries=2)
            j=r.json() if r else {}; L=j.get('Data') or []
            for x in L: lst.setdefault(x['Id'],x)
            p+=1
            if not L or p*100>=j.get('Count',0): break
        print('vivo',c,j.get('Count'))
    save_raw('zhiye_vivo',{'tenant':'','host':'hr-campus.vivo.com','list':list(lst.values())})
def hw():
    s=session(Referer='https://career.huawei.com/'); lst={}
    for jt in (0,2,1,3):
        for host in ('https://career.huawei.com/reccampportal/services/portal/portalpub/getJob/newHr/page/100/{p}?curPage={p}&pageSize=100&jobTypes={t}&language=zh_CN&orderBy=ISS_STARTDATE_DESC_AND_IS_HOT_JOB',):
            p=1
            while True:
                r=req(s,'GET',host.format(p=p,t=jt),retries=1)
                try: d=r.json(); L=d.get('result') or []; pv=d.get('pageVO') or {}
                except Exception as e: print('hw',jt,r and r.text[:150]); break
                for x in L: x['_jt']=jt; lst.setdefault(x['jobId'],x)
                if p>=pv.get('totalPages',0) or not L: break
                p+=1
            print('华为',jt,len(lst),pv if 'pv' in dir() else '')
    save_raw('华为',{'list':list(lst.values())})
if __name__=='__main__':
    J=dict(wy=wy,ctrip=ctrip,hik=hik,mhy=mhy,haier=haier,vivo=vivo,hw=hw)
    with cf.ThreadPoolExecutor(8) as ex:
        fs={ex.submit(v):k for k,v in J.items() if len(sys.argv)<2 or k in sys.argv[1:]}
        for f in cf.as_completed(fs):
            try: f.result()
            except Exception as e: print('FAIL',fs[f],repr(e)[:200])
