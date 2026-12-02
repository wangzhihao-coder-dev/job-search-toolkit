from common import *
import collections
raw=json.load(open(os.path.join(RAW,'蚂蚁集团.json'),encoding='utf-8'))
M={'研究型实习生':'研究型实习','2027届蚂蚁星- Plan A人才计划':'校招-蚂蚁星 Plan A人才计划（2027届）','日常实习':'日常实习','蚂蚁星- Plan A人才计划实习':'实习-蚂蚁星 Plan A人才计划实习','蚂蚁集团2027届应届生招聘':'校招-2027届应届生'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['name']; jd='岗位描述\n'+clean(x.get('description'))+'\n\n岗位要求\n'+clean(x.get('requirement'))
    if x.get('categoryName') not in ('技术类','数据类'): skip['cat']+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    bn=x.get('batchName'); cat=M.get(bn,'实习-'+bn)
    rows.append(dict(company='蚂蚁集团',title=title,jd=jd,cat=cat,city=city_join(x.get('workLocations') or []),link=f"https://talent.antgroup.com/campus-position?positionId={x['id']}",tier='大厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('蚂蚁集团',rows)
for r in rows:
    if not title_kw(r['title']): print('  JD-only:',r['title'],r['cat'])
