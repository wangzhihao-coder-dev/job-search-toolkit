from common import *
import collections
s=session(**{'Content-Type':'application/json','Referer':'https://campus.jd.com/'})
pj=req(s,'GET','https://campus.jd.com/api/wx/position/getProjectList').json()['body']['projectList']
for p in pj: print(p['type'],p['code'],[g['name']+':'+str([m['id'] for m in g['planMapList']]) for g in p['groupList']])
lst={}
for p in pj:
    code=p['code']; pi=0
    while True:
        r=req(s,'POST',f'https://campus.jd.com/api/wx/position/page?type={code}',json={"pageSize":50,"pageIndex":pi,"parameter":{"positionName":"","planIdList":[],"jobDirectionCodeList":[],"workCityCodeList":[],"positionDeptList":[]}})
        b=r.json()['body']; it=b.get('items') or []
        for x in it: x['_type']=code; x['_typeName']=p['type']; lst.setdefault(x['publishId'],x)
        print(code,pi,len(it),b.get('totalNumber'))
        if len(it)<50: break
        pi+=1
print('unique',len(lst)); x=next(iter(lst.values())); print({k:(str(v)[:60]) for k,v in x.items()})
print(collections.Counter((x['_type'],x.get('jobDirection')) for x in lst.values()))
save_raw('京东',{'projects':pj,'list':list(lst.values())})
