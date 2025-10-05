"""Command line interface for the hedge fund analysis pipeline."""

from __future__ import annotations

import argparse
import sys
from typing import List

from .analysis import HedgeFundAnalyzer
from .config import AppConfig
from .scraper import ScraperClient


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape hedge fund data and analyze it with an LLM.")
    parser.add_argument(
        "queries",
        nargs="+",
        help="Queries to send to the scraping API.",
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=3,
        help="Delay in seconds between scraping requests (default: 3).",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Number of retries for each scraping request (default: 3).",
    )
    parser.add_argument(
        "--site-url",
        default="https://mysite.com",
        help="Site URL passed to the OpenAI Referer header.",
    )
    parser.add_argument(
        "--site-name",
        default="MyQuantApp",
        help="Site name passed to the OpenAI X-Title header.",
    )
    parser.add_argument(
        "--no-analyze",
        action="store_true",
        help="Skip the LLM analysis step and only scrape data.",
    )
    return parser.parse_args(argv)


def run(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    config = AppConfig.from_env()

    scraper = ScraperClient(
        api_url=config.scraper_api_url,
        headers=config.scraper_headers,
    )

    try:
        print("🔎 STARTING MULTI-SCRAPE SESSION...\n")
        scraped_data = scraper.multi_scrape(args.queries, delay=args.delay, retries=args.retries)
    except Exception as exc:  # noqa: BLE001 - we want a clean exit with a message
        print(f"❌ Scraper error: {exc}")
        return 1

    print("\n📂 COMBINED RAW SCRAPED DATA:\n")
    print(scraped_data[:1000] + ("\n... [TRUNCATED FOR DISPLAY] ..." if len(scraped_data) > 1000 else ""))
    print("\n" + "=" * 60 + "\n")

    if args.no_analyze:
        print("⚠️ Analysis skipped due to --no-analyze flag.")
        return 0

    analyzer = HedgeFundAnalyzer(config=config)

    try:
        print("📊 ANALYZING HEDGE FUND SIGNALS (LLM)...\n")
        analysis_output = analyzer.analyze(scraped_data, site_url=args.site_url, site_name=args.site_name)
    except Exception as exc:  # noqa: BLE001
        print(f"❌ Analysis error: {exc}")
        return 1

    print("\n📈 FINAL ANALYSIS & STRATEGY OUTPUT:\n")
    print(analysis_output)
    return 0


def main() -> None:
    sys.exit(run())


__all__ = ["main", "run", "parse_args"]
