#!/usr/bin/env python3
"""
Token FBI 原创测评与实操指南生成器（纯 Python 标准库，无第三方依赖）。
读取 guides/index.json 与 guides/posts/*.md，输出：
  - dist/guides/index.html（分类筛选 + 指南列表页）
  - dist/guides/<slug>/index.html（带目录、Article JSON-LD、相关推荐的阅读页）
"""
import html
import json
import os
import re
import seo_engine


def _esc(s):
    return html.escape(str(s or ""), quote=True)


def _safe_url(u):
    u = (u or "").strip()
    if u.startswith(("https://", "http://", "/", "#")):
        return u
    return "#"


def _inline_md(text):
    """处理行内代码、链接、粗体、斜体，避免互相干扰。"""
    placeholders = []

    def _stash(raw_html):
        idx = len(placeholders)
        placeholders.append(raw_html)
        return f"\x00PH{idx}\x00"

    # 1. 行内代码
    def _code_repl(m):
        return _stash(f"<code>{_esc(m.group(1))}</code>")

    text = re.sub(r"`([^`\n]+)`", _code_repl, text)

    # 2. Markdown 链接 [label](url)
    def _link_repl(m):
        label = _esc(m.group(1))
        url = _safe_url(m.group(2))
        ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
        return _stash(f'<a href="{_esc(url)}"{ext}>{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link_repl, text)

    # 3. 裸露 URL 自动转链接
    def _bare_url_repl(m):
        url = m.group(0)
        trail = ""
        while url and url[-1] in ".,;:!?）)】。，；":
            trail = url[-1] + trail
            url = url[:-1]
        return _stash(f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{_esc(url)}</a>') + trail

    text = re.sub(r"https?://[^\s<>\"'\x00]+", _bare_url_repl, text)

    # 4. 转义剩余文本
    text = _esc(text)

    # 5. 粗体与斜体
    text = re.sub(r"\*\*([^\*\n]+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^\*\n]+?)\*(?!\*)", r"<em>\1</em>", text)

    # 6. 还原占位符
    for i, val in enumerate(placeholders):
        text = text.replace(f"\x00PH{i}\x00", val)
    return text


def render_markdown(md_text):
    """将 Markdown 渲染为语义 HTML，并返回 (html_str, toc_list)。"""
    lines = md_text.replace("\r\n", "\n").splitlines()
    # 如果正文中包含顶层 `# `，整体降一级（h1->h2, h2->h3, h3->h4），保证全页仅一个 h1
    has_h1 = any(re.match(r"^#\s+", ln) for ln in lines)
    shift = 1 if has_h1 else 0

    out = []
    toc = []
    i = 0
    n = len(lines)
    sec_idx = 0

    def _is_table_sep(line):
        return bool(re.match(r"^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$", line))

    def _split_row(line):
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return [c.strip() for c in s.split("|")]

    while i < n:
        ln = lines[i]
        stripped = ln.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        m_code = re.match(r"^```([a-zA-Z0-9_-]*)\s*$", stripped)
        if m_code:
            lang = m_code.group(1)
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            lang_cls = f' class="lang-{_esc(lang)}"' if lang else ""
            out.append(f"<pre><code{lang_cls}>{_esc(chr(10).join(code_lines))}</code></pre>")
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Heading
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            raw_lvl = len(m_h.group(1))
            lvl = min(4, max(2, raw_lvl + shift))
            title_raw = m_h.group(2).strip()
            plain_title = re.sub(r"\*\*|\*|`", "", title_raw).strip()
            sec_idx += 1
            hid = f"sec-{sec_idx}"
            if lvl in (2, 3) and len(toc) < 24:
                toc.append((lvl, hid, plain_title))
            out.append(f'<h{lvl} id="{hid}">{_inline_md(title_raw)}</h{lvl}>')
            i += 1
            continue

        # Table
        if "|" in ln and i + 1 < n and _is_table_sep(lines[i + 1]):
            headers = _split_row(ln)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(_split_row(lines[i]))
                i += 1
            th_html = "".join(f"<th>{_inline_md(h)}</th>" for h in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{_inline_md(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f'<div class="tbl-wrap"><table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>')
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner_paras = [f"<p>{_inline_md(p)}</p>" for p in bq_lines if p.strip()]
            out.append(f'<blockquote>{"".join(inner_paras)}</blockquote>')
            continue

        # Unordered list
        if re.match(r"^[-*•]\s+", stripped):
            items_html = []
            while i < n and re.match(r"^\s*[-*•]\s+", lines[i]):
                item_txt = re.sub(r"^\s*[-*•]\s+", "", lines[i]).strip()
                items_html.append(f"<li>{_inline_md(item_txt)}</li>")
                i += 1
            out.append(f'<ul>{"".join(items_html)}</ul>')
            continue

        # Ordered list
        if re.match(r"^\d+[.、]\s+", stripped):
            items_html = []
            while i < n and re.match(r"^\s*\d+[.、]\s+", lines[i]):
                item_txt = re.sub(r"^\s*\d+[.、]\s+", "", lines[i]).strip()
                items_html.append(f"<li>{_inline_md(item_txt)}</li>")
                i += 1
            out.append(f'<ol>{"".join(items_html)}</ol>')
            continue

        # Paragraph (collect consecutive plain lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("```", "#", ">", "---", "***"))
                or re.match(r"^[-*•]\s+", nxt)
                or re.match(r"^\d+[.、]\s+", nxt)
                or ("|" in lines[i] and i + 1 < n and _is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f'<p>{_inline_md(" ".join(para_lines))}</p>')

    return "\n".join(out), toc


GUIDE_CSS = """
<style>
.g-hero{margin-bottom:22px}
.g-crumb{font-size:13px;color:var(--muted);margin-bottom:10px}
.g-crumb a{color:var(--accent-deep);text-decoration:none}
.g-crumb a:hover{text-decoration:underline}
.g-meta{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px;color:var(--muted);margin-top:10px}
.g-cat{display:inline-block;padding:2px 10px;border-radius:99px;background:var(--accent-soft);color:var(--accent-deep);font-weight:700;font-size:12px}
.g-filters{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 22px}
.g-fbtn{border:1px solid var(--border);background:var(--card);color:var(--text);padding:6px 14px;border-radius:99px;font-size:13px;font-weight:600;cursor:pointer}
.g-fbtn.active{background:var(--accent-deep);color:#fff;border-color:var(--accent-deep)}
.g-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:16px}
.g-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;gap:10px;text-decoration:none;color:inherit;transition:transform .12s,box-shadow .12s,border-color .12s}
.g-card:hover{transform:translateY(-2px);border-color:var(--accent-deep);box-shadow:0 8px 22px rgba(31,42,46,.07)}
.g-card h2{font-size:17px;line-height:1.4;margin:0;color:var(--text)}
.g-card p{font-size:13.5px;color:var(--muted);line-height:1.65;margin:0;flex:1}
.g-card-foot{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:var(--muted);padding-top:8px;border-top:1px dashed var(--border)}
.g-article-wrap{display:grid;grid-template-columns:minmax(0,1fr);gap:24px;max-width:860px}
.g-toc{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 18px;margin-bottom:20px}
.g-toc-title{font-size:13px;font-weight:800;color:var(--accent-deep);margin-bottom:8px}
.g-toc ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px 14px}
.g-toc li.lvl3{padding-left:12px;font-size:12.5px}
.g-toc a{color:var(--text);text-decoration:none;font-size:13px}
.g-toc a:hover{color:var(--accent-deep);text-decoration:underline}
.prose{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:28px 30px;line-height:1.85;font-size:15.5px;color:var(--text)}
.prose h2{font-size:21px;margin:28px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--border);color:var(--text);line-height:1.35}
.prose h2:first-child{margin-top:0}
.prose h3{font-size:17.5px;margin:22px 0 10px;color:var(--accent-deep);line-height:1.4}
.prose h4{font-size:15.5px;margin:16px 0 8px;color:var(--text)}
.prose p{margin:0 0 14px}
.prose ul,.prose ol{margin:0 0 16px;padding-left:22px}
.prose li{margin:6px 0}
.prose blockquote{margin:16px 0;padding:12px 16px;background:var(--accent-soft);border-left:4px solid var(--accent-deep);border-radius:0 10px 10px 0;color:#1F3A44}
.prose blockquote p:last-child{margin-bottom:0}
.prose code{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:13.5px;background:#EFECE3;padding:2px 6px;border-radius:5px;color:#1C4350}
.prose pre{background:#1E272B;color:#EEF4F6;padding:14px 16px;border-radius:10px;overflow-x:auto;margin:16px 0;line-height:1.6}
.prose pre code{background:transparent;color:inherit;padding:0;font-size:13px}
.prose hr{border:none;border-top:1px solid var(--border);margin:24px 0}
.prose a{color:var(--accent-deep);text-decoration:underline;text-underline-offset:3px}
.tbl-wrap{overflow-x:auto;margin:16px 0}
.prose table{width:100%;border-collapse:collapse;font-size:14px}
.prose th,.prose td{border:1px solid var(--border);padding:9px 12px;text-align:left;vertical-align:top}
.prose th{background:#EFECE3;font-weight:700}
.g-related{margin-top:26px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px 20px}
.g-related h3{font-size:15px;margin:0 0 12px;color:var(--accent-deep)}
.g-rel-links{display:flex;flex-wrap:wrap;gap:10px}
.g-rel-links a{display:inline-flex;align-items:center;padding:7px 14px;border-radius:99px;background:var(--accent-soft);color:var(--accent-deep);text-decoration:none;font-size:13.5px;font-weight:700}
.g-rel-links a:hover{background:var(--accent-deep);color:#fff}
.g-more{margin-top:24px}
.g-more h3{font-size:16px;margin:0 0 12px}
@media(max-width:640px){.prose{padding:18px 16px;font-size:15px}}
</style>
"""


def _load_index(here_dir):
    idx_path = os.path.join(here_dir, "guides", "index.json")
    if not os.path.exists(idx_path):
        return []
    with open(idx_path, encoding="utf-8") as f:
        return json.load(f)


def get_home_guides_html(here_dir):
    """首页嵌入的「原创测评与实操指南」精选卡片区。"""
    articles = _load_index(here_dir)
    if not articles:
        return ""
    cards = []
    for a in articles[:6]:
        cards.append(
            f'<a class="guide-home-card" href="/guides/{_esc(a["slug"])}/">'
            f'<div class="guide-home-top"><span class="guide-home-cat">{_esc(a["category"])}</span>'
            f'<span class="guide-home-meta">{_esc(a["read_minutes"])} 分钟阅读</span></div>'
            f'<div class="guide-home-title">{_esc(a["title"])}</div>'
            f'<div class="guide-home-desc">{_esc(a["desc"])}</div>'
            f'</a>'
        )
    return (
        '<section class="guide-home-sec" aria-label="原创测评与实操指南">'
        '<div class="guide-home-head">'
        '<div><h2>原创测评与实操指南</h2>'
        '<p>从 API 零基础入门、主流 AI 编程工具横向对比到免费算力配置实操，全部基于一线实测整理。</p></div>'
        f'<a class="guide-home-all" href="/guides/">查看全部 {len(articles)} 篇指南 →</a>'
        '</div>'
        f'<div class="guide-home-grid">{"".join(cards)}</div>'
        '</section>'
    )


def get_guides_llms_lines(here_dir, site="https://token-fbi.com"):
    articles = _load_index(here_dir)
    if not articles:
        return ""
    lines = [
        f"\n## 原创测评与实操指南\n",
        f"- [全部原创测评与实操指南]({site}/guides/): 共 {len(articles)} 篇一手实操教程、工具横向对比与免费额度攻略。",
    ]
    for a in articles:
        lines.append(f'- [{a["title"]}]({site}/guides/{a["slug"]}/): {a["desc"]}')
    return "\n".join(lines) + "\n"


def build_guides(here_dir, dist_dir, anchored, site="https://token-fbi.com"):
    """构建 /guides/ 列表页和所有 /guides/<slug>/ 文章详情页，返回 sitemap (url, lastmod) 列表。"""
    articles = _load_index(here_dir)
    if not articles:
        return []

    sitemap_entries = []
    cats = []
    for a in articles:
        if a["category"] not in cats:
            cats.append(a["category"])

    # 1. 构建 /guides/ 列表页
    filter_btns = ['<button class="g-fbtn active" data-cat="all">全部 (' + str(len(articles)) + ')</button>']
    for c in cats:
        cnt = sum(1 for a in articles if a["category"] == c)
        filter_btns.append(f'<button class="g-fbtn" data-cat="{_esc(c)}">{_esc(c)} ({cnt})</button>')

    cards_html = []
    for a in articles:
        tags_str = " · ".join(a.get("tags", [])[:3])
        cards_html.append(
            f'<a class="g-card" data-cat="{_esc(a["category"])}" href="/guides/{_esc(a["slug"])}/">'
            f'<div><span class="g-cat">{_esc(a["category"])}</span></div>'
            f'<h2>{_esc(a["title"])}</h2>'
            f'<p>{_esc(a["desc"])}</p>'
            f'<div class="g-card-foot"><span>{_esc(tags_str)}</span><span>约 {a["read_minutes"]} 分钟 · {_esc(a["updated"])}</span></div>'
            f'</a>'
        )

    list_canon = f"{site}/guides/"
    list_ld = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "原创测评与实操指南 · Token FBI",
            "description": "面向 AI 开发者与普通用户的原创实测攻略：涵盖大模型 API 入门、主流 AI 编程工具横向对比、免费算力领取与配置教程。",
            "url": list_canon,
            "inLanguage": "zh-CN",
            "mainEntity": {
                "@type": "ItemList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx + 1,
                        "name": a["title"],
                        "url": f"{site}/guides/{a['slug']}/",
                    }
                    for idx, a in enumerate(articles)
                ],
            },
        }
    ]
    list_body = (
        GUIDE_CSS
        + '<section class="g-hero">'
        + '<div class="g-crumb"><a href="/">首页</a> / 测评与指南</div>'
        + '<h1>原创测评与实操指南</h1>'
        + '<p class="lead">不止收录免费额度入口，更把每个渠道的接入步骤、工具横向对比、避坑经验和省钱实测写成可直接照做的操作手册。</p>'
        + f'<div class="g-filters">{"".join(filter_btns)}</div>'
        + f'<div class="g-grid" id="g-grid">{"".join(cards_html)}</div>'
        + '</section>'
        + """<script>
(function(){
  var btns = document.querySelectorAll('.g-fbtn');
  var cards = document.querySelectorAll('#g-grid .g-card');
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      btns.forEach(function(x){ x.classList.remove('active'); });
      b.classList.add('active');
      var cat = b.getAttribute('data-cat');
      cards.forEach(function(c){
        c.style.display = (cat === 'all' || c.getAttribute('data-cat') === cat) ? '' : 'none';
      });
    });
  });
})();
</script>"""
    )
    seo_engine._write_html(
        dist_dir,
        "guides/index.html",
        seo_engine._page_shell(
            lang="zh-CN",
            title="原创测评与实操指南｜免费大模型 API 教程与 AI 工具对比 · Token FBI",
            desc="Token FBI 原创 AI 实操指南与横向测评专栏：涵盖大模型 API 零基础入门、Vibe Coding 工具对比、NVIDIA NIM 免费算力、Qoder 省钱攻略与 Codex 教程。",
            canon=list_canon,
            body_html=list_body,
            json_lds=list_ld,
            site=site,
        ),
    )
    sitemap_entries.append((list_canon, anchored))

    # 2. 构建每篇指南详情页
    for idx, a in enumerate(articles):
        md_path = os.path.join(here_dir, "guides", a["file"])
        raw_md = open(md_path, encoding="utf-8").read()
        content_html, toc = render_markdown(raw_md)
        canon = f"{site}/guides/{a['slug']}/"

        toc_html = ""
        if len(toc) >= 3:
            toc_items = "".join(
                f'<li class="lvl{lvl}"><a href="#{hid}">{_esc(t)}</a></li>'
                for lvl, hid, t in toc
            )
            toc_html = f'<nav class="g-toc" aria-label="文章目录"><div class="g-toc-title">目录导航</div><ul>{toc_items}</ul></nav>'

        rel_links = "".join(
            f'<a href="{_esc(r["href"])}">{_esc(r["label"])} →</a>'
            for r in a.get("related", [])
        )
        rel_box = (
            f'<section class="g-related"><h3>相关免费额度与工具入口</h3><div class="g-rel-links">{rel_links}</div></section>'
            if rel_links
            else ""
        )

        other_cards = []
        for o in articles:
            if o["slug"] == a["slug"]:
                continue
            other_cards.append(
                f'<a class="g-card" href="/guides/{_esc(o["slug"])}/">'
                f'<div><span class="g-cat">{_esc(o["category"])}</span></div>'
                f'<h2>{_esc(o["title"])}</h2>'
                f'<p>{_esc(o["desc"])}</p>'
                f'</a>'
            )
            if len(other_cards) >= 3:
                break

        article_ld = [
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": a["title"],
                "description": a["desc"],
                "author": {"@type": "Organization", "name": "Token FBI（Token 情报局）", "url": site},
                "publisher": {"@type": "Organization", "name": "Token FBI", "url": site},
                "datePublished": a["date"],
                "dateModified": a["updated"],
                "mainEntityOfPage": canon,
                "inLanguage": "zh-CN",
                "keywords": ", ".join(a.get("tags", [])),
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{site}/"},
                    {"@type": "ListItem", "position": 2, "name": "测评与指南", "item": f"{site}/guides/"},
                    {"@type": "ListItem", "position": 3, "name": a["title"], "item": canon},
                ],
            },
        ]

        body = (
            GUIDE_CSS
            + '<div class="g-article-wrap">'
            + '<header class="g-hero">'
            + '<div class="g-crumb"><a href="/">首页</a> / <a href="/guides/">测评与指南</a> / ' + _esc(a["category"]) + '</div>'
            + f'<h1>{_esc(a["title"])}</h1>'
            + f'<p class="lead">{_esc(a["desc"])}</p>'
            + '<div class="g-meta">'
            + f'<span class="g-cat">{_esc(a["category"])}</span>'
            + f'<span>约 {a["chars"]} 字 · 预计阅读 {a["read_minutes"]} 分钟</span>'
            + f'<span>发布：{_esc(a["date"])} · 校订：{_esc(a["updated"])}</span>'
            + '</div>'
            + '</header>'
            + toc_html
            + f'<article class="prose">{content_html}</article>'
            + rel_box
            + '<section class="g-more"><h3>更多原创指南</h3>'
            + f'<div class="g-grid">{"".join(other_cards)}</div>'
            + '</section>'
            + '</div>'
        )

        seo_engine._write_html(
            dist_dir,
            f"guides/{a['slug']}/index.html",
            seo_engine._page_shell(
                lang="zh-CN",
                title=f'{a["title"]} · Token FBI',
                desc=a["desc"],
                canon=canon,
                body_html=body,
                json_lds=article_ld,
                site=site,
            ),
        )
        sitemap_entries.append((canon, a["updated"] or anchored))

    return sitemap_entries
