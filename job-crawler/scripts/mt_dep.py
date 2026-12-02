from common import *
d=json.load(open(os.path.join(RAW,'美团.json'),encoding='utf-8'))
s=session(**{'Content-Type':'application/json','Referer':'https://zhaopin.meituan.com/web/campus','X-Requested-With':'XMLHttpRequest','Origin':'https://zhaopin.meituan.com'}); s.get('https://zhaopin.meituan.com/web/campus')
for x in d['list']:
    i=x['jobUnionId']
    if not d['details'].get(i):
        r=req(s,'POST','https://zhaopin.meituan.com/api/official/job/getJobDetail',json={"jobUnionId":i,"jobShareType":"1"},retries=2)
        d['details'][i]=r.json().get('data') if r else None
save_raw('美团',d); print('mt',len(d['details']))
# city codes
s=session(**{'Content-Type':'application/json'}); j=s.get('https://gp-api.iguopin.com/api/base/districts/v1/tree',timeout=60).json()['data']; m={}
def w(L):
    for x in L: m[x['value']]=x['label']; w(x.get('children') or [])
w(j); json.dump(m,open(os.path.join(RAW,'_district.json'),'w',encoding='utf-8'),ensure_ascii=False); print(len(m),m.get('511500'))
