from common import *
import collections
raw=json.load(open(os.path.join(RAW,'阿里巴巴.json'),encoding='utf-8'))
BATCH={100000760001:'校招-2027届应届生',100000560002:'日常实习',100000560001:'研究型实习'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['name']; jd='岗位描述\n'+clean(x.get('description'))+'\n\n岗位要求\n'+clean(x.get('requirement'))
    if x.get('categoryName') not in ('技术类','AI Infra','大模型应用'): skip['cat']+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    cat=BATCH[x['_batch']]
    if x['_batch']==100000760001 and '阿里星' in title: cat='校招-阿里星顶尖人才计划（2027届）'
    rows.append(dict(company='阿里巴巴',title=title,jd=jd,cat=cat,city=city_join(x.get('workLocations') or []),link=f"https://campus-talent.alibaba.com/campus/position/{x['id']}",tier='大厂',org='/'.join(x.get('circleNames') or [])))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('阿里巴巴',rows)
for r in rows:
    if not title_kw(r['title']): print('  JD-only:',r['title'],r['cat'])
