# 📰 AI-News-Skill: AI 驱动的垂直领域资讯提纯引擎

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![LLM Powered](https://img.shields.io/badge/LLM-Volcengine%20Doubao-blueviolet)](https://www.volcengine.com/)
[![Integration](https://img.shields.io/badge/Integration-Notion%20API-lightgrey)](https://developers.notion.com/)

> **"Extracting high-value signals from the noise of the tech world."**
> 这是一个自动化的 AI 资讯聚合与深度解读流水线。它能够自动抓取全网最新的 AI 科技动态，通过大语言模型进行结构化降维和“大白话”解读，并精准过滤出与**人工智能、机器学习、经济统计及量化金融**高度相关的核心情报，最终自动归档至 Notion 数据库。



## 🧠 核心架构 (Architecture)

本项目采用极简的三层模块化设计，专为 GitHub Actions 无服务器自动化运行而生：

1. **【感知层 - Fetch】:** 监听 Hacker News RSS (`hnrss.org`)，拉取最新、最前沿的全球 AI 领域英文资讯。
2. **【大脑层 - Analyze】:** 接入火山引擎 (Volcengine) Doubao 模型，将枯燥的全英文资讯转化为通俗易懂的中文简报。内置强过滤 Prompt，精准狙击**AI、算法、经济统计与量化金融**的交叉价值信息。
3. **【行动层 - Action】:** 调用 Notion API，将降噪后的高价值情报（含原文追溯链接）格式化并持久化写入 Notion 知识库，构建个人的高信噪比晨报系统。

## 🛠️ 技术栈与依赖 (Tech Stack)

* **核心语言:** Python 3.8+
* **LLM 接口:** `openai` (兼容火山引擎 API)
* **网络与解析:** `feedparser` (RSS解析), `requests` (Notion API 交互), `httpx` (处理云端环境代理冲突)

*详细依赖请见 `requirements.txt`*

## 🚀 部署与配置 (Setup & Deployment)

本项目专为云端自动化（如 GitHub Actions）设计。

### 1. 环境变量配置 (Environment Variables)
无论是在本地运行还是在云端部署，你需要配置以下三个核心密钥（在 GitHub 中请配置在 **Settings > Secrets and variables > Actions** 中）：

* `VOLCES_API_KEY`: 你的火山引擎 API 密钥。
* `NOTION_API_KEY`: 你的 Notion 内部集成 Secret Token。
* `DATABASE_ID`: 接收资讯晨报的 Notion Database ID（需确保已将集成机器人拉入该页面）。

### 2. 本地测试运行
```bash
# 克隆仓库
git clone [https://github.com/JKW-NB/AI-News-Skill.git](https://github.com/JKW-NB/AI-News-Skill.git)
cd AI-News-Skill

# 安装依赖
pip install -r requirements.txt

# 注入环境变量并执行（以 Linux/macOS 为例）
export VOLCES_API_KEY="your_volces_key"
export NOTION_API_KEY="your_notion_key"
export DATABASE_ID="your_database_id"

python main.py
