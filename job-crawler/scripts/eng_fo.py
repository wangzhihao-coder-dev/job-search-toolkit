from common import *
import concurrent.futures as cf
from eng_wd import RE
def P(n,o,extra=''): save_raw('fo_'+n,{'company':n,'list':o}); print(n,len(o),extra,flush=True)
def amazon():
    s=session(); out={}; tot=None
    for off in range(0,1000,100):
        r=req(s,'GET','https://www.amazon.jobs/en/search.json',params={'normalized_country_code[]':'CHN','result_limit':100,'offset':off,'sort':'recent'},retries=2)
        if not r: break
        d=r.json(); tot=d.get('hits')
        for x in d['jobs']: out[x['id_icims']]=x
        if len(d['jobs'])<100: break
    P('亚马逊',[x for x in out.values() if RE.search(x['title']+' '+str(x.get('job_category'))+' '+str(x.get('business_category'))) or x.get('is_intern')],f'CN total {tot}')
def eight(n,host,dom,api='/api/apply/v2/jobs'):
    s=session(Referer=f'https://{host}/careers'); out={}; st=0; tot=None
    while st<600:
        if api.startswith('/api/pcsx'): r=req(s,'GET',f'https://{host}{api}',params={'domain':dom,'query':'','location':'China','start':st},retries=2)
        else: r=req(s,'GET',f'https://{host}{api}',params={'domain':dom,'start':st,'num':10,'location':'China','sort_by':'relevance'},retries=2)
        if not r: break
        d=r.json(); d=d.get('data') or d; L=d.get('positions') or []; tot=d.get('count')
        for x in L: out[x['id']]=x
        if not L: break
        st+=10
        if tot and st>=tot: break
    P(n,[x for x in out.values() if RE.search(x.get('name') or '')],f'CN {len(out)}/{tot}')
def apple():
    s=session(); r=req(s,'GET','https://jobs.apple.com/zh-cn/search?location=china-CHNC&team=internships-STDNT-INTRN+corporate-STDNT-CORP+apple-store-STDNT-ACR',retries=2)
    m=re.search(r'window\.__staticRouterHydrationData\s*=\s*JSON\.parse\((".*?")\);',r.text,re.S)
    d=json.loads(json.loads(m.group(1))); L=d['loaderData']['search']['searchResults']; P('苹果',L,d['loaderData']['search'].get('totalRecords'))
def bosch():
    s=session(); out={}
    for off in range(0,1500,100):
        r=req(s,'GET','https://api.smartrecruiters.com/v1/companies/BoschGroup/postings',params={'country':'cn','limit':100,'offset':off},retries=2)
        if not r: break
        d=r.json()
        for x in d['content']: out[x['id']]=x
        if len(d['content'])<100: break
    L=[x for x in out.values() if RE.search(x['name']) or re.search('intern|实习',str(x.get('typeOfEmployment')),re.I)]
    for x in L[:400]:
        r=req(s,'GET',f"https://api.smartrecruiters.com/v1/companies/BoschGroup/postings/{x['id']}",retries=1)
        if r: x['_d']=r.json()
    P('博世',L,f'CN {len(out)}')
def sr(n,c):
    s=session(); out={}
    for off in range(0,1500,100):
        r=req(s,'GET',f'https://api.smartrecruiters.com/v1/companies/{c}/postings',params={'country':'cn','limit':100,'offset':off},retries=1)
        if not r: break
        d=r.json(); 
        for x in d.get('content',[]): out[x['id']]=x
        if len(d.get('content',[]))<100: break
    P(n,[x for x in out.values() if RE.search(x['name']) or re.search('intern',str(x.get('typeOfEmployment')),re.I)],f'CN {len(out)}')
def oracle(n,host,site):
    s=session(); out={}; tot=None
    for off in range(0,500,25):
        r=req(s,'GET',f'https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions',params={'onlyData':'true','expand':'requisitionList.secondaryLocations','finder':f'findReqs;siteNumber={site},facetsList=LOCATIONS,limit=25,offset={off},keyword=China intern'},retries=1)
        if not r: break
        it=r.json()['items'][0]; L=it.get('requisitionList') or []; tot=it.get('TotalJobsCount')
        for x in L: out[x['Id']]=x
        if len(L)<25: break
    P(n,[x for x in out.values() if RE.search(x['Title']) and re.search('China|Shanghai|Beijing|Shenzhen|Guangzhou',x.get('PrimaryLocation') or '')],f'kw {len(out)}/{tot}')
J=[amazon,apple,bosch,lambda:eight('微软','apply.careers.microsoft.com','microsoft.com','/api/pcsx/search'),lambda:eight('高通','careers.qualcomm.com','qualcomm.com'),lambda:eight('高通','careers.qualcomm.com','qualcomm.com','/api/pcsx/search'),lambda:oracle('摩根大通','jpmc.fa.oraclecloud.com','CX_1001'),lambda:sr('法雷奥','Valeo'),lambda:sr('Visa','Visa'),lambda:sr('迪卡侬','Decathlon'),lambda:sr('欧莱雅','LOreal'),lambda:sr('施华洛世奇','Swarovski'),lambda:sr('艾伯维','AbbVie'),lambda:sr('西部数据','WesternDigital'),lambda:sr('ServiceNow','ServiceNow')]
with cf.ThreadPoolExecutor(8) as ex:
    for f in cf.as_completed([ex.submit(j) for j in J]):
        try: f.result()
        except Exception as e: print('FAIL',repr(e)[:160],flush=True)
