from common import *
import collections
s=session(**{'Content-Type':'application/json','Referer':'https://zhaopin.meituan.com/web/campus','X-Requested-With':'XMLHttpRequest','Origin':'https://zhaopin.meituan.com'})
s.get('https://zhaopin.meituan.com/web/campus',timeout=30)
lst={}
for kw in KEYWORDS:
    pn=1
    while True:
        b={"page":{"pageNo":pn,"pageSize":50},"jobShareType":"1","keywords":kw,"cityList":[],"department":[],"jfJgList":[],"jobType":[{"code":"1","subCode":[]},{"code":"2","subCode":[]}],"typeCode":[],"specialCode":[]}
        r=req(s,'POST','https://zhaopin.meituan.com/api/official/job/getJobList',json=b); d=r.json().get('data') or {}
        L=d.get('list') or []
        for x in L: lst.setdefault(x['jobUnionId'],x)
        if pn==1: print(kw,d.get('page'))
        if len(L)<50: break
        pn+=1
print('unique',len(lst))
print(collections.Counter((x.get('jobType'),x.get('jobSpecialCode')) for x in lst.values()))
print(collections.Counter(x.get('jobFamily') for x in lst.values()))
# detail for keyword-relevant tech
det={}
for jid,x in lst.items():
    if x.get('jobFamily')=='技术类' and (title_kw(x['name']) or KW_RE.search((x.get('jobDuty') or '')+(x.get('jobRequirement') or ''))):
        r=req(s,'POST','https://zhaopin.meituan.com/api/official/job/getJobDetail',json={"jobUnionId":jid,"jobShareType":"1"})
        det[jid]=(r.json().get('data') if r else None)
print('details',len(det))
save_raw('美团',{'list':list(lst.values()),'details':det})
