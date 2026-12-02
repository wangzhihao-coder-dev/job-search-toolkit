---
name: douyin-interview-analysis
description: 当用户贴出抖音分享链接或分享文本，想拿到视频逐字稿，或把面经/面试视频整理成「问题-回答-知识点」笔记时使用。
---

# 抖音面经视频 → 逐字稿 → 面经解析

把一条抖音视频下载到本地，用 faster-whisper 转成带时间戳的中文逐字稿，再按面试题逐条整理。

## 准备（只需一次）

```bash
pip install requests faster-whisper imageio-ffmpeg numpy
```

首次转写会自动下载 Whisper 模型（medium 约 1.5 GB）。CPU 即可运行，10 分钟的视频大约需要几分钟。

## 步骤

1. 从用户消息里取出整段分享文本或链接（`v.douyin.com/xxxx` 短链，或 `douyin.com/video/<id>`），原样传给脚本，不用自己截取。
2. 下载视频（在本 skill 的 `scripts/` 目录下运行）：
   ```bash
   python douyin_fetch.py "<分享文本或链接>" --out output
   ```
   得到 `output/<id>.mp4` 和 `output/<id>.json`（标题、作者、时长、直链）。
3. 转写：
   ```bash
   python transcribe.py output/<id>.mp4
   ```
   得到 `output/<id>_transcript.txt`，每行 `[mm:ss] 文本`。机器较慢时可加 `--model small`。
4. 修正常见转写错字，例如：扎拉=Java，rank=RAG，Long Graph=LangGraph，longchain=LangChain，曹位=槽位，scammer=schema，节色=JSON，金牌=精排，造生=噪声，fuel short=few-shot，快入=query，N122 circle=NL2SQL。拿不准的标「不确定」，不要编造。
5. 按用户要求整理。如果是面经或面试视频，逐题输出：

   ```markdown
   ## Q1. <面试官的问题>
   - **回答要点**：<视频里候选人/博主怎么答的，保留关键原话和时间戳>
   - **背后考察的知识点**：<这题真正想考什么>
   - **更好的答法**：<补充视频里没讲到的要点，标明是补充>
   - **延伸学习**：<相关概念、可以看的资料>
   ```

   最后加一段「整体总结」：这场面试的岗位方向、难度、高频考点，以及准备建议。

## 注意

- 只处理用户自己提供的链接，下载内容仅供个人学习；不要把视频或逐字稿原文二次发布。
- 解析原理：短链 302 跳转拿到视频 id，再用手机 UA 请求 `iesdouyin.com/share/video/<id>/`，读取页面里的 `window._ROUTER_DATA`。第一次请求常常只返回空壳页和访客 cookie，同一会话再请求一次才有数据，脚本已自动重试。脚本不伪造签名、不处理验证码。
- 视频直链带签名，会过期，失效了就重新运行下载。
- 报「多次请求都没有 videoInfoRes」：页面改版或当前 IP 被限制，换网络或稍后再试。
- 报「详情里没有 play_addr」：这是图文作品，不是视频。
- 有些云端或公司网络会拦截抖音域名，这时在自己电脑上运行，或手动下载 mp4 后直接跑第 3 步。
