"""
SmartBrief CLI - 命令行工具
用法:
    python cli.py url https://example.com/article
    python cli.py text "一段长文本..."
"""

import argparse
import sys

from rich.console import Console
from rich.markdown import Markdown

from agent import SmartBriefAgent
from agent.extractor import ExtractionError

console = Console()


def main():
    parser = argparse.ArgumentParser(
        prog="smartbrief",
        description="SmartBrief AI Agent - 把任意内容变成高密度简报",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_url = sub.add_parser("url", help="从URL生成简报")
    p_url.add_argument("url", help="网页链接")

    p_text = sub.add_parser("text", help="从纯文本生成简报")
    p_text.add_argument("text", help="纯文本内容")

    args = parser.parse_args()

    try:
        agent = SmartBriefAgent()
    except ValueError as e:
        console.print(f"[red]初始化失败:[/red] {e}")
        sys.exit(1)

    try:
        if args.command == "url":
            console.print(f"[cyan]正在抓取并分析:[/cyan] {args.url}")
            result = agent.brief_url(args.url)
        else:
            console.print("[cyan]正在分析文本...[/cyan]")
            result = agent.brief_text(args.text)
    except ExtractionError as e:
        console.print(f"[red]内容提取失败:[/red] {e}")
        sys.exit(2)
    except RuntimeError as e:
        console.print(f"[red]生成失败:[/red] {e}")
        sys.exit(3)

    console.print(Markdown(result.to_markdown()))


if __name__ == "__main__":
    main()
