from common import *
import concurrent.futures as cf
def hw():
    s=session(**{'Content-Type':'application/json','Referer':'https://career.huawei.com/','Origin':'https://career.huawei.com'}); lst={}
    for rt in ('FRESH_GRADUATE','INTERN','INTERNS','INTERNSHIP','CAMP',None):
        p=1
        while True:
            b={"curPage":p,"pageSize":50,"jobType":"CR"}
            if rt: b["recruitmentType"]=[rt]
            r=req(s,'POST','https://apigw-dgg-b0.huawei.com/api/apig/channelhw/recruitmentPosition/pub/getJobPage?X-HW-ID=app_000000035886',json=b,retries=1)
            try: d=r.json()['data']
            except Exception: print('hw',rt,r and r.text[:150]); break
            L=d.get('result') or d.get('list') or d.get('records') or []; pv=d.get('pageVO') or d
            for x in L: lst.setdefault(x.get('jobId') or x.get('id') or str(x)[:80],{**x,'_rt':rt})
            if not L or len(L)<50: break
            p+=1
        print('华为',rt,len(lst),{k:v for k,v in (d or {}).items() if k not in('result','list','records')} if 'd' in dir() else '')
    if lst: print({k:str(v)[:60] for k,v in next(iter(lst.values())).items()})
    save_raw('华为',{'list':list(lst.values())})
def hik():
    s=session(Referer='https://campushr.hikvision.com/school'); lst={}
    for jn in ('%E5%BA%94%E5%B1%8A%E7%94%9F','%E5%AE%9E%E4%B9%A0%E7%94%9F'):
        p=1
        while True:
            r=s.post('https://campushr.hikvision.com/api/search/crsPositionSearch/getPositionByQuery',data=f'batchId=&postAdSnList=&interviewMethodList=&keyWord=&jobNature={jn}&pageNum={p}&pageSize=10',headers={'Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'},timeout=30); time.sleep(.7)
            d=r.json().get('data') or {}; L=d.get('list') or []
            for x in L: x['_jn']='校招' if 'BA%94' in jn else '实习'; lst.setdefault(x['id'],x)
            if not L or p*10>=d.get('total',0): break
            p+=1
        print('海康',jn,d.get('total'))
    save_raw('海康威视',{'list':list(lst.values())}); print({k:str(v)[:50] for k,v in next(iter(lst.values())).items() if v})
def midea():
    s=session(**{'Content-Type':'application/json','Referer':'https://careers.midea.com/schoolOut/post'}); out={}
    pj=s.get('https://careers.midea.com/backend/school/position/common/project/list?status=1&projectTypes=1,2,9,5&employementCategories=1,4').json()['data']
    for x in pj:
        p=1
        while True:
            r=req(s,'POST','https://careers.midea.com/backend/school/position/common/position/list',json={"keyword":None,"superiorIds":[],"recruitCategoryIds":[],"workPlaceCodes":[],"projectRuleId":x['projectRuleId'],"pageIndex":p,"pageSize":20},retries=2)
            d=(r.json().get('data') if r else None) or {}; L=d.get('data') or []
            for y in L: y['_proj']=x['projectRuleName']; out[y['projectPositionId']]=y
            if len(L)<20: break
            p+=1
        print('美的',x['projectRuleName'],{k:v for k,v in d.items() if k!='data'},len(out))
    save_raw('美的集团',{'list':list(out.values())}); print({k:str(v)[:60] for k,v in next(iter(out.values())).items() if v})
K='中国石油 中国石化 中国海油 国家电网 南方电网 中国华能 中国大唐 中国华电 国家电投 中国三峡 国家能源 中国电信 中国联通 中国移动 中国卫通 中国电子 中国电科 一汽 东风汽车 中国一重 国机集团 哈电 东方电气 鞍钢 宝武 中国铝业 中国远洋海运 中国航空集团 中国国际航空 东方航空 南方航空 中国中化 中粮 中国五矿 中国通用技术 中国建筑 中储粮 国投 招商局 华润 中国旅游集团 中国商飞 中国节能 中国诚通 中国中煤 中国化学 中国盐业 中国建材 中国有色 中国中铁 中国铁建 中国交通建设 中国信科 中国农业发展集团 中国林业 国药 保利 中国建设科技 中国冶金地质 中国民航信息 中国航油 中国电建 中国能建 中国黄金 中国广核 中核 中国航天科技 中国航天科工 中国航空工业 中国航发 中国船舶 兵器工业 兵器装备 中国电气装备 中国物流集团 中国安能 中国雅江 中国资环 中国稀土 中国星网 中国数联物流 中国烟草 中国邮政 国铁 中国铁路 中国铁塔 中央汇金 中国银联 中国结算 中国信托 国新 中国融通 农业银行 工商银行 建设银行 中国银行 交通银行 邮储银行 国家开发银行 进出口银行 农业发展银行 中信 光大 民生银行 浦发银行 兴业银行 华夏银行 广发银行 浙商银行 渤海银行 恒丰银行 北京银行 上海银行 江苏银行 南京银行 杭州银行 宁波银行 农商银行 中国人寿 中国人保 中国太平 太平洋保险 新华保险 中国信保 证券 中车 中国华录 中国煤科 中国钢研 矿冶 有研 南光 中国检验认证 中国电力建设 汽车 上汽 广汽 北汽 京东方 首钢 京能 申能 上港 国泰海通 深圳地铁 深投控 越秀 广州地铁 山东高速 海信 茅台 五粮液 中国中检 海康 数据 算法 人工智能 软件 信息技术 金融科技'.split()
GEN={'数据','算法','人工智能','软件','信息技术','金融科技','证券','汽车'}
def gp():
    s=session(**{'Content-Type':'application/json','Origin':'https://www.iguopin.com','Referer':'https://www.iguopin.com/job'}); lst={}; done={}
    U='https://gp-api.iguopin.com/api/jobs/v1/list'
    cat=s.post('https://gp-api.iguopin.com/api/base/category/v1/by-alias',json={"alias":["job_nature"]},timeout=30).json()['data']['job_nature']; print([(c['value'],c['label']) for c in cat])
    nat=[c['value'] for c in cat if re.search('校招|实习|校园',c['label'])]
    def pull(extra,tag):
        for n in nat:
            p=1;tot=None
            while True:
                r=req(s,'POST',U,json={"page":p,"page_size":100,"nature":[n],**extra},retries=2)
                d=(r.json().get('data') if r else None) or {}; L=d.get('list') or []; tot=d.get('total')
                for x in L: lst.setdefault(x['job_id'],x)
                hit=sum(1 for x in L if tag in x['company_name']); gen=tag in GEN
                if len(L)<100 or p>=20 or (gen and p>=6) or (not gen and hit<3): break
                p+=1
            done[(tag,n)]=tot
    for k in K:
        pull({"keyword":k},k); print(k,[v for (a,b),v in done.items() if a==k],len(lst),flush=True)
        if len(lst)%7==0: save_raw('国聘',{'list':list(lst.values())})
    save_raw('国聘',{'list':list(lst.values()),'done':{str(k):v for k,v in done.items()}})
if __name__=='__main__':
    for f in (midea,) if len(sys.argv)<2 else (gp,):
        try: f()
        except Exception as e: print('FAIL',f.__name__,repr(e)[:200])
