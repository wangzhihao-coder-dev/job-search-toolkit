from common import *
import urllib.parse,concurrent.futures as cf
T='nio xiaopeng li zhipu-ai vrfi1sk8a0 xiaomi.jobs.f.mioffice.cn momenta agibot unitree stepfun anker insta360 lilith roborock dreame galbot xpeng deeproute ponyai pony horizon horizonrobotics moonshot baichuan 01ai minimax geely leapmotor hypergryph papergames kuro miracleplus trip smzdm genki yuanqisenlin heytea luckin popmart mixue hesai zeekr seres aito avatr voyah black-sesame unisoc biren moorethreads cambricon enflame metax bambulab cider shein sheinglobal tcl zelos rokid pingcap deepseek dianping poizon dewu tuhu keep zhihu doubao lalamove ele huolala manbang ke lixiang deepal'.split()
def f(t):
    host=t if '.' in t else t+'.jobs.feishu.cn'
    try:
        s=session(**{'Content-Type':'application/json','Referer':f'https://{host}/campus','Origin':f'https://{host}','portal-channel':'saas-career','portal-platform':'pc','website-path':'campus','accept-language':'zh-CN'})
        s.post(f'https://{host}/api/v1/csrf/token',json={"portal_entrance":1},timeout=25)
        s.headers['x-csrf-token']=urllib.parse.unquote(s.cookies.get('atsx-csrf-token') or '')
        o=[]
        for wp in ('campus','index','intern','internship'):
            s.headers['website-path']=wp
            r=s.post(f'https://{host}/api/v1/search/job/posts',json={"keyword":"","limit":10,"offset":0,"job_category_id_list":[],"tag_id_list":[],"location_code_list":[],"subject_id_list":[],"recruitment_id_list":[],"portal_type":6,"job_function_id_list":[],"storefront_id_list":[],"portal_entrance":1},timeout=25)
            try: j=r.json(); o.append((wp,j.get('code'),(j.get('data') or {}).get('count'),[ (x['title'],(x.get('recruit_type') or {}).get('name')) for x in ((j.get('data') or {}).get('job_post_list') or [])[:2]]))
            except Exception: o.append((wp,r.status_code,r.text[:60]))
        return t,o
    except Exception as e: return t,str(e)[:80]
with cf.ThreadPoolExecutor(6) as ex:
    for t,o in ex.map(f,T): print(t,o,flush=True)
