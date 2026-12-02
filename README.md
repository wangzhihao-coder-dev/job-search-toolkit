![求职工具库](assets/banner.png)

# 求职工具库 · job-search-toolkit

给正在找校招、实习的同学准备的一套开源工具：

1. **大公司岗位库**：600+ 家公司官网的校招和实习岗位，约 4.9 万条，带岗位职责、任职要求和官网投递链接，按 20 个职能分好类，用 Excel 就能筛。
2. **岗位抓取 skill**：生成上面那张表的整套爬虫和清洗流程。数据过时了，自己跑一遍就能更新，也可以加上你关心的公司。
3. **抖音面经解析 skill**：贴一条抖音面经视频的分享链接，自动下载、转逐字稿，再按「问题 / 回答 / 考察点 / 更好的答法」整理成面经笔记。

两个 skill 都可以直接给 Claude Code 等 AI Agent 使用，也可以手动运行里面的 Python 脚本。

---

## 一、大公司岗位库

文件在 [`data/`](data/)，数据截至 **2026 年 12 月 1 日**。

| 文件 | 内容 |
|---|---|
| `大公司岗位_清洗版.xlsx` | 全部岗位。分「在招」「疑似过期」「已截止」「没抓到的公司」四个表，首页有按职能和公司的汇总 |
| `Agent岗位_实习与校招.xlsx` | 从大厂岗位里筛出来的 AI Agent 方向岗位（1300+ 条） |

**覆盖范围**（在招岗位 35,609 条，其中校招 29,080、实习 6,529）：

| 行业 | 公司数 | 在招岗位 |
|---|---|---|
| 互联网 / AI | 25 | 8,131 |
| 汽车 | 24 | 10,053 |
| 央企 / 国企 | 356 | 8,026 |
| 银行 / 金融 | 101 | 4,214 |
| 科技 / 硬件 / 制造 | 16 | 3,686 |
| 外企 | 34 | 905 |
| 医药医疗、消费 | 5 | 594 |

岗位较多的公司：字节跳动、吉利、中国人保、奇瑞、中国电信、比亚迪、蔚来、中国平安、中核、小米、腾讯、阿里巴巴、百度、小红书、宁德时代、美团、京东等。

**每条岗位的字段**：行业类型、公司、岗位名称、职能类别、招聘类型（校招/实习）、招聘项目、毕业届别、最低学历、国家/省份/城市、业务线/部门、岗位职责、岗位要求、发布日期、截止日期、状态、官网链接，以及一列空的「投递状态」方便你自己记录进度。

**怎么用**

- 用 Excel / WPS 打开，表头已开筛选。先筛「职能类别」和「城市」，再按「招聘类型」区分校招和实习。
- 「岗位职责」「岗位要求」可以直接复制给 AI，让它帮你对照改简历、准备面试。
- 投递一律点「链接」去公司官网，本仓库不提供投递服务。
- 「职能类别」是自动分类的，「职能判定方式」一列写了依据（关键词 / 分类器 / 本地模型）。标着「待核对」的可能分错。

## 二、岗位抓取 skill（自己更新数据）

代码在 [`job-crawler/`](job-crawler/)，说明在 [`skills/job-postings-crawler/SKILL.md`](skills/job-postings-crawler/SKILL.md)。

```bash
pip install -r requirements.txt
python -m playwright install chromium
cd job-crawler/scripts
python run_all.py            # 全流程：抓列表 -> 补 JD -> 合并 -> 治理 -> 分类 -> 导出 Excel
python run_all.py crawl bd tx && python run_all.py build   # 只更新字节、腾讯
```

- 支持的招聘系统：各大厂自建官网、飞书招聘、Moka、智联智园、Workday，以及各银行、央企的招聘站。一个通用引擎覆盖几十家公司，加新公司往往只要在列表里加一行。
- 清洗：去重、拆分职责和要求、统一城市和行政区划、识别届别和学历、根据截止日期和发布时间判断是否过期。
- 职能分类：关键词规则 → 用 bge-m3 向量训练的逻辑回归分类器 → 没把握的交给本地 qwen3:4b 复核（通过 [Ollama](https://ollama.com) 运行，不需要任何付费 API）。
- 每家公司单独一个脚本、单独日志，某个官网改版只影响它自己。

Windows 默认用系统 Edge 跑无头浏览器；macOS / Linux 先 `export PW_CHANNEL=` 改用 Playwright 自带的 Chromium。

**给 AI Agent 用**：把 `skills/job-postings-crawler` 复制到 `~/.claude/skills/`，然后对 Claude Code 说「帮我更新一下岗位库」或「把 XX 公司加进岗位库」。

## 三、抖音面经解析 skill

在 [`skills/douyin-interview-analysis/`](skills/douyin-interview-analysis/)。

```bash
pip install requests faster-whisper imageio-ffmpeg numpy
cd skills/douyin-interview-analysis/scripts
python douyin_fetch.py "7.99 复制打开抖音，看看【xxx的作品】... https://v.douyin.com/xxxx/" --out output
python transcribe.py output/<视频id>.mp4
```

得到带时间戳的逐字稿 `output/<视频id>_transcript.txt`。

**给 AI Agent 用**：把整个 `skills/douyin-interview-analysis` 文件夹复制到 `~/.claude/skills/`，之后直接把抖音分享文本发给 Claude Code，说「帮我整理这条面经」。它会下载、转写、修正技术术语的错别字（比如 rank → RAG、Long Graph → LangGraph），然后逐题整理：

```markdown
## Q1. 讲一下 RAG 的整体流程，召回效果不好怎么优化？
- 回答要点：……（03:12）
- 背后考察的知识点：……
- 更好的答法：……
- 延伸学习：……
```

全程本地运行，转写用开源的 faster-whisper，CPU 就能跑，不需要 API Key。

---

## 目录结构

```
.
├── data/                              岗位数据（Excel）
├── job-crawler/
│   ├── scripts/                       爬虫、清洗、分类、导出脚本，入口 run_all.py
│   └── state/                         行政区划表、训练好的职能分类器等
├── skills/
│   ├── job-postings-crawler/          岗位抓取 skill
│   └── douyin-interview-analysis/     抖音面经解析 skill（含脚本）
├── DISCLAIMER.md                      数据来源与使用说明
└── requirements.txt
```

## 数据来源与免责声明

岗位信息全部来自各公司公开的招聘官网，版权归原公司所有，仅供求职者个人查阅和学习。信息可能已经变化，一切以公司官网为准。爬虫只请求公开接口，带有限速，不登录、不破解验证码。详见 [DISCLAIMER.md](DISCLAIMER.md)。

如果你是相关公司并希望删除某些内容，请提 Issue，我会尽快处理。

## 贡献

欢迎提 Issue 或 PR：补充新公司、修复官网改版导致的抓取失败、改进职能分类规则，或者分享你用面经 skill 整理出的笔记。

## 许可

代码使用 [MIT License](LICENSE)。岗位数据的版权归各招聘方所有，不在 MIT 许可范围内。

作者：王志浩
