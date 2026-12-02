from emb import *
import pickle
m=pickle.load(open(os.path.join(R,'_clf.pkl'),'rb')); G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8')); K={}
for o in G: K.setdefault(key(o),o)
Z=np.load(P,allow_pickle=True); ks=[str(k) for k in Z['ks']]; X=Z['X']; X=X/np.linalg.norm(X,axis=1,keepdims=True); ix={k:i for i,k in enumerate(ks)}
pr=m.predict_proba(X); F=os.path.join(R,'_vote.json'); C=json.load(open(F,encoding='utf-8')) if os.path.exists(F) else {}
todo=[k for k in ks if k in K and not rule2(k.split('|')[0],K[k]['fn']) and pr[ix[k]].max()<.6 and k not in C]
todo.sort(key=lambda k:{'在招':0,'疑似过期':1,'已截止':2}[K[k]['st']]); todo=todo[:int(sys.argv[1])] if len(sys.argv)>1 else todo
D={n:d for n,d in CAT}
def one(k):
    p=pr[ix[k]]; top=[m.classes_[i] for i in p.argsort()[::-1][:4]]; opt=list(dict.fromkeys(top+['综合管培/其他']))
    o=K[k]; d=re.sub(r'\s+',' ',o['duty']); d=re.sub(r'^团队介绍[:：].{0,150}','',d)[:130]
    u='岗位：'+k.split('|')[0]+(f"\n官网原分类：{k.split('|')[1]}" if k.split('|')[1] else '')+(f'\n职责：{d}' if d else '')+'\n可选类别：\n'+'\n'.join(f'- {n}：{D[n]}' for n in opt)
    b={'model':MODEL,'stream':False,'think':False,'keep_alive':'2h','messages':[{'role':'system','content':'你是岗位分类器。只按岗位实际做的工作，从可选类别里选最合适的一个。做平台、系统、Infra研发的归软件开发，做模型和算法本身的才归算法/AI。'},{'role':'user','content':u}],'format':{'type':'object','properties':{'类别':{'type':'string','enum':opt}},'required':['类别']},'options':{'temperature':0,'num_ctx':2048,'num_predict':40}}
    for _ in range(3):
        try: return json.loads(requests.post(API,json=b,timeout=200,proxies={'http':None,'https':None}).json()['message']['content'])['类别']
        except Exception: time.sleep(1)
    return ''
print('待判',len(todo),flush=True); t0=time.time()
with cf.ThreadPoolExecutor(6) as ex:
    for n,(k,x) in enumerate(zip(todo,ex.map(one,todo)),1):
        if x: C[k]=[x,m.classes_[pr[ix[k]].argmax()],float(pr[ix[k]].max())]
        if n%200==0: json.dump(C,open(F,'w',encoding='utf-8'),ensure_ascii=False); print(n,round(n/(time.time()-t0),1),flush=True)
json.dump(C,open(F,'w',encoding='utf-8'),ensure_ascii=False); print('DONE',len(C))
