from common import *
s=session(**{'Content-Type':'application/json','Referer':'https://job.byd.com/portal/pc/','Origin':'https://job.byd.com'})
B='https://job.byd.com/portal/api/portal-api/schoolPortal/'; out={}
for name,cn,ab,dg in (('应届生','008501','',''),('博士生','008501','','00109'),('实习生','008502','',''),('外派专项','008501','00111','')):
    p=1
    while True:
        r=req(s,'POST',B+'queryPositionList',json={"topicCode":"","batch":"2027","campusNature":cn,"abroad":ab,"degree":dg,"jobType":[],"researchDirection":[],"workPlace":[],"keywords":"","pageSize":50,"pageIndex":p})
        j=r.json(); L=j.get('data') or []
        for x in L: out.setdefault(x['id'],{**x,'_e':[]})['_e'].append(name)
        tp=(j.get('page') or {}).get('totalPage',0)
        if p==1: print(name,j.get('page'))
        if p>=tp or not L: break
        p+=1
print(len(out)); save_raw('比亚迪',{'list':list(out.values())})
for i,x in out.items():
    r=req(s,'GET',B+f'queryPosition?id={i}&abroad=&degree=',retries=2)
    x['_d']=r.json().get('data') if r else None
save_raw('比亚迪',{'list':list(out.values())}); print('detail',sum(bool(x.get('_d')) for x in out.values()),sum(len((x.get('_d') or {}).get('positionInfoList') or []) for x in out.values()))
