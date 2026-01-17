"""
Telegram Notification Module
Sends AI news to Telegram after scraping
"""
import requests
import os

# Telegram configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8440123097:AAEroevKRwrNOlS-wqPRqrysvR9hlA_-ag0")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "6384553791")


def send_telegram(message: str, parse_mode: str = "Markdown") -> bool:
    """Send message to Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    # Telegram has 4096 character limit
    if len(message) > 4000:
        message = message[:4000] + "\n\n...(内容过长已截断)"

    try:
        response = requests.post(url, data={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": parse_mode
        }, timeout=10)

        if response.status_code == 200:
            print("[Telegram] Message sent successfully!")
            return True
        else:
            print(f"[Telegram] Failed to send: {response.text}")
            # Try without parse_mode if markdown fails
            if parse_mode:
                return send_telegram(message, parse_mode=None)
            return False

    except Exception as e:
        print(f"[Telegram] Error: {e}")
        return False


def send_news_to_telegram(news_content: str, date_str: str) -> bool:
    """Format and send AI news to Telegram"""
    header = f"📰 *AI 热点新闻 - {date_str}*\n\n"
    message = header + news_content

    return send_telegram(message)


def send_error_to_telegram(error_msg: str) -> bool:
    """Send error notification to Telegram"""
    message = f"❌ *AI News Bot 运行出错*\n\n```\n{error_msg}\n```"
    return send_telegram(message)


if __name__ == "__main__":
    # Test sending
    test_msg = """🔥 *测试消息*

这是一条测试消息，用于验证 Telegram 通知功能。

✅ 如果你看到这条消息，说明配置正确！"""

    if send_telegram(test_msg):
        print("Test passed!")
    else:
        print("Test failed!")
