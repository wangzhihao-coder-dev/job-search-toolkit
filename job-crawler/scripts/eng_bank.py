from common import *
def ccb():
    s=session(Referer='https://wealth.ccb.com/cn/job/plan_index.html?planType=XY'); out={}
    for pt in ('XY','SX','DX'):
        p=1;tp=None
        while True:
            r=req(s,'GET','https://wealth.ccb.com/tran/WCCMainPlatV5',params={'CCB_IBSVersion':'V5','isAjaxRequest':'true','SERVLET_NAME':'WCCMainPlatV5','TXCODE':'NHR104','keyWord':'','planType':pt,'orgId':'','planPostId':'','planId':'','PAGE_JUMP':p,'REC_IN_PAGE':100},retries=3)
            if not r: break
            try: d=json.loads(r.text.strip())
            except Exception: print(r.text[:200]); break
            k=[k for k,v in d.items() if isinstance(v,list)]; L=d[k[0]] if k else []
            for i,x in enumerate(L): x['_pt']=pt; out[(pt,p,i)]=x
            tp=int(d.get('TOTAL_PAGE') or 0)
            if p==1: print(pt,d.get('TOTAL_REC'),tp,len(L),L[:1],flush=True)
            if p>=tp or not L: break
            p+=1
    print('建行',len(out)); save_raw('建设银行',{'list':list(out.values())})
def cmbc():
    s=session(Referer='https://career.cmbc.com.cn/'); out={}
    for rid in ('campus','intern','internship','school','trainee'):
        p=1
        while True:
            r=req(s,'POST','https://career.cmbc.com.cn/portal/rest/careerrecruitment/search.view',data={'searchRecruitmentIds':rid,'view':'careerRecruitmentList','pageNo':p,'pageSize':50},retries=1)
            try: d=r.json()['data']
            except Exception: break
            for x in d['items']: x['_r']=rid; out[x.get('id') or str(x)]=x
            if p==1: print('民生',rid,len(d['items']),d.get('pageCount'))
            if p>=d.get('pageCount',0): break
            p+=1
    save_raw('民生银行',{'list':list(out.values())})
if __name__=='__main__':
    for f in (cmbc,ccb):
        try: f()
        except Exception as e: print('FAIL',f.__name__,repr(e)[:200])
