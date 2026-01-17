#!/usr/bin/env python3
"""
AI News Bot - Main Entry Point
Scrapes AI news from X.com and generates daily summaries
"""
import argparse
import sys
from datetime import datetime

from config import OUTPUT_DIR
from scraper import scrape_all_accounts
from processor import process_tweets, save_output
from notifier import send_news_to_telegram, send_error_to_telegram


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="AI News Bot - Scrape and summarize AI news from X.com"
    )

    parser.add_argument(
        "--now",
        action="store_true",
        help="Run immediately (same as no args, for clarity)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only scrape, skip AI processing (for testing)"
    )

    parser.add_argument(
        "--date",
        type=str,
        help="View or regenerate content for a specific date (YYYY-MM-DD)"
    )

    parser.add_argument(
        "--accounts",
        type=str,
        nargs="+",
        help="Only scrape specific accounts (space-separated)"
    )

    parser.add_argument(
        "--skip-scrape",
        action="store_true",
        help="Skip scraping, only process existing data (requires --date)"
    )

    parser.add_argument(
        "--no-notify",
        action="store_true",
        help="Skip sending Telegram notification"
    )

    return parser.parse_args()


def view_existing(date_str: str) -> bool:
    """View existing output for a date"""
    filename = OUTPUT_DIR / f"{date_str}.md"

    if filename.exists():
        print(f"\n[Info] Found existing output for {date_str}:")
        print("=" * 50)
        with open(filename, "r", encoding="utf-8") as f:
            print(f.read())
        return True
    else:
        print(f"[Info] No output found for {date_str}")
        return False


def main():
    """Main entry point"""
    args = parse_args()

    print("""
    ╔═══════════════════════════════════════╗
    ║        AI News Bot v1.0               ║
    ║   Daily AI News from X.com            ║
    ╚═══════════════════════════════════════╝
    """)

    # Handle --date flag
    if args.date:
        date_str = args.date

        # Validate date format
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print(f"[Error] Invalid date format: {date_str}")
            print("[Error] Please use YYYY-MM-DD format")
            sys.exit(1)

        # View existing or regenerate
        if args.skip_scrape:
            view_existing(date_str)
            return
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")

    print(f"[Info] Date: {date_str}")
    print(f"[Info] Dry Run: {args.dry_run}")

    # Step 1: Scrape
    print("\n" + "=" * 50)
    print("[Step 1/3] Scraping tweets from X.com...")
    print("=" * 50)

    tweets = scrape_all_accounts(args.accounts)

    if not tweets:
        print("[Error] No tweets scraped. Exiting.")
        sys.exit(1)

    print(f"\n[Step 1 Complete] Scraped {len(tweets)} tweets")

    # Step 2: Process
    print("\n" + "=" * 50)
    print("[Step 2/3] Processing with AI...")
    print("=" * 50)

    result = process_tweets(tweets, dry_run=args.dry_run)

    if not result:
        print("[Error] Processing failed. Exiting.")
        sys.exit(1)

    print("\n[Step 2 Complete] AI processing done")

    # Step 3: Save
    print("\n" + "=" * 50)
    print("[Step 3/3] Saving output...")
    print("=" * 50)

    output_file = save_output(result, date_str)

    # Print result
    print("\n" + "=" * 50)
    print("[Result] Today's AI News:")
    print("=" * 50)
    # Handle Windows console encoding issues
    import sys
    if sys.platform == 'win32':
        sys.stdout.buffer.write(result.encode('utf-8', errors='replace'))
        sys.stdout.buffer.write(b'\n')
        sys.stdout.buffer.flush()
    else:
        print(result)

    print("\n" + "=" * 50)
    print(f"[Done] Output saved to: {output_file}")
    print("=" * 50)

    # Step 4: Send to Telegram
    if not args.no_notify and not args.dry_run:
        print("\n" + "=" * 50)
        print("[Step 4/4] Sending to Telegram...")
        print("=" * 50)
        send_news_to_telegram(result, date_str)


if __name__ == "__main__":
    main()
