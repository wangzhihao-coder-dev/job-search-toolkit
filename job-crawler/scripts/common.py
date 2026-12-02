import requests, time, random, json, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
RAW=os.environ.get('JOB_RAW_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'raw_全岗位')
os.makedirs(RAW,exist_ok=True)
NORM=os.path.join(os.path.dirname(os.path.abspath(__file__)),'norm')
KEYWORDS=['']
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
def session(**h):
    s=requests.Session(); s.headers.update({'User-Agent':UA,'Accept':'application/json, text/plain, */*'}); s.headers.update(h); return s
def req(s,method,url,retries=4,**kw):
    for i in range(retries):
        time.sleep(random.uniform(0.5,1.0))
        try:
            r=s.request(method,url,timeout=30,**kw)
            if r.status_code==200: return r
            print('  HTTP',r.status_code,url[:120])
        except Exception as e: print('  ERR',e,url[:120])
        time.sleep(2*(i+1))
    return None
def save_raw(company,obj):
    with open(os.path.join(RAW,company+'.json'),'w',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=1)
def save_norm(company,rows):
    with open(os.path.join(NORM,company+'.json'),'w',encoding='utf-8') as f: json.dump(rows,f,ensure_ascii=False,indent=1)
KW_RE=re.compile(r'agent|智能体|agentic',re.I)
NONTECH_RE=re.compile(r'产品经理|产品专家|产品策划|产品运营|用户运营|内容运营|商业运营|运营专员|运营实习生|运营经理|销售|设计师|视觉设计|交互设计|UI设计|HRBP|招聘专员|商务|BD|主播|游戏策划')
def title_kw(t): return bool(KW_RE.search(t or ''))
REQ_SPLIT=re.compile(r'岗位要求|任职要求|职位要求|工作要求|任职资格|岗位任职要求|职位任职要求')
def jd_substantive(jd):
    jd=jd or ''
    duty=REQ_SPLIT.split(jd,1)[0]
    return len(KW_RE.findall(duty))>=4 or len(KW_RE.findall(jd))>=8
def clean(t):
    if t is None: return ''
    t=re.sub(r'<br\s*/?>','\n',str(t),flags=re.I); t=re.sub(r'</p>|</li>|</div>','\n',t,flags=re.I); t=re.sub(r'<[^>]+>','',t)
    t=t.replace('&nbsp;',' ').replace('&amp;','&').replace('&lt;','<').replace('&gt;','>').replace('\r\n','\n').replace('\r','\n')
    t=re.sub(r'\n[ \t]*\n+','\n',t)
    return t.strip()
def city_join(lst):
    out=[]
    for c in lst:
        c=(c or '').strip().replace('总部','').replace('市','') if c else ''
        if c and c not in out: out.append(c)
    return '/'.join(out)
