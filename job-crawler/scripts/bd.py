from common import *
import urllib.parse, collections
s=session(**{'Content-Type':'application/json','Referer':'https://jobs.bytedance.com/campus/position','Origin':'https://jobs.bytedance.com','portal-channel':'campus','portal-platform':'pc','website-path':'campus','accept-language':'zh-CN'})
s.post('https://jobs.bytedance.com/api/v1/csrf/token',json={"portal_entrance":1})
s.headers['x-csrf-token']=urllib.parse.unquote(s.cookies.get('atsx-csrf-token') or '')
lst={}
for kw in KEYWORDS:
    off=0
    while True:
        b={"keyword":kw,"limit":100,"offset":off,"job_category_id_list":[],"tag_id_list":[],"location_code_list":[],"subject_id_list":[],"recruitment_id_list":[],"portal_type":3,"job_function_id_list":[],"storefront_id_list":[],"portal_entrance":1}
        r=req(s,'POST','https://jobs.bytedance.com/api/v1/search/job/posts',json=b); d=r.json()['data']
        pl=d.get('job_post_list') or []
        for x in pl: lst.setdefault(x['id'],x)
        print(kw,off,len(pl),d.get('count'))
        off+=len(pl)
        if not pl or off>=d.get('count',0): break
print('unique',len(lst))
print(collections.Counter((x.get('job_subject') or {}).get('name',{}).get('zh_cn') for x in lst.values()))
print(collections.Counter((x.get('recruit_type') or {}).get('name') for x in lst.values()))
print(collections.Counter((x.get('job_category') or {}).get('name')+'/'+str(((x.get('job_category') or {}).get('parent') or {}).get('name')) for x in lst.values()))
save_raw('字节跳动',{'list':list(lst.values())})
