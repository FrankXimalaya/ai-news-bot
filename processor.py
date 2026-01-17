"""
AI Processor Module
Uses DeepSeek API to process and summarize tweets
"""
import json
import os
from datetime import datetime
import httpx
from openai import OpenAI

from config import (
    DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL,
    TOP_N, PROMPT_TEMPLATE, OUTPUT_DIR
)


def get_deepseek_client():
    """Create OpenAI client for DeepSeek without proxy (DeepSeek is in China)"""
    # Clear proxy environment variables temporarily
    proxy_vars = ['http_proxy', 'https_proxy', 'all_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY']
    old_values = {}
    for var in proxy_vars:
        old_values[var] = os.environ.pop(var, None)

    # Create client without proxy
    client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL
    )

    # Restore proxy environment variables
    for var, value in old_values.items():
        if value is not None:
            os.environ[var] = value

    return client


def format_tweets_for_prompt(tweets: list[dict], max_tweets: int = 50) -> str:
    """Format tweets into a string for the AI prompt"""
    formatted = []

    for i, tweet in enumerate(tweets[:max_tweets], 1):
        formatted.append(f"""
---
[{i}] @{tweet['author']}
内容：{tweet['content']}
点赞：{tweet['likes']} | 转发：{tweet['retweets']} | 评论：{tweet['replies']}
链接：{tweet['url']}
""")

    return "\n".join(formatted)


def deduplicate_tweets(tweets: list[dict]) -> list[dict]:
    """Remove duplicate tweets based on content similarity"""
    seen_content = set()
    unique_tweets = []

    for tweet in tweets:
        # Use first 100 chars as key for deduplication
        content_key = tweet['content'][:100].lower()

        if content_key not in seen_content:
            seen_content.add(content_key)
            unique_tweets.append(tweet)

    return unique_tweets


def filter_tweets(tweets: list[dict]) -> list[dict]:
    """Filter out low-quality tweets"""
    filtered = []

    for tweet in tweets:
        content = tweet['content']

        # Skip very short tweets
        if len(content) < 20:
            continue

        # Skip tweets that look like ads
        ad_keywords = ['giveaway', 'win a', 'click here', 'limited time', 'discount']
        if any(kw in content.lower() for kw in ad_keywords):
            continue

        filtered.append(tweet)

    return filtered


def process_with_deepseek(tweets: list[dict]) -> str:
    """Process tweets with DeepSeek API"""
    if not DEEPSEEK_API_KEY:
        print("[Error] DEEPSEEK_API_KEY not set!")
        print("[Error] Please set it via: export DEEPSEEK_API_KEY='your-key'")
        return generate_fallback_output(tweets)

    # Prepare prompt
    tweets_text = format_tweets_for_prompt(tweets)
    prompt = PROMPT_TEMPLATE.format(top_n=TOP_N, tweets=tweets_text)

    try:
        client = get_deepseek_client()

        print("[Info] Calling DeepSeek API...")

        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个专业的 AI 资讯编辑，擅长从大量信息中筛选出最有价值的内容，并用轻松幽默的方式呈现。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )

        result = response.choices[0].message.content
        print("[Info] DeepSeek processing complete")

        return result

    except Exception as e:
        print(f"[Error] DeepSeek API call failed: {e}")
        return generate_fallback_output(tweets)


def generate_fallback_output(tweets: list[dict]) -> str:
    """Generate output without AI when API is not available"""
    print("[Info] Using fallback output (no AI processing)")

    output = []
    for tweet in tweets[:TOP_N]:
        output.append(f"""🔥 {tweet['author']} 发布新动态
摘要：{tweet['content'][:100]}...
💬 [需要 AI 生成点评]
🔗 {tweet['url']}
""")

    return "\n---\n".join(output)


def process_tweets(tweets: list[dict], dry_run: bool = False) -> str:
    """Main processing function"""
    print(f"\n[Process] Starting to process {len(tweets)} tweets...")

    # Step 1: Filter
    filtered = filter_tweets(tweets)
    print(f"[Process] After filtering: {len(filtered)} tweets")

    # Step 2: Deduplicate
    unique = deduplicate_tweets(filtered)
    print(f"[Process] After deduplication: {len(unique)} tweets")

    # Step 3: Sort by score (already sorted in scraper, but ensure)
    unique.sort(key=lambda x: x.get('score', 0), reverse=True)

    if dry_run:
        print("[Dry Run] Skipping AI processing")
        return generate_fallback_output(unique)

    # Step 4: AI Processing
    result = process_with_deepseek(unique)

    return result


def save_output(content: str, date_str: str = None) -> str:
    """Save processed content to markdown file"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    filename = OUTPUT_DIR / f"{date_str}.md"

    header = f"""# AI 热点新闻 - {date_str}

> 自动生成于 {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

"""

    full_content = header + content

    with open(filename, "w", encoding="utf-8") as f:
        f.write(full_content)

    print(f"[Info] Output saved to: {filename}")

    return str(filename)


if __name__ == "__main__":
    # Test processing with sample data
    sample_tweets = [
        {
            "author": "OpenAI",
            "content": "We're releasing GPT-5 next week with amazing new capabilities!",
            "likes": 5000,
            "retweets": 2000,
            "replies": 500,
            "url": "https://x.com/OpenAI/status/123",
            "score": 10500
        },
        {
            "author": "sama",
            "content": "The future of AI is going to be incredible.",
            "likes": 3000,
            "retweets": 1000,
            "replies": 200,
            "url": "https://x.com/sama/status/456",
            "score": 5600
        }
    ]

    result = process_tweets(sample_tweets, dry_run=True)
    print("\n" + "="*50)
    print(result)
