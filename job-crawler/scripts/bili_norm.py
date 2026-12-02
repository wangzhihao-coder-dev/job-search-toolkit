from common import *
import collections
raw=json.load(open(os.path.join(RAW,'哔哩哔哩.json'),encoding='utf-8'))
rows=[];skip=collections.Counter()
for x in raw['list']:
    title=x['positionName']; jd=clean(x.get('positionDescription'))
    if x.get('postCodeName') not in ('技术类','AI类'): skip['cat']+=1; continue
    if NONTECH_RE.search(title) or '标注' in title: skip['nontech']+=1; continue
    if not (title_kw(title) or jd_substantive(jd)): skip['nokw']+=1; continue
    intern=x['_wt']=='0'; pid=x.get('campusProjectId')
    if 'B-UP' in title: cat=('实习' if intern else '校招')+'-B-UP计划'
    elif 'B-STAR' in title.upper(): cat=('实习' if intern else '校招')+'-B-STAR计划'
    elif intern: cat="实习（官网标注'实习'，未区分日常/暑期）"
    else: cat='校招（2027届应届生）'
    rows.append(dict(company='哔哩哔哩',title=title,jd=jd,cat=cat,city=city_join(re.split(r'[,，/、]',x.get('workLocation') or '')),link=f"https://jobs.bilibili.com/campus/positions/{x['id']}",tier='中厂'))
print(skip,len(rows),collections.Counter(r['cat'] for r in rows)); save_norm('哔哩哔哩',rows)
for r in rows: print(' ',r['title'],'|',r['cat'],'|',r['city'])
