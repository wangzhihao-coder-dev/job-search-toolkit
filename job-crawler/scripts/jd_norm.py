from common import *
import collections
raw=json.load(open(os.path.join(RAW,'京东.json'),encoding='utf-8'))
P={'47':'校招-TGT顶尖青年技术天才计划','55':'实习-TGT顶尖青年技术实习生','56':'校招-JDS新星计划','57':'校招-TET管理培训生','58':'校招-新锐之星','45':'实习-JD YOUNG实习生计划（官网未细分暑期/日常）','51':'实习-新锐之星实习生'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['positionName']; jd='岗位描述\n'+clean(x.get('workContent'))+'\n\n岗位要求\n'+clean(x.get('qualification'))
    if x.get('jobDirection') not in ('技术方向','TGT','TGT实习生'): skip['cat:'+str(x.get('jobDirection'))]+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    cities=[]
    for rv in x.get('requirementVoList') or []:
        for c in re.split(r'[,，;；]',rv.get('workCity') or ''):
            c=c.split('-')[-1].strip()
            if c: cities.append(c)
    rows.append(dict(company='京东',title=title,jd=jd,cat=P.get(str(x.get('planId')),x['_typeName']),city=city_join(cities),link=f"https://campus.jd.com/#/details?id={x['publishId']}",tier='大厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('京东',rows)
print(sum(1 for r in rows if not title_kw(r['title'])),'JD-only'); print([r['city'] for r in rows[:8]])
