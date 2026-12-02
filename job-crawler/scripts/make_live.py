import json,os,re,openpyxl
from openpyxl.styles import Font,PatternFill
from openpyxl.utils import get_column_letter as gl
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as BAD
G=json.load(open(os.path.join(os.environ.get('JOB_RAW_DIR') or '../raw_全岗位','_clean.json'),encoding='utf-8'))
ORD={'互联网/AI':0,'科技/硬件/制造':1,'汽车':2,'银行/金融':3,'央企/国企':4,'外企':5,'医药医疗':6,'消费':7}
H=['公司','岗位名称','岗位职责','岗位要求','职能类别','招聘类型','招聘项目','毕业届别','最低学历','城市','业务线/部门','发布日期','截止日期','链接','行业类型']
K=['co','t','duty','req','f','k','pr','co2','edu','city','bu','pub','end','lk','ind']; W=[14,36,60,60,18,9,15,12,9,18,26,12,12,36,13]
G.sort(key=lambda o:(ORD[o['ind']],o['co']!='字节跳动',o['co'],o['k'],o['f']))
def mk(path,rs):
    wb=openpyxl.Workbook(); ws=wb.active; ws.title='在招'; ws.append(H)
    for i,c in enumerate(ws[1],1): c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F4E79'); ws.column_dimensions[gl(i)].width=W[i-1]
    for o in rs:
        v=[BAD.sub('',str(o[k] or ''))[:8000] for k in K]; ws.append([("'"+x if x[:1] in '=+@' else x) for x in v])
    ws.freeze_panes='C2'; ws.auto_filter.ref=f'A1:{gl(len(H))}{len(rs)+1}'; wb.save(path); print(path,len(rs),round(os.path.getsize(path)/1e6,1),sum(o['duty']==o['req']=='【官网未列出】' for o in rs))
L=[o for o in G if o['st']=='在招']; D='../'
mk(D+'大公司岗位_在招_含JD_互联网科技.xlsx',[o for o in L if ORD[o['ind']]<=1]); mk(D+'大公司岗位_在招_含JD_其他行业.xlsx',[o for o in L if ORD[o['ind']]>1])
