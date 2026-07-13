"""
SmartBrief AI Agent - 核心逻辑
1. 提取内容（URL 或 纯文本）
2. 调用 LLM 生成结构化简报（标签格式，鲁棒解析）
3. 返回 BriefResult
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from typing import Optional

from openai import OpenAI

from config import config
from .extractor import extract, extract_from_text, ExtractionError
from .prompts import SYSTEM_PROMPT, build_user_prompt


@dataclass
class BriefResult:
    """简报结果"""
    title: str
    source: str
    url: str
    summary: str
    key_points: list[str]
    takeaway: str
    tweet: str

    def to_dict(self) -> dict:
        return asdict(self)

    def to_markdown(self) -> str:
        """渲染成Markdown，便于展示和分享"""
        points_md = "\n".join(f"  - {p}" for p in self.key_points)
        md = f"""# 📰 SmartBrief 简报

**标题**：{self.title}
**来源**：{self.source}

## 📝 三句话摘要
{self.summary}

## 🔑 五个要点
{points_md}

## ✅ 行动建议
{self.takeaway}

## 🐦 可直接转发的推文
> {self.tweet}
"""
        return md


class SmartBriefAgent:
    """SmartBrief AI Agent 主类"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or config.LLM_API_KEY
        self.base_url = base_url or config.LLM_BASE_URL
        self.model = model or config.LLM_MODEL

        if not self.api_key:
            raise ValueError(
                "未配置 LLM_API_KEY，请在 .env 文件中设置。"
                "参考 .env.example。"
            )
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    # ---------- 对外接口 ----------

    def brief_url(self, url: str) -> BriefResult:
        """对URL生成简报"""
        data = extract(url)
        return self._generate(data)

    def brief_text(self, text: str) -> BriefResult:
        """对纯文本生成简报"""
        data = extract_from_text(text)
        return self._generate(data)

    # ---------- 内部逻辑 ----------

    def _generate(self, data: dict) -> BriefResult:
        prompt = build_user_prompt(
            title=data["title"],
            source=data["source"],
            content=data["content"],
            lang=config.OUTPUT_LANG,
        )

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=config.LLM_TEMPERATURE,
                max_tokens=config.LLM_MAX_TOKENS,
            )
            raw = resp.choices[0].message.content or ""
        except Exception as e:
            raise RuntimeError(f"LLM 调用失败: {e}") from e

        parsed = self._parse_tags(raw)

        return BriefResult(
            title=data["title"],
            source=data["source"],
            url=data.get("url", ""),
            summary=parsed.get("summary", "").strip(),
            key_points=[p.strip() for p in parsed.get("key_points", []) if p.strip()],
            takeaway=parsed.get("takeaway", "").strip(),
            tweet=parsed.get("tweet", "").strip(),
        )

    @staticmethod
    def _parse_tags(raw: str) -> dict:
        """从标签格式输出中解析各字段。

        格式：
            [[SUMMARY]]...[[/SUMMARY]]
            [[KEY_POINTS]]...[[/KEY_POINTS]]
            [[TAKEAWAY]]...[[/TAKEAWAY]]
            [[TWEET]]...[[/TWEET]]

        该格式比JSON更鲁棒：值中可包含任意引号、冒号，不会破坏解析。
        """
        def _extract(tag: str, text: str) -> str:
            pattern = rf"\[\[{tag}\]\](.*?)\[\[/{tag}\]\]"
            m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            return m.group(1).strip() if m else ""

        summary = _extract("SUMMARY", raw)
        takeaway = _extract("TAKEAWAY", raw)
        tweet = _extract("TWEET", raw)

        # KEY_POINTS: 按行分割，去除前缀符号
        kp_block = _extract("KEY_POINTS", raw)
        key_points = []
        if kp_block:
            for line in kp_block.splitlines():
                line = line.strip().lstrip("-•*0123456789.、）)） ").strip()
                if line:
                    key_points.append(line)

        return {
            "summary": summary,
            "key_points": key_points,
            "takeaway": takeaway,
            "tweet": tweet,
        }
