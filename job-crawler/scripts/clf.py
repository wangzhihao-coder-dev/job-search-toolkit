from emb import *
G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8')); K={}
for o in G: K.setdefault(key(o),o)
Z=np.load(P,allow_pickle=True); ks=[str(k) for k in Z['ks']]; X=Z['X']; X=X/np.linalg.norm(X,axis=1,keepdims=True)
lab=[rule2(k.split('|')[0],K[k]['fn']) if k in K else '' for k in ks]
tr=[i for i,l in enumerate(lab) if l]; te=[i for i,l in enumerate(lab) if not l]
y=np.array([lab[i] for i in tr]); m=LogisticRegression(C=4,max_iter=400,class_weight='balanced')
from sklearn.model_selection import train_test_split
a,b=train_test_split(np.arange(len(tr)),test_size=.15,random_state=0,stratify=y); m.fit(X[tr][a],y[a]); print('规则标签留出集',m.score(X[tr][b],y[b]),len(a),len(b))
m.fit(X[tr],y); pr=m.predict_proba(X[te]); best=pr.argmax(1); conf=pr.max(1)
import pickle; pickle.dump(m,open(os.path.join(R,'_clf.pkl'),'wb'))
json.dump({ks[i]:[m.classes_[b],float(c)] for i,b,c in zip(te,best,conf)},open(os.path.join(R,'_clf_pred.json'),'w',encoding='utf-8'),ensure_ascii=False)
print('待判',len(te),[(t,round(float((conf>=t).mean()),2)) for t in (.3,.4,.5,.6,.7,.8)])
g=[l.strip().rsplit('=',1) for l in open('gold.txt',encoding='utf-8') if '=' in l]; gx=embed([q[0].replace('|',' ') for q in g]); gx/=np.linalg.norm(gx,axis=1,keepdims=True)
p=m.predict_proba(gx); r=[rule2(*q[0].split('|')) for q in g]; pb=m.classes_[p.argmax(1)]
print('金标:分类器全量',sum(a==q[1] for a,q in zip(pb,g)),len(g),'非规则',sum(a==q[1] for a,q,z in zip(pb,g,r) if not z),sum(not z for z in r))
for a,q,z,c in zip(pb,g,r,p.max(1)):
    if a!=q[1]: print(' x',q[0],a,round(float(c),2),'应',q[1])
