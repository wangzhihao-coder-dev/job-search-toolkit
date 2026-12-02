from common import *
s=session(Referer='https://job.chinatelecom.com.cn/wt/TELE/web/index'); B='https://job.chinatelecom.com.cn/wt/'
out={}
for rt in (1,12,3):
    r=req(s,'GET',B+'web/platform/mvc/officialWeb/getShowRecruitOrg',params={'corpCode':'TELE','recruitType':rt},retries=1)
    orgs=(r.json().get('data') if r else None) or []
    print(rt,len(orgs))
    for o in orgs:
        i=1
        while True:
            r=req(s,'POST',B+'TELE/web/mode400/position/list',data=dict(rowSize=50,rowIndex=i,recruitType=rt,org=o['uniqueKey'],postName='',workPlace='',jobCategory='',recruitProject='',keyWord=''),retries=2)
            try: d=r.json()['data']; L=d['details'] or []
            except Exception: break
            for x in L: x['_org']=o['cnName']; x['_rt']=rt; out[x['PostId']]=x
            if len(L)<50: break
            i+=1
    print(rt,len(out),flush=True)
save_raw('中国电信',{'list':list(out.values())})
for k,x in out.items():
    r=req(s,'POST',B+'TELE/web/mode400/position/detail',data=dict(postId=k,recruitType=x['_rt']),retries=1)
    try: x['_d']=r.json()['data']
    except Exception: pass
save_raw('中国电信',{'list':list(out.values())}); print('DONE',len(out))
