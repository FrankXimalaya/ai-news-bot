#!/usr/bin/env python3
"""
Import following list from X.com account
Fetches all accounts you follow and updates config.py
"""
import json
import os
import asyncio
from playwright.async_api import async_playwright

from config import COOKIES_FILE, COOKIES_DIR

# Separate cookies file for the main account (with following list)
MAIN_ACCOUNT_COOKIES = COOKIES_DIR / "main_account_cookies.json"

# Proxy configuration
PROXY = os.getenv("HTTP_PROXY") or os.getenv("http_proxy") or "http://127.0.0.1:7890"


async def login_main_account():
    """Login to main account and save cookies separately"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║      Login to your MAIN account (with following)      ║
    ╠═══════════════════════════════════════════════════════╣
    ║  A browser will open. Please login manually.          ║
    ║  This is separate from the scraper account.           ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            proxy={"server": PROXY}
        )
        page = await context.new_page()

        print(f"[Info] Using proxy: {PROXY}")
        print("[Info] Opening X.com...")
        await page.goto("https://x.com/login", wait_until="domcontentloaded", timeout=60000)

        print("\n[Waiting] Please login in the browser...")
        print("[Waiting] After you see your home feed, the script will continue.\n")

        # Wait for successful login (max 5 minutes)
        for i in range(100):
            await page.wait_for_timeout(3000)
            url = page.url.lower()
            if "/home" in url or (url.endswith("x.com") or url.endswith("x.com/")):
                # Double check by looking for login elements
                login_btn = await page.query_selector('a[href="/login"]')
                if not login_btn:
                    print("[Success] Login detected!")
                    break
            if i % 10 == 0 and i > 0:
                print(f"[Waiting] Still waiting... ({i*3}s)")
        else:
            print("[Error] Login timeout")
            await browser.close()
            return False

        # Save cookies
        cookies = await context.cookies()
        with open(MAIN_ACCOUNT_COOKIES, "w") as f:
            json.dump(cookies, f, indent=2)
        print(f"[Success] Saved {len(cookies)} cookies to {MAIN_ACCOUNT_COOKIES}")

        await browser.close()
        return True


async def get_following_list(username: str = None, max_accounts: int = 200) -> list[str]:
    """
    Get list of accounts that the logged-in user follows

    Args:
        username: Optional username to fetch following for. If None, uses logged-in user.
        max_accounts: Maximum number of accounts to fetch (default 200)
    """
    accounts = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)  # Run in background like scraper

        print(f"[Info] Using proxy: {PROXY}")
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            proxy={"server": PROXY}
        )

        # Load cookies for MAIN account (not scraper account)
        if not MAIN_ACCOUNT_COOKIES.exists():
            print("[Error] Main account cookies not found.")
            print("[Error] Please run: python import_following.py --login")
            await browser.close()
            return []

        with open(MAIN_ACCOUNT_COOKIES, "r") as f:
            cookies = json.load(f)
        await context.add_cookies(cookies)
        print(f"[Info] Loaded {len(cookies)} cookies from main account")

        # Now create page (cookies will be available)
        page = await context.new_page()

        # If no username provided, get current user's username
        if not username:
            print("[Info] Getting your username...")
            await page.goto("https://x.com/settings/account", wait_until="domcontentloaded", timeout=60000)
            await page.wait_for_timeout(3000)

            # Try to find username from the page
            try:
                username_element = await page.query_selector("a[href*='/settings/screen_name']")
                if username_element:
                    text = await username_element.inner_text()
                    username = text.strip().replace("@", "")
                    print(f"[Info] Found username: @{username}")
            except:
                pass

            if not username:
                print("[Error] Could not detect username. Please provide it manually.")
                print("[Usage] python import_following.py <your_username>")
                await browser.close()
                return []

        # Navigate directly to following page (cookies should work)
        following_url = f"https://x.com/{username}/following"
        print(f"[Info] Opening following list: {following_url}")
        await page.goto(following_url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(5000)

        # Check if redirected to login
        print(f"[Debug] Current URL: {page.url}")
        if "login" in page.url.lower():
            print("[Error] Not logged in. Cookies may be expired.")
            print("[Error] Please run 'python login_x.py' to refresh cookies.")
            await browser.close()
            return []

        print(f"[Info] Scrolling to load accounts (max {max_accounts})...")

        seen_accounts = set()
        no_new_count = 0
        skip_accounts = {"home", "explore", "notifications", "messages", "settings", "i", "search", "compose", "login", "logout", "signup", "tos", "privacy", username.lower()}

        while len(accounts) < max_accounts and no_new_count < 5:
            # Find all links that look like profile links
            # Method 1: Try UserCell
            cells = await page.query_selector_all("[data-testid='UserCell']")

            # Method 2: Also try finding profile links directly
            all_links = await page.query_selector_all("a[role='link'][href^='/']")

            new_found = 0

            # Process UserCell elements
            for cell in cells:
                try:
                    links = await cell.query_selector_all("a[href^='/']")
                    for link in links:
                        href = await link.get_attribute("href")
                        if href and href.startswith("/") and "/status/" not in href and "/following" not in href and "/followers" not in href:
                            account = href.strip("/").split("/")[0]
                            if account and account.lower() not in skip_accounts and account not in seen_accounts:
                                seen_accounts.add(account)
                                accounts.append(account)
                                new_found += 1
                                print(f"[Found] @{account} ({len(accounts)}/{max_accounts})")
                                if len(accounts) >= max_accounts:
                                    break
                except:
                    continue
                if len(accounts) >= max_accounts:
                    break

            # Process direct links if UserCell didn't work
            if new_found == 0:
                for link in all_links:
                    try:
                        href = await link.get_attribute("href")
                        if not href or not href.startswith("/"):
                            continue
                        # Skip non-profile links
                        if any(x in href for x in ["/status/", "/following", "/followers", "/photo/", "/likes", "/with_replies"]):
                            continue

                        account = href.strip("/").split("/")[0]
                        if account and account.lower() not in skip_accounts and account not in seen_accounts:
                            # Verify it looks like a username (no special chars except underscore)
                            if account.replace("_", "").isalnum():
                                seen_accounts.add(account)
                                accounts.append(account)
                                new_found += 1
                                print(f"[Found] @{account} ({len(accounts)}/{max_accounts})")
                                if len(accounts) >= max_accounts:
                                    break
                    except:
                        continue

            if new_found == 0:
                no_new_count += 1
                print(f"[Info] No new accounts found, attempt {no_new_count}/5")
            else:
                no_new_count = 0

            # Scroll down
            await page.evaluate("window.scrollBy(0, window.innerHeight)")
            await page.wait_for_timeout(2000)

        await browser.close()

    # Remove duplicates while preserving order
    unique_accounts = list(dict.fromkeys(accounts))
    print(f"\n[Summary] Found {len(unique_accounts)} unique accounts")

    return unique_accounts


def update_config(accounts: list[str]):
    """Update config.py with new accounts list"""
    config_path = "config.py"

    with open(config_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Find the ACCOUNTS section and replace it
    import re

    # Build new ACCOUNTS string
    accounts_str = "ACCOUNTS = [\n"

    # Group accounts for readability (10 per line)
    for i in range(0, len(accounts), 5):
        batch = accounts[i:i+5]
        accounts_str += "    " + ", ".join(f'"{a}"' for a in batch) + ",\n"

    accounts_str += "]"

    # Replace old ACCOUNTS with new one
    pattern = r"ACCOUNTS\s*=\s*\[[\s\S]*?\]"
    new_content = re.sub(pattern, accounts_str, content)

    with open(config_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"[Success] Updated config.py with {len(accounts)} accounts")


async def main():
    import sys

    # Parse arguments
    args = sys.argv[1:]

    # Handle --login flag
    if "--login" in args:
        await login_main_account()
        return

    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║      Import Following List from X.com                 ║
    ╠═══════════════════════════════════════════════════════╣
    ║  This will fetch your following list and update       ║
    ║  the ACCOUNTS in config.py                            ║
    ║                                                       ║
    ║  First time? Run: python import_following.py --login  ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    auto_confirm = "--yes" in args or "-y" in args
    args = [a for a in args if a not in ["--yes", "-y", "--login"]]

    username = args[0] if len(args) > 0 else None
    max_accounts = int(args[1]) if len(args) > 1 else 200

    if username:
        print(f"[Info] Using provided username: @{username}")

    accounts = await get_following_list(username, max_accounts)

    if not accounts:
        print("[Error] No accounts found")
        return

    # Show preview
    print("\n[Preview] First 20 accounts:")
    for i, account in enumerate(accounts[:20], 1):
        print(f"  {i}. @{account}")

    if len(accounts) > 20:
        print(f"  ... and {len(accounts) - 20} more")

    # Auto confirm or ask
    if auto_confirm:
        print(f"\n[Auto] Updating config.py with {len(accounts)} accounts...")
        update_config(accounts)

        # Also save to file as backup
        with open("following_list.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(accounts))
        print("[Saved] Backup saved to following_list.txt")
    else:
        # Ask for confirmation
        print(f"\n[Question] Update config.py with these {len(accounts)} accounts?")
        try:
            confirm = input("Type 'yes' to confirm: ").strip().lower()
            if confirm == "yes":
                update_config(accounts)
            else:
                print("[Cancelled] Config not updated")
                save = input("Save to following_list.txt instead? (y/n): ").strip().lower()
                if save == "y":
                    with open("following_list.txt", "w", encoding="utf-8") as f:
                        f.write("\n".join(accounts))
                    print("[Saved] Account list saved to following_list.txt")
        except EOFError:
            # Non-interactive mode, save to file
            print("\n[Info] Non-interactive mode, saving to file...")
            with open("following_list.txt", "w", encoding="utf-8") as f:
                f.write("\n".join(accounts))
            print("[Saved] Account list saved to following_list.txt")


if __name__ == "__main__":
    asyncio.run(main())
