"""
X.com Scraper Module
Uses Playwright to scrape tweets from specified accounts
"""
import asyncio
import json
import os
import random
import time
from datetime import datetime, timedelta
from typing import Optional
from playwright.async_api import async_playwright, Page, Browser

from config import (
    ACCOUNTS, COOKIES_FILE, HEADLESS,
    PAGE_DELAY_MIN, PAGE_DELAY_MAX, SCROLL_COUNT, TWEETS_PER_ACCOUNT
)

# Concurrency settings
MAX_CONCURRENT_PAGES = 15  # Number of parallel browser tabs (increased from 5)

# Proxy configuration for X.com (needs VPN in China)
PROXY = os.getenv("HTTP_PROXY") or os.getenv("http_proxy") or "http://127.0.0.1:7890"

# Timeout accounts cache file
TIMEOUT_ACCOUNTS_FILE = COOKIES_FILE.parent / "timeout_accounts.json"

def load_timeout_accounts() -> set:
    """Load list of accounts that frequently timeout"""
    if TIMEOUT_ACCOUNTS_FILE.exists():
        try:
            with open(TIMEOUT_ACCOUNTS_FILE, "r") as f:
                data = json.load(f)
                # Only skip if timed out recently (within 24 hours)
                cutoff = time.time() - 86400
                return {acc for acc, ts in data.items() if ts > cutoff}
        except:
            pass
    return set()

def save_timeout_account(account: str):
    """Record an account that timed out"""
    data = {}
    if TIMEOUT_ACCOUNTS_FILE.exists():
        try:
            with open(TIMEOUT_ACCOUNTS_FILE, "r") as f:
                data = json.load(f)
        except:
            pass
    data[account] = time.time()
    with open(TIMEOUT_ACCOUNTS_FILE, "w") as f:
        json.dump(data, f)


async def random_delay():
    """Random delay between page loads to avoid detection"""
    # Reduced delay for faster scraping
    delay = random.uniform(1, 2)
    await asyncio.sleep(delay)


async def load_cookies(context) -> bool:
    """Load saved cookies from file"""
    if not COOKIES_FILE.exists():
        print(f"[Warning] Cookies file not found: {COOKIES_FILE}")
        print("[Warning] Please run 'python login_x.py' first to login and save cookies")
        return False

    try:
        with open(COOKIES_FILE, "r") as f:
            cookies = json.load(f)
        await context.add_cookies(cookies)
        print(f"[Info] Loaded {len(cookies)} cookies")
        return True
    except Exception as e:
        print(f"[Error] Failed to load cookies: {e}")
        return False


async def scroll_page(page: Page, times: int = 3):
    """Scroll page to load more tweets"""
    for i in range(times):
        await page.evaluate("window.scrollBy(0, window.innerHeight)")
        await asyncio.sleep(random.uniform(1, 2))


def parse_tweet_time(time_str: str) -> Optional[datetime]:
    """Parse tweet time string to datetime"""
    try:
        # X.com uses ISO format in datetime attribute
        return datetime.fromisoformat(time_str.replace("Z", "+00:00"))
    except:
        return None


def is_within_24_hours(tweet_time: Optional[datetime]) -> bool:
    """Check if tweet is within last 24 hours"""
    if not tweet_time:
        return True  # Include if we can't parse time

    now = datetime.now(tweet_time.tzinfo)
    return (now - tweet_time) < timedelta(hours=24)


async def extract_tweets_from_page(page: Page, account: str) -> list[dict]:
    """Extract tweets from current page"""
    tweets = []

    try:
        # Wait for tweets to load (reduced timeout from 10s to 5s)
        await page.wait_for_selector("article", timeout=5000)

        # Get all tweet articles
        articles = await page.query_selector_all("article")

        # Only get first 3 tweets (most recent) instead of 5
        for article in articles[:3]:
            try:
                tweet = await extract_single_tweet(article, account)
                if tweet and is_within_24_hours(tweet.get("time_parsed")):
                    tweets.append(tweet)
            except Exception as e:
                continue

    except Exception as e:
        # Record timeout for smart skipping
        if "Timeout" in str(e):
            save_timeout_account(account)
        print(f"[Error] Failed to extract tweets from @{account}: {e}")

    return tweets


async def extract_single_tweet(article, account: str) -> Optional[dict]:
    """Extract data from a single tweet article"""
    try:
        # Get tweet text
        text_element = await article.query_selector("[data-testid='tweetText']")
        if not text_element:
            return None
        text = await text_element.inner_text()

        # Skip retweets without comment
        if text.startswith("RT @"):
            return None

        # Get time
        time_element = await article.query_selector("time")
        time_str = ""
        time_parsed = None
        if time_element:
            time_str = await time_element.get_attribute("datetime") or ""
            time_parsed = parse_tweet_time(time_str)

        # Get engagement metrics
        likes = await get_metric(article, "like")
        retweets = await get_metric(article, "retweet")
        replies = await get_metric(article, "reply")

        # Get tweet URL
        url = ""
        link_elements = await article.query_selector_all("a[href*='/status/']")
        for link in link_elements:
            href = await link.get_attribute("href")
            if href and "/status/" in href:
                url = f"https://x.com{href}" if href.startswith("/") else href
                break

        return {
            "author": account,
            "handle": f"@{account}",
            "content": text,
            "time": time_str,
            "time_parsed": time_parsed,
            "likes": likes,
            "retweets": retweets,
            "replies": replies,
            "url": url,
            "score": calculate_score(likes, retweets, replies, time_parsed)
        }

    except Exception as e:
        return None


async def get_metric(article, metric_type: str) -> int:
    """Get engagement metric (likes, retweets, replies)"""
    try:
        element = await article.query_selector(f"[data-testid='{metric_type}'] span span")
        if element:
            text = await element.inner_text()
            return parse_metric_value(text.strip())
    except:
        pass
    return 0


def parse_metric_value(text: str) -> int:
    """Parse metric value like '1.5K' to integer"""
    if not text:
        return 0

    text = text.upper().strip()

    try:
        if "K" in text:
            return int(float(text.replace("K", "")) * 1000)
        elif "M" in text:
            return int(float(text.replace("M", "")) * 1000000)
        else:
            return int(text)
    except:
        return 0


def calculate_score(likes: int, retweets: int, replies: int,
                   tweet_time: Optional[datetime]) -> float:
    """Calculate tweet hotness score"""
    # Base score
    score = likes * 1 + retweets * 2 + replies * 3

    # Time bonus
    if tweet_time:
        now = datetime.now(tweet_time.tzinfo)
        hours_ago = (now - tweet_time).total_seconds() / 3600

        if hours_ago <= 6:
            score *= 1.5
        elif hours_ago <= 12:
            score *= 1.2

    return score


async def scrape_account(page: Page, account: str) -> list[dict]:
    """Scrape tweets from a single account"""
    url = f"https://x.com/{account}"
    print(f"[Scraping] @{account}...")

    try:
        # Reduced timeout from 60s to 20s
        await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        # Reduced wait from 3s to 1.5s
        await page.wait_for_timeout(1500)
        await random_delay()

        # Only scroll once (just need latest tweets)
        await scroll_page(page, 1)

        tweets = await extract_tweets_from_page(page, account)
        print(f"[Done] @{account}: {len(tweets)} tweets")

        return tweets

    except Exception as e:
        # Record timeout for smart skipping
        if "Timeout" in str(e):
            save_timeout_account(account)
        print(f"[Error] Failed to scrape @{account}: {e}")
        return []


async def scrape_account_with_semaphore(semaphore, context, account: str) -> list[dict]:
    """Scrape a single account with semaphore for concurrency control"""
    async with semaphore:
        page = await context.new_page()
        try:
            tweets = await scrape_account(page, account)
            return tweets
        finally:
            await page.close()


async def scrape_all_accounts_async(accounts: list[str] = None) -> list[dict]:
    """Scrape tweets from all configured accounts in parallel"""
    if accounts is None:
        accounts = ACCOUNTS

    all_tweets = []

    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=HEADLESS)

        # Context with proxy for X.com
        print(f"[Info] Using proxy: {PROXY}")
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            proxy={"server": PROXY}
        )

        # Load cookies
        if not await load_cookies(context):
            print("[Error] Cannot proceed without cookies. Please login first.")
            await browser.close()
            return []

        # Verify login by checking a profile page instead of home (home redirects to login sometimes)
        print("[Info] Verifying login...")
        page = await context.new_page()
        await page.goto("https://x.com/OpenAI", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(2000)

        # Check if we can see tweets (not redirected to login)
        current_url = page.url.lower()
        print(f"[Debug] Verification URL: {current_url}")

        # If redirected to login flow
        if "/i/flow/login" in current_url or current_url.endswith("/login"):
            print("[Error] Not logged in. Please run 'python login_x.py' first.")
            await browser.close()
            return []
        print("[Info] Login verified successfully")
        await page.close()

        # Smart skip: filter out accounts that timed out recently
        timeout_accounts = load_timeout_accounts()
        active_accounts = [acc for acc in accounts if acc not in timeout_accounts]
        skipped_count = len(accounts) - len(active_accounts)

        if skipped_count > 0:
            print(f"[Info] Skipping {skipped_count} accounts that timed out recently")

        print(f"[Info] Starting to scrape {len(active_accounts)} accounts in parallel (max {MAX_CONCURRENT_PAGES} concurrent)...")

        # Create semaphore to limit concurrency
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_PAGES)

        # Scrape all accounts in parallel
        tasks = [
            scrape_account_with_semaphore(semaphore, context, account)
            for account in active_accounts
        ]
        results = await asyncio.gather(*tasks)

        # Flatten results
        for tweets in results:
            all_tweets.extend(tweets)

        await browser.close()

    # Sort by score
    all_tweets.sort(key=lambda x: x.get("score", 0), reverse=True)

    print(f"\n[Summary] Total tweets scraped: {len(all_tweets)}")

    return all_tweets


def scrape_all_accounts(accounts: list[str] = None) -> list[dict]:
    """Sync wrapper for scrape_all_accounts_async"""
    return asyncio.run(scrape_all_accounts_async(accounts))


if __name__ == "__main__":
    # Test scraping
    tweets = scrape_all_accounts(["OpenAI", "AnthropicAI"])

    for tweet in tweets[:5]:
        print(f"\n{'='*50}")
        print(f"Author: {tweet['handle']}")
        print(f"Content: {tweet['content'][:100]}...")
        print(f"Score: {tweet['score']}")
        print(f"URL: {tweet['url']}")
