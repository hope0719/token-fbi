# Token FBI 项目长期记忆（2026-12-20 精简重写）

> 逐条改档流水账在 `.workbuddy/memory/YYYY-MM-DD.md`；本文件只留**生效规则**。当日最新口径见最近 3 天日志。

## 一、数据结构
- 唯一数据源 `data.json`（`build.py` → `dist/`）。容器：`items`（收录）/`watchlist`（观望，渲染官网+原因）/`retired`（下架）/`hidden`（**完全不渲染**）。后三者不计 `total`。
- 字段：name/vendor/category(model|tool|event)/free_type(长期免费|注册赠送|限时活动|每日赠送|免费层|付费中转)/quota/validity/region/gates/note/sponsored/entry_url/intel_url/modality/last_verified/update_source/detail_slug/added。
- `card_style:"red"` 整卡红渐变；`card_promo` 名称下蓝字卖点；`guide` 详情页图文教程 + 自动 📖 chip。
- 邀请码：`signup` 死字段。用 `invite_text`+`invite_url`+`invite_code`，仅详情页「专属邀请」渲染。
- 推广链接：写 `promo_url`(+`promo_net`)，**不改 `entry_url`**；CTA 走 `/go/<中文slug>/`（302+meta refresh，rel=sponsored）；发布版经 `PROMO_FIELDS` 过滤；中文参数 percent-encode。
- watchlist+retired 详情页注入 `noindex, follow`，sitemap 只收在架（两处同步改）。观望区渲染「复核 YYYY-MM-DD」，来源 last_verified→added→reason 日期，缺失写「待复核」。
- hidden：整条迁入 + `hidden_at`+`hidden_reason`，`total`−1；`build.py` 有 `pub.pop("hidden")`。

## 二、硬规则
1. **`gates`/`note`/`card_promo` 只许人工写**，自动更新一律空；`build.py` 按 `auto_src`（update_source 以「自动更新」开头）拦截。现存人工内容：TRAE(2 蓝框)+Antigravity(1)、商汤+微信云开发(黄块)。
2. **`NEVER_RELIST`（items+watchlist 双守卫，命中中断构建）**：腾讯元器、DeepSeek 开放平台、百度搭子 DuMate、Today AI（todayai.cn）、库库 AI（kuku.baidu）、**月之暗面 / Moonshot / Kimi 全系（含 kimi.com、moonshot.cn、Kimi Work、Kimi 开放平台）**、**麦块云（minekuai.cn，原卡 `0137lekw`）**。守卫匹配 name/vendor/entry_url/intel_url/promo_url，换名也拦得住；不匹配 `modality`/`quota`，故 Qoder、硅基流动、讯飞星辰等「聚合了 Kimi 模型」的他家卡不受影响。
   - **智谱 BigModel 新客 2000 万 Token 永不上首页**；观望区 `0044xxum` 保留但不提转正。**不能把「智谱」写进 NEVER_RELIST**——ZCode（`0003dfyo`）是在架卡会误伤。
3. 邀请码/返佣不是排除或下架理由；有免费或近乎免费权益即可收；此类 quota 不以「无免费模型：」开头。
4. 限时活动必带 `validity` ISO 日期；限量但无官方截止日 → `free_type=免费层`，禁编造。
5. 不收：付费订阅附赠（Claude Max/Team、Codex 重置卡、会员制视频平台 0 积分）、必绑卡试用、身份/融资门槛、地方与运营商定向补贴、专用小模型 API、已关停（QClaw）。
6. 同构聚合器已足量（OpenRouter/BazaarLink/Kilo/OpenCode Zen/硅基流动）→ 新的先入 watchlist。
7. 同平台延续活动不单独成卡；同厂不同产品可各自成卡（Qoder CN≠ZCode，Ling Studio≠Ling-3.2-flash）。
8. 边界：积分制桌面 Agent 可收；运营商云看「是否面向全网个人」；主体未披露小站、去中心化 GPU 网关、海外小型推理站 → watchlist 或不收。消费级 Agent 积分类（无公开 API）默认只入 watchlist。
9. `无免费模型` 不得配 `长期免费`；`category=event` 渲染为「限时活动」，长期项目用 `tool`。
10. 不打分、不写 rating；页面不出现「最后核验/数据锚点/更新于」。
11. **用户永久裁定**：腾讯云服务器=广告位卡（三字段空是设计）；阿里云百炼 `0033dkpk` 标长期免费不改量包口径；讯飞星辰 MaaS `0125rcqt` 11-16 起暂不上架；Gemini 4 Hydrogen 免费 API 复上架（`0069hiaq` 在 retired）待裁定。

## 三、ID 与新增
- `detail_slug` = 4 位数字 + 4 位小写字母，**永久不复用**（四个容器都要有）。
- 流程：append 到 **items 末尾**（严禁插前）→ `scripts/assign_detail_ids.py`（写 added=当天）→ `build.py`。**脚本打印「分配 0 个」不可信，以 data.json 为准**。
- 排序 = items 自然顺序（editorial 仅去 sponsored）。改既有卡不产生星标、不用跑 assign。
- 星标：added 起 3 天（NEW_DAYS）内 ★，按北京时间 UTC+8 算；`scripts/check_star.py` 在 build 之后跑。`RECO_NAMES = ["WorkBuddy 国际版"]`。
- **写 data.json 必须 `indent=2`**。

## 四、每日自动化（任务 76b2fc99，09:00）
① 源 diff → ② 巡检 8 条 → ③ 新增扫描 → ④ 构建发布（顺序不可跳；在架卡错误比少一条情报更致命）。
- ① `watch_sources.py` 读 `sources.json`，快照在 `.workbuddy/state/sources/`，末行 `CHANGED:`；新源 `--only <id> --init`；退化=转 SPA，连续 3 天设 `enabled:false`。**每次运行覆盖快照，首跑必须 tee 落盘**。
- ② `audit_drift.py -n 8`（P0 已过期/P1 七天内/P2 正文含过期日/P3 超 14 天/P4 轮转）；`--mark` 记核验（`.workbuddy/state/verify_log.json`），核完立刻 mark；「无变化」不改 last_verified。
- ③ 源优先级：官方一手（changelog/pricing/blog）> 快讯（ailyre/freetokens/rss.bz）> 中文汇总（夜雨聆风、腾讯云社区清单、smzdm，滞后 1–2 周只作线索）。**新增型 + 变更型（延期/续期）都要搜**。
- ④ 无改动跳过发布，不产生空提交；发布提交 `git add data.json sources.json url_history.json`（构建会更新 `url_history.json` 快照，必须随提交，见「五、失效旧链 301」）。

## 四·五、本地暂存制（2026-11-16）
- **用户在会话中要求批量改稿期间，所有改动只落本地，不 commit、不 push**；只有用户明确说「提交」才统一提交。
- 每日 09:00 自动化（任务 76b2fc99）仍按自身流程自行发布，不受此条约束。

## 五、部署排错
- **完整手册 = `docs/push-runbook.md`**。要点：本机走 Clash mixed 口 **7897 + HTTP/1.1**，`env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy` 后再 `-c http.proxy=…`（环境变量优先级高于 `-c`）；**7890 已 closed**；WorkBuddy 注入的 `56512` 透明代理会报 `SSL_ERROR_SYSCALL`，勿用。
- `build.py` → `git add data.json` → commit → push → `curl` 首页 200 且 `_version.txt` **前缀**匹配 SHA 前 7 位（文件内 40 位，用 `case "$V" in abc1234*)`）。未核对不许说「已上线」。**`_version.txt` 本地恒为 `local-build`，线上 SHA 由 CF Pages 注入；部署延迟约 45s，首探针不匹配属正常，读满前缀才算成功。**
- 改数据后**手工同步** `last_updated` 与 `total`（build.py 只读，会导致首页/sitemap 停在旧值）。
- 构建 Python：系统 `python3` 可跑（此前「3.9 不支持」已过期）；managed 3.13 报 `Non-UTF-8 code` 时改用系统 python3。
- push 被拒先 `git fetch`，用 `git diff --name-only <sha>^ <sha>` 判断远端（**别用 `git diff HEAD origin/main`**，会把自身改动显示成远端删除）；仅改 `ai-pick/data.json` → `git rebase origin/main`（远端 ai-pick cron 常态抢跑）；被已跟踪 memory 挡住先 `git stash push -u -- <file>`。仓库有既存未提交变更时用 `git commit -m "..." -- data.json` 路径限定提交。
- `legacy_detail_paths` → `_redirects` 301；**禁止把条目自身 `/intel/<slug>/` 写进 legacy**（死循环）。CF 缓存需 Dashboard Purge。
- **失效旧链 301（2026-12-24 新增 `url_history.json`）**：`build.py` 末尾扫描 dist 内容页与 `url_history.json.live` 比对，消失的 `intel:`/`provider:` 页自动记入 `gone` 并追加 `_redirects` 301（同实体换址→新页面；下架/删除→`/`），页面恢复自动撤规则；须把 `url_history.json` 一并提交，否则 CF 全新构建缺少历史快照。`/ai-pick/events/*` 不入表（每日增删），由 404.html JS 兜底回 `/ai-pick/`，其余内容前缀（intel/models/free/compare/guides/en/*）404 兜底回 `/`。构建前清空 `en/models/free/compare/guides/ai-pick/events`，保证本地 dist 与 CF 全新构建一致；发布前校验 `_redirects` 规则首列不覆盖任何 live 页。
- `dist/_headers` 由 `build.py` 生成（**不要手改 dist**）：`/go/*` X-Robots-Tag、全站 HSTS + `Cache-Control: public,max-age=300,s-maxage=300,stale-while-revalidate=60`、`/_version.txt` 必须 `no-store`。Pages 规则按文件顺序叠加，`Cache-Control` 须用 `! Cache-Control` 先摘除再重设。
- **Dashboard Cache Rule「HTML 短缓存 5min」已 Deploy**：`(path eq "/" or ends_with(path,"/")) and not starts_with(path,"/go/") and not starts_with(path,"/cdn-cgi/")`；`/data.json`/sitemap/feed/llms 不在规则内 → DYNAMIC 每次回源。发布后 HTML 可能陈旧 ≤5min，核验新文案未命中先 Purge/等待，别判构建失败；`_version.txt` 前缀匹配仍即时准。
- 下架迁 retired：只留 name/url/reason/detail_slug/legacy_detail_paths，`total`−1；详情页 noindex + 「已下架 + 原因」。`reason` 是外对文案，禁内部术语。观望区转正须**同批删 watchlist 同 slug**。
- **唯一工作目录** = 本仓库（见 `WORKDIR.md`）；归档克隆远端 `no-push://` 禁改；旧流水线 `token-fbi-data` 已冻结。
- `/traffic/` 只写 Cloudflare 第一方数字，拿不到改标签不编数。教程截图放 `assets/guide/<主题>/`，发布前裁掉账号名/券号/订单号。

## 六、抓取经验
- **SPA 抓不到**：codebuddy.cn/pricing、workbuddy.ai/pricing、qoder.com 主页、teleai.com.cn、OVH endpoints、maas.unisound.com 价格区、雄安平台 → 靠发布稿+三家媒体同口径或客户端截图。
- **可 curl**：`docs.qoder.cn`（llms.txt + .md 直出，需 `--compressed`；活动在 `events/*.md`）、`antigravity.google/docs/models`+`/docs/plans`（可用性矩阵，反重力唯一一手源）、`opencode.ai/docs/zen/`（免费池看「Free models」段+定价表四列全 Free 行，别只 grep `-free`）、`developer.ant-ling.com` 定价页、`platform.stepfun.com/docs/zh/guides/pricing/details.md`、码道 changelog、`trae.cn/pricing`、`openrouter.ai/api/v1/models`（数 `:free` 唯一可靠口径，须排除 `~` 别名、列全 ID 比对构成）、`cognition.ai/blog`、`docs.meoo.com/pricing`、`docs.scaledown.ai`。
- **Qoder 一手**：`docs.qoder.cn/llms.txt` events 段；CN 与 intl 活动不通用，CN 倍率只看 docs.qoder.cn；限免是否延期直抓 `events/<活动>.md` 正文，博客 diff 不反映活动变更。
- **P2 误报三类**（占多数，勿盲改）：活动起算日、已写进卡面的下线日、模型版本串（`Mistral-Small-3.2-24B` 会被 parse_dates 当日期）。
- 聚合站虚增免费模型数（把路由/音乐模型算进去）→ 以官方 API/目录为准。
- 限时活动延期/续期常无官方公告且不在 sources.json，靠 ③ 搜「平台名+延期」；P0 到期日当天必先搜延期再决定下架。
