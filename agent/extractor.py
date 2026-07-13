"""
网页内容提取器
- 支持 X/Twitter 帖子、普通文章、博客、新闻
- 自动去除广告、导航、脚本等噪音
- 返回干净的标题 + 正文
"""

from __future__ import annotations

import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from config import config


class ExtractionError(Exception):
    """内容提取失败"""


def _is_noise(tag) -> bool:
    """判断标签是否属于噪音（导航/广告/脚本等）"""
    if tag.name in ("script", "style", "noscript", "iframe", "svg", "form"):
        return True
    cls = " ".join(tag.get("class", []) or []).lower()
    if any(k in cls for k in ("nav", "menu", "footer", "header", "sidebar",
                              "advert", "banner", "cookie", "popup", "comment")):
        return True
    return False


def _clean_text(text: str) -> str:
    """清理文本：合并空白、去除多余空行"""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def fetch_html(url: str) -> str:
    """下载网页HTML"""
    try:
        resp = requests.get(
            url,
            headers=config.REQUEST_HEADERS,
            timeout=config.REQUEST_TIMEOUT,
            allow_redirects=True,
        )
        resp.raise_for_status()
        # 优先用响应编码，回退到 apparent_encoding
        if resp.encoding is None or resp.encoding.lower() == "iso-8859-1":
            resp.encoding = resp.apparent_encoding
        return resp.text
    except requests.RequestException as e:
        raise ExtractionError(f"下载网页失败: {e}") from e


def extract_from_html(html: str, url: str) -> dict:
    """从HTML中提取标题和正文"""
    soup = BeautifulSoup(html, "lxml")

    # 标题
    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()

    # 正文：优先 article 标签，其次 main，最后 body
    body = soup.find("article") or soup.find("main") or soup.body
    if body is None:
        raise ExtractionError("无法解析页面正文")

    # 移除噪音标签
    for tag in body.find_all(_is_noise):
        tag.decompose()

    # 提取文本
    text = body.get_text(separator="\n", strip=True)
    text = _clean_text(text)

    if len(text) < 50:
        raise ExtractionError("提取到的正文过短，可能是JS渲染页面或登录墙")

    # 截断
    if len(text) > config.MAX_CONTENT_CHARS:
        text = text[: config.MAX_CONTENT_CHARS] + "\n...(内容已截断)"

    source = urlparse(url).netloc
    return {"title": title, "source": source, "content": text, "url": url}


def extract(url: str) -> dict:
    """对外接口：从URL提取内容"""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    html = fetch_html(url)
    return extract_from_html(html, url)


def extract_from_text(text: str) -> dict:
    """对外接口：直接处理用户粘贴的纯文本"""
    text = _clean_text(text)
    if len(text) < 20:
        raise ExtractionError("输入文本过短")
    return {
        "title": "(用户粘贴的文本)",
        "source": "user-input",
        "content": text[: config.MAX_CONTENT_CHARS],
        "url": "",
    }
