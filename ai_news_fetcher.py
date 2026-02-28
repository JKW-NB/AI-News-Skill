import feedparser
from openai import OpenAI
import requests
from datetime import datetime
import os

# ================= 1. 配置区域 =================
VOLCES_API_KEY = os.environ.get("VOLCES_API_KEY")
NOTION_API_KEY = os.environ.get("NOTION_API_KEY")
DATABASE_ID = os.environ.get("DATABASE_ID")

client = OpenAI(
    api_key=VOLCES_API_KEY, 
    base_url="https://ark.cn-beijing.volces.com/api/v3" 
)

# ================= 2. 工具定义区域 =================
def fetch_ai_news(limit=20):
    """抓取最新 AI 资讯"""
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
    """调用大模型深度解读"""
    print("正在呼叫 AI 大脑进行深度解读...\n")
    raw_content = ""
    for i, news in enumerate(news_list, 1):
        raw_content += f"新闻 {i}:\n标题: {news['title']}\n摘要: {news['summary']}\n\n"

    system_prompt = """
    你是一个热心且专业的专属 AI 资讯分析师。
    请用【最通俗易懂的大白话】把最新的全英文 AI 科技新闻讲给我听。
    1. 【一句话速览】：像发微信朋友圈一样简单总结。
    2. 【高价值深度解读】：针对“经济统计”、“量化金融”或“PC游戏”进行大白话分析。多用生活比喻，别堆砌术语。
    3. 如果均无关，请写：“今日暂无垂直领域的高价值动态”。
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
    """将分析结果写入 Notion"""
    print("正在尝试将晨报写入 Notion 数据库...\n")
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
            "名称": { "title": [{"text": {"content": today_str}}] }
        },
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": { "rich_text": [{"text": {"content": content[:2000]}}] }
            }
        ]
    }
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        print("✅ 写入 Notion 成功！")
    else:
        print(f"❌ 写入失败: {response.status_code}, {response.text}")

# ================= 3. 执行指令区域 =================
if __name__ == "__main__":
    # 1. 抓取 10 条新闻
    news = fetch_ai_news(10)
    # 2. AI 分析
    analysis = analyze_with_ai(news)
    # 3. 写入 Notion
    save_to_notion(analysis)
