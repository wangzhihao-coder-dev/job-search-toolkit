import requests,time,sys,random,concurrent.futures as cf
sys.stdout.reconfigure(encoding='utf-8')
from llm_func import *
G=json.load(open(os.path.join(R,'_gov.json'),encoding='utf-8')); random.seed(1); S=random.sample(G,128)
def q(it,n,fmt):
    u='\n'.join(f'{i+1}. {t}' for i,t in enumerate(it))
    b={'model':MODEL,'stream':False,'think':False,'messages':[{'role':'system','content':SYS.replace('只输出JSON数组，按顺序给出每个岗位的类别编号。','按顺序给出每个岗位的类别编号，只输出数字，用逗号分隔，不要别的内容。') if not fmt else SYS},{'role':'user','content':u+f'\n\n共{n}个岗位，输出{n}个数字。'}],'options':{'temperature':0,'num_ctx':4096,'num_predict':90}}
    r=requests.post(API,json=b,timeout=170,proxies={'http':None,'https':None}).json(); return r
for n,par in ((16,1),(16,4)):
    t=time.time(); B=[S[i:i+n] for i in range(0,64,n)]
    with cf.ThreadPoolExecutor(par) as ex: rs=list(ex.map(lambda b:q([text(o,key(o)) for o in b],n,False),B))
    print(n,par,round(64/(time.time()-t),2),'条/s',[r['message']['content'][:70] for r in rs][:2],rs[0]['eval_count'],rs[0]['eval_duration']/1e9,rs[0].get('prompt_eval_duration',0)/1e9)
