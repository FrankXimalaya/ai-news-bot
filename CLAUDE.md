# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI News Bot is a Python application that scrapes AI-related tweets from X.com (Twitter), processes them using DeepSeek's LLM API, and generates daily news summaries with commentary. Results are saved as markdown files and optionally sent via Telegram.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium
playwright install-deps  # Linux only

# First-time setup: login to X.com and save cookies
python login_x.py

# Verify saved cookies are valid
python login_x.py --verify

# Run the bot
python main.py

# Dry run (scrape only, skip AI processing)
python main.py --dry-run

# Scrape specific accounts only
python main.py --accounts OpenAI AnthropicAI

# View existing output for a date
python main.py --date 2024-01-16 --skip-scrape

# Run without Telegram notification
python main.py --no-notify
```

## Environment Variables

- `DEEPSEEK_API_KEY` - Required for AI processing
- `TELEGRAM_BOT_TOKEN` - For Telegram notifications (has default)
- `TELEGRAM_CHAT_ID` - Target Telegram chat (has default)
- `HTTP_PROXY` / `http_proxy` - Proxy for X.com access (defaults to `http://127.0.0.1:7890`)

## Architecture

The application follows a 4-step pipeline:

1. **Scraping** (`scraper.py`): Uses Playwright with saved cookies to scrape tweets from configured X.com accounts. Tweets are scored based on engagement metrics (likes×1 + retweets×2 + replies×3) with time-based bonuses.

2. **Processing** (`processor.py`): Filters low-quality tweets, deduplicates by content, then sends to DeepSeek API for summarization. Uses OpenAI-compatible client with proxy disabled (DeepSeek is accessible from China).

3. **Output** (`processor.py`): Saves markdown files to `output/YYYY-MM-DD.md`.

4. **Notification** (`notifier.py`): Sends results to Telegram with markdown formatting.

## Key Configuration

`config.py` contains:
- `ACCOUNTS` - List of X.com handles to scrape
- `TOP_N` - Number of top news items to select (default: 5)
- `HEADLESS` - Browser mode (default: True)
- `TWEETS_PER_ACCOUNT` - Max tweets per account (default: 5)
- `PROMPT_TEMPLATE` - Chinese prompt for DeepSeek defining the editorial style

## Proxy Handling

- X.com scraping uses proxy (for China access)
- DeepSeek API calls temporarily clear proxy env vars (accessible from China without proxy)
