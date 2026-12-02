from common import *
import collections
raw=json.load(open(os.path.join(RAW,'百度.json'),encoding='utf-8'))
M={'日常实习项目':'日常实习','校招':'校招（2027届）','AIDU项目':'校招-AIDU人才计划（2027届）'}
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['name']; jd='岗位描述\n'+clean(x.get('workContent'))+'\n\n岗位要求\n'+clean(x.get('serviceCondition'))
    if x.get('postType')!='技术': skip['cat']+=1; continue
    if NONTECH_RE.search(title): skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    cat=M.get(x.get('projectType'),x.get('projectType'))
    if 'summer' in title.lower() or '暑期' in title: cat='暑期实习（Summer Camp，官网归类为日常实习项目）'
    cities=re.split(r'[,，、/]',x.get('workPlace') or '')
    rows.append(dict(company='百度',title=title,jd=jd,cat=cat,city=city_join(cities),link=f"https://talent.baidu.com/jobs/detail/{x['_rt']}/{x['postId']}",tier='大厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('百度',rows)
print(sum(1 for r in rows if not title_kw(r['title'])),'JD-only')
