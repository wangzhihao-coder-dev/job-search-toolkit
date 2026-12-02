"""抖音分享链接 -> 视频文件 + 元信息 JSON（只依赖 requests）

用法: python douyin_fetch.py "<分享文本或链接>" --out <目录>

解析方法（2026-12-01 实测）:
  1. v.douyin.com 短链 302 -> Location 里的 /video/<id>。
  2. 手机 UA 请求 https://www.iesdouyin.com/share/video/<id>/ ，
     解析 HTML 内嵌的 window._ROUTER_DATA：
     loaderData["video_(id)/page"].videoInfoRes.item_list[0]。
     注意：无 cookie 的首次请求通常只返回空壳（没有 videoInfoRes），但会下发
     普通访客 cookie ttwid；用同一个 Session 再请求一次就有完整数据。
     代码里对此做少量重试，不伪造签名、不处理验证码。
  3. video.play_addr.url_list 里的 /playwm/ 换成 /play/，跟随重定向下载。
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
SHARE = "https://www.iesdouyin.com/share/video/{}/"
ID_RE = re.compile(r"/(?:video|note)/(\d{15,20})")
ATTEMPTS = 6


class FetchError(Exception):
    pass


def resolve_id(session, text):
    m = re.search(r"https?://(?:www\.|m\.)?(?:ies)?douyin\.com/(?:share/)?video/(\d{15,20})", text)
    if m:
        return m.group(1)
    m = re.search(r"https?://v\.douyin\.com/[\w-]+/?", text)
    if not m:
        raise FetchError("没有找到 v.douyin.com 短链或 douyin.com/video/<id> 链接")
    url = m.group(0)
    for _ in range(5):  # 逐跳跟随，拿到 id 就停
        r = session.get(url, allow_redirects=False, timeout=20)
        loc = r.headers.get("Location")
        if not loc:
            break
        url = urljoin(url, loc)
        m = ID_RE.search(url)
        if m:
            return m.group(1)
    raise FetchError(f"短链没有跳转到视频页（可能已失效）: {url}")


def parse_detail(html, vid):
    """从 _ROUTER_DATA 取 aweme 详情；页面是空壳时返回 None。"""
    m = re.search(r"window\._ROUTER_DATA\s*=\s*", html)
    if not m:
        return None
    try:
        data, _ = json.JSONDecoder().raw_decode(html, m.end())
    except ValueError:
        return None
    for page in (data.get("loaderData") or {}).values():
        info = page.get("videoInfoRes") if isinstance(page, dict) else None
        if not info:
            continue
        for item in info.get("item_list") or []:
            if str(item.get("aweme_id")) == vid:
                return item
        if info.get("filter_list"):
            raise FetchError(f"视频不可见（已删除/私密/受限）: {info['filter_list']}")
    return None


def fetch_detail(session, vid):
    for i in range(ATTEMPTS):
        if i:
            time.sleep(2)
        r = session.get(SHARE.format(vid), timeout=20)
        r.raise_for_status()
        item = parse_detail(r.content.decode("utf-8", "replace"), vid)
        if item:
            return item
        print(f"  第 {i + 1} 次返回空壳页，重试…", file=sys.stderr)
    raise FetchError("多次请求都没有 videoInfoRes：页面改版，或当前 IP 被限制")


def download(session, urls, dest):
    part = dest.with_name(dest.name + ".part")
    last = None
    for url in urls:
        try:
            with session.get(url, stream=True, timeout=(20, 60)) as r:
                r.raise_for_status()
                if "video" not in r.headers.get("Content-Type", ""):
                    raise FetchError(f"返回的不是视频: {r.headers.get('Content-Type')}")
                total = int(r.headers.get("Content-Length") or 0)
                with open(part, "wb") as f:
                    for chunk in r.iter_content(1 << 18):
                        f.write(chunk)
                size = part.stat().st_size
                if not size or (total and size != total):
                    raise FetchError(f"下载不完整: {size}/{total}")
                part.replace(dest)
                return r.url
        except (requests.RequestException, FetchError) as e:
            last = e
            print(f"  下载失败，换下一个地址: {e}", file=sys.stderr)
    part.unlink(missing_ok=True)
    raise FetchError(f"全部下载地址失败: {last}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("text", help="分享文本或链接")
    ap.add_argument("--out", default="output")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = UA
    try:
        vid = resolve_id(session, a.text)
        print("video id:", vid)
        item = fetch_detail(session, vid)
        video = item.get("video") or {}
        raw = (video.get("play_addr") or {}).get("url_list") or []
        if not raw:
            raise FetchError("详情里没有 play_addr（可能是图文作品）")
        # 优先无水印地址，失败再退回原地址
        urls = list(dict.fromkeys([u.replace("/playwm/", "/play/") for u in raw] + raw))
        dest = out / f"{vid}.mp4"
        final = download(session, urls, dest)
    except (FetchError, requests.RequestException) as e:
        sys.exit(f"失败: {e}")
    dur = video.get("duration") or 0  # 毫秒
    meta = {
        "id": vid,
        "title": item.get("desc"),
        "author": (item.get("author") or {}).get("nickname"),
        "duration_seconds": dur / 1000,
        "video_url": final,
        "source_urls": urls,
        "file": str(dest.resolve()),
    }
    (out / f"{vid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), "utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
