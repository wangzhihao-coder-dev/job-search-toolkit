from common import *
import concurrent.futures as cf
TEN={'360':'360campus','中金公司':'cicc','中国人寿':'chinalife','中国人保':'picc','招商局集团':'cmhk','长安汽车':'changan','奇瑞汽车':'chery','中信建投':'csc108','国信证券':'guosen','银河航天':'galaxy','中国银河证券':'chinastock','中国太平':'cntaiping','中国再保险':'chinare','上海农商银行':'shrcb','中国交建':'ccccltd','中核集团':'cnnc','北汽集团':'baicgroup','上汽大通':'saicmaxus','零跑汽车':'leapmotor','江铃汽车':'jmc','潍柴集团':'weichai','三一集团':'sany','国轩高科':'gotion','蜂巢能源':'svolt','大华股份':'dahua','中科曙光':'sugon','新华三':'h3c','传音控股':'transsion','科大讯飞':'iflytek','启明星辰':'venustech','沃尔玛中国':'walmart','H&M中国':'hm','优衣库':'uniqlo','贝壳':'ke','迈瑞医疗':'mindray','药明康德':'wuxiapptec','联影医疗':'united-imaging','蒙牛':'mengniu','青岛啤酒':'tsingtao','浙商证券':'zszq'}
def run(it):
    name,t=it; s=session(**{'Content-Type':'application/json','Referer':f'https://{t}.zhiye.com/'}); U=f'https://{t}.zhiye.com/api/Jobad/GetJobAdPageList'
    def pages(cat):
        out=[];pi=0;cnt=None
        while True:
            r=req(s,'POST',U,json={"PageIndex":pi,"PageSize":100,"Category":cat,"KeyWords":"","SpecialType":0,"PortalId":"","DisplayFields":["Category","Kind","LocId","Org","ClassificationOne","ClassificationTwo"]})
            if not r: break
            j=r.json(); L=j.get('Data') or []; cnt=j.get('Count'); out+=L; pi+=1
            if not L or len(out)>=(cnt or 0) or pi>80: break
        return out,cnt
    lst={};cs=[]
    for c in (['2'],['3']):
        o,n=pages(c); cs.append((len(o),n)); [lst.setdefault(x['Id'],x) for x in o]
    def cnt(c):
        r=req(s,'POST',U,json={"PageIndex":0,"PageSize":1,"Category":c,"KeyWords":"","SpecialType":0,"PortalId":"","DisplayFields":[]}); return r.json().get('Count') or 0 if r else 0
    a,b=cnt([]),cnt(['1'])
    if a>b+sum(n or 0 for _,n in cs):
        o,_=pages([]); k=len(lst)
        for x in o:
            if x.get('CategoryId')!='1' and not re.search('社会|社招',x.get('Category') or ''): lst.setdefault(x['Id'],x)
        cs.append(('other',len(lst)-k,set(x.get('Category') for x in o)))
    save_raw('zhiye_'+name,{'tenant':t,'list':list(lst.values())}); return name,cs,len(lst)
if __name__=='__main__':
    L=[i for i in TEN.items() if len(sys.argv)<2 or i[0] in sys.argv[1:]]
    with cf.ThreadPoolExecutor(5) as ex:
        for f in cf.as_completed([ex.submit(run,i) for i in L]):
            try: print(*f.result(),flush=True)
            except Exception as e: print('FAIL',repr(e)[:200])
