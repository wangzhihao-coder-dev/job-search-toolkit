from common import *
import glob,collections,datetime
from eng_wd import RE as FRE
R=RAW+os.sep
TODAY=datetime.date.today().isoformat()
def L(f,k='list'):
    p=R+f+'.json'
    if not os.path.exists(p): print('缺',f); return []
    return json.load(open(p,encoding='utf-8'))[k]
DIST=json.load(open(R+'_district.json',encoding='utf-8'))
rows=[]
def ts(v):
    if not v: return ''
    s=str(v)
    if re.fullmatch(r'\d{13}',s): return datetime.datetime.fromtimestamp(int(s)/1000).strftime('%Y-%m-%d')
    m=re.match(r'\d{4}-\d{2}-\d{2}',s); return m.group(0) if m else s[:10]
def city(*a):
    out=[]
    for c in a:
        for y in re.split(r'[,，;；/、\s]+',str(c or '')):
            q=y.split('·'); y=(q[0] if len(q)==1 else q[0] if re.match('北京|上海|天津|重庆',q[0]) else q[1]).replace('总部','')
            if len(y)>2 and y.endswith('市'): y=y[:-1]
            if y and y not in out: out.append(y)
    return '/'.join(out)
def add(ind,comp,title,kind,proj,bu,func,loc,jd,pub,end,link,src='公司官网',status=None):
    e=ts(end); status=status or ('已截止' if e and re.match(r'\d{4}-',e) and e<TODAY else '在招')
    rows.append([ind,comp,clean(title),kind,clean(proj),clean(bu),clean(func),loc,clean(jd)[:6000],ts(pub),e,status,link,src])
def cid(c):
    c=str(c or '')
    if len(c)!=6: return ''
    return DIST.get(c[:2]+'0000' if c[:2] in('11','12','31','50') else c[:4]+'00','') or DIST.get(c,'')
def jd(a,b): return ('岗位职责\n'+clean(a)+('\n\n岗位要求\n'+clean(b) if clean(b) else '')) if clean(a) or clean(b) else ''
def uniq(*a): return ' / '.join(dict.fromkeys(str(x) for x in a if x))
def dash(*a): return '-'.join(str(x) for x in a if x)
def suf(t):
    m=re.search(r'[-–—]\s*([^-–—()（）]{2,24})$',t.strip()); return m.group(1).strip() if m else ''
I='互联网/AI'; S='科技/硬件/制造'; B='银行/金融'; G='央企/国企'; F='外企'
for x in L('字节跳动'):
    sub=((x.get('job_subject') or {}).get('name') or {}).get('zh_cn') or ''; rt=(x.get('recruit_type') or {}).get('name')
    jc=x.get('job_category') or {}; t=x['title']; m=re.search(r' - (.+)$',t); bu=m.group(1) if m else suf(t)
    if not bu:
        m=re.match(r'团队介绍[:：]\s*([^，。,；]{2,24})',x.get('description') or ''); bu=m.group(1) if m else ''
    add(I,'字节跳动',t,'实习' if rt=='实习' else '校招',sub,bu,dash((jc.get('parent') or {}).get('name'),jc.get('name')),city(*[c['name'] for c in x.get('city_list') or []]) or city((x.get('city_info') or {}).get('name')),jd(x.get('description'),x.get('requirement')),x.get('publish_time'),'',f"https://jobs.bytedance.com/campus/position/{x['id']}/detail")
tx=json.load(open(R+'腾讯.json',encoding='utf-8'))
for p in tx['list']:
    d=tx['details'].get(p['postId']) or {}; pn=p['projectName']
    link=p['positionUrl'] if p.get('positionSource')=='workday' else f"https://join.qq.com/post_detail.html?postid={p['postId']}"
    add(I,'腾讯',d.get('title') or p['positionTitle'],'实习' if '实习' in pn else '校招',pn,' / '.join((p.get('bgs') or '').split()),d.get('tidName'),city(*(d.get('workCityList') or (p['workCities'] or '').split())),jd(clean(d.get('desc')) or d.get('topicDetail'),clean(d.get('request')) or d.get('topicRequirement')),'','',link)
for x in L('阿里巴巴'):
    add(I,'阿里巴巴',x['name'],'校招' if x['_batch']==100000760001 else '实习',x.get('batchName') or '',uniq(*(x.get('circleNames') or [])),x.get('categoryName'),city(*(x.get('workLocations') or [])),jd(x.get('description'),x.get('requirement')),x.get('modifyTime'),'',f"https://campus-talent.alibaba.com/campus/position/{x['id']}")
for x in L('蚂蚁集团'): add(I,'蚂蚁集团',x['name'],'校招' if x.get('batchType')=='graduate' else '实习',x.get('batchName'),'',x.get('categoryName'),city(*(x.get('workLocations') or [])),jd(x.get('description'),x.get('requirement')),x.get('publishTime'),'',f"https://talent.antgroup.com/campus-position?positionId={x['id']}")
for x in L('百度'): add(I,'百度',x['name'],'实习' if x['_rt']=='INTERN' else '校招',x.get('projectType'),x.get('orgName'),x.get('postType'),city(x.get('workPlace')),jd(x.get('workContent'),x.get('serviceCondition')),x.get('updateDate'),'',f"https://talent.baidu.com/jobs/detail/{x['_rt']}/{x['postId']}")
for x in L('京东'):
    rv=x.get('requirementVoList') or []
    add(I,'京东',x['positionName'],'实习' if x['_type']=='internship' or '实习' in str(x.get('jobDirection')) else '校招',x['_typeName'],uniq(*[v.get('positionBg') for v in rv]),dash(x.get('jobDirection'),x.get('jobCategory')),city(*[c.split('-')[-1] for v in rv for c in re.split('[,，;；]',v.get('workCity') or '')]),jd(x.get('workContent'),x.get('qualification')),x.get('publishTime'),'',f"https://campus.jd.com/#/details?id={x['publishId']}")
mt=json.load(open(R+'美团.json',encoding='utf-8')); MS={'1':'常规校招','3':'北斗计划','8':'LongCat','9':'国际化','7':'管培生','6':'日常实习','2':'转正实习'}
for x in mt['list']:
    d=mt['details'].get(x['jobUnionId']) or x
    add(I,'美团',x['name'],'校招' if x['jobType']=='1' else '实习',MS.get(x.get('jobSpecialCode'),''),uniq(*[c.get('name') for c in (d.get('department') or x.get('department') or [])]),dash(x.get('jobFamily'),x.get('jobFamilyGroup')),city(*[c['name'] for c in (d.get('cityList') or x.get('cityList') or []) if c.get('name')]),jd(d.get('jobDuty') or x.get('jobDuty'),d.get('jobRequirement') or x.get('jobRequirement')),x.get('refreshTime'),'',f"https://zhaopin.meituan.com/web/position/detail?jobUnionId={x['jobUnionId']}&highlightType=campus")
for x in L('哔哩哔哩'): add(I,'哔哩哔哩',x['positionName'],'实习' if x['_wt']=='0' else '校招','',x.get('deptName') or '',x.get('postCodeName'),city(x.get('workLocation')),x.get('positionDescription'),x.get('pushTime'),'',f"https://jobs.bilibili.com/campus/positions/{x['id']}")
KP={'20271779425607':'2027届校招','20271772783534':'实习招聘'}
kd=json.load(open(R+'快手.json',encoding='utf-8')).get('dict') or {}; KC={}
def walk(z):
    for y in z or []: KC[y['code']]=y['name']; walk(y.get('children'))
walk((kd.get('result') or {}).get('positionCategory'))
for x in L('快手'):
    c=x['recruitSubProjectCode']
    add(I,'快手',x['name'],'实习' if c=='20271772783534' or 'intern' in (x.get('positionNatureCode') or '').lower() or '实习' in x['name'] else '校招',KP.get(c,'其他校招项目'),x.get('departmentName') or '',KC.get(x.get('positionCategoryCode'),''),city(*[w['name'] for w in x.get('workLocationDicts') or []]),jd(x.get('description'),x.get('positionDemand')),x.get('releaseTime'),'',f"https://campus.kuaishou.cn/recruit/campus/e/#/campus/job-info/{x['id']}")
for x in L('小红书'):
    it='实习' in (x['jobProjectName'] or '')+x['positionName']
    add(I,'小红书',x['positionName'],'实习' if it else '校招',x.get('jobProjectName'),suf(x['positionName']),dash(x.get('directionName'),x.get('subDirectionName')),city(x.get('workplace')),jd(x.get('duty'),x.get('qualification')),x.get('publishTime'),'',f"https://job.xiaohongshu.com/campus/{'intern/' if it else ''}position/{x['positionId']}")
for x in L('拼多多'): add(I,'拼多多',x['name'],'校招',f"{x.get('graduationYear') or ''}届 {x.get('recruitTypeName') or ''}",'',x.get('jobName'),city(x.get('workLocationName')),jd(x.get('jobDuty'),chr(10).join(y for y in (x.get('serveRequirement'),x.get('bonus')) if y)),x.get('releaseTime'),'',f"https://careers.pddglobalhr.com/campus/grad/detail?positionId={x['id']}")
for x in L('网易'):
    if 'job_code' in x:
        dn=x.get('department_name'); dn=' / '.join(dn) if isinstance(dn,list) else (dn or '雷火')
        add(I,'网易',x['job_name'],'校招','雷火2027届校园招聘',dn,x.get('category_name'),city(x.get('work_place_name')),jd(x.get('job_description'),x.get('job_requirement')),'','',x.get('job_detail_url') or 'https://leihuo.163.com/campus/#/full')
    else: add(I,'网易',x['positionName'],'实习' if '实习' in x['_proj'] else '校招',x['_proj'],'网易互娱' if 'game' in x['_host'] else '网易互联网',x.get('positionTypeName'),city(x.get('workPlaceName')),jd(x.get('positionDescription'),x.get('positionRequirement')),x.get('updateTime'),'',f"https://{x['_host']}/app/detail/index?id={x['id']}&projectId={x.get('projectId')}")
for x in L('携程'): add(I,'携程',x['jobTitle'],'校招',x.get('kindName'),x.get('buName'),x.get('jobFamilyGroupName'),city(x.get('cityName')),clean(x.get('requirements')),x.get('publishDate'),'',f"https://careers.ctrip.com/#/campus/job-detail/{x['fromId']}")
for x in L('米哈游'):
    d=x.get('_d') or {}; add(I,'米哈游',x['title'],'实习' if '实习' in (x.get('projectName') or '')+(x.get('jobNature') or '') else '校招',x.get('projectName'),'',x.get('competencyType'),city(*[a['addressDetail'] for a in x.get('addressDetailList') or []]),jd(d.get('description') or d.get('jobDescription'),d.get('jobRequire') or d.get('requirement')),'','',f"https://jobs.mihoyo.com/#/campus/position/{x['id']}")
IND={'蔚来':'汽车','小鹏汽车':'汽车','理想汽车':'汽车','Momenta':'汽车','小米集团':S,'拓竹科技':S}
for f in glob.glob(R+'feishu_*.json'):
    d=json.load(open(f,encoding='utf-8')); c=d['company']
    for x in d['list']:
        rt=x.get('recruit_type') or {}; n=rt.get('name'); par=(rt.get('parent') or {}).get('name'); sub=((x.get('job_subject') or {}).get('name') or {}).get('zh_cn') or ''; t=x['title']
        if par=='社招' and n!='实习' and not re.search(r'实习|校招|应届|27届|28届|2027|管培',t): continue
        jf=x.get('job_function') or {}; jc=x.get('job_category') or {}
        add(IND.get(c,I),c,t,'实习' if n=='实习' or '实习' in sub+t else '校招',sub,(suf(t) if c=='小米集团' and re.search('汽车|手机|芯片|互联网|大家电|生态链|实验室|部$|中心|智能|OS|软件|硬件|平台|影像|国际|零售',suf(t)) else ''),dash(((jc.get('parent')) or {}).get('name'),jc.get('name'),jf.get('name')),city(*[z['name'] for z in x.get('city_list') or []]),jd(x.get('description'),x.get('requirement')),x.get('publish_time'),'',f"https://{d['host']}/{d['path']}/position/{x['id']}/detail")
A='汽车'; M='医药医疗'
ZI={'360':I,'科大讯飞':I,'贝壳':I,'新华三':S,'传音控股':S,'大华股份':S,'中科曙光':S,'启明星辰':I,'银河航天':S,'vivo':S,'三一集团':S,'潍柴集团':G,'国轩高科':A,'蜂巢能源':A,'迈瑞医疗':M,'药明康德':M,'联影医疗':M,'蒙牛':'消费','青岛啤酒':'消费','优衣库':F,'H&M中国':F,'沃尔玛中国':F,'奇瑞汽车':A,'长安汽车':A,'北汽集团':A,'零跑汽车':A,'江铃汽车':A,'上汽大通':A,'中国交建':G,'中核集团':G,'招商局集团':G}
BAD=re.compile('内部|退役|单聘|非全日制|残障|海外招聘|海外人才|专场|技能|人才库|请勿选择|专业招聘|蓝领|供应链招聘|总部全职|大使')
for f in glob.glob(R+'zhiye_*.json'):
    c=os.path.basename(f)[6:-5]; d=json.load(open(f,encoding='utf-8')); host=d.get('host') or d['tenant']+'.zhiye.com'
    for x in d['list']:
        cat=x['Category'] or ''
        if BAD.search(cat): continue
        it=x['CategoryId']=='3' or '实习' in cat
        add(ZI.get(c,B),c,x['JobAdName'],'实习' if it else '校招',cat,x.get('Org'),dash(*[y for y in (x.get('ClassificationOne'),x.get('ClassificationTwo')) if y and not re.search('公司|分行|分局|医院|大学|研究院|研究所|市$|省$|事业部|事业群|集团|含',y)]),city(*(x.get('LocNames') or [])),jd(x.get('Duty'),x.get('Require')),x.get('ChangeDate'),x.get('EndTime') if not str(x.get('EndTime')).startswith('0001') else '',f"https://{host}/{'intern' if it else 'campus'}/detail?jobAdId={x['Id']}")
MI={'宝洁':F,'毕马威':F,'普华永道':F,'安永':F,'吉利':A,'宁德时代':A,'特斯拉中国':F,'大疆':S}
mj=json.load(open(R+'_moka_jd.json',encoding='utf-8')) if os.path.exists(R+'_moka_jd.json') else {}
mb=json.load(open(R+'_moka_bu.json',encoding='utf-8')) if os.path.exists(R+'_moka_bu.json') else {}
seen=set()
for f in glob.glob(R+'moka_*.json'):
    d=json.load(open(f,encoding='utf-8')); c=d['company']; soc='social' in d['url'] or '/apply/' in d['url']; J=mj.get(os.path.basename(f),{})
    for x in d['list']:
        t=x['title']; cm=x.get('commitment') or ''
        if x['id'] in seen: continue
        if '大疆_实习' not in f and soc and not re.search('实习',cm) and not FRE.search(t): continue
        seen.add(x['id']); loc=[cid(l.get('cityId')) or (l.get('address') or '').strip() for l in x.get('locations') or []]
        if not city(*loc):
            m=re.search(r'(?:Location|工作地点|工作城市)[^:：]{0,6}[:：]\s*(.{2,80})',clean(J.get(x['id'],''))); loc=[m.group(1)] if m else []
        add(MI.get(c,I),'吉利控股' if c=='吉利' else c,t,'实习' if '实习' in cm+t or 'intern' in t.lower() or '大疆_实习' in f else '校招',cm,(t.split(' - ')[0] if c=='普华永道' else uniq(*(mb.get(x['id'],[])+[(x.get('department') or {}).get('name')]))),(x.get('zhineng') or {}).get('name'),city(*loc),J.get(x['id'],''),x.get('publishedAt'),'',d['url']+'#/job/'+x['id'])
for f in glob.glob(R+'hot_*.json'):
    d=json.load(open(f,encoding='utf-8')); c=d['company']
    for x in d['list']:
        p=x.get('_d') or {}; it=x['_rt']==12 or '实习' in (x.get('workTypeStr') or '')
        add({'德勤':F,'长城汽车':A,'TCL':S,'华泰证券':B}.get(c,S),c,x['postName'],'实习' if it else '校招',x.get('projectName'),(uniq(x.get('company'),x.get('postTypeName')) if c=='德勤' else uniq(x.get('department'),x.get('company'))),x.get('postTypeName'),city(x.get('workPlaceStr')),jd(p.get('workContent'),p.get('serviceCondition')),x.get('publishDate'),x.get('endDate') if not str(x.get('endDate')).startswith('3000') else '',f"https://{d['host']}/{d['su']}/pb/posDetail.html?postId={x['postId']}&postType={'intern' if it else 'campus'}")
