"""Command line interface: ``google-trends-api <command> ...``."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .client import GoogleTrendsAPI
from .exceptions import GoogleTrendsAPIError


def _add_common_explore_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--country", default="US", help="Country code (default: US)")
    p.add_argument("--time", default="now 7-d", help='Time range (default: "now 7-d")')
    p.add_argument("--category", default="0", help="Category id (default: 0 = all)")
    p.add_argument("--sub-region", default="region", help='Sub-region level (default: "region")')
    p.add_argument("--no-related", action="store_true", help="Skip related queries")
    p.add_argument("--by-region", action="store_true", help="Include interest by region")
    p.add_argument("--over-time", action="store_true", help="Include interest over time")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="google-trends-api",
        description="Query the CognifyAPI Google Trends API. Output is JSON.",
    )
    parser.add_argument("--api-key", help="API key (or set COGNIFY_API_KEY)")
    parser.add_argument("--timeout", type=float, default=30.0, help="Request timeout in seconds")
    sub = parser.add_subparsers(dest="command", required=True)

    now = sub.add_parser("now", help="Live trending topics")
    now.add_argument("--country", default="US")
    now.add_argument("--time", default="4", help="Hours back (default: 4)")
    now.add_argument("--tz", default="300", help="Timezone offset in minutes (default: 300)")
    now.add_argument("--related", action="store_true", help="Include related topics")
    now.add_argument("--time-series", action="store_true", help="Include time series")
    now.add_argument("--articles", type=int, default=0, help="Articles per trend (default: 0)")

    queries = sub.add_parser("queries", help="Top / rising searched queries")
    queries.add_argument("--country", default="US")
    queries.add_argument("--time", default="now 7-d")
    queries.add_argument("--category", default="0")

    explore = sub.add_parser("explore", help="Analyse a single keyword")
    explore.add_argument("keyword")
    _add_common_explore_args(explore)

    compare = sub.add_parser("compare", help="Compare two keywords")
    compare.add_argument("keyword_one")
    compare.add_argument("keyword_two")
    _add_common_explore_args(compare)

    suggest = sub.add_parser("suggestions", help="Trend suggestions for a partial keyword")
    suggest.add_argument("keyword")

    auto = sub.add_parser("autocomplete", help="Search autocomplete")
    auto.add_argument("query")

    sub.add_parser("categories", help="List valid categories")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with GoogleTrendsAPI(api_key=args.api_key, timeout=args.timeout) as client:
            if args.command == "now":
                result = client.trending_now(
                    country=args.country,
                    time=args.time,
                    enable_related=args.related,
                    enable_time_series=args.time_series,
                    tz=args.tz,
                    article_count=args.articles,
                )
            elif args.command == "queries":
                result = client.searched_queries(
                    country=args.country, time=args.time, category=args.category
                )
            elif args.command == "explore":
                result = client.explore(
                    args.keyword,
                    country=args.country,
                    time=args.time,
                    sub_region=args.sub_region,
                    category=args.category,
                    enable_related_queries=not args.no_related,
                    enable_interest_by_region=args.by_region,
                    enable_interest_over_time=args.over_time,
                )
            elif args.command == "compare":
                result = client.compare(
                    args.keyword_one,
                    args.keyword_two,
                    country=args.country,
                    time=args.time,
                    sub_region=args.sub_region,
                    category=args.category,
                    enable_related_queries=not args.no_related,
                    enable_interest_by_region=args.by_region,
                    enable_interest_over_time=args.over_time,
                )
            elif args.command == "suggestions":
                result = client.suggestions(args.keyword)
            elif args.command == "autocomplete":
                result = client.autocomplete(args.query)
            else:  # categories
                result = client.categories()
    except (GoogleTrendsAPIError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(result.to_json())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
