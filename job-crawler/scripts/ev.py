import sys,time
from llm_func import *
from func_rule import rule2
G=[l.strip().rsplit('=',1) for l in open('gold.txt',encoding='utf-8') if '=' in l]
def f(g):
    t,h=g[0].split('|'); r=rule2(t,h)
    return (r,'规则') if r else (ask1(t+(f'（原分类:{h}）' if h else '')),'模型')
t=time.time()
with cf.ThreadPoolExecutor(6) as ex: A=list(ex.map(f,G))
print('规则',sum(a[1]=='规则' for a in A),sum(a[0]==g[1] for a,g in zip(A,G) if a[1]=='规则'),'模型',sum(a[1]=='模型' for a in A),sum(a[0]==g[1] for a,g in zip(A,G) if a[1]=='模型'),round(time.time()-t))
[print('  x',g[0],'|',a,'| 应',g[1]) for a,g in zip(A,G) if a[0]!=g[1]]
