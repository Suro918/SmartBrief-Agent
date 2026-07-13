"""
SmartBrief Gradio Demo - Web UI
启动: python app.py
访问: http://localhost:7860
"""

import gradio as gr

from agent import SmartBriefAgent
from agent.extractor import ExtractionError


def generate_brief(input_text: str):
    """根据输入（URL或文本）生成简报"""
    input_text = (input_text or "").strip()
    if not input_text:
        return "⚠️ 请输入URL或文本", ""

    try:
        agent = SmartBriefAgent()
    except ValueError as e:
        return f"❌ 配置错误：{e}", ""

    try:
        if input_text.startswith(("http://", "https://")):
            result = agent.brief_url(input_text)
        else:
            result = agent.brief_text(input_text)
    except ExtractionError as e:
        return f"❌ 内容提取失败：{e}", ""
    except RuntimeError as e:
        return f"❌ 生成失败：{e}", ""

    return result.to_markdown(), result.tweet


EXAMPLES = [
    "https://en.wikipedia.org/wiki/Large_language_model",
    "https://www.paulgraham.com/greatwork.html",
]


def build_ui():
    with gr.Blocks(
        title="SmartBrief AI Agent",
        theme=gr.themes.Soft(primary_hue="blue"),
        css="""
        .main-title { text-align: center; }
        .footer { text-align: center; opacity: 0.6; font-size: 0.85em; }
        """,
    ) as demo:
        gr.Markdown(
            """
            # 🧠 SmartBrief AI Agent
            ### 粘贴任意URL或长文本 → 3句摘要 + 5要点 + 行动建议 + 可转发推文
            <p class="footer">解决信息过载，10秒吃透一篇长文</p>
            """,
            elem_classes=["main-title"],
        )

        with gr.Row():
            inp = gr.Textbox(
                label="输入 URL 或 文本",
                placeholder="粘贴一个网页链接，或一段长文本...",
                lines=4,
                scale=4,
            )
            btn = gr.Button("🚀 生成简报", variant="primary", scale=1)

        out = gr.Markdown(label="简报结果")
        tweet_out = gr.Textbox(label="🐦 可直接转发的推文", lines=3, interactive=False)

        gr.Examples(examples=EXAMPLES, inputs=inp)

        gr.Markdown(
            """
            ---
            <p class="footer">SmartBrief AI Agent · Powered by GLM-4 · Open Source on GitHub</p>
            """,
        )

        btn.click(generate_brief, inputs=inp, outputs=[out, tweet_out])

    return demo


if __name__ == "__main__":
    build_ui().launch()
