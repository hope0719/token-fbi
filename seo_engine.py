# -*- coding: utf-8 -*-
"""Token FBI 自动化 SEO 增长引擎（纯 Python 标准库，零第三方依赖）。

与 WorkBuddy 每日数据扫描完全兼容：
- 只读取现有 data.json 与 ai-pick/data.json，不修改任何数据结构。
- 每次 python3 build.py 自动重新生成：
  1. 中文程序化专题页：/models/<slug>/、/free/<slug>/、/compare/<slug>/
  2. 英文出海站：/en/、/en/models/<slug>/、/en/free/<slug>/、/en/compare/<slug>/、/en/providers/<slug>/、/en/llms.txt
  3. 258 条 AI 活动雷达静态 SSR 详情页：/ai-pick/events/<slug>/
  4. 免费 Token 额度价值换算工具页（外链诱饵资产）：/tools/token-calculator/ 与 /en/tools/token-calculator/
  5. 返回全量 (url, lastmod) 清单供 build.py 写入干净的 sitemap.xml。
"""

import html as _html
import json
import os
import re
from datetime import datetime, timedelta, timezone

TZ_CN = timezone(timedelta(hours=8))


def esc(s):
    return _html.escape(str(s or ""), quote=True)


def slugify_ascii(text, fallback="item"):
    """生成稳定、全英文小写连字符语义 slug。"""
    s = str(text or "").lower()
    # 常见中文品牌/词条映射到英文语义 slug
    zh_map = {
        "千问办公": "qwenwork",
        "千问": "qwen",
        "通义": "qwen",
        "字节": "bytedance",
        "火山引擎": "volcengine",
        "美团": "meituan",
        "硅基流动": "siliconflow",
        "魔搭社区": "modelscope",
        "魔搭": "modelscope",
        "微信": "wechat",
        "天翼云": "ctyun",
        "天翼": "tianyi",
        "点点": "diandian",
        "小米": "xiaomi",
        "有道龙虾": "lobsterai",
        "云工开物": "aliyun-student",
        "阿里云百炼": "aliyun-bailian",
        "阿里云": "aliyun",
        "书生": "internlm",
        "端砚": "duanyan",
        "浦语": "internlm",
        "豆包工作": "doubao-work",
        "豆包": "doubao",
        "联通云": "cucloud",
        "科大讯飞": "iflytek",
        "移动云": "cmcloud",
        "百川智能": "baichuan",
        "蚂蚁百灵": "ant-ling",
        "云知声": "unisound",
        "七牛云": "qiniu",
        "商汤小浣熊": "sensetime-raccoon",
        "商汤": "sensetime",
        "腾讯云": "tencent-cloud",
        "腾讯": "tencent",
        "国家超算互联网": "scnet",
        "智谱": "zhipu",
        "蓝博科技": "lanbuff",
        "长亭": "chaitin",
        "阿里": "alibaba",
        "小红书": "xiaohongshu",
    }
    for k, v in zh_map.items():
        if k in s:
            s = s.replace(k, f" {v} ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return s[:64].strip("-") or fallback


# ---------- 模型家族定义（自动从 data.json 匹配） ----------
MODEL_HUBS = [
    {
        "slug": "deepseek",
        "zh_name": "DeepSeek",
        "en_name": "DeepSeek",
        "keywords": ["deepseek"],
        "zh_title": "免费 DeepSeek API 额度汇总（2026 实测可用・免绑卡渠道）",
        "en_title": "Free DeepSeek API Providers (2026 Verified, No Credit Card)",
        "zh_desc": "实时汇总当前可免费调用 DeepSeek 系列大模型的 API 平台与 AI 编程工具，含免费额度、限速与直达入口，每日自动核验。",
        "en_desc": "Daily-verified list of free DeepSeek API providers and AI coding tools offering no-credit-card free tiers, signup credits, and permanent free quotas in 2026.",
        "zh_intro": "DeepSeek 系列（DeepSeek-V4 / V3 / R1 等）因极高性价比成为开发者首选。以下渠道均支持免费调用 DeepSeek API 或在 AI IDE 中免费使用，且无需绑定海外信用卡。",
        "en_intro": "Looking for a free DeepSeek API key or free DeepSeek coding quota without a credit card? Below are all currently verified platforms offering free DeepSeek API tiers, signup credits, or free IDE access, checked daily.",
        "sample_model": "deepseek-chat",
    },
    {
        "slug": "qwen",
        "zh_name": "通义千问 Qwen",
        "en_name": "Qwen (Alibaba)",
        "keywords": ["qwen", "千问", "通义"],
        "zh_title": "免费 Qwen 通义千问 API 额度汇总（2026 实测可用）",
        "en_title": "Free Qwen API Providers & Free Credits (2026 Verified)",
        "zh_desc": "整理当前支持免费调用 Qwen4 / Qwen3.8 / Qwen-Coder 等通义千问模型的官方与聚合 API 平台，附免费额度与领取方式。",
        "en_desc": "Verified list of platforms offering free Qwen (Qwen3 / Qwen4 / Qwen-Coder) API tiers and free developer credits with OpenAI-compatible endpoints.",
        "zh_intro": "通义千问 Qwen 系列在中文理解、代码生成与长上下文任务上表现突出。以下平台均提供 Qwen 模型的免费调用额度或免费层。",
        "en_intro": "Alibaba's Qwen family excels at coding, reasoning, and multilingual tasks. Here are all currently active free Qwen API providers and coding tools verified by Token FBI.",
        "sample_model": "qwen-max",
    },
    {
        "slug": "glm",
        "zh_name": "智谱 GLM",
        "en_name": "Zhipu GLM",
        "keywords": ["glm", "智谱", "autoclaw"],
        "zh_title": "免费智谱 GLM API 额度汇总（2026 实测可用）",
        "en_title": "Free GLM API Providers & Zhipu AI Free Credits (2026)",
        "zh_desc": "汇总支持免费调用智谱 GLM-5 / GLM-Flash 等系列模型的 API 与工具渠道，含注册赠金与长期免费层。",
        "en_desc": "Active free tiers and signup credits for Zhipu GLM models (GLM-5, GLM-Flash) across official platforms, OpenAI-compatible routers, and AI IDEs.",
        "zh_intro": "智谱 GLM 系列模型支持函数调用、代码补全与超长上下文，多个平台提供永久免费 Flash 层或新户大额 Token 赠送。",
        "en_intro": "Zhipu GLM models offer strong tool-calling and fast Flash tiers. Below are all verified free channels currently supporting GLM models.",
        "sample_model": "glm-4-flash",
    },
    {
        "slug": "kimi",
        "zh_name": "Kimi (Moonshot)",
        "en_name": "Kimi (Moonshot AI)",
        "keywords": ["kimi", "moonshot"],
        "zh_title": "免费 Kimi API 额度汇总（2026 实测可用）",
        "en_title": "Free Kimi (Moonshot) API Providers & Credits (2026 Verified)",
        "zh_desc": "整理当前可免费调用 Kimi K3 / K2 系列模型的 API 聚合平台与 AI 编程工具，免绑卡即可上手。",
        "en_desc": "Verified free API channels and AI coding tools that include Kimi (Moonshot AI) models with free quotas or signup credits.",
        "zh_intro": "Kimi 模型以超长上下文与代码/写作质量著称。除了官方平台，多家聚合推理站与 AI 编程工具也内置了免费 Kimi 额度。",
        "en_intro": "Kimi models are widely praised for long-context reasoning and coding. Explore every active platform offering free Kimi access below.",
        "sample_model": "kimi-k2",
    },
    {
        "slug": "gemini",
        "zh_name": "Google Gemini",
        "en_name": "Google Gemini",
        "keywords": ["gemini", "antigravity"],
        "zh_title": "免费 Google Gemini API 与工具额度汇总（2026 实测）",
        "en_title": "Free Google Gemini API & AI Tools (2026 Verified)",
        "zh_desc": "汇总可免费调用 Google Gemini 大模型的官方通道、AI IDE 与聚合 API，含地区要求与使用限制说明。",
        "en_desc": "Up-to-date list of free Google Gemini API access and developer tools offering free Gemini quotas, verified daily.",
        "zh_intro": "Google Gemini 具备原生多模态与百万级上下文能力，以下为当前实测可免费使用的官方与第三方聚合渠道。",
        "en_intro": "Google Gemini offers native multimodal capabilities and massive context windows. Below are verified free channels supporting Gemini models.",
        "sample_model": "gemini-2.5-flash",
    },
    {
        "slug": "minimax",
        "zh_name": "MiniMax",
        "en_name": "MiniMax",
        "keywords": ["minimax"],
        "zh_title": "免费 MiniMax API 额度汇总（2026 实测可用）",
        "en_title": "Free MiniMax API Providers & Free Tiers (2026 Verified)",
        "zh_desc": "收录支持免费调用 MiniMax 大模型的 API 平台、AI 办公与编程工具，每日同步限免与额度变更。",
        "en_desc": "Verified platforms offering free MiniMax model API quotas, free tiers, and AI coding integrations.",
        "zh_intro": "MiniMax 系列模型在长文本、多模态与编程 Agent 场景口碑极佳，以下渠道当前提供免费额度或限免通道。",
        "en_intro": "MiniMax models excel in agentic coding and long-context generation. See all verified free MiniMax channels below.",
        "sample_model": "minimax-m2",
    },
    {
        "slug": "hunyuan",
        "zh_name": "腾讯混元 Hunyuan",
        "en_name": "Tencent Hunyuan",
        "keywords": ["hy4", "hy3", "混元", "hunyuan", "tokenhub", "workbuddy"],
        "zh_title": "免费腾讯混元 API 与工具额度汇总（2026 实测）",
        "en_title": "Free Tencent Hunyuan API & Developer Credits (2026)",
        "zh_desc": "整理腾讯云 TokenHub、WorkBuddy 等支持免费调用混元大模型的平台与限免活动。",
        "en_desc": "Verified free API tiers and developer tools providing free Tencent Hunyuan model credits.",
        "zh_intro": "腾讯混元系列涵盖轻量高速模型与旗舰推理模型，以下为当前实测可用的免费调用与工具额度渠道。",
        "en_intro": "Tencent Hunyuan models are available for free across several developer platforms and AI coding tools listed below.",
        "sample_model": "hunyuan-lite",
    },
    {
        "slug": "doubao",
        "zh_name": "字节豆包 / Seed",
        "en_name": "ByteDance Doubao / Seed",
        "keywords": ["doubao", "豆包", "seed-", "火山", "trae"],
        "zh_title": "免费豆包 / Seed 大模型 API 与工具额度汇总（2026）",
        "en_title": "Free ByteDance Doubao & Seed API / IDE Credits (2026)",
        "zh_desc": "汇总火山引擎 Ark、字节 TRAE、豆包工作等可免费使用豆包与 Seed 系列模型的渠道与额度规则。",
        "en_desc": "Active free tiers and credits for ByteDance Doubao and Seed models via Volcengine Ark, TRAE IDE, and official tools.",
        "zh_intro": "字节跳动豆包与 Seed 系列模型在速度、中文表达与代码能力上极具竞争力，以下渠道均提供免费体验或长期免费档。",
        "en_intro": "ByteDance's Doubao and Seed models offer fast inference and strong coding performance. See verified free access channels below.",
        "sample_model": "doubao-pro",
    },
    {
        "slug": "internlm",
        "zh_name": "书生·浦语 InternLM",
        "en_name": "InternLM (Shanghai AI Lab)",
        "keywords": ["书生", "intern", "浦语", "端砚"],
        "zh_title": "免费书生·浦语 InternLM API 与墨点计划汇总（2026）",
        "en_title": "Free InternLM API & Shanghai AI Lab Credits (2026)",
        "zh_desc": "汇总上海 AI 实验室旗下书生·浦语开放 API、书生·端砚墨点计划等免费大模型额度与申请方式。",
        "en_desc": "Verified free API access and developer credit programs for InternLM from Shanghai AI Laboratory.",
        "zh_intro": "上海人工智能实验室开源的书生·浦语 InternLM 系列提供多条官方免费 API 与科研/开发者算力补贴通道。",
        "en_intro": "Shanghai AI Lab provides multiple free API endpoints and developer credit programs for the InternLM model family.",
        "sample_model": "internlm3-latest",
    },
]

# ---------- 场景/门槛聚合页定义 ----------
SCENARIO_HUBS = [
    {
        "slug": "no-credit-card",
        "zh_name": "免绑卡免费 API",
        "en_name": "No Credit Card Free LLM APIs",
        "zh_title": "无需绑卡的免费大模型 API 汇总（2026 实测不填信用卡）",
        "en_title": "Free LLM APIs With No Credit Card Required (2026 Verified)",
        "zh_desc": "精选无需绑定信用卡即可直接领取的免费 AI 大模型 API 与编程工具额度，彻底告别扣费焦虑，每日核验更新。",
        "en_desc": "Curated, daily-verified list of free LLM APIs and AI coding tools that require NO credit card to claim and use in 2026.",
        "zh_intro": "很多海外平台虽然号称“免费试用”，但要求先绑定信用卡。本页仅保留实测**无需绑卡**即可领取并使用的免费大模型 API 与工具。",
        "en_intro": "Most 'free trial' AI APIs still demand a credit card upfront. Every provider listed below has been verified to work without binding a credit card.",
        "filter_fn": lambda it: (
            "需绑卡" not in (it.get("gates") or "")
            and "绑卡" not in (it.get("gates") or "")
            and it.get("free_type") != "付费中转"
        ),
    },
    {
        "slug": "permanent",
        "zh_name": "长期永久免费",
        "en_name": "Permanent Free Tier AI APIs",
        "zh_title": "长期永久免费的 AI 大模型 API 清单（非限时试用・2026）",
        "en_title": "Permanent Free Tier LLM APIs (Not Temporary Trials — 2026)",
        "zh_desc": "过滤短期拉新活动，只收录提供长期免费层或每日刷新额度的 AI 大模型 API 与开发者工具。",
        "en_desc": "Skip short-lived promos: browse verified permanent free-tier LLM APIs and daily-refreshing AI developer quotas.",
        "zh_intro": "如果你正在搭建个人开源项目、AI Bot 或长期学习环境，优先选择下方「长期免费」「免费层」与「每日赠送」渠道，避免额度突然到期断服。",
        "en_intro": "Building a side project or open-source agent? These providers offer permanent free tiers or recurring daily/monthly quotas rather than one-off trials.",
        "filter_fn": lambda it: it.get("free_type") in ("长期免费", "免费层", "每日赠送"),
    },
    {
        "slug": "ai-coding-ide",
        "zh_name": "免费 AI 编程工具 / IDE",
        "en_name": "Free AI Coding IDEs & Agents",
        "zh_title": "2026 免费 AI 编程 IDE 与 Coding Agent 额度对比汇总",
        "en_title": "Best Free AI Coding IDEs & Agents 2026 (TRAE, Cline, Kilo Code, Copilot Free)",
        "zh_desc": "对比 TRAE、WorkBuddy、Qoder、Cline、Kilo Code、GitHub Copilot Free 等主流 AI 编程工具的免费额度、支持模型与领取攻略。",
        "en_desc": "Compare free tiers across top AI coding IDEs and agents including Cline, Kilo Code, TRAE, GitHub Copilot Free, Google Antigravity, and more.",
        "zh_intro": "AI Coding 工具竞争白热化，多家 IDE 与 VS Code 插件都提供了相当可观的免费模型调用额度。本页汇总全部免费编程工具并标明最新倍率与积分规则。",
        "en_intro": "AI coding assistants are fiercely competing for developers. Below is every verified AI IDE, CLI agent, and VS Code extension currently offering generous free model quotas.",
        "filter_fn": lambda it: it.get("category") == "tool",
    },
    {
        "slug": "free-api",
        "zh_name": "免费大模型 API 平台",
        "en_name": "Free LLM API Platforms",
        "zh_title": "免费大模型 API 接口平台汇总（兼容 OpenAI 格式・2026）",
        "en_title": "Best Free LLM API Platforms (OpenAI-Compatible Endpoints — 2026)",
        "zh_desc": "专注可直接获取 API Key 调用的免费大模型平台，覆盖 OpenRouter、NVIDIA NIM、硅基流动、阿里云百炼、魔搭等，支持一键接入 Cherry Studio / Cline。",
        "en_desc": "Direct API-key platforms offering free LLM inference (OpenRouter, NVIDIA NIM, SiliconFlow, ModelScope, OVHcloud, etc.), mostly OpenAI SDK compatible.",
        "zh_intro": "本页仅收录可直接生成 API Key 进行程序化调用的**大模型 API 平台**（不含纯桌面客户端），适合接入 Cherry Studio、Chatbox、LangChain、OpenClaw 或自研应用。",
        "en_intro": "Focused exclusively on programmatic API platforms where you can generate an API key and integrate directly into your apps, SDKs, or local clients.",
        "filter_fn": lambda it: it.get("category") == "model",
    },
    {
        "slug": "limited-time",
        "zh_name": "限时免费大模型活动",
        "en_name": "Limited-Time Free AI Promos",
        "zh_title": "限时免费 AI 大模型活动与 Token 福利雷达（2026 实时更新）",
        "en_title": "Limited-Time Free AI Model Promos & Credit Drops (2026 Live)",
        "zh_desc": "实时追踪各大云厂与模型厂商的限时免费调用、公测送 Token 活动，清楚标注截止日期，错过不再。",
        "en_desc": "Track time-sensitive free LLM model launches, beta token giveaways, and promotional credit drops with clear expiration dates.",
        "zh_intro": "各大模型厂商在新模型发布期经常开放数周至数月的免费调用窗口。本页集中展示当前仍在有效期内的限时免费活动。",
        "en_intro": "AI labs frequently open temporary free windows when launching new flagship models. Claim these time-limited offers before they expire.",
        "filter_fn": lambda it: it.get("free_type") == "限时活动",
    },
    {
        "slug": "signup-bonus",
        "zh_name": "注册送免费 Token",
        "en_name": "Free AI API Signup Credits",
        "zh_title": "新用户注册即送免费 Token / 代金券的大模型平台汇总（2026）",
        "en_title": "AI API Platforms With Free Signup Credits & Welcome Tokens (2026)",
        "zh_desc": "汇总新用户注册即可获赠百万至十亿级免费 Token 或代金券的 AI 平台，适合快速原型验证与批量测试。",
        "en_desc": "Platforms granting instant welcome credits or millions of free tokens upon signup—ideal for prototyping and benchmarking.",
        "zh_intro": "新户赠金通常额度大、支持旗舰模型，非常适合做 Demo 验证、数据清洗或一次性评测任务。",
        "en_intro": "Welcome credit packages typically unlock frontier models with higher rate limits than permanent free tiers. Browse all active signup bonuses below.",
        "filter_fn": lambda it: it.get("free_type") == "注册赠送",
    },
    {
        "slug": "global",
        "zh_name": "海外 / 全球可用免费 API",
        "en_name": "Global & International Free LLM APIs",
        "zh_title": "全球 / 海外开发者可用的免费大模型 API 与工具清单（2026）",
        "en_title": "Global Free LLM APIs Available Worldwide (2026 Verified)",
        "zh_desc": "精选面向全球开发者开放的免费 AI API 与编程工具（OpenRouter、NVIDIA NIM、Cline、Kilo Code、GitHub Copilot Free 等）。",
        "en_desc": "Verified free LLM APIs and AI coding tools accessible to international developers worldwide.",
        "zh_intro": "适合海外开发者或具备国际网络环境的团队，涵盖 OpenRouter、NVIDIA NIM、OVHcloud、GitHub Copilot Free、Cline、Kilo Code 等国际主流生态。",
        "en_intro": "Curated for global developers: international platforms with English dashboards, worldwide availability, and generous free tiers.",
        "filter_fn": lambda it: (
            (it.get("region") or "") == "国际"
            or any(k in (it.get("name") or "").lower() for k in (
                "openrouter", "nvidia", "cline", "kilo", "verdent", "ovh",
                "github", "antigravity", "bazaarlink", "opencode", "agnes",
                "inception", "lg exaone", "articul8", "scaledown", "siliconflow",
                "modelscope", "trae", "amd"
            ))
        ),
    },
    {
        "slug": "multimodal",
        "zh_name": "免费多模态 / 生图 / 语音 API",
        "en_name": "Free Multimodal, Image & Audio AI APIs",
        "zh_title": "免费 AI 生图 / 语音 / OCR / 多模态大模型 API 汇总（2026）",
        "en_title": "Free Multimodal, Image, Vision & Audio AI APIs (2026)",
        "zh_desc": "汇总支持免费图像生成、视觉理解、语音识别（ASR）、OCR 与多模态调用的 AI 平台。",
        "en_desc": "Discover free APIs for image generation, vision understanding, speech-to-text (ASR), OCR, and multimodal AI workloads.",
        "zh_intro": "除了纯文本对话，以下渠道还免费开放了文生图、多模态理解、Embedding、OCR 或语音识别能力。",
        "en_intro": "Beyond text chat: these platforms include free quotas for image generation, embeddings, OCR, speech recognition, or multimodal vision.",
        "filter_fn": lambda it: any(
            k in ((it.get("modality") or "") + " " + (it.get("quota") or "")).lower()
            for k in ("图", "视觉", "视频", "语音", "asr", "ocr", "embedding", "多模态", "kolors", "image", "vision", "audio")
        ),
    },
]

# ---------- 高意图横向对比页定义（动态从 data.json 匹配，永不过期） ----------
COMPARE_PAIRS = [
    ("siliconflow-vs-openrouter", "硅基流动", "OpenRouter", "硅基流动 SiliconFlow vs OpenRouter", "SiliconFlow vs OpenRouter"),
    ("aliyun-bailian-vs-volcengine", "阿里云百炼", "火山引擎", "阿里云百炼 vs 火山引擎 Ark", "Alibaba DashScope vs Volcengine Ark"),
    ("cline-vs-kilo-code", "Cline", "Kilo Code", "Cline vs Kilo Code 免费额度对比", "Cline vs Kilo Code Free Tier Comparison"),
    ("trae-vs-workbuddy", "TRAE", "WorkBuddy", "字节 TRAE vs WorkBuddy 免费额度对比", "ByteDance TRAE vs WorkBuddy Comparison"),
    ("nvidia-nim-vs-openrouter", "NVIDIA NIM", "OpenRouter", "NVIDIA NIM vs OpenRouter 免费 API 对比", "NVIDIA NIM vs OpenRouter Free API Comparison"),
    ("modelscope-vs-siliconflow", "魔搭社区", "硅基流动", "魔搭社区 ModelScope vs 硅基流动对比", "ModelScope vs SiliconFlow Free API Comparison"),
]


# ---------- 统一 CSS（沿用主站暖米色 + 青蓝高级视觉体系，移动端自适应） ----------
SHARED_CSS = r"""
:root{--bg:#F5F1E8;--bg2:#fff;--bg3:#EDE7D9;--line:rgba(34,52,58,.14);--text:#1F2A2E;--text2:#4C5A5E;--accent:#9EC7D8;--accent-deep:#2F6F82;--accent-soft:rgba(158,199,216,.22);--warn:#C08A2E;--warn-soft:rgba(192,138,46,.14);--ok:#1F7A52;--ok-soft:rgba(31,122,82,.12);--mono:"JetBrains Mono",ui-monospace,Menlo,monospace;--r:16px;--shadow:0 10px 30px rgba(34,52,58,.08);--sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",Inter,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--sans);background:var(--bg);color:var(--text);line-height:1.68}
a{color:var(--accent-deep);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1040px;margin:0 auto;padding:28px 20px 56px}
.topbar{background:rgba(245,241,232,.90);backdrop-filter:blur(16px) saturate(1.2);-webkit-backdrop-filter:blur(16px) saturate(1.2);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
.topbar-in{max-width:1040px;margin:0 auto;padding:13px 20px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.brand{display:inline-flex;align-items:center;gap:9px;font-weight:850;font-size:17px;color:var(--text);letter-spacing:-.01em}
.brand .dot{width:10px;height:10px;border-radius:50%;background:var(--accent-deep);box-shadow:0 0 0 4px var(--accent-soft)}
.tlinks{display:flex;align-items:center;gap:16px;flex-wrap:wrap;font-size:13.5px;font-weight:650}
.tlinks a{color:var(--text2);transition:.15s}
.tlinks a:hover{color:var(--accent-deep);text-decoration:none}
.lang-pill{padding:4px 11px;border-radius:99px;border:1px solid var(--line);background:var(--bg2);color:var(--accent-deep)!important;font-size:12.5px;font-weight:750}
.lang-pill:hover{background:var(--accent-soft);border-color:var(--accent-deep)}
.crumb{font-size:13px;color:var(--text2);margin-bottom:14px}
.crumb a{color:var(--text2)}
.hero{background:linear-gradient(180deg,#FFFFFF 0%,#FAF8F3 100%);border:1px solid rgba(34,52,58,.10);border-radius:20px;padding:28px 28px;box-shadow:0 8px 28px rgba(34,52,58,.06);margin-bottom:24px;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;top:-60px;right:-60px;width:240px;height:240px;border-radius:50%;background:radial-gradient(circle,rgba(158,199,216,.24),transparent 70%);pointer-events:none}
.badge{display:inline-block;font-size:12px;font-weight:800;padding:3px 10px;border-radius:99px;background:var(--accent-soft);color:var(--accent-deep);margin-bottom:10px}
.badge.warn{background:var(--warn-soft);color:var(--warn)}
.badge.ok{background:var(--ok-soft);color:var(--ok)}
h1{font-size:clamp(22px,3.8vw,32px);line-height:1.25;letter-spacing:-.015em;margin-bottom:10px}
.lead{color:var(--text2);font-size:15.5px;max-width:780px}
.meta-row{display:flex;gap:16px;flex-wrap:wrap;margin-top:14px;font-size:13px;color:var(--text2)}
.section{margin:26px 0}
.section h2{font-size:20px;color:var(--accent-deep);margin-bottom:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.card{background:var(--bg2);border:1px solid rgba(34,52,58,.10);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:9px;box-shadow:0 2px 10px rgba(34,52,58,.045),0 1px 2px rgba(34,52,58,.03);position:relative;overflow:hidden;transition:transform .2s cubic-bezier(.22,1,.36,1),box-shadow .2s ease,border-color .2s ease}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--accent-deep);opacity:0;transition:.2s ease}
.card:hover{transform:translateY(-4px);border-color:var(--accent);box-shadow:0 14px 32px rgba(34,52,58,.10),0 2px 6px rgba(34,52,58,.04)}
.card:hover::before{opacity:1}
.card h3{font-size:16.5px;line-height:1.35}
.card h3 a{color:var(--text)}
.card h3 a:hover{color:var(--accent-deep)}
.card .tags{display:flex;gap:6px;flex-wrap:wrap;font-size:11.5px}
.card .tag{background:var(--bg3);color:var(--text2);padding:2px 8px;border-radius:6px;font-weight:650}
.card .tag.free{background:var(--accent-soft);color:var(--accent-deep)}
.card .models{font-size:12.5px;color:var(--accent-deep);font-weight:650}
.card .desc{font-size:13.8px;color:var(--text2);flex:1}
.card .acts{display:flex;gap:8px;margin-top:6px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:6px;font-weight:750;font-size:13.5px;border-radius:99px;padding:8px 16px;background:var(--accent-deep);color:#fff!important;text-decoration:none!important}
.btn.line{background:var(--bg2);color:var(--accent-deep)!important;border:1px solid var(--accent)}
.btn.line:hover{background:var(--accent-soft)}
.tbl-wrap{overflow-x:auto;background:var(--bg2);border:1px solid var(--line);border-radius:var(--r)}
table{width:100%;border-collapse:collapse;font-size:13.8px}
th,td{padding:11px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--bg3);font-weight:750;color:var(--text);white-space:nowrap}
tr:last-child td{border-bottom:0}
pre{background:#1B262B;color:#E8F1F4;border-radius:12px;padding:16px;overflow-x:auto;font-family:var(--mono);font-size:13px;line-height:1.55}
.faq{display:grid;gap:10px}
.faq details{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.faq summary{font-weight:750;cursor:pointer;color:var(--text)}
.faq p{margin-top:8px;font-size:14.5px;color:var(--text2)}
.hub-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.hub-pill{display:inline-flex;align-items:center;padding:6px 12px;border-radius:99px;background:var(--bg2);border:1px solid var(--line);font-size:13px;font-weight:650;color:var(--text)}
.hub-pill:hover{border-color:var(--accent-deep);color:var(--accent-deep);text-decoration:none}
.foot{margin-top:40px;padding-top:20px;border-top:1px solid var(--line);font-size:13px;color:var(--text2);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
.calc-box{background:var(--bg2);border:1px solid var(--line);border-radius:var(--r);padding:22px;display:grid;gap:16px}
.calc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.calc-box label{display:block;font-size:13px;font-weight:700;color:var(--text2);margin-bottom:5px}
.calc-box input,.calc-box select{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:10px;font-size:15px;background:var(--bg)}
.stat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.stat-card{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:14px}
.stat-card .k{font-size:12px;color:var(--text2)}
.stat-card .v{font-size:22px;font-weight:850;color:var(--accent-deep);margin-top:4px}
.search-bar{width:100%;padding:12px 16px;border:1px solid var(--line);border-radius:99px;font-size:15px;background:var(--bg2);margin-bottom:16px}
@media(max-width:640px){.wrap{padding:20px 14px 44px}.hero{padding:18px 16px}}
"""


def _write_html(dist_dir, rel_path, content):
    out_path = os.path.join(dist_dir, rel_path.lstrip("/"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)


def _page_shell(
    *,
    lang,
    title,
    desc,
    canon,
    body_html,
    hreflang_zh=None,
    hreflang_en=None,
    json_lds=None,
    og_image="https://token-fbi.com/img/og/default.jpg",
    site="https://token-fbi.com",
    noindex=False,
):
    is_en = lang.startswith("en")
    hl = []
    if hreflang_zh:
        hl.append(f'<link rel="alternate" hreflang="zh-CN" href="{esc(hreflang_zh)}">')
    if hreflang_en:
        hl.append(f'<link rel="alternate" hreflang="en" href="{esc(hreflang_en)}">')
        hl.append(f'<link rel="alternate" hreflang="x-default" href="{esc(hreflang_en)}">')
    elif hreflang_zh:
        hl.append(f'<link rel="alternate" hreflang="x-default" href="{esc(hreflang_zh)}">')
    hl_html = "\n".join(hl)
    robots_html = '<meta name="robots" content="noindex, follow">' if noindex else ""
    ld_html = "\n".join(
        f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        for ld in (json_lds or [])
    )

    if is_en:
        nav = (
            f'<header class="topbar"><div class="topbar-in">'
            f'<a class="brand" href="/en/"><span class="dot"></span>Token FBI</a>'
            f'<nav class="tlinks">'
            f'<a href="/en/">All Free APIs</a>'
            f'<a href="/en/models/">By Model</a>'
            f'<a href="/en/free/">By Category</a>'
            f'<a href="/en/tools/token-calculator/">Token Calculator</a>'
            f'<a href="/ai-pick/">AI Events</a>'
            f'<a class="lang-pill" href="{esc(hreflang_zh or "/")}" hreflang="zh-CN">中文</a>'
            f'</nav></div></header>'
        )
        footer = (
            '<footer class="foot">'
            '<div>© 2026 Token FBI — Open-source, daily-verified Free AI API & Token Directory.</div>'
            '<div><a href="/en/">Home</a> · <a href="/en/models/">Models</a> · <a href="/en/free/">Categories</a> · '
            '<a href="/en/llms.txt">llms.txt</a> · <a href="https://github.com/hope0719/token-fbi" target="_blank" rel="noopener">GitHub</a></div>'
            '</footer>'
        )
        # 英文页用 <body class="en-page">，保持干净英文阅读体验（不注入中文顶栏推广条）
        body_tag = '<body class="en-page">'
    else:
        nav = (
            f'<header class="topbar"><div class="topbar-in">'
            f'<a class="brand" href="/"><span class="dot"></span>Token FBI</a>'
            f'<nav class="tlinks">'
            f'<a href="/">全部情报</a>'
            f'<a href="/guides/">测评指南</a>'
            f'<a href="/models/">按模型找免费</a>'
            f'<a href="/free/">按场景筛选</a>'
            f'<a href="/tools/token-calculator/">额度换算器</a>'
            f'<a href="/ai-pick/">活动雷达</a>'
            f'<a href="/table/">完整表</a>'
            f'<a class="lang-pill" href="{esc(hreflang_en or "/en/")}" hreflang="en">EN</a>'
            f'</nav></div></header>'
        )
        footer = (
            '<footer class="foot">'
            '<div>© 2026 Token FBI（Token 情报局）· 开源免费 AI 额度情报站</div>'
            '<div><a href="/">首页</a> · <a href="/guides/">测评指南</a> · <a href="/models/">模型专题</a> · <a href="/free/">场景专题</a> · '
            '<a href="/ai-pick/">活动雷达</a> · <a href="/en/">English</a></div>'
            '</footer>'
        )
        body_tag = "<body>"

    return f"""<!DOCTYPE html>
<html lang="{esc(lang)}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
{hl_html}
<link rel="alternate" type="application/rss+xml" title="Token FBI Feed" href="{site}/feed.xml">
{robots_html}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Token FBI">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:image" content="{esc(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(og_image)}">
{ld_html}
<style>{SHARED_CSS}</style>
</head>
{body_tag}
{nav}
<main class="wrap">
{body_html}
{footer}
</main>
</body>
</html>"""


def _en_free_label(free_type):
    m = {
        "长期免费": "Permanent Free",
        "免费层": "Free Tier",
        "注册赠送": "Signup Credits",
        "限时活动": "Limited Promo",
        "每日赠送": "Daily Free Quota",
        "付费中转": "Pay-as-you-go",
    }
    return m.get(free_type or "", "Free")


def _en_cat_label(cat):
    return {"model": "API Platform", "tool": "AI Coding / Tool", "event": "Event"}.get(cat or "", "AI Resource")


def _en_region_label(region):
    return "Global" if (region or "") in ("", "国际", "全球") else str(region)


def _match_model_hubs(it):
    hay = " ".join([
        str(it.get("name") or ""),
        str(it.get("vendor") or ""),
        str(it.get("modality") or ""),
        str(it.get("quota") or ""),
    ]).lower()
    matched = []
    for h in MODEL_HUBS:
        if any(kw in hay for kw in h["keywords"]):
            matched.append(h)
    return matched


def get_item_hub_links_html(it):
    """供 build.py 详情页调用：为每条详情页生成可点击的模型与场景 Hub 双向内链。"""
    links = []
    for h in _match_model_hubs(it):
        links.append(f'<a class="hub-tag" href="/models/{h["slug"]}/">{esc(h["zh_name"])} 免费额度</a>')
    for sc in SCENARIO_HUBS:
        try:
            if sc["filter_fn"](it):
                links.append(f'<a class="hub-tag" href="/free/{sc["slug"]}/">{esc(sc["zh_name"])}</a>')
        except Exception:
            pass
    if not links:
        return ""
    return (
        '<section class="hub-tags-sec"><h2>相关免费专题</h2>'
        '<div class="hub-tags">' + "".join(links[:8]) + "</div></section>"
    )


def get_item_enrichment_html(it, is_retired=False, alternatives=None):
    """供 build.py 详情页调用：解决薄内容问题，自动补齐实操调用代码、FAQ 与下架平替模块。"""
    raw_name = str(it.get("name") or "").strip()
    cat = it.get("category") or "model"
    free = it.get("free_type") or "免费"
    region = (it.get("region") or "").strip() or "不限"
    validity = (it.get("validity") or "").strip() or "长期（以平台官方为准）"
    modality = (it.get("modality") or "").strip() or "主流大模型"

    if is_retired:
        alt_rows = ""
        for a in (alternatives or [])[:4]:
            alt_rows += (
                f'<li><a href="/intel/{esc(a.get("detail_slug"))}/">{esc(a.get("name"))}</a>'
                f'<span>{esc((a.get("quota") or "").replace(chr(10), " ")[:48])}</span></li>'
            )
        return (
            '<div class="note-warn">⚠️ 该平台免费活动已下架或口径失效，本页仅保留历史核验记录。下方为你精选当前仍可免费领取的热门平替渠道：</div>'
            + (f'<section class="related"><h2>2026 当前可用最佳平替推荐</h2><ul>{alt_rows}</ul>'
               f'<p style="margin-top:8px"><a class="rel-all" href="/free/permanent/">查看全部长期免费 AI 渠道 →</a></p></section>'
               if alt_rows else "")
        )

    parts = []
    # 若条目未手写 guide，自动生成 3 步快速上手与 OpenAI 兼容调用示例
    if not it.get("guide"):
        if cat == "model":
            parts.append(
                f'<section class="guide"><span class="g-flag">快速上手</span>'
                f'<h2>{esc(raw_name)} 免费 API 领取与接入步骤</h2>'
                f'<ol class="guide-steps">'
                f'<li><h3>打开官方入口完成注册</h3><p>点击下方「前往平台入口」注册账号（适用地区：{esc(region)}，类型：{esc(free)}）。</p></li>'
                f'<li><h3>在控制台创建 API Key</h3><p>进入平台的 API Keys / 密钥管理页面新建密钥，并确认免费模型列表（支持：{esc(modality[:80])}）。</p></li>'
                f'<li><h3>使用 OpenAI 兼容 SDK 或客户端调用</h3>'
                f'<p>大多数平台均兼容 OpenAI 协议，可直接填入 Cherry Studio、Chatbox、Cline 或以下 Python 模板：</p>'
                f'<div class="guide-code">from openai import OpenAI\n'
                f'client = OpenAI(api_key="YOUR_API_KEY", base_url="PLATFORM_BASE_URL")\n'
                f'resp = client.chat.completions.create(\n'
                f'    model="FREE_MODEL_ID",\n'
                f'    messages=[{{"role": "user", "content": "Hello"}}]\n'
                f')\nprint(resp.choices[0].message.content)</div></li>'
                f'</ol></section>'
            )
        else:
            parts.append(
                f'<section class="guide"><span class="g-flag">快速上手</span>'
                f'<h2>{esc(raw_name)} 免费额度领取与使用说明</h2>'
                f'<ol class="guide-steps">'
                f'<li><h3>访问官方活动 / 下载页面</h3><p>点击底部「前往平台入口」，按提示注册或下载客户端（适用地区：{esc(region)}）。</p></li>'
                f'<li><h3>核对免费档规则与模型倍率</h3><p>当前口径属于「{esc(free)}」，截止/有效期：{esc(validity)}。建议先测试 0.1× 或免费模型以延长额度使用时间。</p></li>'
                f'<li><h3>搭配同类免费工具轮换使用</h3><p>单平台免费额度通常有日/月上限，可在下方「同类免费额度」或 <a href="/free/ai-coding-ide/">AI 编程工具汇总页</a> 选择 2–3 款组合使用。</p></li>'
                f'</ol></section>'
            )

    # 动态 FAQ（文字 + JSON-LD 由 build.py 一起注入）
    q1 = f"{raw_name} 的免费额度需要绑卡或付费吗？"
    a1 = f"根据 Token FBI 最近核验，{raw_name} 当前属于「{free}」类型，基础免费额度可按平台规则直接领取，无需预先付费；如平台政策临时调整，请以官方页面为准。"
    q2 = f"{raw_name} 支持哪些免费大模型？"
    a2 = f"当前核验支持的主要模型/能力包括：{modality}。"
    q3 = f"{raw_name} 的免费活动什么时候截止？"
    a3 = f"当前记录的有效期口径为：{validity}。Token FBI 每日自动巡检更新，如发现额度失效可在 GitHub 提 Issue 反馈。"
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q1, "acceptedAnswer": {"@type": "Answer", "text": a1}},
            {"@type": "Question", "name": q2, "acceptedAnswer": {"@type": "Answer", "text": a2}},
            {"@type": "Question", "name": q3, "acceptedAnswer": {"@type": "Answer", "text": a3}},
        ],
    }
    parts.append(
        f'<section><h2>常见问题（FAQ）</h2>'
        f'<div class="faq-mini">'
        f'<details open><summary>{esc(q1)}</summary><p>{esc(a1)}</p></details>'
        f'<details><summary>{esc(q2)}</summary><p>{esc(a2)}</p></details>'
        f'<details><summary>{esc(q3)}</summary><p>{esc(a3)}</p></details>'
        f'</div>'
        f'<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>'
        f'</section>'
    )
    return "\n".join(parts)


def get_home_seo_hubs_html():
    """供 build.py 首页调用：在首页输出高权重专题导航区块（不使用 class='chips'）。"""
    m_links = "".join(
        f'<a class="hub-nav-pill" href="/models/{h["slug"]}/">{esc(h["zh_name"])} 免费 API</a>'
        for h in MODEL_HUBS
    )
    s_links = "".join(
        f'<a class="hub-nav-pill" href="/free/{sc["slug"]}/">{esc(sc["zh_name"])}</a>'
        for sc in SCENARIO_HUBS
    )
    c_links = "".join(
        f'<a class="hub-nav-pill" href="/compare/{slug}/">{esc(zh_t)}</a>'
        for slug, _, _, zh_t, _ in COMPARE_PAIRS
    )
    return (
        '<section class="section" id="seo-hubs"><div class="wrap">'
        '<div class="hub-nav-card">'
        '<h2 class="sec-title" style="text-align:left;font-size:20px;margin-bottom:4px">专题直达：按模型 / 场景 / 横向对比找免费额度</h2>'
        '<p style="font-size:13.5px;color:var(--text2)">所有专题页与英文出海站均随每日巡检自动同步更新，直接按你的需求精准定位。</p>'
        '<div class="hub-nav-grid">'
        f'<div class="hub-nav-col"><h3>按热门模型</h3><div class="hub-nav-group">{m_links}</div></div>'
        f'<div class="hub-nav-col"><h3>按使用场景与工具</h3><div class="hub-nav-group">{s_links}'
        f'<a class="hub-nav-pill" href="/tools/token-calculator/">Token 额度换算器</a>'
        f'<a class="hub-nav-pill" href="/en/" hreflang="en">English Edition (Global)</a></div></div>'
        f'<div class="hub-nav-col"><h3>热门横向对比</h3><div class="hub-nav-group">{c_links}</div></div>'
        '</div></div></div></section>'
    )


def _render_cards_zh(matched_items):
    cards = []
    for it in matched_items:
        ds = it.get("detail_slug") or ""
        name = esc(it.get("name"))
        free = esc(it.get("free_type") or "免费")
        cat = esc({"model": "大模型 API", "tool": "AI 工具"}.get(it.get("category"), "情报"))
        region = esc(it.get("region") or "不限")
        mod = esc((it.get("modality") or "")[:95])
        quota = esc((it.get("quota") or "").replace("\n", " ")[:140])
        detail_url = f"/intel/{ds}/" if ds else "/"
        cards.append(
            f'<article class="card">'
            f'<div class="tags"><span class="tag free">{free}</span><span class="tag">{cat}</span><span class="tag">{region}</span></div>'
            f'<h3><a href="{detail_url}">{name}</a></h3>'
            + (f'<div class="models">{mod}</div>' if mod else "")
            + f'<p class="desc">{quota}</p>'
            f'<div class="acts"><a class="btn" href="{detail_url}">查看详情与教程 →</a></div>'
            f'</article>'
        )
    return '<div class="grid">' + "".join(cards) + "</div>"


def _render_cards_en(matched_items, en_slug_map):
    cards = []
    for it in matched_items:
        raw_name = it.get("name") or ""
        es = en_slug_map.get(it.get("detail_slug"), slugify_ascii(raw_name))
        name = esc(raw_name)
        free = esc(_en_free_label(it.get("free_type")))
        cat = esc(_en_cat_label(it.get("category")))
        region = esc(_en_region_label(it.get("region")))
        mod = esc((it.get("modality") or "")[:100])
        quota = esc((it.get("quota") or "").replace("\n", " ")[:150])
        url = f"/en/providers/{es}/"
        entry = esc(it.get("entry_url") or url)
        cards.append(
            f'<article class="card" data-search="{esc((raw_name + " " + (it.get("modality") or "") + " " + free).lower())}">'
            f'<div class="tags"><span class="tag free">{free}</span><span class="tag">{cat}</span><span class="tag">{region}</span></div>'
            f'<h3><a href="{url}">{name}</a></h3>'
            + (f'<div class="models">{mod}</div>' if mod else "")
            + f'<p class="desc">{quota}</p>'
            f'<div class="acts"><a class="btn" href="{url}">Details & Setup →</a>'
            + (f'<a class="btn line" href="{entry}" target="_blank" rel="noopener">Official Site ↗</a>' if entry.startswith("http") else "")
            + f'</div></article>'
        )
    return '<div class="grid">' + "".join(cards) + "</div>"


def _build_model_and_scenario_hubs(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries):
    # 1. /models/ 索引页（中英）
    m_cards_zh = []
    m_cards_en = []
    for h in MODEL_HUBS:
        matched = [it for it in editorial if any(kw in " ".join([
            str(it.get("name") or ""), str(it.get("vendor") or ""),
            str(it.get("modality") or ""), str(it.get("quota") or "")
        ]).lower() for kw in h["keywords"])]
        cnt = len(matched)
        m_cards_zh.append(
            f'<article class="card"><div class="tags"><span class="tag free">{cnt} 个可用渠道</span></div>'
            f'<h3><a href="/models/{h["slug"]}/">{esc(h["zh_name"])} 免费 API 汇总</a></h3>'
            f'<p class="desc">{esc(h["zh_desc"])}</p>'
            f'<div class="acts"><a class="btn" href="/models/{h["slug"]}/">查看 {cnt} 个渠道 →</a></div></article>'
        )
        m_cards_en.append(
            f'<article class="card"><div class="tags"><span class="tag free">{cnt} Verified Providers</span></div>'
            f'<h3><a href="/en/models/{h["slug"]}/">Free {esc(h["en_name"])} APIs</a></h3>'
            f'<p class="desc">{esc(h["en_desc"])}</p>'
            f'<div class="acts"><a class="btn" href="/en/models/{h["slug"]}/">View {cnt} Providers →</a></div></article>'
        )
        if cnt == 0:
            continue

        # 中文模型 Hub
        zh_url = f"{site}/models/{h['slug']}/"
        en_url = f"{site}/en/models/{h['slug']}/"
        item_list_zh = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": h["zh_title"],
            "numberOfItems": cnt,
            "itemListElement": [
                {"@type": "ListItem", "position": idx, "name": it.get("name"), "url": f"{site}/intel/{it.get('detail_slug')}/"}
                for idx, it in enumerate(matched, 1)
            ],
        }
        faq_zh = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f"2026 年有哪些免费调用 {h['zh_name']} 的渠道？",
                 "acceptedAnswer": {"@type": "Answer", "text": f"Token FBI 当前共核验收录 {cnt} 个支持 {h['zh_name']} 的免费渠道，包括 " + "、".join(it.get("name", "") for it in matched[:5]) + " 等。"}},
                {"@type": "Question", "name": f"免费调用 {h['zh_name']} API 需要绑卡吗？",
                 "acceptedAnswer": {"@type": "Answer", "text": "本页收录的渠道均以无需绑卡或官方免费层/新户赠金为主，具体门槛请查看各渠道详情页核验说明。"}},
            ],
        }
        other_hubs_zh = "".join(
            f'<a class="hub-pill" href="/models/{x["slug"]}/">{esc(x["zh_name"])}</a>'
            for x in MODEL_HUBS if x["slug"] != h["slug"]
        )
        body_zh = f"""
<div class="crumb"><a href="/">首页</a> / <a href="/models/">按模型找免费</a> / {esc(h["zh_name"])}</div>
<section class="hero">
  <span class="badge ok">2026 每日核验 · 当前 {cnt} 个可用渠道</span>
  <h1>{esc(h["zh_title"])}</h1>
  <p class="lead">{esc(h["zh_intro"])}</p>
  <div class="meta-row"><span>最近更新：{anchored}</span><span>无需注册直接查看</span><span><a href="/en/models/{h['slug']}/" hreflang="en">View English Version →</a></span></div>
</section>
<section class="section">
  <h2>全部支持 {esc(h["zh_name"])} 的免费平台（{cnt} 个）</h2>
  {_render_cards_zh(matched)}
</section>
<section class="section">
  <h2>OpenAI 兼容 SDK 快速调用示例</h2>
  <pre>from openai import OpenAI

client = OpenAI(
    api_key="YOUR_FREE_API_KEY",
    base_url="https://api.example.com/v1"  # 替换为上方任意平台 Base URL
)
res = client.chat.completions.create(
    model="{esc(h["sample_model"])}",
    messages=[{{"role": "user", "content": "用三句话介绍你自己"}}]
)
print(res.choices[0].message.content)</pre>
</section>
<section class="section">
  <h2>常见问题</h2>
  <div class="faq">
    <details open><summary>2026 年有哪些免费调用 {esc(h["zh_name"])} 的渠道？</summary><p>当前共核验 {cnt} 个可用渠道，包括 {esc("、".join(it.get("name","") for it in matched[:6]))}。数据每日自动巡检更新。</p></details>
    <details><summary>免费额度够日常开发或接入客户端吗？</summary><p>个人学习、Demo 验证和日常 Cherry Studio / Cline 使用完全足够；生产高并发场景建议结合多个免费渠道轮换或升级按量付费。</p></details>
  </div>
</section>
<section class="section"><h2>其他热门免费模型专题</h2><div class="hub-links">{other_hubs_zh}</div></section>
"""
        _write_html(dist_dir, f"models/{h['slug']}/index.html", _page_shell(
            lang="zh-CN", title=f"{h['zh_title']}｜Token FBI", desc=h["zh_desc"],
            canon=zh_url, body_html=body_zh, hreflang_zh=zh_url, hreflang_en=en_url,
            json_lds=[item_list_zh, faq_zh], site=site,
        ))
        sitemap_entries.append((zh_url, anchored))

        # 英文模型 Hub
        item_list_en = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": h["en_title"],
            "numberOfItems": cnt,
            "itemListElement": [
                {"@type": "ListItem", "position": idx, "name": it.get("name"),
                 "url": f"{site}/en/providers/{en_slug_map.get(it.get('detail_slug'), slugify_ascii(it.get('name')))}/"}
                for idx, it in enumerate(matched, 1)
            ],
        }
        other_hubs_en = "".join(
            f'<a class="hub-pill" href="/en/models/{x["slug"]}/">Free {esc(x["en_name"])} API</a>'
            for x in MODEL_HUBS if x["slug"] != h["slug"]
        )
        body_en = f"""
<div class="crumb"><a href="/en/">Home</a> / <a href="/en/models/">Models</a> / {esc(h["en_name"])}</div>
<section class="hero">
  <span class="badge ok">Verified {anchored} · {cnt} Active Free Channels</span>
  <h1>{esc(h["en_title"])}</h1>
  <p class="lead">{esc(h["en_intro"])}</p>
  <div class="meta-row"><span>Updated daily</span><span>No login required</span><span><a href="/models/{h['slug']}/" hreflang="zh-CN">查看中文版 →</a></span></div>
</section>
<section class="section">
  <h2>All Verified Free {esc(h["en_name"])} Providers ({cnt})</h2>
  {_render_cards_en(matched, en_slug_map)}
</section>
<section class="section">
  <h2>Quick-Start Code (OpenAI-Compatible SDK)</h2>
  <pre>from openai import OpenAI

client = OpenAI(
    api_key="YOUR_FREE_API_KEY",
    base_url="https://api.provider.com/v1"
)
response = client.chat.completions.create(
    model="{esc(h["sample_model"])}",
    messages=[{{"role": "user", "content": "Explain quantum computing in 3 sentences."}}]
)
print(response.choices[0].message.content)</pre>
</section>
<section class="section"><h2>Explore Other Free Model APIs</h2><div class="hub-links">{other_hubs_en}</div></section>
"""
        _write_html(dist_dir, f"en/models/{h['slug']}/index.html", _page_shell(
            lang="en", title=f"{h['en_title']} | Token FBI", desc=h["en_desc"],
            canon=en_url, body_html=body_en, hreflang_zh=zh_url, hreflang_en=en_url,
            json_lds=[item_list_en], site=site,
        ))
        sitemap_entries.append((en_url, anchored))

    # 写 /models/ 和 /en/models/ 聚合目录页
    _write_html(dist_dir, "models/index.html", _page_shell(
        lang="zh-CN", title="按模型查找免费大模型 API 汇总（DeepSeek / Qwen / GLM / Kimi / Gemini）｜Token FBI",
        desc="按大模型家族快速查找当前可免费调用的 API 平台与编程工具，覆盖 DeepSeek、通义千问 Qwen、智谱 GLM、Kimi、Gemini、MiniMax 等。",
        canon=f"{site}/models/", hreflang_zh=f"{site}/models/", hreflang_en=f"{site}/en/models/",
        body_html=f'<div class="crumb"><a href="/">首页</a> / 按模型找免费</div>'
                  f'<section class="hero"><span class="badge">模型专题目录</span><h1>按大模型查找免费 API 额度</h1>'
                  f'<p class="lead">选择你想调用的模型家族，直接查看当前所有可免费使用或免绑卡领取额度的平台。</p></section>'
                  f'<div class="grid">{"".join(m_cards_zh)}</div>',
        site=site,
    ))
    sitemap_entries.append((f"{site}/models/", anchored))

    _write_html(dist_dir, "en/models/index.html", _page_shell(
        lang="en", title="Free LLM APIs by Model (DeepSeek, Qwen, GLM, Kimi, Gemini) | Token FBI",
        desc="Browse daily-verified free AI API providers grouped by model family: DeepSeek, Qwen, Zhipu GLM, Kimi, Google Gemini, MiniMax, and more.",
        canon=f"{site}/en/models/", hreflang_zh=f"{site}/models/", hreflang_en=f"{site}/en/models/",
        body_html=f'<div class="crumb"><a href="/en/">Home</a> / Models</div>'
                  f'<section class="hero"><span class="badge">Model Directory</span><h1>Free LLM APIs by Model Family</h1>'
                  f'<p class="lead">Pick a model family to see every currently active platform offering free API keys, signup credits, or free coding tool access.</p></section>'
                  f'<div class="grid">{"".join(m_cards_en)}</div>',
        site=site,
    ))
    sitemap_entries.append((f"{site}/en/models/", anchored))

    # 2. 场景聚合页 /free/<slug>/ 与 /en/free/<slug>/
    s_cards_zh = []
    s_cards_en = []
    for sc in SCENARIO_HUBS:
        matched = [it for it in editorial if sc["filter_fn"](it)]
        cnt = len(matched)
        s_cards_zh.append(
            f'<article class="card"><div class="tags"><span class="tag free">{cnt} 个渠道</span></div>'
            f'<h3><a href="/free/{sc["slug"]}/">{esc(sc["zh_name"])}</a></h3>'
            f'<p class="desc">{esc(sc["zh_desc"])}</p>'
            f'<div class="acts"><a class="btn" href="/free/{sc["slug"]}/">查看专题 →</a></div></article>'
        )
        s_cards_en.append(
            f'<article class="card"><div class="tags"><span class="tag free">{cnt} Providers</span></div>'
            f'<h3><a href="/en/free/{sc["slug"]}/">{esc(sc["en_name"])}</a></h3>'
            f'<p class="desc">{esc(sc["en_desc"])}</p>'
            f'<div class="acts"><a class="btn" href="/en/free/{sc["slug"]}/">Explore →</a></div></article>'
        )
        if cnt == 0:
            continue
        zh_url = f"{site}/free/{sc['slug']}/"
        en_url = f"{site}/en/free/{sc['slug']}/"
        other_sc_zh = "".join(f'<a class="hub-pill" href="/free/{x["slug"]}/">{esc(x["zh_name"])}</a>' for x in SCENARIO_HUBS if x["slug"] != sc["slug"])
        other_sc_en = "".join(f'<a class="hub-pill" href="/en/free/{x["slug"]}/">{esc(x["en_name"])}</a>' for x in SCENARIO_HUBS if x["slug"] != sc["slug"])

        body_zh = f"""
<div class="crumb"><a href="/">首页</a> / <a href="/free/">按场景筛选</a> / {esc(sc["zh_name"])}</div>
<section class="hero">
  <span class="badge ok">每日核验 · 共 {cnt} 个符合条件</span>
  <h1>{esc(sc["zh_title"])}</h1>
  <p class="lead">{esc(sc["zh_intro"])}</p>
  <div class="meta-row"><span>最近更新：{anchored}</span><span><a href="/en/free/{sc['slug']}/" hreflang="en">English Version →</a></span></div>
</section>
<section class="section">{_render_cards_zh(matched)}</section>
<section class="section"><h2>其他免费场景专题</h2><div class="hub-links">{other_sc_zh}</div></section>
"""
        _write_html(dist_dir, f"free/{sc['slug']}/index.html", _page_shell(
            lang="zh-CN", title=f"{sc['zh_title']}｜Token FBI", desc=sc["zh_desc"],
            canon=zh_url, body_html=body_zh, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
        ))
        sitemap_entries.append((zh_url, anchored))

        body_en = f"""
<div class="crumb"><a href="/en/">Home</a> / <a href="/en/free/">Categories</a> / {esc(sc["en_name"])}</div>
<section class="hero">
  <span class="badge ok">Verified {anchored} · {cnt} Active Providers</span>
  <h1>{esc(sc["en_title"])}</h1>
  <p class="lead">{esc(sc["en_intro"])}</p>
  <div class="meta-row"><span>Updated daily</span><span><a href="/free/{sc['slug']}/" hreflang="zh-CN">中文版 →</a></span></div>
</section>
<section class="section">{_render_cards_en(matched, en_slug_map)}</section>
<section class="section"><h2>More Free AI Categories</h2><div class="hub-links">{other_sc_en}</div></section>
"""
        _write_html(dist_dir, f"en/free/{sc['slug']}/index.html", _page_shell(
            lang="en", title=f"{sc['en_title']} | Token FBI", desc=sc["en_desc"],
            canon=en_url, body_html=body_en, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
        ))
        sitemap_entries.append((en_url, anchored))

    _write_html(dist_dir, "free/index.html", _page_shell(
        lang="zh-CN", title="按场景查找免费 AI API 与编程工具（免绑卡 / 永久免费 / 限时活动）｜Token FBI",
        desc="按使用门槛与场景精选免费大模型 API、免绑卡渠道、AI 编程 IDE、注册赠金与限时免费活动。",
        canon=f"{site}/free/", hreflang_zh=f"{site}/free/", hreflang_en=f"{site}/en/free/",
        body_html=f'<div class="crumb"><a href="/">首页</a> / 按场景筛选</div>'
                  f'<section class="hero"><span class="badge">场景专题目录</span><h1>按场景查找免费 AI 额度</h1>'
                  f'<p class="lead">无论是免绑卡白嫖、长期免费层还是 AI 编程 IDE，这里都为你分门别类整理好了。</p></section>'
                  f'<div class="grid">{"".join(s_cards_zh)}</div>',
        site=site,
    ))
    sitemap_entries.append((f"{site}/free/", anchored))

    _write_html(dist_dir, "en/free/index.html", _page_shell(
        lang="en", title="Free AI APIs by Category (No Credit Card, Permanent Free, AI IDEs) | Token FBI",
        desc="Browse free LLM APIs and AI coding tools by category: no-credit-card tiers, permanent free APIs, signup credits, and limited-time promos.",
        canon=f"{site}/en/free/", hreflang_zh=f"{site}/free/", hreflang_en=f"{site}/en/free/",
        body_html=f'<div class="crumb"><a href="/en/">Home</a> / Categories</div>'
                  f'<section class="hero"><span class="badge">Categories</span><h1>Free AI Resources by Category</h1>'
                  f'<p class="lead">Filter daily-verified free LLM APIs and AI coding tools by requirement and usage scenario.</p></section>'
                  f'<div class="grid">{"".join(s_cards_en)}</div>',
        site=site,
    ))
    sitemap_entries.append((f"{site}/en/free/", anchored))


def _build_compare_pages(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries):
    def find_item(kw):
        kw_l = kw.lower()
        for it in editorial:
            if kw_l in (it.get("name") or "").lower():
                return it
        return None

    for cslug, kw_a, kw_b, zh_title, en_title in COMPARE_PAIRS:
        a = find_item(kw_a)
        b = find_item(kw_b)
        if not a or not b:
            continue
        zh_url = f"{site}/compare/{cslug}/"
        en_url = f"{site}/en/compare/{cslug}/"
        na, nb = esc(a.get("name")), esc(b.get("name"))
        tbl_zh = f"""
<div class="tbl-wrap"><table>
<thead><tr><th>对比维度</th><th>{na}</th><th>{nb}</th></tr></thead>
<tbody>
<tr><td>免费类型</td><td>{esc(a.get("free_type") or "免费")}</td><td>{esc(b.get("free_type") or "免费")}</td></tr>
<tr><td>适用地区</td><td>{esc(a.get("region") or "不限")}</td><td>{esc(b.get("region") or "不限")}</td></tr>
<tr><td>有效期口径</td><td>{esc(a.get("validity") or "长期")}</td><td>{esc(b.get("validity") or "长期")}</td></tr>
<tr><td>支持模型 / 能力</td><td>{esc(a.get("modality") or "-")}</td><td>{esc(b.get("modality") or "-")}</td></tr>
<tr><td>免费额度详情</td><td>{esc((a.get("quota") or "").replace(chr(10), " "))}</td><td>{esc((b.get("quota") or "").replace(chr(10), " "))}</td></tr>
<tr><td>核验详情页</td><td><a class="btn" href="/intel/{a.get('detail_slug')}/">查看 {na} →</a></td><td><a class="btn" href="/intel/{b.get('detail_slug')}/">查看 {nb} →</a></td></tr>
</tbody></table></div>"""
        body_zh = f"""
<div class="crumb"><a href="/">首页</a> / 对比评测 / {esc(zh_title)}</div>
<section class="hero">
  <span class="badge ok">实时数据对比 · 更新于 {anchored}</span>
  <h1>{esc(zh_title)}：2026 哪家免费额度更香？</h1>
  <p class="lead">基于 Token FBI 每日同步的真实核验数据，从免费类型、支持模型、地区门槛与最新额度口径全方位对比 {na} 与 {nb}。</p>
</section>
<section class="section"><h2>核心参数对比表</h2>{tbl_zh}</section>
<section class="section"><h2>选型建议</h2>
  <p style="color:var(--text2)">两者均提供零成本上手通道，建议同时注册作为互为备份的免费额度池：日常主力优先选永久/每日刷新档，高并发或旗舰模型测试可配合新户赠金使用。</p>
</section>"""
        _write_html(dist_dir, f"compare/{cslug}/index.html", _page_shell(
            lang="zh-CN", title=f"{zh_title}（2026 免费额度与模型实测对比）｜Token FBI",
            desc=f"对比 {a.get('name')} 与 {b.get('name')} 的免费额度、支持模型、适用地区与有效期，帮你选出最适合的免费 AI 渠道。",
            canon=zh_url, body_html=body_zh, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
        ))
        sitemap_entries.append((zh_url, anchored))

        es_a = en_slug_map.get(a.get("detail_slug"), slugify_ascii(a.get("name")))
        es_b = en_slug_map.get(b.get("detail_slug"), slugify_ascii(b.get("name")))
        tbl_en = f"""
<div class="tbl-wrap"><table>
<thead><tr><th>Dimension</th><th>{na}</th><th>{nb}</th></tr></thead>
<tbody>
<tr><td>Free Tier Type</td><td>{esc(_en_free_label(a.get("free_type")))}</td><td>{esc(_en_free_label(b.get("free_type")))}</td></tr>
<tr><td>Region</td><td>{esc(_en_region_label(a.get("region")))}</td><td>{esc(_en_region_label(b.get("region")))}</td></tr>
<tr><td>Models / Capabilities</td><td>{esc(a.get("modality") or "-")}</td><td>{esc(b.get("modality") or "-")}</td></tr>
<tr><td>Quota Details</td><td>{esc((a.get("quota") or "").replace(chr(10), " "))}</td><td>{esc((b.get("quota") or "").replace(chr(10), " "))}</td></tr>
<tr><td>Provider Guide</td><td><a class="btn" href="/en/providers/{es_a}/">View {na} →</a></td><td><a class="btn" href="/en/providers/{es_b}/">View {nb} →</a></td></tr>
</tbody></table></div>"""
        body_en = f"""
<div class="crumb"><a href="/en/">Home</a> / Compare / {esc(en_title)}</div>
<section class="hero">
  <span class="badge ok">Live Data Comparison · Updated {anchored}</span>
  <h1>{esc(en_title)} (2026)</h1>
  <p class="lead">Side-by-side comparison of {na} vs {nb} free quotas, supported models, and regional availability, auto-synced daily from Token FBI.</p>
</section>
<section class="section"><h2>Feature & Free Quota Comparison</h2>{tbl_en}</section>"""
        _write_html(dist_dir, f"en/compare/{cslug}/index.html", _page_shell(
            lang="en", title=f"{en_title} (2026 Free Tier & Models) | Token FBI",
            desc=f"Compare {a.get('name')} vs {b.get('name')} free API quotas, supported models, and developer limits in 2026.",
            canon=en_url, body_html=body_en, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
        ))
        sitemap_entries.append((en_url, anchored))


def _build_english_edition(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries):
    # 把国际/英文开发者最常用的渠道排在前面
    def _en_rank(it):
        n = (it.get("name") or "").lower()
        if any(k in n for k in ("openrouter", "nvidia", "github copilot", "cline", "kilo code", "google antigravity", "ovh", "opencode", "verdent", "siliconflow", "modelscope", "trae", "amd")):
            return 0
        if (it.get("region") or "") == "国际":
            return 1
        return 2

    en_sorted = sorted(editorial, key=_en_rank)
    model_pills = "".join(f'<a class="hub-pill" href="/en/models/{h["slug"]}/">Free {esc(h["en_name"])} API</a>' for h in MODEL_HUBS)
    cat_pills = "".join(f'<a class="hub-pill" href="/en/free/{sc["slug"]}/">{esc(sc["en_name"])}</a>' for sc in SCENARIO_HUBS)

    home_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Token FBI — Free LLM API & AI Credits Directory 2026",
        "url": f"{site}/en/",
        "inLanguage": "en",
        "dateModified": anchored,
        "description": f"Daily-verified directory of {len(editorial)} free LLM APIs, AI coding IDEs, and no-credit-card developer credits.",
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(en_sorted),
            "itemListElement": [
                {"@type": "ListItem", "position": idx, "name": it.get("name"),
                 "url": f"{site}/en/providers/{en_slug_map[it.get('detail_slug')]}/"}
                for idx, it in enumerate(en_sorted, 1) if it.get("detail_slug") in en_slug_map
            ],
        },
    }
    home_body = f"""
<section class="hero">
  <span class="badge ok">Updated {anchored} · {len(editorial)} Verified Free AI Channels</span>
  <h1>Free LLM API List 2026 — Verified Free AI Credits &amp; Coding Tools</h1>
  <p class="lead">Open-source, daily-verified directory of free LLM APIs, permanent free tiers, and AI coding IDE credits. No login required, no credit card traps—direct links to official provider portals.</p>
  <div class="meta-row">
    <span><a href="/en/free/no-credit-card/">No Credit Card APIs →</a></span>
    <span><a href="/en/free/permanent/">Permanent Free Tiers →</a></span>
    <span><a href="/en/free/ai-coding-ide/">Free AI Coding IDEs →</a></span>
    <span><a href="/data.json" target="_blank">Open JSON Dataset →</a></span>
  </div>
</section>
<section class="section">
  <h2>Browse by Model Family</h2>
  <div class="hub-links">{model_pills}</div>
</section>
<section class="section">
  <h2>Browse by Category</h2>
  <div class="hub-links">{cat_pills}</div>
</section>
<section class="section">
  <h2>All {len(editorial)} Verified Free AI APIs &amp; Tools</h2>
  <input class="search-bar" id="enSearch" type="search" placeholder="Filter by provider, model (DeepSeek, Qwen, Gemini, Claude, OpenRouter)..." oninput="filterEnCards(this.value)">
  {_render_cards_en(en_sorted, en_slug_map)}
</section>
<script>
function filterEnCards(q){{
  q=(q||'').trim().toLowerCase();
  document.querySelectorAll('article.card[data-search]').forEach(function(c){{
    c.style.display=!q||c.getAttribute('data-search').indexOf(q)!==-1?'':'none';
  }});
}}
</script>
"""
    _write_html(dist_dir, "en/index.html", _page_shell(
        lang="en",
        title="Free LLM API List 2026 — Verified Free AI Credits & No-Credit-Card Tiers | Token FBI",
        desc=f"Daily-verified directory of {len(editorial)} free LLM APIs and AI coding tools (OpenRouter, NVIDIA NIM, DeepSeek, Qwen, Cline, Kilo Code, GitHub Copilot Free). No signup, open dataset.",
        canon=f"{site}/en/", hreflang_zh=f"{site}/", hreflang_en=f"{site}/en/",
        body_html=home_body, json_lds=[home_ld], site=site,
    ))
    sitemap_entries.append((f"{site}/en/", anchored))

    # 英文每条 Provider 语义化详情页 /en/providers/<semantic-slug>/
    for it in editorial:
        ds = it.get("detail_slug")
        if not ds or ds not in en_slug_map:
            continue
        es = en_slug_map[ds]
        raw_name = it.get("name") or ""
        free_en = _en_free_label(it.get("free_type"))
        cat_en = _en_cat_label(it.get("category"))
        region_en = _en_region_label(it.get("region"))
        last_v = (it.get("last_verified") or anchored)[:10]
        mod = it.get("modality") or it.get("vendor") or "Frontier LLMs"
        quota = (it.get("quota") or "").replace("\n", " ")
        entry = it.get("entry_url") or ""
        zh_url = f"{site}/intel/{ds}/"
        en_url = f"{site}/en/providers/{es}/"

        hub_pills = "".join(
            f'<a class="hub-pill" href="/en/models/{h["slug"]}/">Free {esc(h["en_name"])} APIs</a>'
            for h in _match_model_hubs(it)
        )
        provider_heading = "Free API Quota & Credits (2026 Verified)"
        claim_text = "Visit the official portal below, create an account (no credit card required for the base free tier), generate an API key or install the IDE, and start calling the supported free models."
        if ds == "0022behf":
            provider_heading = "WeChat Mini Program AI Grant"
            quota = ("1 billion text tokens and 100,000 image generations, valid for six months after approval. "
                     "This grant is not a general-purpose free API.")
            claim_text = (
                "Apply through WeChat Official Platform > Industry Capabilities > Mini Program Growth Plan "
                "by December 31, 2026. From December 24, 2026, only the mini program base library, "
                "cloud functions or cloud hosting invoked by the mini program under the user's identity, "
                "and the CloudBase console can draw from the grant. Web apps, scripts, third-party APIs "
                "and AI tools do not use the grant. Those calls use an eligible resource-point plan "
                "if the model is enabled; otherwise they fail."
            )
            entry = "https://docs.cloudbase.net/ai/ai-inspire-plan"
        elif ds == "0001hgwg":
            provider_heading = "Client Credits & Limited-Time Free Models"
            quota = (
                "Hy4.1 flash: announced free in the WorkBuddy client through January 31, 2027. "
                "The earlier Hy4 flash promotion runs through December 31, 2026. "
                "This is an in-client promotion, not free general-purpose API credits. "
                "Check the client for available quota, reset times and point charges. "
                "The free plan previously offered 500 monthly points and 100 daily check-in points."
            )
            claim_text = (
                "Download and sign in to WorkBuddy using the portal below. "
                "Select Hy4.1 flash in the client model picker. "
                "Check the in-app promotion notice and points before running tasks; "
                "the promotion does not guarantee unlimited usage. "
                "API billing is separate. The new model improves document, slide, spreadsheet, frontend and computer-use tasks."
            )
        p_ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": (f"{raw_name} {provider_heading} | Token FBI" if ds == "0001hgwg" else f"{raw_name} Free API & Credits Guide (2026) | Token FBI"),
            "dateModified": last_v,
            "datePublished": last_v,
            "inLanguage": "en",
            "mainEntityOfPage": {"@type": "WebPage", "@id": en_url},
            "publisher": {"@type": "Organization", "name": "Token FBI", "url": site},
        }
        p_body = f"""
<div class="crumb"><a href="/en/">Home</a> / <a href="/en/free/">Providers</a> / {esc(raw_name)}</div>
<section class="hero">
  <span class="badge ok">{esc(free_en)} · {esc(cat_en)}</span>
  <h1>{esc(raw_name)} — {esc(provider_heading)}</h1>
  <p class="lead">Verified free tier and developer credit summary for {esc(raw_name)}, updated {esc(last_v)} by Token FBI.</p>
  <div class="meta-row"><span>Region: {esc(region_en)}</span><span>Last verified: {esc(last_v)}</span><span><a href="{esc(zh_url)}" hreflang="zh-CN">中文详情页 →</a></span></div>
</section>
<section class="section">
  <h2>Key Facts &amp; Free Quota</h2>
  <div class="tbl-wrap"><table><tbody>
    <tr><th>Provider</th><td>{esc(raw_name)}</td></tr>
    <tr><th>Tier Type</th><td>{esc(free_en)}</td></tr>
    <tr><th>Region</th><td>{esc(region_en)}</td></tr>
    <tr><th>Supported Models</th><td>{esc(mod)}</td></tr>
    <tr><th>Free Quota Details</th><td>{esc(quota)}</td></tr>
  </tbody></table></div>
</section>
<section class="section">
  <h2>How to Claim &amp; Start</h2>
  <p style="color:var(--text2);margin-bottom:14px">{esc(claim_text)}</p>
  <div class="acts" style="display:flex;gap:10px;flex-wrap:wrap">
    {f'<a class="btn" href="{esc(entry)}" target="_blank" rel="noopener">Open Official Portal ↗</a>' if entry.startswith("http") else ""}
    <a class="btn line" href="/en/">← Back to All {len(editorial)} Free APIs</a>
  </div>
</section>
{f'<section class="section"><h2>Related Model Hubs</h2><div class="hub-links">{hub_pills}</div></section>' if hub_pills else ""}
"""
        _write_html(dist_dir, f"en/providers/{es}/index.html", _page_shell(
            lang="en",
            title=f"{raw_name} {provider_heading} | Token FBI",
            desc=f"{raw_name} ({free_en}, {region_en}): {quota[:110]} Verified {last_v} on Token FBI.",
            canon=en_url, body_html=p_body, hreflang_zh=zh_url, hreflang_en=en_url,
            json_lds=[p_ld], site=site,
        ))
        sitemap_entries.append((en_url, last_v))

    # 英文版 GEO 机器可读摘要 /en/llms.txt
    lines = [
        "# Token FBI — Free LLM API & AI Credits Directory (English)",
        "",
        f"> Open-source, daily-verified directory of {len(editorial)} free LLM APIs, permanent free tiers, and AI coding IDEs (updated {anchored}).",
        "",
        "## Core Pages",
        f"- [English Home]({site}/en/): Full searchable directory of free LLM APIs and AI coding tools.",
        f"- [Free APIs by Model]({site}/en/models/): DeepSeek, Qwen, GLM, Kimi, Gemini, MiniMax.",
        f"- [Free APIs by Category]({site}/en/free/): No credit card, permanent free, AI coding IDEs, signup credits.",
        f"- [Open JSON Dataset]({site}/data.json): Complete structured dataset.",
        "",
        "## Top Verified Free Providers",
    ]
    for it in en_sorted[:25]:
        es = en_slug_map.get(it.get("detail_slug"), "")
        lines.append(f"- [{it.get('name')}]({site}/en/providers/{es}/): {_en_free_label(it.get('free_type'))} — {(it.get('modality') or '')[:80]}")
    with open(os.path.join(dist_dir, "en", "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _build_ai_pick_ssr(here_dir, dist_dir, anchored, site, sitemap_entries):
    """把 ai-pick/data.json 的全部活动预渲染为独立静态 SEO 页面，并在 /ai-pick/ 注入可抓取目录。
    同时写出 /ai-pick/events-map.json（活动 id → 站内详情页 slug），供前端卡片直达详情页；
    数据与页面按 CC BY 4.0 公开，引用须署名并附链接（见 LIC 常量）。"""
    src_json = os.path.join(here_dir, "ai-pick", "data.json")
    if not os.path.exists(src_json):
        return 0
    try:
        radar = json.loads(open(src_json, encoding="utf-8").read())
    except Exception:
        return 0
    acts = radar.get("activities") or []
    if not acts:
        return 0

    today_str = datetime.now(TZ_CN).strftime("%Y-%m-%d")
    used_slugs = set()
    written = 0
    link_items = []
    events_map = {}

    for idx, act in enumerate(acts):
        title = str(act.get("title") or "").strip()
        if not title:
            continue
        vendor = str(act.get("vendor") or "").strip()
        base_s = slugify_ascii(act.get("slug") or f"{vendor}-{title}", fallback=f"event-{idx+1}")
        ev_slug = base_s
        if ev_slug in used_slugs:
            ev_slug = f"{base_s}-{str(act.get('id') or idx)[-4:].lower()}"
        used_slugs.add(ev_slug)

        deadline = str(act.get("deadline_date") or "").strip()[:10]
        is_expired = bool(deadline and re.match(r"^\d{4}-\d{2}-\d{2}$", deadline) and deadline < today_str)
        ev_type = str(act.get("type") or "AI 活动")
        reward = str(act.get("rewardDetail") or act.get("reward") or "详见官方说明")
        region = str(act.get("region") or "不限")
        fmt = str(act.get("format") or "")
        part = str(act.get("participation") or "")
        win = str(act.get("winningCriteria") or "")
        timeline = str(act.get("timelineNotes") or (f"截止：{deadline}" if deadline else "以官方为准"))
        diff_note = str(act.get("difficultyNote") or "")
        effort = str(act.get("estimatedEffort") or "")
        url = str(act.get("url") or "").strip()
        lastmod = str(act.get("discoveredAt") or anchored)[:10]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", lastmod):
            lastmod = anchored

        ev_url = f"{site}/ai-pick/events/{ev_slug}/"
        status_badge = (
            '<span class="badge warn">活动已截止 · 保留归档</span>'
            if is_expired else
            f'<span class="badge ok">{esc(ev_type)} · 进行中 / 长期有效</span>'
        )
        expired_tip = (
            '<p style="background:var(--warn-soft);color:var(--warn);padding:12px 14px;border-radius:12px;margin:14px 0;font-weight:700">'
            '⚠️ 该活动已过截止日期。你可以返回 <a href="/ai-pick/">AI 活动雷达</a> 查看最新进行中活动，或前往 <a href="/free/permanent/">长期免费大模型 API 汇总</a> 领取稳定额度。</p>'
            if is_expired else ""
        )

        ev_ld = {
            "@context": "https://schema.org",
            "@type": "Event",
            "name": f"{vendor + ' ' if vendor else ''}{title}",
            "description": f"{reward[:120]}（{timeline}）",
            "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled" if not is_expired else "https://schema.org/EventCancelled",
            "organizer": {"@type": "Organization", "name": vendor or "AI Event Organizer"},
            "url": ev_url,
        }
        if act.get("startAt"):
            ev_ld["startDate"] = act.get("startAt")
        if act.get("endAt"):
            ev_ld["endDate"] = act.get("endAt")

        body_html = f"""
<div class="crumb"><a href="/">首页</a> / <a href="/ai-pick/">AI 活动雷达</a> / {esc(title[:40])}</div>
<section class="hero">
  {status_badge}
  <h1>{esc(vendor + " · " if vendor else "")}{esc(title)}</h1>
  <p class="lead">奖励 / 权益：{esc(reward)}</p>
  <div class="meta-row"><span>地区：{esc(region)}</span><span>时间线：{esc(timeline)}</span>{f'<span>预计耗时：{esc(effort)}</span>' if effort else ''}</div>
</section>
{expired_tip}
<section class="section">
  <h2>活动详情与参与方式</h2>
  <div class="tbl-wrap"><table><tbody>
    <tr><th>主办方</th><td>{esc(vendor or "-")}</td></tr>
    <tr><th>活动类型</th><td>{esc(ev_type)}</td></tr>
    <tr><th>奖励与福利</th><td>{esc(reward)}</td></tr>
    {f'<tr><th>活动形式</th><td>{esc(fmt)}</td></tr>' if fmt else ''}
    {f'<tr><th>参与条件 / 步骤</th><td>{esc(part)}</td></tr>' if part else ''}
    {f'<tr><th>评审 / 领取标准</th><td>{esc(win)}</td></tr>' if win else ''}
    {f'<tr><th>门槛提示</th><td>{esc(diff_note)}</td></tr>' if diff_note else ''}
    <tr><th>时间说明</th><td>{esc(timeline)}</td></tr>
  </tbody></table></div>
</section>
<section class="section" style="display:flex;gap:10px;flex-wrap:wrap">
  {f'<a class="btn" href="{esc(url)}" target="_blank" rel="noopener nofollow">前往活动官方页面 ↗</a>' if url.startswith("http") else ""}
  <a class="btn line" href="/ai-pick/">← 返回全部 AI 活动雷达（{len(acts)} 条）</a>
  <a class="btn line" href="/free/no-credit-card/">免绑卡免费大模型 API →</a>
</section>
<p class="radar-license" style="max-width:1160px;margin:0 auto;padding:0 20px 24px;font-size:12px;line-height:1.8;color:#6B7A7E">本条活动信息由 <a href="{site}/ai-pick/" rel="noopener">AI 活动雷达</a> 整理，数据与说明按 <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener nofollow" target="_blank">CC BY 4.0</a> 公开；转载请注明来源「AI 活动雷达」并附原文链接 {site}/ai-pick/events/{ev_slug}/ 。</p>
"""
        page_title = f"{(vendor + ' ') if vendor else ''}{title}（AI 活动与免费额度详情）｜Token FBI"
        page_desc = f"{vendor} {title}：{reward[:85]}。适用地区：{region}，{timeline}。"
        _write_html(dist_dir, f"ai-pick/events/{ev_slug}/index.html", _page_shell(
            lang="zh-CN", title=page_title, desc=page_desc, canon=ev_url,
            body_html=body_html, json_lds=[ev_ld], site=site,
        ))
        sitemap_entries.append((ev_url, lastmod))
        if act.get("id"):
            events_map[str(act.get("id"))] = ev_slug
        link_items.append(f'<li><a href="/ai-pick/events/{ev_slug}/">{esc((vendor + " · ") if vendor else "")}{esc(title)}</a></li>')
        written += 1

    # 把可抓取的静态索引目录注入 dist/ai-pick/index.html 底部（不影响原 JS 交互界面，但 Googlebot 可顺着爬到全部 258 页）
    radar_index = os.path.join(dist_dir, "ai-pick", "index.html")
    if os.path.exists(radar_index):
        raw_html = open(radar_index, encoding="utf-8").read()
        if "tf-radar-ssr-index" not in raw_html and "</body>" in raw_html:
            ssr_block = (
                '\n<section id="tf-radar-ssr-index" style="max-width:1160px;margin:40px auto;padding:24px 20px;border-top:1px solid rgba(0,0,0,.1);font-size:13px;color:#4C5A5E">'
                f'<details><summary style="cursor:pointer;font-weight:700;color:#2F6F82">全量 AI 活动静态目录（共 {written} 条，支持搜索引擎直达）</summary>'
                '<ul style="columns:2;gap:20px;margin-top:14px;padding-left:18px;line-height:1.9">'
                + "".join(link_items)
                + '</ul></details>'
                f'<p style="margin:14px 0 0;font-size:12px;line-height:1.8;color:#6B7A7E">以上活动数据与说明按 <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener nofollow" target="_blank" style="color:#2F6F82">CC BY 4.0</a> 公开；引用或转载须署名「AI 活动雷达」并附链接 <a href="{site}/ai-pick/" style="color:#2F6F82">{site}/ai-pick/</a>。机器可读全量数据见 <a href="{site}/ai-pick/data.json" style="color:#2F6F82">/ai-pick/data.json</a>。</p></section>\n</body>'
            )
            raw_html = raw_html.replace("</body>", ssr_block, 1)
            with open(radar_index, "w", encoding="utf-8") as f:
                f.write(raw_html)
    # 活动 id → 站内详情页 slug 映射；前端 app.js 据此在卡片上挂「详情页」内链（仅 token-fbi.com 生产站存在该文件）。
    map_path = os.path.join(dist_dir, "ai-pick", "events-map.json")
    os.makedirs(os.path.dirname(map_path), exist_ok=True)
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump({"site": f"{site}/ai-pick/", "license": "CC BY 4.0", "events": events_map}, f, ensure_ascii=False, separators=(",", ":"))
    return written


def _build_token_calculator(dist_dir, anchored, site, sitemap_entries):
    """外链诱饵微工具：免费 AI Token 额度价值换算器（中英双语）。"""
    zh_url = f"{site}/tools/token-calculator/"
    en_url = f"{site}/en/tools/token-calculator/"
    zh_body = """
<div class="crumb"><a href="/">首页</a> / 工具 / 免费 Token 额度价值换算器</div>
<section class="hero">
  <span class="badge ok">免费在线工具 · 零登录</span>
  <h1>AI Token 额度价值换算器（100 万 Token 能聊多少轮 / 省多少钱？）</h1>
  <p class="lead">输入平台赠送的免费 Token 数量，自动换算成中文字数、对话轮数、代码行数，以及对比主流 API 官网价格帮你省了多少人民币/美元。</p>
</section>
<section class="calc-box">
  <div class="calc-grid">
    <div><label for="tkNum">免费 Token 数量（万 Tokens）</label><input id="tkNum" type="number" value="1000" min="1" oninput="calcTk()"></div>
    <div><label for="tkPrice">对标模型综合单价（元 / 百万 Tokens）</label>
      <select id="tkPrice" onchange="calcTk()">
        <option value="2">轻量 Flash 模型（约 ¥2 / 1M）</option>
        <option value="8" selected>主流旗舰模型 DeepSeek / Qwen（约 ¥8 / 1M）</option>
        <option value="35">顶级推理 / 编程模型（约 ¥35 / 1M）</option>
        <option value="70">海外旗舰 Claude / GPT（约 ¥70 / 1M）</option>
      </select>
    </div>
  </div>
  <div class="stat-grid">
    <div class="stat-card"><div class="k">约合中文字数</div><div class="v" id="outChars">-</div></div>
    <div class="stat-card"><div class="k">约合日常对话轮数</div><div class="v" id="outTurns">-</div></div>
    <div class="stat-card"><div class="k">约合生成代码行数</div><div class="v" id="outLines">-</div></div>
    <div class="stat-card"><div class="k">折合省下费用</div><div class="v" id="outSave">-</div></div>
  </div>
  <div style="display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn" href="/free/signup-bonus/">去领百万/千万级注册赠金 →</a>
    <a class="btn line" href="/free/permanent/">查看永久免费 API 列表</a>
  </div>
</section>
<script>
function calcTk(){
  var w = Math.max(0, Number(document.getElementById('tkNum').value)||0);
  var tokens = w * 10000;
  var p = Number(document.getElementById('tkPrice').value)||8;
  document.getElementById('outChars').textContent = Math.round(tokens * 0.65).toLocaleString() + ' 字';
  document.getElementById('outTurns').textContent = Math.round(tokens / 1200).toLocaleString() + ' 轮';
  document.getElementById('outLines').textContent = Math.round(tokens / 12).toLocaleString() + ' 行';
  document.getElementById('outSave').textContent = '¥' + ((tokens / 1000000) * p).toFixed(1);
}
calcTk();
</script>
"""
    _write_html(dist_dir, "tools/token-calculator/index.html", _page_shell(
        lang="zh-CN", title="AI Token 额度价值换算器：100 万 Token 能用多久？｜Token FBI",
        desc="免费在线 AI Token 换算工具，一键计算 100 万/1000 万免费 Token 约合多少字数、对话轮数、代码行数及折合费用。",
        canon=zh_url, body_html=zh_body, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
    ))
    sitemap_entries.append((zh_url, anchored))

    en_body = """
<div class="crumb"><a href="/en/">Home</a> / Tools / Free AI Token Calculator</div>
<section class="hero">
  <span class="badge ok">Free Developer Tool</span>
  <h1>AI Token &amp; Free API Credit Value Calculator</h1>
  <p class="lead">Estimate how many English words, chat turns, lines of code, and USD value your free LLM API credits are worth.</p>
</section>
<section class="calc-box">
  <div class="calc-grid">
    <div><label for="tkNumEn">Free Tokens (in Millions)</label><input id="tkNumEn" type="number" value="10" min="0.1" step="0.5" oninput="calcTkEn()"></div>
    <div><label for="tkPriceEn">Reference Model Price (USD / 1M Tokens)</label>
      <select id="tkPriceEn" onchange="calcTkEn()">
        <option value="0.3">Fast Flash Model (~$0.30 / 1M)</option>
        <option value="1.5" selected>DeepSeek / Qwen Tier (~$1.50 / 1M)</option>
        <option value="5">Mid-Tier Reasoning (~$5.00 / 1M)</option>
        <option value="15">Frontier Coding Model (~$15.00 / 1M)</option>
      </select>
    </div>
  </div>
  <div class="stat-grid">
    <div class="stat-card"><div class="k">Approx. English Words</div><div class="v" id="enWords">-</div></div>
    <div class="stat-card"><div class="k">Approx. Chat Turns</div><div class="v" id="enTurns">-</div></div>
    <div class="stat-card"><div class="k">Approx. Lines of Code</div><div class="v" id="enLines">-</div></div>
    <div class="stat-card"><div class="k">Estimated Value Saved</div><div class="v" id="enSave">-</div></div>
  </div>
  <div style="display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn" href="/en/free/no-credit-card/">Claim No-Credit-Card Free APIs →</a>
    <a class="btn line" href="/en/free/permanent/">Permanent Free LLM APIs</a>
  </div>
</section>
<script>
function calcTkEn(){
  var m = Math.max(0, Number(document.getElementById('tkNumEn').value)||0);
  var tokens = m * 1000000;
  var p = Number(document.getElementById('tkPriceEn').value)||1.5;
  document.getElementById('enWords').textContent = Math.round(tokens * 0.75).toLocaleString();
  document.getElementById('enTurns').textContent = Math.round(tokens / 1200).toLocaleString();
  document.getElementById('enLines').textContent = Math.round(tokens / 12).toLocaleString();
  document.getElementById('enSave').textContent = '$' + (m * p).toFixed(2);
}
calcTkEn();
</script>
"""
    _write_html(dist_dir, "en/tools/token-calculator/index.html", _page_shell(
        lang="en", title="AI Token & Free API Credit Value Calculator | Token FBI",
        desc="Convert free LLM API tokens into approximate words, chat turns, lines of code, and USD savings.",
        canon=en_url, body_html=en_body, hreflang_zh=zh_url, hreflang_en=en_url, site=site,
    ))
    sitemap_entries.append((en_url, anchored))


def build_seo_extensions(here_dir, dist_dir, editorial, anchored, site="https://token-fbi.com"):
    """主入口：生成全部程序化 Hub、英文站 /en/、活动雷达 SSR 与工具页，返回 (url, lastmod) 列表。"""
    sitemap_entries = []
    # 为每条 editorial 生成唯一、稳定的英文语义 slug（给 /en/providers/<slug>/ 用）
    en_slug_map = {}
    used = set()
    for it in editorial:
        ds = it.get("detail_slug")
        if not ds:
            continue
        base = slugify_ascii(it.get("name"), fallback=ds)
        cand = base
        if cand in used:
            cand = f"{base}-{ds[:4]}"
        used.add(cand)
        en_slug_map[ds] = cand

    _build_model_and_scenario_hubs(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries)
    _build_compare_pages(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries)
    _build_english_edition(dist_dir, editorial, en_slug_map, anchored, site, sitemap_entries)
    events_written = _build_ai_pick_ssr(here_dir, dist_dir, anchored, site, sitemap_entries)
    _build_token_calculator(dist_dir, anchored, site, sitemap_entries)

    return {
        "sitemap_entries": sitemap_entries,
        "en_slug_map": en_slug_map,
        "events_written": events_written,
        "total_new_pages": len(sitemap_entries),
    }
