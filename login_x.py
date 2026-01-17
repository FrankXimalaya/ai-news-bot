#!/usr/bin/env python3
"""
X.com Login Helper
Opens a browser for manual login and saves cookies for later use
"""
import json
import os
from playwright.sync_api import sync_playwright

from config import COOKIES_FILE

# Proxy configuration (set via environment variable)
# Example: export HTTP_PROXY="http://127.0.0.1:7890"
PROXY = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY") or os.getenv("ALL_PROXY")


def login_and_save_cookies():
    """Open browser for manual login and save cookies"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║           X.com Login Helper                          ║
    ╠═══════════════════════════════════════════════════════╣
    ║  A browser window will open.                          ║
    ║  Please login to your X.com account manually.         ║
    ║                                                       ║
    ║  After logging in successfully:                       ║
    ║  1. Make sure you see your home feed                  ║
    ║  2. Come back here and press Enter                    ║
    ║                                                       ║
    ║  Your cookies will be saved for future use.           ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    if PROXY:
        print(f"[Info] Using proxy: {PROXY}")
    else:
        print("[Info] No proxy configured. Set HTTP_PROXY if needed.")

    with sync_playwright() as p:
        # Launch browser in visible mode
        browser = p.chromium.launch(headless=False)

        # Context options
        context_options = {
            "viewport": {"width": 1280, "height": 800},
            "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        # Add proxy if configured
        if PROXY:
            context_options["proxy"] = {"server": PROXY}

        context = browser.new_context(**context_options)
        page = context.new_page()

        # Navigate to X.com homepage (not login page directly)
        print("[Info] Opening X.com homepage...")
        try:
            page.goto("https://x.com", wait_until="domcontentloaded", timeout=120000)
        except Exception as e:
            print(f"[Warning] Page load issue: {e}")
            print("[Info] Browser is still open, you can navigate manually.")

        # Wait for user to login
        print("\n[Waiting] Please login in the browser window...")
        print("[Waiting] You can navigate to any page and login.")
        print("[Waiting] Press Enter here AFTER you've logged in and see your home feed...")

        input()  # Wait for user to press Enter

        # Verify login
        current_url = page.url
        print(f"[Info] Current URL: {current_url}")

        # Save cookies
        cookies = context.cookies()

        if len(cookies) > 5:  # X.com typically sets many cookies when logged in
            with open(COOKIES_FILE, "w") as f:
                json.dump(cookies, f, indent=2)

            print(f"\n[Success] Saved {len(cookies)} cookies to: {COOKIES_FILE}")
            print("[Success] You can now run 'python main.py' to scrape tweets!")
        else:
            print(f"\n[Warning] Only found {len(cookies)} cookies, login might not be complete.")

            # Save anyway
            save_anyway = input("Save cookies anyway? (y/n): ").strip().lower()

            if save_anyway == 'y':
                with open(COOKIES_FILE, "w") as f:
                    json.dump(cookies, f, indent=2)
                print(f"[Info] Saved {len(cookies)} cookies")

        browser.close()


def verify_cookies():
    """Verify saved cookies are still valid"""
    if not COOKIES_FILE.exists():
        print("[Error] No cookies file found. Please run login first.")
        return False

    print("[Info] Verifying saved cookies...")

    proxy_options = {}
    if PROXY:
        proxy_options["proxy"] = {"server": PROXY}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            **proxy_options
        )
        page = context.new_page()

        # Load cookies
        with open(COOKIES_FILE, "r") as f:
            cookies = json.load(f)
        context.add_cookies(cookies)

        # Try to access home
        try:
            page.goto("https://x.com/home", wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print(f"[Error] Failed to load page: {e}")
            browser.close()
            return False

        if "login" in page.url.lower():
            print("[Error] Cookies are invalid or expired. Please login again.")
            browser.close()
            return False

        print("[Success] Cookies are valid!")
        browser.close()
        return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        verify_cookies()
    else:
        login_and_save_cookies()
