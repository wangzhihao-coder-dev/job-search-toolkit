from common import *
import concurrent.futures as cf
T=[('英伟达','nvidia.wd5','NVIDIAExternalCareerSite'),('英特尔','intel.wd1','External'),('花旗','citi.wd5','2'),('贝莱德','blackrock.wd1','BlackRock_Professional'),('摩根士丹利','ms.wd5','External'),('普华永道(校招)','pwc.wd3','Global_Campus_Careers'),('普华永道(经验站点)','pwc.wd3','Global_Experienced_Careers'),('万事达','mastercard.wd1','CorporateCareers'),('Adobe','adobe.wd5','external_experienced'),('Salesforce','salesforce.wd12','External_Career_Site'),('惠普','hp.wd5','ExternalCareerSite'),('思科','cisco.wd5','Cisco_Careers'),('赛诺菲','sanofi.wd3','SanofiCareers'),('诺华','novartis.wd3','Novartis_Careers'),('罗氏','roche.wd3','roche-ext'),('辉瑞','pfizer.wd1','PfizerCareers'),('阿斯利康','astrazeneca.wd3','Careers'),('GSK','gsk.wd5','GSKCareers'),('雅培','abbott.wd5','abbottcareers'),('美敦力','medtronic.wd1','MedtronicCareers'),('强生','jj.wd5','JJ'),('GE医疗','gehc.wd5','GEHC_ExternalSite'),('飞利浦','philips.wd3','jobs-and-careers'),('3M','3m.wd1','Search'),('埃森哲','accenture.wd103','AccentureCareers'),('玛氏','mars.wd3','External'),('卡特彼勒','cat.wd5','CaterpillarCareers'),('耐克','nike.wd1','nke'),('德意志银行','db.wd3','DBWebsite'),('道富','statestreet.wd1','Global'),('富达','fil.wd3','001'),('友邦','aia.wd3','External'),('美光','micron.wd1','External'),('ADI','analogdevices.wd1','External'),('KLA','kla.wd1','Search'),('陶氏','dow.wd1','ExternalCareers'),('PayPal','paypal.wd1','jobs'),('Cadence','cadence.wd1','External_Careers'),('Marvell','marvell.wd1','MarvellCareers'),('博通','broadcom.wd1','External_Career'),('安波福','aptiv.wd5','APTIV_CAREERS'),('麦格纳','magna.wd3','Magna'),('壳牌','shell.wd3','ShellCareers')]
RE=re.compile(r'\bintern\b|interns|internship|graduate|campus|student|trainee|early career|new grad|co-?op\b|apprentice|实习|校招|校园|管培|应届|培训生|储备|2027|2028|\b27届|\bassociate trainee|working student',re.I)
CN=re.compile(r'china|mainland|中国|shanghai|beijing|shenzhen|guangzhou|suzhou|hangzhou|chengdu|wuxi|dalian|tianjin|wuhan|nanjing|xi.?an|hong kong',re.I)
def run(it):
    name,h,site=it; host=h+'.myworkdayjobs.com'; tn=h.split('.')[0]; s=session(**{'Content-Type':'application/json','Accept-Language':'en-US'}); U=f'https://{host}/wday/cxs/{tn}/{site}/jobs'
    r=req(s,'POST',U,json={"appliedFacets":{},"limit":20,"offset":0,"searchText":""}); j=r.json()
    hits=[]
    def walk(fs):
        for f in fs or []:
            if 'facetParameter' in f:
                for v in f.get('values') or []:
                    if 'facetParameter' in v: walk([v])
                    elif v.get('id') and re.match(r"(china|mainland china|china mainland|china, people.?s republic.*|people.?s republic of china|中国.*|chn)$",(v.get('descriptor') or '').strip(),re.I): hits.append((f['facetParameter'],v['id'],v['descriptor'],v.get('count')))
    walk(j.get('facets'))
    af={}
    for p in ('locationCountry','locationHierarchy1','Location_Country','Country','country'): 
        ids=[x[1] for x in hits if x[0]==p]
        if ids: af={p:ids}; break
    if not af and hits: af={hits[0][0]:[hits[0][1]]}
    lst={}
    def page(body):
        off=0;tot=None
        while True:
            r=req(s,'POST',U,json={**body,"limit":20,"offset":off},retries=2)
            if not r: break
            d=r.json(); L=d.get('jobPostings') or []; tot=d.get('total') or tot
            for x in L: lst.setdefault(x.get('externalPath'),x)
            off+=20
            if not L or off>=(tot or 0) or off>=2000: break
        return tot
    if af: tot=page({"appliedFacets":af,"searchText":""}); mode='country'
    else: 
        tot=page({"appliedFacets":{},"searchText":"China intern"}); page({"appliedFacets":{},"searchText":"China graduate campus"}); mode='kw'
        for k in list(lst):
            if not CN.search((lst[k].get('locationsText') or '')+(k or '')): del lst[k]
    out=[x for x in lst.values() if x.get('title') and RE.search(x['title'])] if 'Campus' not in site else list(lst.values())
    for x in out:
        r=req(s,'GET',f'https://{host}/wday/cxs/{tn}/{site}{x["externalPath"]}',retries=2)
        if r:
            p=r.json().get('jobPostingInfo') or {}; x['_d']={k:p.get(k) for k in ('jobDescription','location','additionalLocations','timeType','startDate','externalUrl','country')}
    save_raw('wd_'+name,{'company':name,'host':host,'site':site,'all_china':len(lst),'list':out}); return name,mode,af and hits[0][2],tot,len(lst),'保留',len(out)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(8) as ex:
        for f in cf.as_completed([ex.submit(run,i) for i in T]):
            try: print(*f.result(),flush=True)
            except Exception as e: print('FAIL',repr(e)[:150],flush=True)
