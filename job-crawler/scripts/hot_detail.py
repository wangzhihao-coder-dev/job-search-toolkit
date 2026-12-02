from common import *
import glob,concurrent.futures as cf
def one(f):
    d=json.load(open(f,encoding='utf-8')); s=session(Referer=f"https://{d['host']}/")
    for x in d['list']:
        r=req(s,'POST',f"https://{d['host']}/wecruit/positionInfo/listPositionDetail/{d['su']}?iSaJAx=isAjax&request_locale=zh_CN",data={'postId':x['postId'],'recruitType':x['_rt']},retries=1)
        try: x['_d']=r.json()['data']
        except Exception: pass
    json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False); print(f[-20:],sum(1 for x in d['list'] if x.get('_d')),len(d['list']),flush=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one,[f for f in glob.glob(os.path.join(RAW,'hot_*.json')) if not sys.argv[1:] or sys.argv[1] in f]))
