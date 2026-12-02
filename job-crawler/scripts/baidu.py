from common import *
import collections
s=session(Referer='https://talent.baidu.com/jobs/list')
lst={}
for rt in ['GRADUATE','INTERN']:
  for kw in KEYWORDS:
    pg=1
    while True:
        r=req(s,'POST','https://talent.baidu.com/httservice/getPostListNew',data={'recruitType':rt,'pageSize':20,'keyWord':kw,'curPage':pg,'projectType':''})
        d=r.json()['data']; L=d.get('list') or []
        for x in L: x['_rt']=rt; lst.setdefault(x['postId'],x)
        print(rt,kw,pg,len(L),d.get('total'))
        if len(L)<20: break
        pg+=1
print('unique',len(lst))
print(collections.Counter((x['_rt'],x.get('projectType')) for x in lst.values()))
print(collections.Counter(x.get('postType') for x in lst.values()))
save_raw('百度',{'list':list(lst.values())})
