from common import *
import collections
raw=json.load(open(os.path.join(RAW,'字节跳动.json'),encoding='utf-8'))
M={'2027届校园招聘':'校招（2027届校园招聘）','日常实习':'日常实习','ByteIntern':'应届实习（ByteIntern，面向2027届，可转正）','前沿技术领域人才实习招聘':'实习-前沿技术领域人才实习招聘','2027届前沿技术领域人才校招':'校招-2027届前沿技术领域人才校招','Seed大模型人才校招':'校招-Seed大模型人才校招','Seed大模型人才实习招聘':'实习-Seed大模型人才实习招聘'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['title']; jd='职位描述\n'+clean(x.get('description'))+'\n\n职位要求\n'+clean(x.get('requirement'))
    jc=x.get('job_category') or {}; par=(jc.get('parent') or {}).get('name')
    if not (par=='研发' or jc.get('name')=='研发'): skip['cat']+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    sub=((x.get('job_subject') or {}).get('name') or {}).get('zh_cn')
    cities=[c.get('name') for c in (x.get('city_list') or [])] or [(x.get('city_info') or {}).get('name')]
    rows.append(dict(company='字节跳动',title=title,jd=jd,cat=M.get(sub,sub),city=city_join(cities),link=f"https://jobs.bytedance.com/campus/position/{x['id']}/detail",tier='大厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('字节跳动',rows)
print(sum(1 for r in rows if not title_kw(r['title'])),'JD-only')
