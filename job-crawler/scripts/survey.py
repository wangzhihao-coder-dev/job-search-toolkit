import os
import sys,json,asyncio,re
from playwright.async_api import async_playwright
sys.stdout.reconfigure(encoding='utf-8')
L=[l.strip().split() for l in open(sys.argv[1],encoding='utf-8') if l.strip()]
PLAT=['mokahr','zhiye.com','italent','feishu','myworkdayjobs','hotjob','51job','zhaopin.com','chinahr','dayee','eightfold','smartrecruiters','successfactors','oraclecloud','greenhouse','yingjiesheng','iguopin','beisen','avature','phenom','nowcoder','liepin','hirede','wintalent']
def pd(r):
    try: return (r.request.post_data or '')[:150]
    except Exception: return ''
async def one(sem,b,name,url):
    async with sem:
        ctx=await b.new_context(ignore_https_errors=True,locale='zh-CN'); pg=await ctx.new_page(); xs=[];hosts=set()
        async def onr(r):
            h=r.url
            for p in PLAT:
                if p in h: hosts.add(p)
            if r.request.resource_type in('xhr','fetch'):
                try: t=await r.text()
                except Exception: t=''
                if t[:1] in '{[': xs.append((len(t),r.request.method,h[:150],pd(r)))
        pg.on('response',lambda r: asyncio.ensure_future(onr(r)))
        o=[f'### {name} {url}']
        try:
            await pg.goto(url,timeout=60000,wait_until='domcontentloaded'); await pg.wait_for_timeout(7000)
            o.append('  -> '+pg.url+' | '+(await pg.title())[:50])
            ls=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.innerText.trim().slice(0,14)+' '+a.href).filter(x=>/校园|实习|校招|应届|招聘|campus|intern|student|job|zhiye|moka|feishu|workday/i.test(x)).slice(0,14)")
            for l in dict.fromkeys(ls): o.append('     a '+l[:150])
        except Exception as e: o.append('  ERR '+str(e)[:120].replace('\n',' '))
        o.append('  plat '+','.join(hosts))
        for x in sorted(xs,reverse=True)[:6]: o.append('  xhr '+' '.join(map(str,x)))
        print('\n'.join(o),flush=True)
        await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel=os.environ.get('PW_CHANNEL','msedge') or None,headless=True); sem=asyncio.Semaphore(3)
        await asyncio.gather(*[one(sem,b,l[0],l[1]) for l in L]); await b.close()
asyncio.run(main())
