from build1 import *
for x in L('华为'):
    it='实习' if '实习' in (x.get('scenarioName') or '') else '校招'; lk=f"https://career.huawei.com/cn/job-details?advertisementId={x['advertisementId']}"
    for q in (x.get('_int') or [{}]):
        add(S,'华为',x['jobName']+('-'+q['positionIntention'] if q.get('positionIntention') and q['positionIntention']!=x['jobName'] else ''),it,x.get('scenarioName'),(q.get('deptName') or x.get('deptName') or '').replace(',',' / '),x.get('categoryName'),city(q.get('jobPlaceName') or x.get('workPlace')),jd(q.get('jobResponsibilities') or x.get('mainBusiness'),q.get('jobDemand') or x.get('jobRequire')),x.get('lastUpdateDate'),'',lk)
for x in L('OPPO'): add(S,'OPPO',x['positionName'],'实习' if '实习' in (x.get('projectName') or '')+(x.get('recruitmentTypeName') or '') else '校招',x.get('projectName'),'',x.get('positionTypeName'),city(x.get('workCityName')),jd(x.get('positionDesc'),x.get('knowledgeSkill') or x.get('positionRequire')),x.get('releaseTime'),'',f"https://careers.oppo.com/university/oppo/campus/post/{x['idRecruitPosition']}")
for x in L('海康威视'): add(S,'海康威视',x['postAdName'],x['_jn'],x.get('batchName'),x.get('adNeedDept'),x.get('postAdSn'),city(x.get('workPlace')),jd(x.get('postContent'),x.get('postRequire')),x.get('updateTime'),'',f"https://campushr.hikvision.com/JobDetails.html?id={x['id']}&type=2&batchId={x['batchId']}")
for x in L('美的集团'):
    p=x.get('projectPositionDto') or {}; w=x.get('workplaceDtoList') or []
    add(S,'美的集团',x['projectPositionName'],'实习' if '实习' in x['_proj'] else '校招',x['_proj'],uniq(*[y.get('localUnitName') for y in w]),x.get('recruitCategoryName'),city(*[y['workPlaceName'] for y in w]),jd(p.get('jobResponsibility'),p.get('jobRequirement')),'','',f"https://careers.midea.com/schoolOut/post/details?positionId={x['positionId']}")
for x in L('海尔集团'): add(S,'海尔集团',x['name'],'校招' if x['_k']=='校招' else '实习',(x.get('_act') or {}).get('name'),x.get('department'),x.get('fun_name'),city(x.get('addr')),x.get('_t',''),'','','https://maker.haier.net'+x['click_url'] if x.get('click_url') else 'https://maker.haier.net/client/campus/activityindex.html')
for x in L('建设银行'): add(B,'建设银行',x['planPostName'],'校招','校园招聘',uniq(x.get('orgName'),x.get('secondOName')),'',city(x.get('workPlace')),jd((x.get('_d') or {}).get('postDesc'),(x.get('_d') or {}).get('PostRequest')),x.get('postDate'),x.get('endDate'),f"https://wealth.ccb.com/cn/job/job_detail.html?planId={x['planId']}&planPost={x['planPost']}&planType=XY&orgId={x['orgId']}&secondOrgId={x['secondOrgId']}")
for x in L('中国平安'): add(B,'中国平安',x['positionName'],'校招' if x['_pt']=='1' else '实习','应届生' if x['_pt']=='1' else '实习生',uniq(x.get('businessUnitName'),x.get('deptShowName') or x.get('deptName')),x.get('positionCategoryName'),city(x.get('workCity')),jd(x.get('duty'),x.get('qualification')),x.get('publishDate'),'',f"https://campus.pingan.com/positionDetail?positionId={x['idPosition']}")
for x in L('招商银行'): add(B,'招商银行',x['jobDisplay'],'校招','2027校园招聘',x.get('branchCodeName'),'',city(x.get('locationName')),jd((x.get('_d') or {}).get('jobResponsibility'),(x.get('_d') or {}).get('jobRequirement')),'',x.get('expiredOn'),f"https://career.cmbchina.com/positionDetail/school?publishId={x['publishGID']}")
for x in L('兴业银行'): add(B,'兴业银行',x['positionName'],'校招' if x['_rt']=='CR' else '实习','校园招聘' if x['_rt']=='CR' else '实习生招聘',uniq(x.get('firstBusinessUnitDesc'),x.get('departmentDesc')),'',city(re.sub(r'[一-龥]{2,4}?(?:省|自治区)','',x.get('positionAddr') or '')),jd(x.get('jobDuty'),x.get('positionRequirment')),x.get('publishTime'),x.get('expiryDate'),f"https://job.cib.com.cn/portal/#/positionDetails/{x['positionId']}")
for x in L('宁波银行'): add(B,'宁波银行',x['posName'],'校招','2027校园招聘',uniq(x.get('compName'),x.get('deptName')),'','',jd(x.get('posDuty'),x.get('posRequiRement')),x.get('publishTime'),x.get('endTime'),'https://zhaopin.nbcb.com.cn/#/campus-recruitment')
for x in L('民生银行'): add(B,'民生银行',x['careerRecruitment_career_name'],'实习','实习生招聘',x.get('careerRecruitment_career_enterprise_name'),x.get('careerRecruitment_career_jobFamily_name'),city(x.get('careerRecruitment_regions_name')),jd((x.get('_d') or {}).get('careerRecruitment_career_careerDetail_content'),(x.get('_d') or {}).get('careerRecruitment_career_careerDetail_qualifications')),x.get('careerRecruitment_career_publishDate'),x.get('careerRecruitment_career_expirationDate'),f"https://career.cmbc.com.cn/#/app/recruitmentview/{x['id']}")
for x in L('中国电信'):
    d=x.get('_d') or {}; add(G,'中国电信',x['PostName'],'实习' if x['_rt']==12 else '校招',x.get('RecruitTypeName'),uniq(x.get('_org'),x.get('OrgName')),x.get('PostType'),city(x.get('WorkPlace')),jd(d.get('workConcet') or d.get('workContent'),d.get('serviceCondition')),x.get('ReleaseTime'),'','https://job.chinatelecom.com.cn/wt/TELE/web/index#/')
GRP='''中国联通=中国联合网络通信|联通|中讯邮电;中国移动=中国移动|中移;中国电信=中国电信|天翼|中电信;中国铁塔=铁塔;国家电网=国家电网|国网;南方电网=南方电网;中国石油=中国石油天然气|中石油|昆仑;中国石化=中国石化|中石化|石油化工股份;中国海油=海洋石油|中海油|海油;中国华能=华能;中国大唐=大唐;中国华电=华电;国家电投=国电投|国家电力投资;中国三峡=三峡;国家能源集团=国家能源|国能;中国广核=广核;中核集团=中核|中国核;航天科技/科工=航天|南京晨光|北京计算机技术及应用研究所|北京遥感设备研究所|北京机械设备研究所|北京环境特性研究所|北京机电工程研究所;航空工业=航空工业|中航;中国航发=航发;中国船舶=船舶|中船;兵器工业/装备=兵器|内蒙古第一机械;中国电科=中国电子科技|中电科;中国电子=中国电子信息|中国电子系统|中电;中国信科=信息通信科技|烽火;中国一汽=第一汽车|一汽;东风汽车=东风汽车|东风;北汽集团=北京汽车|北汽;上汽集团=上海汽车|上汽;广汽集团=广州汽车|广汽;国机集团=机械工业集团|国机;东方电气=东方电气;哈电集团=哈尔滨电气|哈电;中国宝武=宝武|宝钢;鞍钢集团=鞍钢;中国铝业=铝业|中铝;中国五矿=五矿;中国远洋海运=远洋海运|中远海;国航系=国际航空|中国航空集团;东方航空=东方航空;南方航空=南方航空;中国商飞=商用飞机|商飞;中国中化=中化;中粮集团=中粮;华润集团=华润;招商局集团=招商局;国投集团=国投|国家开发投资;中国建筑=中国建筑|中建;中国中铁=中国中铁|中铁;中国铁建=铁建;中国交建=中国交通建设|中交;中国电建=中国电力建设|中国电建|电建;中国能建=能源建设|中国电力工程顾问|能建;中国化学=中国化学;中国建材=中国建材;中国中煤=中煤能源|中国中煤;中国煤科=煤科|安标国家;中国节能=节能;国药集团=国药;保利集团=保利;中国通用技术=通用技术;中国中车=中车;中储粮/棉=储备粮|储备棉;中国邮政=邮政集团|邮政速递;中国烟草=烟草;国铁集团=铁路局|国家铁路;中国银联=银联;中信集团=中信;光大集团=光大;中国人保=人民保险|人保;中国人寿=中国人寿;中国太平=太平保险|中国太平;农业银行=农业银行;工商银行=工商银行;建设银行=建设银行|建信;中国银行=中国银行;交通银行=交通银行;邮储银行=邮政储蓄;政策性银行=农业发展银行|国家开发银行|进出口银行;中国检验认证=检验认证;中国南水北调=南水北调;中国物流=中国物流;中国旅游集团=旅游集团|中旅;新兴际华=新兴际华;中国盐业=盐业;中国有研=有研;中国钢研=钢研;中国电气装备=电气装备|许继|平高|西电;京能/首钢=京能|首钢;中国科学院=中国科学院'''
GR=[(p.split('=')[0],re.compile(p.split('=')[1])) for p in GRP.replace('\n','').split(';')]; gsk=collections.Counter()
for x in L('国聘'):
    nat=(x.get('company_info') or {}).get('nature_cn') or ''; cn=x['company_name']; g=next((a for a,b in GR if b.search(cn)),None)
    if x['nature_cn'] not in('校招','实习'): continue
    if nat not in('国企','上市公司','股份制企业','事业单位','银行') or (not g and nat!='国企'): gsk[nat]+=1; continue
    ind=B if re.search('银行|证券|保险|基金|信托|期货|金融|人寿',cn) else (A if re.search('汽车',cn) else G)
    ds=['-'.join([s for s in (d.get('area_cn') or '').split('-') if s!='中国'][-2:]) for d in x.get('district_list') or []]
    add(ind,g or cn,x['job_name'],x['nature_cn'],x.get('recruitment_type_cn'),uniq(cn,x.get('department_cn')),x.get('category_cn'),city(*ds),x.get('contents'),x.get('update_time') or x.get('refresh_time'),x.get('end_time'),f"https://www.iguopin.com/job/detail?id={x['job_id']}",'国聘')
KIN=lambda t:'实习' if re.search(r'\bintern|internship|实习|co-?op|student|trainee program',t,re.I) else '校招'
for f in glob.glob(R+'wd_*.json'):
    d=json.load(open(f,encoding='utf-8')); c=re.sub(r'\(.*','',d['company'])
    for x in d['list']:
        p=x.get('_d') or {}; t=x['title']; loc=' / '.join([y for y in [p.get('location')]+(p.get('additionalLocations') or []) if y]) or x.get('locationsText')
        add(F,c,t,KIN(t),'','','',loc,p.get('jobDescription'),p.get('startDate'),'',p.get('externalUrl') or f"https://{d['host']}/{d['site']}{x['externalPath']}")
for x in L('fo_苹果'): add(F,'苹果',x['postingTitle'],KIN(x['postingTitle']),'学生项目',(x.get('team') or {}).get('teamName'),'','/'.join(l.get('name') or l.get('city') or l.get('countryName') or '' for l in x['locations']),x.get('_full') or x.get('jobSummary'),x.get('postDateInGMT'),'',f"https://jobs.apple.com/zh-cn/details/{x['positionId']}/{x.get('transformedPostingTitle','')}")
for x in L('fo_亚马逊'): add(F,'亚马逊',x['title'],KIN(x['title']),x.get('business_category'),'',x.get('job_category'),x.get('normalized_location'),jd(x.get('description'),x.get('basic_qualifications')),'','','https://www.amazon.jobs'+x['job_path'])
for x in L('fo_高通'): add(F,'高通',x['name'],KIN(x['name']),'',x.get('department'),'','/'.join(x.get('locations') or []),'',(x.get('postedTs') or 0)*1000,'','https://careers.qualcomm.com'+x['positionUrl'])
for n in ('博世','艾伯维','西部数据'):
    for x in L('fo_'+n):
        d=((x.get('_d') or {}).get('jobAd') or {}).get('sections') or {}
        add(F,n,x['name'],KIN(x['name']),'',(x.get('department') or {}).get('label'),(x.get('function') or {}).get('label'),(x.get('location') or {}).get('city'),jd((d.get('jobDescription') or {}).get('text'),(d.get('qualifications') or {}).get('text')),x.get('releasedDate'),'',f"https://jobs.smartrecruiters.com/{x['company']['identifier']}/{x['id']}")
for x in L('fo_摩根大通'): add(F,'摩根大通',x['Title'],KIN(x['Title']),'','',x.get('JobFunction'),x.get('PrimaryLocation'),x.get('_full') or x.get('ShortDescriptionStr'),x.get('PostedDate'),'',f"https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/{x['Id']}")
BUK={'字节跳动':'抖音电商 抖音生活服务 抖音直播 抖音搜索 TikTok电商 TikTok 抖音 飞书 火山引擎 豆包 Seed 番茄小说 番茄 剪映 CapCut 即梦 扣子 Coze Trae 懂车帝 朝夕光年 沐瞳 PICO 今日头条 西瓜视频 红果 汽水音乐 商业化 广告 国际化 电商 生活服务 安全与风控 数据平台 基础架构',
'快手':'快手电商 可灵 快手商业化 商业化 电商 本地生活 快手直播 直播 海外 Kwai 快手游戏 主站 磁力引擎 社区科学 音视频 大模型',
'百度':'文心 智能云 萝卜快跑 Apollo 自动驾驶 小度 百度搜索 搜索 百度地图 地图 百度网盘 网盘 百度文库 文库 昆仑芯 百度健康 好看视频 贴吧 飞桨 电商',
'蚂蚁集团':'支付宝 蚂蚁国际 蚂蚁数科 OceanBase 网商银行 蚂蚁财富 蚂蚁保 百灵 灵波 蚂蚁健康 阿福 花呗 芝麻信用 密算',
'小红书':'商业化 电商 社区 搜索 推荐 hi lab 直播 基础架构 安全 大模型','哔哩哔哩':'游戏 直播 商业化 电商 动画 漫画 会员购 主站 推荐 视频云 多媒体',
'小米集团':'小米汽车 汽车 手机 大家电 人工智能实验室 AI实验室 米家 互联网业务 小爱 澎湃OS 操作系统 芯片 国际','蔚来':'乐道 萤火虫 换电 蔚来手机 智能座舱 自动驾驶 用户关系',
'小鹏汽车':'机器人 飞行汽车 自动驾驶 智驾 智能座舱 座舱 动力 营销','美团':'小象 到店 外卖 闪购 快驴 Keeta 大众点评 买菜 自动配送 无人机 LongCat 酒店 金融','米哈游':'原神 崩坏 绝区零 星布谷地 HoYo','美的集团':'美的楼宇 库卡 美云智数 家用空调 冰箱 洗衣机 厨房 微清 热水器'}
def infer(c,txt):
    best=None
    for k in BUK.get(c,'').split():
        n=txt.count(k)
        if n and (best is None or n>best[1]): best=(k,n)
    return best[0] if best else ''
RJ=json.load(open(os.path.join(RAW,'_rest_jd.json'),encoding='utf-8')) if os.path.exists(os.path.join(RAW,'_rest_jd.json')) else {}
def restjd(v):
    if v['jd']: return clean(v['jd'])
    t=v['body']
    if '您搜索的页面不存在' in t or (v['co']=='海尔集团' and not t.strip()): return '@GONE'
    if re.search('职位描述\n--',t): return ''
    if v['co']=='高通': 
        i=t.find('General Summary'); return re.split('Applicants|Qualcomm is an equal',t[i:])[0][:4000] if i>=0 else ''
    if v['co']=='博世': 
        i=t.find('Job Description'); return t[i:i+4000] if i>=0 else t[t.find('Company Description'):][:3000]
    return ''
for r in rows:
    if not r[8] and r[12] in RJ:
        g=restjd(RJ[r[12]])
        if g=='@GONE': r[11]='已截止'; r[10]=r[10] or '2026-12-01'
        else: r[8]=g
CT=set(DIST.values())
for r in rows:
    if re.fullmatch(r'(20)?\d\d\s*.{0,2}届?|local|\d+',r[5]) or r[5] in CT or r[5].rstrip('市') in CT: r[5]=''
    if not r[5]:
        m=re.match(r'^([^-–—]{2,20}(?:事业群|事业部|BU|集团|研究院|实验室))\s*[-–—]',r[2]) or re.search(r'([一-龥A-Za-z]{2,14}(?:事业群|事业部))',r[2])
        if m: r[5]=re.sub(r'^(北京|上海|深圳|杭州|广州)','',m.group(1))
    if not r[5] and r[1] in BUK:
        g=infer(r[1],r[2]*3+' '+re.split('岗位要求',r[8])[0])
        if g: pass
EN={'00112':'','00111':'外派专项'}
for x in L('比亚迪'):
    it=x['campusNature']=='008502'
    for q in ((x.get('_d') or {}).get('positionInfoList') or [{}]):
        add(A,'比亚迪',x['jobName'],'实习' if it else '校招','2027届 '+'/'.join(x['_e']),q.get('division'),dash(q.get('jobType') or x.get('jobType'),q.get('researchDirection') if q.get('researchDirection')!=q.get('jobType') else ''),city(q.get('workPlace') or x.get('workPlace')),jd(q.get('jobDuty'),q.get('jobRequirements')),x.get('updateTime'),'','https://job.byd.com/portal/pc/#/school/home')
for x in L('fo_汇丰'): add(F,'汇丰',x['name'],KIN(x['name']),'',x.get('department') or x.get('business_unit'),'',x.get('location'),x.get('_jd'),(x.get('t_create') or 0)*1000,'',x.get('canonicalPositionUrl') or f"https://portal.careers.hsbc.com/careers?pid={x['id']}&domain=hsbc.com")
for x in L('工商银行'): add(B,'工商银行',x['publishPostName'] or x['postName'],'校招','2027年度校园招聘',x.get('belongsStruName'),x.get('postTypeName'),city(*[(y if not re.match('中国',y) else (y.split('-')[-1])) for y in re.split('[,，;；]',x.get('placeStr') or '')]),x.get('postDepict') or x.get('_jd',''),x.get('publishTime'),x.get('enterEndTime'),f"https://job.icbc.com.cn/pc/index.html#/main/school/postDetail/{x['postId']}")
seen=set();out=[]
for r in rows:
    k=(r[1],r[12],r[2],r[3],r[5],r[7],r[8] if r[1]=='比亚迪' else '')
    if k in seen: continue
    seen.add(k); out.append(r)
print(len(rows),len(out),gsk)
for a in (0,1,3,11): print(collections.Counter(r[a] for r in out).most_common(150))
print('缺业务线',collections.Counter(r[1] for r in out if not r[5]).most_common(30)); print('缺地点',collections.Counter(r[1] for r in out if not r[7]).most_common(15)); print('缺JD',collections.Counter(r[1] for r in out if not r[8]).most_common(20))
json.dump(out,open(R+'_all.json','w',encoding='utf-8'),ensure_ascii=False)
