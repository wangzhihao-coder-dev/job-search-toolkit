# 数据治理：规则部分。输入 raw_全岗位/_all.json，输出 raw_全岗位/_gov.json
import json,re,os,sys,collections,datetime
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('JOB_RAW_DIR') or os.path.join(os.path.dirname(HERE),'raw_全岗位')
D=json.load(open(os.path.join(R,'_all.json'),encoding='utf-8'))
DIST=json.load(open(os.path.join(R,'_district.json'),encoding='utf-8'))
TODAY=datetime.date.today()
MUN={'11':'北京','12':'天津','31':'上海','50':'重庆'}
def sp(n): return re.sub(r'(特别行政区|壮族自治区|回族自治区|维吾尔自治区|自治区|省|市)$','',n) if len(n)>2 else n
def sc(n):
    n=re.sub(r'(市|地区|盟)$','',n) if len(n)>2 else n
    for a in ('土家族苗族','布依族苗族','苗族侗族','藏族羌族','傣族景颇族','哈尼族彝族','壮族苗族','蒙古族藏族','柯尔克孜','哈萨克','蒙古','藏族','彝族','回族','朝鲜族','傈僳族','白族','傣族','黎族苗族'):
        if n.endswith(a+'自治州'): n=n[:-len(a+'自治州')]
    return n.replace('自治州','') or n
PROV={};CITY={};COUNTY=collections.defaultdict(set)
for c,n in DIST.items():
    if not re.fullmatch(r'\d{6}',c) or c=='000000': continue
    if c.endswith('0000'): PROV[sp(n)]=c
for c,n in DIST.items():
    if not re.fullmatch(r'\d{6}',c): continue
    p=DIST.get(c[:2]+'0000');
    if not p: continue
    if c[:2] in MUN:
        if not c.endswith('00'): COUNTY[n].add((sp(p),sp(p)))
        continue
    if c.endswith('00') and not c.endswith('0000'): CITY[sc(n)]=(sp(p),sc(n))
for m in MUN.values(): CITY[m]=(m,m)
for c,n in DIST.items():
    if re.fullmatch(r'\d{6}',c) and not c.endswith('00') and c[:2] not in MUN:
        ci=DIST.get(c[:4]+'00'); p=DIST.get(c[:2]+'0000')
        if not p: continue
        if ci and ci not in ('省直辖县级行政区划','自治区直辖县级行政区划','县','直辖') and sc(ci) in CITY: COUNTY[n].add(CITY[sc(ci)])
        else: COUNTY[n].add((sp(p),sc(n)))
for n,v in (('济源',('河南','济源')),('仙桃',('湖北','仙桃')),('潜江',('湖北','潜江')),('天门',('湖北','天门')),('石河子',('新疆','石河子')),('香港',('香港','香港')),('澳门',('澳门','澳门')),('莱芜',('山东','济南')),('雄安',('河北','雄安新区')),('西咸',('陕西','西安')),('天府',('四川','成都')),('浦东',('上海','上海')),('三河',('河北','廊坊')),('昆山',('江苏','苏州')),('义乌',('浙江','金华')),('慈溪',('浙江','宁波')),('滨海新区',('天津','天津')),('两江新区',('重庆','重庆')),('东莞',('广东','东莞')),('中山',('广东','中山')),('三沙',('海南','三沙')),('儋州',('海南','儋州')),('嘉峪关',('甘肃','嘉峪关')),('琼海',('海南','琼海')),('文昌',('海南','文昌')),('万宁',('海南','万宁')),('陵水',('海南','陵水')),('澄迈',('海南','澄迈')),('昌江',('海南','昌江')),('思茅',('云南','普洱')),('克州',('新疆','克孜勒苏')),('鹿泉',('河北','石家庄')),('新站',('安徽','合肥')),('北屯',('新疆','北屯')),('昆玉',('新疆','昆玉')),('Guilin',('广西','桂林'))): CITY[n]=v
TW=['台湾','台北','新北','台中','高雄','新竹','桃园','台南']
EN='Beijing:北京,Shanghai:上海,Shenzhen:深圳,Guangzhou:广州,Hangzhou:杭州,Suzhou:苏州,Chengdu:成都,Wuhan:武汉,Nanjing:南京,Xian:西安,"Xi\'an":西安,Tianjin:天津,Dalian:大连,Wuxi:无锡,Qingdao:青岛,Foshan:佛山,Zhuhai:珠海,Changsha:长沙,Changzhou:常州,Hefei:合肥,Jinan:济南,Chongqing:重庆,Ningbo:宁波,Xiamen:厦门,Dongguan:东莞,Shenyang:沈阳,Zhengzhou:郑州,Kunming:昆明,Fuzhou:福州,Taicang:苏州,Kunshan:苏州,Hong Kong:香港,Hongkong:香港,Macau:澳门,Macao:澳门,Xuzhou:徐州,Jiaxing:嘉兴,Tongling:铜陵,Qinhuangdao:秦皇岛,Harbin:哈尔滨,Shijiazhuang:石家庄,Nantong:南通,Zhangjiagang:苏州,Wenzhou:温州,Jiujiang:九江,Haikou:海口,Guiyang:贵阳,Nanchang:南昌,Taiyuan:太原,Jiangyin:无锡,Chuzhou:滁州'
EN={a.strip('"').lower():b for a,b in (x.split(':') for x in EN.split(','))}
OV='新加坡:新加坡|Singapore;美国:美国|United States|USA|San Jose|Seattle|Santa Clara|New York|Los Angeles|California|圣何塞|圣克拉拉|西雅图|纽约|洛杉矶|硅谷|Palo Alto|加州|德州|硅谷;英国:英国|London|伦敦|United Kingdom|剑桥|Cambridge|爱丁堡;日本:日本|东京|大阪|Tokyo|Japan|Osaka;韩国:韩国|首尔|Seoul|Korea;德国:德国|慕尼黑|柏林|法兰克福|Germany|Munich|斯图加特|慕尼克;法国:法国|巴黎|Paris|France;加拿大:加拿大|多伦多|温哥华|Canada;澳大利亚:澳大利亚|悉尼|墨尔本|Sydney|Australia;印度尼西亚:印尼|印度尼西亚|雅加达|Jakarta|Indonesia;泰国:泰国|曼谷|Bangkok|Thailand;越南:越南|胡志明|河内|Vietnam;马来西亚:马来西亚|吉隆坡|Malaysia|Kuala|亚罗牙也;菲律宾:菲律宾|马尼拉|Philippines;巴西:巴西|圣保罗|Brazil|Sao Paulo;墨西哥:墨西哥|Mexico;西班牙:西班牙|马德里|巴塞罗那|Spain;意大利:意大利|米兰|Italy;荷兰:荷兰|阿姆斯特丹|Netherlands;阿联酋:阿联酋|迪拜|Dubai|UAE;沙特:沙特|利雅得|Saudi|Riyadh;印度:印度$|班加罗尔|India$;匈牙利:匈牙利|Hungary;俄罗斯:俄罗斯|莫斯科;土耳其:土耳其|伊斯坦布尔;埃及:埃及|开罗;南非:南非|约翰内斯堡;爱尔兰:爱尔兰|都柏林|Ireland;波兰:波兰|华沙|Poland;瑞士:瑞士|苏黎世|日内瓦;瑞典:瑞典|斯德哥尔摩;以色列:以色列;阿根廷:阿根廷;智利:智利;哥伦比亚:哥伦比亚;秘鲁:秘鲁;肯尼亚:肯尼亚;尼日利亚:尼日利亚;哈萨克斯坦:哈萨克斯坦|阿拉木图;乌兹别克斯坦:乌兹别克;孟加拉国:孟加拉;巴基斯坦:巴基斯坦;柬埔寨:柬埔寨;老挝:老挝;缅甸:缅甸;罗马尼亚:罗马尼亚;比利时:比利时|布鲁塞尔;新西兰:新西兰;卡塔尔:卡塔尔'
OV=[(x.split(':')[0],re.compile(x.split(':')[1],re.I)) for x in OV.split(';')]
CK=sorted(CITY,key=len,reverse=True); PK=sorted([p for p in PROV if p not in MUN.values()],key=len,reverse=True); CT=sorted([k for k in COUNTY if len(COUNTY[k])==1 and len(k)>=3],key=len,reverse=True)
CT2={re.sub(r'(市|县|区|自治县|自治旗|旗)$','',k):v for k,v in COUNTY.items() if len(v)==1 and len(k)>=3 and len(re.sub(r'(市|县|区|旗)$','',k))>=2}
MEMO={}
def tok(t):
    """一个地点片段 -> (国家,省,市) 或 None"""
    t0=t
    if t in MEMO: return MEMO[t]
    t=re.sub(r'[（()）\[\]【】]',' ',t).strip(' -—·,，、.。')
    r=None
    if not t: r=None
    elif re.fullmatch(r'全国.*|.*全国.*|不限.*|中国|中国内地|China|中国大陆|境内|.*各地.*|多地|Multi-cities.*|不限地点|多城市',t): r=('中国','','全国/不限')
    elif any(x in t for x in TW): r=('中国台湾','台湾',next((x for x in TW if x!='台湾' and x in t),'台湾'))
    else:
        for k in CK:
            i=t.find(k)
            if i>=0:
                # 省名优先校验：如“吉林省-长春市”
                ps=[p for p in PK if p in t]
                if ps and CITY[k][0] not in ps and k in PROV: continue
                if k in ('吉林',) and '吉林市' not in t and '长春' not in t and t.startswith('吉林省'): continue
                if k=='海南' : continue
                r=('中国',)+CITY[k]; break
        if not r:
            for k in CT:
                if k in t: r=('中国',)+next(iter(COUNTY[k])); break
        if not r:
            for p in PK:
                if t.startswith(p) or re.search(p+'(省|自治区)',t): r=('中国',p,''); break
        if not r:
            low=t.lower().replace('’',"'")
            for e,c in EN.items():
                if re.search(r'(?<![a-z])'+re.escape(e)+r'(?![a-z])',low): r=('中国',)+CITY[c]; break
        if not r:
            for c,rx in OV:
                if rx.search(t): r=(c,'',''); break
        if not r:
            q=re.sub(r'(市|县|区)$','',t)
            if q in CT2: r=('中国',)+next(iter(CT2[q]))
        if not r and re.search('境外|海外|国外|Overseas',t,re.I): r=('海外','','')
    if r and r[1] in('香港','澳门'): r=('中国'+r[1],r[1],r[2])
    MEMO[t0]=r; return r
UNK=collections.Counter()
try: LOCM={k:tuple(v) for k,v in json.load(open(os.path.join(R,'_loc_llm.json'),encoding='utf-8')).items()}
except Exception: LOCM={}
def loc(s):
    s=re.sub(r'\bJiangsu|Guangdong|Zhejiang|Shaanxi|Shanxi|Sichuan|Liaoning|Hubei|Shandong|Fujian|Anhui\b','',s or '')
    s=s.replace('Hong/Kong','Hong Kong').replace('United/Kingdom','英国').replace('Kuala/Lumpur','马来西亚').replace('Palo/Alto','美国').replace('New/Zealand','新西兰').replace('Los/Angeles','美国')
    out=[]
    parts=[p for p in re.split(r'[/、;；|]|(?<![A-Za-z]),|，| {2,}',s) if p.strip()]
    for p in parts:
        r=tok(p.strip()) or LOCM.get(p.strip())
        if r is None: UNK[p.strip()]+=1; continue
        if r not in out: out.append(r)
    # 有具体市时去掉仅省
    prov_with_city={r[1] for r in out if r[2]}
    out=[r for r in out if r[2] or r[1] not in prov_with_city or not r[1]]
    return out
def j(xs): return '、'.join(dict.fromkeys(x for x in xs if x))
CODE=re.compile(r'\s*[（(【\[]?\s*(?:[JMR]\d{4,}|MJ\d{4,}|[A-Z]{2,6}\d{5,}|J\d{4,})\s*[）)】\]]?\s*$')
def title(t):
    t=re.sub(r'\s*\n\s*',' ',t).strip(); p=None
    while p!=t: p=t; t=CODE.sub('',t).strip()
    return re.sub(r'\s{2,}',' ',t) or p
SPL=re.compile(r'\n\s*(?:[【\[(（]?\s*)?(?:[一二三四]、\s*)?(岗位要求|任职要求|职位要求|工作要求|任职资格|任职条件|岗位任职要求|职位任职要求|应聘要求|招聘要求|招聘条件|报名条件|职位资格|任职资格条件|应聘条件|我们希望你|我们期待你|我们希望您|你需要具备|你需要|对你的要求|我们对你的期待|资格要求|基本要求|任职标准|候选人要求|Requirements?|What we.re looking for|What you.ll need|About you|Who you are|Skills and attributes|To be successful|Minimum Qualifications|Your Profile|Qualifications? (?:and|&) \w+|Qualifications?|Basic Qualifications|What we need to see|Description and Requirements|Key Qualifications|Preferred Qualifications|Required qualifications.{0,40})(?:\s*[】\])）])?\s*[:：]?\s*',re.I)
HD=re.compile(r'^\s*(?:[【\[(（]\s*)?(?:[一二三四]、\s*)?(?:岗位职责|工作职责|职位描述|岗位描述|职位职责|工作内容|主要职责|岗位要求|任职要求|职位要求|任职资格|职责描述|岗位详情|任职条件)(?:\s*[】\])）])?\s*[:：]?\s*',re.M)
PH=re.compile(r'请您详见岗位意向|详见岗位意向')
def tidy(s):
    s=re.sub(r'<[^>]{1,200}>','',s); s=re.sub(r'&nbsp;|&#160;|　|\xa0',' ',s)
    for a,b in (('&lt;','<'),('&gt;','>'),('&amp;','&'),('&quot;','"'),('&#39;',"'"),('&ldquo;','“'),('&rdquo;','”'),('&mdash;','—'),('&middot;','·'),('&rsquo;',"'"),('&bull;','•'),('&ndash;','–')): s=s.replace(a,b)
    s=re.sub(r'&[a-zA-Z]+;|&#\d+;',' ',s); s=re.sub(r'[ \t]+',' ',s); s=re.sub(r' *\n\s*','\n',s).strip()
    p=None
    while p!=s: p=s; s=HD.sub('',s,count=1).strip() if HD.match(s) else s
    return s
def splitjd(s):
    if not s: return '',''
    s='\n'+s; m=list(SPL.finditer(s))
    if m:
        k=m[0]; a,b=s[:k.start()],s[k.end():]
        if not tidy(a) and len(m)>1: k=m[1]; a,b=s[m[0].end():k.start()],s[k.end():]
        elif not tidy(a):
            q=re.search('(?:任职资格|岗位要求|任职要求|职位要求|希望你具备|任职条件)',s[k.end():])
            if q and q.start()>30: a,b=s[k.end():k.end()+q.start()],s[k.end()+q.end():]
    else: a,b=s,''
    a,b=tidy(a),tidy(b)
    if PH.search(a): a=''
    if PH.search(b): b=''
    if not b:
        k=re.search(r'\n\s*(?:\d+[、.．]\s*)?[^\n]{0,12}(?:本科|硕士|博士|大专|研究生)[^\n]{0,14}(?:学历|以上|在读|毕业)',a)
        if k and k.start()>60: a,b=a[:k.start()].strip(),a[k.start():].strip()
    return a,b
def edu(t,req):
    s=t+'\n'+req
    if re.search(r'博士(?:研究生)?(?:及以上|以上|学历|学位|毕业|在读)?',t) or re.search(r'博士(?:研究生)?(?:及以上|以上)?(?:学历|学位)|博士及以上|仅限博士',req) and not re.search('本科|硕士',req): return '博士'
    if re.search('大专及以上|专科及以上|大专以上',req): return '大专'
    if re.search(r'本科及以上|本科以上|本科或以上|本科、硕士|本硕|本科/硕士|本科学历|全日制本科|学士|本科在读|Bachelor|本科',req,re.I): return '本科'
    if re.search(r'硕士及以上|硕士以上|硕士研究生|研究生及以上|硕士|研究生学历|Master',req,re.I): return '硕士'
    if re.search(r'博士|Ph\.?D',req,re.I): return '博士'
    if re.search('大专|专科|高职',req): return '大专'
    return '未注明'
def cohort(t,proj,req,kind):
    out=set()
    for s in (t+' '+proj,):
        for m in re.finditer(r'(?:20)?(2[5-9]|30)\s*届',s): out.add(int(m.group(1)))
        for m in re.finditer(r'20(2[6-9])\s*(?:校园|校招|年度?校园|届|春招|秋招|Campus|Graduate)',s,re.I): out.add(int(m.group(1)))
        for m in re.finditer(r'(?:Campus|Graduate|Program)\s*20(2[6-9])',s,re.I): out.add(int(m.group(1)))
    if not out:
        for m in re.finditer(r'(?:20)?(2[6-9])\s*届',req): out.add(int(m.group(1)))
        if not out and re.search(r'20(27)\s*年.{0,10}(?:毕业|应届)',req): out.add(27)
        if not out and re.search(r'2026\s*年\s*(?:9|10|11|12)\s*月.{0,8}(?:至|-|—|~|到).{0,8}2027',req): out.add(27)
        if not out and re.search(r'20(28)\s*年.{0,14}(?:毕业|应届)',req): out.add(28)
    if out: return '、'.join(('28届及以后' if y>=28 else f'{y}届') for y in sorted(out) ) if len({('28' if y>=28 else y) for y in out})==len(out) else '、'.join(dict.fromkeys('28届及以后' if y>=28 else f'{y}届' for y in sorted(out)))
    return '未注明'
TOP=re.compile('顶尖|青云|星计划|阿里星|蚂蚁星|Plan ?A|北斗|TGT|Top ?Seed|Seed|前沿技术|天才|REDstar|快Star|Ace|AIDU|X计划|飞星|星火X|蓝极星|精英计划|博士|卓越|B-UP|B-STAR|LongCat|拔尖|Mstar|海东青',re.I)
MT=re.compile('管培|管理培训生|培训生|储备|Trainee|TET|Sparks|Management Associate',re.I)
def kindproj(r):
    t,k,p=r[2],r[3],r[4] or ''; s=t+' '+p
    if re.search('校招|校园招聘|秋招|春招|应届生|届校园|届校招',p) and not re.search('实习',p) and not re.search(r'实习生|\bintern\b',t,re.I): k='校招'
    elif re.search(r'^【?2\d届?校招|【27届?校招|^校招',t) and not re.search('实习',t): k='校招'
    elif k=='校招' and re.search(r'实习生|实习岗|\bintern(ship)?\b',t,re.I) and not re.search('校招|应届',p): k='实习'
    if k=='校招':
        pr='顶尖人才计划' if TOP.search(s) else ('管培生' if MT.search(s) else '应届校招')
    else:
        if re.search('寒假|Winter',s,re.I): pr='寒假实习'
        elif re.search('研究型|研究实习|Research',s,re.I) or TOP.search(s): pr='研究型/顶尖实习'
        elif re.search('暑期|暑假|转正|应届实习|ByteIntern|Summer|Seasonal|2028届',s,re.I): pr='暑期/转正实习'
        elif re.search('日常|off-?cycle|长期|项目实习|Part Time|常规',s,re.I): pr='日常实习'
        else: pr='实习（未细分）'
    return k,pr
def main():
    out=[];seen={}
    for r in D:
        ind,co,t,k,p,bu,fn,lc,jdx,pub,end,st,lk,src=r
        if '推断' in bu: bu=''
        if len(bu)>60: bu=' / '.join(bu.split(' / ')[:6])+' 等'
        k2,pr=kindproj(r); t2=title(t); a,b=splitjd(jdx); L=loc(lc)
        if not L and not lc:
            m=re.search(r'(北京|上海|深圳|广州|杭州|成都|武汉|南京|西安|苏州|重庆|天津|合肥)',t2+bu); L=[('中国',)+CITY[m.group(1)]] if m else []
        st2='已截止' if end and re.match(r'\d{4}-',end) and end<TODAY.isoformat() else ('已截止' if st=='已截止' else '在招')
        if st2=='在招' and not end and pub:
            try:
                if (TODAY-datetime.date.fromisoformat(pub)).days>180: st2='疑似过期'
            except Exception: pass
        if end and end>'2028-12-31': end=''
        key=(co,t2,k2,bu,a[:300],b[:200])
        cities=[x[2] for x in L]; row=dict(ind=ind,co=co,t=t2,k=k2,pr=pr,co2=cohort(t,p,b or a,k2),edu=edu(t2,b or a),bu=bu,fn=fn,L=L,duty=a,req=b,pub=pub,end=end,st=st2,lk=lk,src=src,rawloc=lc,rawp=p,n=1)
        if key in seen and (a or b):
            o=seen[key]; o['n']+=1
            for x in L:
                if x not in o['L']: o['L'].append(x)
            if st2=='在招' and o['st']!='在招': o.update(st=st2,lk=lk,pub=pub,end=end)
            continue
        seen[key]=row; out.append(row)
    for o in out:
        o['ctry']=j(x[0] for x in o['L']) or '未注明'; o['prov']=j(x[1] for x in o['L']); o['city']=j(x[2] for x in o['L']) or (o['prov'] and o['prov']+'（未细分）') or ('海外' if o['L'] else '未注明')
    json.dump(out,open(os.path.join(R,'_gov.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(len(D),'->',len(out))
    for f in ('k','pr','co2','edu','st','ctry'): print(f,collections.Counter(o[f] for o in out).most_common(14))
    print('城市取值',len({o['city'] for o in out}),'单城市',len({c for o in out for c in o['city'].split('、')}),'未注明',sum(o['city']=='未注明' for o in out))
    print('未识别地点',len(UNK),sum(UNK.values()),UNK.most_common(60))
    print('无职责',sum(not o['duty'] for o in out),'无要求',sum(not o['req'] for o in out),'都无',sum(not o['duty'] and not o['req'] for o in out))
    json.dump(UNK,open(os.path.join(R,'_loc_unknown.json'),'w',encoding='utf-8'),ensure_ascii=False)
if __name__=='__main__': main()
