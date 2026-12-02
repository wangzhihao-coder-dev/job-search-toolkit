from common import *
import concurrent.futures as cf
H={'Content-Type':'application/json'}
def paged(s,url,mk,getl,n=100,start=1):
    out=[];p=start;tot=None
    while p<200:
        r=req(s,'POST',url,retries=3,json=mk(p,n)) 
        if not r: break
        try: L,tot=getl(r.json())
        except Exception as e: print('parse',url,r.text[:200]); break
        out+=L or []
        if not L or len(out)>=(tot or 0): break
        p+=1
    return out,tot
def ks():
    s=session(**H,Referer='https://campus.kuaishou.cn/'); lst={}
    for c in ('20271779425607','20271772783534'):
        o,t=paged(s,'https://campus.kuaishou.cn/recruit/campus/e/api/v1/open/positions/simple',lambda p,n:{"recruitSubProjectCodes":[c],"pageSize":n,"pageNum":p},lambda j:(j['result']['list'],j['result']['total'])); print('快手',c,len(o),t)
        for x in o: x['_c']=c; lst[x['id']]=x
    o,t=paged(s,'https://campus.kuaishou.cn/recruit/campus/e/api/v1/open/positions/simple',lambda p,n:{"pageSize":n,"pageNum":p},lambda j:(j['result']['list'],j['result']['total'])); print('快手 all',len(o),t)
    for x in o: lst.setdefault(x['id'],x)
    d=req(s,'GET','https://campus.kuaishou.cn/recruit/campus/e/api/v1/dictionary/batch?types=workLocation,positionCategory,positionCategoryFlatten,positionNature,recruitSubProject,department')
    save_raw('快手',{'list':list(lst.values()),'dict':d.json() if d else None})
def xhs():
    s=session(**H,Referer='https://job.xiaohongshu.com/campus'); lst={}
    U='https://job.xiaohongshu.com/websiterecruit/position/pageQueryPosition'
    for b in ({"jobProjects":["campus_autumn_27"]},{"jobProjects":["madang_trainee","other_project"]},{}):
        o,t=paged(s,U,lambda p,n:{"positionName":"","pageNum":p,"pageSize":n,"recruitType":"campus",**b},lambda j:(j['data']['list'],j['data'].get('total') or j['data'].get('totalCount')),n=50); print('小红书',b,len(o),t)
        for x in o: x.setdefault('_p',str(b)); lst.setdefault(x['positionId'],x)
    save_raw('小红书',{'list':list(lst.values())})
def pdd():
    s=session(**H,Referer='https://careers.pddglobalhr.com/campus/grad')
    o,t=paged(s,'https://careers.pddglobalhr.com/api/careers/api/recruit/position/list',lambda p,n:{"page":p,"pageSize":n,"t":None},lambda j:(j['result']['list'],j['result'].get('total')),n=50); print('拼多多',len(o),t); save_raw('拼多多',{'list':o})
def oppo():
    s=session(**H,Referer='https://careers.oppo.com/')
    o,t=paged(s,'https://careers.oppo.com/openapi/position/pageNew',lambda p,n:{"pageNum":p,"pageSize":n,"positionName":"","projectList":[],"positionTypeList":[],"workCityCodeList":[],"shareId":""},lambda j:((j.get('data') or {}).get('records') or j['data'].get('list') or j['data'].get('rows'),int((j.get('data') or {}).get('total') or 0)),n=50); print('OPPO',len(o),t); save_raw('OPPO',{'list':o})
def hot(name,host,su):
    s=session(Referer=f'https://{host}/'); lst={}
    for rt in (1,12):
        p=1
        while True:
            r=req(s,'POST',f'https://{host}/wecruit/positionInfo/listPosition/{su}?iSaJAx=isAjax&request_locale=zh_CN',data={'isFrompb':'true','recruitType':rt,'pageSize':50,'currentPage':p},retries=2)
            if not r: break
            f=(r.json().get('data') or {}).get('pageForm') or {}; L=f.get('pageData') or []
            for x in L: x['_rt']=rt; lst.setdefault(x['postId'],x)
            if p>=(f.get('totalPage') or 0): break
            p+=1
    print(name,len(lst)); save_raw('hot_'+name,{'company':name,'host':host,'su':su,'list':list(lst.values())})
if __name__=='__main__':
    J=[ks,xhs,pdd,oppo,lambda:hot('华泰证券','wecruit.hotjob.cn','SU6013d14e5d83dc11e4a8ae4d'),lambda:hot('长城汽车','zhaopin.gwm.cn','SU692d3058ea11b01b6c54d0ea'),lambda:hot('TCL','wecruit.hotjob.cn','SU64893571bef57c16d356b99e'),lambda:hot('荣耀','wecruit500.hotjob.cn','SU5fb249ec44e800c1fce8567a')]
    with cf.ThreadPoolExecutor(8) as ex:
        for f in cf.as_completed([ex.submit(j) for j in J]):
            try: f.result()
            except Exception as e: print('FAIL',repr(e)[:200])
