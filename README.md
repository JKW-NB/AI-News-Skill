# 📰 AI-News-Skill

**面向 AI、统计与量化方向的自动化英文资讯提纯与 Notion 晨报流水线。**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![GitHub Actions](https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)](.github/workflows/main.yml)
[![LLM](https://img.shields.io/badge/LLM-OpenAI%20Compatible%20%2F%20Volcengine%20Ark-6E40C9)](https://www.volcengine.com/)
[![Notion](https://img.shields.io/badge/Sink-Notion%20API-000000?logo=notion&logoColor=white)](https://developers.notion.com/)

每天从英文科技资讯源中重复检索、筛选和阅读成本很高。本项目将「抓取 → 领域筛选与通俗解读 → 保留原文链接归档」封装为一个轻量级三段式 Python 流水线，并通过 GitHub Actions 在每日北京时间 08:00 自动执行，把零散的英文动态沉淀为可追溯的中文 Notion 晨报。

---

## 适用人群与使用场景

- **适合谁用**：关注 AI、机器学习、经济统计与量化金融动态，但没时间每天刷英文科技社区、习惯用 Notion 沉淀知识的学生、研究员与从业者。
- **适合用来做什么**：
  - 零服务器运维（托管在 GitHub Actions），每天早上自动收到一份经过领域降噪的中文 AI 晨报；
  - 先用通俗中文速览筛选高价值动态，再通过保留的原文链接一键回溯一手英文报道。
- **不适合做什么**：需要全网多源全文深度爬取、分钟级实时舆情监控或企业级新闻入库的场景。

---

## 流程架构

```mermaid
flowchart LR
    A["Hacker News RSS<br/>(hnrss.org/newest?q=AI)"] --> B["fetch_ai_news(10)<br/>提取标题 / 链接 / 摘要"]
    B --> C["analyze_with_ai()<br/>Prompt 筛选 + 通俗解读"]
    C --> D["save_to_notion()<br/>按日期写入 Notion DB"]
    T["GitHub Actions<br/>每日 UTC 00:00 / 手动触发"] -.触发.-> B
```

| 模块 | 对应函数 | 职责 |
| --- | --- | --- |
| **感知层（Fetch）** | `fetch_ai_news(limit=10)` | 拉取 Hacker News AI 关键词 RSS，结构化提取 `title`、`link`、`summary` |
| **解读层（Analyze）** | `analyze_with_ai(news_list)` | 调用兼容 OpenAI SDK 的火山方舟接口，输出「一句话速览」与「垂直领域深度解读」，并强制保留原文 URL |
| **归档层（Action）** | `save_to_notion(content)` | 按 `YYYY-MM-DD AI专属晨报` 命名写入 Notion Database，无高价值动态时自动跳过 |

> **筛选聚焦领域**：人工智能、机器学习、神经网络、经济统计与量化金融。

---

## 业务理解与数据管道设计

信息聚合类工具的真实业务痛点通常不是“抓不到新闻”，而是**高噪声英文信息流的筛选成本**与**二次摘要后的信源信任成本**。因此本流水线按小型数据管道的思路做三层约束：

| 数据管道阶段 | 输入形态 | 处理与治理规则 | 输出形态 |
| --- | --- | --- | --- |
| **1. 采集与结构化** | 外部 RSS XML 流 | 截取最新 10 条，统一抽取 `title` / `link` / `summary` 三个核心字段，剥离无关标签 | 标准化字典列表 |
| **2. 语义过滤与降维** | 结构化英文条目 | 在 Prompt 中显式注入目标领域白名单与「速览 + 深度解读」双层结构，强制每条结论携带原始 `URL` 作为**血缘锚点** | 可追溯中文简报文本 |
| **3. 质量闸门与落库** | LLM 生成简报 | 命中「今日暂无垂直领域高价值动态」且内容过短时直接拦截跳过，避免低价值记录污染 Notion 数据库 | 按日期归档的 Notion Page |

---

## 仓库结构

```text
AI-News-Skill/
├── .github/workflows/main.yml   # GitHub Actions 定时（UTC 00:00）与手动触发工作流
├── ai_news_fetcher.py           # 主程序：RSS 抓取、LLM 解读与 Notion 写入
├── requirements.txt             # Python 依赖（feedparser / openai / requests / httpx）
└── README.md
```

---

## 快速开始

### 1. 准备环境变量

本地运行需配置以下环境变量；使用 GitHub Actions 时请在仓库 **Settings → Secrets and variables → Actions** 中配置同名 Secrets：

| 变量名 | 说明 |
| --- | --- |
| `VOLCES_API_KEY` | 火山引擎方舟（Volcengine Ark）API Key |
| `NOTION_API_KEY` | Notion 内部集成的 Secret Token |
| `DATABASE_ID` | 目标 Notion Database ID（需先将该集成连接至目标数据库，且标题属性名为 `名称`） |

> [!NOTE]
> `ai_news_fetcher.py` 中当前绑定了火山方舟推理接入点（`model="ep-..."`）。如自行部署，请替换为自己的接入点 ID 或其他兼容 OpenAI Chat Completions 协议的模型配置。

### 2. 本地运行

```bash
git clone https://github.com/JKW-NB/AI-News-Skill.git
cd AI-News-Skill
pip install -r requirements.txt
```

**macOS / Linux：**

```bash
export VOLCES_API_KEY="your_volces_key"
export NOTION_API_KEY="your_notion_key"
export DATABASE_ID="your_database_id"
python ai_news_fetcher.py
```

**Windows (PowerShell)：**

```powershell
$env:VOLCES_API_KEY="your_volces_key"
$env:NOTION_API_KEY="your_notion_key"
$env:DATABASE_ID="your_database_id"
python ai_news_fetcher.py
```

### 3. 云端自动化运行

工作流文件位于 [.github/workflows/main.yml](.github/workflows/main.yml)：
- **定时执行**：每日 `cron: '0 0 * * *'`（UTC 00:00，即北京时间 08:00）；
- **手动测试**：支持在 GitHub 仓库的 **Actions → AI Daily News Fetcher → Run workflow** 手动触发。

---

## 当前边界与演进方向

为了保持最小可用与清晰边界，当前版本存在以下已知限制：

- **单一信源与摘要级输入**：仅拉取 `hnrss.org` 最新 10 条摘要，不抓取原文正文，也不做跨日去重；
- **文本输出与截断限制**：LLM 返回自由文本（未强制 JSON Schema 校验），写入 Notion 时受单段限制截断为 `content[:2000]`；
- **容错能力**：尚无指数退避重试与多块分段写入逻辑。

后续计划：拆分 Notion 长文为多 Paragraph Block、增加历史链接去重、支持多 RSS 信源及结构化 JSON 输出校验。
