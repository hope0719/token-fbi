# 推送与网络排错 Runbook

> 适用：Token FBI 生产仓库（`/Users/hope/Desktop/token 情报局/生产仓库-token-fbi`）。
> 覆盖：从本地构建到 Cloudflare Pages 生效的完整推送链路，以及 `git push` 报 `SSL_ERROR_SYSCALL` 时的完整诊断过程。
> 首次成文：2026-11-27（当日千问办公置顶发布时踩坑，实录见第 4 节）。

---

## 0. 速查表（遇到问题先看这里）

| 症状 | 根因 | 处置 | 章节 |
| --- | --- | --- | --- |
| `fatal: unable to access ... SSL_ERROR_SYSCALL in connection to github.com:443` | 走的是 WorkBuddy 注入的 `HTTP_PROXY=127.0.0.1:56512`，或直连 TLS 握手不稳 | 改走 Clash mixed 口 `127.0.0.1:7897` + `http.version=HTTP/1.1` | 4 |
| `! [rejected] main -> main (fetch first)` | 远端被 `ai-pick` 同步工作流推进了 | `fetch` → 核对远端改的文件 → `rebase` → 再 push | 2.5 |
| push 成功但线上还是旧内容 | 边缘 HTML 缓存（s-maxage 300）或构建未完成 | 先看 `_version.txt`（`no-store`，永远准）；内容需等 ≤5 分钟或 Dashboard Purge | 2.8 / 3.3 |
| `_version.txt` 与本地 SHA 不一致 | 构建未完成 / 推送的是别的分支 / 被远端 rebase | 轮询探针，超过 5 分钟仍不匹配就查 Pages 构建日志 | 2.7 / 3.2 |
| 直连 `curl https://github.com` 返回 200 但要 12 秒 | 国内直连抖动，够握手成功、不够 git 传输稳定 | 不要用直连做诊断结论，必须用代理通道复测 | 5.2 |

**一句话结论**：本机推送走 `127.0.0.1:7897`（Clash mixed 口）+ HTTP/1.1，**不要**依赖环境变量里的 `56512`，**不要**用 7890（端口已变）。

---

## 1. 环境事实（2026-11-27 实测）

| 项目 | 值 | 备注 |
| --- | --- | --- |
| 生产仓库 | `/Users/hope/Desktop/token 情报局/生产仓库-token-fbi` | 唯一工作目录，见 `WORKDIR.md` |
| 远端 | `https://github.com/hope0719/token-fbi.git` | 分支 `main` |
| 部署平台 | Cloudflare Pages（Git 集成，`main` 自动构建） | 构建命令 `npm run build` → `python3 build.py`，输出 `dist` |
| 正式域名 | `https://token-fbi.com/` | Pages 别名 `token-fbi.pages.dev` 301 到正式域名 |
| 版本探针 | `https://token-fbi.com/_version.txt` | 内容为**完整 40 位 SHA**，响应头 `no-store`，不留边缘缓存 |
| 构建解释器 | `/Users/hope/.workbuddy/binaries/python/versions/3.13.12/bin/python3` | 系统 3.9 不支持 PEP 701 |
| Clash mixed 口 | `127.0.0.1:7897`（**open**） | 7890 已关闭，旧笔记里的 7890 全部作废 |
| WorkBuddy 注入代理 | `HTTP_PROXY/HTTPS_PROXY=http://127.0.0.1:56512`（**open**） | 沙箱透明代理，git 的 TLS 握手经它易失败，不要用 |
| 边缘 HTML 缓存 | `s-maxage=300` + Dashboard「HTML 短缓存 5min」Cache Rule | `/data.json`、`/sitemap.xml`、`/feed.xml`、`/llms.txt` 不回边缘缓存 |

---

## 2. 标准推送流程（8 步）

全流程假设工作目录已是仓库根。**任何一步失败即停，不推半成品。**

### 2.1 看现场

```bash
git status --short
git log --oneline -3
```

- 只应有预期的数据文件变脏（`data.json`，必要时 `sources.json` / `scripts/*`）。
- `.workbuddy/memory/MEMORY.md` 这类记忆文件常驻脏状态，**不要顺手带进提交**。

### 2.2 本地构建与三道自检

```bash
PY=/Users/hope/.workbuddy/binaries/python/versions/3.13.12/bin/python3
$PY build.py
$PY scripts/check_star.py          # 必须在 build 之后跑
grep -c 'class="chips"' dist/index.html   # 必须为 0
```

`build.py` 末尾会打印 `items=N anchor=日期 ... newstar=1 pages`，`newstar` 正常为 1（只有首页注入星标自摘脚本）。

### 2.3 提交（只带数据与清单）

```bash
git add data.json            # 若改了源清单：sources.json；若改了脚本：scripts/xxx.py
git commit -m "feat: <一句话说清改了什么、为什么>"
git log --oneline -1
```

`dist/` 是构建产物，已被 git-ignore，永远不提交。

### 2.4 推送（首推通道）

```bash
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
  git -c http.version=HTTP/1.1 \
      -c http.proxy=http://127.0.0.1:7897 \
      -c https.proxy=http://127.0.0.1:7897 \
      push -u origin main
```

- `env -u ...` 摘掉环境里继承的 `56512`，否则 `-c http.proxy` 会被环境变量覆盖（环境变量优先级高于 `-c`）。
- `http.version=HTTP/1.1` 规避本机 LibreSSL 与 HTTP/2 协商偶发失败。
- 这段太长，建议在 shell 里固化：

```bash
alias gpush='env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy git -c http.version=HTTP/1.1 -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 push -u origin main'
```

### 2.5 推送被拒 → 先核对，不要直接 pull

远端有一个**每小时运行**的 `ai-pick` 数据同步工作流，随时可能在你构建期间推进 `main`。被拒时按顺序：

```bash
# ① 拉最新（同样需要代理通道）
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
  git -c http.version=HTTP/1.1 -c http.proxy=http://127.0.0.1:7897 \
      -c https.proxy=http://127.0.0.1:7897 fetch origin

# ② 看远端多了什么
git log --oneline HEAD..origin/main

# ③ 逐条核对每个提交动了哪些文件（关键：只比较 $s^ 与 $s）
for s in $(git rev-list HEAD..origin/main); do echo "-- $s"; git diff --name-only $s^ $s; done
```

判定：

| 核对结果 | 处置 |
| --- | --- |
| 只改了 `ai-pick/*`、`traffic.json` 等非数据文件 | 直接 `rebase origin/main` |
| 改了 `data.json` | **停手**。人工比对差异后再决定，禁止手工解 data.json 冲突 |
| 改了 `build.py` / 脚本 | 停手，先看清逻辑变化，本地重跑构建再推 |

> 反面教材：`git diff HEAD origin/main` 会把「你本地新增的行」显示成「远端删除」，方向恰好相反，容易误判。必须用 `git diff --name-only <sha>^ <sha>` 逐提交看。

### 2.6 变基并重推

```bash
git -c rebase.autoStash=true rebase origin/main   # autoStash 兜住记忆文件等脏改动
git log --oneline -3
git status --short
gpush            # 再走 2.4 的推送命令
```

变基后 **SHA 会变**，后面核验必须用新的 SHA。

### 2.7 版本核验（唯一有效的「已上线」判定）

```bash
SHA=$(git rev-parse HEAD); P=${SHA:0:7}
for i in 1 2 3 4 5 6 7 8; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 https://token-fbi.com/)
  V=$(curl -s --max-time 15 "https://token-fbi.com/_version.txt?n=$RANDOM" | tr -d '\n')
  case "$V" in
    $P*) echo "probe$i: home=$code version=PREFIX-MATCH ($V)"; break ;;
    *)   echo "probe$i: home=$code version=${V:-空} (旧版，等待构建)"; sleep 25 ;;
  esac
done
```

- 判据是**前缀匹配**（文件里 40 位，本地取前 7 位），必须用 `case "$V" in $P*)`，不要用 `==`。
- 正常 1–2 次探针（约 30–60 秒）即命中；超过 3 分钟不匹配 → 查 Pages 构建日志，而不是反复 push。
- **未核对 `_version.txt` 不许说「已上线」。**

### 2.8 内容核验（版本对了不代表内容对）

```bash
# 公开数据（不走边缘缓存，必然最新）
curl -s https://token-fbi.com/data.json | $PY -c "import json,sys; d=json.load(sys.stdin); print(len(d['items']), d['total'], len(d['watchlist']), d['items'][0]['name'])"

# 推广中转是否 302 到目标（中文路径需 percent-encode）
curl -s -o /dev/null -D - "https://token-fbi.com/go/<中文slug>/" | grep -iE "^HTTP|^Location"

# 详情页是否 200
curl -s -o /dev/null -w "%{http_code}\n" "https://token-fbi.com/intel/<detail_slug>/"

# 首页是否已回源（MISS=新取，HIT=缓存，要看 age）
curl -s -o /tmp/home.html -D /tmp/h.txt "https://token-fbi.com/?z=$RANDOM"; grep -iE "cf-cache-status|age:" /tmp/h.txt
grep -o "<新卡片名>" /tmp/home.html | head -1
```

**缓存口径**：`_version.txt` 与 `/data.json` 永远即时；HTML 走 300 秒边缘缓存，若 `HIT` 且 `age` 较大，说明看到的是 5 分钟内的旧副本，**不能据此判定构建失败**，Purge 或等 5 分钟再看。

---

## 3. 故障处置细则

### 3.1 提交前忘了 `assign_detail_ids.py`

新条目缺 `detail_slug` 时 `build.py` 会拒绝构建（缺失/重复/格式错误均报错）。补跑：

```bash
$PY scripts/assign_detail_ids.py
```

注意：脚本打印「分配 0 个」不可信（存在已知误报），**以 `data.json` 实际是否写入 slug 为准**。

### 3.2 push 成功但 `_version.txt` 长时间不变

按以下顺序排查：

1. `git log origin/main -1` 确认远端确实收到了这个 SHA；
2. Cloudflare Pages → 该项目的 Deployments，看最新构建状态（失败通常是 `build.py` 报错）；
3. 若构建成功但域名仍旧版，检查是否命中了 Dashboard 的 Cache Rule（`/_version.txt` 应被 `no-store` 豁免，历史配置错误会导致它被缓存）。

### 3.3 边缘缓存误判

`dist/_headers` 由 `build.py` 生成，**禁止手改 `dist/`**。Pages 的规则按文件顺序叠加，同一个头写两次会逗号拼接，`Cache-Control` 必须先 `! Cache-Control` 摘除再重设。改缓存策略只改 `build.py` 中生成 `_headers` 的段落。

### 3.4 中文路径与查询参数

- 中文 slug 的 `/go/` 路径在 `curl` 里必须 percent-encode，否则可能 404 或落到错误规则。
- 探针 URL 加随机查询参数（`?n=$RANDOM`）可绕开中间缓存，但不能绕开边缘 HTML 缓存（其缓存键含 path，`?z=` 会新建键，故对首页内容核验有效）。

### 3.5 不要把记忆文件卷进数据提交

`.workbuddy/memory/*` 与 `.workbuddy/state/*` 属本地状态。`verify_log.json` 默认不进 git；`MEMORY.md` 若已被跟踪且变脏，`rebase` 用 `autoStash` 兜住即可，不参与 `git add`。

---

## 4. 本次（2026-11-27）HTTP 排错完整过程

### 4.1 现象

```
$ git push -u origin main
fatal: unable to access 'https://github.com/hope0719/token-fbi.git/':
LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to github.com:443
```

`SSL_ERROR_SYSCALL` 的含义是「TLS 握手阶段对端断开或系统调用失败」，**既可能是网络被阻断，也可能是代理链路不完整**，不能直接判定为 GitHub 故障。

### 4.2 三步诊断

**① 看 git 自身是否配了代理**

```bash
git config --get-regexp 'http\..*proxy|https\..*proxy'
```

结果为空 —— 仓库级/全局级都没有代理配置，说明代理只可能来自环境变量。

**② 看环境变量**

```bash
env | grep -i proxy
# HTTP_PROXY=http://127.0.0.1:56512
# HTTPS_PROXY=http://127.0.0.1:56512
# http_proxy=... https_proxy=...   NO_PROXY=127.0.0.1,localhost,::1
```

命门在这里：WorkBuddy 给子进程注入了 `56512` 的透明代理。git 默认会吃 `http_proxy`，于是握手走到一个非通用代理端口上失败。

**③ 分离变量：直连 vs 代理，并扫端口**

```bash
curl -s -o /dev/null -w "http=%{http_code} time=%{time_total}\n" --max-time 12 https://github.com/
curl -s -o /dev/null -w "http=%{http_code} time=%{time_total}\n" --max-time 12 -x http://127.0.0.1:56512 https://github.com/
for p in 7890 7891 7897 1080 6152 8888 56512; do (nc -z -w1 127.0.0.1 $p >/dev/null 2>&1 && echo "$p open") || echo "$p closed"; done
```

实测输出：

| 通道 | 结果 | 解读 |
| --- | --- | --- |
| 直连 `github.com` | `http=200`，`time=12.00s`（撞 `--max-time 12` 超时退出） | 拿到响应头但传输拖到超时，对 git 的多次往返不可靠 |
| 经 `56512` | `http=200`，`time=2.87s`（正常完成） | HTTP 层可通，但 git 的 TLS 走它仍 `SSL_ERROR_SYSCALL` |
| 端口扫描 | `7890 closed` / `7891 closed` / **`7897 open`** / `56512 open` | Clash Verge 的 mixed 口已改为 **7897**，旧笔记的 7890 作废 |

> 这一步的价值：**证明"直连返回 200"不等于"推送能成"**。12 秒只是拿到响应头、body 未传完；git 的 pack 传输比单次 GET 长得多，这点余量不足以支撑，因此必须换稳定通道复测。

### 4.3 两次失败尝试与修正

| 尝试 | 命令要点 | 结果 | 结论 |
| --- | --- | --- | --- |
| 1 | 默认环境（`56512`） | `SSL_ERROR_SYSCALL` | 沙箱透明代理不适配 git 的 TLS |
| 2 | `env -u ...` 全摘代理 + `http.version=HTTP/1.1`、`http.proxy=` 置空 | 同样 `SSL_ERROR_SYSCALL` | 直连虽 200 但握手不稳，不足以完成推送 |
| 3 | `env -u ...` + `-c http.proxy=http://127.0.0.1:7897` + `HTTP/1.1` | **成功**（先报 `rejected (fetch first)`，见 4.4） | 7897 是当前唯一稳定通道 |

注意第 2 次失败的细节：`-c http.proxy=` 置空**不能覆盖环境变量**，因为 git 读配置的优先级是 `环境变量 > 仓库/全局配置`；只有 `env -u` 真正摘掉才轮到 `-c` 生效。反过来，若要**指定**代理，就两者都做（先 `env -u`，再 `-c`），否则 `-c` 会被环境变量顶掉。

### 4.4 网络通了之后的第二个坑：远端被 ai-pick 推进

第 3 次尝试的报错变成：

```
! [rejected]  main -> main (fetch first)
```

`ai-pick` 同步工作流每小时自动提交一次数据快照，所以在本地构建、写文档的这段时间里 `main` 已经前进。处理过程（严格按第 2.5 节）：

```bash
git fetch origin                       # f4898c4..ed2cdef  main -> origin/main
git log --oneline HEAD..origin/main    # ed2cdef data: sync AI activity radar snapshot
for s in $(git rev-list HEAD..origin/main); do echo "-- $s"; git diff --name-only $s^ $s; done
# -- ed2cdefcdd... ; ai-pick/data.json
git -c rebase.autoStash=true rebase origin/main
# Created autostash: 1f0029a / Rebasing (1/1) / Applied autostash / Successfully rebased
git log --oneline -3
# 5050912  ← 变基后 SHA 已变（原 5656b1b）
```

核对结果只有 `ai-pick/data.json` → 属"非本站数据"，直接 rebase 安全；本地 `MEMORY.md` 的脏改动由 `autoStash` 兜住，未进入提交。

### 4.5 核验结果（本次实录）

```
probe1: home=200 version=ed2cdefcdd31be49387851ddb63265c2ec0a7517 (旧版，等待构建)
probe2: home=200 version=PREFIX-MATCH (505091297e13163299812c4881e8fda3387b25dd)
```

| 核验项 | 命令 | 结果 |
| --- | --- | --- |
| 首页 | `curl -o /dev/null -w %{http_code}` | `200` |
| 版本前缀 | `_version.txt` vs `5050912` | 匹配 |
| 推广中转 | `/go/千问办公-qwenwork-阿里/` | `HTTP/2 302` → `location: https://gzvtyc4y.qwenwork.host/` |
| 详情页 | `/intel/0098zpea/` | `200` |
| 公开数据 | `/data.json` | `items 50 / total 52 / watchlist 64`，`items[0]=千问办公（QwenWork，阿里）` |
| 链接保密 | `grep gzvtyc4y dist/data.json` | `0`（`PROMO_FIELDS` 已过滤） |
| 首页缓存 | `cf-cache-status` | `MISS`（回源取到新版） |

通道打通后整条链路耗时约 2 分钟（push 20 秒 + 构建 40 秒 + 探针 25 秒 + 内容核验 20 秒）。

---

## 5. 判定树（下次直接照着走）

```
git push 报错
├─ SSL_ERROR_SYSCALL / connection reset
│  ├─ env | grep -i proxy 有 56512 → 用 env -u 摘掉，改 -c http.proxy=127.0.0.1:7897
│  ├─ 7897 也 closed → 说明 Clash 未运行/改了端口：nc 扫 7890/7891/7897/10809 找当前口
│  └─ 无任何代理且直连 12s 才 200 → 不要硬推，先开 Clash 再用 7897
├─ rejected (fetch first)
│  └─ fetch → rev-list + diff --name-only 核对 → 只碰 ai-pick 就 rebase → 重推
├─ rejected (non-fast-forward) 且 data.json 冲突
│  └─ 停手，人工比对；禁止手工解 data.json 冲突
└─ push 成功但线上没变
   ├─ _version.txt 匹配 → 边缘缓存，等 ≤5min 或 Purge
   └─ _version.txt 不匹配 → 查 Pages 构建日志
```

---

## 6. 回滚

数据类改动（`data.json`）出问题时，优先**前滚**（把数据改回去再提交），而不是 `git revert` 全仓：

```bash
git revert --no-edit <sha>     # 只回退该提交，保留历史
gpush
```

`git reset --hard` 只在本地未推送时使用；已推送的提交禁止 `push --force`（会打断 `ai-pick` 工作流的基线）。

---

## 7. 变更记录

| 日期 | 变更 |
| --- | --- |
| 2026-11-27 | 首次成文。记录 `SSL_ERROR_SYSCALL` 的完整诊断路径、Clash 端口由 7890 → 7897 的事实、`env -u` 与 `-c http.proxy` 的优先级关系，以及 ai-pick 工作流导致的高频 push 拒绝处置。 |
