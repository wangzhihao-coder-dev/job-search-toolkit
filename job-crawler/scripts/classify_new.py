# 给新出现的岗位归类：关键词 -> 分类器 -> 没把握的交给 Qwen3 4B。已有结果不重跑
from emb import *
import pickle
m=pickle.load(open(os.path.join(R,'_clf.pkl'),'rb')); G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8'))
PP=os.path.join(R,'_clf_pred.json'); VP=os.path.join(R,'_vote.json')
PR=json.load(open(PP,encoding='utf-8')) if os.path.exists(PP) else {}; V=json.load(open(VP,encoding='utf-8')) if os.path.exists(VP) else {}; K={}
for o in G:
    k=key(o)
    if k not in PR and k not in V and not rule2(k.split('|')[0],o['fn']): K.setdefault(k,o)
ks=list(K); print('新增待判',len(ks))
BASE=API.replace('/api/chat','')
def emb1(L):
    out=[]
    for i in range(0,len(L),64): out+=requests.post(BASE+'/api/embed',json={'model':'bge-m3','input':L[i:i+64]},proxies={'http':None,'https':None},timeout=600).json()['embeddings']
    return np.array(out,dtype='float32')
if ks:
    X=emb1([txt(k,K[k]) for k in ks]); X/=np.linalg.norm(X,axis=1,keepdims=True); pr=m.predict_proba(X); D={n:d for n,d in CAT}
    low=[]
    for i,k in enumerate(ks):
        PR[k]=[m.classes_[pr[i].argmax()],float(pr[i].max())]
        if pr[i].max()<.6: low.append(i)
    print('交给本地模型',len(low))
    def one(i):
        k=ks[i]; opt=list(dict.fromkeys([m.classes_[j] for j in pr[i].argsort()[::-1][:4]]+['综合管培/其他'])); d=re.sub(r'\s+',' ',K[k]['duty'])[:130]
        u='岗位：'+k.split('|')[0]+(f"\n官网原分类：{k.split('|')[1]}" if k.split('|')[1] else '')+(f'\n职责：{d}' if d else '')+'\n可选类别：\n'+'\n'.join(f'- {n}：{D[n]}' for n in opt)
        b={'model':MODEL,'stream':False,'think':False,'messages':[{'role':'system','content':'你是岗位分类器。只按岗位实际做的工作，从可选类别里选最合适的一个。做平台、系统、Infra研发的归软件开发，做模型和算法本身的才归算法/AI。'},{'role':'user','content':u}],'format':{'type':'object','properties':{'类别':{'type':'string','enum':opt}},'required':['类别']},'options':{'temperature':0,'num_ctx':2048,'num_predict':40}}
        try: return json.loads(requests.post(API,json=b,timeout=200,proxies={'http':None,'https':None}).json()['message']['content'])['类别']
        except Exception: return ''
    with cf.ThreadPoolExecutor(2) as ex:
        for i,x in zip(low,ex.map(one,low)):
            if x: V[ks[i]]=[x,PR[ks[i]][0],PR[ks[i]][1]]
    json.dump(PR,open(PP,'w',encoding='utf-8'),ensure_ascii=False); json.dump(V,open(VP,'w',encoding='utf-8'),ensure_ascii=False)
print('DONE')
