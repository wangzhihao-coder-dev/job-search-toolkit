from llm_func import *
from func_rule import rule2
G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8'))
def _ld(n):
    p=os.path.join(R,n); return json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
PR=_ld('_clf_pred.json'); V=_ld('_vote.json')
BLANK=re.compile('^(校园招聘|暑期实习生|实习生|实习生岗|专业英才|星辰管培生|储备人才)$')
def func(o):
    k=key(o); f=rule2(k.split('|')[0],o['fn'])
    if f: return f,'关键词'
    if k in V:
        a,b,c=V[k]
        if a==b: return a,'分类器+本地模型一致'
        return (a,'本地模型（待核对）')
    if k in PR: return PR[k][0],'分类器'
    return '综合管培/其他','未判'
NONE='【官网未列出】'
def fill(o):
    a,b=o['duty'],o['req']
    if not a and not b: o['duty']=o['req']=NONE
    elif not b: o['req']='【官网未单独列出，见岗位职责】' if re.search('学历|专业|本科|硕士|毕业|经验|熟悉|能力|Degree|degree|Bachelor|skills',a) else NONE
    elif not a: o['duty']='【官网未单独列出，见岗位要求】' if re.search('负责|参与|协助|职责|工作内容|responsib',b) else NONE
for o in G:
    o['f'],o['how']=func(o); fill(o)
if __name__=='__main__':
    import random
    print(collections.Counter(o['how'] for o in G),collections.Counter(o['f'] for o in G)); random.seed(21)
    for h in ('关键词','分类器','分类器+本地模型一致','本地模型（待核对）'):
        print('##',h)
        for o in random.sample([o for o in G if o['how']==h and o['st']=='在招'],50): print(o['f'],'|',o['co'],'|',o['t'][:38],'|',o['fn'][:14])
