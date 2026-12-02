# 用本地 Ollama 模型把岗位归到固定的 20 个职能类别。结果缓存在 raw_全岗位/_func_cache.json，可断点续跑
import json,re,os,sys,time,collections,requests,concurrent.futures as cf
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('JOB_RAW_DIR') or os.path.join(os.path.dirname(HERE),'raw_全岗位')
API=os.environ.get('OLLAMA_API','http://127.0.0.1:11434/api/chat'); MODEL=os.environ.get('FUNC_MODEL','qwen3:4b'); BS=8
CAT=[('算法/AI','机器学习、大模型、AI算法、推荐、视觉、语音、自动驾驶算法、AI研究、具身智能算法、Agent研发'),('软件开发','后端、前端、客户端、全栈、嵌入式软件、游戏程序、系统软件开发'),('测试/运维/安全','软件测试、测试开发、SRE、网络/系统/云运维、信息安全、IT技术支持、售前售后技术支持'),('数据','数据分析、数据工程、数据仓库、数据科学、商业分析'),('硬件/电子/芯片','电路、射频、芯片设计验证、半导体工艺器件、通信硬件、电池电芯、电控电机电气硬件'),('机械/制造/质量','机械结构、整车、制造工艺、设备、品质质量、生产管理、工厂管理、试验验证'),('工程/能源/建筑','土木、施工、工程造价、电力、核电、石油、环保安全工程、地质测绘、轨道交通'),('科研/材料/化学/生物','实验室研发、材料、化学、生物、医药研发、仿真研究、博士后科研岗'),('医疗/临床','医生、护士、临床、药师、医学影像'),('产品','产品经理、产品策划、游戏策划、解决方案经理'),('运营','用户运营、内容运营、电商运营、平台运营、审核、项目运营'),('设计/内容创作','视觉设计、交互、工业设计、美术动画、视频剪辑、编辑、AI数据标注'),('市场/品牌','市场营销、品牌、公关、广告投放、传播'),('销售/客户经理','销售、商务拓展、银行或电信客户经理、保险营销、销售顾问、渠道'),('客服/门店/柜面','客服、客服经理、门店店员、银行柜员、售后服务、餐厅'),('供应链/采购/物流','采购、计划、仓储、物流、供应链'),('金融/投研/风控','投行、行业研究、交易、投资、风控、信贷审批、精算、核保理赔、资产管理'),('财务/审计/税务','会计、财务、审计、税务'),('人力/法务/行政/战略','人力资源、招聘、法务、合规、行政、党群、战略、咨询顾问、项目管理、翻译'),('综合管培/其他','不分方向的管培生、储备干部、综合岗、专项计划报名通道、看不出做什么的')]
NAMES=[c[0] for c in CAT]
SYS='你是岗位分类器。把每个岗位归入下面20类中的一类，只看岗位实际做什么，不看公司和部门名称。只输出JSON数组，按顺序给出每个岗位的类别编号。\n类别：\n'+'\n'.join(f'{i+1}. {n}：{d}' for i,(n,d) in enumerate(CAT))
def hint(o):
    f=o['fn'] or ''
    if re.search('不限|其他|其它|未定|课题|^研发$|校园|实习',f): f=''
    return f[:24]
def key(o):
    t=re.sub(r'[（(【\[][^）)】\]]{0,30}(?:届|校招|春招|秋招|20\d\d|分公司|分行|省|市|区|县|base)[^）)】\]]{0,20}[）)】\]]','',o['t'],flags=re.I)
    t=re.sub(r'(20)?2[5-9]届?(校招|秋招|春招|实习生?)?[-—_ ]*','',t).strip(' -—_')
    return (t or o['t'])[:60]+'|'+hint(o)
def text(o,k):
    d=re.sub(r'\s+',' ',o['duty'])[:90]
    d=re.sub(r'^团队介绍[:：].{0,60}','',d)
    return f"{k.split('|')[0]}"+(f"（原分类:{hint(o)}）" if hint(o) else '')+(f" 职责:{d}" if d else '')
SYS1=SYS.replace('把每个岗位归入','把给出的岗位归入').replace('只输出JSON数组，按顺序给出每个岗位的类别编号。','只输出类别名称。')+"""
判断要点：
- 名称里有“研发/开发工程师”且做平台、系统、架构、Infra，归软件开发，即使带AI、Agent字样；研究课题、模型训练、模型算法才归算法/AI。
- 预算、成本、资金归财务；流程管理、员工服务、培训、队伍发展归人力/法务/行政/战略。
- SRE、可靠性、IT支持归测试/运维/安全；交互、美术、视频归设计/内容创作。
- 电厂、锅炉、风电、土建相关归工程/能源/建筑；设备、工艺、汽车零部件归机械/制造/质量。
- 商务、客户成功、拓展归销售/客户经理。
例：存储系统研发工程师→软件开发；大模型预训练研究→算法/AI；费用管理专员→财务/审计/税务；汽轮机检修→工程/能源/建筑；座椅工程师→机械/制造/质量；心内科→医疗/临床；海外商务实习生→销售/客户经理；游戏文案→产品；Site Reliability→测试/运维/安全"""
FMT={'type':'object','properties':{'类别':{'type':'string','enum':NAMES}},'required':['类别']}
def ask1(u):
    b={'model':MODEL,'stream':False,'think':False,'messages':[{'role':'system','content':SYS1},{'role':'user','content':'岗位：'+u}],'format':FMT,'options':{'temperature':0,'num_ctx':2048,'num_predict':40}}
    for k in range(3):
        try: return json.loads(requests.post(API,json=b,timeout=200,proxies={'http':None,'https':None}).json()['message']['content'])['类别']
        except Exception: time.sleep(1)
    return ''
def main(limit=0):
    G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8')); P=os.path.join(R,f'_func_cache.json')
    C=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {}
    from func_rule import rule2
    todo={}
    G.sort(key=lambda o:{'在招':0,'疑似过期':1,'已截止':2}[o['st']])
    for o in G:
        k=key(o)
        if k not in C and k not in todo and not rule2(k.split('|')[0],o['fn']): todo[k]=text(o,k)
    ks=list(todo); ks=ks[:limit] if limit else ks; print('总行',len(G),'不同',len({key(o) for o in G}),'待判',len(ks),flush=True); t0=time.time(); done=0
    with cf.ThreadPoolExecutor(6) as ex:
        for k,x in zip(ks,ex.map(lambda k:ask1(todo[k]),ks)):
            if x: C[k]=x
            done+=1
            if done%200==0:
                json.dump(C,open(P,'w',encoding='utf-8'),ensure_ascii=False); print(done,round(done/(time.time()-t0),1),'条/秒',flush=True)
    json.dump(C,open(P,'w',encoding='utf-8'),ensure_ascii=False); print('DONE',len(C),round(time.time()-t0))
if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 0)
