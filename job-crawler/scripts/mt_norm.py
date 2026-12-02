from common import *
import collections
raw=json.load(open(os.path.join(RAW,'美团.json'),encoding='utf-8'))
M={('1','1'):'校招（应届生-常规校招）',('1','3'):'校招-北斗计划',('1','8'):'校招-LongCat大模型人才校招',('1','9'):'校招-国际化校招',('1','7'):'校招-食杂零售管培生计划',
   ('2','6'):'日常实习',('2','3'):'实习-北斗计划实习（转正实习）',('2','8'):'实习-LongCat实习',('2','1'):'转正实习',('2','2'):'转正实习'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    d=raw['details'].get(x['jobUnionId']) or x
    title=x['name']
    duty=clean(d.get('jobDuty')); reqt=clean(d.get('jobRequirement')); pre=clean(d.get('precedence'))
    jd=duty if duty.startswith('岗位职责') else '岗位职责\n'+duty
    jd+='\n\n'+(reqt if reqt.startswith('岗位要求') else '岗位要求\n'+reqt)
    if pre: jd+='\n\n'+(pre if pre.startswith(('加分','优先')) else '加分项\n'+pre)
    if x.get('jobFamily')!='技术类': skip['cat']+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    cat=M.get((x.get('jobType'),x.get('jobSpecialCode')),f"jobType{x.get('jobType')}-{x.get('jobSpecialCode')}")
    cities=[c.get('name') for c in (d.get('cityList') or x.get('cityList') or [])]
    rows.append(dict(company='美团',title=title,jd=jd,cat=cat,city=city_join(cities),link=f"https://zhaopin.meituan.com/web/position/detail?jobUnionId={x['jobUnionId']}&highlightType=campus",tier='大厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('美团',rows)
print(sum(1 for r in rows if not title_kw(r['title'])),'JD-only'); print(rows[0]['jd'][:300]); print(rows[0]['city'])
