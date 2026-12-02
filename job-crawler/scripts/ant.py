from common import *
import collections
s=session(**{'Content-Type':'application/json','Referer':'https://talent.antgroup.com/','Origin':'https://talent.antgroup.com'})
ct='bigfish_ctoken_1afjhabc12'; s.cookies.set('ctoken',ct,domain='.antgroup.com')
U='https://hrcareersweb.antgroup.com/api/campus/position/search?ctoken='+ct
lst={}
for kw in KEYWORDS:
    pi=1
    while True:
        body={"channel":"campus_group_official_site","language":"zh","pageIndex":pi,"pageSize":30}
        if kw: body['key']=kw
        r=req(s,'POST',U,json=body); d=r.json(); c=d.get('content') or []
        if pi==1: print({k:v for k,v in d.items() if k!='content'})
        for x in c: lst.setdefault(x['id'],x)
        print(kw,pi,len(c))
        if len(c)<30 or pi>60: break
        pi+=1
print('unique',len(lst))
print(collections.Counter((x.get('batchName'),x.get('batchType')) for x in lst.values()))
print(collections.Counter(x.get('categoryName') for x in lst.values()))
save_raw('蚂蚁集团',{'list':list(lst.values())})
