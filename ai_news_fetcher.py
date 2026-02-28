import feedparser
from openai import OpenAI
import requests
from datetime import datetime
import os
from httpx import Client as HttpxClient # 用于解决云端环境代理冲突

# ================= 1. 配置区域 =================
# 从 GitHub Secrets 中安全读取环境变量
VOLCES_API_KEY = os.environ.get("VOLCES_API_KEY")
NOTION_API_KEY = os.environ.get("NOTION_API_KEY")
DATABASE_ID = os.environ.get("DATABASE_ID")

# 初始化 AI 大脑（配置了强制不使用代理的 http_client）
client = OpenAI(
    api_key=VOLCES_API_KEY, 
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    http_client=HttpxClient(proxies={}) # 解决 GitHub Actions 环境报错的关键
)

# ================= 2. 工具定义区域 =================
def fetch_ai_news(limit=20):
    """【眼睛】抓取最新 AI 资讯"""
    print("正在扫描最新的 AI 领域动态...\n")
    rss_url = "https://hnrss.org/newest?q=AI"
    feed = feedparser.parse(rss_url)
    
    news_list = []
    for entry in feed.entries[:limit]:
        news_item = {
            "title": entry.title,
            "link": entry.link,
            "summary": entry.description 
        }
        news_list.append(news_item)
    return news_list

def analyze_with_ai(news_list):
    """【大脑】调用大模型进行大白话解读"""
    print("正在呼叫 AI 大脑进行深度解读...\n")
    raw_content = ""
    for i, news in enumerate(news_list, 1):
        raw_content += f"新闻 {i}:\n标题: {news['title']}\n摘要: {news['summary']}\n\n"

    # 大白话增强版提示词
    system_prompt = """
    你是一个热心、懂行且极具表达能力的专属 AI 资讯分析师。
    你的任务是把前沿、硬核的全英文 AI 科技新闻，咀嚼消化后，用【最通俗易懂的大白话】讲给我听。

    请严格按照以下格式输出：
    1. 【一句话速览】：将所有新闻用列表形式做一句话中文总结。语气要像给朋友发微信分享八卦一样简单直接。
    2. 【高价值深度解读】：如果其中有新闻涉及“经济统计与数据分析”、“量化金融建模”或“PC游戏体验与开发”，请挑出这些新闻进行重点分析。
       - ⚠️ 关键要求：绝对不要堆砌生涩的 AI 专有名词！请多用生活中的常见事物做比喻。你的解释必须让初学者也能秒懂。
    3. 如果均无关，请在深度解读部分写：“今日暂无垂直领域的高价值动态”。
    """

    response = client.chat.completions.create(
        model="ep-20250908144102-bslwn", 
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请帮我解读以下今日 AI 新闻：\n{raw_content}"}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content

def save_to_notion(content):
    """【手】将分析结果写入 Notion 数据库"""
    print("正在尝试将晨报写入 Notion 数据库...\n")
    
    # 过滤掉无意义的空报告
    if "今日暂无垂直领域的高价值动态" in content and len(content) < 50:
        print("今日无高价值新闻，跳过写入。")
        return

    url = "https://api.notion.com/v1/pages"
    today_str = datetime.now().strftime("%Y-%m-%d AI专属晨报")

    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    payload = {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "名称": { # 匹配你 Notion 表格的第一列列名
                "title": [{"text": {"content": today_str}}]
            }
        },
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"text": {"content": content[:2000]}}] 
                }
            }
        ]
    }

    response = requests.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        print("✅ 成功！快去看看你的 Notion 吧！")
    else:
        print(f"❌ 写入失败: {response.status_code}, {response.text}")

# ================= 3. 执行指令区域 =================
if __name__ == "__main__":
    # 步骤 1：获取 10 条最新消息
    latest_news = fetch_ai_news(10)
    
    # 步骤 2：AI 分析
    analysis_result = analyze_with_ai(latest_news)
    
    # 步骤 3：写入 Notion 笔记系统
    save_to_notion(analysis_result)
