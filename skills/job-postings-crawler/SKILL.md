---
name: job-postings-crawler
description: 当用户想更新或扩充「大公司校招/实习岗位库」时使用：从 600+ 家公司官网招聘系统抓取岗位列表和 JD，清洗、按 20 个职能分类，导出可筛选的 Excel。
---

# 岗位库抓取与更新

本 skill 驱动仓库里的 `job-crawler/`，把各公司官网的校招、实习岗位抓下来，合并成一张表。
数据来自各公司公开的招聘官网接口，不登录、不破解验证码、不绕过签名。

## 准备（只需一次）

1. 在仓库根目录安装依赖：
   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   ```
2. Windows 上默认用系统自带的 Edge 跑无头浏览器。macOS / Linux 设置 `PW_CHANNEL=`（空值）改用 Playwright 自带的 Chromium。
3. 职能分类需要本地 [Ollama](https://ollama.com)：
   ```bash
   ollama pull bge-m3      # 向量，用于分类器
   ollama pull qwen3:4b    # 小模型，复核分类器没把握的岗位
   ```
   默认地址 `http://127.0.0.1:11434`，可用环境变量 `OLLAMA_API`、`FUNC_MODEL` 改。
   没有 Ollama 也能跑：关键词规则能命中的岗位照常分类，其余标成「未判」。

## 更新数据

在 `job-crawler/scripts/` 下运行：

```bash
python run_all.py            # 全流程：抓列表 -> 补 JD -> 合并 -> 治理 -> 分类 -> 导出
python run_all.py crawl      # 只抓列表
python run_all.py crawl bd tx   # 只重抓字节、腾讯
python run_all.py detail     # 只补 JD、部门等详情
python run_all.py build      # 不联网，用已有数据重新合并、分类、导出
```

- 原始数据写在 `job-crawler/raw_全岗位/`（可用 `JOB_RAW_DIR` 改位置），每家公司一个 JSON。
- 每个脚本的输出在 `job-crawler/logs/<脚本名>.log`。
- 最终结果：
  - `job-crawler/大公司岗位_清洗版_JD补全.xlsx`：全部岗位，分「在招 / 疑似过期 / 已截止 / 没抓到的公司」几个表
  - `job-crawler/大公司岗位_在招_含JD_互联网科技.xlsx`、`..._其他行业.xlsx`：只含在招岗位

全量抓取要几个小时（字节、国聘、Workday 类外企最慢）。只想更新几家时用 `crawl <脚本名>` 再跑 `build`。

## 流水线

| 阶段 | 脚本 | 作用 |
|---|---|---|
| 抓列表 | `bd` `tx` `ali` `ant` `baidu` `jd` `mt` `bili` | 字节、腾讯、阿里、蚂蚁、百度、京东、美团、B 站官网 |
| | `eng_feishu` `eng_zhiye` `eng_moka` `eng_wd` `eng_fo` | 通用引擎：飞书招聘、智联智园、Moka、Workday、其他外企官网，一个引擎覆盖几十家公司 |
| | `eng_custom*` `hw` `eng_bank*` `eng_icbc` `eng_tel` `eng_byd` `eng_fix` | 自建招聘系统的公司：快手、小红书、网易、华为、各银行、中国电信、比亚迪、汇丰、宝洁、德勤等 |
| 补详情 | `hot_detail` `moka_detail` `moka_bu` `moka_dep` `geely_bu` `mt_dep` `*_jd` `jd_fix` | 列表里没有 JD 或部门的，逐条补抓 |
| 合并 | `build`（依赖 `build1`） | 把各家字段统一成一张表 → `_all.json` |
| 治理 | `govern` | 去重、拆分职责/要求、标准化城市、届别、学历，判定在招/过期 → `_gov.json` |
| 分类 | `classify_new`（依赖 `func_rule` `emb` `llm_func`） | 关键词规则 → 逻辑回归分类器（bge-m3 向量）→ 没把握的交给 qwen3:4b。已有结果缓存在 `_clf_pred.json`、`_vote.json`，只判新岗位 |
| 导出 | `make_clean` `make_live` | 生成 Excel |

`state/` 里是首次运行会复制到数据目录的文件：行政区划代码表、训练好的分类器 `_clf.pkl`、历史分类结果。

## 加一家新公司

1. 先确认它用的招聘系统。`tools`类脚本可以帮忙探站：
   - `python ex.py <招聘页URL> [要点击的文字...]`：打印页面菜单、链接和 JSON 接口
   - `python netcap.py <URL> [过滤词]`：抓取页面发出的接口请求
   - `python survey.py <公司列表.txt>`：批量识别公司官网用的是 Moka / 飞书 / Workday 等哪种系统
2. 如果是已支持的系统，在对应引擎脚本的公司列表里加一行即可：
   - 飞书招聘：`eng_feishu.py` 的 `TEN`
   - 智联智园：`eng_zhiye.py` 的 `TEN`
   - Moka：`eng_moka.py` 的列表
   - Workday：`eng_wd.py` 的 `T`
3. 自建系统的公司，照 `tx.py`、`mt.py` 写一个新脚本：用 `common.session()` 和 `common.req()` 请求，最后 `save_raw('公司名', {'list': [...]})`。
4. 在 `build1.py` / `build.py` 里加一段把它的字段映射到统一格式（`add(行业, 公司, 岗位, 类型, 项目, 部门, 职能, 地点, JD, 发布, 截止, 链接)`），再把脚本名加到 `run_all.py` 的 `CRAWL`。

## 作为 Agent 运行时的做法

- 先跑 `python run_all.py`，跑完看失败列表。某个脚本失败只影响那一家公司，其他继续。
- 修失败脚本时先读它的日志。常见原因：官网改版换了接口路径或字段名、接口新加了 csrf/token（先 GET 一次首页拿 cookie 再请求）、需要浏览器渲染（改用 Playwright 抓接口）。
- 遇到验证码、登录墙或明确禁止抓取的站点，跳过并写进 `scripts/missing.json`，不要尝试绕过。
- 请求间已有 0.5–1 秒随机间隔和重试，不要调高并发。
- 修完只重跑那个脚本：`python run_all.py crawl <脚本名>`，再 `python run_all.py build`。
