# 一键更新岗位库：抓取 -> 补 JD -> 合并 -> 治理 -> 职能分类 -> 导出 Excel
# 用法：
#   python run_all.py              全流程
#   python run_all.py crawl        只抓取列表
#   python run_all.py detail       只补 JD / 部门等详情
#   python run_all.py build        只做合并、治理、分类和导出（用已有 raw 数据）
#   python run_all.py crawl bd tx  只跑指定脚本（不带 .py）
# 每个脚本单独起进程，失败只记日志不中断；日志在 ../logs/
import os,sys,subprocess,shutil,time,datetime
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
RAW=os.environ.get('JOB_RAW_DIR') or os.path.join(ROOT,'raw_全岗位'); LOG=os.path.join(ROOT,'logs')
os.makedirs(RAW,exist_ok=True); os.makedirs(LOG,exist_ok=True)

# 第一次运行时，把仓库自带的状态文件（行政区划表、已训练的职能分类器、历史分类结果）放进数据目录
for f in os.listdir(os.path.join(ROOT,'state')):
    if not os.path.exists(os.path.join(RAW,f)): shutil.copy(os.path.join(ROOT,'state',f),RAW)

CRAWL=[  # 列表抓取：每个脚本负责一类招聘系统或一家公司，结果写到 raw_全岗位/<公司>.json
 'bd','tx','ali','ant','baidu','jd','mt','bili',            # 互联网大厂官网
 'eng_feishu','eng_zhiye','eng_moka','eng_wd','eng_fo',     # 飞书招聘 / 智联智园 / Moka / Workday / 外企官网
 'eng_custom','eng_custom2','eng_custom3','hw',             # 自建系统的公司（快手、小红书、网易、华为等）
 'eng_bank','eng_bank2','eng_bank3','eng_icbc','eng_tel','eng_byd','eng_fix',  # 银行、运营商、车企等
]
DETAIL=['hot_detail','moka_detail','moka_bu','moka_dep','geely_bu','mt_dep','hw_jd','icbc_jd','ccb_jd','rest_jd','jd_fix']
BUILD=['build','govern','classify_new','make_clean','make_live']

def run(name,timeout=3*3600):
    log=os.path.join(LOG,f'{name}.log'); t=time.time()
    print(f'[{datetime.datetime.now():%H:%M:%S}] {name} ...',flush=True)
    env=dict(os.environ,PYTHONIOENCODING='utf-8',JOB_RAW_DIR=RAW)
    try:
        with open(log,'w',encoding='utf-8') as f:
            rc=subprocess.run([sys.executable,os.path.join(HERE,name+'.py')],cwd=HERE,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=timeout).returncode
    except subprocess.TimeoutExpired: rc='timeout'
    print(f'    -> {"OK" if rc==0 else "FAIL("+str(rc)+")"}  {time.time()-t:.0f}s  日志 {log}',flush=True)
    return rc==0

if __name__=='__main__':
    a=sys.argv[1:]; stage=a[0] if a and a[0] in('crawl','detail','build') else 'all'; only=a[1:] if stage!='all' else a
    plan=[]
    if stage in('all','crawl'): plan+=CRAWL
    if stage in('all','detail'): plan+=DETAIL
    if stage in('all','build'): plan+=BUILD
    if only: plan=[p for p in plan if p in only]
    bad=[p for p in plan if not run(p)]
    print('\n完成。失败的脚本：',bad or '无')
    if bad: print('失败多半是官网改版或接口加了校验。打开对应日志看报错，再改那一个脚本即可，其他公司的数据不受影响。')
