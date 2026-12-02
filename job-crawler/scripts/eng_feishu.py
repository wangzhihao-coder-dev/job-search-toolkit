from common import *
import urllib.parse,concurrent.futures as cf
TEN=[('蔚来','nio','campus'),('蔚来','nio','intern'),('小鹏汽车','xiaopeng','campus'),('小鹏汽车','xiaopeng','index'),('理想汽车','li','index'),('MiniMax','vrfi1sk8a0','index'),('小米集团','xiaomi.jobs.f.mioffice.cn','campus'),('小米集团','xiaomi.jobs.f.mioffice.cn','internship'),('Momenta','momenta','campus'),('Momenta','momenta','intern'),('叠纸游戏','papergames','campus'),('拓竹科技','bambulab','campus'),('得物','poizon','index'),('零一万物','01ai','index')]
def run(i):
    name,t,wp=i; host=t if '.' in t else t+'.jobs.feishu.cn'
    s=session(**{'Content-Type':'application/json','Referer':f'https://{host}/{wp}','Origin':f'https://{host}','portal-channel':'saas-career','portal-platform':'pc','website-path':wp,'accept-language':'zh-CN'})
    s.post(f'https://{host}/api/v1/csrf/token',json={"portal_entrance":1},timeout=30); s.headers['x-csrf-token']=urllib.parse.unquote(s.cookies.get('atsx-csrf-token') or '')
    lst={};off=0
    while True:
        r=req(s,'POST',f'https://{host}/api/v1/search/job/posts',json={"keyword":"","limit":100,"offset":off,"job_category_id_list":[],"tag_id_list":[],"location_code_list":[],"subject_id_list":[],"recruitment_id_list":[],"portal_type":6,"job_function_id_list":[],"storefront_id_list":[],"portal_entrance":1})
        d=(r.json().get('data') if r else None) or {}; L=d.get('job_post_list') or []
        for x in L: lst.setdefault(x['id'],x)
        off+=len(L)
        if not L or off>=d.get('count',0): break
    save_raw(f'feishu_{name}_{wp}',{'host':host,'path':wp,'company':name,'list':list(lst.values())}); return name,wp,len(lst),d.get('count')
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(run,i) for i in TEN]):
            try: print(*f.result(),flush=True)
            except Exception as e: print('FAIL',repr(e)[:200])
