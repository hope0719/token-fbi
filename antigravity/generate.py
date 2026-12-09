"""Build the screenshot-led Antigravity help page without network dependencies."""
import html
import hashlib
import json
from pathlib import Path
import shutil


def esc(value):
    return html.escape(str(value), quote=True)


def screenshot(image):
    crop = image.get("crop")
    style = f'aspect-ratio:{image["width"]}/{image["height"]}'
    extra = ""
    if crop:
        style = f'aspect-ratio:{crop["w"]}/{crop["h"]}'
        extra = (f' style="width:{image["width"] / crop["w"] * 100:.6f}%;'
                 f'left:{-crop["x"] / crop["w"] * 100:.6f}%;'
                 f'top:{-crop["y"] / crop["h"] * 100:.6f}%;max-width:none"')
    marks = "".join(
        f'<span class="annotation" role="img" aria-label="{esc(m["label"])}" '
        f'style="left:{m["x"]}%;top:{m["y"]}%;width:{m["w"]}%;height:{m["h"]}%"></span>'
        for m in image.get("marks", [])
    )
    attrs = f'data-image="images/{esc(image["file"])}" data-alt="{esc(image["alt"])}"'
    if crop:
        attrs += f' data-crop="{esc(json.dumps(crop))}" data-width="{image["width"]}" data-height="{image["height"]}"'
    src = (f'<a href="{esc(image["source"])}" target="_blank" rel="noopener noreferrer">{esc(image["source_label"])}</a>'
           if image.get("source") else esc(image["source_label"]))
    return (
        f'<figure><button class="screenshot" type="button" {attrs} aria-label="放大截图：{esc(image["alt"])}" style="{style}">'
        f'<img src="images/{esc(image["file"])}" alt="{esc(image["alt"])}" '
        f'width="{image["width"]}" height="{image["height"]}" loading="lazy" decoding="async"{extra}>{marks}'
        '</button><figcaption>' + esc(image["caption"]) +
        f'<span class="image-source">{src} <span aria-hidden="true">·</span> 点击图片可放大</span></figcaption></figure>'
    )


def build(here, dist):
    here, dist = Path(here), Path(dist)
    source = here / "antigravity"
    data = json.loads((source / "content.json").read_text(encoding="utf-8"))
    issues, updated = data["issues"], data["updated"]
    ids = [i["id"] for i in issues]
    if len(ids) != len(set(ids)):
        raise ValueError("Antigravity issue anchors must be unique")
    output = dist / "antigravity"
    shutil.rmtree(output, ignore_errors=True)
    (output / "images").mkdir(parents=True)
    articles, toc, faq, catalog = [], [], [], []
    for i in issues:
        for picture in i["images"]:
            original = source / "images" / picture["file"]
            if not original.is_file():
                raise FileNotFoundError(original)
            shutil.copyfile(original, output / "images" / picture["file"])
        section = i['section']
        search_text = ' '.join([i['title'], i['summary'], i['keywords'], section])
        toc.append(f'<a href="#{esc(i["id"])}" data-toc="{esc(i["id"])}" data-section="{esc(section)}">{esc(i["short"])}</a>')
        catalog.append(f'<a class="catalog-item" href="#{esc(i["id"])}" data-section="{esc(section)}" data-search="{esc(search_text)}"><span class="catalog-kind">{esc(section)}</span><h3>{esc(i["title"])}</h3><p>{esc(i["summary"])}</p><span class="read-label">阅读全文 <span aria-hidden="true">↗</span></span></a>')
        steps = "".join(f'<li><h4>{esc(s["title"])}</h4><p>{esc(s["text"])}</p></li>' for s in i["steps"])
        prompt = (f'<div class="prompt"><div class="prompt-head"><strong>{esc(i.get("prompt_label", "交给 WorkBuddy / Codex 的排查话术"))}</strong>'
                  '<button type="button" class="copy-prompt">复制话术</button></div>'
                  f'<pre tabindex="0">{esc(i["prompt"])}</pre></div>') if i.get("prompt") else ""
        links = "".join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">{esc(s["label"])}</a>' for s in i["sources"])
        articles.append(
            f'<article class="issue" id="{esc(i["id"])}" data-category="{esc(i["category"])}" data-search="{esc(i["title"] + " " + i["summary"] + " " + i["keywords"])}">'
            '<div class="issue-meta">' + f'<span>{esc(section)} / {esc(i["category"])}</span><span>{esc(i["confirmation"])}</span>'
            f'<button type="button" class="copy-link" data-anchor="{esc(i["id"])}">复制本文链接</button></div>'
            f'<h2>{esc(i["title"])}</h2><p class="issue-summary">{esc(i["summary"])}</p>'
            + "".join(screenshot(p) for p in i["images"])
            + f'<div class="solution"><h3>{"解决方法" if section == "问题排查" else "操作步骤"}</h3><ol class="steps">{steps}</ol>{prompt}'
            + f'<aside class="scope"><strong>适用范围</strong><p>{esc(i["note"])}</p></aside>'
            + f'<p class="success"><strong>{"怎么确认解决了" if section == "问题排查" else "完成后检查"}</strong>{esc(i["result"])}</p></div>'
            + f'<div class="references"><span>参考资料</span>{links}</div></article>'
        )
        if section == "问题排查":
            faq.append({"@type": "Question", "name": i["title"], "acceptedAnswer": {"@type": "Answer", "text": i["summary"] + " " + " ".join(s["text"] for s in i["steps"])}})
    template = (source / "template.html").read_text(encoding="utf-8")
    for key, value in {
        "ASSET_VERSION": hashlib.sha256((source / "app.js").read_bytes() + (source / "style.css").read_bytes()).hexdigest()[:12],
        "ARTICLES": "\n".join(articles), "TOC": "\n".join(toc), "CATALOG": "\n".join(catalog), "COUNT": str(len(issues)),
        "UPDATED": updated, "UPDATED_LABEL": updated.replace("-", "."),
        "SCHEMA": json.dumps({"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": "反重力 Antigravity 使用指南", "url": "https://token-fbi.com/antigravity/", "hasPart": [{"@type": "Article", "headline": i["title"], "url": "https://token-fbi.com/antigravity/#" + i["id"]} for i in issues]}, {"@type": "FAQPage", "mainEntity": faq}]}, ensure_ascii=False).replace("<", "\\u003c"),
    }.items():
        template = template.replace("{{" + key + "}}", value)
    (output / "index.html").write_text(template, encoding="utf-8")
    for name in ("style.css", "app.js"):
        shutil.copyfile(source / name, output / name)
    return [("https://token-fbi.com/antigravity/", updated)]
