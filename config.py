"""
SmartBrief AI Agent - Configuration
自动加载 .env 环境变量，支持任意 OpenAI 兼容接口。
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # LLM 配置（兼容 OpenAI / z-ai GLM / 任意 OpenAI 兼容接口）
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "glm-4-flash")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "1200"))

    # 抓取配置
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "15"))
    REQUEST_HEADERS: dict = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    MAX_CONTENT_CHARS: int = int(os.getenv("MAX_CONTENT_CHARS", "8000"))

    # 输出语言
    OUTPUT_LANG: str = os.getenv("OUTPUT_LANG", "中文")


config = Config()
