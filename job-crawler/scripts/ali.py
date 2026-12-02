from common import *
import collections
s=session(**{'Content-Type':'application/json','Referer':'https://campus-talent.alibaba.com/campus/position'})
s.get('https://campus-talent.alibaba.com/campus/position',timeout=30); t=s.cookies.get('XSRF-TOKEN')
BATCH={100000760001:'校招-2027届应届生',100000560002:'日常实习',100000560001:'研究型实习'}
lst={}
for bid in BATCH:
  for kw in KEYWORDS:
    pi=1
    while True:
        r=req(s,'POST','https://campus-talent.alibaba.com/position/search?_csrf='+t,json={"batchId":bid,"pageIndex":pi,"pageSize":50,"channel":"campus_group_official_site","language":"zh",**({"key":kw} if kw else {})})
        c=r.json()['content']; ds=c['datas'] or []
        for x in ds: x['_batch']=bid; lst.setdefault(x['id'],x)
        print(bid,kw,pi,len(ds),c.get('totalCount'))
        if len(ds)<50: break
        pi+=1
print('unique',len(lst))
save_raw('阿里巴巴',{'list':list(lst.values())})
print(collections.Counter(tuple(x.get('circleNames') or []) for x in lst.values()))
print(collections.Counter(x.get('categoryName') for x in lst.values()))
