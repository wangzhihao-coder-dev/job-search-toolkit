from llm_func import *
from func_rule import rule2
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
P=os.path.join(R,'_emb.npz')
def embed(L):
    out=[]
    for i in range(0,len(L),128):
        r=requests.post(API.replace('/api/chat','/api/embed'),json={'model':'bge-m3','input':L[i:i+128],'keep_alive':'1h'},proxies={'http':None,'https':None},timeout=600).json()['embeddings']; out+=r
        if i%6400==0: print(i,len(L),flush=True)
    return np.array(out,dtype='float32')
def txt(k,o):
    d=re.sub(r'\s+',' ',o['duty']); d=re.sub(r'^团队介绍[:：].{0,120}','',d)[:80]
    return k.split('|')[0]+(' '+k.split('|')[1] if k.split('|')[1] else '')+(' '+d if d else '')
if __name__=='__main__':
    G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8')); K={}
    for o in G: K.setdefault(key(o),o)
    ks=list(K); X=embed([txt(k,K[k]) for k in ks]); np.savez(P,X=X,ks=np.array(ks)); print('DONE',X.shape)
