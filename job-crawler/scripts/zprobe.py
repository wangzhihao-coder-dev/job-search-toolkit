from common import *
import concurrent.futures as cf
T='''hxb hxbank citics csc csc108 gtja gtht haitong cgws swhysc gf gfsecurities cms cmschina guosen essence sdicsc dfzq orientsec xyzq ebscn galaxy chinastock ctsec zheshang stocke cicc citicpub citic cicbc ccbft cpic cpicp taiping cntaiping taikang tk newchinalife nci sinosure chinare epicc sunshine ygbx
cgb cgbchina cebbank ceb cib spdb spdbank cmbc bosc bankofshanghai bankofbeijing bob nbcb jsbank njcb hzbank czbank hfbank cbhb webank mybank bsb cqrcb shrcb bjrcb gzcb czb
crrc comac cofco crc crland crpower crbank sinopharm cnbm sinochem chinalco minmetals cccc ccccltd cscec cscec8b crcc crec crecg powerchina ceec cgn cgnpc cnnc spic chd cdt ctg ctgpc chng cecep cec cetc casic casc avic aecc norinco csgc cssc faw dongfeng dfmc baic baicgroup saic saicmotor saicmaxus saicgm sgmw gac gacgroup gacaion gwm byd geely geelyauto zeekr lynkco leapmotor lixiang voyah seres aito hozon changan deepal avatr jac jmc foton sinotruk weichai yutong xcmg sany zoomlion catl calb eve gotion sunwoda svolt hesai robosense
midea gree haier hisense tcl skyworth changhong boe csot visionox tianma goertek luxshare lens ofilm sunny hikvision dahua uniview lenovo inspur sugon h3c zte fiberhome honor oppo vivo transsion dji xiaomi sensetime megvii iflytek cloudwalk hundsun kingsoft yonyou kingdee sangfor qianxin nsfocus venustech 360 360campus
bosch vw vwgroup vgc volkswagen bmw benz mercedes audi faw-vw fawvw saicvw csvw gm toyota honda nissan dfl continental zf schaeffler valeo aptiv siemens schneider abb ge philips basf bayer unilever pg loreal nestle mars danone pepsico cocacola lvmh nike adidas starbucks mcd kfc yum yumchina walmart ikea hm decathlon uniqlo fastretailing pwc deloitte ey kpmg bdo
sf sfexpress zto yto sto cainiao jdl vanke longfor crl countrygarden poly wanda mihoyo netease ctrip trip vip vipshop suning gome dewu poizon zhihu weibo sina sohu iqiyi youku mango kugou yy huya douyu bilibili kuaishou ximalaya lizhi beike ke anjuke 58 tongcheng ly qunar meituan didi
mindray wuxiapptec wuxi hengrui beigene innovent fosun sanofi pfizer roche novartis astrazeneca msd jnj medtronic abbott gehealthcare united-imaging uih
cofcocoaxing mengniu yili nongfu moutai wuliangye tsingtao feihe haidilao wahaha'''.split()
def f(t):
    for i in range(2):
        try:
            r=requests.get(f'https://{t}.zhiye.com/',headers={'User-Agent':UA},timeout=20,allow_redirects=True)
            m=re.search(r'<title>(.*?)</title>',r.text,re.S); r.encoding='utf-8'; m=re.search(r'<title>(.*?)</title>',r.text,re.S)
            ti=m.group(1).strip() if m else ''
            if '404' in r.url or 'Not Found' in ti: return None
            o=[]
            for c in ('2','3'):
                q=requests.post(f'https://{t}.zhiye.com/api/Jobad/GetJobAdPageList',headers={'User-Agent':UA},json={"PageIndex":0,"PageSize":1,"Category":[c],"KeyWords":"","SpecialType":0,"PortalId":"","DisplayFields":["Org"]},timeout=20)
                try: o.append(q.json().get('Count'))
                except Exception: o.append('x%s'%q.status_code)
            return t,ti,o
        except Exception as e: err=str(e)[:50]
    return t,'ERR',err
with cf.ThreadPoolExecutor(8) as ex:
    for x in ex.map(f,dict.fromkeys(T)):
        if x: print(*x,flush=True)
