from common import *
import openpyxl,collections
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as gl
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as BADC
R=RAW+os.sep; OUT=os.path.join(os.path.dirname(RAW),'大公司全岗位_实习与校招.xlsx')
D=json.load(open(R+'_all.json',encoding='utf-8'))
HD=['行业类型','公司','岗位名称','实习/校招','招聘项目','业务线/事业群/部门','职能类别','工作地点','岗位JD','发布/更新日期','截止日期','状态','链接','来源','投递状态']
W=[13,16,40,9,22,34,20,22,60,13,12,9,40,10,10]
ORD=['互联网/AI','科技/硬件/制造','汽车','银行/金融','央企/国企','外企','医药医疗','消费']
D.sort(key=lambda r:(ORD.index(r[0]),r[1],r[3]))
wb=openpyxl.Workbook(); hf=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='1F4E79'); lf=Font(color='0563C1',underline='single'); top=Alignment(vertical='top')
def head(ws,h,w):
    ws.append(h)
    for i,c in enumerate(ws[1],1): c.font=hf; c.fill=fill; c.alignment=Alignment(vertical='center'); ws.column_dimensions[gl(i)].width=w[i-1]
    ws.freeze_panes='D2' if len(h)>10 else 'A2'
ov=wb.active; ov.title='公司汇总'
cnt=collections.defaultdict(lambda:[0,0,0,0,0,0])
for r in D:
    c=cnt[(r[0],r[1])]; c[0]+=r[3]=='校招'; c[1]+=r[3]=='实习'; c[2]+=1; c[3]+=r[11]=='已截止'; c[4]+=bool(r[5]); c[5]+=bool(r[8])
head(ov,['行业类型','公司','校招岗位','实习岗位','合计','其中已截止','有业务线','有JD'],[14,22,10,10,10,12,10,10])
for (a,b),c in sorted(cnt.items(),key=lambda k:(ORD.index(k[0][0]),-k[1][2])): ov.append([a,b,c[0],c[1],c[2],c[3],c[4],c[5]])
ov.auto_filter.ref=f'A1:H{ov.max_row}'
ms=wb.create_sheet('没抓到的公司')
head(ms,['公司','情况','原因','官网'],[24,16,70,50])
for r in json.load(open('missing.json',encoding='utf-8')): ms.append(r)
def sheet(name,rs):
    ws=wb.create_sheet(name); head(ws,HD,W)
    for r in rs:
        v=[BADC.sub('',str(x or '')) for x in r]+['未投递']
        v=[("'"+x if x[:1] in '=+@' else x) for x in v]
        ws.append(v); n=ws.max_row if False else None
    for i,row in enumerate(ws.iter_rows(min_row=2,min_col=13,max_col=13),2):
        c=row[0]
        if str(c.value).startswith('http') and len(c.value)<2000: c.hyperlink=c.value; c.font=lf
    ws.auto_filter.ref=f'A1:{gl(len(HD))}{len(rs)+1}'
    return ws
for o in ORD:
    rs=[r for r in D if r[0]==o]
    if rs: sheet(o.replace('/','、'),rs)
wb.save(OUT); print(len(D),os.path.getsize(OUT)/1e6)

# 精简版：不含JD
wb2=openpyxl.Workbook(); ws=wb2.active; ws.title='全部岗位'
ix=[0,1,2,3,4,5,6,7,9,10,11,12,13]
head(ws,[HD[i] for i in ix],[W[i] for i in ix])
for r in D:
    v=[BADC.sub('',str(r[i] or '')) for i in ix]; ws.append([("'"+x if x[:1] in '=+@' else x) for x in v])
ws.auto_filter.ref=f'A1:{gl(len(ix))}{len(D)+1}'
P=OUT.replace('.xlsx','_精简版无JD.xlsx'); wb2.save(P); print(os.path.getsize(P)/1e6)
