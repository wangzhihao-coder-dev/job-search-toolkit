from common import *
s=session(**{'Content-Type':'application/json','Referer':'https://join.qq.com/post.html'})
def q(**f):
    out={};pi=1;cnt=0
    while True:
        body={"projectIdList":[],"projectMappingIdList":[],"keyword":"","bgList":[],"workCountryType":0,"workCityList":[],"recruitCityList":[],"positionFidList":[],"pageIndex":pi,"pageSize":100};body.update(f)
        r=req(s,'POST','https://join.qq.com/api/v1/position/searchPosition',json=body); d=r.json()['data']; pl=d.get('positionList') or []
        cnt=d.get('count')
        for p in pl: out[p['postId']]=p
        if len(pl)<100: break
        pi+=1
    print(f,cnt,len(out)); return out,cnt
lst={}
a,_=q(); lst.update(a)
for ct in (1,2):
    for bg in sorted({b for p in a.values() for b in (p.get('bgs') or '').split()}):
        o,c=q(workCountryType=ct,bgList=[bg]) if False else ({},0)
pids=sorted({p['projectId'] for p in a.values()}); fams=sorted({p['positionFamily'] for p in a.values() if p.get('positionFamily')})
print(pids,fams)
for kw in ['']:
    for fam in list(range(0,25)):
        o,c=q(positionFidList=[fam]); lst.update(o)
for pm in list(range(1,12)):
    o,c=q(projectIdList=[pm]); lst.update(o)
    o,c=q(projectMappingIdList=[pm]); lst.update(o)
for kw in ['工程师','算法','研究','产品','运营','策划','设计','美术','市场','游戏','AI','大模型','安全','测试','数据','实习','人力','财务','法务','投资','咨询','销售','客户端','后台','前端','运维','硬件','音频','项目','内容','商务','行政','分析','Agent','多模态','云','广告','微信','语音','金融']:
    o,c=q(keyword=kw); n=len(lst); lst.update(o); print('  +',len(lst)-n)
print('unique',len(lst))
save_raw('腾讯',{'list':list(lst.values())})
det={}
for i,pid in enumerate(lst):
    try:
        r=req(s,'GET',f'https://join.qq.com/api/v1/jobDetails/getJobDetailsByPostId?postId={pid}')
        det[pid]=r.json().get('data') if r else None
    except Exception as e: print(e)
save_raw('腾讯',{'list':list(lst.values()),'details':det}); print('DONE',len(det))
