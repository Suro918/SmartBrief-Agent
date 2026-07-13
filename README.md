# 🧠 SmartBrief AI Agent

> 把任意长文/网页变成 **3句摘要 + 5要点 + 行动建议 + 可转发推文**，10秒吃透一篇长文。

解决信息过载痛点：每天刷到几十篇长文读不完？粘贴链接，立刻得到高密度简报，还能直接生成一条可转发的推文。

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![LLM](https://img.shields.io/badge/LLM-GLM--4%20%7C%20GPT--4o-orange)

---

## ✨ 核心能力

| 输入 | 输出 |
|------|------|
| 任意网页 URL（文章/博客/新闻/Wiki） | 📝 3句话摘要 |
| 一段长文本 | 🔑 5个核心要点 |
| | ✅ 1条可执行行动建议 |
| | 🐦 1条可直接转发的推文 |

## 🚀 快速开始

### 1. 安装依赖

```bash
cd smartbrief-agent
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 LLM_API_KEY
```

默认使用智谱 GLM-4-Flash（有免费额度，申请地址：https://open.bigmodel.cn/ ）。
也可切换为 OpenAI、DeepSeek、Moonshot 等任意 OpenAI 兼容接口。

### 3. 三种使用方式

#### 方式一：Web UI（推荐演示用）

```bash
python app.py
# 浏览器打开 http://localhost:7860
```

#### 方式二：命令行

```bash
python cli.py url https://www.paulgraham.com/greatwork.html
python cli.py text "粘贴一段长文本..."
```

#### 方式三：代码调用

```python
from agent import SmartBriefAgent

agent = SmartBriefAgent()
result = agent.brief_url("https://en.wikipedia.org/wiki/Large_language_model")

print(result.to_markdown())
print(result.tweet)  # 直接可发的推文
```

## 📂 项目结构

```
smartbrief-agent/
├── agent/
│   ├── __init__.py        # 包入口
│   ├── core.py            # Agent 主逻辑
│   ├── extractor.py       # 网页内容提取
│   └── prompts.py         # 提示词模板
├── app.py                 # Gradio Web UI
├── cli.py                 # 命令行工具
├── config.py              # 配置管理
├── requirements.txt
├── .env.example
└── examples/
    └── demo_output.md     # 示例输出
```

## 🎯 设计亮点

1. **结构化输出**：不是一段流水账，而是摘要+要点+行动+推文四件套
2. **容错解析**：LLM 返回的 JSON 即使带 markdown 包裹也能解析
3. **噪音过滤**：自动去除导航、广告、脚本等无关内容
4. **接口兼容**：一套代码支持所有 OpenAI 兼容 LLM
5. **零配置演示**：Gradio 一键启动，自带示例

## 📝 示例输出

见 [`examples/demo_output.md`](examples/demo_output.md)

## 🛠️ 技术栈

- **LLM**: GLM-4-Flash / GPT-4o / 任意 OpenAI 兼容模型
- **抓取**: requests + BeautifulSoup4 + lxml
- **UI**: Gradio
- **CLI**: rich（美化终端输出）

## 📄 License

MIT License - 可自由使用、修改、分发。

## 🤝 贡献

欢迎提 Issue 和 PR！如果这个项目对你有帮助，给个 ⭐ Star 吧。
