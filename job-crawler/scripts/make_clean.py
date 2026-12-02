from final import *
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as gl
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as BADC
print(collections.Counter(o['how'] for o in G))
CONT={'亚洲','欧洲','北美洲','南美洲','大洋洲','非洲','海外','南极洲'}
cc0=collections.Counter(c for o in G for c in o['city'].split('、')); pc=collections.Counter(c for o in G for c in o['prov'].split('、')); tc=collections.Counter(c for o in G for c in o['ctry'].split('、'))
for o in G:
    L=[]
    for x in o['L']:
        x=list(x)
        if x[1] in CONT: x=['海外','','']
        if x not in L: L.append(x)
    s=lambda xs,c: '、'.join(sorted(dict.fromkeys(x for x in xs if x),key=lambda v:(-c[v],v)))
    o['ctry']=s([x[0] for x in L],tc) or '未注明'; o['prov']=s([x[1] for x in L],pc); o['city']=s([x[2] for x in L],cc0) or ((o['prov']+'（未细分）') if o['prov'] else ('海外' if L else '未注明'))
json.dump(G,open(os.path.join(R,'_clean.json'),'w',encoding='utf-8'),ensure_ascii=False)
OUTD=os.path.dirname(HERE); OUT=os.path.join(OUTD,'大公司岗位_清洗版_JD补全.xlsx')
HD=['行业类型','公司','岗位名称','职能类别','招聘类型','招聘项目','毕业届别','最低学历','国家/地区','省份','城市','业务线/部门','岗位职责','岗位要求','发布日期','截止日期','状态','链接','来源','投递状态','官网原职能','官网原地点','职能判定方式']
W=[13,15,38,18,9,15,12,9,12,14,20,28,55,55,12,12,10,38,9,9,18,18,12]
def row(o): return [o['ind'],o['co'],o['t'],o['f'],o['k'],o['pr'],o['co2'],o['edu'],o['ctry'],o['prov'],o['city'],o['bu'],o['duty'][:6000],o['req'][:6000],o['pub'],o['end'],o['st'],o['lk'],o['src'],'未投递',o['fn'],o['rawloc'][:200],o['how']]
ORD={'互联网/AI':0,'科技/硬件/制造':1,'汽车':2,'银行/金融':3,'央企/国企':4,'外企':5,'医药医疗':6,'消费':7}
G.sort(key=lambda o:(ORD[o['ind']],o['co']!='字节跳动',o['co'],o['k'],o['f']))
hf=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='1F4E79')
def head(ws,h,w):
    ws.append(h)
    for i,c in enumerate(ws[1],1): c.font=hf; c.fill=fill; ws.column_dimensions[gl(i)].width=w[i-1]
def clean(v):
    s=BADC.sub('',str(v or '')); return "'"+s if s[:1] in '=+@' else s
def sheet(wb,n,rs,ix):
    ws=wb.create_sheet(n); head(ws,[HD[i] for i in ix],[W[i] for i in ix]); ws.freeze_panes='D2'
    for o in rs:
        v=row(o); ws.append([clean(v[i]) for i in ix])
    ws.auto_filter.ref=f'A1:{gl(len(ix))}{len(rs)+1}'
def summary(wb):
    ws=wb.active; ws.title='说明与汇总'
    for r in (['在招',sum(o['st']=='在招' for o in G)],['疑似过期（无截止日期且发布超过180天）',sum(o['st']=='疑似过期' for o in G)],['已截止',sum(o['st']=='已截止' for o in G)],['公司数',len({o['co'] for o in G})],[]): ws.append(r)
    live=[o for o in G if o['st']=='在招']; names=[c[0] for c in CAT]
    ws.append(['在招岗位：职能','校招','实习','合计'])
    for n in names: ws.append([n]+[sum(o['f']==n and o['k']==k for o in live) for k in('校招','实习')]+[sum(o['f']==n for o in live)])
    ws.append([]); ws.append(['在招岗位：公司','校招','实习','合计'])
    c=collections.Counter(o['co'] for o in live); cc=collections.Counter((o['co'],o['k']) for o in live)
    for n,v in c.most_common(): ws.append([n,cc[(n,'校招')],cc[(n,'实习')],v])
    ws.column_dimensions['A'].width=40
def book(path,ix):
    wb=openpyxl.Workbook(); summary(wb)
    sheet(wb,'在招',[o for o in G if o['st']=='在招'],ix); sheet(wb,'疑似过期',[o for o in G if o['st']=='疑似过期'],ix); sheet(wb,'已截止',[o for o in G if o['st']=='已截止'],ix)
    ms=wb.create_sheet('没抓到的公司'); head(ms,['公司','情况','原因','官网'],[24,16,70,50])
    for r in json.load(open(os.path.join(HERE,'missing.json'),encoding='utf-8')): ms.append(r)
    wb.save(path); print(path,round(os.path.getsize(path)/1e6,1))
book(OUT,list(range(len(HD))))
