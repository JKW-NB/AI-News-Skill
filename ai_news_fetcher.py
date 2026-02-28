import feedparser
from openai import OpenAI
import requests
from datetime import datetime
import os
from httpx import Client as HttpxClient # 解决云端环境代理冲突

# ================= 1. 配置区域 =================
# 从 GitHub Secrets 中读取环境变量
VOLCES_API_KEY = os.environ.get("VOLCES_API_KEY")
NOTION_API_KEY = os.environ.get("NOTION_API_KEY")
DATABASE_ID = os.environ.get("DATABASE_ID")

# 初始化 AI 大脑（配置强制不使用代理，适配 GitHub Actions 环境）
client = OpenAI(
    api_key=VOLCES_API_KEY, 
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    http_client=HttpxClient(proxies={})
)

# ================= 2. 工具定义区域 =================
def fetch_ai_news(limit=20):
    """【感知】抓取最新 AI 资讯"""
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
    """【大脑】进行大白话解读，并保留来源链接"""
    print("正在呼叫 AI 大脑进行深度解读...\n")
    
    # 将链接也加入到喂给 AI 的原始素材中
    raw_content = ""
    for i, news in enumerate(news_list, 1):
        raw_content += f"新闻 {i}:\n标题: {news['title']}\n链接: {news['link']}\n摘要: {news['summary']}\n\n"

    system_prompt = """
    你是一个热心、懂行且表达通俗的专属 AI 资讯分析师。
    请帮我把最新的全英文 AI 科技新闻消化后，用【最通俗的大白话】讲给我听。

    请严格按照以下格式输出：
    1. 【一句话速览】：将所有新闻用列表形式总结。格式为：[简短中文总结] (原文链接: URL)。
       - 注意：链接必须紧跟在每条总结后面，方便我点击。
    2. 【高价值深度解读】：请从提供的资讯中，挑选出真正涉及“人工智能、AI、机器学习、神经网络、经济统计、量化金融”这几个核心领域的新闻进行点评。
       - ⚠️ 关键要求：用大白话解释！多用生活比喻，让初学者秒懂。如果新闻有价值，请在点评最后也带上它的原文链接。
    3. 如果所有新闻都与上述领域无关，请在深度解读部分写：“今日暂无垂直领域的高价值动态”。
    """

    response = client.chat.completions.create(
        model="ep-20250908144102-bslwn", 
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请帮我解读以下今日 AI 新闻，记得带上链接：\n{raw_content}"}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content

def save_to_notion(content):
    """【行动】将分析结果写入 Notion 数据库"""
    print("正在尝试将带有链接的晨报写入 Notion 数据库...\n")
    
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
            "名称": { 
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
        print("✅ 写入 Notion 成功！来源链接已保留。")
    else:
        print(f"❌ 写入失败: {response.status_code}, {response.text}")

# ================= 3. 执行指令区域 =================
if __name__ == "__main__":
    # 步骤 1：获取最新 10 条消息
    news_data = fetch_ai_news(10)
    
    # 步骤 2：AI 深度解读
    report_content = analyze_with_ai(news_data)
    
    # 步骤 3：自动同步到 Notion
    save_to_notion(report_content)
